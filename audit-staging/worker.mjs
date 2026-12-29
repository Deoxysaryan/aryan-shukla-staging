const STAGING_ORIGIN = 'https://deoxysaryan.github.io';
const LIVE_ORIGINS = new Set(['https://scalewitharyan.com','https://www.scalewitharyan.com']);
const BOT = 'ScaleWithAryanAudit';
const PAGE_CAP = 20;
const BYTE_CAP = 450000;
const PEER_BYTE_CAP = 1500000;
const outbound = (url, options={}) => fetch(url, {...options, redirect:'manual', signal:options.signal||AbortSignal.timeout(10000)});
const text = (v,n=220) => String(v??'').replace(/\s+/g,' ').trim().slice(0,n);

function urlOf(value,base){
  if(typeof value!=='string'||!value.trim()||value.length>900)throw new Error('Enter a public HTTPS URL.');
  const u=new URL(base?value:(value.includes('://')?value:'https://'+value),base);
  if(u.protocol!=='https:'||u.port||u.username||u.password||!(/^(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z][a-z0-9-]{1,62}$/i).test(u.hostname)||/\.(localhost|local|internal|test|invalid)$/i.test(u.hostname))throw new Error('Only public HTTPS website names are accepted.');
  if(u.pathname.length>480||/[\x00-\x20\\]/.test(decodeURIComponent(u.pathname)))throw new Error('Invalid public page path.');
  u.search='';u.hash='';return u;
}
const siteHost = u => u.hostname.replace(/^www\./,'');
function pageLink(base,value){
  try{if(!value||value.startsWith('#'))return null;const u=urlOf(value,base);const last=u.pathname.replace(/\/$/,'').split('/').at(-1);if(siteHost(u)!==siteHost(base)||/\/(admin|wp-admin|wp-login|api|cdn-cgi|cart|checkout|logout|account)(\/|$)/i.test(u.pathname)||last.includes('.')&&!/\.(html?|php|aspx?)$/i.test(last))return null;return u.href;}catch{return null;}
}
function cors(status,body,origin){
  const headers={'Content-Type':'application/json; charset=utf-8','Cache-Control':'no-store','X-Content-Type-Options':'nosniff','Vary':'Origin'};
  if(origin===STAGING_ORIGIN||LIVE_ORIGINS.has(origin))Object.assign(headers,{'Access-Control-Allow-Origin':origin,'Access-Control-Allow-Headers':'Content-Type','Access-Control-Allow-Methods':'POST, GET, OPTIONS'});
  return new Response(status===204?null:JSON.stringify(body),{status,headers});
}
async function bounded(response,limit=BYTE_CAP){
  if(Number(response.headers.get('Content-Length'))>limit){await response.body?.cancel();throw new Error('Response exceeded the audit size cap.');}
  const reader=response.body?.getReader();if(!reader)return '';
  let size=0,out='';const decoder=new TextDecoder();
  try{while(true){const {value,done}=await reader.read();if(done)break;size+=value.byteLength;if(size>limit){await reader.cancel();throw new Error('Response exceeded the audit size cap.');}out+=decoder.decode(value,{stream:true});}return out+decoder.decode();}finally{reader.releaseLock();}
}
async function publicFetch(start,mode,rules,limit=BYTE_CAP){
  let u=urlOf(start),redirects=[];const scope=siteHost(u);
  for(let i=0;i<3;i++){
    if(mode==='html'&&rules&&!rules.allowed(u.pathname))throw new Error('Blocked by robots.txt');
    const r=await outbound(u.href,{headers:{'User-Agent':BOT,'Accept':mode==='html'?'text/html':'application/xml,text/plain,*/*;q=0.2'}});
    const location=r.headers.get('Location');
    if(location&&[301,302,303,307,308].includes(r.status)){
      const next=urlOf(location,u);await r.body?.cancel();
      if(siteHost(next)!==scope)throw new Error('Redirect leaves the inspected site. Enter the final public URL.');
      redirects.push({from:u.href,to:next.href,status:r.status});u=next;continue;
    }
    const type=r.headers.get('Content-Type')||'';
    if(!r.ok||mode==='html'&&!type.includes('html')){await r.body?.cancel();return {url:u.href,code:r.status,type,body:'',redirects,robots:r.headers.get('X-Robots-Tag')||''};}
    return {url:u.href,code:r.status,type,body:await bounded(r,limit),redirects,robots:r.headers.get('X-Robots-Tag')||''};
  }
  throw new Error('Redirect cap reached.');
}
function rulesFor(body){
  const groups=[];let group=null,hasRule=false;const sitemaps=[];
  for(const raw of body.split('\n')){const l=raw.split('#')[0];const at=l.indexOf(':');if(at<0)continue;const key=l.slice(0,at).trim().toLowerCase(),value=l.slice(at+1).trim();
    if(key==='sitemap')sitemaps.push(value);
    if(key==='user-agent'){if(!group||hasRule){group={names:[],rules:[]};groups.push(group);hasRule=false;}group.names.push(value.toLowerCase());}
    if(group&&['allow','disallow'].includes(key)){hasRule=true;if(value&&value.startsWith('/'))group.rules.push([key,value]);}
  }
  function allowed(path){const specific=groups.filter(g=>g.names.includes(BOT.toLowerCase()));const rules=(specific.length?specific:groups.filter(g=>g.names.includes('*'))).flatMap(g=>g.rules);let hit=null;
    for(const [type,value] of rules){const anchor=value.endsWith('$');const p=(anchor?value.slice(0,-1):value).split('*').map(s=>s.replace(/[.*+?^${}()|[\]\\]/g,'\\$&')).join('.*');if(new RegExp('^'+p+(anchor?'$':'')).test(path)&&(!hit||value.length>hit[1]||value.length===hit[1]&&type==='allow'))hit=[type,value.length];}return !hit||hit[0]==='allow';}
  return {sitemaps,allowed};
}
async function parseHTML(r){
  const page={url:r.url,http:r.code,state:'checked',redirects:r.redirects, title:'',h1:[],description:'',canonical:'',robots:r.robots, schema:[], questions:[], links:[], words:0};
  const root=urlOf(r.url),canon={};let schemaText='',q='',total=0,readingTitle=false,finishedTitle=false;
  const rewriter=new HTMLRewriter()
    .on('head > title',{element(e){if(finishedTitle)return;readingTitle=true;e.onEndTag(()=>{readingTitle=false;finishedTitle=true;});},text(t){if(readingTitle&&!finishedTitle&&page.title.length<280)page.title+=t.text;}})
    .on('h1',{element(e){let h='';e.onEndTag(()=>page.h1.push(text(h)));},text(t){if(!page.h1.length)page.firstH1=(page.firstH1||'')+t.text;}})
    .on('h2,h3,summary',{element(e){q='';e.onEndTag(()=>{const a=text(q,150);if(page.questions.length<6&&a&&(a.endsWith('?')||/frequently asked questions/i.test(a)))page.questions.push(a);});},text(t){if(q.length<170)q+=t.text;}})
    .on('p',{text(t){total+=t.text.trim().split(/\s+/).filter(Boolean).length;}})
    .on('meta[name]',{element(e){const n=(e.getAttribute('name')||'').toLowerCase(),v=text(e.getAttribute('content'));if(n==='description')page.description=v;if(['robots','googlebot'].includes(n)&&v)page.robots+=(page.robots?', ':'')+v;}})
    .on('link[rel="canonical"][href]',{element(e){try{canon.value=urlOf(e.getAttribute('href'),root).href;}catch{}}})
    .on('script[type="application/ld+json"]',{element(e){schemaText='';e.onEndTag(()=>{try{const j=JSON.parse(schemaText);for(const n of Array.isArray(j)?j:(j['@graph']||[j])){if(n?.['@type'])page.schema.push(...[n['@type']].flat().map(v=>text(v,95)));}}catch{page.invalidSchema=(page.invalidSchema||0)+1;}});},text(t){if(schemaText.length<65000)schemaText+=t.text;}})
    .on('a[href]',{element(e){const u=pageLink(root,e.getAttribute('href'));if(u&&page.links.length<100&&!page.links.includes(u))page.links.push(u);}});
  await rewriter.transform(new Response(r.body,{headers:{'content-type':'text/html; charset=utf-8'}})).arrayBuffer();
  page.title=text(page.title);page.h1=page.firstH1?[text(page.firstH1)]:[];delete page.firstH1;page.canonical=canon.value||'';page.words=total;page.schema=[...new Set(page.schema)].slice(0,15);
  if(/^(just a moment|access denied|verify you are human|attention required)/i.test(page.title))throw new Error('An interstitial was returned, not the public page.');return page;
}
async function crawl(start,cap=PAGE_CAP){
  const root=urlOf(start),base=new URL('/',root);const queue=new Map([[root.href,'Submitted URL']]),rows=[],seen=new Set(),warnings=[];
  const rr=await publicFetch(new URL('robots.txt',base).href,'txt');
  if(rr.code!==404&&(rr.code!==200||rr.type.includes('text/html')))return {pages:[],discovered:1,warning:'robots.txt could not be verified (HTTP '+rr.code+'). Crawl paused before checking pages.'};
  const rules=rulesFor(rr.code===200?rr.body:'');
  if(cap>1){const queueMaps=(rules.sitemaps.length?rules.sitemaps:[new URL('sitemap.xml',base).href]).slice(0,2);const mapped=new Set();
    while(queueMaps.length&&mapped.size<3){let sitemap;try{sitemap=urlOf(queueMaps.shift(),base);if(siteHost(sitemap)!==siteHost(root)||mapped.has(sitemap.href))continue;mapped.add(sitemap.href);const sm=await publicFetch(sitemap.href,'xml');if(sm.code!==200||sm.type.includes('text/html'))continue;
      const locs=[...sm.body.matchAll(/<loc>\s*([^<]+)\s*<\/loc>/gi)].map(x=>x[1].trim()).slice(0,180);if(/<sitemapindex[\s>]/i.test(sm.body)){queueMaps.push(...locs.slice(0,2));continue;}
      for(const loc of locs){const p=pageLink(root,loc);if(p)queue.set(p,'Sitemap');}}catch{warnings.push('A sitemap could not be read within the audit limits.');}}
  }
  if(cap===1){if(!rules.allowed(root.pathname))return {pages:[{url:root.href,state:'Blocked by robots.txt'}],discovered:1};const only=await publicFetch(root.href,'html',rules,PEER_BYTE_CAP);if(!only.body)return {pages:[{url:root.href,http:only.code,state:'Unavailable'}],discovered:1};const p=await parseHTML(only);delete p.links;return {pages:[p],discovered:1};}
  while(seen.size<cap){const batch=[...queue.keys()].filter(u=>!seen.has(u)).slice(0,Math.min(3,cap-seen.size));if(!batch.length)break;
    const result=await Promise.all(batch.map(async u=>{seen.add(u);if(!rules.allowed(urlOf(u).pathname))return {url:u,state:'Blocked by robots.txt'};try{const r=await publicFetch(u,'html',rules);if(!r.body)return {url:u,http:r.code,state:r.code===200?'Not HTML':'HTTP '+r.code};return {...await parseHTML(r),requested:u};}catch(e){return {url:u,state:text(e.message,145)};}}));
    for(const p of result){const source=queue.get(p.requested||p.url);for(const u of p.links||[])if(queue.size<250&&!queue.has(u))queue.set(u,p.url);delete p.links;rows.push({...p,source});}}
  return {pages:rows,discovered:queue.size,warnings};
}
function makeFindings(pages){const out=[];function add(order,title,records,evidence,fix,retest){if(records.length)out.push({order,title,proof:records.slice(0,12).map(p=>({url:p.requested||p.url,value:evidence(p)})),fix,retest});}
  const good=pages.filter(p=>p.state==='checked');const buyers=good.filter(p=>!/\bnoindex\b/i.test(p.robots));
  add(1,'Linked pages returned 404 or 410',pages.filter(p=>[404,410].includes(p.http)),p=>'HTTP '+p.http+'; source: '+p.source,'Update the link or restore a relevant destination.','Fetch the source and final URL again.');
  add(1,'A sitemap URL is marked noindex',good.filter(p=>p.source==='Sitemap'&&/\bnoindex\b/i.test(p.robots)),p=>p.robots,'Keep noindex only if the page is intentionally excluded, and remove such URLs from the sitemap.','Check the corrected robots directive and sitemap.');
  add(2,'Page title or main heading missing',buyers.filter(p=>!p.title||!p.h1.length),p=>'Title: '+(p.title||'missing')+'; H1: '+(p.h1.join(' / ')||'missing'),'Add the missing page title or main heading. Keep the one that is already present.','Verify both in the live HTML.');
  add(2,'A linked page specifies another canonical',buyers.filter(p=>p.canonical&&p.canonical!==p.url),p=>p.canonical,'Point the source link or sitemap at the intended canonical.','Re-crawl and check source consistency.');
  add(2,'Structured data could not be parsed',good.filter(p=>p.invalidSchema),p=>p.invalidSchema+' invalid JSON-LD block(s)','Correct the JSON-LD and verify the eligible markup type separately.','Reparse the live HTML.');
  return out;
}
const status=(state,reason,data={})=>({state,reason,...data});
// Grounding is drawn from the provider's actual Google results, not from model recall.
const SEARCHAPI_ENDPOINT='https://www.searchapi.io/api/v1/search';
const SEARCHAPI_CALL_CAP=90;
const parts=v=>Array.isArray(v)?v:[];

