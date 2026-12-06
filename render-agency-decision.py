"""An original, continuously animated letterpress decision register."""
import importlib.util
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("overview", ROOT / "render-overview.py")
ov = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ov)
ov.LENGTH = 18
ov.BEATS = (0, 2.4, 4.6, 6.2, 9.8, 12.3, 15.1)
W, H = ov.W, ov.H
ink, red, green = "#182d2a", "#983c27", "#1c5549"


def stock(size, color, seed):
    grain = np.random.default_rng(seed).normal(0, 2, (*size[::-1], 1))
    return Image.fromarray(np.uint8(np.clip(np.array(color) + grain, 0, 255)))


desk = stock((W, H), (23, 48, 45), 11)
d = ImageDraw.Draw(desk)
for n in range(72):
    pts = [(x, 420 + n * 6 + 38 * math.sin(x / 124 + n / 15))
           for x in range(0, W + 8, 8)]
    d.line(pts, fill="#294641")
ov.ty(d, 62, 47, "ARYAN SHUKLA   /   DECISION REGISTER", 28, "#c6d4bc")
ov.ty(d, 1138, 47, "ILLUSTRATIVE", 25, "#c6d4bc", anchor="rm")


def proof(label, offer, team, tint, seed):
    im = stock((1064, 156), tint, seed)
    d = ImageDraw.Draw(im)
    for y in range(18, 150, 24):
        d.ellipse((12, y-4, 20, y+4), fill="#4e6054")
    d.line((144, 12, 144, 143), fill="#938b71", width=2)
    # A seal of one or three engraved silhouettes identifies the buyer.
    for r in (43, 47, 52):
        d.ellipse((82-r,78-r,82+r,78+r), outline="#8f917a", width=2)
    for dx, dy in ([(-21, 3), (21, 3), (0, -6)] if team else [(0, -3)]):
        x, y = 82+dx, 75+dy
        d.ellipse((x-8,y-16,x+8,y), fill=ink)
        d.pieslice((x-14,y+2,x+14,y+29), 180, 360, fill=ink)
    ov.ty(d, 176, 36, label, 35, green if team else red)
    ov.ty(d, 173, 101, offer, 63, ink)
    return im


ad = proof("AD", "Train your team", True, (245, 228, 191), 1)
old_page = proof("LANDING PAGE", "Buy an individual course", False, (243, 209, 184), 2)
new_page = proof("LANDING PAGE", "Book team training", True, (215, 231, 201), 3)


def frame(t):
    im = desk.copy()
    d = ImageDraw.Draw(im)
    headline = ("Do I need another agency?" if t < 3.4 else
                "One click. A different offer." if t < 8.2 else
                "Aryan: Keep the agency." if t < 13 else
                "Same team. One clear offer.")
    ov.ty(d, 64, 137, headline, 68, "#fff7df")
    for y, leaf in ((219, ad), (398, new_page)):
        d.rectangle((73,y+7,1139,y+163), fill="#102320")
        im.paste(leaf,(68,y))
    # Wind the old landing-page proof onto a roller, exposing the corrected offer.
    turn = ov.smooth((t-9.8)/1.35)
    edge = round(156*(1-turn))
    if edge:
        im.paste(old_page.crop((0,0,1064,edge)),(68,398))
    if 0 < turn < 1:
        for k in range(min(18,edge)):
            d.line((68,397+edge-k,1131,397+edge-k),
                   fill=ov.mix_color("#9c8168","#ffecd1",k/17))
    if t < 3.4:
        footer = "Follow the buyer from ad to page."
    elif t < 8.2:
        footer = "Where can a team ask for training?"
    elif t < 13:
        footer = "Ask your team to match the page to the ad."
    else:
        footer = "Track team enquiries, not course sales."
    ov.ty(d, 68, 640, footer, 48, "#fff2d7")
    for i in range(61):
        x = 64+18*i
        d.line((x,719,x,719-(12 if i%5==0 else 6)),
               fill="#f4b581" if i<=t/18*60 else "#6a8177",width=2)
    return im


if __name__ == "__main__":
    ov.render(ROOT/"media", "agency-decision", frame, poster_at=2.4)
