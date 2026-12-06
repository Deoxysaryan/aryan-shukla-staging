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
ov.BEATS = (0, 4.2, 8.4, 12.6, 16.8)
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


DECISIONS = [["Positioning","Why choose you?","I help you show buyers","what sets you apart."],["Budget","More ads?","I find where you lose buyers","before you spend more."],["Hiring","Doing it all?","We decide what to keep,","hire for or outsource."],["Leadership","Teams out of sync?","I give staff and agencies","one plan with clear roles."],["Your next step","Talk to Aryan","Bring me the decision","you’re stuck on."]]

def decision_map(im, i, dt):
    if i == 4:
        return
    # Slide the portrait aside to reveal the working decision, then reset for the next beat.
    p = ov.smooth((dt - .38)/.62) * ov.smooth((4.2 - dt)/.45)
    panel = Image.new("RGB", (560, 440), SHEET)
    pen = ImageDraw.Draw(panel)
    rows = (("Buyer", "Need", "Your offer"), ("Ad", "Website", "Sales call"),
            ("Keep", "Hire", "Outsource"), ("Your team", "Agency", "One plan"))[i]
    for j, word in enumerate(rows):
        q = ov.ease((dt-.7-.48*j)/.54)
        y = 75 + j*120
        if j:
            pen.line((69,y-94,69,y-94+round(68*q)), fill=ACCENT,width=6)
        pen.ellipse((43,y-26,95,y+26),fill=ov.mix_color(RULE,ACCENT,q))
        if q > .85:
            ov.check(pen,69,y,"white",14)
        if j == (2,1,1,2)[i]:
            pen.rounded_rectangle((118,y-44,118+round(390*q),y+44),12,
                                  fill="#c4ecdd")
        txt(pen,140+round(23*(1-q)),y,word,49,ov.mix_color(MUTED,INK,q))
    im.paste(im.crop((0,123,960,563)),(-round(265*p),123))
    im.paste(panel,(960-round(560*p),123))


def frame(t):
    i = max(j for j, start in enumerate(ov.BEATS) if start <= t)
    dt = t - ov.BEATS[i]
    topic, question, first, second = DECISIONS[i]
    im = portrait(1140 + round(54 * (1 - ov.ease(dt/1.6)))).copy()
    decision_map(im, i, dt)
    d = ImageDraw.Draw(im)
    d.rectangle((0,0,960,123), fill=INK)
    txt(d,47,59,"Aryan Shukla",55,"white")
    txt(d,913,60,"Founder audit",42,"#c4e6d7",anchor="rm")
    y = 519 + round(45*(1-ov.ease(dt/.35)))
    d.rectangle((0,y,959,959),fill=INK)
    txt(d,48,y+52,topic,39,"#9affa8")
    for j,start in enumerate(ov.BEATS):
        x = 580 + 66*j
        d.line((x,y+52,x+48,y+52),fill="#9affa8" if j<=i else "#476466",width=8)
    txt(d,48,y+148,question,65,SHEET)
    for j,line in enumerate((first,second)):
        p = ov.ease((dt-.16-.10*j)/.30)
        txt(d,49,y+253+j*68+round(18*(1-p)),line,53,ov.mix_color(INK,"#ffbe8e",p))
    return im


if __name__ == "__main__":
    ov.render(ROOT/"media","founder-buyer-journey",frame,poster_at=2.9)