function evidenceLink(value){
  try{
    const u=new URL(value);
    if(u.protocol!=='https:'||u.username||u.password||u.port||value.length>2048)return '';
    return u.href;
  }catch{return '';}
}
function sampleTime(raw){
  const value=raw.search_metadata?.created_at;
  return typeof value==='string'&&!Number.isNaN(Date.parse(value))?new Date(value).toISOString():undefined;
}
function aiModeReport(raw,prompt){
  const sources=[],seen=new Set();
  for(const entry of parts(raw.reference_links)){
    const url=evidenceLink(entry?.link);
    if(!url||seen.has(url))continue;
    seen.add(url);
    sources.push({url,title:text(entry.title||entry.source,180)||new URL(url).hostname,description:text(entry.source,75)});
    if(sources.length===10)break;
  }
  const answer=parts(raw.text_blocks).filter(b=>b?.type==='paragraph').map(b=>text(b.answer,900)).filter(Boolean).slice(0,2).join('\n\n');
  if(!answer||!sources.length)return status('no citations','Google AI Mode did not return an answer with usable web citations for this query.',{prompt});
  return status('measured','One Google AI Mode response with cited web sources. It does not measure other AI engines or guarantee ranking.',{prompt,sources,answer,evidenceType:'Google AI Mode',observedAt:sampleTime(raw)});
}
const normalizePlace=v=>text(v,240).normalize('NFKD').replace(/\p{M}/gu,'').toLowerCase().replace(/[^\p{L}\p{N}]+/gu,' ').trim();
const containsPlace=(value,token)=>Boolean(token)&&(' '+value+' ').includes(' '+token+' ');
function placeName(v,city){
  const label=normalizePlace(v);
  return city&&label.endsWith(' '+city)?label.slice(0,-city.length-1):label;
}
function mapsReport(raw,{root,business,location,prompt}){
  const city=normalizePlace(location.split(',')[0]),name=placeName(business,city),host=siteHost(root),sources=[],seen=new Set();
  const rows=parts(raw.local_results);
  for(const p of rows){
    if(!p?.title||!/^[-_a-z0-9]{12,180}$/i.test(String(p.place_id||'')))continue;
    const addr=text(p.address?.full_address||p.address,256);
    const addressCity=normalizePlace(p.address?.city||p.structured_address?.city);
    const inCity=addressCity?containsPlace(addressCity,city):containsPlace(normalizePlace(addr||p.title),city);
    let siteMatch=false;
    try{siteMatch=siteHost(new URL(p.website))===host;}catch{}
    if(!inCity||(!siteMatch&&(!name||placeName(p.title,city)!==name))||seen.has(p.place_id))continue;
    seen.add(p.place_id);
    const u=new URL('https://www.google.com/maps/search/');
    u.search=new URLSearchParams({api:'1',query:text(p.title,180)+(addr?', '+addr:''),query_place_id:p.place_id}).toString();
    sources.push({url:u.href,title:text(p.title,180),description:addr});
    if(sources.length===3)break;
  }
  if(!sources.length)return status('no match',rows.length?'No identified listing matched the business and city in the Google Maps results. Check the exact listing name or use a city rather than a service area.':'Google Maps returned no listings for the submitted name and city.',{prompt});
  return status('measured',sources.length===1?'Google Maps listing matched by reported name or website and city. This is not a local-pack ranking.':'Multiple listings matched the business and city. Use the exact address to distinguish them.',{prompt,sources,evidenceType:'Google Maps',observedAt:sampleTime(raw)});
}
function countryBias(location){
  const country=normalizePlace(location.split(',').at(-1));
  return ({india:'in','united states':'us',usa:'us','united kingdom':'gb',uk:'gb',canada:'ca',australia:'au','united arab emirates':'ae',uae:'ae',singapore:'sg'})[country]||'';
}
async function googleEvidence(env,engine,prompt,context,isAllowed){
  if(!env.SEARCHAPI_KEY)return status('unavailable','The Google evidence provider is not connected.');
  if(!isAllowed)return status('unavailable','The free allowance for Google evidence has been used. The crawl and backlink checks can still run.');
  const u=new URL(SEARCHAPI_ENDPOINT);
  u.searchParams.set('engine',engine);
  u.searchParams.set('q',prompt);
  u.searchParams.set('hl','en');
  const country=countryBias(context.location);
  if(engine==='google_ai_mode'&&country)u.searchParams.set('gl',country);
  try{
    const r=await outbound(u.href,{headers:{Authorization:'Bearer '+env.SEARCHAPI_KEY,Accept:'application/json'},signal:AbortSignal.timeout(25000)});
    if(!r.ok){
      await r.body?.cancel();
      const reason=r.status===429?'The free Google evidence provider is rate-limited or out of credits.':
        r.status===401||r.status===403?'The Google evidence credential is not authorized for this lookup.':
        'The Google evidence provider returned HTTP '+r.status+'.';
      return status('unavailable',reason,{prompt});
    }
    const raw=JSON.parse(await bounded(r,1100000));
    if(raw.error||raw.search_metadata?.status&&raw.search_metadata.status.toLowerCase()!=='success'){
      return status('unavailable','The provider did not complete this Google lookup.',{prompt});
    }
    return engine==='google_maps'?mapsReport(raw,{...context,prompt}):aiModeReport(raw,prompt);
  }catch{return status('unavailable','The Google evidence lookup could not be completed.',{prompt});}
}
async function backlinks(env,root){
  try{const u='https://www.getcrawly.com/api/v1/backlinks?domain='+encodeURIComponent(siteHost(root));const r=await outbound(u,{headers:{Authorization:'Bearer '+env.CRAWLY_API_KEY}});if(!r.ok){await r.body?.cancel();return status('unavailable','Crawly returned HTTP '+r.status+'.');}
    const raw=JSON.parse(await bounded(r,350000));
    const referring=raw.summary?.referring_domains??raw.referring_domains,total=raw.summary?.total_links??raw.total_links;
    if(!Number.isSafeInteger(referring)||referring<0||!Number.isSafeInteger(total)||total<0)return status('unavailable','Crawly did not return a usable backlink count.');
    const rows=raw.backlinks?.backlinks??raw.backlinks?.rows;
    const data={summary:{referring_domains:referring,total_links:total},backlinks:{backlinks:(Array.isArray(rows)?rows:[]).slice(0,10).map(row=>({source_domain:text(row.source_domain??row.domain??row.source,120),link_count:Number.isSafeInteger(row.link_count)?row.link_count:'Not reported'})).filter(row=>row.source_domain)}};
    return status('measured',total===0?'Crawly found no links in its index for this domain. Other indexes may differ.':'Crawly open-index snapshot. Not a complete census or a Google penalty verdict.',{provider:'Crawly',endpoint:'https://www.getcrawly.com/api',data});
  }catch{return status('unavailable','Backlink index response could not be read within the audit limits.');}
}
function auditLead(value){
  if(!value||typeof value!=='object')throw new Error('Refresh the audit form and fill in all contact fields.');
  const field=(key,max,label)=>{const source=value[key];if(typeof source!=='string'||!source.trim()||source.length>max)throw new Error('Enter '+label+'.');return text(source,max);};
  const fullName=field('fullName',120,'your full name'),email=field('email',254,'your email address').toLowerCase();
  const mobile=field('mobile',25,'your mobile number'),designation=field('designation',120,'your designation'),company=field('company',120,'your company');
  if(!/^[^\s@]+@[^\s@.]+(?:\.[^\s@.]+)+$/.test(email))throw new Error('Enter a valid email address.');
  const digits=mobile.replace(/\D/g,'');
  if(!/^\+?[0-9 ()-]+$/.test(mobile)||digits.length<7||digits.length>15)throw new Error('Enter a valid mobile number with country code.');
  return {fullName,email,mobile:(mobile.startsWith('+')?'+':'')+digits,designation,company};
}
const AUDIT_MAIL_RELAY = 'https://scalewitharyan.com/free-audit-mail.php';
const AUDIT_VERIFICATION_HOURS = 48;

