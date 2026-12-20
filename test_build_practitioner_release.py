import json
from pathlib import Path
import re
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
