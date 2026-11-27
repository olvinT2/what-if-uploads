"""Final edit: upscale renders to 1080x1920, add typography/overlays/transitions, mux audio.
usage: python3 compose.py [--scenes s1,s2] [--out file.mp4] [--stills g1,g2]"""
import os, sys, json, argparse, subprocess
import numpy as np
from PIL import Image, ImageFilter, ImageDraw
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "lib"))
from overlay import Canvas, fade, ease, ACCENT
from timeline import SCENES, START, TOTAL, FPS, VO

W, H = 1080, 1920
RED, GREEN = (240, 104, 96), (110, 222, 150)
vo_meta = json.load(open(os.path.join(ROOT, "audio", "vo", "vo_lengths.json")))
ACC = {"s1": ("millionaire",), "s2a": ("eight",), "s2b": ("warren", "buffett"), "s3a": ("money",), "s3b": ("pretending",),
       "s4a": ("smart", "money"), "s4b": ("lunch",), "s5a": ("ninety-seven", "percent"), "s5b": ("quadrupled",),
       "s6a": ("memecoins",), "s6b": ("trading", "you"), "s7a": ("something",), "s7b": ("not",), "s7c": ("larper",)}


def build_cues():
    cues = []
    for key, (sc, lf) in VO.items():
        txt, dur = vo_meta["lines"][key], vo_meta["lengths"][key]
        def split(ws):
            if len(ws) <= 9:
                return [ws]
            mid = len(ws) / 2
            cands = [i for i in range(2, len(ws) - 1) if ws[i - 1][-1] in ",."]
            i = min(cands, key=lambda c: abs(c - mid)) if cands and min(abs(c - mid) for c in cands) < len(ws) / 3 else round(mid)
            return split(ws[:i]) + split(ws[i:])
        chunks = split(txt.split())
        total = sum(len(" ".join(c)) for c in chunks)
        g0 = START[sc] + lf - 1
        t = 0.0
        for c in chunks:
            d = dur * len(" ".join(c)) / total
            a = g0 + int(t * FPS)
            b = g0 + int((t + d) * FPS) + (6 if c is chunks[-1] else 0)
            cues.append((a, b, " ".join(c), ACC.get(key, ())))
            t += d
    return cues


CUES = build_cues()
ANCH = {}
for sc, _, _ in SCENES:
    p = os.path.join(ROOT, "renders", sc, "anchors.json")
    ANCH[sc] = json.load(open(p)) if os.path.exists(p) else {}


def A(sc, name, f):
    arr = ANCH[sc].get(name)
    if not arr:
        return None
    v = arr[min(f, len(arr)) - 1]
    if v is None or v[2] <= 0:
        return None
    return (v[0], v[1])


# ---------------------------------------------------------------- per-scene overlays
def ov_s1(c, f):
    if f < 150:
        c.series_mark(f)
    c.title_card(f, "WHAT IF?", "YOU  LARPED  FOR  A  WHOLE  YEAR", start=6, end=70, y=330)
    c.label(f, "THE  DREAM", 86, 146, y=300, size=30)
    c.callout(f, A("s1", "ANCHOR_Rich", f), "NET WORTH (IMAGINED)", "$4,200,000", start=96, end=146, side=1, dx=40, dy=-330)
    c.title_card(f, "DAY 0 — $43", "THE  REAL  BEDROOM", start=158, y=330)
    c.callout(f, A("s1", "ANCHOR_Laptop", f), "WALLET BALANCE", "$43.00", start=186, side=1, dx=-20, dy=-250)
    for cut in (81, 151):
        if cut <= f < cut + 4:
            c.flash((1 - (f - cut) / 4) * 0.85)


def ov_s2(c, f):
    c.label(f, "THE  FIRST  TRADE", 4, 70, y=300, size=32)
    c.callout(f, A("s2", "ANCHOR_Laptop", f), "UNREALIZED PROFIT", "+$8.00", start=160, end=196, side=-1, dx=-60, dy=-330, value_col=GREEN)
    c.bar(f, (540, 230), "CONFIDENCE", start=226, frac_from=0.14, frac_to=1.0, dur=34)
    c.chip(f, (540, 300), "STATUS", "NEXT WARREN BUFFETT", start=270)