async function saveAuditLead(db,root,lead,mailFields){
  const now=new Date().toISOString();
  const leadWrite=db.prepare('INSERT INTO audit_leads (lead_id,first_requested_at,last_requested_at,website_url,website_domain,full_name,email,mobile,designation,company) VALUES (?,?,?,?,?,?,?,?,?,?) ON CONFLICT(website_domain,email) DO UPDATE SET last_requested_at=excluded.last_requested_at,website_url=excluded.website_url,full_name=excluded.full_name,mobile=excluded.mobile,designation=excluded.designation,company=excluded.company')
    .bind(crypto.randomUUID(),now,now,root.href,siteHost(root),lead.fullName,lead.email,lead.mobile,lead.designation,lead.company);
  if(!mailFields){
    if(!(await leadWrite.run()).success)throw new Error('Audit contact write failed.');
    return null;
  }
  const id=crypto.randomUUID();
  const payload=JSON.stringify({id,requestedAt:now,websiteUrl:root.href,...lead,...mailFields});
  const enqueue=db.prepare('INSERT INTO audit_mail_outbox (id,lead_id,payload,next_attempt_at) VALUES (?,(SELECT lead_id FROM audit_leads WHERE website_domain=? AND email=?),?,?)').bind(id,siteHost(root),lead.email,payload,Date.now());
  if(!(await db.batch([leadWrite,enqueue])).every(result=>result.success))throw new Error('Audit contact write failed.');
  return id;
}

