"""Services short: follow two offers from a shared page to separate campaigns."""
import importlib.util
from pathlib import Path
from PIL import Image, ImageDraw

root = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("studio", root / "render-overview.py")
studio = importlib.util.module_from_spec(spec)
spec.loader.exec_module(studio)
studio.BEATS = (0, 4.1, 8.6, 12.3, 16.5)
ice, coral, chalk, ink = "#a0e0ec", "#ffa570", "#fcfaf7", "#15191c"
screen = Image.open(root / "img/rido.jpg").convert("RGB")


def routes(d, t, split):
    for i, col in enumerate((ice, coral)):
        def pos(u):
            sign = 1 if i else -1
            fork = studio.smooth((u-.32)/.45)
            y = sign * (92*(1-fork) + 74*fork*split)
            return (round(82+922*u), round(431+y))
        d.line([pos(k/200) for k in range(201)], fill=col, width=7)
        for k in range(3):
            x,y = pos((t*.17+k/3+.13*i)%1)
            d.ellipse((x-9,y-9,x+9,y+9),fill=chalk)
    for sign,col in ((-1,ice),(1,coral)):
        y=431+round(sign*74*split)
        edge=chalk if split<.05 else col
        d.rounded_rectangle((1003,y-35,1109,y+35),9,fill=ink,outline=edge,width=4)
        d.line((1005,y-15,1107,y-15),fill=edge,width=3)
        d.rounded_rectangle((1017,y-3,1043,y+21),3,fill=edge)
        for off in (1,13):
            d.line((1052,y+off,1095,y+off),fill=edge,width=3)


def frame(t):
    idx = max(i for i,start in enumerate(studio.BEATS) if t>=start)
    dt = t-studio.BEATS[idx]
    light = idx==3
    im = (studio.LIGHT_BG if light else studio.DARK_BG).copy()
    d = ImageDraw.Draw(im)
    fg,accent = (ink,studio.EMBER) if light else (chalk,coral)
    def label(x,y,s,n,c=None):
        studio.ty(d,x,y,s,n,c or fg)
    label(64,58,"RIDO SPORTS" if idx<4 else "SCALE WITH ARYAN",29,accent)
    d.line((64,103,1136,103),fill="#7c8185",width=2)
    label(930,58,"0%d / 05"%(idx+1),29)
    if idx==0:
        w=round(530+24*studio.smooth(dt/4.1))
        panel=screen.resize((w,round(w*screen.height/screen.width)),Image.Resampling.LANCZOS)
        studio.photo(im,panel,(1140-w,207),14)
        label(64,243,"Two offers.",82)
        label(64,350,"One page.",88,accent)
        label(68,520,"Which offer fits",45)
        label(68,580,"this buyer?",45)
    elif idx in (1,2):
        label(64,197,"One page for both offers." if idx==1 else "Give each offer its own path.",65)
        split=0 if idx==1 else studio.smooth(dt/1.05)
        routes(d,t,split)
        label(64,625,"Different buyers. One destination." if idx==1 else "Separate campaigns. Separate pages.",46)
    elif idx==3:
        label(64,190,"Google Ads conversion rate",60)
        for i,(x,s,pct) in enumerate(((68,"6.1%",.061),(603,"13.6%",.136))):
            label(x,354,s,115,studio.STEEL if not i else accent)
            label(x,467,"Before" if not i else "After",43)
            d.line((x,530,x+round(475*pct/.136*studio.ease((dt-i*.18)/.8)),530),
                   fill=studio.STEEL if not i else accent,width=12)
        label(64,644,"Recorded conversions per 100 ad interactions.",39)
    else:
        label(64,212,"What should you fix first?",76)
        label(64,350,"I identify the fix and how to measure it.",49)
        label(64,447,"Your team or M2M puts it into practice.",49)
        d.line((66,568,66+round(226*studio.ease(dt/.75)),568),fill=accent,width=6)
        label(64,641,"Discuss your audit with Aryan",43,accent)
    return im


if __name__=="__main__":
    studio.render(root/"media", "service-case", frame, 1.6)
