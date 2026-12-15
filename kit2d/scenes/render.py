"""Render scenes to renders/<scene>.mp4 (1080x1920, 30 fps, video only).
usage: python3 render.py s1 s2 ...   (no args = all scenes; existing files are skipped unless --force)"""
import os, sys, subprocess, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from timeline import SCENES, FPS
from episode import SCENE_FN
from draw import W, H

OUT = os.path.join(ROOT, "renders"); os.makedirs(OUT, exist_ok=True)


def render(name, dur):
    path = os.path.join(OUT, name + ".mp4")
    n = int(round(dur * FPS))
    p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                          "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast",
                          "-crf", "16", "-pix_fmt", "yuv420p", path + ".part.mp4"], stdin=subprocess.PIPE)
    t0 = time.time()
    for f in range(n):
        p.stdin.write(SCENE_FN[name](f / FPS).rgb_bytes())
    p.stdin.close(); p.wait()
    os.replace(path + ".part.mp4", path)
    print(name, n, "frames", round(time.time() - t0, 1), "s", flush=True)


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    force = "--force" in sys.argv
    for name, dur in SCENES:
        if args and name not in args:
            continue
        if not force and not args and os.path.exists(os.path.join(OUT, name + ".mp4")):
            continue
        render(name, dur)
