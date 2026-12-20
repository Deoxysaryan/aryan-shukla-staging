import json
import os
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
    def test_email_receipt_event(self):
        html = render(HTML, ORIGIN, release=True, gtm_id="GTM-TEST123")
        handler = html.split("target.addEventListener('submit', async event => {")[1].split(
            "\n    });")[0]
        self.assertEqual(html.count("email_enquiry_submitted"), handler.count("email_enquiry_submitted"))
        script = """
const assert=require('node:assert/strict'), prod='https://practitioners.scalewitharyan.com';
const tracking={origin:prod, qa:false, gtmId:'GTM-TEST123'}, location={origin:prod};
let host=true, enabled=true, choice='yes', gpc=false, saved='yes', code='accepted', ok=true, status=202;
const navigator={globalPrivacyControl:false}, localStorage={getItem:()=>saved}, key='consent';
const events=[], window={dataLayer:events}, result={}, submit={}, email={value:'secret@example.test'};
const target={reportValidity:()=>true, querySelector:()=>email, elements:{company_url:{value:''}}};
const offer=email, need=email, delivery=email, profile=()=>email.value;
const fetch=async()=>({status,json:async()=>({ok,code})});
const event={isTrusted:true,preventDefault(){}};
async function run(){""" + handler + """
}
(async()=>{
await run(); assert.deepEqual(events.splice(0),[{event:'email_enquiry_submitted'}]);
status=200; await run(); status=503; await run(); status=202;
code='unconfirmed'; await run(); code='accepted'; ok=false; await run(); ok=true;
saved='no'; await run(); assert.equal(result.textContent,'Enquiry submitted.'); saved='yes';
enabled=false; await run(); enabled=true; navigator.globalPrivacyControl=true; await run();
navigator.globalPrivacyControl=false; location.origin='https://example.test'; await run();
assert.equal(events.length,0);
})().catch(e=>{console.error(e);process.exitCode=1});
"""
        subprocess.run(["node", "-"], input=script, text=True, check=True)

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
            self.assertFalse((preview / "enquiry.php").exists())
            self.assertIn("const LP_ORIGIN = '" + ORIGIN + "';", (release / "enquiry.php").read_text())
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


    def test_endpoint_offline(self):
        endpoint = Path(__file__).with_name("enquiry.php.in").read_text().replace("__RELEASE_ORIGIN__", ORIGIN)
        checks = r"""
$s=['REQUEST_METHOD'=>'POST','HTTPS'=>'on','HTTP_HOST'=>substr(LP_ORIGIN,8),
    'HTTP_ORIGIN'=>LP_ORIGIN,'CONTENT_TYPE'=>'application/json','REMOTE_ADDR'=>'192.0.2.1'];
$raw=json_encode(['email'=>'person@example.test','offer'=>'Astrology','priority'=>'Bookings',
                  'delivery'=>'team','note'=>'Reply please','profile'=>'','company_url'=>'']);
$sent=0;
$send=function($to,$subject,$body,$headers) use (&$sent) {
    $sent++;
    assert($to==='marketing@scalewitharyan.com' && !str_contains($headers,'example.test'));
    assert(str_contains(base64_decode($body),'person@example.test'));
    return true;
};
$yes=fn()=>true;
foreach ([['HTTP_HOST','bad.test',403],['HTTP_ORIGIN','',403],['HTTPS','off',403],
          ['REQUEST_METHOD','GET',405],['CONTENT_TYPE','text/plain',415]] as [$k,$v,$e])
    assert(lpSubmit([$k=>$v]+$s,$raw,$yes,$send)[0]===$e);
foreach (['{}', '{"email":[]}', '{"email":"not-an-email"}',
          '{"email":"a@b.test","company_url":"filled"}','{"email":"a@b.test","bcc":"test"}'] as $bad)
    assert(lpSubmit($s,$bad,$yes,$send)[0]===422);
assert(lpSubmit($s,'{',$yes,$send)[0]===400);
assert(lpSubmit($s,str_repeat('a',16385),$yes,$send)[0]===413);
assert(lpSubmit($s,$raw,fn()=>false,$send)[0]===429 && $sent===0);
assert(lpSubmit($s,$raw,$yes,fn()=>false)===[503,'mail_unavailable']);
assert(lpSubmit($s,$raw,$yes,$send)===[202,'accepted'] && $sent===1);
$dir=__DIR__.'/lp-qa-'.bin2hex(random_bytes(8));
try {
    for ($i=0;$i<3;$i++) assert(lpReserve($dir,'192.0.2.1',100));
    assert(!lpReserve($dir,'192.0.2.1',101));
    for ($i=2;$i<=6;$i++) assert(lpReserve($dir,'192.0.2.'.$i,101));
    assert(!lpReserve($dir,'192.0.2.7',101));
    assert(lpReserve($dir,'192.0.2.1',3700));
    assert(!str_contains(file_get_contents($dir.'/limits.json'),'192.0.2.'));
} finally { @unlink($dir.'/limits.json'); @rmdir($dir); }
echo 'passed';
"""
        with TemporaryDirectory() as tmp:
            script = Path(tmp) / "endpoint-test.php"
            script.write_text(endpoint + checks)
            result = subprocess.run([os.environ.get("PHP_BIN", "php"), "-d", "zend.assertions=1",
                                     "-d", "assert.exception=1", "-d", "disable_functions=mail",
                                     script.name], cwd=tmp, capture_output=True, text=True)
            self.assertEqual(result.stdout.strip(), "passed", result.stderr)
            self.assertEqual(result.returncode, 0, result.stderr)


if __name__ == "__main__":
    unittest.main()