async function auditMailRelay(env,method,body){
  const response=await fetch(AUDIT_MAIL_RELAY,{
    method,body,redirect:'error',signal:AbortSignal.timeout(12000),
    headers:{'X-SWA-Audit-Key':env.AUDIT_MAIL_KEY,...(body?{'Content-Type':'application/json'}:{})}
  });
  await response.body?.cancel();
  return response.status;
}

async function deliverAuditMail(env,id){
  if(!env.AUDIT_MAIL_KEY||!env.AUDIT_LEADS_PROD)return;
  const db=env.AUDIT_LEADS_PROD;
  const now=Date.now();
  const lease=now+60000;
  const row=await db.prepare('UPDATE audit_mail_outbox SET lease_until=?,attempts=attempts+1 WHERE id=? AND sent_at IS NULL AND next_attempt_at<=? AND lease_until<=? RETURNING payload,attempts').bind(lease,id,now,now).first();
  if(!row)return;
  let accepted=false;
  try{accepted=(await auditMailRelay(env,'POST',row.payload))===202;}catch{}
  if(accepted){
    const {requestedAt,business,offer,location}=JSON.parse(row.payload);
    const verification=JSON.stringify({requestedAt,business,offer,location});
    await db.prepare('UPDATE audit_mail_outbox SET sent_at=?,payload=?,lease_until=0 WHERE id=? AND lease_until=?').bind(Date.now(),verification,id,lease).run();
  }else{
    const delay=Math.min(3600000,60000*(2**Math.min(Math.max(0,row.attempts-1),6)));
    await db.prepare('UPDATE audit_mail_outbox SET next_attempt_at=?,lease_until=0 WHERE id=? AND lease_until=?').bind(Date.now()+delay,id,lease).run();
  }
}

