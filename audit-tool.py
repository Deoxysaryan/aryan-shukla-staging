"""Read-only public HTML audit for the staging GitHub Action."""
import ipaddress, json, os, re, socket, subprocess, tempfile, time
from collections import deque
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urljoin, urlsplit, urlunsplit
from xml.etree import ElementTree
from bs4 import BeautifulSoup
from protego import Protego

BOT = 'ScaleWithAryanAudit'
SEED = 'https://scalewitharyan.com/'
PEERS = ['https://www.thedico.in/services/fractional-cmo-india','https://shubhamverma.in/services/fractional-cmo/',
         'https://upgrowth.in/services/fractional-cmo-services-for-startups/',
         'https://www.webfx.com/portfolio/case-studies/reynolds/','https://www.growthramp.io/client-results',
         'https://www.demandcurve.com/growth-program']
def clean(value, cap=230):
    return ' '.join((value or '').split())[:cap]
def norm(value):
    if not value or len(value)>900 or re.search(r'[\x00-\x20\\]', value):
        raise ValueError('Invalid public URL')
    p=urlsplit(value if '://' in value else 'https://'+value)
    h=(p.hostname or '').lower().encode('idna').decode()
    if p.scheme!='https' or p.username or p.password or p.port not in (None,443) or not re.fullmatch(r'(?:[a-z0-9][a-z0-9-]{0,62}\.)+[a-z][a-z0-9-]{1,61}',h) or h.endswith(('.local','.internal','.test','.localhost')):
        raise ValueError('Use public HTTPS addresses only')
    return urlunsplit(('https',h,p.path or '/','',''))
def host(url):
    return urlsplit(url).hostname.removeprefix('www.')
def link(base,value):
    if not value or value.startswith(('#','mailto:','tel:','javascript:','data:')):
        return None
    try:return norm(urljoin(base,value))
    except ValueError:return None
def address(name):
    all_ips=[ipaddress.ip_address(x[4][0]) for x in socket.getaddrinfo(name,443,type=socket.SOCK_STREAM)]
    if not all_ips or any(not i.is_global or i.is_multicast or getattr(i,'ipv4_mapped',None) for i in all_ips):
        raise ValueError('Non-public destination')
    return str(next((i for i in all_ips if i.version==4),all_ips[0]))
def fetch(url):
    origin=host(url)
    with tempfile.TemporaryDirectory() as temp:
        h,b=Path(temp)/'headers',Path(temp)/'body'
        for _ in range(5):
            name=urlsplit(url).hostname
            ip=address(name)
            target='['+ip+']' if ':' in ip else ip
            result=subprocess.run(['/usr/bin/curl','-q','-sS','--noproxy','*','--proto','=https','--connect-timeout','4',
                '--max-time','7','--max-filesize','2000000','--resolve',f'{name}:443:{target}',
                '-A',BOT,'-D',str(h),'-o',str(b),'-w','%{http_code}','--',url],capture_output=True,text=True,timeout=9)
            if result.returncode: raise ValueError('Fetch failed, timed out or exceeded the size limit')
            status=int(result.stdout)
            headers={}
            for line in h.read_text(errors='replace').splitlines():
                if line.startswith('HTTP/'): headers={}
                elif ':' in line:
                    k,v=line.split(':',1);k=k.lower();headers[k]=(', '.join(filter(None,[headers.get(k),v.strip()])))
            if status in (301,302,303,307,308) and headers.get('location'):
                next_url=norm(urljoin(url,headers['location']))
                if host(next_url)!=origin: raise ValueError('Redirect leaves the supplied site')
                url=next_url;continue
            return status,url,headers,b.read_bytes()
    raise ValueError('Too many redirects')
def is_page(url):
    path=urlsplit(url).path
    return not path.lower().startswith(('/api/','/admin/','/wp-admin/','/wp-login','/cdn-cgi/')) and ('.' not in path.rstrip('/').rsplit('/',1)[-1] or path.lower().endswith(('.html','.htm','.php')))
