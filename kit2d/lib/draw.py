"""Core of the 2D kit: a Frame (cairo vector layer + queued PIL text layer), shape helpers, easing.

Shapes are drawn with pycairo (anti-aliased). Text is queued with Frame.text() and drawn with PIL
after the vector pass (PIL can use the variable Inter font at weight 800-900 with a thick stroke),
so text always sits on top of everything else in the frame.
"""
import math, os
import numpy as np
import cairo
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
FPS = 30
OUTLINE = (0x1E / 255, 0x1A / 255, 0x2E / 255)
OUT_W = 6
FONT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "fonts")


# ------------------------------------------------------------------ colours / easing
def hexc(h, a=1.0):
    h = h.lstrip("#")
    return (int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255, a)


def shade(c, k=0.82):
    c = hexc(c) if isinstance(c, str) else c
    return (c[0] * k, c[1] * k, c[2] * k, c[3] if len(c) > 3 else 1.0)


def tint(c, k=0.3):
    c = hexc(c) if isinstance(c, str) else c
    return (c[0] + (1 - c[0]) * k, c[1] + (1 - c[1]) * k, c[2] + (1 - c[2]) * k, c[3] if len(c) > 3 else 1.0)


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def lerp(a, b, t):
    return a + (b - a) * t


def prog(t, t0, t1):
    """0..1 progress of t between t0 and t1."""
    if t1 <= t0:
        return 1.0 if t >= t1 else 0.0
    return clamp((t - t0) / (t1 - t0))


def ease_out(x):
    return 1 - (1 - x) ** 3


def ease_in_out(x):
    return 3 * x * x - 2 * x * x * x


def ease_out_back(x, s=1.9):
    x = clamp(x)
    return 1 + (s + 1) * (x - 1) ** 3 + s * (x - 1) ** 2


def pop(t, t0, d=0.28):
    """scale for a pop-in starting at t0 (0 before, overshoot, then 1)."""
    if t < t0:
        return 0.0
    return ease_out_back(prog(t, t0, t0 + d))


def blink(t, seed=0.0, period=3.1):
    """1 = eyes open, ~0 = closed, short blink every `period` s."""
    ph = (t + seed * 1.37) % period
    return 0.1 if ph < 0.12 else 1.0


def countup(t, t0, t1, a, b):
    return a + (b - a) * ease_out(prog(t, t0, t1))


# ------------------------------------------------------------------ fonts
_FONTS = {}


def font(size, weight=800):
    size = max(6, int(round(size)))
    key = (size, weight)
    if key not in _FONTS:
        f = ImageFont.truetype(os.path.join(FONT_DIR, "Inter.ttf"), size)
        try:
            f.set_variation_by_axes([min(32, max(14, size)), weight])
        except Exception:
            pass
        _FONTS[key] = f
    return _FONTS[key]


def text_size(s, size, weight=800, stroke=0):
    f = font(size, weight)
    b = f.getbbox(s, stroke_width=stroke)
    return b[2] - b[0], b[3] - b[1]


# ------------------------------------------------------------------ frame
class Frame:
    def __init__(self, bg=(1, 1, 1, 1)):
        self.surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        self.ctx = cairo.Context(self.surf)
        self.ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        self.ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        self.ctx.set_source_rgba(*bg)
        self.ctx.paint()
        self.texts = []
        self.post = []      # callables(PIL image) run after text

    def text(self, s, x, y, size, color=(255, 255, 255), weight=800, anchor="mm", stroke=0,
             stroke_color=(30, 26, 46), alpha=1.0):
        """draw text NOW (so draw order = layering; the current cairo transform applies).
        PIL anchor semantics, colours 0-255."""
        if alpha <= 0.01 or size < 6 or not s:
            return
        f = font(size, weight)
        stroke = int(stroke)
        b = f.getbbox(s, anchor=anchor, stroke_width=stroke)
        w, h = b[2] - b[0] + 2, b[3] - b[1] + 2
        img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        ImageDraw.Draw(img).text((-b[0] + 1, -b[1] + 1), s, font=f, fill=tuple(color[:3]) + (255,), anchor=anchor,
                                 stroke_width=stroke, stroke_fill=tuple(stroke_color[:3]) + (255,))
        a = np.asarray(img).astype(np.float32)
        al = a[:, :, 3:4] / 255.0
        pre = np.concatenate([a[:, :, 2:3] * al, a[:, :, 1:2] * al, a[:, :, 0:1] * al, a[:, :, 3:4]], 2)
        buf = np.ascontiguousarray(pre.round().astype(np.uint8))
        src = cairo.ImageSurface.create_for_data(memoryview(buf), cairo.FORMAT_ARGB32, w, h, w * 4)
        self.ctx.save()
        self.ctx.set_source_surface(src, x + b[0] - 1, y + b[1] - 1)
        self.ctx.paint_with_alpha(alpha)
        self.ctx.restore()
        self._keep = buf

    def image(self):
        self.surf.flush()
        a = np.ndarray((H, W, 4), np.uint8, self.surf.get_data()).copy()
        img = Image.fromarray(a[:, :, [2, 1, 0]], "RGB")
        for p in self.post:
            img = p(img) or img
        return img

    def rgb_bytes(self):
        return self.image().tobytes()


# ------------------------------------------------------------------ shape helpers (cairo)
def set_c(ctx, c):
    if isinstance(c, str):
        c = hexc(c)
    if len(c) == 3:
        ctx.set_source_rgb(*c)
    else:
        ctx.set_source_rgba(*c)


