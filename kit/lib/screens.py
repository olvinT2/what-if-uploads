"""In-world screen graphics (PIL): fictional trading apps, social posts, phones, calendars.
Animated screens are written as image sequences dir/frame_0001.png ... for seq_mat()."""
import os, math, random
from PIL import Image, ImageDraw
from textures import font, TEX

BG, PANEL, TXT, MUTED = (16, 20, 28), (28, 34, 46), (238, 241, 247), (130, 140, 160)
GREEN, RED, GOLD = (96, 214, 132), (236, 92, 86), (244, 200, 92)


def F(size, w=600, name="Inter.ttf"):
    return font(name, size, w)


def frog(d, cx, cy, r, tie=True):
    g, dg = (118, 196, 108), (80, 150, 76)
    d.ellipse([cx - r, cy - r * 0.8, cx + r, cy + r * 0.9], fill=g)
    for s in (-1, 1):
        ex = cx + s * r * 0.48
        d.ellipse([ex - r * 0.34, cy - r * 1.05, ex + r * 0.34, cy - r * 0.38], fill=g)
        d.ellipse([ex - r * 0.2, cy - r * 0.9, ex + r * 0.2, cy - r * 0.5], fill=(255, 255, 255))
        d.ellipse([ex - r * 0.1, cy - r * 0.8, ex + r * 0.1, cy - r * 0.58], fill=(20, 20, 20))
    d.arc([cx - r * 0.5, cy - r * 0.1, cx + r * 0.5, cy + r * 0.45], 10, 170, fill=dg, width=max(2, int(r * 0.08)))
    if tie:
        d.polygon([(cx - r * 0.14, cy + r * 0.62), (cx + r * 0.14, cy + r * 0.62), (cx + r * 0.2, cy + r * 1.2),
                   (cx, cy + r * 1.45), (cx - r * 0.2, cy + r * 1.2)], fill=(214, 70, 70))


def chart(d, box, values, col, width=4, fill_alpha=None, rng=None):
    x0, y0, x1, y1 = box
    lo, hi = rng if rng else (min(values), max(values))
    rng = (hi - lo) or 1
    pts = [(x0 + i * (x1 - x0) / (len(values) - 1), y1 - (v - lo) / rng * (y1 - y0)) for i, v in enumerate(values)]
    d.line(pts, fill=col, width=width, joint="curve")
    return pts


def candles(d, box, n, seed, trend=0.0, col_up=GREEN, col_dn=RED, last=None):
    random.seed(seed)
    x0, y0, x1, y1 = box
    v = 0.5
    w = (x1 - x0) / n
    for i in range(n):
        o = v
        v = min(0.95, max(0.05, v + random.uniform(-0.08, 0.08) + trend))
        c = v
        if last is not None and i == n - 1:
            c = last
        up = c >= o
        hi_, lo_ = max(o, c) + random.uniform(0, 0.04), min(o, c) - random.uniform(0, 0.04)
        X = x0 + i * w + w / 2
        Y = lambda q: y1 - q * (y1 - y0)
        d.line([(X, Y(hi_)), (X, Y(lo_))], fill=col_up if up else col_dn, width=2)
        d.rectangle([X - w * 0.32, Y(max(o, c)), X + w * 0.32, Y(min(o, c)) + 1], fill=col_up if up else col_dn)


def header(d, w, title="FROGDEX"):
    d.rectangle([0, 0, w, 56], fill=(26, 31, 42))
    d.ellipse([20, 16, 44, 40], fill=GREEN)
    d.text((56, 14), title, font=F(26, 700), fill=TXT)
    d.rounded_rectangle([w - 190, 12, w - 20, 44], 14, fill=(48, 56, 74))
    d.text((w - 172, 15), "wallet · SOL", font=F(20, 500), fill=(190, 198, 215))


def ease(t):
    t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)