async function expireAuditVerification(db){
  if(!db)return;
  const cutoff=Date.now()-AUDIT_VERIFICATION_HOURS*60*60*1000;
  await db.prepare('UPDATE audit_mail_outbox SET payload=NULL WHERE sent_at IS NOT NULL AND payload IS NOT NULL AND sent_at<=?').bind(cutoff).run();
}

async function drainAuditMail(env){
  if(!env.AUDIT_MAIL_KEY||!env.AUDIT_LEADS_PROD)return;
  const now=Date.now();
  const {results}=await env.AUDIT_LEADS_PROD.prepare('SELECT id FROM audit_mail_outbox WHERE sent_at IS NULL AND next_attempt_at<=? AND lease_until<=? ORDER BY next_attempt_at LIMIT 8').bind(now,now).all();
  for(const row of results)await deliverAuditMail(env,row.id);
}
export function visibilityPreview(root,seo,geo,back,maps){
  const ready=seo.pages.filter(p=>p.state==='checked');
  const cite=value=>({state:value.state,reason:value.reason,sources:(value.sources||[]).slice(0,1)});
  return {
    target:root.href,observedAt:new Date().toISOString(),
    coverage:{discovered:seo.discovered,checked:ready.length,unavailable:seo.pages.length-ready.length,unscanned:Math.max(0,seo.discovered-seo.pages.length)},
    notes:[seo.warning,...(seo.warnings||[])].filter(Boolean),
    findings:makeFindings(seo.pages).sort((a,b)=>a.order-b.order).slice(0,2).map(({order,title,fix,proof})=>({order,title,fix,proof:proof.slice(0,2)})),
    aeo:{state:ready.length?'measured':'unavailable',reason:ready.length?'Checked public pages for question headings and structured data.':'No public HTML could be verified.'},
    geo:cite(geo),backlinks:{state:back.state,reason:back.reason,data:{summary:back.data?.summary}},maps:cite(maps)
  };
}
export function stagedPreview(root,seo,geo,back,maps){
  const r=visibilityPreview(root,seo,geo,back,maps);
  const items=makeFindings(seo.pages).filter(f=>f.proof.length).map(f=>({...f,area:'SEO'}));
  if(geo.state==='measured'&&geo.answer&&geo.sources?.length){
    const own=geo.sources.find(s=>siteHost(new URL(s.url))===siteHost(root));
    const source=own||geo.sources[0];
    items.push({order:4,area:'GEO',title:own?'Your site appeared among the cited sources':'The sampled answer cited other websites',fix:'Compare the answer with your offer before changing a page.',proof:[{url:source.url,value:'Query: '+geo.prompt+' | Answer excerpt: '+geo.answer.slice(0,340)+' | Cited destination: '+source.title}]});
  }
  if(back.state==='measured'&&Number.isInteger(back.data?.summary?.referring_domains)){
    const rows=back.data.backlinks?.backlinks||[];
    items.push({order:5,area:'Backlinks',title:back.data.summary.referring_domains+' referring domains in the Crawly index',fix:'Review referring sites for relevance. This count alone is not a quality score.',proof:[{url:back.endpoint,value:'Crawly snapshot for '+root.hostname+(rows.length?'. Example referring domains: '+rows.slice(0,3).map(x=>x.source_domain).join(', '):'. No individual referring domains supplied.')}]});
  }
  if(maps.state==='measured'&&maps.sources?.length)items.push({order:5,area:'Maps',title:'A listing matched the business and city',fix:'Check that the listing has the correct location and website.',proof:maps.sources.map(s=>({url:s.url,value:s.title+' · '+s.description}))});
  const sorted=items.sort((a,b)=>a.order-b.order),areas=new Set();
  const first=sorted.filter(x=>!areas.has(x.area)&&areas.add(x.area));
  const limit=sorted.length?Math.max(1,Math.round(sorted.length/3)):0;
  r.findings=[...first,...sorted.filter(x=>!first.includes(x))].slice(0,limit);
  r.totalFindings=sorted.length;
  for(const key of ['geo','backlinks','maps'])r[key]={state:r[key].state,...(r[key].state==='measured'?{}:{reason:r[key].reason})};
  return r;
}
export class AuditBudget{
  constructor(state){this.state=state;}
  async fetch(request){
    const evidence=request&&new URL(request.url).pathname==='/google-evidence';
    const count=evidence?Number(await request.text()):1;
    if(count!==1&&count!==2)return new Response(null,{status:400});
    const accepted=await this.state.storage.transaction(async t=>{
      if(evidence){
        const used=await t.get('searchapi-calls-v1')||0;
        if(used+count>SEARCHAPI_CALL_CAP)return false;
        await t.put('searchapi-calls-v1',used+count);
        return true;
      }
      const day=new Date().toISOString().slice(0,10);
      const last=await t.get('count'),used=last?.day===day?last.value:0;
      if(used>=30)return false;
      await t.put('count',{day,value:used+1});
      return true;
    });
    return new Response(null,{status:accepted?204:429});
  }
}
export default {
async scheduled(_event,env){await Promise.all([drainAuditMail(env),expireAuditVerification(env.AUDIT_LEADS_PROD)]);},
async fetch(request,env,ctx){const here=new URL(request.url),origin=request.headers.get('Origin');
  const live=LIVE_ORIGINS.has(origin);
  const leadDb=live?env.AUDIT_LEADS_PROD:env.AUDIT_LEADS;
  if(here.pathname==='/health'&&request.method==='GET')return cors(200,{ready:Boolean(env.CRAWLY_API_KEY&&env.AUDIT_RATE&&env.AUDIT_BUDGET&&leadDb),leadCaptureReady:Boolean(leadDb),environment:live?'production':'staging',reportMode:'free-summary-v1',googleEvidenceReady:Boolean(env.SEARCHAPI_KEY)},origin);
  if(here.pathname==='/notification-health'&&request.method==='GET'&&live){
    if(!env.AUDIT_MAIL_KEY||!leadDb||!env.AUDIT_RATE)return cors(503,{mode:'no-send',ready:false},origin);
    if(!(await env.AUDIT_RATE.limit({key:'mail-health:'+(request.headers.get('CF-Connecting-IP')||'unknown')})).success)return cors(429,{mode:'no-send',ready:false},origin);
    let outboxReady=false,relayStatus=0;
    try{await leadDb.prepare('SELECT id,lead_id,payload,next_attempt_at,lease_until,attempts,sent_at FROM audit_mail_outbox LIMIT 0').all();outboxReady=true;}catch{}
    try{relayStatus=await auditMailRelay(env,'GET');}catch{}
    const relayReady=relayStatus===204;
    return cors(outboxReady&&relayReady?200:503,{mode:'no-send',ready:outboxReady&&relayReady,outboxReady,relayReady,relayStatus,optionalVerificationHours:AUDIT_VERIFICATION_HOURS},origin);
  }
  if(here.pathname!=='/audit'||(origin!==STAGING_ORIGIN&&!(live&&leadDb)))return cors(404,{error:'Not found.'},origin);
  if(request.method==='OPTIONS')return cors(204,null,origin);
  if(request.method!=='POST'||!(request.headers.get('Content-Type')||'').startsWith('application/json'))return cors(405,{error:'Use the website audit form.'},origin);
  if(!env.CRAWLY_API_KEY||!env.AUDIT_RATE||!env.AUDIT_BUDGET||!leadDb)return cors(503,{error:'The audit service is not available right now.'},origin);
  try{const input=JSON.parse(await bounded(request,9000)),root=urlOf(input.url);const lead=auditLead(input.lead);const location=text(input.location,100),business=text(input.business,120)||siteHost(root),offer=text(input.offer,110);
    if(!(await env.AUDIT_RATE.limit({key:request.headers.get('CF-Connecting-IP')||'unknown'})).success)return cors(429,{error:'Audit rate limit reached. Try again in one minute.'},origin);
    const budget=env.AUDIT_BUDGET.get(env.AUDIT_BUDGET.idFromName('staging-global'));
    if(!(await budget.fetch('https://budget.invalid/')).ok)return cors(429,{error:'Free audit capacity has been reached for today. Please try again tomorrow.'},origin);
    let mailId;
    try{mailId=await saveAuditLead(leadDb,root,lead,live?{business:text(input.business,120),offer,location}:null);}catch{return cors(503,{error:'We could not save your audit request. Please try again shortly.'},origin);}
    if(mailId)ctx?.waitUntil(deliverAuditMail(env,mailId).catch(()=>{}));
    const query=offer?'Which businesses offer '+offer+(location?' in '+location:'')+'?':'What does '+siteHost(root)+' offer?';
    const mapsQuery=business+' '+location;
    const context={root,business,location};
    let evidenceAllowed=false;
    if(env.SEARCHAPI_KEY){
      try{evidenceAllowed=(await budget.fetch('https://budget.invalid/google-evidence',{method:'POST',body:location?'2':'1'})).ok;}catch{}
    }
    const [seo,geo,back,maps]=await Promise.all([
      crawl(root.href).catch(e=>({pages:[],discovered:0,warning:text(e.message)})),
      googleEvidence(env,'google_ai_mode',query,context,evidenceAllowed),
      backlinks(env,root),
      location?googleEvidence(env,'google_maps',mapsQuery,context,evidenceAllowed):Promise.resolve(status('not measured','Enter the listing name and city for a Google Maps lookup.'))
    ]);
    return cors(200,(live?visibilityPreview:stagedPreview)(root,seo,geo,back,maps),origin);
  }catch(e){return cors(400,{error:text(e.message,170)||'Invalid audit request.'},origin);}
}};

export {crawl,urlOf,cors,bounded};
