"""A junior support rep revises a late-order email on a continuous case ticket."""
import importlib.util
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("overview", ROOT / "render-overview.py")
o = importlib.util.module_from_spec(spec)
spec.loader.exec_module(o)
o.LENGTH, o.BEATS = 15, (0, 2.65, 5.95, 9.9)
ink, paper, red, blue = "#192d32", "#fff4d6", "#b63827", "#195872"
pitch = 530
rows = (
    ("ARYAN / FIRST ASSIGNMENT", ("Order 184 is late.", "Email the buyer.")),
    ("MIRA / CHECK WITH DISPATCH", ("When will", "it arrive?")),
    ("MIRA / EMAIL DRAFT", ("Sorry we're late.", "We'll be in touch.")),
    ("MIRA / FINAL EMAIL TO BUYER", ("Sorry for the delay.", "Your order arrives Friday.", "I'll email tracking by 3 pm today.")),
)


def grain(size, base, seed):
    noise = np.random.default_rng(seed).normal(0, 1, (size[1], size[0], 1))
    return Image.fromarray(np.uint8(np.clip(np.array(base) + noise, 0, 255)))


bench = grain((1200, 750), (31, 70, 67), 34)
sheet = grain((1072, pitch * 4), (255, 245, 218), 12)
s = ImageDraw.Draw(sheet)
for i, (tag, lines) in enumerate(rows):
    y = pitch * i
    s.rectangle((50, y+38, 63, y+77), fill=red)
    s.text((83, y+57), tag, font=o.font(36,"Bold"), fill=blue, anchor="lm")
    for j, line in enumerate(lines):
        s.text((67, y+157+86*j), line, font=o.font(59 if i==3 else 74,"Bold"), fill=ink, anchor="lm")
    foot = ("To: Mira / Junior support rep", "Dispatch confirms: Friday.",
            "Aryan: Give the ETA and your next step.", "Mira, Customer Support")[i]
    s.line((66,y+395,1005,y+395), fill=blue, width=2)
    s.text((67,y+451), foot, font=o.font(43,"SemiBold"), fill=blue, anchor="lm")
    # Three ink plates form the parcel stamped on every support ticket.
    x,b=930,y+85
    s.polygon([(x-68,b),(x,b-31),(x+68,b),(x,b+32)],fill=red)
    s.polygon([(x-68,b),(x,b+32),(x,b+93),(x-68,b+60)],fill=blue)
    s.polygon([(x,b+32),(x+68,b),(x+68,b+60),(x,b+93)],fill=ink)
    s.line([(x-37,b-14),(x+32,b+17),(x+32,b+39)],fill=paper,width=10)
    for x in range(0,1072,24):
        s.line((x,y+pitch-4,x+11,y+pitch-4),fill=blue,width=2)
for y in range(17,sheet.height,36):
    for x in (18,1054):
        s.ellipse((x-5,y-5,x+5,y+5),fill=ink)


def frame(t):
    im=bench.copy()
    offset=round(pitch*sum(o.smooth((t-b)/.65) for b in o.BEATS[1:]))
    face=sheet.crop((0,offset,1072,offset+pitch))
    if 7.4<t and 2*pitch<=offset<3*pitch:
        d=ImageDraw.Draw(face)
        end=o.ease((t-7.4)/.52)
        width=o.font(74,"Bold").getlength(rows[2][1][1])
        y=249+2*pitch-offset
        d.line((67,y,67+round(width*end),y-5),fill=red,width=7)
    im.paste(face,(64,128))
    d=ImageDraw.Draw(im)
    o.ty(d,64,63,"Aryan's brief clinic",48,paper)
    o.ty(d,1136,63,"ILLUSTRATIVE",38,"#c1eed5",anchor="rm")
    for x in (40,1160):
        d.rectangle((x-9,119,x+9,665),fill=ink)
        for y in range(125,660,16):
            d.line((x-6,y,x+5,y-4),fill="#6b9c8e",width=2)
    d.rectangle((53,658,1147,669),fill=ink)
    phase=round(offset/pitch)
    cue=("Support desk / Case 184", "Check the facts", "Review before sending",
         "Next action: Mira sends tracking")[phase]
    o.ty(d,264,705,cue,37,paper)
    # The drum index turns by exactly one revolution per ticket.
    for i in range(4):
        x=68+i*46
        d.rectangle((x,697,x+32,707),fill="#ffb391" if i<=round(offset/pitch) else "#517d73")
    angle=2*math.pi*offset/pitch
    d.ellipse((1092,681,1136,725),fill=ink,outline="#99b6a8",width=3)
    d.line((1114,703,1114+16*math.sin(angle),703-16*math.cos(angle)),fill=paper,width=4)
    return im


if __name__ == "__main__":
    o.render(ROOT/"media","first-brief",frame,1.2)
