"""Render the Scale with Aryan overview and original score (Pillow, NumPy, FFmpeg)."""

import argparse
import math
import os
import subprocess
import tempfile
import wave
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parent
FONT_DIR = Path(os.environ.get("SCALE_FILM_FONT_DIR", Path.home() / "Library" / "Fonts"))
W, H, FPS, RATE, LENGTH = 1200, 750, 30, 48000, 20
BEATS = (0, 2.65, 5.45, 8.30, 11.30, 14.35, 17.75)
HERO_TIMES = (1.35, 4.45, 6.95, 10.05, 13.25, 16.40, 19.15)
INK, STEEL, CLOUD = "#17181b", "#45474d", "#63666d"
WHITE, LIGHT = "#ffffff", "#f5f6f7"
ORANGE, EMBER, RULE = "#ffae79", "#a53e0b", "#d9dce0"


def unit(x):
    return max(0, min(x, 1))


def ease(x):
    return 1 - (1 - unit(x)) ** 3


def smooth(x):
    p = unit(x)
    return p * p * (3 - 2 * p)


@lru_cache(None)
def font(size, weight):
    return ImageFont.truetype(str(FONT_DIR / f"PlusJakartaSans-{weight}.ttf"), size)


def ty(d, x, y, label, size, fill=INK, weight="Bold", anchor="lm"):
    face = font(size, weight)
    bounds = d.textbbox((x, y), label, font=face, anchor=anchor)
    if bounds[0] < 0 or bounds[2] > W or bounds[1] < 0 or bounds[3] > H:
        raise ValueError(f"Text outside frame: {label}: {bounds}")
    d.text((x, y), label, font=face, anchor=anchor, fill=fill)


def mix_color(a, b, amount):
    def rgb(c):
        return tuple(int(c[i:i+2], 16) for i in (1,3,5))
    return tuple(round(x + (y-x)*unit(amount)) for x,y in zip(rgb(a),rgb(b)))


def backdrop(dark=False):
    y, x = np.ogrid[0:H, 0:W]
    glow = np.maximum(0, 1 - ((x - 835) / 1050) ** 2 - ((y - 450) / 860) ** 2)
    if dark:
        channels = [9 + glow * 22, 10 + glow * 22, 12 + glow * 26]
    else:
        channels = [237 + glow * 17, 239 + glow * 15, 242 + glow * 13]
    return Image.fromarray(np.uint8(np.dstack(channels)))


DARK_BG, LIGHT_BG = backdrop(True), backdrop()


def image_panel(path, size, centering):
    with Image.open(ROOT / "img" / path) as im:
        return ImageOps.fit(im.convert("RGB"), size, method=Image.Resampling.LANCZOS,
                            centering=centering)


PORTRAIT = image_panel("aryan.jpg", (462, 538), (.56, .42))
RIDO = image_panel("rido.jpg", (510, 320), (.5, .5))


@lru_cache(None)
def rounded(size, radius):
    m = Image.new("L", size)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, size[0]-1, size[1]-1), radius, fill=255)
    return m


@lru_cache(None)
def shadow(size, radius, color):
    inset = 30
    s = Image.new("L", (size[0] + 60, size[1] + 60))
    s.paste(rounded(size, radius), (inset, inset))
    a = s.filter(ImageFilter.GaussianBlur(13)).point(lambda v: int(v * .30))
    result = Image.new("RGBA", s.size, color)
    result.putalpha(a)
    return result


def photo(im, src, xy, radius, shade="#12151b"):
    x, y = xy
    s = shadow(src.size, radius, shade)
    im.paste(s, (x - 30, y - 20), s)
    im.paste(src, xy, rounded(src.size, radius))


def eyebrow(d, label, ink=EMBER):
    d.rounded_rectangle((74, 69, 104, 76), 3, fill=ink)
    ty(d, 122, 72, label, 34, ink)


def check(d, x, y, color=EMBER, size=15):
    d.line(((x-size, y), (x-3, y+size*.65), (x+size, y-size*.65)),
           fill=color, width=5, joint="curve")


