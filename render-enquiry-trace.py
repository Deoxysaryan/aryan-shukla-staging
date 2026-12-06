"""A quote request moves through a physical inbox. Illustration, not a client result."""
import importlib.util
import math
import wave
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("studio", ROOT / "render-overview.py")
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
s.LENGTH = 18
cuts = (0, 2.6, 5.0, 8.1, 11.1, 14.5)
ink, paper, orange, gray = "#161918", "#fffdf6", "#c34811", "#515851"


def ramp(t, a, b):
    return s.smooth((t-a)/(b-a))


def txt(d,x,y,words,size,color=ink,anchor="lm",weight="Bold"):
    d.text((x,y),words,font=s.font(size,weight),anchor=anchor,fill=color)


def backdrop():
    y,x=np.mgrid[:750,:1200]
    glow=np.clip(1-((x-710)/1050)**2-((y-90)/900)**2,0,1)
    n=np.random.default_rng(23).normal(0,.65,x.shape)
    a=np.stack([v+glow*b+n for v,b in ((224,26),(226,24),(220,24))],2)
    im=Image.fromarray(a.clip(0,255).astype('uint8'))
    d=ImageDraw.Draw(im)
    for xx in range(625,1140,20):
        for yy in range(130,622,20):
            d.point((xx,yy),fill="#b4bab1")
    return im


BG=backdrop()


@lru_cache(None)
def slip(stage):
    im=Image.new('RGBA',(518,308))
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((1,1,516,306),16,fill=paper,outline="#b6b7aa",width=2)
    d.rounded_rectangle((22,23,38,39),8,fill=orange)
    txt(d,52,31,"SALES ENQUIRY",25)
    for i in range(20):
        x=365+6*i
        d.line((x,20,x,46),fill=ink,width=1+(i*7%3))
    d.line((22,66,495,66),fill="#c1c1b5",width=2)
    txt(d,24,113,"Can I get",55)
    txt(d,24,178,"a quote?",62)
    for x in range(12,510,16): d.line((x,223,x+8,223),fill="#949486",width=2)
    for x in (0,518):d.ellipse((x-10,213,x+10,233),fill=(0,0,0,0))
    txt(d,24,262,("New request","Owner: unassigned","Owner: sales","Reply sent")[stage],34,
        (gray,orange,ink,"#195e40")[stage])
    return im


def metal():
    im=Image.new('RGBA',(586,126))
    mask=Image.new('L',im.size)
    pts=[(4,34),(30,4),(164,4),(194,34),(551,34),(581,60),(566,109),(552,120),(31,120),(9,102)]
    ImageDraw.Draw(mask).polygon(pts,fill=255)
    d=ImageDraw.Draw(im)
    for y in range(126):
        v=int(66+56*math.exp(-((y-35)/7)**2)+26*math.exp(-((y-113)/3)**2)-.23*y)
        d.line((0,y,586,y),fill=(v,v+3,v+4))
    d.line(pts+[pts[0]],fill="#afb4b4",width=3,joint="curve")
    for x in range(398,538,7):
        d.line((x,65,x-4,88),fill="#24282b",width=3)
    txt(d,37,75,"INBOX",28,"#faf9ef")
    im.putalpha(mask)
    return im


TRAY=metal()
def inspection(t):
    """A close inspection of the same ticket: trace, assign, then reply."""
    im=Image.new('RGBA',(580,428))
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((0,0,579,427),25,fill="#1c2425",outline="#677473",width=3)
    d.rounded_rectangle((24,22,47,45),6,fill="#fba477")
    txt(d,62,34,"SALES DESK",24,"#d4e1dc")
    d.line((25,68,553,68),fill="#52605f",width=2)
    txt(d,28,120,"Quote request",55,"#fafcf8")
    if t<8.1:
        for i,(label,v) in enumerate((("Website","Received"),("Inbox","Received"),("Reply owner","Missing"))):
            y=210+i*76
            color="#ffb086" if i==2 else "#b3ddcb"
            d.ellipse((32,y-10,52,y+10),fill=color)
            txt(d,72,y,label,33,"#f2f5ef")
            txt(d,548,y,v,31,color,"rm")
            if i<2:d.line((42,y+12,42,y+60),fill="#668777",width=3)
    elif t<11.1:
        txt(d,30,203,"Reply owner",32,"#b7c8c1")
        chosen=t>=9.53
        d.rounded_rectangle((25,235,553,318),13,fill="#ecf2e9" if chosen else "#39433f")
        txt(d,48,275,"Sales team" if chosen else "Assign owner",41,ink if chosen else paper)
        if chosen:
            d.line(((475,277),(489,290),(519,258)),fill="#26704f",width=7,joint="curve")
            txt(d,31,365,"Ready to reply",32,"#abdcc1")
        x=round(542-122*ramp(t,8.25,9.51)+60*ramp(t,9.7,10.5))
        y=round(398-115*ramp(t,8.25,9.51)+38*ramp(t,9.7,10.5))
        if not chosen or t<10.5:
            d.polygon(((x,y),(x+5,y+44),(x+17,y+32),(x+27,y+50),(x+39,y+44),(x+28,y+25),(x+47,y+23)),fill="#ffb686",outline=ink,width=3)
    else:
        arrive=ramp(t,11.1,11.7)
        y=round(202+37*(1-arrive))
        d.rounded_rectangle((25,y,550,y+106),20,fill="#eaf2ed")
        txt(d,46,y+52,"Your quote is ready.",43,ink)
        d.line(((38,366),(49,377),(68,352)),fill="#a4e5bc",width=6,joint="curve")
        txt(d,83,365,"Sent to buyer",34,"#b4e7c8")
    return im

