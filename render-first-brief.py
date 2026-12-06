"""A junior sales rep turns a stalled draft into a useful buyer reply."""
import importlib.util
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("overview", ROOT / "render-overview.py")
o = importlib.util.module_from_spec(spec)
spec.loader.exec_module(o)
o.LENGTH, o.BEATS = 19, (0, 3.8, 6.8, 10.6)

ink, teal, red, cream = "#182c32", "#17675c", "#963623", "#fff9e9"
noise = np.random.default_rng(14).normal(0, 1.4, (750, 1200, 1))
desk = Image.fromarray(np.uint8(np.clip(np.array([26, 65, 64]) + noise, 0, 255)))
scenes = (
    ("INBOX", "DEV / BUYER", ("Can you train our", "sales team?"), "Aryan: Mira, take this enquiry."),
    ("DRAFT", "MIRA / JUNIOR SALES REP", ("Hi Dev,", "just checking in."), "Draft not sent"),
    ("REVIEW", "ARYAN / COACH", ("Ask which calls", "they struggle with."), "Give Dev a next step, too."),
    ("REPLY", "MIRA TO DEV / RE: TEAM TRAINING",
     ("Hi Dev, for sales training,", "which needs work: first calls", "or follow-ups? Reply by noon.",
      "I’ll send a matching agenda", "by 3 pm today. Mira"), None),
)


def letter(index):
    tab, label, lines, foot = scenes[index]
    im = Image.new("RGB", (1080, 533), cream)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 18, 533), fill=teal if index != 2 else red)
    d.text((50, 49), label, font=o.font(36, "Bold"), fill=teal, anchor="lm")
    # The striped postage and envelope mark tie the draft and reply together.
    for x in range(891, 1030, 24):
        d.polygon([(x,28),(x+12,28),(x+2,55),(x-10,55)], fill=red)
    d.line((50, 87, 1026, 87), fill="#b1b6a5", width=2)
    final = index == 3
    for j, line in enumerate(lines):
        y = (145 + 74*j + (13 if j >= 3 else 0)) if final else 185+105*j
        d.text((50,y), line, font=o.font(59 if final else 79,"Bold"),
               fill=teal if final and j>=3 else ink, anchor="lm")
    if foot:
        d.line((50,389,1026,389), fill="#b1b6a5", width=2)
        d.text((50,450),foot,font=o.font(48,"SemiBold"),fill=red,anchor="lm")
    return im


letters = tuple(letter(i) for i in range(4))


def frame(t):
    im=desk.copy()
    d=ImageDraw.Draw(im)
    o.ty(d,60,54,"The sales follow-up",53,cream)
    o.ty(d,1140,54,"ILLUSTRATIVE",37,"#c8ebcc",anchor="rm")
    i=max(j for j,b in enumerate(o.BEATS) if t>=b)
    def place(j,x):
        d.rectangle((x+7,139,x+1085,669),fill="#102f30")
        im.paste(letters[j],(x,125))
    if i and t-o.BEATS[i]<.5:
        p=o.smooth((t-o.BEATS[i])/.5)
        place(i-1,60-round(100*p))
        place(i,60+round(1200*(1-p)))
    else:
        place(i,60)
    if i==1 and t>5.25:
        w=round(o.ease((t-5.25)/.4)*o.font(79,"Bold").getlength("just checking in."))
        d.line((110,454,110+w,450),fill=red,width=7)
    for j,(tab,*_) in enumerate(scenes):
        x=60+j*280
        d.rectangle((x,691,x+42,703),fill="#ffb897" if j==i else "#7b9b91")
        o.ty(d,x+54,698,tab,32,"#fff6dd" if j==i else "#bad1c7")
    return im


if __name__ == "__main__":
    o.render(ROOT/"media","first-brief",frame,2)
