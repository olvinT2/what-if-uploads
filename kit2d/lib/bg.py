"""Flat backgrounds (rooms/outdoors) and props for Style B. Every function takes the cairo ctx first.

Rooms: bedroom, kitchen, classroom, stream_room, office, backyard_night (each returns FLOOR y).
Props: window, shelf, lamp, poster, plant, bed, table, desk, chair_back, chalkboard, backpack,
ring_light, phone, doghouse, house, fence, frame, clock, mug, paper.
"""
import math
from draw import (W, H, vgrad, rrect, ellipse, circle, poly, line, curve, set_c, fill_stroke, radial_glow,
                  shadow, hexc, shade, tint, rrect_path, OUTLINE, OUT_W)

FLOOR = 1230


def room(ctx, wall0, wall1, floor0, floor1, floor_y=FLOOR, skirting="#FFFFFF"):
    vgrad(ctx, 0, 0, W, floor_y, wall0, wall1)
    vgrad(ctx, 0, floor_y, W, H - floor_y, floor0, floor1)
    ctx.new_path(); ctx.rectangle(0, floor_y - 14, W, 18); set_c(ctx, tint(skirting, 0.0) if isinstance(skirting, tuple) else skirting); ctx.fill()
    line(ctx, [(0, floor_y + 4), (W, floor_y + 4)], OUTLINE, 5, outline=False)
    # floor boards
    for i in range(1, 7):
        y = floor_y + (H - floor_y) * (i / 7) ** 1.4
        line(ctx, [(0, y), (W, y)], shade(floor0, 0.88), 3, outline=False)
    return floor_y


def window(ctx, x, y, w, h, sky=("#FFB36B", "#FFE0A3"), sun=True, t=0.0, night=False, frame="#FFFFFF"):
    rrect(ctx, x - 14, y - 14, w + 28, h + 28, 18, frame, True)
    ctx.save(); ctx.new_path(); ctx.rectangle(x, y, w, h); ctx.clip()
    vgrad(ctx, x, y, w, h, sky[0], sky[1])
    if sun and not night:
        radial_glow(ctx, x + w * 0.62, y + h * 0.72, w * 0.55, "#FFF3C4", 0.8)
        circle(ctx, x + w * 0.62, y + h * 0.72, w * 0.16, "#FFF6D6", False)
    if night:
        circle(ctx, x + w * 0.7, y + h * 0.28, w * 0.12, "#FFF6D6", False)
    for i in range(2):   # clouds / hills
        cx = x + ((t * 18 + i * w * 0.6) % (w * 1.4)) - w * 0.2
        ellipse(ctx, cx, y + h * (0.3 + 0.2 * i), w * 0.16, h * 0.05, (1, 1, 1, 0.75), False)
    ctx.restore()
    ctx.new_path(); ctx.rectangle(x, y, w, h); set_c(ctx, OUTLINE); ctx.set_line_width(5); ctx.stroke()
    line(ctx, [(x + w / 2, y), (x + w / 2, y + h)], frame, 14, True, 4)
    line(ctx, [(x, y + h / 2), (x + w, y + h / 2)], frame, 14, True, 4)
    rrect(ctx, x - 30, y + h + 6, w + 60, 26, 10, frame, True)


def shelf(ctx, x, y, w, items=("book", "ball", "box", "plant"), col="#7A5AC8", t=0.0):
    rrect(ctx, x, y, w, 22, 8, col, True)
    n = len(items)
    for i, it in enumerate(items):
        cx = x + w * (i + 0.5) / n
        if it == "book":
            for k, c in enumerate(("#F0506E", "#3AD07A", "#F7C536")):
                rrect(ctx, cx - 40 + k * 26, y - 80 + k * 6, 24, 80 - k * 6, 4, c, True, 4)
        elif it == "ball":
            circle(ctx, cx, y - 34, 32, "#F7C536", True)
        elif it == "box":
            rrect(ctx, cx - 34, y - 62, 68, 62, 8, "#F27BA8", True)
        elif it == "plant":
            rrect(ctx, cx - 26, y - 48, 52, 48, 8, "#F0F0F0", True)
            for a in (-0.5, 0, 0.5):
                ellipse(ctx, cx + a * 40, y - 80, 16, 34, "#3AAE8E", True, a, 4)
        elif it == "trophy":
            poly(ctx, [(cx - 30, y - 90), (cx + 30, y - 90), (cx + 16, y - 40), (cx - 16, y - 40)], "#F7C536", True, 4)
            rrect(ctx, cx - 24, y - 30, 48, 30, 4, "#C98E2E", True, 4)
        elif it == "led":
            rrect(ctx, cx - 22, y - 70, 44, 70, 8, ("#3FE0D0", "#F27BA8", "#B48CF0")[i % 3], True, 4)


