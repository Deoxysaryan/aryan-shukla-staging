"""Student coaching showcase. Run with /usr/bin/python3 render-first-brief.py."""
import importlib.util
from pathlib import Path
import sys

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("student_studio", ROOT / "render-overview.py")
ov = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ov)

ov.LENGTH = 20
ov.BEATS = (0, 4, 8, 12, 16)
W, H = 1200, 1200
ov.W, ov.H = W, H
INK, WHITE, MINT = "#112627", "#fffdf6", "#96eed2"
with Image.open(ROOT / "img/aryan-daylight.jpg") as source:
    portrait = source.convert("RGB")

# Fixed edge shading leaves the face untouched while keeping the identity readable.
x = np.arange(W)
shade = np.clip((468-x)/260, 0, 1)*.75
alpha = Image.fromarray(np.tile(np.uint8(shade*255), (H, 1)))
shadow = Image.new("RGB", (W,H), "#0c1e23")


def label(d, x, y, s, size, color=INK):
    f = ov.font(size, "Bold")
    box = d.textbbox((x,y), s, font=f, anchor="lt")
    if box[2] > W-24:
        raise ValueError(f"Outside safe width: {s}")
    d.text((x,y), s, font=f, anchor="lt", fill=color)


# All five edits belong to the same training document, not a client record.
SKILLS = ("Marketing", "Sales", "Project management", "Soft skills", "Communication")
EDITS = (
    ("Audience: everyone", "Team leads training new hires."),
    ("Buyer follow-up", "Which setup step slows new hires down?"),
    ("To do: prepare a demo", "Mira: draft the demo by Thursday."),
    ("Teammate: show the first login.", "Added a first-login walkthrough."),
    ("Team update", "Demo draft ready. First login is included."),
)


def document(i, age):
    sheet = Image.new("RGB",(W,730),WHITE)
    d = ImageDraw.Draw(sheet)
    x = 52
    d.rectangle((0,0,W,8),fill=MINT)
    label(d,x,37,"PRACTICE BRIEF  /  ONBOARDING DEMO",36,"#38635f")
    label(d,x,107,SKILLS[i],68)
    original, edited = EDITS[i]
    label(d,x,225,original,45,"#3f5657")
    if i in (0,2):
        width=ov.font(45,"Bold").getlength(original)
        d.line((x,251,x+round(width*ov.smooth(age/.6)),251),fill="#963c28",width=4)
    progress=ov.smooth((age-.45)/.42)
    inset=round(24*(1-progress))
    if progress:
        label(d,x+inset,302,edited,49)
        if i==4:
            label(d,x+inset,366,"Sam, please review it by Friday.",45)
    d.line((x,463,W-x,463),fill="#a7bdb6",width=3)
    for j in range(5):
        start=x+222*j
        d.rectangle((start,488,start+192,498),fill="#197c67" if j<=i else "#d7e2dc")
    return sheet


def frame(t):
    # A short lens move reveals Aryan; scaling is uniform at every frame.
    zoom = 1.07-.07*ov.smooth(t/.85)+.025*ov.smooth((t-13)/7)
    w = round(W*zoom)
    h = round(w*portrait.height/portrait.width)
    px = (w-W)//2+38
    py = round(h*.04)
    im = portrait.resize((w,h),Image.Resampling.BICUBIC)
    # Offset the crop centre without exposing an empty edge.
    px = min(w-W,px)
    im = im.crop((px,py,px+W,py+H))
    im = Image.composite(shadow,im,alpha)
    d = ImageDraw.Draw(im)
    reveal = round(27*(1-ov.smooth(t/.52)))
    label(d,42,122+reveal,"Aryan",64,WHITE)
    label(d,42,195+reveal,"Shukla",64,WHITE)
    label(d,44,286+reveal,"Training for",42,MINT)
    label(d,44,339+reveal,"students & freshers",37,WHITE)
    i = max(k for k,b in enumerate(ov.BEATS) if t>=b)
    age = t-ov.BEATS[i]
    y = 457+round(40*(1-ov.smooth(t/.55)))
    # The leading edge reveals each edit on the same surface; the document
    # stays in place between revisions. No motion during the reading hold.
    new = document(i,age)
    if i and age<.30:
        old = document(i-1,4)
        cut = 57+round(1143*ov.smooth(age/.30))
        new.paste(old.crop((cut,0,W,730)),(cut,0))
        ImageDraw.Draw(new).line((cut,14,cut,236),fill="#258c75",width=4)
    im.paste(new,(0,y))
    ImageDraw.Draw(im).rectangle((0,min(H,y+730),W,H),fill=WHITE)
    return im


if __name__ == "__main__":
    ov.render(ROOT/"media", "first-brief", frame, 2.2)
