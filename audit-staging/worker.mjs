const ORIGIN = 'https://deoxysaryan.github.io';
const BOT = 'ScaleWithAryanAudit';
const MODEL = 'gemini-2.5-flash-lite';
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
  if(origin===ORIGIN)Object.assign(headers,{'Access-Control-Allow-Origin':ORIGIN,'Access-Control-Allow-Headers':'Content-Type','Access-Control-Allow-Methods':'POST, GET, OPTIONS'});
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
  const root=urlOf(r.url),canon={};let schemaText='',q='',total=0;
  const rewriter=new HTMLRewriter()
    .on('title',{text(t){if(page.title.length<280)page.title+=t.text;}})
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
  if(rr.code!==404&&(rr.code!==200||rr.type.includes('text/html')))return {pages:[],discovered:1,warning:'robots.txt was unavailable; crawl paused.'};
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
  add(2,'Important page labels are missing',buyers.filter(p=>!p.title||!p.h1.length),p=>'Title: '+(p.title||'missing')+'; H1: '+(p.h1.join(' / ')||'missing'),'Add a distinct buyer-facing title and main heading.','Verify both in the live HTML.');
  add(2,'A linked page specifies another canonical',buyers.filter(p=>p.canonical&&p.canonical!==p.url),p=>p.canonical,'Point the source link or sitemap at the intended canonical.','Re-crawl and check source consistency.');
  add(2,'Structured data could not be parsed',good.filter(p=>p.invalidSchema),p=>p.invalidSchema+' invalid JSON-LD block(s)','Correct the JSON-LD and verify the eligible markup type separately.','Reparse the live HTML.');
  return out;
}
const status=(state,reason,data={})=>({state,reason,...data});
async function google(env,prompt,kind){
  const endpoint='https://generativelanguage.googleapis.com/v1beta/interactions';
  const maps=kind==='maps',type=maps?'google_maps':'google_search';
  try{
    const r=await outbound(endpoint,{method:'POST',signal:AbortSignal.timeout(25000),headers:{'Content-Type':'application/json','x-goog-api-key':env.GEMINI_API_KEY},body:JSON.stringify({model:MODEL,input:prompt,store:false,tools:[{type}],generation_config:{max_output_tokens:750}})});
    if(!r.ok){
      let code='';try{const j=JSON.parse(await bounded(r,12000));code=/^[A-Z_]+$/.test(j.error?.status||'')?' ('+j.error.status+')':'';}catch{}
      return status('unavailable','Gemini returned HTTP '+r.status+code+'.');
    }
    const j=JSON.parse(await bounded(r,160000));
    const blocks=(j.steps||[]).filter(s=>s.type==='model_output').flatMap(s=>s.content||[]).filter(c=>c.type==='text');
    const links=[];
    for(const cite of blocks.flatMap(c=>c.annotations||[])){
      if(cite.type!==(maps?'place_citation':'url_citation'))continue;
      try{const u=new URL(cite.url);if(u.protocol==='https:'&&!links.some(s=>s.url===u.href))links.push({url:u.href,title:cite.name||cite.title||u.href});}catch{}
    }
    if(!links.length)return status('unavailable','No '+(maps?'Google Maps':'web')+' grounding citations were returned.');
    const suggestions=maps?'':(j.steps||[]).filter(s=>s.type==='google_search_result').flatMap(s=>s.result||[]).map(s=>s.search_suggestions||'').find(Boolean)||'';
    if(!maps&&!suggestions)return status('unavailable','Google did not return the search suggestions needed to show this answer.');
    return status('measured',maps?'Google Maps-grounded listing sample; not local-pack rank.':'One Gemini web-grounded answer; not observed visibility across all AI engines.',{prompt,sources:links,model:MODEL,answer:blocks.map(c=>c.text).join('\n'),suggestions});
  }catch{return status('unavailable','The grounded lookup could not be completed.');}
}
async function backlinks(env,root){
  try{const u='https://www.getcrawly.com/api/v1/backlinks?domain='+encodeURIComponent(siteHost(root));const r=await outbound(u,{headers:{Authorization:'Bearer '+env.CRAWLY_API_KEY}});if(!r.ok){await r.body?.cancel();return status('unavailable','Crawly returned HTTP '+r.status+'.');}
    const raw=JSON.parse(await bounded(r,350000));
    const referring=raw.summary?.referring_domains??raw.referring_domains,total=raw.summary?.total_links??raw.total_links;
    if(!Number.isSafeInteger(referring)||referring<0||!Number.isSafeInteger(total)||total<0)return status('unavailable','Crawly did not return a usable backlink count.');
    const rows=raw.backlinks?.backlinks??raw.backlinks?.rows;
    const data={summary:{referring_domains:referring,total_links:total},backlinks:{backlinks:(Array.isArray(rows)?rows:[]).slice(0,10).map(row=>({source_domain:text(row.source_domain??row.domain??row.source,120),link_count:Number.isSafeInteger(row.link_count)?row.link_count:'Not reported'})).filter(row=>row.source_domain)}};
    return status('measured',total===0?'Crawly found no links in its index for this domain. Other indexes may differ.':'Crawly open-index snapshot. Not a complete census or a Google penalty verdict.',{provider:'Crawly',endpoint:'https://www.getcrawly.com/api',data});
  }catch{return status('unavailable','Backlink index response could not be read within the staging limits.');}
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
async function saveAuditLead(db,root,lead){
  const now=new Date().toISOString();
  const result=await db.prepare('INSERT INTO audit_leads (lead_id,first_requested_at,last_requested_at,website_url,website_domain,full_name,email,mobile,designation,company) VALUES (?,?,?,?,?,?,?,?,?,?) ON CONFLICT(website_domain,email) DO UPDATE SET last_requested_at=excluded.last_requested_at,website_url=excluded.website_url,full_name=excluded.full_name,mobile=excluded.mobile,designation=excluded.designation,company=excluded.company')
    .bind(crypto.randomUUID(),now,now,root.href,siteHost(root),lead.fullName,lead.email,lead.mobile,lead.designation,lead.company).run();
  if(!result.success)throw new Error('Audit contact write failed.');
}
export class AuditBudget {constructor(state){this.state=state;}async fetch(){const day=new Date().toISOString().slice(0,10);const accepted=await this.state.storage.transaction(async t=>{const last=await t.get('count');const count=last?.day===day?last.value:0;if(count>=30)return false;await t.put('count',{day,value:count+1});return true;});return new Response(null,{status:accepted?204:429});}}
export default {async fetch(request,env){const here=new URL(request.url),origin=request.headers.get('Origin');
  if(here.pathname==='/health'&&request.method==='GET')return cors(200,{ready:Boolean(env.GEMINI_API_KEY&&env.CRAWLY_API_KEY&&env.AUDIT_RATE&&env.AUDIT_BUDGET&&env.AUDIT_LEADS),leadCaptureReady:Boolean(env.AUDIT_LEADS)},origin);
  if(here.pathname!=='/audit'||origin!==ORIGIN)return cors(404,{error:'Not found.'},origin);
  if(request.method==='OPTIONS')return cors(204,null,origin);
  if(request.method!=='POST'||!(request.headers.get('Content-Type')||'').startsWith('application/json'))return cors(405,{error:'Use the staging audit form.'},origin);
  if(!env.GEMINI_API_KEY||!env.CRAWLY_API_KEY||!env.AUDIT_RATE||!env.AUDIT_BUDGET||!env.AUDIT_LEADS)return cors(503,{error:'The full staging audit is not connected yet.'},origin);
  try{const input=JSON.parse(await bounded(request,9000)),root=urlOf(input.url);const lead=auditLead(input.lead);const location=text(input.location,100),business=text(input.business,120)||siteHost(root),offer=text(input.offer,110)||'services';
    const peers=(Array.isArray(input.peers)?input.peers:[]).slice(0,6).filter(p=>p&&p.url).map((p,i)=>({url:urlOf(p.url).href,tier:i<3?'Direct':'Aspirational'}));
    if(peers.length&&(peers.length!==6||new Set([siteHost(root),...peers.map(p=>siteHost(urlOf(p.url)))]).size!==7))throw new Error('Provide three direct and three aspirational peer pages on six different domains, or leave the comparison blank.');
    if(!(await env.AUDIT_RATE.limit({key:request.headers.get('CF-Connecting-IP')||'unknown'})).success)return cors(429,{error:'Audit rate limit reached. Try again in one minute.'},origin);
    const budget=env.AUDIT_BUDGET.get(env.AUDIT_BUDGET.idFromName('staging-global'));
    if(!(await budget.fetch('https://budget.invalid/')).ok)return cors(429,{error:'The no-billing staging quota has been used for today.'},origin);
    try{await saveAuditLead(env.AUDIT_LEADS,root,lead);}catch{return cors(503,{error:'We could not save your audit request. Please try again shortly.'},origin);}
    const query='Which businesses offer '+offer+(location?' in '+location:'')+'? Cite actual web sources. Do not assume any business is a match.';
    const mapsQuery='Find the exact Google Maps business listing for '+business+' ('+siteHost(root)+') in '+location+'. Report only sourced location and listing details; distinguish similarly named results. Do not claim rank.';
    const [seo,geo,back,maps]=await Promise.all([crawl(root.href).catch(e=>({pages:[],discovered:0,warning:text(e.message)})),google(env,query,'search'),backlinks(env,root),location?google(env,mapsQuery,'maps'):Promise.resolve(status('not measured','Enter a business city for a meaningful Google Maps lookup.'))]);
    const peerReports=await Promise.all(peers.map(async p=>{try{const r=await crawl(p.url,1);return {...p,...r.pages[0],reason:r.warning};}catch(e){return {...p,state:'unavailable',reason:text(e.message,150)};}}));
    const ready=seo.pages.filter(p=>p.state==='checked');
    return cors(200,{target:root.href,observedAt:new Date().toISOString(),coverage:{discovered:seo.discovered,checked:ready.length,unavailable:seo.pages.length-ready.length,unscanned:Math.max(0,seo.discovered-seo.pages.length)},notes:[seo.warning,...(seo.warnings||[])].filter(Boolean),pages:seo.pages,findings:makeFindings(seo.pages),aeo:{state:ready.length?'measured':'unavailable',scope:'On-page answer readiness, not evidence of AI citation.',questionHeadings:ready.filter(p=>p.questions.length).map(p=>({url:p.url,headings:p.questions})),markup:ready.filter(p=>p.schema.length).map(p=>({url:p.url,types:p.schema}))},geo,backlinks:back,maps,peers:peerReports},origin);
  }catch(e){return cors(400,{error:text(e.message,170)||'Invalid audit request.'},origin);}
}};