def ov_s3(c, f):
    c.label(f, "TIME  FLIES  WHEN  YOU'RE  HODLING", 14, 70, y=300, size=28)
    c.title_card(f, "MONTH 1", "12  FOLLOWERS", start=84, end=250, y=300)
    c.chip(f, (540, 1330), "FAKE PROFITS POSTED", "+$276,650", start=196, end=250)
    c.callout(f, A("s3", "ANCHOR_Laptop", f), "REAL PORTFOLIO", "$19.00", start=262, side=1, dx=-20, dy=-280, value_col=RED)
    if 256 <= f < 259:
        c.flash((1 - (f - 256) / 3) * 0.6)


def ov_s4(c, f):
    c.title_card(f, "MONTH 3", "SELF-PROCLAIMED  SMART  MONEY", start=8, end=118, y=300)
    c.bubble(f, A("s4", "ANCHOR_BoyHead", f), "I'm basically a professional trader.", 58, 150, dy=-120)
    c.bubble(f, A("s4", "ANCHOR_FrHead", f), "Cool. Can I borrow $5?", 228, 246, dy=-120)
    c.bubble(f, A("s4", "ANCHOR_FrHead", 250), "Cool. Can I borrow $5?", 247, 300, dy=-60)
    c.chip(f, (540, 1330), "LUNCH BUDGET", "$0.00", start=300, value_col=RED)
    if 248 <= f < 251:
        c.flash((1 - (f - 248) / 3) * 0.7)


def ov_s5(c, f):
    c.title_card(f, "MONTH 6", "THE  EMPIRE  (IMAGINARY)", start=6, end=100, y=300)
    c.callout(f, A("s5", "ANCHOR_Cars", f), "GARAGE", "3 LAMBOS", start=20, end=64, side=1, dx=40, dy=-300)
    c.callout(f, A("s5", "ANCHOR_Penthouse", f), "PENTHOUSE", "$48,000,000", start=120, end=166, side=1, dx=60, dy=260)
    c.chip(f, (540, 300), "ASSETS UNDER MANAGEMENT", "$1.2 BILLION", start=182, end=244)
    c.label(f, "MEANWHILE,  IN  REALITY", 254, 300, y=300, size=34)
    c.callout(f, A("s5", "ANCHOR_Laptop", f), "ACTUAL BALANCE", "$2.74", start=264, side=1, dx=-20, dy=-280, value_col=RED)
    c.chip(f, (290, 300), "PORTFOLIO", "-97%", start=312, value_col=RED)
    c.chip(f, (790, 300), "CONFIDENCE", "×4", start=330)
    if 171 <= f < 174:
        c.flash((1 - (f - 171) / 3) * 0.8)
    if 249 <= f < 253:
        c.flash(0.9 * (1 - abs(f - 251) / 2), (10, 10, 16))


def ov_s6(c, f):
    c.title_card(f, "MONTH 9", "TRADING  24/7", start=4, end=56, y=300)
    c.label(f, "9:14 AM  ·  CLASS", 8, 58, y=1420, size=30)
    c.label(f, "7:30 PM  ·  FAMILY DINNER", 62, 118, y=1420, size=30)
    c.label(f, "3:47 AM", 123, 178, y=1420, size=40)
    a = A("s6", "ANCHOR_SleepHead", f)
    if a and 128 <= f <= 178:
        for i in range(3):
            ph = (f - 128 - i * 12) % 36
            if ph < 0 or f - 128 < i * 12:
                continue
            al = fade(ph, 0, 6, 26, 36)
            c.text((a[0] * W + 40 + ph * 2.2 + i * 18, a[1] * H - 80 - ph * 3.2 - i * 10), "z",
                   __import__("overlay")._font("PlayfairDisplay.ttf", 46 + i * 12, 700), alpha=al)
    c.big(f, "+1.02%", 190, 234, y=380, size=150, col=GREEN, font="Inter.ttf", wght=900)
    c.label(f, "NEW  ALL-TIME  HIGH", 196, 234, y=490, size=30, col=ACCENT)
    c.chip(f, (540, 300), "$FROGCEO", "-62%", start=262, value_col=RED)
    if 258 <= f < 262:
        c.flash((1 - (f - 258) / 4) * 0.8)
    for cut in (61, 121, 181, 236):
        if cut <= f < cut + 3:
            c.flash((1 - (f - cut) / 3) * 0.5)