def lamp(ctx, x, y, h=300, col="#F7C536", on=True):
    if on:
        radial_glow(ctx, x, y - h + 20, 220, "#FFE9A3", 0.5)
    line(ctx, [(x, y), (x, y - h + 40)], "#4B4466", 12, True, 4)
    ellipse(ctx, x, y, 60, 16, "#4B4466", True)
    poly(ctx, [(x - 50, y - h + 60), (x + 50, y - h + 60), (x + 30, y - h - 20), (x - 30, y - h - 20)], col, True)


def poster(ctx, x, y, w, h, bg="#F27BA8", fg="#FFFFFF", kind="star"):
    rrect(ctx, x, y, w, h, 10, bg, True)
    if kind == "star":
        cx, cy, r = x + w / 2, y + h / 2, min(w, h) * 0.3
        pts = []
        for i in range(10):
            a = -math.pi / 2 + i * math.pi / 5
            rr = r if i % 2 == 0 else r * 0.45
            pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
        poly(ctx, pts, fg, True, 4)
    elif kind == "bone":
        cx, cy = x + w / 2, y + h / 2
        rrect(ctx, cx - w * 0.28, cy - 12, w * 0.56, 24, 12, fg, False)
        for sx in (-1, 1):
            for sy in (-1, 1):
                circle(ctx, cx + sx * w * 0.28, cy + sy * 14, 18, fg, False)
    elif kind == "mountain":
        poly(ctx, [(x + 12, y + h - 12), (x + w * 0.4, y + h * 0.3), (x + w * 0.65, y + h * 0.6),
                   (x + w * 0.8, y + h * 0.45), (x + w - 12, y + h - 12)], fg, False)


def plant(ctx, x, y, s=1.0):
    rrect(ctx, x - 50 * s, y - 100 * s, 100 * s, 100 * s, 16 * s, "#F27BA8", True)
    for a in (-0.7, -0.3, 0.1, 0.5, 0.8):
        ellipse(ctx, x + a * 60 * s, y - 170 * s, 22 * s, 70 * s, "#3AAE8E", True, a * 0.8, 5)


def bed(ctx, x, y, w=620, blanket="#F7C536", pillow=True):
    """returns the mattress top y; draw the sleeper's bust between bed_back() and bed_front()."""
    rrect(ctx, x - w / 2, y - 430, w, 330, 40, "#8E5427", True)     # headboard
    rrect(ctx, x - w / 2 + 30, y - 400, w - 60, 40, 14, shade("#8E5427", 0.85), False)
    if pillow:
        rrect(ctx, x - 150, y - 300, 300, 90, 40, "#FFFFFF", True)
    return y - 220


def bed_front(ctx, x, y, w=620, blanket="#F7C536"):
    rrect(ctx, x - w / 2 - 20, y - 230, w + 40, 190, 36, blanket, True)
    for i in range(4):
        line(ctx, [(x - w / 2 + 40 + i * (w - 60) / 3, y - 225), (x - w / 2 + 40 + i * (w - 60) / 3, y - 50)],
             shade(blanket, 0.88), 10, outline=False)
    rrect(ctx, x - w / 2 - 30, y - 60, w + 60, 50, 14, "#8E5427", True)
    for sx in (-1, 1):
        rrect(ctx, x + sx * (w / 2) - 22, y - 20, 44, 26, 6, "#6E3E1C", True)


def table(ctx, y, h=150, col="#F4F0E6", cloth="#F0506E", x0=-20, x1=W + 20):
    rrect(ctx, x0, y, x1 - x0, h, 20, col, True)
    rrect(ctx, x0, y, x1 - x0, 40, 14, cloth, True)
    ctx.save(); ctx.new_path(); ctx.rectangle(x0, y, x1 - x0, 40); ctx.clip()
    for i in range(0, W + 80, 80):
        ctx.new_path(); ctx.rectangle(x0 + i, y, 40, 40); set_c(ctx, (1, 1, 1, 0.35)); ctx.fill()
    ctx.restore()


