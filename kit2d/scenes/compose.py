"""Concatenate renders/<scene>.mp4 in timeline order and mux audio/mix.wav -> output/EP<NN>.mp4"""
import os, sys, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from timeline import SCENES, EP

out_dir = os.path.join(ROOT, "output"); os.makedirs(out_dir, exist_ok=True)
lst = os.path.join(out_dir, "concat.txt")
with open(lst, "w") as f:
    for name, _ in SCENES:
        f.write(f"file '{os.path.join(ROOT, 'renders', name + '.mp4')}'\n")
out = os.path.join(out_dir, f"EP{EP:02d}.mp4")
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst,
                "-i", os.path.join(ROOT, "audio", "mix.wav"), "-map", "0:v", "-map", "1:a",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-r", "30",
                "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)
print(out)
