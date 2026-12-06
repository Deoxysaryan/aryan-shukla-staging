"""Four founder problems and what Aryan does about each, in the page's order."""
import importlib.util
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("overview", ROOT / "render-overview.py")
ov = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ov)
ov.LENGTH = 20
ov.BEATS = (0, 5, 10, 15)

SCENES = (
    (("No clear positioning",),
     ("I clarify who should buy", "and why they'd choose you.")),
    (("Money spent in", "the wrong order"),
     ("I fix the path from ad to enquiry", "before you spend more.")),
    (("The founder is", "the whole team"),
     ("I help you decide who to hire.", "M2M can build your site or run ads.")),
    (("Hires and agencies", "pull apart"),
     ("I bring your team and agencies onto", "one plan, with an owner for each job.")),
)
PAPER, INK, ACCENT = "#faf9f6", "#191b1a", "#a33f0b"


def mark(d, scene, progress):
    x, y = 1050, 237
    if scene == 0:
        for r in (58, 37, 16):
            d.ellipse((x-r,y-r,x+r,y+r),outline=INK,width=4)
        dx=round(33*(1-progress))
        d.ellipse((x+dx-8,y-8,x+dx+8,y+8),fill=ACCENT)
    elif scene == 1:
        for j, length in enumerate((92,70,48)):
            yy=y-36+j*36
            d.ellipse((x-60,yy-5,x-50,yy+5),fill=ACCENT)
            d.line((x-34,yy,x-34+round(length*(.4+.6*progress)),yy),fill=INK,width=6)
    elif scene == 2:
        for j, (dx,dy) in enumerate(((-40,14),(40,14),(0,-24))):
            xx=x+dx+round(dx*(1-progress)*.35)
            c=ACCENT if j==2 else INK
            d.ellipse((xx-10,y+dy-22,xx+10,y+dy-2),outline=c,width=4)
            d.arc((xx-19,y+dy+2,xx+19,y+dy+40),180,360,fill=c,width=4)
    else:
        for dy in (-45,0,45):
            d.line((x-65,y+dy,x-30,y+dy,x+12,y),fill=INK,width=4)
        d.line((x+12,y,x+60,y),fill=ACCENT,width=5)
        xx=x+12+round(48*progress)
        d.ellipse((xx-7,y-7,xx+7,y+7),fill=ACCENT)


def frame(t):
    scene=min(int(t//5),3)
    dt=t-scene*5
    h,copy=SCENES[scene]
    im=Image.new("RGB",(ov.W,ov.H),PAPER)
    d=ImageDraw.Draw(im)
    ov.ty(d,66,81,"Aryan Shukla  /  For founders",40,INK)
    ov.ty(d,1134,81,f"0{scene+1} / 04",34,ACCENT,anchor="rm")
    d.line((66,134,1134,134),fill="#dbd8cf",width=2)
    mark(d,scene,ov.ease(dt/.7))
    for j,line in enumerate(h):
        ov.ty(d,63,229+j*86,line,76,ACCENT)
    for j,line in enumerate(copy):
        ov.ty(d,63,454+j*80,line,55,INK,"SemiBold")
    return im


if __name__ == "__main__":
    ov.render(ROOT/"media","founder-buyer-journey",frame,poster_at=1)
