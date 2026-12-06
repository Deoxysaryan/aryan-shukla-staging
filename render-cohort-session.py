"""Original paper-theatre animation: from a lecture screen to a marked-up brief."""
import importlib.util
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("overview", ROOT / "render-overview.py")
film = importlib.util.module_from_spec(spec)
spec.loader.exec_module(film)
film.LENGTH = 20
film.BEATS = (0, 2.8, 5.7, 7.9, 10.6, 13.7, 16.6)
INK, PAPER, RED, BLUE = "#192e46", "#fff9e9", "#b33827", "#254d87"


def label(d,x,y,s,size,color=INK):
    d.text((x,y),s,font=film.font(size,"Bold"),fill=color,anchor="lm")


@lru_cache(None)
def table():
    im=Image.new("RGB",(1200,750),"#aabec1")
    d=ImageDraw.Draw(im)
    for x in range(0,1200,29):
        d.line((x,0,x,750),fill="#9fb4b8")
    for y in range(0,750,29):
        d.line((0,y,1200,y),fill="#9fb4b8")
    d.rectangle((0,0,1200,84),fill=INK)
    label(d,48,42,"Your incubator",48,"white")
    label(d,724,42,"Illustrative workshop",43,"#d5e7df")
    return im


@lru_cache(None)
def screen():
    im=Image.new("RGB",(1070,480),"#ede6cf")
    d=ImageDraw.Draw(im)
    d.rectangle((18,16,1050,461),outline="#aaa78f",width=3)
    label(d,60,85,"A guest talk",64)
    label(d,60,197,"Founders hear:",52)
    label(d,60,279,"Know your buyer.",67,BLUE)
    # A lecturer at a lectern and rows of seated listeners, in two-colour ink.
    d.ellipse((829,73,896,140),fill=RED)
    d.polygon([(811,239),(820,153),(869,141),(920,173),(962,149),
               (974,160),(925,201),(893,193),(900,239)],fill=RED)
    d.polygon([(781,211),(930,211),(915,298),(796,298)],fill=INK)
    for row in range(2):
        for i in range(4):
            x=682+i*89+row*24;y=296+row*62
            d.ellipse((x,y,x+38,y+38),fill=BLUE)
            d.pieslice((x-13,y+30,x+54,y+90),180,360,fill=BLUE)
    return im


def frame(t):
    im=table().copy()
    d=ImageDraw.Draw(im)
    # The founder's folder stays in place when the overhead screen rolls away.
    d.rounded_rectangle((62,118,1145,708),20,fill="#748b90")
    d.rounded_rectangle((54,109,1137,698),20,fill="#e3ae50")
    d.rectangle((83,145,1110,677),fill=PAPER)
    label(d,109,187,"Founder's own startup",43,BLUE)
    label(d,109,258,"Campus lunch",73)
    # Custom screen-printed illustration: a handled lunch tin with a spoon.
    d.arc((921,171,1000,235),180,360,fill=INK,width=10)
    d.rounded_rectangle((870,198,1048,287),19,fill="#ef9966",outline=INK,width=6)
    d.line((875,226,1041,226),fill=INK,width=5)
    d.rounded_rectangle((947,216,969,240),5,fill=PAPER,outline=INK,width=3)
    d.line((1071,216,1060,285),fill=INK,width=7)
    d.ellipse((1059,180,1085,222),fill=INK)
    d.line((108,315,1081,315),fill="#b9b7a8",width=3)
    label(d,110,370,"Buyer",43,BLUE)
    label(d,375,370,"Everyone.",62)
    strike=film.smooth((t-8.0)/.6)
    if strike:
        d.line((371,380,371+300*strike,380-16*strike),fill=RED,width=7)
    if t>=8.6:
        label(d,375,440,"Students between labs",57,RED)
    if t>=10.6:
        label(d,110,525,"Offer",43,BLUE)
        label(d,375,525,"Prepaid lunch for pickup",55)
    if 5.65<=t<10.55:
        y=round(544+163*(1-film.ease((t-5.65)/.38)))
        d.rounded_rectangle((127,y,1071,y+87),12,fill=BLUE)
        label(d,158,y+43,"Aryan: Who has ten minutes to eat?",51,"white")
    elif t>=10.55:
        label(d,110,614,"Evidence",43,BLUE)
        label(d,375,614,"Paid orders, not likes.",52)
    elif t>=3.59:
        label(d,110,614,"Workshop",43,BLUE)
        label(d,375,614,"Work on your own offer.",52)
    # A carbon copy slides up over the original for the organiser to inspect.
    r=film.smooth((t-12.35)/.65)
    if r:
        card=review_copy()
        im.paste(card,(84,round(754-614*r)))
    rise=film.smooth((t-2.85)/.74)
    h=round(480*(1-rise))
    if h:
        im.paste(screen().crop((0,480-h,1070,480)),(65,130))
        d.rounded_rectangle((58,124+h,1142,141+h),8,fill=INK)
        d.line((599,140+h,599,172+h),fill=INK,width=5)
        d.ellipse((588,168+h,611,191+h),outline=INK,width=4)
    d.rounded_rectangle((44,99,1156,132),15,fill=INK)
    d.line((73,109,1128,109),fill="#637782",width=3)
    return im


@lru_cache(None)
def review_copy():
    im=Image.new("RGB",(1025,540),PAPER)
    d=ImageDraw.Draw(im)
    d.rectangle((0,0,1025,87),fill=BLUE)
    label(d,26,43,"Coordinator's copy",56,"white")
    label(d,733,44,"NOT RUN",42,"#ffdfa1")
    for i,(key,value) in enumerate((("Started with","Lunch for everyone"),
                                   ("Buyer","Students between labs"),
                                   ("Offer","Prepaid lunch for pickup"),
                                   ("Friday test","Take orders outside labs"),
                                   ("Pass if","5+ paid orders by noon"))):
        y=88+89*i
        if i==4:
            d.rectangle((0,y,1025,540),fill="#f7d692")
        d.line((24,y,1000,y),fill="#b9b7a8",width=2)
        label(d,25,y+44,key,43,BLUE)
        label(d,327,y+44,value,52)
    return im


if __name__=="__main__":
    film.render(ROOT/"media","cohort-session",frame,14)
