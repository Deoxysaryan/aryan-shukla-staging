"""Illustrative marketing audit: follow one buyer, then change only the destination."""
import importlib.util
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("overview", ROOT / "render-overview.py")
ov = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ov)
ov.BEATS = (0, 3.95, 8.4, 12.55, 16.6)

INK, PAPER, ORANGE, GREEN = "#172626", "#faf9f6", "#ffae77", "#b5e0ce"
WHITE, RULE = "#ffffff", "#a9b9b3"


def seat(d, x, y, size, color):
    # Draw the same moulded chair at both scales so the group-to-one cut reads instantly.
    def poly(points, fill):
        d.polygon([(round(x+a*size), round(y+b*size)) for a,b in points], fill=fill)
    for a,b in ((-.28,.16),(.30,.05),(.12,.32)):
        poly([(a,b),(a+.045,b),(a+.045,b+.25),(a,b+.25)], INK)
    poly([(-.36,-.36),(.08,-.48),(.12,-.11),(-.32,.02)], color)
    poly([(.08,-.48),(.13,-.45),(.17,-.08),(.12,-.11)], INK)
    poly([(-.32,.02),(.12,-.11),(.39,.06),(-.06,.21)], color)
    poly([(-.32,.02),(-.06,.21),(.39,.06),(.39,.11),(-.06,.27),(-.32,.08)], INK)


def group(d, cx, cy, scale, color):
    for row in range(2):
        for col in range(3):
            seat(d,cx+(col-1)*scale*.88+row*scale*.24,cy+row*scale*.64-col*scale*.13,
                 scale,color)


def txt(d,x,y,s,n,c=INK,weight="Bold"):
    ov.ty(d,x,y,s,n,c,weight)


def cursor(d, t, start):
    p=ov.smooth((t-start)/.65)
    if t<start:
        return
    x,y=round(1060-445*p),round(653-100*p)
    pts=[(x,y),(x+8,y+41),(x+17,y+30),(x+28,y+47),(x+36,y+42),(x+25,y+26),(x+40,y+25)]
    d.polygon(pts,fill=INK,outline=WHITE,width=3)
    if .66 < t-start < 1:
        r=round(8+60*(t-start-.66))
        d.arc((x-r,y-r,x+r,y+r),175,295,fill=INK,width=3)


def scene(i, t):
    im=Image.new("RGB",(1200,750),PAPER)
    d=ImageDraw.Draw(im)
    txt(d,58,50,"ARYAN SHUKLA  /  MARKETING AUDIT",28)
    ov.ty(d,1142,50,"ILLUSTRATIVE EXAMPLE",26,"#50605b",anchor="rm")
    d.line((58,87,1142,87),fill=RULE,width=2)
    titles=("Your ad gets the click.","But look where it lands.","The buyer needs a team quote.",
            "Aryan's test: change the page.","Keep the ad. Keep the budget.")
    txt(d,56,160,titles[i],64)
    if i==2:
        d.rounded_rectangle((64,235,1136,625),radius=26,fill=INK)
        txt(d,107,307,"BUYER  /  TRAINING MANAGER",31,GREEN)
        txt(d,104,412,"I need a price for my team,",69,WHITE)
        txt(d,104,512,"not a ticket for myself.",69,WHITE)
        txt(d,64,681,"More ad spend won't fix that mismatch.",48)
    elif i<4:
        names=("AD","CURRENT PAGE","CURRENT PAGE","TEST PAGE")
        fields=(("Sales training","for your team","Explore team training"),
                ("Sales course","for individuals","Buy one seat"),
                ("Sales course","for individuals","Buy one seat"),
                ("Sales training","for teams","Request a team quote"))
        a,b,cta=fields[i]
        tint=(GREEN,"#edc9ba","#edc9ba",GREEN)[i]
        d.rounded_rectangle((64,235,1136,625),radius=26,fill=WHITE,outline=RULE,width=3)
        d.rounded_rectangle((798,250,1120,610),radius=20,fill=tint)
        if i in (0,3):
            group(d,951,407,83,"#fff8ed")
        else:
            seat(d,956,426,221,"#fff8ed")
        txt(d,106,291,names[i],32,"#4b5e57")
        txt(d,102,364,a,64)
        txt(d,102,435,b,64)
        d.rounded_rectangle((102,506,701,589),radius=13,fill=INK)
        ov.ty(d,402,546,cta,46,WHITE,anchor="mm")
        if i==0:
            cursor(d,t,2.88)
        foot=("A manager wants training for the whole team.",
              "The only option is to buy one seat.",
              "Where does a manager ask for a team price?",
              "Give the buyer a way to ask for team pricing.")[i]
        txt(d,63,681,foot,43)
    else:
        d.rounded_rectangle((63,237,1137,621),radius=26,fill=INK)
        txt(d,107,308,"SEND HALF THE AD CLICKS TO EACH PAGE",36,GREEN)
        txt(d,104,411,"Which page brings in",73,WHITE)
        txt(d,104,505,"more team enquiries?",73,WHITE)
        txt(d,64,681,"Test that before spending more on ads.",48)
    return im


def frame(t):
    i=max(i for i,v in enumerate(ov.BEATS) if t>=v)
    dt=t-ov.BEATS[i]
    im=scene(i,t)
    if i in (1,3) and dt<.27:
        # A horizontal page load connects the click to its destination.
        previous=scene(i-1,ov.BEATS[i]-.01)
        edge=round(1200*ov.smooth(dt/.27))
        previous.paste(im.crop((0,0,edge,750)),(0,0))
        return previous
    return im


if __name__ == "__main__":
    ov.render(ROOT/"media","founder-buyer-journey",frame,poster_at=1)
