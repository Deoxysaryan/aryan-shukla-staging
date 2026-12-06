"""Original home film: one portrait, three paths, a visible change on each path."""
from functools import lru_cache
from pathlib import Path
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parent
W, H = 1200, 750
CREAM, SILVER, PEACH, TEAL = "#fff8ed", "#bdc9c4", "#ffac74", "#9cdec9"
INK = "#17242b"
SHOTS = (0, 2.65, 7.85, 12.7, 18.1)


def ease(v):
    return 1-(1-min(1,max(0,v)))**3


@lru_cache(None)
def font(size,weight):
    import os
    base=Path(os.environ.get("SCALE_FILM_FONT_DIR",Path.home()/"Library/Fonts"))
    return ImageFont.truetype(str(base/f"PlusJakartaSans-{weight}.ttf"),size)


def label(d,x,y,txt,size,color=CREAM,anchor="mm",weight="Bold",width=None):
    face=font(size,weight)
    while width and d.textlength(txt,font=face)>width:
        size-=1
        face=font(size,weight)
    box=d.textbbox((x,y),txt,font=face,anchor=anchor)
    if box[0]<0 or box[2]>W or box[1]<0 or box[3]>H:
        raise ValueError((txt,box))
    d.text((x,y),txt,fill=color,font=face,anchor=anchor)


@lru_cache(None)
def stage():
    yy,xx=np.mgrid[:H,:W]
    brushed=np.random.default_rng(314).normal(0,.72,(H,W))
    light=10*np.maximum(0,1-abs(xx-W*.5)/580)+8*(1-yy/H)
    plate=np.stack([light*.65+15+brushed,light*.86+24+brushed,light+29+brushed],axis=2)
    im=Image.fromarray(np.uint8(np.clip(plate,0,255)))
    d=ImageDraw.Draw(im)
    for x in range(36,W,32):
        for y in range(194,565,32):
            d.point((x,y),fill="#47565b")
    return im


@lru_cache(None)
def portrait():
    im=Image.open(ROOT/"img/aryan-daylight.jpg").convert("RGBA")
    mask=Image.open(ROOT/"img/aryan-daylight-matte.png").convert("L").resize(im.size,Image.Resampling.LANCZOS)
    im.putalpha(mask)
    # Keep the microphone and gesture. The source photograph is not regenerated.
    return im.crop((155,12,470,327))


def subject(im,t,radius):
    d=ImageDraw.Draw(im);cx,cy=600,356
    rad=int(radius)
    box=(cx-rad,cy-rad,cx+rad,cy+rad)
    d.ellipse(box,fill="#37494a",outline="#718984",width=2)
    arc=rad+9
    deg=-90+int(23*t)
    for j in (0,180):
        d.arc((cx-arc,cy-arc,cx+arc,cy+arc),deg+j,deg+j+72,fill=PEACH,width=3)
    size=rad*2
    pic=ImageOps.fit(portrait(),(size,size),centering=(.5,.40))
    layer=Image.new("RGB",(size,size),"#37494a")
    layer.paste(pic,mask=pic.getchannel("A"))
    mask=Image.new("L",(size,size));ImageDraw.Draw(mask).ellipse((0,0,size-1,size-1),fill=255)
    im.paste(layer,(cx-rad,cy-rad),mask)


def wire(d,a,b,v,color=TEAL):
    x,y=a;u,w=b
    d.line((x,y,u,w),fill="#425355",width=2)
    p=min(max(v,0),1);q=(round(x+(u-x)*p),round(y+(w-y)*p))
    d.line((x,y,*q),fill=color,width=3)
    d.ellipse((q[0]-5,q[1]-5,q[0]+5,q[1]+5),fill=color)


def panel(d,x,y,w,h,fill):
    d.rounded_rectangle((x+3,y+6,x+w+3,y+h+6),15,fill="#152025")
    d.rounded_rectangle((x,y,x+w,y+h),15,fill=fill)


def orbit(d,dt):
    for x,yy,words,delay in ((211,342,("Founders","and businesses"),0),
                             (989,342,("Universities","and incubators"),.14),
                             (600,553,("Students and freshers",),.28)):
        p=ease((dt-delay)/.72)
        if not p:continue
        start=(600,357)
        end=(x,yy) if x==600 else (402 if x<600 else 798,yy)
        wire(d,start,end,p)
        if x==600:
            panel(d,351,yy-33,498,71,"#263a3c")
            label(d,x,yy+2,words[0],41)
        else:
            x+=round((1-p)*(-16 if x<600 else 16))
            for j,line in enumerate(words):
                label(d,x,yy-26+j*56,line,49,width=369)