def ov_s7(c, f):
    c.title_card(f, "DAY 365", "ONE  YEAR  LATER", start=6, end=150, y=300)
    c.chip(f, (540, 260), "FOLLOWERS", "37", start=212, end=288)
    c.chip(f, (540, 410), "WALLET BALANCE", "$0.82", start=226, end=288, value_col=RED)
    c.big(f, "2027 IS MY YEAR.", 400, None, y=430, size=96)
    if f > 420:
        c.label(f, "WHAT IF?  ·  EP. 01", 432, None, y=540, size=26)
    if 421 <= f < 425:
        c.flash((1 - (f - 421) / 4) * 0.9)


OV = {"s1": ov_s1, "s2": ov_s2, "s3": ov_s3, "s4": ov_s4, "s5": ov_s5, "s6": ov_s6, "s7": ov_s7}

_VIG = None


def vignette_layer():
    global _VIG
    if _VIG is None:
        c = Canvas(Image.new("RGB", (W, H), (0, 0, 0)))
        c.base = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        c.vignette(0.2)
        _VIG = c.base
    return _VIG


def whip(img, strength):
    if strength <= 0:
        return img
    a = np.asarray(img).astype(np.float32)
    acc = np.zeros_like(a)
    n = 9
    for i in range(n):
        s = int((i - n // 2) * strength * 14)
        acc += np.roll(a, s, axis=1)
    return Image.fromarray((acc / n).astype(np.uint8))


def frame(gf):
    for sc, rend, tot in SCENES:
        if START[sc] <= gf < START[sc] + tot:
            lf = gf - START[sc] + 1
            src = os.path.join(ROOT, "renders", sc, f"f_{min(lf, rend):04d}.png")
            img = Image.open(src).convert("RGB").resize((W, H), Image.LANCZOS)
            # whip transition at scene boundaries
            d_in, d_out = lf - 1, tot - lf
            st = max(0, (3 - d_in) / 3 if sc != "s1" else 0, (3 - d_out) / 3 if sc != "s7" else 0)
            img = whip(img, st)
            c = Canvas(img)
            c.base = Image.alpha_composite(c.base, vignette_layer())
            OV[sc](c, lf)
            c.subtitle(gf, CUES, y=1560)
            return c.finish()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scenes", default="")
    ap.add_argument("--out", default=os.path.join(ROOT, "output", "WHAT_IF_LARP_EP01_1080x1920.mp4"))
    ap.add_argument("--stills", default="")
    a = ap.parse_args()
    if a.stills:
        for gf in map(int, a.stills.split(",")):
            frame(gf).save(f"/tmp/comp_{gf}.png")
        return
    scs = a.scenes.split(",") if a.scenes else [s for s, _, _ in SCENES]
    g0 = START[scs[0]]
    g1 = START[scs[-1]] + dict((s, t) for s, _, t in SCENES)[scs[-1]]
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-ss", f"{g0 / FPS:.3f}", "-t", f"{(g1 - g0) / FPS:.3f}", "-i", os.path.join(ROOT, "audio", "mix.wav"),
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", a.out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for gf in range(g0, g1):
        p.stdin.write(frame(gf).tobytes())
        if gf % 150 == 0:
            print("frame", gf, flush=True)
    p.stdin.close(); p.wait()
    print("wrote", a.out)


if __name__ == "__main__":
    main()
