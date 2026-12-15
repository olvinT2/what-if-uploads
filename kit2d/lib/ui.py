"""House typography for Style B: series mark, pill labels, speech bubbles, pop-in captions, title card."""
import math
from draw import (Frame, W, H, rrect, poly, set_c, fill_stroke, rrect_path, ellipse, text_size, pop,
                  prog, ease_out, clamp, OUTLINE, hexc)

GOOD, BAD, GOLD, NEUTRAL = "#3AD07A", "#F0506E", "#F7C536", "#FFFFFF"
YELLOW = (255, 214, 64)
RED = (255, 92, 110)
WHITE = (255, 255, 255)
INK = (30, 26, 46)


def series_mark(fr, ep, alpha=1.0, y=70, dark=False):
    col = INK if dark else WHITE
    fr.text(f"WHAT IF?  ·  EP. {ep}", W / 2, y, 30, col, 800, stroke=0, alpha=alpha * 0.95)


def pill(fr, label, value, y=165, edge=GOLD, t=1.0, t0=0.0, x=W / 2, size=40, flash=0.0):
    """rounded pill `LABEL · value` with a coloured outline; pops in at t0."""
    k = pop(t, t0)
    if k <= 0.01:
        return
    s = f"{label} · {value}"
    tw, th = text_size(s, size * k, 800)
    w, h = tw + 64 * k, (size + 34) * k
    ctx = fr.ctx
    rrect(ctx, x - w / 2 + 4, y - h / 2 + 7, w, h, h / 2, (0.1, 0.07, 0.18, 0.28), False)
    fill = (1, 1, 1, 1) if flash <= 0 else (1, 1 - 0.25 * flash, 1 - 0.25 * flash, 1)
    rrect(ctx, x - w / 2, y - h / 2, w, h, h / 2, fill, True, 6)
    ctx.new_path(); rrect_path(ctx, x - w / 2 + 7, y - h / 2 + 7, w - 14, h - 14, (h - 14) / 2)
    set_c(ctx, edge); ctx.set_line_width(6); ctx.stroke()
    fr.text(s, x, y + 1, size * k, INK, 800)


def bubble(fr, text, x, y, t, t0, t1=None, tail=(0, 1), tail_x=0.0, size=44, maxw=760, fill="#FFFFFF",
           ink=INK, shout=False):
    """white rounded speech bubble centred at (x, y); tail points toward (x+tail_x+tail[0]*.., bottom).
    Visible from t0 (pop) to t1 (shrink). Lines split on '\\n'."""
    if t < t0 or (t1 is not None and t > t1 + 0.18):
        return
    k = pop(t, t0, 0.3)
    if t1 is not None and t > t1:
        k *= 1 - prog(t, t1, t1 + 0.18)
    if k <= 0.02:
        return
    lines = text.split("\n")
    sz = size * k
    dims = [text_size(l, sz, 800) for l in lines]
    tw = max(d[0] for d in dims)
    lh = sz * 1.22
    w, h = tw + 70 * k, lh * len(lines) + 46 * k
    ctx = fr.ctx
    bx, by = x - w / 2, y - h / 2
    # tail
    tx = x + tail_x * k
    if tail[1] > 0:
        base_y = by + h - 4
        tip = (tx + tail[0] * 50 * k, base_y + 62 * k)
        pts = [(tx - 26 * k, base_y), tip, (tx + 26 * k, base_y)]
    else:
        base_y = by + 4
        tip = (tx + tail[0] * 50 * k, base_y - 62 * k)
        pts = [(tx - 26 * k, base_y), tip, (tx + 26 * k, base_y)]
    rrect(ctx, bx + 5, by + 9, w, h, 34 * k, (0.1, 0.07, 0.18, 0.25), False)
    poly(ctx, pts, fill, True, 6)
    rrect(ctx, bx, by, w, h, 34 * k, fill, True, 6)
    poly(ctx, [(pts[0][0] + 7, pts[0][1] + (-6 if tail[1] > 0 else 6)), tip,
               (pts[2][0] - 7, pts[2][1] + (-6 if tail[1] > 0 else 6))], fill, False)
    for i, l in enumerate(lines):
        fr.text(l, x, by + 23 * k + lh * (i + 0.5), sz, ink, 800 if not shout else 900)


