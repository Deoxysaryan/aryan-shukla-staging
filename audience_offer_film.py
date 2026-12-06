"""Render a page's offers in order, one audience-facing statement per scene."""
import importlib.util
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("overview", ROOT / "render-overview.py")
ov = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ov)


def render(stem, audience, scenes):
    ov.LENGTH = 20
    span = ov.LENGTH / len(scenes)
    ov.BEATS = tuple(i * span for i in range(len(scenes)))
    face = ov.image_panel("aryan-daylight.jpg", (96, 96), (.7, .3))
    mask = ov.rounded(face.size, 48)

    def frame(t):
        i = min(int(t / span), len(scenes)-1)
        heading, message = scenes[i]
        im = Image.new("RGB", (ov.W, ov.H), "#faf9f6")
        im.paste(face, (64, 55), mask)
        d = ImageDraw.Draw(im)
        ov.ty(d, 181, 82, "Aryan Shukla", 39)
        ov.ty(d, 181, 132, audience, 34, ov.STEEL, "SemiBold")
        ov.ty(d, 1134, 106, f"{i+1:02} / {len(scenes):02}", 35, ov.EMBER, anchor="rm")
        d.line((66, 186, 1134, 186), fill="#dbd8cf", width=2)
        offset = round(9 * (1-ov.ease((t-i*span)/.36)))
        for j, line in enumerate(heading):
            ov.ty(d, 64, 270+82*j+offset, line, 72, ov.EMBER)
        for j, line in enumerate(message):
            ov.ty(d, 64, 467+72*j, line, 54, ov.INK, "SemiBold")
        return im

    ov.render(ROOT/"media", stem, frame, 1)
