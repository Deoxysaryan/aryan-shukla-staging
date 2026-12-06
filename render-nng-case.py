"""An illustrated edit of the published NNG case, using its actual homepage."""
import importlib.util
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("ov", ROOT / "render-overview.py")
ov = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ov)
ov.W, ov.H, ov.FPS, ov.LENGTH = 720, 900, 24, 20
ov.BEATS = (0, 2.1, 4.6, 7.1, 9, 13.1, 16.3)
site = Image.open(ROOT/"img/nng.jpg").convert("RGB")
ink, paper, green, gold = "#132e28", "#fff8e9", "#164936", "#f5cc85"


def lines(d, strings, y, size, color, step):
    for i, s in enumerate(strings):
        ov.ty(d, 42, y+i*step, s, size, color)


def frame(t):
    im = Image.new("RGB", (720,900), paper)
    d = ImageDraw.Draw(im)
    if t < 4.6:
        # Dr Garg's portrait is a detail of the delivered site, not session footage.
        p = ov.smooth(t/4.6)
        x, y, width = 731+12*p, 115+11*p, 367-20*p
        crop = (x, y, x+width, y+width*535/720)
        im.paste(site.resize((720,535), Image.Resampling.LANCZOS, crop),(0,0))
        lines(d, ["Dr. Narayani Garg  /  NNG"], 579, 35, green, 1)
        lines(d, ["“Before him, every", "vendor was doing", "their own thing.”"], 659, 56, ink, 68)
    elif t < 9:
        # Three separate strands physically join at the same destination.
        im.paste(ink,(0,0,720,900))
        lines(d, ["Aryan brought three", "teams onto one plan."], 110, 55, paper, 70)
        q = ov.smooth((t-5.1)/2.6)
        for j,(tag,color) in enumerate(zip(("Editing","Web","Ads"),(gold,"#9ed9c2","#f8ab91"))):
            x = 124+j*236
            ov.ty(d,x,353,tag,44,color,anchor="mm")
            path = [(x,410),(x,465),(360,565),(360,596)]
            for k in range(3):
                v=ov.unit(q*3-k)
                if v:
                    a,b=path[k:k+2]
                    d.line((a,(a[0]+v*(b[0]-a[0]),a[1]+v*(b[1]-a[1]))),fill=color,width=8)
        if t>7.35:
            w=round(580*ov.ease((t-7.35)/.65))
            if w>2:
                preview=site.resize((w,round(w*428/1100)),Image.Resampling.LANCZOS)
                im.paste(preview,((720-w)//2,596))
    elif t < 13.1:
        # Pull from the real homepage into its two actionable contact routes.
        q=ov.smooth((t-9.3)/2.0)
        box=tuple(a+(b-a)*q for a,b in zip((0,0,1100,428),(48,249,515,428)))
        shot=site.resize((720,round(720*(box[3]-box[1])/(box[2]-box[0]))),Image.Resampling.LANCZOS,box)
        lines(d, ["The team launched", "NNG’s website."], 131, 57, ink, 73)
        im.paste(shot,(0,305))
        lines(d, ["Visitors could book", "or ask on WhatsApp."], 686, 52, green, 68)
    else:
        im.paste(ink,(0,0,720,900))
        lines(d, ["Meta Ads Manager", "20 Oct to 30 Nov 2026"], 80, 36, paper, 49)
        lines(d, ["673"], 290, 152, gold, 1)
        lines(d, ["lead events across", "Aryan’s Meta campaigns"], 420, 46, paper, 61)
        # Encode the subset as part of the total, never as a second total.
        a,b=43,675
        d.rounded_rectangle((a,550,b,583),12,fill="#a5c1b0")
        end=a+round((b-a)*54/673*ov.smooth((t-15.45)/.65))
        if end>a:
            d.rectangle((a,550,end,583),fill=gold)
        if t>=15.8:
            d.line((a+25,583,a+25,630),fill=gold,width=4)
            lines(d, ["54 of those were for", "sales and social hiring."], 683, 49, gold, 64)
            lines(d, ["Lead events, not hires or sales."], 841, 37, paper, 1)
    return im


if __name__=="__main__":
    ov.render(ROOT/"media","nng-film",frame,1.2)