def fill_stroke(ctx, fill, outline=True, w=OUT_W, ocol=OUTLINE):
    if fill is not None:
        set_c(ctx, fill)
        if outline:
            ctx.fill_preserve()
        else:
            ctx.fill()
    if outline:
        set_c(ctx, ocol)
        ctx.set_line_width(w)
        ctx.stroke()
    else:
        ctx.new_path()


def ellipse_path(ctx, x, y, rx, ry, rot=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    ctx.scale(max(rx, 0.01), max(ry, 0.01))
    ctx.new_sub_path()
    ctx.arc(0, 0, 1, 0, 2 * math.pi)
    ctx.restore()


def ellipse(ctx, x, y, rx, ry, fill, outline=True, rot=0.0, w=OUT_W):
    ctx.new_path()
    ellipse_path(ctx, x, y, rx, ry, rot)
    fill_stroke(ctx, fill, outline, w)


def circle(ctx, x, y, r, fill, outline=True, w=OUT_W):
    ellipse(ctx, x, y, r, r, fill, outline, 0, w)


def rrect_path(ctx, x, y, w, h, r):
    r = max(0.0, min(r, w / 2, h / 2))
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    ctx.close_path()


def rrect(ctx, x, y, w, h, r, fill, outline=True, lw=OUT_W):
    ctx.new_path()
    rrect_path(ctx, x, y, w, h, r)
    fill_stroke(ctx, fill, outline, lw)


def poly(ctx, pts, fill, outline=True, w=OUT_W, close=True):
    ctx.new_path()
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    if close:
        ctx.close_path()
    fill_stroke(ctx, fill, outline, w)


def line(ctx, pts, col, w, outline=True, ow=OUT_W):
    """thick round-capped stroke with a dark outline around it."""
    for pass_ in ((OUTLINE, w + 2 * ow) if outline else None, (col, w)):
        if pass_ is None:
            continue
        ctx.new_path()
        ctx.move_to(*pts[0])
        for p in pts[1:]:
            ctx.line_to(*p)
        set_c(ctx, pass_[0])
        ctx.set_line_width(pass_[1])
        ctx.stroke()


def curve(ctx, p0, p1, p2, p3, col, w, outline=True, ow=OUT_W):
    for pass_ in ((OUTLINE, w + 2 * ow) if outline else None, (col, w)):
        if pass_ is None:
            continue
        ctx.new_path()
        ctx.move_to(*p0)
        ctx.curve_to(*p1, *p2, *p3)
        set_c(ctx, pass_[0])
        ctx.set_line_width(pass_[1])
        ctx.stroke()


def vgrad(ctx, x, y, w, h, c0, c1, stops=None):
    g = cairo.LinearGradient(0, y, 0, y + h)
    if stops:
        for o, c in stops:
            g.add_color_stop_rgba(o, *(hexc(c) if isinstance(c, str) else c))
    else:
        g.add_color_stop_rgba(0, *(hexc(c0) if isinstance(c0, str) else c0))
        g.add_color_stop_rgba(1, *(hexc(c1) if isinstance(c1, str) else c1))
    ctx.new_path()
    ctx.rectangle(x, y, w, h)
    ctx.set_source(g)
    ctx.fill()


def radial_glow(ctx, x, y, r, col, a=0.5):
    c = hexc(col) if isinstance(col, str) else col
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, c[0], c[1], c[2], a)
    g.add_color_stop_rgba(1, c[0], c[1], c[2], 0)
    ctx.new_path()
    ctx.arc(x, y, r, 0, 2 * math.pi)
    ctx.set_source(g)
    ctx.fill()


def shadow(ctx, x, y, rx, ry=None, a=0.22):
    """soft contact shadow on the floor."""
    ry = ry or rx * 0.18
    g = cairo.RadialGradient(0, 0, 0, 0, 0, 1)
    g.add_color_stop_rgba(0, 0.1, 0.07, 0.18, a)
    g.add_color_stop_rgba(0.7, 0.1, 0.07, 0.18, a * 0.6)
    g.add_color_stop_rgba(1, 0.1, 0.07, 0.18, 0)
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(rx, ry)
    ctx.new_path()
    ctx.arc(0, 0, 1, 0, 2 * math.pi)
    ctx.set_source(g)
    ctx.fill()
    ctx.restore()


class camera:
    """with camera(ctx, zoom, cx, cy, dx, dy, rot): zoom about (cx, cy), then pan/shake."""

    def __init__(self, ctx, zoom=1.0, cx=W / 2, cy=H / 2, dx=0.0, dy=0.0, rot=0.0):
        self.ctx, self.a = ctx, (zoom, cx, cy, dx, dy, rot)

    def __enter__(self):
        z, cx, cy, dx, dy, rot = self.a
        self.ctx.save()
        self.ctx.translate(cx + dx, cy + dy)
        self.ctx.rotate(rot)
        self.ctx.scale(z, z)
        self.ctx.translate(-cx, -cy)
        return self.ctx

    def __exit__(self, *e):
        self.ctx.restore()


def shake(t, t0, dur=0.35, amp=18, seed=1):
    if not (t0 <= t < t0 + dur):
        return 0.0, 0.0
    k = 1 - (t - t0) / dur
    return amp * k * math.sin(t * 91 + seed), amp * k * math.cos(t * 77 + seed * 2)