def task(d,x,y,word,i,p):
    panel(d,x,y,303,64,"#edf1e7")
    d.ellipse((x+18,y+25,x+30,y+37),fill="#337763")
    label(d,x+49,y+31,word,38,INK,"lm",width=245)


def plates(d,t,side,rows):
    cx=207 if side=="left" else 995
    for j,s in enumerate(rows):
        p=ease((t-j*.11)/.6)
        if p<=0: continue
        yy=356+(j-(len(rows)-1)/2)*90
        wire(d,(600,356),(cx,yy),p,TEAL if side=="left" else PEACH)
        cy=yy+round(16*(1-p))
        tall=s=="Project management"
        half=44 if tall else 32
        panel(d,cx-187,cy-half,374,2*half,"#223e3d" if side=="left" else "#44362f")
        if tall:
            label(d,cx,cy-20,"Project",39)
            label(d,cx,cy+20,"management",39)
        else:
            label(d,cx,cy,s,42,width=352)


def shot(t,i):
    dt=t-SHOTS[i];im=stage().copy();d=ImageDraw.Draw(im)
    title=("Aryan Shukla","Founders and businesses","Universities and incubators",
           "Students and freshers","Aryan Shukla")[i]
    label(d,54,46,"SCALE WITH ARYAN",30,TEAL,"lm")
    d.line((55,82,1145,82),fill="#586263",width=2)
    label(d,600,140,title,62,width=1090)
    radius=round(155+8*(1-ease(dt/.65)))
    if i in (0,4):
        radius+=round(14*(1-ease((dt-.22)/.78))) if i==0 else 0
        orbit(d,dt-.35 if i==0 else dt+.35)
        footer="Marketing lead. Coach. Trainer." if i==0 else "Ask about an audit or training."
    elif i==1:
        wire(d,(339,359),(866,359),ease(dt/1.1))
        label(d,201,211,"WHAT TO CHECK",26,TEAL)
        for j,word in enumerate(("Offer","Website","Follow-up")):
            p=ease((dt-j*.12)/.66)
            task(d,round(48-(1-p)*83),246+j*82,word,j,p)
        p=ease((dt-.62)/.68)
        if p>0:
            xx=round(844+(1-p)*40)
            panel(d,xx,257,300,194,"#f5e6d1")
            label(d,xx+28,299,"AUDIT PLAN",26,"#754329","lm")
            d.line((xx+27,324,xx+269,324),fill="#ad967a",width=2)
            label(d,xx+28,360,"First fix",48,INK,"lm")
            if dt>1.65:
                label(d,xx+28,417,"Who owns it",38,INK,"lm")
        footer="Find what to fix before you spend."
    elif i==2:
        plates(d,dt,"left",("Your founders","Your students"))
        plates(d,dt-.35,"right",("Startup coaching","Skills workshops"))
        for j in range(2):
            p=min(1,max(0,(dt-1.35-j*.6)/.8))
            if 0<p<1:
                xx=round(743+p*75);yy=round(356+(2*j-1)*p*40)
                d.ellipse((xx-7,yy-7,xx+7,yy+7),fill=PEACH)
        footer="Bring hands-on training to your campus."
    else:
        learned=dt>=2.7
        shift=dt-2.7 if learned else dt
        plates(d,shift,"left",("Reach buyers","Follow up","Plan the work") if learned else
               ("Marketing","Sales","Project management"))
        plates(d,shift-.18,"right",("Act on feedback","Pitch an idea") if learned else
               ("Soft skills","Communication"))
        footer="Practise the work before your first job."
    subject(im,t,radius)
    if i in (0,4):
        # The lower label sits beyond the portrait and remains in the playback safe zone.
        label(d,600,619,footer,45)
    else:
        label(d,600,546,"ARYAN SHUKLA",28,PEACH)
        label(d,600,613,footer,49,width=1095)
    return im


def frame(t):
    i=max(j for j,s in enumerate(SHOTS) if t>=s)
    new=shot(t,i);dt=t-SHOTS[i]
    if i and dt<.16:
        return Image.blend(shot(SHOTS[i]-.01,i-1),new,ease(dt/.16))
    return new