def parse(url, headers, body):
    doc=BeautifulSoup(body,'html.parser'); main=doc.find('main') or doc.body or doc
    title=clean(doc.title.get_text(' ')) if doc.title else ''
    if re.search(r'^(just a moment|attention required|access denied|verify you are human)',title,re.I): raise ValueError('Challenge page, not site content')
    h1=main.find('h1'); heads=[clean(h.get_text(' ')) for h in main.select('h1,h2,h3,h4,summary')]
    anchors=[clean(a.get_text(' ') or a.get('aria-label')) for a in main.select('a,button') if not a.find_parent('nav')]
    pick=lambda items,pattern: next((x for x in items if len(x)<=112 and 'template' not in x.lower() and re.search(pattern,x,re.I)),'')
    canon=doc.select_one('link[rel=canonical][href]'); desc=doc.select_one('meta[name=description]')
    return dict(title=title,heading=clean(h1.get_text(' ')) if h1 else '',description=clean(desc.get('content')) if desc else '',
      canonical=urljoin(url,canon['href']) if canon else '',robots=', '.join([a.get('content','') for a in doc.select('meta[name=robots],meta[name=googlebot]')]+[headers.get('x-robots-tag','')]).strip(', '),
      schema=len(doc.select('script[type="application/ld+json"]')),
      action=pick(anchors,r'^(book|enquire|contact|discuss|apply|schedule|request a quote|talk to)\b'),
      proof=pick(heads+anchors,r'case stud|client results|what clients say|testimonial|track record|^before |^after '),
      delivery=pick(heads,r'how (it|we) work|what (you get|we deliver)|deliverables|90 days|course syllabus|weekly review'),
      question=pick(heads,r'\?|frequently asked questions|\bfaq\b'),
      links=list(dict.fromkeys(v for a in doc.select('a[href]') if (v:=link(url,a['href'])) and host(v)==host(url) and is_page(v))))
def scan(site, limit):
    origin='https://'+urlsplit(site).hostname+'/'
    rows=[];warnings=[];found={site:'Submitted URL'};checked=set(); sitemaps=set(); end=time.monotonic()+52
    try:
        rs,_,rh,rb=fetch(origin+'robots.txt')
        if rs not in (200,404) or (rs==200 and 'html' in rh.get('content-type','')): raise ValueError('robots.txt is not accessible as text')
        rules=Protego.parse(rb.decode(errors='replace') if rs==200 else '')
    except (ValueError,OSError,subprocess.TimeoutExpired) as exc:
        return rows,dict(Discovered=1,Checked=0,Unavailable=1,Unscanned=0),['Crawl paused: '+clean(str(exc))]
    if limit>1:
        q=deque(s for declared in rules.sitemaps if (s:=link(site,declared)) and host(s)==host(site))
        if not q:q.append(origin+'sitemap.xml')
        touched=set()
        while q and len(touched)<4 and time.monotonic()<end:
            u=q.popleft()
            if u in touched:continue
            touched.add(u)
            try:
                ss,_,_,sb=fetch(u)
                if ss!=200 or b'<!DOCTYPE' in sb.upper(): raise ValueError('Sitemap unavailable or not supported')
                xml=ElementTree.fromstring(sb)
                if xml.tag.endswith('sitemapindex'):
                    q.extend(v for x in xml.findall('{*}sitemap/{*}loc')[:4] if (v:=link(u,x.text)) and host(v)==host(site))
                for x in xml.findall('{*}url/{*}loc')[:250]:
                    v=link(u,x.text)
                    if v and host(v)==host(site) and is_page(v):
                        sitemaps.add(v);found[v]='Sitemap'
            except (ValueError,OSError,ElementTree.ParseError,subprocess.TimeoutExpired) as exc:
                warnings.append('Sitemap not read: '+u+' · '+clean(str(exc)))
    while len(checked)<limit and time.monotonic()<end:
        url=next((u for u in found if u not in checked),None)
        if not url:break
        checked.add(url);row=dict(url=url,source=found[url]);rows.append(row)
        if not rules.can_fetch(url,BOT):row['state']='Blocked by robots.txt';continue
        try:
            code,final,h,b=fetch(url);row['code']=code
            if code!=200 or 'html' not in h.get('content-type',''):
                row['state']=f'HTTP {code}' if code!=200 else 'Not HTML';continue
            parsed=parse(final,h,b)
            for u in parsed.pop('links') if limit>1 else []:
                if len(found)<250:found.setdefault(u,url)
            parsed.pop('links',None)
            row.update(parsed,state='Checked' if final==url else 'Checked after redirect',final=final)
        except (ValueError,OSError,subprocess.TimeoutExpired) as exc:row['state']=clean(str(exc))
    ok=sum(r['state'].startswith('Checked') for r in rows)
    return rows,dict(Discovered=len(found),Checked=ok,Unavailable=len(checked)-ok,Unscanned=len(found)-len(checked)),warnings

