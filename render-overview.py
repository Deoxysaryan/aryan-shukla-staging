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


# These are the three homepage audience cards, in reading order.
HOME_BEATS = (0, 6.25, 12.5)
HOME_COPY = (
    ("Founders and businesses",
     ("I find what's stalling sales", "and show you what to fix first.")),
    ("Universities and incubators",
     ("I coach startup founders and run", "skills workshops for students.")),
    ("Students and freshers",
     ("I train you in marketing, sales,", "project management, soft skills", "and communication.")),
)
HOME_FACE = image_panel("aryan-daylight.jpg", (112, 112), (.70, .30))


def home_shot(shot, dt):
    im = Image.new("RGB", (W, H), "#faf9f6")
    d = ImageDraw.Draw(im)
    im.paste(HOME_FACE, (66, 58), rounded(HOME_FACE.size, 56))
    ty(d, 205, 88, "Aryan Shukla", 42)
    ty(d, 205, 141, "Who I help", 32, STEEL, "SemiBold")
    heading, lines = HOME_COPY[shot]
    for j in range(3):
        x = 955 + j * 63
        d.rounded_rectangle((x, 106, x+47, 113), 3, fill=EMBER if j == shot else RULE)
    y = 290 + round(10*(1-ease(dt/.38)))
    ty(d, 64, y, heading, 75, EMBER)
    for n, line in enumerate(lines):
        ty(d, 64, 419+n*77, line, 60, INK, "SemiBold")
    return im


def video_frame(t):
    i = max(j for j, start in enumerate(HOME_BEATS) if start <= t)
    dt = t - HOME_BEATS[i]
    incoming = home_shot(i, dt)
    if i and dt < .2:
        return Image.blend(home_shot(i-1, HOME_BEATS[i]-HOME_BEATS[i-1]),
                           incoming, smooth(dt/.2))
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