def bowl(ctx, x, y, col="#3FB8E0", food="#F7C536"):
    ellipse(ctx, x, y - 30, 80, 20, food, True)
    ctx.new_path(); ctx.move_to(x - 84, y - 30); ctx.curve_to(x - 70, y + 30, x + 70, y + 30, x + 84, y - 30)
    ctx.close_path(); fill_stroke(ctx, col, True)
    for i in range(5):
        circle(ctx, x - 50 + i * 25, y - 34 - (i % 2) * 6, 9, "#E08A2F", True, 3)


def mug(ctx, x, y, col="#F27BA8", steam=True, t=0.0, s=1.0):
    rrect(ctx, x - 30 * s, y - 70 * s, 60 * s, 70 * s, 10 * s, col, True)
    ctx.new_path(); ctx.arc(x + 32 * s, y - 36 * s, 16 * s, -1.4, 1.4)
    set_c(ctx, OUTLINE); ctx.set_line_width(14 * s); ctx.stroke()
    ctx.new_path(); ctx.arc(x + 32 * s, y - 36 * s, 16 * s, -1.4, 1.4); set_c(ctx, col); ctx.set_line_width(6 * s); ctx.stroke()
    if steam:
        for k in (-1, 1):
            p = (t * 0.8 + k * 0.3) % 1
            a = 1 - p
            ox = x + k * 12 * s + math.sin(t * 3 + k) * 6 * s
            curve(ctx, (ox, y - 80 * s - p * 40 * s), (ox + 10 * s, y - 100 * s - p * 40 * s),
                  (ox - 10 * s, y - 115 * s - p * 40 * s), (ox, y - 130 * s - p * 40 * s), (1, 1, 1, 0.6 * a), 6 * s, False)


def desk(ctx, x, y, w=460, h=200, col="#C98E2E"):
    rrect(ctx, x - w / 2, y - h, w, 36, 10, tint(col, 0.15), True)
    rrect(ctx, x - w / 2 + 20, y - h + 30, w - 40, h - 30, 10, col, True)
    rrect(ctx, x - w / 2 + 50, y - h + 60, w - 100, 50, 10, shade(col, 0.85), True, 4)


def chalkboard(ctx, x, y, w, h, lines_=()):
    rrect(ctx, x - 18, y - 18, w + 36, h + 36, 16, "#C98E2E", True)
    rrect(ctx, x, y, w, h, 8, "#2E6B57", True)
    rrect(ctx, x + 10, y + h - 4, w - 20, 16, 4, "#B07A28", True, 4)
    return [(x + w / 2, y + h * (i + 1) / (len(lines_) + 1)) for i in range(len(lines_))]


def backpack(ctx, x, y, s=1.0, col="#F27BA8", open_=False):
    """returns (top_y, front_fn) - call front_fn() after drawing anything that pokes out."""
    w, h = 230 * s, 250 * s

    def back():
        rrect(ctx, x - w / 2, y - h, w, h, 60 * s, shade(col, 0.8), True)
        if open_:
            ellipse(ctx, x, y - h + 20 * s, w * 0.42, 26 * s, "#1E1A2E", True)

    def front():
        ctx.save(); ctx.new_path(); ctx.rectangle(x - w, y - h + 22 * s, 2 * w, h); ctx.clip()
        rrect(ctx, x - w / 2, y - h, w, h, 60 * s, col, True)
        ctx.restore()
        line(ctx, [(x - w / 2 + 6, y - h + 22 * s), (x + w / 2 - 6, y - h + 22 * s)], OUTLINE, 6, outline=False)
        rrect(ctx, x - w * 0.32, y - h * 0.55, w * 0.64, h * 0.42, 30 * s, shade(col, 0.88), True, 5)
        line(ctx, [(x - w * 0.24, y - h * 0.4), (x + w * 0.24, y - h * 0.4)], "#F7C536", 6 * s, True, 3)
    return back, front