shadow=Image.new('L',(680,170))
ImageDraw.Draw(shadow).ellipse((55,77,627,112),fill=120)
shadow=shadow.filter(ImageFilter.GaussianBlur(17))
lines=(("A buyer asks","for a quote."),("No one","replies."),("I trace the","handoff."),("Name one","reply owner."),("Now sales","replies."),("Know what","to fix first."))


def frame(t):
    im=BG.copy()
    j=max(i for i,a in enumerate(cuts) if t>=a)
    local=t-cuts[j]
    d=ImageDraw.Draw(im)
    txt(d,61,61,"SCALE WITH ARYAN",26)
    txt(d,1137,61,"AUDIT EXAMPLE",24,gray,"rm")
    d.line((61,100,1138,100),fill="#b5b8b0",width=2)
    dx=round(19*(1-s.ease(local/.28)))
    txt(d,60+dx,268,lines[j][0],74)
    txt(d,60+dx,355,lines[j][1],74,orange)
    # A single ticket travels continuously rather than resetting between shots.
    arrived=ramp(t,-.10,.62)
    lowered=ramp(t,2.6,3.02)
    found=ramp(t,5.0,5.52)
    sent=ramp(t,11.1,11.78)
    parked=ramp(t,14.5,15.13)
    yy=round(190-175*(1-arrived)+100*lowered-72*found-66*sent+35*parked)
    angle=9*(1-arrived)-5*arrived+5*found+4*sent-4*parked
    stage=0 if t<2.8 else 1 if t<8.6 else 2 if t<11.5 else 3
    im.paste("#686c63",(525,445,1205,615),shadow)
    card=slip(stage).rotate(angle,Image.Resampling.BICUBIC,expand=True)
    xx=round(850-card.width/2+50*(1-arrived))
    # The receipt enters the slot; no paper should show through its underside.
    if yy+card.height>545:card=card.crop((0,0,card.width,545-yy))
    im.paste(card,(xx,yy),card)
    if 5.15<t<7.45:
        y=yy+20+round(264*ramp(t,5.15,6.6))
        k=round(18*(1-ramp(t,7,7.45)))
        if k:
            d.line((xx-8,y,xx+card.width+8,y),fill=orange,width=3)
            for x in (xx-12,xx+card.width+8):
                d.rectangle((x,y-6,x+4,y+6),fill=orange)
    im.paste(TRAY,(558,450),TRAY)
    if t>=4.9:
        v=ramp(t,4.9,5.32)
        panel=inspection(t)
        ww=max(1,round(580*(.86+.14*v)))
        hh=max(1,round(428*(.86+.14*v)))
        if ww!=580:panel=panel.resize((ww,hh),Image.Resampling.LANCZOS)
        im.paste(panel,(round(850-ww/2),round(149+35*(1-v))),panel.getchannel('A').point(lambda a:round(a*v)))
    if j>=4:
        p=s.ease((t-11.1)/.45)
        d.line((582,575,582+round(525*p),575),fill="#428169",width=4)
    bottom=(("Request received","Website"),("No reply owner","Inbox"),("Check where it stops","Aryan's audit"),("Sales takes the lead","Team handoff"),("Send the quote","Customer reply"),("Before you spend more.","Scale with Aryan"))
    d.line((62,612,1137,612),fill="#b5b8b0",width=2)
    d.line((62,612,62+round(1075*t/18),612),fill=orange,width=4)
    txt(d,62,667,bottom[j][0],38)
    txt(d,1137,667,bottom[j][1],30,gray,"rm")
    return im


def sound(path):
    rate=48000
    a=np.zeros((18*rate,2))
    def tone(start,dur,freq,amp,decay,pan=0,glide=0):
        n=min(int(dur*rate),len(a)-round(start*rate))
        if n<=0:return
        t=np.arange(n)/rate
        ph=2*np.pi*(freq*t+glide*(1-np.exp(-20*t))/20)
        env=np.minimum(1,t/.009)*np.exp(-decay*t)*np.minimum(1,(dur-t)/.12)
        z=amp*(np.sin(ph)+.18*np.sin(ph*2))*env
        a[round(start*rate):round(start*rate)+n]+=z[:,None]*np.array([1-pan,1+pan])
    # Low felt pulses, paired receipt ticks, and a resolving three-note reply.
    for i in range(32):
        tone(i*.54,.5,(82.41,82.41,98,73.42)[(i//4)%4],.072,6,-.12)
        if i%4 in (0,3):tone(i*.54+.14,.55,(329.63,392,440)[i%3],.048,5,.22)
    for cue in (0,.52,2.6,5,6.6,8.1,8.6,11.1,14.5):
        tone(cue,.25,55,.18,17,0,110)
        tone(cue+.03,.22,990,.053,24,.3,280)
    for i,f in enumerate((392,494,587.33)):tone(11.53+.11*i,.95,f,.11,4,i*.13)
    for f in (146.83,220,293.66,369.99):tone(15.1,2.6,f,.04,1.4)
    with wave.open(str(path),'wb') as w:
        w.setparams((2,2,rate,0,'NONE','not compressed'))
        w.writeframes((a.clip(-1,1)*32767).astype('<i2').tobytes())


if __name__=='__main__':
    s.score=sound
    s.render(ROOT/'media','enquiry-trace',frame,6.82)
