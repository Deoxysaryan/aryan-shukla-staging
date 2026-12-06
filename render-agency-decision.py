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


def ticket(i, title, tint):
    im = stock((1020, 108), tint, i)
    p = ImageDraw.Draw(im)
    for x in range(10, 1016, 15):
        p.line((x, 99, x + 6, 99), fill="#a09278")
    for y in (23, 52, 81):
        p.ellipse((15, y-5, 25, y+5), fill="#33463b")
    p.line((113, 9, 113, 92), fill="#a09278", width=2)
    ov.ty(p, 49, 50, "0"+str(i+1), 31, red)
    ov.ty(p, 142, 48, title, 50, ink)
    # Engraved rosette, printed in registration at the right edge.
    for j in range(14):
        points = []
        for k in range(161):
            a = k * math.pi / 80
            r = 27 + 7 * math.cos(7*a+j*.37)
            points.append((947+r*math.cos(a), 49+r*math.sin(a)))
        p.line(points, fill="#967c61")
    return im


slips = [ticket(i, s, c) for i,(s,c) in enumerate((
    ("Increase ad spend", (243, 213, 173)),
    ("Redesign the website", (239, 226, 195)),
    ("Fix follow-up", (214, 227, 201))))]
ledger = stock((1040, 360), (245, 240, 219), 5)
p = ImageDraw.Draw(ledger)
ov.ty(p, 42, 43, "ENQUIRY LOG", 34, ink)
ov.ty(p, 995, 43, "FOLLOW-UP OWNER", 32, red, anchor="rm")
for i, label in enumerate(("Call requested", "Quote requested", "Demo requested")):
    y = 117 + 94*i
    p.line((40, y-42, 995, y-42), fill="#b3b29c", width=2)
    ov.ty(p, 42, y, label, 43, ink)
    ov.ty(p, 781, y, "Unassigned", 36, red)


def frame(t):
    im = desk.copy()
    d = ImageDraw.Draw(im)
    headline = ("Do I need another agency?" if t < 4.6 else
                "Aryan checks the enquiry log." if t < 7.3 else
                "Enquiries arrive. No one replies." if t < 10 else
                "Park these two proposals." if t < 13 else
                "Your team owns follow-up.")
    ov.ty(d, 60, 135, headline, 64, "#fff7df")
    d.rectangle((82, 245, 1130, 616), fill="#0f201c")
    im.paste(ledger, (76, 235))
    for i, slip in enumerate(slips):
        # Pull the three physical leaves through the left guide to inspect the log.
        pull = ov.smooth((t-4.6-i*.16)/1.0)
        back = ov.smooth((t-9.7-i*.19)/.95)
        x = round(85+i*7 - (1100+i*7)*pull*(1-back))
        y = 242 + 116*i
        d.rectangle((max(0,x+4), y+8, max(0,x+1025), y+115), fill="#786e58")
        im.paste(slip,(x,y))
        stamp = ov.ease((t-(10.9+i*.52 if i<2 else 13.25))/.22)
        if stamp:
            color = red if i<2 else green
            sx, sy = x+745, y+15-round(12*(1-stamp))
            d.rectangle((sx,sy,sx+258,sy+70), fill="#f2e9cd", outline=color, width=5)
            ov.ty(d,sx+129,sy+33,"PARKED" if i<2 else "YOUR TEAM",39,color,anchor="mm")
    footer = ("Three recommendations. One decision." if t<4.6 else
              "Trace the enquiry to its next owner." if t<10 else
              "Fix the handoff first." if t<14.4 else
              "M2M fills delivery gaps only.")
    ov.ty(d, 63, 668, footer, 49, "#f5e8ca")
    for i in range(61):
        x = 64+18*i
        d.line((x,719,x,719-(12 if i%5==0 else 6)),
               fill="#f4b581" if i<=t/18*60 else "#6a8177",width=2)
    return im


if __name__ == "__main__":
    ov.render(ROOT/"media", "agency-decision", frame, poster_at=2.4)
