"""An illustrative campus-lunch workshop, staged around one table."""
import importlib.util
import math
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("overview", ROOT / "render-overview.py")
ov = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ov)
ov.LENGTH = 20
ov.BEATS = (0, 3.7, 7.8, 12.1, 15.2)
INK, WALL, PAPER = "#243632", "#e4e8d4", "#fff8e6"
GOLD, TEAL, RED = "#e2aa40", "#25605c", "#b95339"
SKIN, WOOD = "#b97852", "#ae7150"


def words(d, xy, text, size, color=INK, anchor="mm"):
    d.text(xy, text, font=ov.font(size, "Bold"), fill=color, anchor=anchor)


def limb(d, start, bend, end, sleeve, skin):
    d.line([start, bend], fill=sleeve, width=39)
    d.ellipse((bend[0]-18,bend[1]-18,bend[0]+18,bend[1]+18), fill=sleeve)
    d.line([bend, end], fill=skin, width=22)
    x,y=end
    d.ellipse((x-16,y-13,x+16,y+13), fill=skin)


def person(d, x, y, role, facing, t, reach):
    jacket,skin = {"Founder":(GOLD,SKIN),"Aryan":(TEAL,"#a66748"),
                   "Coordinator":("#71618b","#965c43")}[role]
    bob = round(3*math.sin(2*t))
    y += bob
    d.rounded_rectangle((x-78,y+77,x+78,y+255),34,fill=jacket)
    d.rectangle((x-14,y+46,x+17,y+87),fill=skin)
    d.ellipse((x-45,y-50,x+45,y+59),fill=skin)
    d.pieslice((x-49,y-57,x+48,y+38),155,348,fill=INK)
    if role=="Founder":
        d.ellipse((x-63,y-64,x-16,y-20),fill=INK)
        d.line((x-35,y-38,x+24,y-44),fill=RED,width=8)
    eye=x+facing*23
    d.ellipse((eye-4,y-3,eye+4,y+5),fill=INK)
    d.polygon([(x+facing*39,y),(x+facing*53,y+18),(x+facing*36,y+18)],fill=skin)
    d.line((x+facing*19,y+36,x+facing*33,y+32),fill=INK,width=3)
    words(d,(x,y+125),role,24,PAPER if role!="Founder" else INK)
    limb(d,(x+facing*58,y+145),(x+facing*85,y+184),reach,jacket,skin)


def tin(d, x, y):
    d.rounded_rectangle((x,y,x+119,y+45),13,fill=RED,outline=INK,width=4)
    d.rounded_rectangle((x-4,y-7,x+123,y+8),7,fill=PAPER,outline=INK,width=4)
    d.arc((x+38,y-24,x+80,y+2),180,360,fill=INK,width=5)


def bubble(d,x,lines,tail):
    w=775; y=54; h=158
    d.rounded_rectangle((x,y,x+w,y+h),30,fill=PAPER,outline=INK,width=4)
    d.polygon([(tail-26,y+h-4),(tail+26,y+h-4),(tail,y+h+40)],fill=INK)
    d.polygon([(tail-23,y+h-6),(tail+22,y+h-6),(tail,y+h+32)],fill=PAPER)
    for i,line in enumerate(lines):
        words(d,(x+40,y+48+i*64),line,54,anchor="lm")


def frame(t):
    im=Image.new("RGB",(1200,750),WALL)
    d=ImageDraw.Draw(im)
    d.rectangle((0,470,1200,750),fill="#a8b8a4")
    d.line((0,470,1200,470),fill=INK,width=4)
    # One wall clock remains in view when Aryan points to the lab break.
    cx,cy=620,330
    d.ellipse((cx-65,cy-65,cx+65,cy+65),fill=PAPER,outline=TEAL,width=9)
    for i in range(12):
        a=i*math.pi/6
        d.line((cx+49*math.sin(a),cy-49*math.cos(a),
                cx+55*math.sin(a),cy-55*math.cos(a)),fill=INK,width=3)
    d.line((cx,cy-42,cx,cy,cx+31,cy+14),fill=INK,width=7)
    swap=ov.smooth((t-11.7)/1)
    ax=round(929+460*swap)
    co=round(1430-470*swap)
    p=ov.smooth((t-3.5)/.65)*(1-ov.smooth((t-7.8)/.7))
    handoff=ov.smooth((t-12.1)/2.3)
    person(d,ax,341,"Aryan",-1,t,(ax-113-137*p,515-165*p))
    if swap:
        person(d,co,341,"Coordinator",-1,t,(co-125,515))
    fx=round(255+165*handoff)
    set_down=ov.smooth(t/1.15)
    write=ov.smooth((t-8.1)/.7)*(1-ov.smooth((t-11.5)/.6))
    founder_hand=(fx+123+110*handoff+44*write,520+22*write)
    person(d,fx,353,"Founder",1,t+.6,founder_hand)
    d.polygon([(0,560),(1200,560),(1200,750),(0,750)],fill=WOOD)
    d.line((0,561,1200,561),fill=INK,width=6)
    for i in range(2):
        tin(d,110+i*105,596+(i%2)*16)
    tin(d,round(374-54*set_down),round(527+69*set_down))
    if 8.1<=t<12.1:
        x=round(378+114*ov.smooth((t-8.1)/.8))
        y=round(555-25*ov.smooth((t-8.1)/.8))
        d.rounded_rectangle((x-84,y-53,x+118,y+40),5,fill=PAPER,outline=RED,width=8)
        words(d,(x+17,y-6),"PREORDERS",26)
    if t<3.7:
        bubble(d,90,["How many lunches","should I cook?"],251)
    elif t<7.8:
        bubble(d,315,["Aryan: Who has only","ten minutes to eat?"],913)
    elif t<12.1:
        bubble(d,90,["Students between labs.","I’ll take preorders."],251)
    elif t<15.2:
        # The same orange-edged test slip travels from founder to coordinator.
        x=round(505+310*handoff); y=round(530-32*math.sin(math.pi*handoff))
        d.rounded_rectangle((x-116,y-69,x+116,y+47),5,fill=PAPER,outline=RED,width=9)
        words(d,(x,y-10),"FRIDAY TEST",29)
        bubble(d,190,["For your review:","my Friday lunch test."],max(335,fx))
    else:
        # Eyeline match: close-up of the slip just received, held in both hands.
        d.rectangle((0,0,1200,750),fill=TEAL)
        d.polygon([(147,89),(1064,65),(1083,666),(166,689)],fill="#194b48")
        d.rounded_rectangle((142,62,1058,645),12,fill=PAPER,outline=RED,width=11)
        words(d,(600,134),"COORDINATOR’S COPY",39,TEAL)
        d.line((208,185,992,185),fill=RED,width=4)
        words(d,(600,267),"Friday, outside the labs",59)
        words(d,(600,391),"5 paid preorders",84,RED)
        words(d,(600,479),"by noon?",69)
        words(d,(600,571),"Test planned, not yet run",42,TEAL)
        for x,sgn in [(142,1),(1058,-1)]:
            d.polygon([(x-70*sgn,750),(x+80*sgn,750),(x+23*sgn,586),
                       (x-25*sgn,558)],fill="#71618b")
            d.ellipse((x-28,495,x+28,592),fill="#965c43")
    return im


if __name__=="__main__":
    ov.render(ROOT/"media","cohort-session",frame,5.4)