def rank(rows,peers):
    items=[]
    def add(level,title,rows,key,fix,retest):
        items.append(dict(priority=level,title=title,evidence=[dict(url=r['url'],observation=(r.get(key) or r['state'])) for r in rows],fix=fix,retest=retest))
    bad=[r for r in rows if r.get('code') in (404,410)]
    if bad:add('Fix first','Listed or linked pages return 404/410',bad,'state','Correct the source link, restore the page, or redirect it only to a relevant replacement.','Re-fetch the listed URLs.')
    good=[r for r in rows if r['state'].startswith('Checked')]
    blocked=[r for r in good if r['source']=='Sitemap' and re.search(r'\b(noindex|none)\b',r['robots'],re.I)]
    if blocked:add('Fix first','A sitemap page has a noindex instruction',blocked,'robots','Confirm its intended job, then align its sitemap inclusion and indexing directive.','Read the live header and HTML and compare to the intended scope.')
    alias=[r for r in good if r['canonical'] and r['canonical']!=r['final']]
    if alias:add('Fix next','Links or sitemap entries point to an alias',alias,'canonical','Point the source links at the preferred URL. Redirect an alias only if it has no separate purpose.','Check the source links and confirm the canonical target returns HTTP 200.')
    blank=[r for r in good if not r['title'] and not re.search('noindex',r['robots'],re.I)]
    if blank:add('Fix next','Search pages lack titles',blank,'state','Add a plain, distinct title matching the buyer intent on each page.','Re-fetch the HTML and confirm each unique title.')
    hits=[p for p in peers if p['tier']=='Direct' and p.get('delivery')]
    if good and not any(r['delivery'] for r in good) and hits:
        add('Review manually','Make ownership and deliverables easier to find',[{**good[0],'delivery':'No specific delivery heading detected on the observed entry page. Review the live copy before changing it.'}]+hits,'delivery','Direct peers show a labelled delivery section. Show what the founder gets and who runs it on the most relevant offer page.','Verify the section in the rendered page and compare equivalent offers.')
    return items

def main():
    inputs=[os.environ.get(k,'').strip() for k in ('SITE','DIRECT_1','DIRECT_2','DIRECT_3','ASPIRE_1','ASPIRE_2','ASPIRE_3')]
    custom=any(inputs)
    if custom and not all(inputs):raise SystemExit('Provide all seven public HTTPS URLs, or none for the benchmark.')
    site,*peer_urls=[norm(u) for u in (inputs if custom else [SEED,*PEERS])]
    if len({host(u) for u in [site,*peer_urls]})!=7:raise SystemExit('Provide seven distinct sites.')
    with ThreadPoolExecutor(max_workers=4) as pool:
        target=pool.submit(scan,site,30); work=[pool.submit(scan,u,1) for u in peer_urls]
        pages,coverage,warnings=target.result();peers=[]
        for i,job in enumerate(work):
            p,_,w=job.result();v=p[0] if p else dict(url=peer_urls[i],state='; '.join(w) or 'Unavailable')
            peers.append({**v,'tier':'Direct' if i<3 else 'Aspirational'})
    data=dict(site=site,scanned_at=datetime.now(timezone.utc).isoformat(),run_url=f"https://github.com/{os.environ['GITHUB_REPOSITORY']}/actions/runs/{os.environ['GITHUB_RUN_ID']}",
              coverage=coverage,warnings=warnings,pages=pages,peers=peers,findings=rank(pages,peers))
    Path('audit-tool-custom.json' if custom else 'audit-tool-report.json').write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
    print('Coverage:',coverage)
    for p in peers: print(p['tier'],p['url'],p['state'])
if __name__=='__main__':main()
