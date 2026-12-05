"""Render the landing page's three silent motion diagrams. Requires Pillow and FFmpeg."""
import math
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
FONT = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
W, H, FPS = 800, 500, 30
INK, PAPER, ORANGE, MUTED = "#191919", "#fff6ee", "#a94308", "#655750"
fonts = {n: ImageFont.truetype(FONT, n) for n in (24, 26, 30, 36, 44, 52)}


def ease(x):
    x = max(0, min(x, 1))
    return x * x * (3 - 2 * x)


def label(d, xy, value, size=30, color=INK, anchor="mm"):
    d.text(xy, value, font=fonts[size], fill=color, anchor=anchor)


def node(d, x, y, title, detail, w=264):
    d.rounded_rectangle((x-w/2, y-39, x+w/2, y+39), 8, fill="white", outline="#e2c7b3", width=2)
    label(d, (x, y-10), title, 26)
    label(d, (x, y+19), detail, 24, MUTED)


def edge(d, a, b, progress, t):
    tx, ty = (a[i] + (b[i]-a[i])*progress for i in (0, 1))
    d.line([a, (tx, ty)], fill=ORANGE, width=3)
    if progress > .97:
        k = (t * .65) % 1
        x, y = (a[i] + (b[i]-a[i])*k for i in (0, 1))
        d.ellipse((x-5, y-5, x+5, y+5), fill=ORANGE)


def frame(kind, t):
    im = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(im)
    for x in range(20, W, 24):
        for y in range(20, H, 24):
            d.ellipse((x, y, x+1, y+1), fill="#ecd9ca")
    d.rectangle((0, 0, W, 7), fill="#edcbb4")
    d.rectangle((0, 0, W*t/17, 7), fill=ORANGE)
    center = (400, 250)
    if kind == "role-map":
        title = "ARYAN SHUKLA"
        d.ellipse((342, 192, 458, 308), fill=INK)
        label(d, center, "AS", 44, "white")
        branches = [
            (400, 128, "Businesses", "Fix sales bottlenecks"),
            (150, 334, "Universities", "Train startup cohorts"),
            (650, 334, "Freshers", "Build sales skills"),
        ]
        for i, (x, y, name, detail) in enumerate(branches):
            p = ease((t-i*1.65+.65)/1.1)
            if p:
                edge(d, center, (x, y), p, t)
                if p > .85:
                    node(d, x, y, name, detail)
        d.ellipse((342, 192, 458, 308), fill=INK)
        label(d, center, "AS", 44, "white")
        foot = "Trainer  /  Mentor  /  Marketing lead"
    elif kind == "founder-journey":
        title = "WHEN SALES STALL"
        start = [(140, 140), (400, 140), (660, 140)]
        names = [("Offer", "Why choose you?"), ("Website", "Where leads drop"), ("Ads", "What spend returns")]
        for i, (point, words) in enumerate(zip(start, names)):
            p = ease((t-i*.65+.5)/1)
            if p > .85:
                node(d, *point, *words)
            edge(d, (point[0], 180), center, ease((t-3-i*.6)/1.3), t)
        if t >= 3.5:
            node(d, *center, "Aryan audits", "The full sales path")
        if t >= 7:
            edge(d, (400, 290), (400, 365), ease((t-7)/1.2), t)
        if t >= 8:
            node(d, 400, 365, "One plan", "Fix + owner + metric", 280)
        foot = "Your team executes. M2M can help." if t >= 10 else "Find the gap before spending more."
        if t >= 12.5:
            d.rectangle((0, 420, W, H), fill=INK)
            label(d, (400, 442), '"gave us a roadmap for growth."', 26, "white")
            label(d, (400, 474), "Sumir Chadha, Steam PRO", 24, "#ffad77")
            foot = ""
    elif kind in ("service-plan", "mentoring-plan"):
        service = kind == "service-plan"
        title = "FROM AUDIT TO ACTION" if service else "SKILLS FOR WORK"
        beats = [
            ("Review", "Offer, site and ads"),
            ("Prioritize", "Fix, owner, metric"),
            ("Deliver", "Your team or M2M"),
        ] if service else [
            ("Marketing + sales", "Reach and persuade buyers"),
            ("Project management", "Plan, track and deliver work"),
            ("Soft skills + communication", "Work and communicate clearly"),
        ]
        steps = [((400, 134+i*112), heading, detail) for i, (heading, detail) in enumerate(beats)]
        for i, (point, heading, detail) in enumerate(steps):
            if i:
                edge(d, steps[i-1][0], point, ease((t-i*3+1)/1.2), t)
        for i, ((x, y), heading, detail) in enumerate(steps):
            if t >= i*3:
                p = ease((t-i*3)/.45)
                node(d, x, y+(1-p)*12, heading, detail, 460)
                label(d, (128, y), "0"+str(i+1), 30, ORANGE)
        foot = "Track enquiries and sales after the fix." if service else "Training for students and freshers"
    else:
        title = "TRAIN ON REAL WORK"
        node(d, 400, 142, "Aryan", "Trainer and mentor")
        for i, (x, audience, problem, solution, result) in enumerate([
            (212, "Incubator founders", "Which offer will sell?", "Positioning + funnel", "A plan for the startup"),
            (588, "Students and freshers", "What skills do I need?", "Practical training", "Marketing, sales, projects"),
        ]):
            edge(d, (400, 181), (x, 243), ease((t-1.3-i*.9)/1.5), t)
            if t >= 2.5+i*.9:
                node(d, x, 245, audience, problem, 335)
            edge(d, (x, 284), (x, 365), ease((t-6-i*.6)/1.3), t)
            if t >= 7+i*.6:
                node(d, x, 365, solution, result, 335)
        foot = "Startup cohorts and student training"
    label(d, (400, 54), title, 36)
    if foot:
        label(d, (400, 462), foot, 26, ORANGE)
    return im


def render(kind):
    output = ROOT / "media" / f"{kind}.mp4"
    proc = subprocess.Popen([
        "ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
        "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-an", "-c:v", "libx264",
        "-crf", "22", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(output),
    ], stdin=subprocess.PIPE)
    with proc.stdin:
        for i in range(17 * FPS):
            proc.stdin.write(frame(kind, i/FPS).tobytes())
    if proc.wait():
        raise RuntimeError(f"Encoding failed for {kind}")
    frame(kind, 13).save(output.with_suffix(".jpg"), quality=87, optimize=True)


if __name__ == "__main__":
    import sys
    for name in sys.argv[1:] or ("role-map", "founder-journey", "campus-journey"):
        render(name)
