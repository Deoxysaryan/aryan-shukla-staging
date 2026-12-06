"""AI workshop offer: Aryan chooses parts from two edits of one real reel."""
import importlib.util
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("overview", ROOT / "render-overview.py")
ov = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ov)
ov.W = ov.H = 960
ov.LENGTH = 19
ov.BEATS = (0, 3.5, 6.4, 9.4, 12.5, 16)
photo = Image.open(ROOT / "img/aryan-daylight.jpg").convert("RGB")
cover = Image.open(ROOT / "img/reels/Ddd5UtQh1wb.webp").convert("RGB")
# Keep the published headline and eyes; the Instagram overlay begins below them.
cover = cover.crop((0,0,360,276)).resize((960,736),Image.Resampling.LANCZOS)
white, mint, coral = "#fffdf7", "#a4f8d2", "#ffb29e"
# Readability fades, not a mask over the speaker's face.
y = np.arange(960)
alpha = np.interp(y, [0, 100, 405, 555, 660, 959],
                  [.55, .08, 0, .72, .96, .99])
shade = Image.fromarray(np.uint8(np.broadcast_to(alpha[:, None], (960, 960))*255))
night = Image.new("RGB",(960,960),"#10272b")


@lru_cache(3)
def portrait(width):
    h = round(width * photo.height / photo.width)
    pic = photo.resize((width,h),Image.Resampling.LANCZOS)
    # Original eyes at 55% x, 30% y. Set them at frame centre horizontally.
    left = round(width*.55-480)
    top = round(h*.30-300)
    return Image.composite(night,pic.crop((left,top,left+960,top+960)),shade)


def text(d,x,y,label,size,color=white):
    ov.ty(d,x,y,label,size,color,"Bold")


def frame(t):
    reveal=ov.ease(t/.85)
    width=round(1300+120*(1-reveal)+26*ov.smooth((t-11.7)/2.6))
    im=portrait(width).copy()
    d=ImageDraw.Draw(im)
    # Twin aperture blades open off the speaker rather than stretching the photo.
    blade=round(350*(1-reveal))
    if blade:
        d.polygon([(0,0),(blade,0),(max(0,blade-80),960),(0,960)],fill="#10272b")
        d.polygon([(960-blade,0),(960,0),(960,960),(1040-blade,960)],fill="#10272b")
    text(d,54,62,"AI WORKSHOP",39,mint)
    ov.ty(d,906,62,"Aryan Shukla",42,white,"Bold","rm")

    if t<3.5:
        lift=round(34*(1-reveal))
        text(d,54,566+lift,"ONE VIDEO BRIEF",41,mint)
        text(d,54,654+lift,"Edit this footage.",84)
        text(d,54,745+lift,"Make its thumbnail.",78)
    elif t<6.4:
        text(d,54,561,"SAME FOOTAGE. SAME BRIEF.",40,mint)
        text(d,54,662,"Claude Code",78)
        text(d,54,756,"and Codex.",78)
    elif t<12.5:
        text(d,54,538,"ARYAN'S CHOICE FOR THIS JOB",41,mint)
        text(d,54,635,"Cut",58,mint)
        text(d,397,635,"Claude Code",70)
        if t>=9.4:
            p=ov.ease((t-9.4)/.44)
            text(d,54,752,"Thumbnail",54,mint)
            text(d,397+round(38*(1-p)),752,"Codex",70)
    elif t<16:
        im=night.copy()
        im.paste(cover,(0,0))
        text(ImageDraw.Draw(im),54,796,"Published reel cover / detail",45,mint)
    else:
        text(d,54,551,"THE FINAL CHECK",40,mint)
        text(d,54,656,"Does the cut deliver",76)
        text(d,54,752,"what the cover promises?",65)
    return im


if __name__=="__main__":
    ov.render(ROOT/"media","ai-offer",frame,1.6)
