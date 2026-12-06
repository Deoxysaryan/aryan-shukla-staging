"""An original founder audit film: one working paper feeds through a proofing press."""
import importlib.util
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("overview", ROOT / "render-overview.py")
ov = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ov)
ov.LENGTH = 20
ov.BEATS = (0, 2.25, 4.9, 7.6, 10.4, 13.6, 16.4)
W, H = ov.W, ov.H
INK, JADE, RUST = "#182f30", "#15574e", "#944026"


def stock(size, rgb, seed):
    noise = np.random.default_rng(seed).normal(0, 1.4, (*size[::-1], 1))
    return Image.fromarray(np.uint8(np.clip(np.array(rgb) + noise, 0, 255)))


desk = stock((W, H), (21, 48, 49), 31)
d = ImageDraw.Draw(desk)
for i in range(77):
    points = [(x, 380 + 5*i + 28*math.sin(x/150+i/11)) for x in range(0,W+10,10)]
    d.line(points, fill="#294344")
ov.ty(d, 58, 51, "ARYAN SHUKLA   /   MARKETING AUDIT", 30, "#d2e7dd")
ov.ty(d, 1142, 51, "ILLUSTRATIVE CASE", 30, "#eec9a1", anchor="rm")

# Print all three records on the same continuous stock. Only the feed window moves.
PW, PH = 1056, 354
paper = stock((PW, PH*3), (245, 238, 216), 8)
p = ImageDraw.Draw(paper)
for y in range(13, PH*3, 21):
    for x in (17, PW-26):
        p.rounded_rectangle((x,y,x+9,y+8),2,fill="#314342")
for i, (section, rows) in enumerate((
    ("TRAINING FOUNDER   /   TWO PROPOSALS", (
        ("01", "Increase ad spend"), ("02", "Rebuild the website"))),
    ("EVIDENCE   /   ONE AD CLICK", (
        ("AD", "Train your team"), ("PAGE", "Buy an individual course"))),
    ("HANDOFF   /   FIRST TEST", (
        ("PRIORITY", "Test a team enquiry page"),
        ("OWNER", "Marketing lead"),
        ("METRIC", "Team enquiries per 100 ad visits"))),
)):
    leaf = paper.crop((0,i*PH,PW,(i+1)*PH))
    p = ImageDraw.Draw(leaf)
    y = 0
    ov.ty(p, 52, y+42, section, 34, JADE)
    p.line((53,y+77,PW-52,y+77),fill=JADE,width=3)
    for j,(key, value) in enumerate(rows):
        cy = y+(151+110*j if i<2 else 127+85*j)
        color = RUST if i==1 and j==1 else JADE
        ov.ty(p, 52, cy, key, 33, color)
        ov.ty(p, 247 if i==2 else 195, cy, value, 45 if i==2 else 56, INK)
        p.line((52,cy+39,PW-52,cy+39), fill="#c9c2ab",width=2)
    paper.paste(leaf,(0,i*PH))


def frame(t):
    im = desk.copy()
    d = ImageDraw.Draw(im)
    if t < 4.9:
        title, foot = "Know what to fix first.", "Which proposal is worth testing?"
    elif t < 10.4:
        title, foot = "Aryan follows the ad click.", "The page sells to a different buyer."
    elif t < 15.5:
        title, foot = "You get a test plan.", "Test the mismatch before spending more."
    else:
        title, foot = "Your next step is clear.", "Your team or M2M can run the test."
    ov.ty(d, 56, 143, title, 73, "#fff9e6")
    feed = round(PH*(ov.smooth((t-4.9)/.75)+ov.smooth((t-10.4)/.75)))
    d.rounded_rectangle((51,226,1149,608),12,fill="#0c2123",outline="#81a09a",width=2)
    im.paste(paper.crop((0,feed,PW,feed+PH)),(72,238))
    for y in (230,589):
        for k,color in enumerate(("#564b3b","#ac9674","#decda6","#917d61","#574f43")):
            d.line((67,y+k,1133,y+k),fill=color,width=1)
    for x in (61,1139):
        for y in (241,592):
            d.ellipse((x-4,y-4,x+4,y+4),fill="#d1b78e")
            d.line((x-2,y+2,x+2,y-2),fill=INK,width=2)
    ov.ty(d, 58, 669, foot, 50, "#f4dbb7")
    for i in range(61):
        x = 61+18*i
        d.line((x,720,x,720-(10 if i%5==0 else 5)),fill="#efb77f" if i<=t*3 else "#65817b",width=2)
    return im


if __name__ == "__main__":
    ov.render(ROOT/"media", "agency-decision", frame, poster_at=2.2)
