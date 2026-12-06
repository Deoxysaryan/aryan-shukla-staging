"""A six-shot portfolio edit of original project assets, not rebuilt mockups."""
import importlib.util
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("ov", ROOT / "render-overview.py")
ov = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ov)
ov.W, ov.H, ov.FPS, ov.LENGTH = 960, 600, 24, 18
ov.BEATS = (0,3,6,9,12,15)
# Each pair moves from a design to its application; coordinates refer to source pixels.
shots = (
    ("dp_box","Destination Pick","Gift packaging",(85,12,673,371),"#521c2c"),
    ("dp","Destination Pick","Wedding enquiry site",(0,0,760,439),"#521c2c"),
    ("deuce_label","Vsasj Deuce","Label artwork",(0,0,760,506),"#242322"),
    ("deuce_bottle","Vsasj Deuce","Bottle identity",(140,0,760,427),"#242322"),
    ("auralis_logo","Auralis","Jewellery identity",(0,0,613,494),"#0c1931"),
    ("auralis_site","Auralis","Online storefront",(0,0,760,423),"#0c1931"),
)
assets=[Image.open(ROOT/"img"/(s[0]+".jpg")).convert("RGB").crop(s[3]) for s in shots]


def shot(i,dt):
    _,name,deliverable,_,bg=shots[i]
    src=assets[i]
    im=Image.new("RGB",(960,600),bg)
    q=ov.smooth(dt/3)
    # Preserve the whole composition while allowing a restrained camera move.
    scale=min(960/src.width,489/src.height)*(.96+.04*q)
    pic=src.resize((round(src.width*scale),round(src.height*scale)),Image.Resampling.LANCZOS)
    im.paste(pic,((960-pic.width)//2,(490-pic.height)//2))
    d=ImageDraw.Draw(im)
    d.line((34,501,926,501),fill="#ac9b84",width=2)
    ov.ty(d,34,551,name,46,"white")
    ov.ty(d,926,551,deliverable,39,"#f7ddb4",anchor="rm")
    return im


def frame(t):
    i=min(5,int(t//3))
    dt=t-3*i
    incoming=shot(i,dt)
    if i and dt<.28:
        return Image.blend(shot(i-1,3),incoming,ov.smooth(dt/.28))
    return incoming


if __name__=="__main__":
    ov.render(ROOT/"media","work-reel",frame,1.4)
