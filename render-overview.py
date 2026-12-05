"""Render the 18-second overview and original score. Requires Pillow, NumPy and FFmpeg."""

import math
import subprocess
import tempfile
import wave
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parent
W, H, FPS = 1200, 750, 30
LENGTH, RATE = 18, 48000
BEATS = (0, 3.1, 7.15, 11.2, 15.25)
IVORY, SOFT, ORANGE = "#fbf7f3", "#b6aca6", "#ff9a63"
FONT_ROOT = Path("/System/Library/Fonts/Supplemental")


@lru_cache
def font(size, bold=True):
    return ImageFont.truetype(str(FONT_ROOT / ("Arial Bold.ttf" if bold else "Arial.ttf")), size)


def text(draw, xy, value, size, fill=IVORY, anchor="la", bold=True):
    draw.text(xy, value, fill=fill, font=font(size, bold), anchor=anchor)


def clamp(x):
    return min(1, max(0, x))


def ease(x):
    return 1 - (1-clamp(x))**3


def backdrop():
    y, x = np.ogrid[0:H, 0:W]
    light = np.maximum(0, 1 - ((x-930)/900)**2 - ((y-350)/720)**2)
    grain = np.random.default_rng(701).normal(0, .52, (H,W))
    return Image.fromarray(np.uint8(np.dstack([12+v*light+grain for v in (34, 20, 14)])))


BG = backdrop()
source = Image.open(ROOT / "img" / "aryan.jpg").convert("RGB")
PORTRAIT = ImageOps.fit(source, (504, 534), centering=(.56, .42), method=Image.Resampling.LANCZOS)
MASK = Image.new("L", PORTRAIT.size)
ImageDraw.Draw(MASK).rounded_rectangle((0, 0, 503, 533), 26, fill=255)


def frame(scene, t, clock):
    im = BG.copy()
    d = ImageDraw.Draw(im, "RGBA")
    x0 = 66
    lift = round((1-ease(t/.55))*24)
    d.line((66, 83, 1134, 83), fill=(255,255,255,44), width=1)
    text(d, (66, 45), "SCALE WITH ARYAN", 21)
    text(d, (1134, 55), f"0{scene+1} / 05", 19, SOFT, "rm")

    if scene == 0:
        im.paste(PORTRAIT, (630, 110 + lift), MASK)
        d = ImageDraw.Draw(im, "RGBA")
        d.rounded_rectangle((630, 110+lift, 1133, 643+lift), 26, outline=(255,255,255,60), width=2)
        text(d, (x0, 190+lift), "ARYAN SHUKLA", 26, ORANGE)
        text(d, (x0, 248+lift), "Find what’s", 73)
        text(d, (x0, 334+lift), "holding back", 73)
        text(d, (x0, 420+lift), "sales.", 73, ORANGE)
        text(d, (x0, 545+lift), "Founder of M2M", 29, SOFT, bold=False)
    elif scene == 4:
        text(d, (600, 233+lift), "Find your", 79, IVORY, "mm")
        text(d, (600, 324+lift), "starting point.", 79, ORANGE, "mm")
        d.line((240, 425, 960, 425), fill=(255,255,255,55), width=1)
        text(d, (600, 477), "Founders  /  Institutions  /  Freshers", 35, IVORY, "mm")
        text(d, (600, 577), "Scale with Aryan", 25, SOFT, "mm", False)
    else:
        label, heading, sub, rows = {
            1: ("FOR FOUNDERS", ("Fix what", "stalls sales."), "Know what to fix first.", ("Offer", "Website", "Ads & follow-up")),
            2: ("FOR INSTITUTIONS", ("Train startup", "cohorts."), "Work on real businesses.", ("Positioning", "Go-to-market", "First experiments")),
            3: ("FOR STUDENTS & FRESHERS", ("Build skills", "for work."), "Marketing, sales, and projects.", ()),
        }[scene]
        text(d, (x0, 211+lift), label, 26, ORANGE)
        text(d, (x0, 270+lift), heading[0], 68)
        text(d, (x0, 350+lift), heading[1], 68)
        text(d, (x0, 468+lift), sub, 31, SOFT, bold=False)
        if scene == 3:
            text(d, (x0, 513+lift), "Communication and soft skills.", 31, SOFT, bold=False)

        d.rounded_rectangle((629, 151, 1133, 602), 24, fill="#201914", outline=(255,255,255,46), width=2)
        text(d, (665, 191), ("AUDIT", "COHORT PLAN", "STUDENT TRAINING")[scene-1], 24, ORANGE)
        if scene == 1:
            for i, row in enumerate(rows):
                progress = ease((t-.32-i*.48)/.5)
                if not progress:
                    continue
                x = 665 + int(24*(1-progress))
                y = 255 + i*94
                d.rounded_rectangle((x, y, 1096, y+72), 12, fill="#30241d", outline=(255,255,255,38), width=1)
                text(d, (x+18, y+35), f"0{i+1}", 24, ORANGE, "lm")
                text(d, (x+68, y+35), row, 31, IVORY, "lm")
                if progress>.95:
                    d.line([(1041,y+35),(1050,y+44),(1066,y+26)], fill=ORANGE, width=3, joint="curve")
            meter = ease((t-1.5)/.7)
            d.line((665, 565, 1096, 565), fill=(255,255,255,50), width=3)
            d.line((665, 565, 665+431*meter, 565), fill=ORANGE, width=3)
        elif scene == 2:
            for i, (row, glyph) in enumerate(zip(("Offer", "Launch", "Test"), ("01","02","03"))):
                p=ease((t-.22-i*.48)/.6)
                if p<=0:
                    continue
                x=665+145*i
                y=280+int(55*(1-p))
                d.rounded_rectangle((x,y,x+128,y+156), 14, fill="#342820", outline=(255,255,255,55),width=1)
                text(d,(x+64,y+56),glyph,36,ORANGE,"mm")
                text(d,(x+64,y+111),row,28,IVORY,"mm")
            if t>1.65:
                d.line((665,485,665+431*ease((t-1.65)/.65),485),fill=ORANGE,width=3)
                text(d,(881,526),"The founder's own startup",29,SOFT,"mm",False)
        else:
            pins=[(691,516),(832,449),(977,358)]
            for i, ((x,y), label) in enumerate(zip(pins,("Sales","Projects","Teamwork"))):
                p=ease((t-.22-i*.53)/.55)
                if p<=0:
                    continue
                if i:
                    sx,sy=pins[i-1]
                    d.line([(sx,sy),(x,sy),(x,sy+(y-sy)*p)],fill=ORANGE,width=4,joint="curve")
                d.ellipse((x-7,y-7,x+7,y+7),fill=ORANGE)
                text(d,(x+12,y-40),label,28,IVORY)

    d.line((66, 676, 1134, 676), fill=(255,255,255,42), width=2)
    d.line((66, 676, 66+1068*clamp(clock/LENGTH), 676), fill=ORANGE, width=2)
    return im