def ring_light(ctx, x, y, r=300, on=1.0):
    radial_glow(ctx, x, y, r * 1.5, "#FFF3E0", 0.35 * on)
    ctx.new_path(); ctx.arc(x, y, r, 0, 2 * math.pi)
    set_c(ctx, OUTLINE); ctx.set_line_width(40); ctx.stroke()
    ctx.new_path(); ctx.arc(x, y, r, 0, 2 * math.pi)
    set_c(ctx, "#FFF6E8"); ctx.set_line_width(28); ctx.stroke()
    line(ctx, [(x, y + r + 14), (x, FLOOR - 20)], "#4B4466", 14, True, 4)


def phone(ctx, x, y, s=1.0, rot=0.0, screen="#3FB8E0", rec=False, t=0.0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot)
    rrect(ctx, -45 * s, -80 * s, 90 * s, 160 * s, 16 * s, "#1E1A2E", True, 5)
    rrect(ctx, -36 * s, -68 * s, 72 * s, 136 * s, 10 * s, screen, False)
    if rec and int(t * 2) % 2 == 0:
        circle(ctx, 0, -50 * s, 9 * s, "#F0506E", False)
    ctx.restore()


def chair_back(ctx, x, y, w=300, h=420, col="#8A5CD6"):
    rrect(ctx, x - w / 2, y - h, w, h, 60, col, True)
    rrect(ctx, x - w / 2 + 30, y - h + 30, w - 60, h - 90, 40, shade(col, 0.88), False)


def frame(ctx, x, y, w, h, inner="#3FB8E0", kind="mountain"):
    rrect(ctx, x, y, w, h, 8, "#C98E2E", True)
    rrect(ctx, x + 14, y + 14, w - 28, h - 28, 4, inner, True, 4)
    if kind == "mountain":
        poly(ctx, [(x + 20, y + h - 20), (x + w * 0.4, y + h * 0.35), (x + w * 0.6, y + h * 0.6),
                   (x + w * 0.75, y + h * 0.45), (x + w - 20, y + h - 20)], "#3AAE8E", False)
    elif kind == "disc":
        circle(ctx, x + w / 2, y + h / 2, min(w, h) * 0.32, "#F7C536", True)
        circle(ctx, x + w / 2, y + h / 2, min(w, h) * 0.08, "#1E1A2E", False)


def clock(ctx, x, y, r=60, hour=7, minute=0):
    circle(ctx, x, y, r, "#FFFFFF", True)
    for i in range(12):
        a = i * math.pi / 6
        line(ctx, [(x + math.cos(a) * r * 0.78, y + math.sin(a) * r * 0.78), (x + math.cos(a) * r * 0.88, y + math.sin(a) * r * 0.88)], OUTLINE, 4, False)
    ah = (hour % 12 + minute / 60) * math.pi / 6 - math.pi / 2
    am = minute * math.pi / 30 - math.pi / 2
    line(ctx, [(x, y), (x + math.cos(ah) * r * 0.45, y + math.sin(ah) * r * 0.45)], OUTLINE, 7, False)
    line(ctx, [(x, y), (x + math.cos(am) * r * 0.7, y + math.sin(am) * r * 0.7)], OUTLINE, 5, False)
    circle(ctx, x, y, 6, "#F0506E", False)


def stars(ctx, t, n=40, y1=900, seed=3):
    import random
    rnd = random.Random(seed)
    for i in range(n):
        x, y = rnd.uniform(0, W), rnd.uniform(0, y1)
        tw = 0.5 + 0.5 * math.sin(t * rnd.uniform(1.5, 4) + i)
        r = rnd.uniform(2, 5) * (0.6 + 0.4 * tw)
        circle(ctx, x, y, r, (1, 1, 0.9, 0.5 + 0.5 * tw), False)


