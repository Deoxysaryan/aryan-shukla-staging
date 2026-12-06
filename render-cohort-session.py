"""A portrait-led presentation of Aryan's four institutional session formats."""
import importlib.util
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("overview", ROOT / "render-overview.py")
ov = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ov)
ov.LENGTH = 20
ov.BEATS = (0, 2.2, 6.35, 10.6, 14.85, 18.45)
INK, PAPER, ACCENT, MUTED = "#191b1d", "#fbfaf7", "#a93c11", "#585a5a"
photo = Image.open(ROOT / "img/aryan.jpg").convert("RGB")
TOP = 437


def label(d, x, y, text, size, col=INK, anchor="lm"):
    ov.ty(d, x, y, text, size, col, anchor=anchor)


@lru_cache(maxsize=40)
def portrait(zoom):
    # Keep the eyes near the optical centre and the entire hairline in frame.
    scale = 1.52 + zoom / 400
    left = 448 - 625 / scale
    box = (left, 17, left + 1200 / scale, 17 + TOP / scale)
    # Extend the quieter edges with their actual colours, never stretch the face.
    padded = Image.new("RGB", (photo.width + 240, photo.height))
    padded.paste(photo, (120, 0))
    padded.paste(photo.crop((0,0,1,photo.height)).resize((120,photo.height)), (0,0))
    padded.paste(photo.crop((photo.width-1,0,photo.width,photo.height)).resize((120,photo.height)), (120+photo.width,0))
    hero = padded.resize((1200, TOP), Image.Resampling.LANCZOS,
                         box=(box[0]+120,box[1],box[2]+120,box[3]))
    shade = Image.new("L", (1200,1))
    shade.putdata([round(204*ov.smooth((477-x)/377)) for x in range(1200)])
    hero.paste(Image.new("RGB",hero.size,"#17181a"),(0,0),shade.resize(hero.size))
    return hero


def check(d,x,y,p):
    pts=[(x,y),(x+13,y+14),(x+43,y-20)]
    for a,b,k in [(pts[0],pts[1],min(1,3*p)),(pts[1],pts[2],max(0,(3*p-1)/2))]:
        if k>0:
            end=tuple(round(v+(w-v)*k) for v,w in zip(a,b))
            d.line((a,end),fill=ACCENT,width=9)


def shot(i,u):
    im=Image.new("RGB",(ov.W,ov.H),PAPER)
    im.paste(portrait(round(20*ov.smooth(u/3.8))), (0,0))
    d=ImageDraw.Draw(im)
    name=[("Aryan","Shukla"),("Founder","cohort"),("Startup","1:1"),("Student","workshop"),("Guest","talk"),("Aryan","Shukla")][i]
    for j,s in enumerate(name):
        label(d,50,192+j*81,s,70,"white")
    # One graphic surface changes function: choice, page edit, plan and question.
    if i==0:
        label(d,63,525,"Four campus session examples",47,ACCENT)
        label(d,63,641,"Who is the session for?",78)
    elif i==1:
        label(d,62,514,"Pick the first test",57)
        choices=[("Offer",101),("Website",452),("Ads",896)]
        p=ov.smooth((u-.75)/.62)
        for j,(s,x) in enumerate(choices):
            label(d,x,626,s,65,INK if j==0 else MUTED)
        d.line((100,681,100+round(161*p),681),fill=ACCENT,width=10)
        check(d,283,624,p)
    elif i==2:
        p=ov.smooth((u-1.55)/.28)
        label(d,62,513,"Review: the startup's pricing page",52,MUTED)
        if p<.5:
            label(d,62,634,"Price shown. What's included?",68,INK)
        else:
            label(d,62,634,"Next edit: list what buyers get.",66,INK)
            d.line((63,690,63+round(270*p),690),fill=ACCENT,width=8)
    elif i==3:
        label(d,62,508,"Turn a brief into a plan",61)
        for j,(left,right) in enumerate([("Task","Draft invite"),("Owner","Team lead"),("Due","Friday")]):
            x=(66,490,911)[j]
            p=ov.ease((u-.15-.31*j)/.55)
            label(d,x,590,left,40,MUTED)
            if p:
                label(d,x,654+round(16*(1-p)),right,54,ov.mix_color(PAPER,INK,p))
    elif i==4:
        p=ov.smooth((u-.82)/.48)
        label(d,62,565-56*p,"Topic: choosing a market",round(68-13*p),ov.mix_color(INK,MUTED,p))
        d.rectangle((63,585,73,585+round(93*p)),fill=ACCENT)
        if p:
            label(d,100,635,"Who needs this most?",75,ov.mix_color(PAPER,INK,p))
    else:
        label(d,63,520,"Plan a session",65)
        label(d,63,635,"Bring your audience and topic.",60,ACCENT)
    return im


def frame(t):
    i=max(n for n,start in enumerate(ov.BEATS) if start<=t)
    u=t-ov.BEATS[i]
    im=shot(i,u)
    # The portrait stays stationary through the match cut; only the work surface wipes.
    if i and u<.22:
        prev=shot(i-1,ov.BEATS[i]-ov.BEATS[i-1])
        seam=round(1200*ov.ease(u/.22))
        if seam<1200:
            im.paste(prev.crop((seam,TOP,1200,750)),(seam,TOP))
    return im


if __name__=="__main__":
    ov.render(ROOT/"media","cohort-session",frame,1.4)