# ----------------------------------------------------------------- scene 2 ----
def s2_laptop_sequence(out_dir, n=330, w=800, h=520):
    """Trending list -> pick $FROGCEO -> buy $43 -> pump to $51."""
    os.makedirs(out_dir, exist_ok=True)
    rows = [("$FROGCEO", "+412%", True), ("$BONKWIF", "-18%", False), ("$CATGPT", "+33%", True), ("$RUGZILLA", "-61%", False)]
    random.seed(3)
    base = [1 + 0.02 * math.sin(i * 0.5) + random.uniform(-0.008, 0.008) for i in range(60)]
    for f in range(1, n + 1):
        im = Image.new("RGB", (w, h), BG); d = ImageDraw.Draw(im); header(d, w)
        if f < 70:   # trending list with cursor hover
            d.text((36, 74), "TRENDING ON SOLANA", font=F(22, 700), fill=MUTED)
            sel = ease((f - 25) / 12)
            for i, (tk, ch, up) in enumerate(rows):
                y = 116 + i * 92
                hl = sel if i == 0 else 0
                d.rounded_rectangle([28, y, w - 28, y + 78], 16, fill=tuple(int(PANEL[k] + (60 - PANEL[k] * 0.3) * hl * (k == 1)) for k in range(3)))
                if i == 0:
                    frog(d, 76, y + 40, 24)
                else:
                    d.ellipse([52, y + 16, 100, y + 64], fill=[(240, 170, 80), (200, 200, 220), (230, 110, 110)][i - 1])
                d.text((120, y + 22), tk, font=F(32, 800), fill=TXT)
                d.text((w - 60, y + 24), ch, font=F(30, 700), fill=GREEN if up else RED, anchor="ra")
            # cursor
            cx, cy = 700 - 380 * ease((f - 5) / 20), 470 - 300 * ease((f - 5) / 20)
            d.polygon([(cx, cy), (cx + 22, cy + 30), (cx + 10, cy + 30), (cx + 4, cy + 42)], fill=(255, 255, 255))
        else:
            frog(d, 70, 100, 30)
            d.text((120, 72), "$FROGCEO", font=F(40, 800), fill=TXT)
            d.text((122, 118), "CEO of being a frog", font=F(20, 500), fill=MUTED)
            bought = f >= 120
            pump = ease((f - 150) / 120)
            bal = 43.0 + 8.0 * pump
            vals = base + [1 + 0.18 * ease((i) / 30) * pump + random.uniform(-0.006, 0.006) for i in range(int(1 + 40 * min(1, (f - 70) / 200)))]
            chart(d, (40, 200, w - 40, 400), vals[-80:], GREEN, 5, rng=(0.85, 1.25))
            if not bought:
                press = 1 if 108 <= f < 120 else 0
                d.rounded_rectangle([40, 430, w - 40, 500], 22, fill=(GREEN[0] - 30 * press, GREEN[1] - 30 * press, GREEN[2] - 30 * press))
                d.text((w / 2, 465), "BUY  $43.00", font=F(36, 800), fill=BG, anchor="mm")
                d.text((w - 40, 90), "$43.00", font=F(34, 700), fill=TXT, anchor="ra")
            else:
                if f < 150:
                    d.rounded_rectangle([40, 430, w - 40, 500], 22, fill=PANEL)
                    d.text((w / 2, 465), "BOUGHT 1,204,551 $FROGCEO", font=F(28, 700), fill=GREEN, anchor="mm")
                else:
                    d.text((40, 420), "YOUR BALANCE", font=F(20, 700), fill=MUTED)
                    d.text((40, 446), f"${bal:,.2f}", font=F(52, 800), fill=GREEN if bal > 43.01 else TXT)
                    pct = (bal / 43 - 1) * 100
                    d.text((w - 40, 462), f"+{pct:.1f}%", font=F(40, 800), fill=GREEN, anchor="ra")
                d.text((w - 40, 90), f"${bal:,.2f}", font=F(34, 700), fill=GREEN if bal > 43.01 else TXT, anchor="ra")
        im.save(os.path.join(out_dir, f"frame_{f:04d}.png"))
    return os.path.join(out_dir, "frame_0001.png")


# --------------------------------------------------------------- generic ----
def wallet(path, balance, change, col=GREEN, trend=0.0, title="FROGDEX", w=800, h=520, seed=1):
    im = Image.new("RGB", (w, h), BG); d = ImageDraw.Draw(im); header(d, w, title)
    d.text((40, 84), "TOTAL BALANCE", font=F(22, 600), fill=MUTED)
    d.text((36, 110), balance, font=F(96, 800), fill=TXT)
    d.text((40, 228), change, font=F(32, 700), fill=col)
    candles(d, (40, 290, w - 40, 490), 34, seed, trend)
    im.save(path); return path


