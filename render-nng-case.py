"""NNG: Aryan brings separate workstreams into register, then reads the report."""
import importlib.util
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("ov", ROOT / "render-overview.py")
ov = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ov)
ov.W, ov.H, ov.FPS, ov.LENGTH = 720, 900, 24, 20
ov.BEATS = (0, 2.65, 5.55, 8.15, 10.15, 13.05, 16.05)
portrait = Image.open(ROOT/"img/aryan-daylight.jpg").convert("RGB")
site = Image.open(ROOT/"img/nng.jpg").convert("RGB")
ink, ice, acid = "#102e32", "#f4f5e7", "#d4f888"


def frame(t):
    im = Image.new("RGB",(720,900),ink if t<12.5 else "#1d2540")
    d = ImageDraw.Draw(im)
    def txt(y,s,n,c=ice):
        ov.ty(d,360,y,s,n,c,anchor="mm")
    # Optical reveal: keep the photographic plane rigid as the aperture opens.
    q = ov.ease(t/.55)
    width = round(576+64*q)
    height = round(width*272/440)
    photo = portrait.resize((width,height),Image.Resampling.LANCZOS,(99,19,539,291))
    x,y=(720-width)//2,425-height//2
    mask=ov.rounded(photo.size,17)
    im.paste(photo,(x,y),mask)
    for j in range(3):
        # Registration rails snap into a common baseline on the action beat.
        shift=round((j-1)*17*(1-ov.smooth((t-5.55)/.75)))
        a=49+j*212
        d.line((a,211+shift,a+194,211+shift),fill=(ice,acid,"#80c8bd")[j],width=4)
    if t<2.65:
        txt(74,"Aryan Shukla",65)
        txt(150,"System integrator at NNG",43,acid)
        txt(701,"I led marketing across three teams.",36)
    elif t<5.55:
        txt(77,"Three vendors.",52)
        txt(147,"Three separate plans.",52)
    elif t<8.15:
        txt(77,"I aligned all three",52)
        txt(146,"on one plan.",58,acid)
    elif t<12.5:
        txt(76,"The team launched",51)
        txt(148,"NNG’s consultation site.",51,acid)
    else:
        txt(74,"Hiring at NNG" if t<15.6 else "Meta campaigns",47)
        txt(147,"I set up recruitment." if t<15.6 else "673 lead events",54,acid)
    if 2.65<=t<8.15:
        # Three misregistered pieces resolve into the delivered website.
        q=ov.smooth((t-5.55)/.8)
        strip=site.resize((648,252),Image.Resampling.LANCZOS).crop((0,37,648,176))
        for j,s in enumerate(("Editing","Web","Ads")):
            x=36+j*216+round((j-1)*19*(1-q))
            y=619+round((j%2)*22*(1-q))
            piece=strip.crop((216*j,0,216*(j+1),139))
            im.paste(piece,(x,y))
            if t<6.35:
                width=round(216*(1-q))
                if width:
                    cover=Image.new("RGB",(216,58),ink)
                    pen=ImageDraw.Draw(cover)
                    pen.text((108,29),s,font=ov.font(39,"Bold"),fill=ice,anchor="mm")
                    im.paste(cover.crop((0,0,width,58)),(x,y+40))
    elif 8.15<=t<12.5:
        # Reveal the actual linked controls, not a reconstruction of the page.
        if t<9.85:
            width=round(516+60*ov.ease((t-8.15)/.46))
            shot=site.resize((width,round(width*428/1100)),Image.Resampling.LANCZOS)
            im.paste(shot,((720-width)//2,627))
        else:
            txt(672,"Two ways to reach NNG",44)
            width=round(540+140*ov.ease((t-9.85)/.4))
            shot=site.resize((width,round(width*56/407)),Image.Resampling.LANCZOS,(61,372,468,428))
            im.paste(shot,((720-width)//2,718))
    elif t>=12.5:
        if t<15.6:
            txt(680,"We ran hiring ads for",45)
            txt(746,"sales and social roles.",44)
        else:
            txt(668,"54 were for recruitment.",44,acid)
            txt(816,"20 Oct to 30 Nov 2026",38)
            txt(739,"619 were from other campaigns.",37)

    return im


if __name__=="__main__":
    ov.render(ROOT/"media","nng-film",frame,1.5)
