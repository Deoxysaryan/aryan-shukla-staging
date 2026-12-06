# /// script
# dependencies = ["Pillow>=10"]
# ///
"""Render the silent NNG case study with: uv run render-nng-case.py."""
from functools import lru_cache
from pathlib import Path
import subprocess

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
MEDIA = ROOT / "media"
W, H, FPS = 720, 900, 24
INK, PAPER, GOLD = "#182827", "#faf8ef", "#ffbb7d"


@lru_cache(None)
def font(size):
    return ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", size)


def frame(t, site):
    scene = sum(t >= beat for beat in (4, 9, 14))
    dark = scene in (0, 3)
    bg, fg, accent = (INK, PAPER, GOLD) if dark else (PAPER, INK, "#794021")
    im = Image.new("RGB", (W, H), bg)
    d = ImageDraw.Draw(im)

    def line(y, words, size, color=None):
        d.text((44, y), words, font=font(size), fill=color or fg, anchor="lt")

    line(52, "TRANSFORMATION WITH NNG", 29, accent)
    d.line((44, 109, 676, 109), fill=fg, width=2)
    if scene == 0:
        line(164, "One practice.", 69)
        line(250, "Separate vendors.", 65)
        w = round(632 + 24 * min(t / 4, 1))
        shot = site.resize((w, round(w * site.height / site.width)), Image.Resampling.LANCZOS)
        im.paste(shot, ((W - w) // 2, 395))
        line(712, "Website, editing and ads", 40)
    elif scene == 1:
        line(164, "Aryan Shukla", 76)
        line(257, "Brand Manager", 45, accent)
        line(374, "I brought the teams", 53)
        line(444, "onto one marketing plan.", 50)
        for i, name in enumerate(("Website", "Editing", "Ads")):
            x = 46 + 215 * i
            if t >= 4.4 + .3 * i:
                d.line((x + 64, 606, x + 64, 650), fill=accent, width=5)
                d.text((x, 672), name, font=font(36), fill=fg)
        d.line((110, 606, 110 + int(430 * min(1, (t-4)/1.2)), 606), fill=accent, width=5)
    elif scene == 2:
        line(156, "A mobile-first", 65)
        line(236, "website went live.", 65)
        shot = site.resize((672, round(672 * site.height / site.width)), Image.Resampling.LANCZOS)
        im.paste(shot, (24, 367))
        line(700, "Meta lead generation", 43)
        line(758, "launched on 20 Oct.", 43, accent)
    else:
        line(167, "20 Oct to 30 Nov 2026", 48)
        line(275, "673", 177, accent)
        line(472, "Meta leads", 79)
        line(638, "Leads, not sales.", 48)
        line(750, "Source: Meta Ads Manager", 36)
    d.rectangle((0, H-8, round(W*t/20), H), fill=accent)
    return im


def main():
    with Image.open(ROOT / "img/nng.jpg") as source:
        site = source.convert("RGB")
    frame(1, site).save(MEDIA / "nng-film.jpg", quality=92)
    args = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt",
            "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-an",
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
            "-movflags", "+faststart", str(MEDIA / "nng-film.mp4")]
    with subprocess.Popen(args, stdin=subprocess.PIPE) as encoder:
        for n in range(20 * FPS):
            encoder.stdin.write(frame(n / FPS, site).tobytes())
        encoder.stdin.close()
        if encoder.wait():
            raise RuntimeError("Film encoding failed")


if __name__ == "__main__":
    main()