def trading_monitor_sequence(out_dir, n, seed, kind="candles", w=640, h=360, title="SOL/USD"):
    os.makedirs(out_dir, exist_ok=True)
    random.seed(seed)
    vals = [0.5]
    for i in range(400):
        vals.append(vals[-1] + random.uniform(-0.03, 0.045))
    for f in range(1, n + 1):
        im = Image.new("RGB", (w, h), BG); d = ImageDraw.Draw(im)
        d.text((20, 14), title, font=F(24, 800), fill=TXT)
        off = f // 3
        seg = vals[off: off + 60]
        d.text((w - 20, 14), f"+{(seg[-1] - seg[0]) * 100 + 120:,.1f}%", font=F(24, 800), fill=GREEN, anchor="ra")
        if kind == "candles":
            candles(d, (20, 60, w - 20, h - 20), 30, seed * 100 + off // 4, trend=0.02)
        else:
            chart(d, (20, 60, w - 20, h - 20), seg, GREEN, 5)
        im.save(os.path.join(out_dir, f"frame_{f:04d}.png"))
    return os.path.join(out_dir, "frame_0001.png")


def social_post(path, handle, text, big, likes, w=480, h=560, col=GREEN):
    im = Image.new("RGB", (w, h), (250, 250, 252)); d = ImageDraw.Draw(im)
    d.ellipse([24, 24, 84, 84], fill=(63, 116, 201))
    d.text((100, 30), handle, font=F(26, 700), fill=(20, 24, 32))
    d.text((100, 60), "@" + handle.lower().replace(" ", "") + " · 2m", font=F(20, 500), fill=(130, 136, 150))
    d.text((24, 110), text, font=F(26, 600), fill=(30, 34, 44))
    d.rounded_rectangle([24, 170, w - 24, 430], 18, fill=BG)
    d.text((w / 2, 230), "PROFIT", font=F(24, 700), fill=MUTED, anchor="mm")
    d.text((w / 2, 300), big, font=F(64, 900), fill=col, anchor="mm")
    candles(d, (50, 340, w - 50, 415), 20, 9, 0.03)
    d.text((30, 470), f"♥ {likes}", font=F(30, 700), fill=(230, 90, 110))
    d.text((200, 470), "↻ 0", font=F(30, 700), fill=(130, 136, 150))
    im.save(path); return path


def profile_card(path, followers, w=480, h=300):
    im = Image.new("RGB", (w, h), (250, 250, 252)); d = ImageDraw.Draw(im)
    d.ellipse([30, 40, 130, 140], fill=(63, 116, 201))
    d.text((150, 50), "FROG_WHALE", font=F(34, 800), fill=(20, 24, 32))
    d.text((150, 96), "Full-time trader. 7 figures.", font=F(22, 500), fill=(110, 116, 130))
    d.text((40, 180), f"{followers}", font=F(64, 900), fill=(20, 24, 32))
    d.text((40, 252), "FOLLOWERS", font=F(24, 700), fill=(130, 136, 150))
    im.save(path); return path


def phone_screen(path, lines, w=360, h=760, bg=BG):
    """lines: list of (text, size, color, weight, y)"""
    im = Image.new("RGB", (w, h), bg); d = ImageDraw.Draw(im)
    d.text((w / 2, 30), "9:41", font=F(22, 700), fill=TXT, anchor="mm")
    for t, s, col, wt, y in lines:
        d.text((w / 2, y), t, font=F(s, wt), fill=col, anchor="mm")
    im.save(path); return path


def phone_chart(path, col=GREEN, label="+1.02%", seed=5, w=360, h=760, trend=0.0):
    im = Image.new("RGB", (w, h), BG); d = ImageDraw.Draw(im)
    frog(d, w / 2, 130, 40)
    d.text((w / 2, 230), "$FROGCEO", font=F(36, 800), fill=TXT, anchor="mm")
    d.text((w / 2, 300), label, font=F(60, 900), fill=col, anchor="mm")
    candles(d, (20, 380, w - 20, 700), 16, seed, trend)
    im.save(path); return path


def calendar_page(path, top, big, sub, w=400, h=460):
    im = Image.new("RGB", (w, h), (250, 248, 243)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, w, 100], fill=(214, 86, 78))
    d.text((w / 2, 52), top, font=F(40, 800), fill=(255, 255, 255), anchor="mm")
    d.text((w / 2, 250), big, font=font("PlayfairDisplay.ttf", 170, 800), fill=(36, 40, 52), anchor="mm", features=["lnum"])
    d.text((w / 2, 395), sub, font=F(30, 600), fill=(140, 140, 150), anchor="mm")
    im.save(path); return path


def chalkboard(path, w=840, h=280):
    im = Image.new("RGB", (w, h), (53, 88, 74)); d = ImageDraw.Draw(im)
    d.text((30, 30), "Photosynthesis", font=F(54, 600), fill=(240, 240, 230))
    d.text((30, 120), "6CO2 + 6H2O -> C6H12O6 + 6O2", font=F(40, 500), fill=(230, 230, 220))
    im.save(path); return path
