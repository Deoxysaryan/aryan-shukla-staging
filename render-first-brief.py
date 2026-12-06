"""Animate a student's workshop invitation from draft to shared poster."""
import importlib.util
from pathlib import Path
import sys

from PIL import Image, ImageDraw, ImageOps

ROOT = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("overview", ROOT / "render-overview.py")
ov = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ov)
ov.LENGTH, ov.BEATS = 20, (0, 3, 8, 11, 15)
ink, paper, blue, yellow = "#122b47", "#fffdf3", "#1743a2", "#ffdd68"


def text(d, x, y, s, size, color=ink):
    d.text((x, y), s, fill=color, font=ov.font(size, "Bold"), anchor="lt")


def poster(t):
    im = Image.new("RGB", (1030, 425), yellow)
    d = ImageDraw.Draw(im)
    # A folded CV with a pencil gives the invite a recognisable visual at thumbnail size.
    d.polygon([(723,52),(885,30),(953,83),(982,296),(755,324)], fill=paper)
    d.polygon([(885,30),(895,95),(953,83)], fill="#a5c0dd")
    for x, y, w in ((780,120,65),(787,160,129),(794,196,92),(800,231,110)):
        d.line((x,y,x+w,y-16), fill=ink, width=8)
    d.polygon([(860,250),(951,134),(970,149),(879,266),(848,280)], fill=blue)
    d.polygon([(848,280),(860,250),(879,266)], fill=ink)
    art=im.crop((713,20,995,328)).resize((141,154),Image.Resampling.LANCZOS)
    d.rectangle((0,0,1030,425),fill=yellow)
    im.paste(art,(852,16))
    if t<8:
        text(d,42,72,"Join our CV clinic",75)
        if t>=3:
            d.line((43,164,43+round(599*ov.smooth((t-3)/.45)),164),fill=blue,width=6)
    else:
        headline="Applying for internships?"
        text(d,42,44,headline[:round(len(headline)*ov.smooth((t-8)/1.1))],62)
        if t>=10:
            text(d,44,167,"Bring your CV. We’ll help you",50)
            text(d,44,234,"rewrite your opening lines.",50)
    d.rectangle((0,326,1030,425),fill=blue)
    if t>=12:
        text(d,42,345,"Reserve a seat",54,paper)
    return im


with Image.open(ROOT/"img/aryan.jpg") as pic:
    avatar=ImageOps.fit(pic.convert("RGB"),(80,80),centering=(.5,.28))
mask=Image.new("L",avatar.size)
ImageDraw.Draw(mask).ellipse((0,0,79,79),fill=255)


def frame(t):
    im=Image.new("RGB",(1200,750),"#e7edf0")
    d=ImageDraw.Draw(im)
    sent=t>=15
    text(d,68,44,"Class group" if sent else "Mira's draft for her class",53)
    d.line((68,131,1132,131),fill="#aec0c9",width=3)
    flyer=poster(t)
    p=ov.smooth((t-15)/.65)
    w=round(1030-80*p)
    if w!=1030:
        flyer=flyer.resize((w,round(w*425/1030)),Image.Resampling.LANCZOS)
    x,y=85+round(60*p),179+round(14*p)
    im.paste(flyer,(x,y))
    if 3<=t<8:
        dy=round(12*(1-ov.smooth((t-3)/.35)))
        im.paste(avatar,(86,624+dy),mask)
        text(d,190,615+dy,"Aryan",34,blue)
        text(d,190,666+dy,"Who needs this, and why would they come?",42)
    elif sent:
        text(d,150,627,"Mira shared the invitation",43,blue)
    return im


if __name__ == "__main__":
    ov.render(ROOT/"media","first-brief",frame,5.8)