def icon(d, name, x, y):
    a = EMBER
    if name == "offer":
        d.ellipse((x-22, y-22, x+22, y+22), outline=a, width=4)
        d.ellipse((x-11, y-11, x+11, y+11), outline=a, width=4)
        d.ellipse((x-3, y-3, x+3, y+3), fill=a)
    elif name == "web":
        d.rounded_rectangle((x-23, y-19, x+23, y+19), 5, outline=a, width=4)
        d.line((x-21, y-7, x+21, y-7), fill=a, width=4)
    elif name == "ads":
        d.polygon(((x-22,y-5), (x+16,y-18), (x+16,y+18), (x-22,y+5)), outline=a, width=4)
        d.line((x-15, y+7, x-8, y+20), fill=a, width=4)
    else:
        d.rounded_rectangle((x-23, y-19, x+23, y+12), 8, outline=a, width=4)
        d.line(((x-13, y+11), (x-13, y+21), (x, y+11)), fill=a, width=4, joint="curve")


def opening(t):
    im = DARK_BG.copy()
    photo(im, PORTRAIT, (665 + round(42*(1-ease(t/.70))), 105), 34, "#000000")
    d = ImageDraw.Draw(im)
    eyebrow(d, "Scale with Aryan", ORANGE)
    lift = round(28 * (1 - ease(t/.58)))
    ty(d, 74, 213+lift, "Find what’s", 78, LIGHT)
    ty(d, 74, 309+lift, "holding back", 78, LIGHT)
    ty(d, 74, 405+lift, "sales.", 94, ORANGE)
    ty(d, 77, 543+lift, "Aryan Shukla", 41, LIGHT)
    ty(d, 77, 598+lift, "Founder of M2M", 33, "#c0c3ca", "SemiBold")
    return im


