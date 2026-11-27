"""Composite house-style typography onto the sample frames and encode MP4.
usage: python3 scenes/sample_overlay.py [--frames 40,150 | --all]"""
import sys, os, json, glob, argparse, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "lib"))
from PIL import Image
from overlay import Canvas

ap = argparse.ArgumentParser()
ap.add_argument("--frames", default="")
ap.add_argument("--all", action="store_true")
a = ap.parse_args()

R = os.path.join(ROOT, "renders", "sample")
pts = json.load(open(os.path.join(R, "points.json")))
CUES = [
    (1, 66, "What if you spent an entire year", ()),
    (67, 160, "pretending to be a millionaire memecoin trader?", ("millionaire",)),
]


def comp(f, src, dst):
    c = Canvas(Image.open(src))
    c.vignette(0.18)
    c.series_mark(f)
    c.title_card(f, "DAY 0 — $43", "THE  REAL  BEDROOM", start=18, y=300)
    sx, sy, _ = pts["LaptopScreen"][f - 1]
    c.callout(f, (sx, sy), "WALLET BALANCE", "$43.00", start=48, side=1, dx=-20, dy=-250)
    c.subtitle(f, CUES)
    c.finish().save(dst)


os.makedirs(os.path.join(R, "comp"), exist_ok=True)
if a.frames:
    for f in map(int, a.frames.split(",")):
        comp(f, os.path.join(R, f"still_{f:04d}.png"), os.path.join(R, f"comp_still_{f:04d}.png"))
if a.all:
    for src in sorted(glob.glob(os.path.join(R, "f_*.png"))):
        f = int(os.path.basename(src)[2:6])
        comp(f, src, os.path.join(R, "comp", f"c_{f:04d}.png"))
    out = os.path.join(ROOT, "output", "sample_day0_bedroom_540x960.mp4")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "30", "-i", os.path.join(R, "comp", "c_%04d.png"),
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out],
                   check=True)
    print("wrote", out)
