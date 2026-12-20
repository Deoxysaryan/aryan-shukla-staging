import json
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory
import unittest
import xml.etree.ElementTree as ET

from build_practitioner_release import (
    APEX, CASE_FILM, CASE_LINKS, CASE_PAGE_PROOF, CASE_POSTER, Page, SHARE_IMAGE, STAGING_ID, build, render,
)


ORIGIN = "https://practice-qa.scalewitharyan.com"
TEST_ID = "G-AAAAAAAAAA"
HTML = Path(__file__).with_name("practitioners.html").read_text(encoding="utf-8")


def config(html):
    return json.loads(re.search(r'id="lp-tracking-config">([^<]+)</script>', html)[1])


class PractitionerReleaseTest(unittest.TestCase):
    def test_gtm_consent_and_single_click_offline(self):
        html = render(HTML, ORIGIN, release=True, gtm_id="GTM-TEST123")
        self.assertEqual(config(html)["gtmId"], "GTM-TEST123")
        self.assertNotIn("/gtag/js", html)
        self.assertIn('href="https://scalewitharyan.com/auralis.html"', html)
        start = html[html.index("  function start()"):html.index("  function renderChoice()")]
        draft = html[html.index("  function openDraft("):html.index("  window.addEventListener('pageshow'")]
        attribution = html[html.index("  let deliveryCta"):html.index("  const priority =")]
        harness = """
const assert = require('node:assert/strict');
const window = {}, id='GTM-TEST123', canonical='https://example.test/', source='test', qa=false;
let opens=0, allowPopup=false;
const handoffs=[];
window.open=(url,target)=>{
  opens++; assert.equal(url,'about:blank'); assert.equal(target,'_blank');
  if(!allowPopup) return null;
  const popup={opener:window, document:{body:{append(){}},createElement:()=>({
    click(){assert.equal(popup.opener,null); assert.equal(this.referrerPolicy,'no-referrer');
      assert.equal(this.rel,'noopener noreferrer'); assert.equal(this.target,'_self');
      handoffs.push(this.href);}
  })}};
  return popup;
};
const form={action:'https://example.invalid/'}, scripts=[], redirects=[];
const delivery={value:''};
const links=['inhouse','team'].map(delivery=>({dataset:{delivery},
  addEventListener(type,fn){assert.equal(type,'click');this.click=fn;}}));
const document={createElement:()=>({}), head:{append:s=>scripts.push(s)},
  querySelectorAll:s=>{assert.equal(s,'[data-delivery]');return links;}};
let reloads=0;
const location={assign:s=>redirects.push(s), reload:()=>reloads++};
let host=true, gpc=false, choice='', enabled=false, configured=false, opening=false;
let now=0;
const timers=new Map();
function setTimeout(fn, delay) { const key=Symbol(); timers.set(key,[now+delay,fn]); return key; }
function clearTimeout(key) { timers.delete(key); }
function advance(ms) {
  const end=now+ms;
  while(timers.size) {
    const [key,[at,fn]]=[...timers].sort((a,b)=>a[1][0]-b[1][0])[0];
    if(at>end) break;
    now=at; timers.delete(key); fn();
  }
  now=end;
}
"""
        checks = """
start(); choice='yes'; gpc=true; start(); gpc=false; host=false; start();
assert.equal(scripts.length,0); openDraft('private','hero'); assert.equal(window.dataLayer,undefined);
assert.equal(redirects.length,1); assert.equal(timers.size,0);
assert.equal(opens,0);
host=true; opening=false; start(); start(); assert.equal(scripts.length,1);
assert.ok(scripts[0].src.endsWith('/gtm.js?id='+id));
openDraft('private','hero'); openDraft('private','hero');
const clicks=window.dataLayer.filter(x=>x.event==='whatsapp_click');
assert.equal(clicks.length,1); assert.ok(!JSON.stringify(clicks).includes('private'));
assert.equal(clicks[0].transport_type,'beacon');
function checkAttribution(route,cta,variant) {
  const e=window.dataLayer.at(-1);
  assert.deepEqual([e.delivery_route,e.delivery_cta,e.cta_variant],[route,cta,variant]);
}
checkAttribution('unspecified','none','hero');
advance(1200); assert.equal(redirects.length,1);
clicks[0].eventCallback(); clicks[0].eventCallback();
advance(149); assert.equal(redirects.length,1);
advance(1); assert.equal(redirects.length,2);
advance(2000); assert.equal(redirects.length,2);
opening=false; delivery.value='team'; openDraft('private','guided');
checkAttribution('team','none','guided');
advance(1999); assert.equal(redirects.length,2);
advance(1); assert.equal(redirects.length,3);
window.dataLayer.at(-1).eventCallback(); advance(2000);
assert.equal(redirects.length,3);
allowPopup=true; opening=false;
links[0].click(); links[1].click(); delivery.value='inhouse';
const before=window.dataLayer.length;
openDraft('private','hero'); openDraft('private','hero');
assert.equal(handoffs.length,1); assert.equal(window.dataLayer.length,before+1);
checkAttribution('inhouse','team','hero');
assert.equal(new URL(handoffs[0]).searchParams.get('text').startsWith('private'),true);
window.dataLayer.at(-1).eventCallback(); advance(2500);
assert.equal(redirects.length,3);
links[0].click(); delivery.value='';
openDraft('retry','guided'); assert.equal(handoffs.length,2);
checkAttribution('unspecified','inhouse','guided');
assert.equal(window.dataLayer.length,before+2);
stop(); assert.equal(enabled,false); assert.equal(reloads,1);
"""
        subprocess.run(["node", "-"], input=harness + attribution + start + draft + checks,
                       text=True, check=True)

    def test_gtm_preview_and_invalid_configuration(self):
        self.assertNotIn("GTM-TEST123", render(HTML, ORIGIN, gtm_id="GTM-TEST123"))
        for measurement, container in [(TEST_ID, "GTM-TEST123"), ("", "GTM-bad?")]:
            with self.assertRaises(ValueError):
                render(HTML, ORIGIN, release=True, measurement_id=measurement, gtm_id=container)

    def test_preview_is_noindex_without_analytics(self):
        html = render(HTML, ORIGIN, measurement_id=TEST_ID)
        self.assertIn('name="robots" content="noindex, follow"', html)
        self.assertEqual(config(html)["measurementId"], "")
        self.assertIn('rel="canonical" href="' + ORIGIN + '/"', html)
        self.assertIn('property="og:url" content="' + ORIGIN + '/"', html)
        self.assertNotIn(STAGING_ID, html)

    def test_release_is_indexable_and_host_bound(self):
        html = render(HTML, ORIGIN, release=True, measurement_id=TEST_ID)
        self.assertEqual(config(html), {
            "measurementId": TEST_ID, "origin": ORIGIN, "pathname": "/",
            "storageKey": "swa-practitioner-live-analytics", "cookiePath": "/", "qa": False,
        })
        self.assertIn('content="index, follow, max-image-preview:large"', html)
        self.assertNotIn("on this staging page", html)
        self.assertNotIn("deoxysaryan.github.io", html)
        for case in CASE_LINKS:
            self.assertIn(f'href="{APEX}{case}"', html)
        schema = json.loads(re.search(r'type="application/ld\+json">(.*?)</script>', html)[1])
        self.assertEqual(schema["url"], ORIGIN + "/")

    def test_refuses_unapproved_origin_and_staging_measurement(self):
        for origin in ("https://scalewitharyan.com", "https://www.scalewitharyan.com",
                       "https://unrelated.com", ORIGIN + "/extra"):
            with self.subTest(origin=origin), self.assertRaises(ValueError):
                render(HTML, origin)
        for measurement in ("", STAGING_ID):
            with self.subTest(measurement=measurement), self.assertRaises(ValueError):
                render(HTML, ORIGIN, release=True, measurement_id=measurement)

    def test_bundle_sitemap_robots_and_asset_closure(self):
        with TemporaryDirectory() as tmp:
            parent = Path(tmp)
            src = parent / "source"
            src.mkdir()
            (src / "practitioners.html").write_text(HTML, encoding="utf-8")
            for name in Page(HTML).assets | {SHARE_IMAGE, CASE_FILM, CASE_POSTER, CASE_PAGE_PROOF, "nng-launch-in-action.vtt"}:
                asset = src / name
                asset.parent.mkdir(parents=True, exist_ok=True)
                asset.write_bytes(b"asset fixture")
            preview, release = parent / "preview", parent / "release"
            build(src, preview, ORIGIN)
            build(src, release, ORIGIN, release=True, measurement_id=TEST_ID)
            self.assertFalse((preview / "sitemap.xml").exists())
            self.assertIn("X-Robots-Tag", (preview / ".htaccess").read_text())
            self.assertIn(ORIGIN + "/sitemap.xml", (release / "robots.txt").read_text())
            locs = ET.parse(release / "sitemap.xml").findall(".//{*}loc")
            self.assertEqual([loc.text for loc in locs], [ORIGIN + "/"])
            self.assertIn(ORIGIN + "%{REQUEST_URI}", (release / ".htaccess").read_text())
            self.assertNotIn("X-Robots-Tag", (release / ".htaccess").read_text())
            self.assertEqual((release / SHARE_IMAGE).read_bytes(), b"asset fixture")
            self.assertTrue((release / CASE_FILM).exists())
            self.assertTrue((release / CASE_POSTER).exists())
            self.assertTrue((release / CASE_PAGE_PROOF).exists())
            self.assertNotIn(f'src="{CASE_FILM}"', (release / "index.html").read_text().replace('data-src="', 'lazy-asset="').replace('href="', 'link="'))
            (src / CASE_FILM).unlink()
            with self.assertRaisesRegex(ValueError, "Missing or invalid source asset"):
                build(src, parent / "missing-video", ORIGIN)


if __name__ == "__main__":
    unittest.main()
