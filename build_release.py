"""Build into a new directory outside the staging checkout. Never deploy automatically."""
from pathlib import Path
from urllib.parse import urlsplit
import json
import os
import re
import shutil
import sys
import xml.etree.ElementTree as ET

root = Path(__file__).resolve().parent
preview = sys.argv[-1:] == ['--preview']
host, target = sys.argv[1:-1] if preview else sys.argv[1:]
robots = 'noindex' if preview else 'index,follow,max-image-preview:large'
origin = urlsplit(host)
staging = 'https://deoxysaryan.github.io/aryan-shukla-staging/'
if (origin.scheme != 'https' or origin.hostname != origin.netloc or not origin.hostname
        or origin.path not in ('', '/') or origin.query or origin.fragment
        or origin.hostname.endswith('.github.io')):
    raise SystemExit('Provide the confirmed production HTTPS origin without a path')
base = host.rstrip('/') + '/'
out = Path(target).resolve()
if root in out.parents:
    raise SystemExit('Use a new directory outside the staging repository')
out.mkdir()
urls = ET.Element('urlset', xmlns='http://www.sitemaps.org/schemas/sitemap/0.9')
default_id = 'G-G5MG85MECB' if origin.hostname == 'scalewitharyan.com' else ''
measurement = os.getenv('GA4_MEASUREMENT_ID', default_id)
if measurement and not re.fullmatch(r'G-[A-Z0-9]{10}', measurement):
    raise SystemExit('Invalid GA4 measurement ID')
def analytics(html):
    html = re.sub(r"""<script\b[^>]*\bsrc=["'](?:\./|/)?metrics\.js(?:\?[^"']*)?["'][^>]*>\s*</script>""", '', html, flags=re.I)
    ga = f' data-ga="{measurement}"' if measurement and default_id and not preview else ''
    marker = '</body>' if '</body>' in html else '</html>'
    return html.replace(marker, f'<script src="/metrics.js?v=51"{ga} defer></script>{marker}', 1)

shutil.copy2(root / 'metrics.js', out)
extras = {'privacy.html', '404.html', 'terms.html'}
pages = sorted(p for p in root.glob('*.html') if p.name not in extras)
if origin.hostname == 'scalewitharyan.com':
    pages = [p for p in pages if p.name not in {'practitioners.html', 'casebook-print.html'}]
for extra in extras:
    content = (root / extra).read_text().replace(staging, base)
    content = re.sub(r'(href|src)="(?:\./)?(?=[\w.-]+(?:\.html|\.css|\.js|/))', r'\1="/', content)
    (out / extra).write_text(analytics(content))
if not preview:
    shutil.copy2(root / '.htaccess', out)
assert len(pages) == 15
for page in pages:
    url = base if page.name == 'index.html' else base + page.name
    html = page.read_text().replace(staging, base)
    html = html.replace('href="index.html"', 'href="/"').replace('href="index.html#', 'href="/#')
    html = html.replace('<meta name="robots" content="noindex">',
                        f'<link rel="canonical" href="{url}">\n<meta name="robots" content="{robots}">')
    assert ('noindex' in html) == preview and html.count('rel="canonical"') == 1
    assert f'property="og:url" content="{url}"' in html
    data = json.loads(html.split('application/ld+json">')[1].split('</script>')[0])
    assert data['@graph'][-1]['url'] == url
    (out / page.name).write_text(analytics(html))
    ET.SubElement(ET.SubElement(urls, 'url'), 'loc').text = url
for name in ['img','media']:
    shutil.copytree(root / name, out / name)
for name in ['appearance.js','appearance.css','site.css','cases.css','ai-lab.css','site.js','ai-reels.js','pixel.css','pixel.js','reading.css']:
    shutil.copy2(root / name, out / name)
ET.ElementTree(urls).write(out / 'sitemap.xml', encoding='utf-8', xml_declaration=True)
(out / 'robots.txt').write_text(f'User-agent: *\nAllow: /\nSitemap: {base}sitemap.xml\n')
if not preview and origin.hostname == 'scalewitharyan.com':
    shutil.copyfile(root / 'backend/apex-enquiry.php.in', out / 'enquiry.php')
