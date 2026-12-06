"""Aryan and M2M: Destination Pick's positioning, identity, site and campaigns."""
import importlib.util
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageOps

ROOT = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("overview", ROOT / "render-overview.py")
ov = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ov)
ov.LENGTH = 20
ov.BEATS = (0, 3.6, 7.4, 9.5, 12, 14.2, 16.7)
W, H = ov.W, ov.H
PAPER, INK, GREEN, LIME = "#f5f3df", "#172b28", "#134a40", "#d8ed86"
with Image.open(ROOT/"img/aryan-daylight.jpg") as src:
    hero = ImageOps.fit(src.convert("RGB"), (W,H), centering=(.5,.22))
    side = ImageOps.fit(src.convert("RGB"), (444,H), centering=(.59,.19))
shade = Image.fromarray(np.uint8(np.tile(np.interp(np.arange(W),
    [0,440,650,900,1200],[227,200,46,0,0]),(H,1))))
hero = Image.composite(Image.new("RGB",(W,H),"#0a211d"),hero,shade)


def put(d,x,y,s,n,color=INK):
    ov.ty(d,x,y,s,n,color)


def asset(name):
    with Image.open(ROOT/"img"/name) as src:
        return src.convert("RGB")


dp, mark = (asset(n) for n in ("dp.jpg","dp_mark.jpg"))


def desk():
    im=Image.new("RGB",(W,H),PAPER)
    im.paste(side,(756,0))
    d=ImageDraw.Draw(im)
    d.rectangle((756,635,W,H),fill=GREEN)
    put(d,786,690,"Aryan Shukla",50,PAPER)
    return im


def section(d,label):
    put(d,48,68,label,32,GREEN)
    d.line((48,116,704,116),fill="#a5b19a",width=2)


def brief(t):
    im=hero.copy()
    d=ImageDraw.Draw(im)
    put(d,50,68,"ARYAN SHUKLA",38,LIME)
    put(d,50,225,"Before you spend,",58,PAPER)
    put(d,50,353,"I check what",66,PAPER)
    put(d,50,434,"buyers need",66,PAPER)
    put(d,50,515,"to do next.",66,PAPER)
    return im


def decision(t):
    im=desk()
    d=ImageDraw.Draw(im)
    section(d,"DESTINATION PICK   /   POSITIONING")
    thumb=ImageOps.contain(mark,(280,154))
    im.paste(thumb,(50,145))
    put(d,50,361,"Sell trips",60,"#687367")
    q=ov.smooth(t/.85)
    d.line((50,371,50+260*q,350),fill="#993f3b",width=6)
    put(d,50,489,"Help couples plan",62,GREEN)
    put(d,50,574,"a wedding abroad.",62,GREEN)
    return im


# Exact header control from the portfolio screenshot, not a typeset replica.
cta = dp.crop((635,21,728,46)).resize((1008,271),Image.Resampling.LANCZOS)
cta_mask = Image.new("L",cta.size)
ImageDraw.Draw(cta_mask).rounded_rectangle((0,0,1007,270),radius=132,fill=255)


def webpage(t):
    im=Image.new("RGB",(W,H),PAPER)
    d=ImageDraw.Draw(im)
    put(d,64,90,"DESTINATION PICK   /   M2M IDENTITY + SITE",38,GREEN)
    im.paste(cta,(96,206),cta_mask)
    if t>=1.9:
        put(d,96,601,"Next: share your wedding plans.",55,GREEN)
    return im


def acquisition(t):
    im=desk()
    d=ImageDraw.Draw(im)
    section(d,"M2M   /   CAMPAIGN WORKFLOW")
    # Trace the documented route, without simulating a click or conversion.
    nodes=((195,("Meta + Google Ads",)),
           (367,("Landing pages","by destination")),
           (600,("Lead automation",)))
    x=71
    d.line((x,195,x,600),fill="#bdc5b0",width=4)
    end=195+round(405*ov.smooth(t/2.2))
    d.line((x,195,x,end),fill=GREEN,width=7)
    for y,lines in nodes:
        d.ellipse((x-13,y-13,x+13,y+13),fill=GREEN if end>=y else PAPER,
                  outline=GREEN,width=3)
        for j,line in enumerate(lines):
            put(d,110,y+58*j,line,54,GREEN)
    return im


def handoff(t):
    im=hero.copy()
    d=ImageDraw.Draw(im)
    put(d,49,70,"ARYAN SHUKLA",38,LIME)
    put(d,49,220,"I prioritise",68,PAPER)
    put(d,49,307,"the first fix.",68,PAPER)
    put(d,49,481,"Your team or M2M",53,LIME)
    put(d,49,553,"can deliver it.",53,LIME)
    return im


SHOTS=((0,brief),(3.6,decision),(7.4,webpage),(12,acquisition),(16.7,handoff))


def frame(t):
    i=max(i for i,(start,_) in enumerate(SHOTS) if t>=start)
    start,shot=SHOTS[i]
    dt=t-start
    im=shot(dt)
    if i and dt<.20:
        prev,fn=SHOTS[i-1]
        return Image.blend(fn(start-prev),im,ov.smooth(dt/.20))
    return im


if __name__=="__main__":
    ov.render(ROOT/"media","service-case",frame,poster_at=5.8)
