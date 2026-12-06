"""Student coaching showcase. Run with /usr/bin/python3 render-first-brief.py."""
import importlib.util
from pathlib import Path
import sys

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("student_studio", ROOT / "render-overview.py")
ov = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ov)

from home_positioning import subject

ov.LENGTH = 20
ov.BEATS = (0, 2.6, 5.6, 8.6, 11.6, 14.6, 17.6)
ov.W, ov.H = 1200, 1200
INK, PAPER, MINT, PEACH = "#112627", "#fffdf6", "#99efd6", "#ffb684"
SKILLS = (
    ("Marketing", "Who is this for?", "Pick a buyer.", "Write an ad for them."),
    ("Sales", "What do I say on a call?", "Ask what they need.", "Practise a follow-up."),
    ("Project management", "Where do I start?", "Split the work into tasks.", "Set a deadline for each."),
    ("Soft skills", "My teammate disagrees.", "Hear their concern.", "Agree on the next step."),
    ("Communication", "How do I pitch my idea?", "Show how it helps.", "Ask for a decision."),
)


def title(d, y, words, size, color=PAPER, x=600, width=1090):
    face = ov.font(size, "Bold")
    while face.getlength(words)>width:
        size -= 1
        face = ov.font(size, "Bold")
    d.text((x,y), words, fill=color, font=face, anchor="mm")


def practice(d, i, t):
    # One animated action per skill; labels remain still while the action resolves.
    p = ov.smooth(t/.8)
    q = ov.smooth((t-.65)/.65)
    if i == 0:
        for j,x in enumerate((320,600,880)):
            color = MINT if j==1 else "#70918e"
            d.ellipse((x-44,439,x+44,527),fill=color)
            d.rounded_rectangle((x-81,545,x+81,635),radius=40,fill=color)
        x = round(320+280*p)
        d.rounded_rectangle((x-117,404,x+117,670),radius=45,outline=PEACH,width=10)
        d.arc((x-136,384,x+136,690),-90,-90+round(359*q),fill=PEACH,width=4)
    elif i in (1,3):
        for j,(word,color) in enumerate((("Ask" if i==1 else "Listen",MINT),
                                         ("Follow up" if i==1 else "Agree",PEACH))):
            x = (410 if not j else 776)+round((1-(p if not j else q))*(-80 if not j else 80))
            y = 457+j*160
            d.rounded_rectangle((x-197,y-64,x+197,y+64),36,fill=color)
            u = x+(-145 if not j else 145)
            d.polygon([(u-28,y+52),(u+28,y+52),(u,y+92)],fill=color)
            title(d,y,word,60,INK,x)
    elif i == 2:
        for j,word in enumerate(("Plan","Draft","Review")):
            x=240+j*360
            if j:
                d.line((x-226,515,x-134,515),fill=MINT,width=6)
            d.rounded_rectangle((x-134,428,x+134,603),23,outline="#70918e",width=5)
            title(d,510,word,54,PAPER,x)
            progress=ov.smooth((t-.39*j)/.50)
            d.line((x-113,646,x-113+round(226*progress),646),fill=PEACH,width=12)
    else:
        d.rounded_rectangle((348,383,852,666),30,fill=PAPER)
        d.rounded_rectangle((399,425,650,446),10,fill=INK)
        for j,w in enumerate((388,338,229)):
            y=490+46*j
            d.rounded_rectangle((399,y,399+round(w*ov.ease((t-j*.12)/.64)),y+15),6,fill="#69817e")
        x=round(783-120*q)
        d.polygon([(x,549),(x+90,645),(x+46,640),(x+24,684)],fill=PEACH,outline=INK,width=6)


def frame(t):
    i=max(j for j,start in enumerate(ov.BEATS) if t>=start)
    u=t-ov.BEATS[i]
    im=Image.new("RGB",(1200,1200),INK)
    d=ImageDraw.Draw(im)
    if i in (0,6):
        face=Image.new("RGB",(1200,750),INK)
        subject(face,t,round(239+26*(1-ov.ease(u/.85))))
        im.paste(face,(0,51))
        title(d,89,"Train with Aryan Shukla",55,MINT)
        title(d,744,"Students & freshers",70,PEACH)
        if i==0:
            title(d,890,"Five skills for",91)
            title(d,1001,"your first job.",91)
        else:
            title(d,890,"Tell me what you",80)
            title(d,992,"want to practise.",80)
        return im
    skill,question,line1,line2=SKILLS[i-1]
    title(d,77,"Train with Aryan Shukla",52,MINT)
    title(d,206,skill,89)
    title(d,321,question,59,PEACH)
    practice(d,i-1,u)
    title(d,807,line1,75)
    title(d,916,line2,75)
    for j in range(5):
        x=92+j*207
        d.line((x,1060,x+186,1060),fill="#456064",width=9)
        fraction = min(1,max(0,i-1-j+u/3))
        if fraction:
            d.line((x,1060,x+round(fraction*186),1060),fill=MINT,width=9)
    return im


if __name__ == "__main__":
    ov.render(ROOT/"media", "first-brief", frame, 1.6)