def audit(t):
    im = LIGHT_BG.copy()
    d = ImageDraw.Draw(im)
    eyebrow(d, "For founders & businesses")
    ty(d, 74, 187, "I audit what stalls sales.", 75)
    d.rounded_rectangle((74, 288, 1126, 608), 29, fill=WHITE, outline=RULE, width=2)
    d.line((600, 317, 600, 577), fill=RULE, width=2)
    d.line((106, 449, 1094, 449), fill=RULE, width=2)
    for i, (label, symbol) in enumerate((("Offer","offer"), ("Website","web"), ("Ads","ads"),
                                        ("Sales follow-up","sales"))):
        x, y = 114+520*(i%2), 368+160*(i//2)
        p = ease((t-i*.14)/.65)
        lift = round(14*(1-p))
        d.rounded_rectangle((x, y-32+lift, x+64, y+32+lift), 16, fill="#f8eae1")
        icon(d, symbol, x+32, y+lift)
        ty(d, x+90+round(16*(1-p)), y, label, 49)
    scan = 106 + round(988 * ease(t / 2.65))
    d.line((106, 609, scan, 609), fill=EMBER, width=5)
    return im


def delivery(t):
    im = LIGHT_BG.copy()
    d = ImageDraw.Draw(im)
    eyebrow(d, "The audit gives you a plan")
    p = ease(t/.90)
    d.line((1053, 199, 1053, 199+round(217*p)), fill=RULE, width=3)
    for i, (y, label) in enumerate(zip((199,304,409),
                                      ("What to fix first.", "Who owns it.", "What to measure."))):
        arrive = ease((t-i*.14)/.40)
        ty(d, 74+round(16*(1-arrive)), y, label, 83, mix_color("#f6f7f8", INK, arrive))
        if i==0 or 199+217*p>=y-4:
            d.ellipse((1026,y-26,1080,y+28),fill="#f7e6d9")
            check(d,1053,y, size=14)
    reveal = ease((t-.16)/.63)
    if reveal:
        d.rounded_rectangle((74, 651-round(156*reveal), 1126, 651), 24, fill=INK)
    if reveal>.80:
        ty(d, 600, 549, "Your team or M2M delivers.", 51, LIGHT, anchor="mm")
        ty(d, 600, 607, "Positioning, websites, search & ads", 40, "#d4d7db",
           "SemiBold", "mm")
    return im


def proof(t):
    im = LIGHT_BG.copy()
    d = ImageDraw.Draw(im)
    eyebrow(d, "Client result · Rido Sports")
    ty(d, 74, 174, "Cost per Meta enquiry", 65)
    y = 288 + round(25*(1-ease(t/.60)))
    photo(im, RIDO, (616, y), 23)
    d = ImageDraw.Draw(im)
    ty(d, 74, 314, "Rs 392", 94, STEEL)
    p = ease(t/.72)
    d.line((81, 395, 81+round(315*p), 395), fill=EMBER, width=5)
    if p>.92:
        d.line(((379,379),(399,395),(379,411)), fill=EMBER, width=5, joint="curve")
    arrive = ease((t-.12)/.59)
    ty(d, 74, 500 + round(28*(1-arrive)), "Rs 60", 127, mix_color("#f6f7f8", EMBER, arrive))
    ty(d, 78, 617, "May to Aug 2026", 39, STEEL, "SemiBold")
    return im


def campus(t):
    im = LIGHT_BG.copy()
    d = ImageDraw.Draw(im)
    eyebrow(d, "For universities & incubators")
    ty(d, 74, 205, "Train on real startups.", 79)
    p = ease(t/.85)
    d.line((77, 367, 77, 367+round(213*p)), fill=EMBER, width=5)
    labels = ("Founder cohorts", "1:1 startup reviews", "Student workshops")
    for i, label in enumerate(labels):
        y = 380+104*i
        r = round(11*ease((t-i*.12)/.32))
        d.ellipse((77-r,y-r,77+r,y+r), fill=EMBER)
        ty(d, 125+round(17*(1-ease((t-i*.08)/.5))), y, label, 60)
    for i, (x,y) in enumerate(((975,545),(1036,468),(1097,391))):
        q=ease((t-i*.13)/.65)
        if q:
            d.rounded_rectangle((x-30,y-round(100*q),x+17,y+22), 18,
                                fill=mix_color("#f6f7f8", "#ecb18d", q))
    return im


def skills(t):
    im = DARK_BG.copy()
    d = ImageDraw.Draw(im)
    eyebrow(d, "For students & freshers", ORANGE)
    ty(d, 74, 195, "Build skills for work.", 82, LIGHT)
    rows = (("Marketing", "Sales"), ("Project management",), ("Soft skills", "Communication"))
    for i, row in enumerate(rows):
        advance = ease((t-.08*i)/.49)
        y = 311 + i*111 + round(18*(1-advance))
        d.line((74, y-44, 74+round(1052*advance), y-44), fill="#3a3e46", width=2)
        ty(d, 76, y, row[0], 60, mix_color("#1d1e22", LIGHT, advance))
        if len(row)>1:
            ty(d, 624, y, row[1], 60, mix_color("#1d1e22", LIGHT, advance))
    d.line((74, 610, 74 + round(1052*ease(t/.93)), 610), fill=ORANGE, width=4)
    return im


def ending(t):
    im = DARK_BG.copy()
    d = ImageDraw.Draw(im)
    dy = round(18*(1-ease(t/.45)))
    ty(d, 600, 222+dy, "Scale with Aryan", 105, LIGHT, anchor="mm")
    ty(d, 600, 335+dy, "Marketing audits & practical training", 48, "#c3c6cc",
       "SemiBold", "mm")
    p = ease((t-.13)/.55)
    d.rounded_rectangle((359, 445+dy, 841, 545+dy), 50, fill=ORANGE)
    ty(d, 585, 495+dy, "Start an enquiry", 45, INK, anchor="mm")
    x = 778 + round(14*p)
    d.line((x-17, 495+dy, x+15, 495+dy), fill=INK, width=4)
    d.line(((x+3, 483+dy),(x+15,495+dy),(x+3,507+dy)), fill=INK, width=4, joint="curve")
    return im


SCENES = (opening, audit, delivery, proof, campus, skills, ending)


def video_frame(t):
    i = max(j for j, start in enumerate(BEATS) if start <= t)
    dt = t - BEATS[i]
    incoming = SCENES[i](dt)
    if i and dt < .17:
        outgoing = SCENES[i-1](BEATS[i] - BEATS[i-1])
        return Image.blend(outgoing, incoming, smooth(dt/.17))
    return incoming


def score(path):
    """Original instrumental score and transition cues; no samples or dialogue."""
    music = np.zeros((int(LENGTH*RATE), 2))

    def mix(start, signal, level, pan=0):
        n = round(start*RATE)
        z = min(len(signal), len(music)-n)
        if z <= 0:
            return
        music[n:n+z,0] += signal[:z] * level * math.sqrt((1-pan)/2)
        music[n:n+z,1] += signal[:z] * level * math.sqrt((1+pan)/2)

    def voice(start, note, span, level, pan=0, pad=False):
        t = np.arange(round(span*RATE))/RATE
        f = 440 * 2**((note-69)/12)
        ph = 2*np.pi*f*t
        if pad:
            envelope = np.minimum(1, t/.26)*np.minimum(1, (span-t)/.67)
            signal = np.sin(ph) + .21*np.sin(ph*2.002) + .08*np.sin(ph*3)
        else:
            envelope = np.minimum(1, t/.012)*np.exp(-4.8*t)*np.minimum(1, (span-t)/.13)
            signal = np.sin(ph + .22*np.sin(ph*2.001)) + .15*np.sin(ph*2)
        mix(start, signal*envelope, level, pan)

    chords = ((38,57,62,64),(41,57,60,64),(36,55,62,64),(43,57,59,62),
              (38,57,62,65),(41,57,64,67),(38,57,62,69))
    for i, (when, chord) in enumerate(zip(BEATS, chords)):
        span = (BEATS[i+1] if i+1<len(BEATS) else LENGTH) - when
        for j, note in enumerate(chord):
            voice(when, note, span+.32, .075 if j==0 else .031, (-1)**j*.26, pad=True)
        for j in range(5 if i<6 else 3):
            voice(when+.05+j*.39, chord[(j+1)%len(chord)]+(12 if j%3 else 0),
                  1.1, .091 if j==0 else .049, (-1)**j*.33)
        t = np.arange(round(RATE*.56))/RATE
        sweep = np.sin(2*np.pi*(48*t+2.8*(1-np.exp(-18*t))))
        mix(when, sweep * np.exp(-9*t)*np.minimum(1, t/.018), .12 if i in (0,3,6) else .075)
    clock = np.arange(len(music))/RATE
    music *= (np.minimum(1,clock/.05) * np.minimum(1,(LENGTH-clock)/.77))[:,None]
    with wave.open(str(path), "wb") as wav:
        wav.setparams((2, 2, RATE, 0, "NONE", "not compressed"))
        wav.writeframes(np.int16(np.clip(music,-1,1)*32767).tobytes())


def render(out, stem="scale-overview", frame=video_frame, poster_at=.95):
    out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="scale-overview-") as tmp:
        audio = Path(tmp)/"score.wav"
        score(audio)
        mux = subprocess.Popen([
            "ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24",
            "-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i",str(audio),
            "-c:v","libx264","-crf","19","-preset","fast","-pix_fmt","yuv420p",
            "-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709",
            "-af","loudnorm=I=-16:TP=-1.5:LRA=7","-c:a","aac","-b:a","128k","-ar","48000",
            "-movflags","+faststart","-shortest",str(out/f"{stem}.mp4"),
        ], stdin=subprocess.PIPE)
        try:
            with mux.stdin:
                for n in range(FPS*LENGTH):
                    mux.stdin.write(frame(n/FPS).tobytes())
        finally:
            mux.wait()
        if mux.returncode:
            raise RuntimeError("FFmpeg failed to render the overview")
    frame(poster_at).save(out/f"{stem}.jpg", quality=88, optimize=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out-dir", type=Path, default=ROOT/"media")
    parser.add_argument("--frames", action="store_true", help="Render hero frames only")
    args = parser.parse_args()
    if args.frames:
        args.out_dir.mkdir(parents=True, exist_ok=True)
        for index, t in enumerate(HERO_TIMES):
            video_frame(t).save(args.out_dir/f"beat-{index+1}.jpg", quality=89)
    else:
        render(args.out_dir)
