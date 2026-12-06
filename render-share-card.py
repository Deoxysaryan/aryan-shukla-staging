"""Render the website link preview using the unaltered approved portrait."""
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent

with sync_playwright() as pw:
    browser = pw.chromium.launch(channel="chrome")
    page = browser.new_page(viewport={"width": 1200, "height": 630})
    page.goto((ROOT / "index.html").as_uri(), wait_until="domcontentloaded")
    page.set_content("""
    <style>
    *{box-sizing:border-box}body{margin:0;background:#faf9f6;color:#192224;font:24px Arial,sans-serif}
    main{height:630px;display:grid;align-items:center;grid-template-columns:1fr 490px;gap:40px;padding:60px}
    header{font-weight:bold;color:#a23c0e}h1{font-size:68px;line-height:1.04;margin:52px 0 26px}
    p{line-height:1.4;margin:0}img{width:490px;height:auto;display:block;border-radius:8px}
    footer{font-size:19px;margin-top:44px;color:#424e50}
    </style>
    <main><section><header>Scale with Aryan</header><h1>Know what to<br>fix first.</h1>
    <p>Marketing audits for founders.<br>Practical training for cohorts and students.</p>
    <footer>Aryan Shukla &nbsp;&middot;&nbsp; Founder of M2M</footer></section>
    <img src="img/aryan-daylight.jpg" alt=""></main>
    """)
    page.locator("img").evaluate("img => img.decode()")
    page.screenshot(path=str(ROOT / "img" / "scale-with-aryan-share.jpg"), type="jpeg", quality=88)
    browser.close()
