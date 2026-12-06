"""Rido Sports: one school buyer follows an infrastructure enquiry path."""
import importlib.util
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("overview", ROOT / "render-overview.py")
ov = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ov)
ov.LENGTH = 20
ov.BEATS = (0, 3.8, 6.5, 9, 11.8, 14.8, 17.4)
W, H = ov.W, ov.H
cream, chalk, green, red = "#fff7df", "#f3eddc", "#194e41", "#b63428"
site = Image.open(ROOT/"img/rido.jpg").convert("RGB")
plan = Image.new("RGB", (W,H), "#2a6558")
d = ImageDraw.Draw(plan)
for n in range(-H,W+H,42):
    d.line((n,0,n+160,H),fill="#337062")
for n in range(0,H,42):
    d.line((0,n,W,n),fill="#337062")
# A drafted basketball court, with the procurement note on top.
d.rectangle((110,177,1090,615),outline=chalk,width=5)
d.line((600,177,600,615),fill=chalk,width=4)
d.ellipse((528,324,672,468),outline=chalk,width=4)
for x,side in ((110,1),(1090,-1)):
    a,b=sorted((x,x+170*side))
    d.rectangle((a,321,b,471),outline=chalk,width=4)
    cx=x+170*side
    d.ellipse((cx-63,333,cx+63,459),outline=chalk,width=4)
    d.arc((x-260,166,x+260,626),-90 if side==1 else 90,90 if side==1 else 270,fill=chalk,width=4)


def slip(text, fill, w):
    im=Image.new("RGB",(w,88),fill)
    p=ImageDraw.Draw(im)
    ov.ty(p,27,42,text,43,cream if fill==green else "#212c28")
    return im


infra=slip("Sports infrastructure",green,510)
other=slip("Other offer", "#d4cdbb",316)


def pointer(d,x,y):
    d.polygon([(x,y),(x+13,y+52),(x+24,y+38),(x+39,y+59),
               (x+49,y+52),(x+34,y+31),(x+54,y+27)],fill="white",outline="#172725",width=3)


def frame(t):
    im=plan.copy()
    d=ImageDraw.Draw(im)
    if t<8.7:
        ov.ty(d,62,65,"RIDO SPORTS   /   ILLUSTRATIVE BUYER",32,cream)
        # The buyer's brief stays on the drawing as Aryan isolates the relevant offer.
        d.polygon([(85,210),(1080,194),(1102,495),(106,520)],fill="#173e35")
        d.polygon([(79,195),(1075,179),(1095,478),(99,501)],fill=cream)
        ov.ty(d,134,245,"SCHOOL SPORTS DIRECTOR",32,green)
        ov.ty(d,130,331,"We need a court quote.",76,"#162e26")
        shift=ov.smooth((t-3.8)/.65)
        if shift:
            x=round(145-760*(1-shift))
            im.paste(infra,(x,385))
            ox=round(663+585*ov.smooth((t-4.65)/.85))
            im.paste(other,(ox,385))
            p=ov.smooth((t-5.15)/1)
            x=round(177+420*p)
            d.line((177,460,x,457),fill="#ffd179",width=5)
            if t>=5.15 and p<1:
                d.polygon([(x,457),(x+13,489),(x+24,480)],fill="#dbc69f")
                d.line((x+19,484,x+76,562),fill="#e8a343",width=13)
        caption="Which Rido offer fits our school?" if t<3.8 else "Aryan separates the two offers."
        d.rectangle((0,620,W,H),fill="#153e34")
        ov.ty(d,60,679,caption,54,cream)
    elif t<15:
        # Push in on the actual site button without inventing an enquiry or a sale.
        zoom=ov.smooth((t-10.45)/2.1)
        width=round(748-472*zoom)
        height=round(width*590/1200)
        x=round(5+18*zoom)
        y=min(site.height-height,round(84+(339-84)*zoom))
        scene=site.crop((x,y,x+width,y+height)).resize((1200,590),Image.Resampling.LANCZOS)
        im.paste(scene,(0,0))
        pos=lambda sx,sy: (round((sx-x)*1200/width),round((sy-y)*590/height))
        if t>10.6:
            v=ov.smooth((t-10.6)/2.35)
            px,py=pos(103,428)
            pointer(d,round(981+(px-981)*v),round(496+(py-496)*v))
            if 13<t<13.65:
                rr=round(12+46*ov.ease((t-13)/.65))
                d.ellipse((px-rr,py-rr,px+rr,py+rr),outline=cream,width=3)
        d.rectangle((0,590,W,H),fill="#153e34")
        ov.ty(d,60,669,"M2M builds the enquiry page." if t<11.8 else
              "Now I can ask for a court quote.",56,cream)
    else:
        im=Image.new("RGB",(W,H),"#f5efdd")
        d=ImageDraw.Draw(im)
        ov.ty(d,66,82,"SEPARATE RESULT   /   RIDO SPORTS",34,green)
        ov.ty(d,63,187,"Meta cost per enquiry",75,"#182d26")
        for j,(month,amount) in enumerate((("May 2026","Rs 392"),("Aug 1-19, 2026","Rs 60"))):
            y=330+j*119
            d.line((66,y-50,1133,y-50),fill="#bcb7a5",width=2)
            ov.ty(d,66,y,month,54,"#182d26")
            ov.ty(d,1133,y,amount,76,green,anchor="rm")
        ov.ty(d,66,638,"This does not isolate the site's effect.",48,"#374b40")
    return im


if __name__=="__main__":
    ov.render(ROOT/"media","service-case",frame,poster_at=2.2)