def captions(fr, t, words, t_start, dur, y=1560, size=100, keywords=(), red=(), per=3, hide_after=0.5):
    """Big bold subtitles, popping in word by word, 1-3 words per group.
    words: the LINE text; timing spread over [t_start, t_start+dur] (weighted by word length)."""
    ws = words.split()
    if not ws or t < t_start or t > t_start + dur + hide_after:
        return
    groups, cur = [], []
    for w in ws:
        cur.append(w)
        if len(cur) >= per or w[-1] in ",.?!" or (len(cur) == 2 and len("".join(cur)) > 11):
            groups.append(cur); cur = []
    if cur:
        groups.append(cur)
    weights = [len(w) + 3 for w in ws]
    tot = sum(weights)
    times, acc = [], 0.0
    for wgt in weights:
        times.append(t_start + dur * acc / tot); acc += wgt
    # which group is showing
    idx = 0
    gi = 0
    shown = None
    for g in groups:
        gstart = times[idx]
        if t >= gstart:
            shown = (gi, idx, g)
        idx += len(g); gi += 1
    if shown is None:
        return
    gi, i0, g = shown
    kw = {k.lower().strip(",.?!") for k in keywords}
    rd = {k.lower().strip(",.?!") for k in red}
    # layout
    items = []
    for j, w in enumerate(g):
        wt = times[i0 + j]
        if t < wt:
            break
        k = pop(t, wt, 0.16)
        key = w.lower().strip(",.?!")
        col = RED if key in rd else (YELLOW if key in kw else WHITE)
        items.append((w.upper(), k, col))
    full = " ".join(w.upper() for w in g)
    fw = text_size(full, size, 900)[0] + (len(g) - 1) * (size * 0.28 + 14)
    scale = min(1.0, 960 / max(fw, 1))
    sz = size * scale
    space = max(text_size("A A", sz, 900)[0] - 2 * text_size("A", sz, 900)[0], sz * 0.28) + 14
    widths = [text_size(w.upper(), sz, 900)[0] for w in g]
    x = W / 2 - (sum(widths) + space * (len(g) - 1)) / 2
    for (w, k, col), wd in zip(items, widths):
        fr.text(w, x + wd / 2, y, sz * (0.6 + 0.4 * k) if k < 1 else sz * k, col, 900, stroke=10, stroke_color=INK)
        x += wd + space


def title_card(fr, t, t0, l1, l2, y=820, sub=None, ep=None, c2=YELLOW):
    k1, k2 = pop(t, t0, 0.32), pop(t, t0 + 0.35, 0.32)
    if k1 > 0:
        fr.text(l1, W / 2, y, 110 * k1, WHITE, 900, stroke=12, stroke_color=INK)
    if k2 > 0:
        fr.text(l2, W / 2, y + 135, 150 * k2, c2, 900, stroke=14, stroke_color=INK)
    if sub and t > t0 + 0.9:
        a = clamp((t - t0 - 0.9) / 0.3)
        fr.text(sub, W / 2, y + 250, 44, WHITE, 700, stroke=6, stroke_color=INK, alpha=a)


def flash(fr, t, t0, d=0.18, col=(1, 1, 1)):
    if t0 <= t < t0 + d:
        a = 1 - (t - t0) / d
        fr.ctx.new_path(); fr.ctx.rectangle(0, 0, W, H); fr.ctx.set_source_rgba(*col, 0.85 * a); fr.ctx.fill()


def vignette(fr, a=0.35):
    import cairo
    g = cairo.RadialGradient(W / 2, H / 2, H * 0.3, W / 2, H / 2, H * 0.75)
    g.add_color_stop_rgba(0, 0, 0, 0, 0)
    g.add_color_stop_rgba(1, 0.06, 0.03, 0.12, a)
    fr.ctx.new_path(); fr.ctx.rectangle(0, 0, W, H); fr.ctx.set_source(g); fr.ctx.fill()


def floater(fr, s, x, y, t, t0, dur=1.2, col=(58, 208, 122), size=64, rise=160):
    """'+1' style floating text that rises and fades."""
    if not (t0 <= t < t0 + dur):
        return
    p = (t - t0) / dur
    fr.text(s, x, y - rise * ease_out(p), size * (0.7 + 0.3 * pop(t, t0, 0.2)), col, 900, stroke=8,
            stroke_color=INK, alpha=1 - max(0, (p - 0.6) / 0.4))


def heart(ctx, x, y, r, col="#F0506E", outline=True):
    ctx.new_path()
    ctx.move_to(x, y + r * 0.9)
    ctx.curve_to(x - r * 1.6, y - r * 0.1, x - r * 0.9, y - r * 1.3, x, y - r * 0.45)
    ctx.curve_to(x + r * 0.9, y - r * 1.3, x + r * 1.6, y - r * 0.1, x, y + r * 0.9)
    ctx.close_path()
    fill_stroke(ctx, col, outline, 5)
