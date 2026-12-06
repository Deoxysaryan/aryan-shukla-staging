# /// script
# dependencies = ["Pillow>=10", "numpy"]
# ///
"""Render the scored NNG case study with: uv run render-nng-case.py."""
import importlib.util
from tempfile import TemporaryDirectory
from functools import lru_cache
from pathlib import Path
import subprocess

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
MEDIA = ROOT / "media"
W, H, FPS = 720, 900, 24
SECONDS = 22
SCENES = (0, 5, 10, 15)
INK, PAPER, GOLD = "#182827", "#faf8ef", "#ffbb7d"


@lru_cache(None)
def font(size):
    return ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", size)


def frame(t, site):
    starts = SCENES
    scene = sum(t >= start for start in starts[1:])
    age = t - starts[scene]
    dark = scene in (0, 3)
    bg, fg, accent = (INK, PAPER, GOLD) if dark else (PAPER, INK, "#794021")
    im = Image.new("RGB", (W, H), bg)
    d = ImageDraw.Draw(im)

    def ease(value):
        x = min(1, max(0, value))
        return x * x * (3 - 2 * x)

    def line(y, words, size, color=None):
        y += round(16 * (1 - ease(age / .38)))
        if d.textlength(words, font=font(size)) > W - 88:
            raise ValueError(f"Text exceeds safe width: {words}")
        d.text((44, y), words, font=font(size), fill=color or fg, anchor="lt")

    def website(y):
        w = round(620 + 42 * ease(age / 4.8))
        shot = site.resize((w, round(w * site.height / site.width)), Image.Resampling.LANCZOS)
        im.paste(shot, ((W - w) // 2, y))

    line(48, "TRANSFORMATION WITH NNG", 30, accent)
    d.line((44, 105, 676, 105), fill=fg, width=2)
    if scene == 0:
        line(156, "Aryan Shukla", 74)
        line(247, "Brand Manager", 46, accent)
        website(348)
        line(645, "I set up recruitment for", 47)
        line(707, "sales and social roles.", 47)
    elif scene == 1:
        line(162, "I coordinated", 68)
        line(246, "three teams.", 68)
        for i, role in enumerate(("Editing", "Web", "Ads")):
            x = 44 + 218 * i
            d.text((x, 418), role, font=font(46), fill=fg)
            d.rectangle((x, 493, x + int(145 * ease((age - i * .22) / .7)), 500), fill=accent)
        line(600, "I led the paid campaigns.", 48, accent)
    elif scene == 2:
        line(162, "The team built the", 61)
        line(246, "mobile-first website.", 59)
        website(394)
    else:
        line(141, "20 Oct to 30 Nov 2026", 40)
        line(204, "673", 140, accent)
        line(354, "Meta lead events", 64)
        line(439, "Across all campaigns,", 43)
        line(496, "including 54 hiring lead events.", 39)
        line(583, "Not hires or sales.", 43, accent)
        line(660, "Source: Meta Ads Manager", 34)
    return im


def main():
    with Image.open(ROOT / "img/nng.jpg") as source:
        site = source.convert("RGB")
    frame(1, site).save(MEDIA / "nng-film.jpg", quality=92)
    with TemporaryDirectory() as tmp:
        score = Path(tmp) / "score.wav"
        spec = importlib.util.spec_from_file_location("studio", ROOT / "render-overview.py")
        studio = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(studio)
        studio.LENGTH, studio.BEATS = SECONDS, SCENES
        studio.score(score)
        encode(site, score)


def encode(site, score):
    args = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt",
            "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", str(score),
            "-c:a", "aac", "-b:a", "160k",
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
            "-movflags", "+faststart", str(MEDIA / "nng-film.mp4")]
    with subprocess.Popen(args, stdin=subprocess.PIPE) as encoder:
        for n in range(SECONDS * FPS):
            encoder.stdin.write(frame(n / FPS, site).tobytes())
        encoder.stdin.close()
        if encoder.wait():
            raise RuntimeError("Film encoding failed")


if __name__ == "__main__":
    main()