def video_frame(t):
    i = max(j for j,start in enumerate(BEATS) if start<=t)
    dt = t-BEATS[i]
    incoming = frame(i, dt, t)
    if i and dt<.20:
        return Image.blend(frame(i-1, BEATS[i]-BEATS[i-1], t), incoming, ease(dt/.20))
    return incoming


def score(path):
    """Original stereo synth score. No third-party samples."""
    music = np.zeros((int(LENGTH*RATE),2))

    def mix(start, sound, volume, pan=0):
        n = int(start*RATE)
        z = min(len(sound),len(music)-n)
        music[n:n+z,0] += sound[:z]*volume*math.sqrt((1-pan)/2)
        music[n:n+z,1] += sound[:z]*volume*math.sqrt((1+pan)/2)

    def pluck(start, note, level, pan):
        t = np.arange(int(RATE*1.8))/RATE
        f = 440*2**((note-69)/12)
        phase = 2*np.pi*f*t
        env = np.minimum(1,t/.02)*np.exp(-3.3*t)
        mix(start, env*(np.sin(phase)+.19*np.sin(2*phase)+.05*np.sin(3*phase)), level, pan)

    chords = [(45,57,60,64,71),(41,57,60,64,69),(48,55,59,64,67),(43,55,59,62,69),(45,57,60,64,69)]
    for index,(when,notes) in enumerate(zip(BEATS,chords)):
        t = np.arange(int(RATE*1.4))/RATE
        kick = np.sin(2*np.pi*(44*t+4.5*(1-np.exp(-17*t))))*np.exp(-8*t)*np.minimum(1,t/.015)
        mix(when+.035, kick, .23)
        for j,note in enumerate(notes):
            pluck(when+.11+j*.11,note,.1 if j==0 else .067, (-1)**j*.32)
        for k in range(1,6 if index<4 else 4):
            pluck(when+.60+k*.45,notes[1+k%4]+12,.042,(-1)**k*.23)
        for k in range(3):
            dt=np.arange(int(RATE*.12))/RATE
            tick=(np.sin(2*np.pi*1380*dt)+.4*np.sin(2*np.pi*2200*dt))*np.exp(-61*dt)*np.minimum(1,dt/.004)
            mix(when+.46+k*.48,tick,.033,(-1)**k*.35)
    full=np.arange(len(music))/RATE
    music *= np.minimum(1,(LENGTH-full)/.75)[:, None]
    pcm=np.int16(np.clip(music,-1,1)*32767)
    with wave.open(str(path),"wb") as wav:
        wav.setparams((2,2,RATE,0,"NONE","not compressed"))
        wav.writeframes(pcm.tobytes())


def render():
    with tempfile.TemporaryDirectory(prefix="scale-overview-") as tmp:
        audio=Path(tmp)/"score.wav"
        score(audio)
        mux=subprocess.Popen([
            "ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24",
            "-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i",str(audio),
            "-c:v","libx264","-crf","22","-preset","fast","-pix_fmt","yuv420p",
            "-af","loudnorm=I=-16:TP=-1.5:LRA=8","-c:a","aac","-b:a","128k","-ar","48000",
            "-movflags","+faststart","-shortest",str(ROOT/"media"/"scale-overview.mp4"),
        ],stdin=subprocess.PIPE)
        with mux.stdin:
            for n in range(FPS*LENGTH):
                mux.stdin.write(video_frame(n/FPS).tobytes())
        if mux.wait():
            raise RuntimeError("FFmpeg failed to render the overview")
    video_frame(.9).save(ROOT/"media"/"scale-overview.jpg",quality=87,optimize=True)


if __name__ == "__main__":
    render()
