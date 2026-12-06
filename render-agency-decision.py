"""Follow one buyer from a commercial solar ad to the wrong enquiry form."""
import importlib.util
from pathlib import Path

from PIL import Image, ImageDraw, ImageOps

ROOT = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("overview", ROOT / "render-overview.py")
ov = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ov)
ov.LENGTH = 20
ov.BEATS = (0, 3.85, 7.55, 12.05, 16.6)
W,H=1200,750
INK="#142c30"
JADE="#12584d"
LIME="#d9ed98"
PAPER="#faf9f3"
WHITE="#ffffff"
EDGE="#bdc8bc"


def txt(d,x,y,text,size,color=INK):
    ov.ty(d,x,y,text,size,color)


def factory(d, x, y, scale):
    def pt(xy):
        return [(round(x+a*scale),round(y+b*scale)) for a,b in xy]
    def poly(points,fill):
        d.polygon(pt(points),fill=fill)
    poly([(0,0),(160,-70),(267,-18),(107,54)],"#d6e3df")
    poly([(0,0),(107,54),(107,124),(0,70)],"#eae9d7")
    poly([(107,54),(267,-18),(267,52),(107,124)],"#a1b8ae")
    for row in range(3):
        for col in range(4):
            a=19+col*33+row*27;b=-2-col*14+row*13
            poly([(a,b),(a+29,b-13),(a+51,b-2),(a+21,b+11)],"#2a5363")
            d.line(pt([(a+15,b-6),(a+36,b+5)]),fill="#678b93",width=2)
    for col in range(4):
        a=122+col*34;b=63-col*15
        poly([(a,b),(a+23,b-10),(a+23,b+7),(a,b+17)],"#365c62")
    poly([(24,42),(68,64),(68,100),(24,78)],"#697e76")


def pointer(d,t,x,y,click=False):
    d.polygon([(x,y),(x+6,y+43),(x+17,y+31),(x+29,y+49),
               (x+38,y+43),(x+26,y+25),(x+43,y+25)],fill=INK,outline=WHITE,width=3)
    if click:
        rr=round(12+22*t)
        d.arc((x-rr,y-rr,x+rr,y+rr),155,290,fill=JADE,width=4)


def page(im,state,t):
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((58,163,1142,674),radius=22,fill=WHITE,outline=EDGE,width=3)
    if state==1:
        d.rounded_rectangle((687,188,1117,648),radius=15,fill="#e4edda")
        factory(d,712,406,1.42)
        txt(d,101,242,"SPONSORED  /  SOLAR INSTALLER",30,JADE)
        txt(d,99,357,"Solar for",86)
        txt(d,99,453,"factories.",86)
        d.rounded_rectangle((98,537,618,626),radius=12,fill=INK)
        txt(d,134,581,"Get a site quote",49,WHITE)
        p=ov.smooth((t-5.98)/.75)
        if t>5.98:
            pointer(d,p,round(675-125*p),round(662-71*p),t>6.84)
    else:
        txt(d,105,226,"QUOTE FORM" if state==2 else "PROPOSED QUOTE FORM",35,JADE)
        txt(d,100,341,"What kind of home is it?" if state==2 else "What kind of site is it?",70)
        labels=("Flat","House") if state==2 else ("Factory","Warehouse")
        for j,label in enumerate(labels):
            x=103+505*j
            selected=state==3 and j==0 and t>13.7
            d.rounded_rectangle((x,428,x+460,546),radius=14,
                fill="#dceee0" if selected else PAPER,outline=JADE if selected else EDGE,width=4)
            d.ellipse((x+26,467,x+64,505),outline=JADE,width=3)
            if selected:
                d.ellipse((x+36,477,x+54,495),fill=JADE)
            txt(d,x+90,486,label,51)
        if state==2:
            p=ov.smooth((t-8.3)/1.15)
            pointer(d,p,round(383+510*p),520)
            if t>9.7:
                txt(d,105,609,"Neither fits a factory.",49,"#9b401d")
        else:
            txt(d,105,610,"Request a commercial quote",48,JADE)
            p=ov.smooth((t-12.8)/.9)
            pointer(d,p,round(680-260*p),round(615-102*p),13.72<t<14.05)


portrait=ImageOps.fit(Image.open(ROOT/"img/aryan-daylight.jpg").convert("RGB"),(365,340),centering=(.62,.36))


def frame(t):
    i=max(k for k,b in enumerate(ov.BEATS) if t>=b)
    im=Image.new("RGB",(W,H),INK if i in (0,4) else PAPER)
    d=ImageDraw.Draw(im)
    dark=i in (0,4)
    txt(d,57,54,"SCALE WITH ARYAN",33,LIME if dark else JADE)
    ov.ty(d,1141,54,"ILLUSTRATIVE AUDIT",27,WHITE if dark else INK,anchor="rm")
    if i==0:
        txt(d,62,213,"A solar founder asks Aryan:",49,LIME)
        txt(d,57,355,"Our ads get clicks.",86,WHITE)
        txt(d,57,466,"Why don't factories",86,WHITE)
        txt(d,57,573,"ask for quotes?",86,WHITE)
    elif i==4:
        im.paste(portrait,(728,210))
        txt(d,59,182,"ARYAN'S RECOMMENDATION",36,LIME)
        txt(d,56,301,"Fix the form.",77,WHITE)
        txt(d,56,406,"Keep ad spend",77,WHITE)
        txt(d,56,506,"the same.",77,WHITE)
        txt(d,59,638,"Then compare factory enquiries.",56,LIME)
    else:
        page(im,i,t)
        headlines={1:"I follow the factory buyer's click.",2:"The ad sends them here.",3:"Here's the form I'd test instead."}
        txt(d,60,117,headlines[i],48)
    return im


if __name__=="__main__":
    ov.render(ROOT/"media","founder-buyer-journey",frame,poster_at=1)
