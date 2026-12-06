"""Animate a magnetic lunch-tray whiteboard; all artwork is drawn here."""
import importlib.util
import math
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("overview", ROOT / "render-overview.py")
film = importlib.util.module_from_spec(spec)
spec.loader.exec_module(film)
film.LENGTH = 16
film.BEATS = (0, 2.9, 4.3, 6.2, 8.5, 10.8, 13.3)
ink, enamel, mint, coral = "#173a37", "#edf4e7", "#8dd5b3", "#e75632"
skins = ("#d39269", "#a2624f", "#edbb90", "#985e42")


@lru_cache(None)
def magnet(i):
    im = Image.new("RGBA", (120, 128))
    d = ImageDraw.Draw(im)
    d.ellipse((4, 9, 117, 124), fill="#868f81")
    d.ellipse((2, 2, 115, 117), fill=ink)
    d.ellipse((5, 4, 112, 111), fill=("#ffc77b", mint, "#afaee3")[i % 3])
    # Cut-paper bust with a scalloped hairline and a screen-printed collar.
    d.pieslice((14, 68, 105, 134), 200, 340, fill=ink)
    d.rounded_rectangle((32, 21, 87, 84), 24, fill=ink)
    d.rounded_rectangle((36, 32, 82, 82), 20, fill=skins[i % 4])
    for j in range(3 + i % 3):
        x = 34 + j * 9
        d.ellipse((x, 24-j%2*4, x+22, 44+j%2*4), fill=ink)
    for x in (48, 69):
        d.ellipse((x, 52, x+4, 58), fill=ink)
        if i % 3 == 0:
            d.ellipse((x-6, 47, x+11, 64), outline=ink, width=2)
    d.arc((52, 59, 68, 72), 15, 154, fill=ink, width=2)
    d.line((47, 82, 59, 95, 73, 81), fill="#fff4d9", width=4)
    return im


def frame(t):
    im = Image.new("RGB", (1200, 750), ink)
    d = ImageDraw.Draw(im)
    # Rolled metal rim, stamped recess, and a pale dot-grid writing surface.
    for inset, color in ((12, "#89a49b"), (17, "#ebf2e5"), (22, "#baccc1"),
                         (30, "#718f81"), (34, enamel)):
        d.rounded_rectangle((inset, inset, 1199-inset, 749-inset), 54-inset//2, fill=color)
    for x in range(65, 1140, 32):
        for y in range(141, 452, 32):
            d.ellipse((x,y,x+2,y+2), fill="#bdcfc2")
    film.ty(d, 68, 88, "Campus lunch", 53, ink)
    film.ty(d, 1130, 88, "Illustrative workshop", 43, ink, anchor="rm")
    d.line((68, 132, 1132, 132), fill="#8ba99b", width=3)
    p = film.smooth((t-3.8)/2.1)
    # The three selected magnets slide together as the rest leave the board.
    for i in range(12):
        x, y = 170+i%6*172, 227+i//6*140
        if i in (2, 3, 8):
            k = (2,3,8).index(i)
            x += (379+k*145-x)*p
            y += (299-y)*p
        else:
            x += (-1270 if i%6<3 else 1270)*p
        tile = magnet(i)
        im.paste(tile, (round(x-60),round(y-60)),tile)
    # One continuous marker stroke encircles the group and trails into the ticket.
    r = film.smooth((t-5.45)/1.15)
    pts = []
    for j in range(1+int(145*r)):
        a = 1.05 + j/144*2*math.pi
        pts.append((526+254*math.cos(a), 301+90*math.sin(a)+4*math.sin(3*a)))
    if len(pts)>1:
        d.line(pts, fill=coral, width=8, joint="curve")
    if r==1:
        d.line((pts[-1],(682,410),(694,470)), fill=coral,width=7)
    # Mechanical short-break timer, fixed to the selected group.
    q = film.smooth((t-5.4)/1.2)
    if q:
        cx, cy = round(1270-300*q), 300
        d.rounded_rectangle((cx-18,cy-107,cx+18,cy-82),7,fill=ink)
        d.ellipse((cx-91,cy-91,cx+91,cy+91), fill=ink)
        d.ellipse((cx-81,cy-81,cx+81,cy+81), fill="#fff6db")
        d.pieslice((cx-73,cy-73,cx+73,cy+73),-90,-90+round(120*q),fill="#ffab76")
        for j in range(12):
            a=j*math.pi/6
            d.line((cx+67*math.sin(a),cy-67*math.cos(a),cx+76*math.sin(a),cy-76*math.cos(a)),fill=ink,width=4)
        a=2.094*q
        d.line((cx,cy,cx+60*math.sin(a),cy-60*math.cos(a)), fill=ink,width=7)
    # The ticket stays registered to one slot as fresh lines feed upward.
    x,y=65,460
    d.rounded_rectangle((x-8,y-6,1143,y+19),10,fill=ink)
    paper=Image.new("RGB",(1070,221),"#fff3d6")
    pen=ImageDraw.Draw(paper)
    rows=(("FOUNDER","Our customer is","everyone."),
          ("ARYAN ASKS","Who has just minutes","to grab lunch?"),
          ("THE COHORT","Students between labs.","Offer lunch for pickup."))
    shift=sum(film.smooth((t-start)/.42) for start in (2.9, 6.2))
    for i,(label,a,b) in enumerate(rows):
        dy=round(225*(i-shift))
        for yy,line,size,col in ((26,label,33,"#8a371d"),(94,a,66,ink),(170,b,66,ink)):
            pen.text((37,yy+dy),line,font=film.font(size,"Bold"),fill=col,anchor="lm")
    im.paste(paper,(x,y+6))
    for j in range(0,1070,18):
        d.polygon(((x+j,y+226),(x+j+9,y+235),(x+j+18,y+226)),fill="#fff3d6")
    # Feed the full experiment ticket out of the same slot and hold for review.
    reveal = film.smooth((t-9.25)/.65)
    if reveal:
        ticket = experiment_ticket()
        h = round(ticket.height*reveal)
        if h:
            im.paste(ticket.crop((0,0,ticket.width,h)), (x,686-h))
    return im


@lru_cache(None)
def experiment_ticket():
    card = Image.new("RGB", (1070,546), "#fff3d6")
    pen = ImageDraw.Draw(card)
    pen.rectangle((0,0,1069,77), fill=ink)
    pen.text((34,39),"Cohort test plan",font=film.font(52,"Bold"),fill="white",anchor="lm")
    pen.text((1036,39),"NOT YET RUN",font=film.font(38,"Bold"),fill=mint,anchor="rm")
    fields = (("Assumption","Everyone buys lunch."),
              ("Buyer","Students between labs"),
              ("Offer","Lunch for pickup"),
              ("Friday test","Take preorders after lab."),
              ("Pass if","5+ paid orders by noon"))
    for i,(key,value) in enumerate(fields):
        y = 78+92*i
        if i == 4:
            pen.rectangle((0,y,1069,545), fill="#bee8ce")
        pen.line((32,y,1038,y),fill="#b3ad91",width=2)
        pen.text((32,y+46),key,font=film.font(43,"Bold"),fill="#755035",anchor="lm")
        pen.text((362,y+46),value,font=film.font(53,"Bold"),fill=ink,anchor="lm")
    return card


if __name__ == "__main__":
    film.render(ROOT/"media", "cohort-session", frame, 13.3)
