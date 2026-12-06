"""A portrait-led presentation of Aryan's four institutional session formats."""
import importlib.util
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("overview", ROOT / "render-overview.py")
ov = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ov)
ov.LENGTH = 20
ov.BEATS = (0, 2.2, 6.35, 10.6, 14.85, 18.45)
INK, PAPER, ACCENT, MUTED = "#191b1d", "#fbfaf7", "#a93c11", "#585a5a"
photo = Image.open(ROOT / "img/aryan.jpg").convert("RGB")
TOP = 437


def label(d, x, y, text, size, col=INK, anchor="lm"):
    ov.ty(d, x, y, text, size, col, anchor=anchor)


@lru_cache(maxsize=40)
def portrait(zoom):
    # Keep the eyes near the optical centre and the entire hairline in frame.
    scale = 1.52 + zoom / 400
    left = 448 - 625 / scale
    box = (left, 17, left + 1200 / scale, 17 + TOP / scale)
    # Extend the quieter edges with their actual colours, never stretch the face.
    padded = Image.new("RGB", (photo.width + 240, photo.height))
    padded.paste(photo, (120, 0))
    padded.paste(photo.crop((0,0,1,photo.height)).resize((120,photo.height)), (0,0))
    padded.paste(photo.crop((photo.width-1,0,photo.width,photo.height)).resize((120,photo.height)), (120+photo.width,0))
    hero = padded.resize((1200, TOP), Image.Resampling.LANCZOS,
                         box=(box[0]+120,box[1],box[2]+120,box[3]))
    shade = Image.new("L", (1200,1))
    shade.putdata([round(204*ov.smooth((477-x)/377)) for x in range(1200)])
    hero.paste(Image.new("RGB",hero.size,"#17181a"),(0,0),shade.resize(hero.size))
    return hero


SESSIONS = (
    ("Aryan", "Shukla", "Training for universities", "and startup incubators", ""),
    ("Founder", "cohort", "Founders work on their own ideas.", "They choose a first customer", "and an offer to test."),
    ("Startup", "1:1", "I review one startup at a time.", "We find where buyers drop out", "and decide what to fix first."),
    ("Student", "workshop", "I teach students to plan a project.", "They assign tasks, set deadlines", "and present their plan as a team."),
    ("Guest", "talk", "Your campus picks the topic.", "For example: how to find", "your first paying customer."),
    ("Aryan", "Shukla", "Plan a session with me.", "Who will attend?", ""),
)


def frame(t):
    i=max(n for n,start in enumerate(ov.BEATS) if start<=t)
    u=t-ov.BEATS[i]
    im=Image.new("RGB",(ov.W,ov.H),PAPER)
    im.paste(portrait(round(20*ov.smooth(u/3.8))), (0,0))
    d=ImageDraw.Draw(im)
    a,b,topic,line,end=SESSIONS[i]
    for j,s in enumerate((a,b)):
        label(d,50,192+j*81,s,70,"white")
    label(d,55,516 if end else 540,topic,58 if end else 68,ACCENT)
    for j,s in enumerate((line,end)):
        if not s:
            continue
        y=611+72*j if end else 638
        label(d,55,y+round(16*(1-ov.ease(u/.5))),s,54 if end else 66)
    span=(ov.BEATS[i+1] if i+1<len(ov.BEATS) else ov.LENGTH)-ov.BEATS[i]
    d.rectangle((0,TOP-8,round(1200*u/span),TOP),fill=ACCENT)
    return im


if __name__=="__main__":
    ov.render(ROOT/"media","cohort-session",frame,1.4)
