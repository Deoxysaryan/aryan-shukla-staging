"""A four-part carbon ticket, pulled through a campus print bench."""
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
o.LENGTH, o.BEATS = 15, (0, 3.1, 7.45, 10.85)
ink, paper, red, blue = "#192d32", "#fff4d6", "#b63827", "#195872"
pitch = 530
rows = (
    ("MIRA / STUDENT DRAFT", ("Book swap.", "Tell everyone!")),
    ("MIRA / FIRST-YEAR HALL CHAT", ("New on campus?", "Swap a book.", "Meet a neighbour.")),
    ("MIRA / ADD AN RSVP", ("Reply YES", "to save a spot.")),
    ("MIRA / FOLLOW-UP OWNER", ("I'll send the map", "to every YES", "by Friday, 3 pm.")),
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
        s.text((67, y+157+86*j), line, font=o.font(74,"Bold"), fill=ink, anchor="lm")
    foot = ("Aryan: Who is this for?", "Friday, 4 pm / Library steps",
            "First-year: YES, count me in!", "One task. One owner. One deadline.")[i]
    s.line((66,y+395,1005,y+395), fill=blue, width=2)
    s.text((67,y+451), foot, font=o.font(43,"SemiBold"), fill=blue, anchor="lm")
    # A two-ink ex libris: staggered page blocks and a star on the cloth cover.
    for j in range(3):
        x,b = 813+12*j,y+260-42*j
        s.polygon([(x,b),(x+133,b-35),(x+185,b-8),(x+51,b+30)],fill=red)
        s.polygon([(x+51,b+30),(x+185,b-8),(x+185,b+6),(x+51,b+45)],fill=ink)
        s.polygon([(x,b),(x+51,b+30),(x+51,b+45),(x,b+15)],fill=blue)
        s.line((x+57,b+35,x+179,b+1), fill=paper,width=2)
    cx,cy=930,y+171
    s.polygon([(cx,cy-15),(cx+5,cy-4),(cx+22,cy-4),(cx+6,cy+2),
               (cx,cy+12),(cx-5,cy+4),(cx-21,cy+5),(cx-5,cy-2)],fill=paper)
    for x in range(0,1072,24):
        s.line((x,y+pitch-4,x+11,y+pitch-4),fill=blue,width=2)
for y in range(17,sheet.height,36):
    for x in (18,1054):
        s.ellipse((x-5,y-5,x+5,y+5),fill=ink)


def frame(t):
    im=bench.copy()
    offset=round(pitch*sum(o.smooth((t-b)/.65) for b in o.BEATS[1:]))
    face=sheet.crop((0,offset,1072,offset+pitch))
    if offset < pitch and t>1.55:
        d=ImageDraw.Draw(face)
        end=o.ease((t-1.55)/.52)
        width=o.font(74,"Bold").getlength("everyone!")
        start=67+o.font(74,"Bold").getlength("Tell ")
        d.line((start,247-offset,start+round(width*end),240-offset),fill=red,width=8)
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
    cue=("Campus book swap", "Aryan: How can they RSVP?",
         "Aryan: Who follows up, and when?", "Brief ready to send")[phase]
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
    o.render(ROOT/"media","first-brief",frame,4.2)
