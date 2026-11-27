"""Typography / overlay compositor for LARP SIM shorts.
Draws the house style on top of rendered frames:
  * series mark (top)            - small spaced caps
  * title card                   - elegant white serif, thin rules
  * subtitles (bottom third)     - white sans, soft shadow, keyword accent
  * callout labels               - thin leader line to a 3D point
All sizes are authored for 1080x1920 and scaled to the frame size.
"""
import os, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTS = os.path.join(ROOT, "fonts")
WHITE = (255, 255, 255)
ACCENT = (255, 214, 140)          # warm gold for keywords / money


def _font(name, px, wght):
    f = ImageFont.truetype(os.path.join(FONTS, name), max(6, int(px)))
    try:
        f.set_variation_by_axes([14, wght] if name == "Inter.ttf" else [wght])
    except Exception:
        pass
    return f


def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def fade(f, a, b, out_a=None, out_b=None):
    v = ease((f - a) / max(1, b - a))
    if out_a is not None:
        v *= 1 - ease((f - out_a) / max(1, out_b - out_a))
    return v


class Canvas:
    def __init__(self, base):
        self.base = base.convert("RGBA")
        self.W, self.H = self.base.size
        self.k = self.W / 1080.0
        self.layer = Image.new("RGBA", self.base.size, (0, 0, 0, 0))
        self.shadow = Image.new("RGBA", self.base.size, (0, 0, 0, 0))

    def text(self, xy, s, font, fill=WHITE, alpha=1.0, anchor="mm", spacing=0, shadow=0.45):
        if alpha <= 0.003:
            return
        a = int(255 * alpha)
        d = ImageDraw.Draw(self.layer)
        ds = ImageDraw.Draw(self.shadow)
        if spacing:   # letter-spaced caps
            widths = [font.getlength(ch) for ch in s]
            total = sum(widths) + spacing * self.k * (len(s) - 1)
            x = xy[0] - total / 2 if anchor[0] == "m" else xy[0]
            for ch, w in zip(s, widths):
                ds.text((x, xy[1] + 2 * self.k), ch, font=font, fill=(0, 0, 0, int(a * shadow)), anchor="l" + anchor[1], features=["lnum"])
                d.text((x, xy[1]), ch, font=font, fill=(*fill, a), anchor="l" + anchor[1], features=["lnum"])
                x += w + spacing * self.k
            return
        ds.text((xy[0], xy[1] + 3 * self.k), s, font=font, fill=(0, 0, 0, int(a * shadow)), anchor=anchor, features=["lnum"])
        d.text(xy, s, font=font, fill=(*fill, a), anchor=anchor, features=["lnum"])

    def rich_line(self, cx, y, words, font, alpha, accent_words=()):
        """Centered line where some words are tinted ACCENT."""
        space = font.getlength(" ")
        widths = [font.getlength(w) for w in words]
        x = cx - (sum(widths) + space * (len(words) - 1)) / 2
        for w, wd in zip(words, widths):
            col = ACCENT if w.strip("?,.!").lower() in accent_words else WHITE
            self.text((x, y), w, font, col, alpha, anchor="lm", shadow=0.6)
            x += wd + space

    def line(self, pts, alpha, width=2, fill=WHITE):
        d = ImageDraw.Draw(self.layer)
        d.line(pts, fill=(*fill, int(255 * alpha)), width=max(1, int(width * self.k)))

    def dot(self, xy, r, alpha, fill=WHITE):
        d = ImageDraw.Draw(self.layer)
        r *= self.k
        d.ellipse([xy[0] - r, xy[1] - r, xy[0] + r, xy[1] + r], fill=(*fill, int(255 * alpha)))

    def pill(self, box, alpha, fill=(20, 22, 28), op=0.55):
        d = ImageDraw.Draw(self.layer)
        d.rounded_rectangle(box, radius=min(28 * self.k, (box[3] - box[1]) / 2), fill=(*fill, int(255 * alpha * op)))

    # ---- house-style components ------------------------------------------
    def series_mark(self, f, text="WHAT IF?  ·  EP. 01", y=118):
        a = fade(f, 1, 14) * 0.85
        k = self.k
        self.text((self.W / 2, y * k), text, _font("Inter.ttf", 25 * k, 600), alpha=a, spacing=5)
        self.line([(self.W / 2 - 34 * k, (y + 30) * k), (self.W / 2 + 34 * k, (y + 30) * k)], a * 0.7, 2)

    def title_card(self, f, big, small=None, start=20, end=None, y=330):
        k = self.k
        t = fade(f, start, start + 14, end, (end or 0) + 10) if end else fade(f, start, start + 14)
        if t <= 0:
            return
        dy = (1 - t) * 26 * k
        fb = _font("PlayfairDisplay.ttf", 96 * k, 600)
        self.text((self.W / 2, y * k + dy), big, fb, alpha=t, shadow=0.35)
        w = fb.getlength(big) / 2 + 30 * k
        ry = (y + 74) * k + dy
        grow = ease((f - start - 6) / 16)
        self.line([(self.W / 2 - w * grow, ry), (self.W / 2 + w * grow, ry)], t * 0.8, 2)
        if small:
            self.text((self.W / 2, (y + 116) * k + dy), small, _font("Inter.ttf", 28 * k, 500), alpha=t * 0.9, spacing=6)

    def subtitle(self, f, cues, y=1520):
        """cues: list of (start, end, text, accent_words)."""
        k = self.k
        fnt = _font("Inter.ttf", 54 * k, 700)
        for a, b, txt, acc in cues:
            if a <= f <= b:
                al = fade(f, a, a + 4, b - 4, b)
                words, lines, cur = txt.split(), [], []
                for w in words:   # wrap ~ 82% width
                    if fnt.getlength(" ".join(cur + [w])) > self.W * 0.82 and cur:
                        lines.append(cur); cur = []
                    cur.append(w)
                lines.append(cur)
                for i, ln in enumerate(lines):
                    pop = 1 + 0.06 * (1 - ease((f - a) / 5))
                    self.rich_line(self.W / 2, (y + i * 70) * k, ln, _font("Inter.ttf", 54 * k * pop, 700), al, acc)

    def callout(self, f, anchor_xy, label, value, start, side=1, end=None, dx=120, dy=-150, value_col=ACCENT):
        """Leader line from a 3D point to a small label pill."""
        k = self.k
        t = fade(f, start, start + 12, end, (end or 0) + 8) if end else fade(f, start, start + 12)
        if t <= 0 or anchor_xy is None:
            return
        ax, ay = anchor_xy[0] * self.W, anchor_xy[1] * self.H
        ex, ey = ax + dx * k, ay + dy * k
        g = ease((f - start) / 10)
        self.dot((ax, ay), 7, t)
        self.dot((ax, ay), 14, t * 0.25)
        mx, my = ax + (ex - ax) * g, ay + (ey - ay) * g
        self.line([(ax, ay), (mx, my)], t, 2)
        if g > 0.6:
            hx = ex + side * 70 * k * ease((f - start - 6) / 8)
            self.line([(ex, ey), (hx, ey)], t, 2)
            fl, fv = _font("Inter.ttf", 22 * k, 600), _font("PlayfairDisplay.ttf", 50 * k, 700)
            tx = hx + side * 14 * k
            anc = "l" if side > 0 else "r"
            a2 = t * ease((f - start - 8) / 8)
            bw = max(fl.getlength(label) + 20 * k, fv.getlength(value, features=["lnum"])) + 28 * k
            x0 = tx - 14 * k if side > 0 else tx - bw + 14 * k
            self.pill((x0, ey - 46 * k, x0 + bw, ey + 54 * k), a2, op=0.5)
            self.text((tx, ey - 22 * k), label, fl, alpha=a2 * 0.85, anchor=anc + "m")
            self.text((tx, ey + 22 * k), value, fv, value_col, alpha=a2, anchor=anc + "m")

    def vignette(self, strength=0.22):
        v = Image.new("L", (self.W // 8, self.H // 8), 0)
        d = ImageDraw.Draw(v)
        w, h = v.size
        for i in range(20):
            e = i / 20
            d.rectangle([w * e * 0.18, h * e * 0.12, w * (1 - e * 0.18), h * (1 - e * 0.12)], fill=int(255 * e))
        v = v.filter(ImageFilter.GaussianBlur(6)).resize((self.W, self.H))
        dark = Image.new("RGBA", (self.W, self.H), (20, 16, 24, 0))
        dark.putalpha(v.point(lambda p: int((255 - p) * strength)))
        self.base = Image.alpha_composite(self.base, dark)

    def finish(self):
        sh = self.shadow.filter(ImageFilter.GaussianBlur(max(1, 5 * self.k)))
        out = Image.alpha_composite(self.base, sh)
        out = Image.alpha_composite(out, self.layer)
        return out.convert("RGB")


    # ---- extra components -------------------------------------------------------
    def label(self, f, text, start, end=None, y=300, size=34, col=WHITE, spacing=6, wght=600):
        t = fade(f, start, start + 8, end, (end or 0) + 8) if end else fade(f, start, start + 8)
        self.text((self.W / 2, y * self.k), text, _font("Inter.ttf", size * self.k, wght), col, alpha=t, spacing=spacing)

    def big(self, f, text, start, end=None, y=900, size=120, col=WHITE, font="PlayfairDisplay.ttf", wght=800):
        t = fade(f, start, start + 6, end, (end or 0) + 6) if end else fade(f, start, start + 6)
        if t <= 0:
            return
        sc = 1 + 0.25 * (1 - ease((f - start) / 7))
        self.text((self.W / 2, y * self.k), text, _font(font, size * self.k * sc, wght), col, alpha=t, shadow=0.55)

    def bubble(self, f, anchor_xy, text, start, end, dy=-170, dark=False, maxw=560):
        k = self.k
        t = fade(f, start, start + 5, end, end + 5)
        if t <= 0 or anchor_xy is None:
            return
        ax, ay = anchor_xy[0] * self.W, anchor_xy[1] * self.H
        fnt = _font("Inter.ttf", 40 * k, 700)
        words, lines, cur = text.split(), [], []
        for w in words:
            if fnt.getlength(" ".join(cur + [w])) > maxw * k and cur:
                lines.append(" ".join(cur)); cur = []
            cur.append(w)
        lines.append(" ".join(cur))
        bw = max(fnt.getlength(l) for l in lines) + 56 * k
        bh = len(lines) * 52 * k + 40 * k
        sc = 0.85 + 0.15 * ease((f - start) / 5)
        cx = min(max(ax, bw / 2 + 30 * k), self.W - bw / 2 - 30 * k)
        cy = ay + dy * k - bh / 2
        bw, bh = bw * sc, bh * sc
        d = ImageDraw.Draw(self.layer)
        ds = ImageDraw.Draw(self.shadow)
        fill = (24, 26, 32) if dark else (255, 255, 255)
        tc = (255, 255, 255) if dark else (24, 26, 32)
        box = (cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2)
        ds.rounded_rectangle((box[0], box[1] + 6 * k, box[2], box[3] + 6 * k), 30 * k, fill=(0, 0, 0, int(90 * t)))
        d.rounded_rectangle(box, 30 * k, fill=(*fill, int(255 * t)))
        tx = min(max(ax, box[0] + 40 * k), box[2] - 40 * k)
        d.polygon([(tx - 18 * k, box[3] - 2), (tx + 18 * k, box[3] - 2), (ax, min(ay - 20 * k, box[3] + 40 * k))], fill=(*fill, int(255 * t)))
        for i, l in enumerate(lines):
            d.text((cx, cy - (len(lines) - 1) * 26 * k * sc + i * 52 * k * sc), l, font=_font("Inter.ttf", 40 * k * sc, 700),
                   fill=(*tc, int(255 * t)), anchor="mm")

    def chip(self, f, xy, label, value, start, end=None, value_col=ACCENT, align="m"):
        k = self.k
        t = fade(f, start, start + 8, end, (end or 0) + 8) if end else fade(f, start, start + 8)
        if t <= 0:
            return
        fl, fv = _font("Inter.ttf", 24 * k, 700), _font("PlayfairDisplay.ttf", 58 * k, 800)
        w = max(fl.getlength(label) + 6 * len(label) * k, fv.getlength(value, features=["lnum"])) + 60 * k
        x, y = xy[0] * k, xy[1] * k
        if align == "m":
            x -= w / 2
        elif align == "r":
            x -= w
        dy = (1 - ease((f - start) / 8)) * 20 * k
        self.pill((x, y + dy, x + w, y + 120 * k + dy), t, op=0.55)
        self.text((x + w / 2, y + 34 * k + dy), label, fl, alpha=t * 0.85, spacing=6)
        self.text((x + w / 2, y + 80 * k + dy), value, fv, value_col, alpha=t)

    def bar(self, f, xy, label, start, frac_from=0.1, frac_to=1.0, dur=24, w=520, col=ACCENT, suffix="%"):
        k = self.k
        t = fade(f, start, start + 6)
        if t <= 0:
            return
        x, y = xy[0] * k - w * k / 2, xy[1] * k
        p = frac_from + (frac_to - frac_from) * ease((f - start) / dur)
        self.pill((x - 24 * k, y - 50 * k, x + w * k + 24 * k, y + 50 * k), t, op=0.55)
        self.text((x, y - 20 * k), label, _font("Inter.ttf", 24 * k, 700), alpha=t, anchor="lm", spacing=5)
        self.text((x + w * k, y - 20 * k), f"{int(p * 100)}{suffix}", _font("Inter.ttf", 26 * k, 800), col, alpha=t, anchor="rm")
        d = ImageDraw.Draw(self.layer)
        d.rounded_rectangle((x, y + 8 * k, x + w * k, y + 26 * k), 9 * k, fill=(255, 255, 255, int(60 * t)))
        d.rounded_rectangle((x, y + 8 * k, x + w * k * min(1, p), y + 26 * k), 9 * k, fill=(*col, int(255 * t)))

    def flash(self, a, col=(255, 255, 255)):
        if a <= 0:
            return
        self.base = Image.alpha_composite(self.base, Image.new("RGBA", self.base.size, (*col, int(255 * min(1, a)))))
