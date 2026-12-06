"""Founder showcase: one portrait, one working audit brief. Render independently."""
import importlib.util
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("founder_studio", ROOT / "render-overview.py")
ov = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ov)
ov.W = ov.H = 960
ov.LENGTH, ov.FPS = 20, 30
# The original instrumental changes chord on each reveal and the final lockup.
ov.BEATS = (0, 1.7, 6.25, 10.45, 14.75, 18.25)
FACE = Image.open(ROOT / "img/aryan-daylight.jpg").convert("RGB")
INK, MUTED, ACCENT = "#142b30", "#475b5c", "#0b6656"
SHEET, RULE = "#fbfbf6", "#c6d3cc"


def txt(d, x, y, text, size, color=INK, weight="Bold", anchor="lm"):
    ov.ty(d, x, y, text, size, color, weight, anchor)


@lru_cache(maxsize=80)
def portrait(width):
    scale = width / FACE.width
    photo = FACE.resize((width, round(FACE.height*scale)), Image.Resampling.LANCZOS)
    im = Image.new("RGB", (960, 960), INK)
    # Fixed optical centre on the face, with a uniform scale in both axes.
    im.paste(photo, (round(480-width*.567), round(349-photo.height*.32)))
    return im


def brief(t):
    page = Image.new("RGB", (874, 257), SHEET)
    d = ImageDraw.Draw(page)
    d.line((29,75,845,75), fill=RULE, width=2)
    src = "Destination Pick" if t < 6.25 else "Founder audit"
    txt(d, 30, 38, src, 36, MUTED)
    if t < 6.25:
        # Only the published CTA is quoted; the audit framing is not historical copy.
        txt(d, 842, 38, "Positioning brief" if t < 3.1 else "Website CTA", 34, ACCENT, anchor="rm")
        if t < 3.1:
            txt(d, 30, 151, "Beyond travel packages", 59)
        else:
            dy = round(16*(1-ov.ease((t-3.1)/.4)))
            txt(d, 30, 137+dy, "“Plan Your Wedding”", 69, ACCENT)
            txt(d, 32, 213, "The invitation to couples", 40, MUTED)
    elif t < 10.45:
        txt(d, 842, 38, "Spend order", 34, ACCENT, anchor="rm")
        q = ov.smooth((t-7.05)/.72)
        # A fixed ranking gutter makes the swap visible without another title.
        for y,n in ((123,"1"),(200,"2")):
            txt(d,35,y,n,52,MUTED)
        # Move spend into a side lane before the two rows cross.
        dx = round(456*min(ov.smooth(q/.25),ov.smooth((1-q)/.25)))
        swap = ov.smooth((q-.25)/.5)
        txt(d,105+dx,123+round(77*swap),"More ads",49,MUTED)
        txt(d,105,200-round(77*swap),"Fix enquiry path",52,ACCENT)
    elif t < 14.75:
        txt(d, 842, 38, "Decide who to hire", 34, ACCENT, anchor="rm")
        txt(d,30,126,"Sales follow-up",54)
        q = ov.smooth((t-11.1)/1.05)
        d.line((60,206,738,206),fill=RULE,width=5)
        x = 30+round(318*q)
        d.rounded_rectangle((x,166,x+487,240),12,fill=ACCENT)
        txt(d,x+244,202,"Founder" if q<.5 else "Sales hire",49,"white",anchor="mm")
    else:
        txt(d,842,38,"One delivery plan",34,ACCENT,anchor="rm")
        q = ov.smooth((t-14.75)/.85)
        for i,(owner,job) in enumerate((("Sales team","Follow-up"),("Agency","Enquiry page"))):
            y = 121+i*82
            dx = round((1-q)*95)*(1 if i else -1)
            txt(d,125+dx,y,owner,46,ACCENT)
            txt(d,495-dx,y,job,48)
        d.line((66,121,66,121+round(82*q)),fill=ACCENT,width=5)
        for y in (121,203):
            d.ellipse((57,y-9,75,y+9),fill=ACCENT)
    return page


def frame(t):
    q = ov.smooth(t/1.25)
    im = portrait(1140+round(68*(1-q))).copy()
    d = ImageDraw.Draw(im)
    d.rectangle((0,0,960,123),fill=INK)
    txt(d,47,59,"Aryan Shukla",57,"white")
    txt(d,913,60,"Founder audit",43,"#c4e6d7",anchor="rm")
    # A single sheet rises from the desk and stays registered through all four edits.
    top = 570+round(397*(1-ov.ease((t-.85)/.85)))
    if top < 950:
        d.rounded_rectangle((51,top+10,925,top+267),12,fill="#384745")
        im.paste(brief(t),(43,top))
        d.rectangle((43,top,50,top+256),fill="#59b198")
    if t < 1.45:
        label = "Before you spend more."
        d.rectangle((42,622,912,731),fill=INK)
        txt(d,480,675,label,62,"white",anchor="mm")
    return im


if __name__ == "__main__":
    ov.render(ROOT/"media","founder-buyer-journey",frame,poster_at=4.3)
