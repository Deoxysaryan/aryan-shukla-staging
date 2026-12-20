"""Build only the practitioner LP. Never publish or change DNS."""

import argparse
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import shutil
from urllib.parse import urlsplit
import xml.etree.ElementTree as ET


ROOT = Path(__file__).resolve().parent
APEX = "https://scalewitharyan.com/"
STAGING_ID = "G-ZQBWMLHDPV"
APEX_ID = "G-G5MG85MECB"
SHARE_IMAGE = "img/nng.jpg"
CASE_FILM = "nng-launch-in-action.mp4"
CASE_POSTER = "nng-one-launch-plan.webp"
CASE_PAGE_PROOF = "life-map-page-proof.jpg"
CASE_LINKS = {"auralis.html", "mamabefit.html", "destination-pick.html", "rido-sports.html", "the-everyman.html"}


class Page(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.assets = set()
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        candidates = [attrs.get(key, "") for key in ("src", "href", "poster", "data-src")]
        candidates.extend(chunk.strip().split()[0] for chunk in attrs.get("srcset", "").split(",")
                          if chunk.strip())
        for value in candidates:
            if value.startswith("img/") or value in {CASE_FILM, CASE_POSTER, CASE_PAGE_PROOF, "nng-life-map-casebook.pdf"}:
                path = urlsplit(value).path
                if ".." in Path(path).parts or Path(path).is_absolute():
                    raise ValueError(f"Invalid asset path: {path}")
                self.assets.add(path)


def once(html, pattern, new):
    updated, count = re.subn(pattern, lambda _: new, html)
    if count != 1:
        raise ValueError(f"Expected one match for {pattern}, found {count}")
    return updated


def validate_origin(origin):
    url = urlsplit(origin)
    name = url.hostname or ""
    if (url.scheme != "https" or url.netloc != name or url.path not in ("", "/")
            or url.query or url.fragment
            or not re.fullmatch(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.scalewitharyan\.com", name)
            or name == "www.scalewitharyan.com"):
        raise ValueError("Use the confirmed HTTPS practitioner subdomain, without a path.")
    return f"https://{name}"


def render_gtm(html):
    html = once(html, re.escape("  document.querySelectorAll('[data-delivery]')"),
                "  let deliveryCta = 'none';\n  document.querySelectorAll('[data-delivery]')")
    html = once(html, re.escape("    delivery.value = link.dataset.delivery;"),
                "    delivery.value = link.dataset.delivery;\n"
                "    if (['inhouse','team'].includes(delivery.value)) deliveryCta = delivery.value;")
    html = once(html, r"const id = tracking\.measurementId;", "const id = tracking.gtmId;")
    html = once(html, r"    window\['ga-disable-' \+ id\] = false;", "")
    html = once(html, r"    send\('js',[\s\S]*?ignore_referrer:true \}\);",
                "    window.dataLayer.push({'gtm.start': Date.now(), event:'gtm.js'});")
    html = once(html, r"/gtag/js\?id=", "/gtm.js?id=")
    html = once(html, r"    send\('event', 'page_view',[\s\S]*?\}\);", "")
    html = once(html, r"    window\['ga-disable-' \+ id\] = true;[\s\S]*?\n    \}",
                "    if (configured) location.reload();")
    html = once(html, r"    if \(!enabled \|\| gpc\)[\s\S]*?setTimeout\(go,300\);",
                """    if (!host || !enabled || gpc || choice !== 'yes') { go(); return; }
    // Open during the trusted tap. Detach the opener before any external navigation.
    let popup;
    try {
      popup = window.open('about:blank', '_blank');
      if (popup && !popup.closed) {
        popup.opener = null;
        if (popup.opener !== null) throw new Error('Could not detach opener');
        const link = popup.document.createElement('a');
        link.href = url.href;
        link.target = '_self';
        link.rel = 'noopener noreferrer';
        link.referrerPolicy = 'no-referrer';
        popup.document.body.append(link);
        link.click();
        setTimeout(() => { opening = false; }, 900);
      } else { popup = null; }
    } catch {
      if (popup) popup.close();
      popup = null;
    }
    const deadline = popup ? null : setTimeout(go, 2000);
    let flushing = false;
    const afterTags = () => {
      if (popup || flushing || redirected) return;
      flushing = true;
      setTimeout(() => { clearTimeout(deadline); go(); }, 150);
    };
    window.dataLayer.push({event:'whatsapp_click', page_location:canonical,
      source_bucket:source, cta_variant:route, enquiry_ref:ref, transport_type:'beacon',
      delivery_route:['inhouse','team'].includes(delivery.value) ? delivery.value : 'unspecified',
      delivery_cta:deliveryCta,
      eventCallback:afterTags, eventTimeout:1850});""")
    return html


def render(html, origin, *, release=False, measurement_id="", gtm_id=""):
    origin = validate_origin(origin)
    if gtm_id and (measurement_id or not re.fullmatch(r"GTM-[A-Z0-9]+", gtm_id)):
        raise ValueError("Supply a valid GTM container ID without a measurement ID.")
    if release and not gtm_id and (not re.fullmatch(r"G-[A-Z0-9]{10}", measurement_id)
                    or measurement_id in {STAGING_ID, APEX_ID}):
        raise ValueError("A release requires a separate, verified practitioner GA4 measurement ID.")
    canonical = origin + "/"
    tracking = {"measurementId": measurement_id if release else "", "origin": origin,
                "pathname": "/", "storageKey": "swa-practitioner-live-analytics",
                "cookiePath": "/", "qa": False}
    robots = "index, follow, max-image-preview:large" if release else "noindex, follow"
    html = once(html, r'<meta name="robots" content="[^"]*">',
                f'<meta name="robots" content="{robots}">\n'
                f'<link rel="canonical" href="{canonical}">\n'
                f'<meta property="og:url" content="{canonical}">')
    html = once(html, r'<meta property="og:image" content="[^"]*">',
                f'<meta property="og:image" content="{canonical}{SHARE_IMAGE}">')
    blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)
    if len(blocks) != 1:
        raise ValueError("Expected exactly one Service schema block.")
    schema = json.loads(blocks[0])
    if schema.get("@type") != "Service":
        raise ValueError("Expected Service schema.")
    schema.update(url=canonical, **{"@id": canonical + "#marketing-service"})
    html = once(html, r'<script type="application/ld\+json">[\s\S]*?</script>',
                '<script type="application/ld+json">' + json.dumps(schema) + '</script>')
    config = '<script type="application/json" id="lp-tracking-config">'
    if release and gtm_id:
        tracking["gtmId"] = gtm_id
    html = once(html, re.escape(config) + r'[\s\S]*?</script>',
                config + json.dumps(tracking, separators=(",", ":")) + '</script>')
    if release:
        if gtm_id:
            html = render_gtm(html)
        html = once(html, r"on this staging page", "on this page")
    for case in CASE_LINKS:
        if f'href="{case}"' not in html:
            raise ValueError(f"Missing expected case link: {case}")
        html = html.replace(f'href="{case}"', f'href="{APEX}{case}"')
    return html


def build(source, output, origin, *, release=False, measurement_id="", gtm_id=""):
    source, output = Path(source).resolve(), Path(output).resolve()
    if source == output or source in output.parents or output.exists():
        raise ValueError("Choose a new output directory outside the repo.")
    origin = validate_origin(origin)
    html = render((source / "practitioners.html").read_text(encoding="utf-8"),
                  origin, release=release, measurement_id=measurement_id, gtm_id=gtm_id)
    assets = Page(html).assets | {SHARE_IMAGE, CASE_FILM, CASE_POSTER, CASE_PAGE_PROOF, "nng-launch-in-action.vtt"}
    for name in sorted(assets):
        asset = source / name
        if not asset.is_file() or source not in asset.resolve().parents:
            raise ValueError(f"Missing or invalid source asset: {name}")
    output.mkdir(parents=True)
    (output / "index.html").write_text(html, encoding="utf-8")
    for name in sorted(assets):
        target = output / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source / name, target)
    robots_text = "User-agent: *\nAllow: /\n"
    if release:
        endpoint = (ROOT / "enquiry.php.in").read_text(encoding="utf-8")
        (output / "enquiry.php").write_text(once(endpoint, "__RELEASE_ORIGIN__", origin),
                                            encoding="utf-8")
        root = ET.Element("urlset", xmlns="http://www.sitemaps.org/schemas/sitemap/0.9")
        ET.SubElement(ET.SubElement(root, "url"), "loc").text = origin + "/"
        ET.ElementTree(root).write(output / "sitemap.xml", encoding="utf-8", xml_declaration=True)
        robots_text += f"Sitemap: {origin}/sitemap.xml\n"
    (output / "robots.txt").write_text(robots_text, encoding="utf-8")
    rules = [
        "RewriteEngine On",
        "RewriteCond %{HTTPS} !=on",
        f"RewriteRule ^ {origin}%{{REQUEST_URI}} [R=301,L,NE]",
        r"RewriteCond %{THE_REQUEST} \s/+(?:index|practitioners)\.html[?\s] [NC]",
        r"RewriteRule ^(?:index|practitioners)\.html$ / [R=301,L,NC]",
    ]
    if not release:
        rules += ["<IfModule mod_headers.c>", '  Header always set X-Robots-Tag "noindex, follow"',
                  "</IfModule>"]
    (output / ".htaccess").write_text("\n".join(rules) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("origin", help="Confirmed HTTPS practitioner subdomain")
    parser.add_argument("output", type=Path, help="New directory outside the repo")
    parser.add_argument("--release", action="store_true", help="Build an indexable package; does not deploy")
    ids = parser.add_mutually_exclusive_group()
    ids.add_argument("--measurement-id", default="", help="Dedicated GA4 measurement ID")
    ids.add_argument("--gtm-id", default="", help="Production GTM container instead of direct GA4")
    args = parser.parse_args()
    try:
        build(ROOT, args.output, args.origin, release=args.release,
              measurement_id=args.measurement_id, gtm_id=args.gtm_id)
    except (ValueError, OSError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