def house(ctx, x, y, w=760, h=620, wall="#F2D6A2", roof="#B5523B", lit=True):
    """returns (wx, wy, ww, wh) of the big lit window (upper floor)."""
    rrect(ctx, x - w / 2, y - h, w, h, 8, wall, True)
    poly(ctx, [(x - w / 2 - 50, y - h + 10), (x, y - h - 300), (x + w / 2 + 50, y - h + 10)], roof, True)
    rrect(ctx, x + w * 0.18, y - h - 220, 70, 150, 6, shade(roof, 0.8), True)
    # door
    rrect(ctx, x - 70, y - 250, 140, 250, 60, "#8E5427", True)
    circle(ctx, x + 40, y - 120, 9, "#F7C536", True, 3)
    ww, wh = 300, 210
    wx, wy = x - ww / 2, y - h + 60
    if lit:
        radial_glow(ctx, x, wy + wh / 2, 380, "#FFD27A", 0.45)
    rrect(ctx, wx - 14, wy - 14, ww + 28, wh + 28, 10, "#FFFFFF", True)
    vgrad(ctx, wx, wy, ww, wh, "#FFE3A3", "#FFB86B") if lit else vgrad(ctx, wx, wy, ww, wh, "#2E3260", "#1E1A2E")
    ctx.new_path(); ctx.rectangle(wx, wy, ww, wh); set_c(ctx, OUTLINE); ctx.set_line_width(5); ctx.stroke()
    # small lower windows
    for sx in (-1, 1):
        bx = x + sx * w * 0.32 - 70
        rrect(ctx, bx - 10, y - 250, 160, 140, 8, "#FFFFFF", True)
        vgrad(ctx, bx, y - 240, 140, 120, "#FFD98A", "#FFB86B")
        ctx.new_path(); ctx.rectangle(bx, y - 240, 140, 120); set_c(ctx, OUTLINE); ctx.set_line_width(4); ctx.stroke()
    return wx, wy, ww, wh


def window_front(ctx, wx, wy, ww, wh):
    """sill + mullion drawn over whoever stands in the house window."""
    rrect(ctx, wx - 30, wy + wh - 6, ww + 60, 30, 8, "#FFFFFF", True)
    ctx.new_path(); ctx.rectangle(wx, wy, ww, wh); set_c(ctx, OUTLINE); ctx.set_line_width(5); ctx.stroke()


def fence(ctx, y, col="#E9E2F7", h=170):
    for x in range(-20, W + 60, 70):
        poly(ctx, [(x, y), (x, y - h), (x + 25, y - h - 30), (x + 50, y - h), (x + 50, y)], col, True, 5)
    rrect(ctx, -20, y - h + 30, W + 40, 24, 6, shade(col, 0.9), True, 5)
    rrect(ctx, -20, y - 60, W + 40, 24, 6, shade(col, 0.9), True, 5)


def doghouse(ctx, x, y, w=440, h=380, col="#E2546B", roof="#6B3FA0", sign="BOY"):
    """returns (door_cx, door_top, door_w, front_fn). Draw the occupant after the body, then front_fn()."""
    dw, dh = w * 0.46, h * 0.62
    rrect(ctx, x - w / 2, y - h, w, h, 10, col, True)
    for i in range(1, 5):
        line(ctx, [(x - w / 2 + 6, y - h + i * h / 5), (x + w / 2 - 6, y - h + i * h / 5)], shade(col, 0.88), 4, False)
    # dark door
    ctx.new_path()
    ctx.move_to(x - dw / 2, y); ctx.line_to(x - dw / 2, y - dh + dw / 2)
    ctx.arc(x, y - dh + dw / 2, dw / 2, math.pi, 2 * math.pi)
    ctx.line_to(x + dw / 2, y); ctx.close_path()
    fill_stroke(ctx, "#2A1E3A", True)

    def front():
        poly(ctx, [(x - w / 2 - 60, y - h + 20), (x, y - h - 230), (x + w / 2 + 60, y - h + 20)], roof, True)
        poly(ctx, [(x - w / 2 - 60, y - h + 20), (x, y - h - 230), (x, y - h - 190), (x - w / 2 - 20, y - h + 20)],
             tint(roof, 0.15), False)
        rrect(ctx, x - 80, y - h - 110, 160, 60, 12, "#FFF6E8", True, 5)
        return (x, y - h - 80)
    return x, y - dh, dw, front


def grass(ctx, y, c0="#2F7A5B", c1="#1F5A43"):
    vgrad(ctx, 0, y, W, H - y, c0, c1)
    line(ctx, [(0, y), (W, y)], OUTLINE, 5, False)
    for i in range(0, W, 46):
        poly(ctx, [(i, y + 2), (i + 10, y - 22), (i + 20, y + 2)], c0, False)
