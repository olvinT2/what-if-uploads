"""Original flat-cartoon characters: Person (teen hero, adults, kids) and Dog.

All characters are drawn front-on with big round heads (~1/3 of body height), dark outlines,
dot eyes with highlights and rosy cheeks. Origin = centre between the feet on the floor.

    person(ctx, x, y, s, look=HERO, t=t, arms=((20, 15), (20, 15)), mouth="smile", eyes="open")
    dog(ctx, x, y, s, t=t, talk=0.0..1.0, outfit=("collar",))

Arm angles are degrees from pointing straight down; positive = outward/up (90 = horizontal,
170 = straight up). Each arm is (upper, forearm) absolute angles.
"""
import math
from draw import (ellipse, circle, rrect, poly, line, curve, shadow, set_c, fill_stroke, ellipse_path,
                  hexc, shade, tint, OUTLINE, OUT_W)

# ---------------------------------------------------------------- looks
HERO = dict(skin="#F2C29B", hair="#2B2233", hair_style="short", top="#3D7BE0", top_style="hoodie",
            pants="#2F3A5C", shoes="#F4F4F4", sole="#E2546B")          # the series' blue-hoodie teen
MOM = dict(skin="#E9B48C", hair="#7A3B2E", hair_style="long", top="#E2546B", top_style="shirt",
           pants="#4B4466", shoes="#5B4636", sole="#3B2A20", earrings=True)
DAD = dict(skin="#D9A27A", hair="#3A2A22", hair_style="buzz", top="#3AAE8E", top_style="shirt",
           pants="#3B4A6B", shoes="#5B4636", sole="#3B2A20", beard=True)
TEACHER = dict(skin="#C98E66", hair="#5C5470", hair_style="bun", top="#8A5CD6", top_style="cardigan",
               pants="#3E3A58", shoes="#2E2A3E", sole="#1E1A2E", glasses=True)
KID_A = dict(skin="#F5CFA8", hair="#E0892F", hair_style="short", top="#F7C536", top_style="shirt",
             pants="#3B4A6B", shoes="#F4F4F4", sole="#3AAE8E")
KID_B = dict(skin="#B8794F", hair="#1E1A2E", hair_style="bun", top="#F27BA8", top_style="shirt",
             pants="#4B4466", shoes="#F4F4F4", sole="#8A5CD6")

CHEEK = (1.0, 0.45, 0.5, 0.45)


def _arm_pts(sx, sy, side, a1, a2, s, l1=100, l2=95):
    r1, r2 = math.radians(a1), math.radians(a2)
    ex, ey = sx + side * math.sin(r1) * l1 * s, sy + math.cos(r1) * l1 * s
    hx, hy = ex + side * math.sin(r2) * l2 * s, ey + math.cos(r2) * l2 * s
    return (sx, sy), (ex, ey), (hx, hy)


def eyes_draw(ctx, x, y, s, kind="open", lookx=0.0, looky=0.0, blink_k=1.0, gap=42, big=1.0):
    for side in (-1, 1):
        ex = x + side * gap * s
        if kind in ("closed", "happy") or blink_k < 0.3:
            ctx.new_path()
            if kind == "happy":
                ctx.arc(ex, y + 6 * s, 16 * s, math.pi * 1.15, math.pi * 1.85)
            else:
                ctx.arc(ex, y - 6 * s, 16 * s, math.pi * 0.15, math.pi * 0.85)
            set_c(ctx, OUTLINE); ctx.set_line_width(6 * s); ctx.stroke()
            continue
        if kind == "sleep":
            line(ctx, [(ex - 15 * s, y), (ex + 15 * s, y)], OUTLINE, 5 * s, outline=False)
            continue
        if kind == "dot":
            circle(ctx, ex + lookx * 4 * s, y + looky * 4 * s, 11 * s * big, OUTLINE, outline=False)
            circle(ctx, ex + lookx * 4 * s - 4 * s, y + looky * 4 * s - 4 * s, 3.5 * s, "#FFFFFF", outline=False)
            continue
        rx, ry = 21 * s * big, 25 * s * big
        if kind == "wide":
            rx, ry = 26 * s * big, 31 * s * big
        if kind == "half":
            ry *= 0.6
        ellipse(ctx, ex, y, rx, ry, "#FFFFFF", True, 0, 4 * s)
        pr = (12 if kind != "wide" else 10) * s * big
        px, py = ex + lookx * 7 * s, y + looky * 7 * s + (3 * s if kind == "half" else 0)
        circle(ctx, px, py, pr, OUTLINE, outline=False)
        circle(ctx, px - 4 * s, py - 5 * s, 4 * s, "#FFFFFF", outline=False)
        if kind == "half":   # heavy lid
            ctx.save(); ctx.new_path(); ellipse_path(ctx, ex, y, rx, ry); ctx.clip()
            ctx.rectangle(ex - rx - 2, y - ry - 2, 2 * rx + 4, ry * 0.9); set_c(ctx, ctx_lid_col[0]); ctx.fill()
            ctx.restore()
            line(ctx, [(ex - rx, y - ry * 0.1), (ex + rx, y - ry * 0.1)], OUTLINE, 4 * s, outline=False)


ctx_lid_col = ["#F2C29B"]


def brows_draw(ctx, x, y, s, kind, gap=42):
    if kind in (None, "none"):
        return
    for side in (-1, 1):
        bx = x + side * gap * s
        inner, outer = bx - side * 20 * s, bx + side * 18 * s
        if kind == "angry":       # inner ends low
            p = [(inner, y + 8 * s), (outer, y - 8 * s)]
        elif kind == "worried":   # inner ends high
            p = [(inner, y - 8 * s), (outer, y + 6 * s)]
        elif kind == "smug":
            p = [(bx - 18 * s, y + (0 if side < 0 else -8) * s), (bx + 18 * s, y + (0 if side < 0 else -2) * s)]
        else:  # up / surprised
            p = [(bx - 18 * s, y - 4 * s), (bx, y - 12 * s), (bx + 18 * s, y - 4 * s)]
        line(ctx, p, OUTLINE, 6 * s, outline=False)


def mouth_draw(ctx, x, y, s, kind="smile", talk=0.0):
    """kind: smile, grin, open, o, flat, frown, scream; talk (0..1) opens any mouth."""
    if talk > 0.05 and kind in ("smile", "flat", "grin"):
        kind = "open"
    if kind == "smile":
        ctx.new_path(); ctx.arc(x, y - 12 * s, 22 * s, math.pi * 0.2, math.pi * 0.8)
        set_c(ctx, OUTLINE); ctx.set_line_width(6 * s); ctx.stroke()
    elif kind == "flat":
        line(ctx, [(x - 16 * s, y), (x + 16 * s, y)], OUTLINE, 6 * s, outline=False)
    elif kind == "frown":
        ctx.new_path(); ctx.arc(x, y + 14 * s, 18 * s, math.pi * 1.2, math.pi * 1.8)
        set_c(ctx, OUTLINE); ctx.set_line_width(6 * s); ctx.stroke()
    elif kind == "o":
        ellipse(ctx, x, y, 11 * s, 14 * s, "#7A2E3A", True, 0, 4 * s)
    elif kind in ("open", "grin", "scream"):
        o = max(talk, 0.55 if kind == "open" else 1.0)
        w = (30 if kind != "scream" else 26) * s
        h = (10 + 26 * o) * s * (1.5 if kind == "scream" else 1)
        ctx.new_path()
        ctx.move_to(x - w, y - 4 * s)
        ctx.curve_to(x - w * 0.6, y - 4 * s, x + w * 0.6, y - 4 * s, x + w, y - 4 * s)
        ctx.curve_to(x + w * 0.9, y + h, x - w * 0.9, y + h, x - w, y - 4 * s)
        ctx.close_path()
        fill_stroke(ctx, "#7A2E3A", True, 5 * s)
        if h > 18 * s:
            ctx.save(); ctx.new_path()
            ctx.move_to(x - w, y - 4 * s); ctx.curve_to(x - w * 0.9, y + h, x + w * 0.9, y + h, x + w, y - 4 * s)
            ctx.close_path(); ctx.clip()
            ellipse(ctx, x, y + h * 0.8, w * 0.6, h * 0.35, "#F07A8A", outline=False)
            ctx.rectangle(x - w, y - 6 * s, 2 * w, 8 * s); set_c(ctx, "#FFFFFF"); ctx.fill()
            ctx.restore()


def _hair_back(ctx, x, hy, R, L):
    st = L.get("hair_style", "short")
    if st == "long":
        rrect(ctx, x - R * 1.12, hy - R * 0.3, R * 2.24, R * 1.75, R * 0.5, L["hair"])


def _hair_front(ctx, x, hy, R, L, s):
    st = L.get("hair_style", "short")
    hc = L["hair"]
    if st == "buzz":
        ctx.new_path()
        ctx.arc(x, hy, R + 3 * s, math.pi * 1.08, math.pi * 1.92)
        ctx.curve_to(x + R * 0.6, hy - R * 0.55, x - R * 0.6, hy - R * 0.55, x - (R + 3 * s) * math.cos(0.08 * math.pi), hy - (R + 3 * s) * math.sin(0.08 * math.pi))
        ctx.close_path(); fill_stroke(ctx, hc, True, 5 * s)
        return
    ctx.new_path()
    a0, a1 = math.pi * 1.04, math.pi * 1.96
    ctx.arc(x, hy, R + 8 * s, a0, a1)
    # fringe back across the forehead with bumps
    n = 5
    xr = x + (R + 8 * s) * math.cos(a1)
    xl = x + (R + 8 * s) * math.cos(a0)
    yb = hy - R * 0.28
    for i in range(n):
        xa = xr + (xl - xr) * (i / n)
        xb = xr + (xl - xr) * ((i + 1) / n)
        dip = (R * 0.22) if i % 2 == 0 else (R * 0.12)
        ctx.curve_to(xa, yb + dip, xb, yb + dip, xb, yb - (R * 0.05 if i < n - 1 else 0))
    ctx.close_path()
    fill_stroke(ctx, hc, True, 5 * s)
    # shine
    ctx.new_path(); ctx.arc(x - R * 0.1, hy - R * 0.2, R * 0.78, math.pi * 1.3, math.pi * 1.5)
    set_c(ctx, tint(hc, 0.25)); ctx.set_line_width(7 * s); ctx.stroke()
    if st == "bun":
        circle(ctx, x, hy - R * 1.12, R * 0.38, hc, True, 5 * s)
    if st == "long":
        for side in (-1, 1):
            rrect(ctx, x + side * R * 0.92 - R * 0.2, hy - R * 0.35, R * 0.4, R * 1.15, R * 0.2, hc, True, 5 * s)


def head(ctx, x, hy, s, L, t=0.0, eyes="open", mouth="smile", talk=0.0, brows=None, look=(0, 0),
         blink_k=1.0, sweat=False, blush=True, R=120):
    R = R * s
    _hair_back(ctx, x, hy, R, L)
    for side in (-1, 1):
        circle(ctx, x + side * R * 0.98, hy + 8 * s, 22 * s, L["skin"], True, 5 * s)
        if L.get("earrings"):
            circle(ctx, x + side * R * 0.98, hy + 36 * s, 8 * s, "#F7C536", True, 3 * s)
    circle(ctx, x, hy, R, L["skin"], True, OUT_W * s)
    # face shade (lower right crescent)
    ctx.save(); ctx.new_path(); ctx.arc(x, hy, R - 3 * s, 0, 2 * math.pi); ctx.clip()
    ctx.new_path(); ctx.arc(x + R * 0.35, hy + R * 0.3, R * 0.95, 0, 2 * math.pi)
    ctx.arc_negative(x + R * 0.12, hy + R * 0.05, R * 1.0, 2 * math.pi, 0)
    set_c(ctx, shade(L["skin"], 0.93)); ctx.fill(); ctx.restore()
    if L.get("beard"):
        ctx.save(); ctx.new_path(); ctx.arc(x, hy, R - 3 * s, 0, 2 * math.pi); ctx.clip()
        ellipse(ctx, x, hy + R * 0.75, R * 0.85, R * 0.5, L["hair"], False)
        ctx.restore()
    _hair_front(ctx, x, hy, R, L, s)
    ey = hy + R * 0.02
    ctx_lid_col[0] = L["skin"]
    eyes_draw(ctx, x, ey, s, eyes, look[0], look[1], blink_k)
    brows_draw(ctx, x, ey - 40 * s, s, brows)
    if L.get("glasses"):
        for side in (-1, 1):
            ctx.new_path(); ctx.arc(x + side * 42 * s, ey, 30 * s, 0, 2 * math.pi)
            set_c(ctx, OUTLINE); ctx.set_line_width(5 * s); ctx.stroke()
        line(ctx, [(x - 12 * s, ey - 4 * s), (x + 12 * s, ey - 4 * s)], OUTLINE, 5 * s, outline=False)
    if blush:
        for side in (-1, 1):
            ellipse(ctx, x + side * 70 * s, hy + R * 0.32, 18 * s, 11 * s, CHEEK, outline=False)
    mouth_draw(ctx, x, hy + R * 0.5, s, mouth, talk)
    if sweat:
        sx, sy = x + R * 0.85, hy - R * 0.45 + (t * 60 % 30) * s
        ctx.new_path(); ctx.move_to(sx, sy - 22 * s)
        ctx.curve_to(sx + 14 * s, sy, sx + 10 * s, sy + 14 * s, sx, sy + 14 * s)
        ctx.curve_to(sx - 10 * s, sy + 14 * s, sx - 14 * s, sy, sx, sy - 22 * s)
        fill_stroke(ctx, "#8FD3FF", True, 4 * s)


def person(ctx, x, y, s=1.0, look=HERO, t=0.0, arms=((18, 10), (18, 10)), eyes="open", mouth="smile",
           talk=0.0, brows=None, gaze=(0, 0), bob=True, seed=0.0, sweat=False, hold=None, legs=True,
           squash=0.0, lean=0.0, shadow_on=True):
    """Draw a standing person; feet centre at (x, y). hold(ctx, hand_x, hand_y, side) draws a prop."""
    from draw import blink
    L = look
    b = (math.sin(t * 4.2 + seed) * 4 * s) if bob else 0.0
    sq = 1 + squash + (math.sin(t * 4.2 + seed) * 0.012 if bob else 0)
    if shadow_on and legs:
        shadow(ctx, x, y + 2, 120 * s, 22 * s)
    ctx.save()
    ctx.translate(x, y); ctx.rotate(math.radians(lean)); ctx.scale(1 / math.sqrt(sq), sq); ctx.translate(-x, -y)
    if legs:
        for side in (-1, 1):
            lx = x + side * 40 * s
            rrect(ctx, lx - 28 * s, y - 195 * s, 56 * s, 175 * s, 18 * s, L["pants"], True, OUT_W * s)
            ellipse(ctx, lx + side * 8 * s, y - 20 * s, 46 * s, 24 * s, L["shoes"], True, 0, OUT_W * s)
            ctx.save(); ctx.new_path(); ellipse_path(ctx, lx + side * 8 * s, y - 20 * s, 46 * s, 24 * s); ctx.clip()
            ctx.rectangle(lx - 60 * s, y - 14 * s, 130 * s, 20 * s); set_c(ctx, L["sole"]); ctx.fill(); ctx.restore()
            ellipse(ctx, lx + side * 8 * s, y - 20 * s, 46 * s, 24 * s, None, True, 0, OUT_W * s)
    ty = y - 170 * s + b
    top = L["top"]
    # torso
    tw, th = 230 * s, 255 * s
    if L.get("top_style") == "hoodie":
        ellipse(ctx, x, ty - th + 10 * s, 95 * s, 40 * s, shade(top, 0.8), True, 0, OUT_W * s)
    rrect(ctx, x - tw / 2, ty - th, tw, th, 70 * s, top, True, OUT_W * s)
    ctx.save(); ctx.new_path(); rrect_clip = (x - tw / 2 + 3, ty - th + 3, tw - 6, th - 6)
    from draw import rrect_path
    rrect_path(ctx, *rrect_clip, 66 * s); ctx.clip()
    ctx.rectangle(x + tw * 0.28, ty - th, tw, th); set_c(ctx, shade(top, 0.86)); ctx.fill()
    ctx.restore()
    st = L.get("top_style")
    if st == "hoodie":
        rrect(ctx, x - 70 * s, ty - 95 * s, 140 * s, 62 * s, 22 * s, shade(top, 0.9), True, 5 * s)
        for side in (-1, 1):
            line(ctx, [(x + side * 22 * s, ty - th + 25 * s), (x + side * 26 * s, ty - th + 95 * s)], "#F4F4F4", 6 * s, True, 3 * s)
    elif st == "cardigan":
        rrect(ctx, x - 40 * s, ty - th + 6 * s, 80 * s, th - 12 * s, 20 * s, "#F4F0E6", True, 5 * s)
        for k in range(3):
            circle(ctx, x + 46 * s, ty - th + (70 + k * 55) * s, 6 * s, "#F4F0E6", True, 3 * s)
    elif st == "suit":
        poly(ctx, [(x - 45 * s, ty - th + 8 * s), (x + 45 * s, ty - th + 8 * s), (x, ty - th + 120 * s)], "#FFFFFF", True, 5 * s)
        poly(ctx, [(x - 12 * s, ty - th + 30 * s), (x + 12 * s, ty - th + 30 * s), (x + 16 * s, ty - th + 110 * s),
                   (x, ty - th + 130 * s), (x - 16 * s, ty - th + 110 * s)], "#E2546B", True, 4 * s)
    else:   # shirt collar
        ctx.new_path(); ctx.arc(x, ty - th + 6 * s, 48 * s, math.pi * 0.1, math.pi * 0.9)
        set_c(ctx, shade(top, 0.7)); ctx.set_line_width(8 * s); ctx.stroke()
    # arms
    hands = []
    for side, (a1, a2) in ((-1, arms[0]), (1, arms[1])):
        sx, sy = x + side * 100 * s, ty - th + 50 * s
        p0, p1, p2 = _arm_pts(sx, sy, side, a1, a2, s)
        line(ctx, [p0, p1, p2], top, 56 * s, True, OUT_W * s)
        hands.append((p2, side))
    for (hx, hy), side in hands:
        circle(ctx, hx, hy, 27 * s, L["skin"], True, OUT_W * s)
        if hold:
            hold(ctx, hx, hy, side)
    hy_ = ty - th - 100 * s
    head(ctx, x, hy_, s, L, t, eyes, mouth, talk, brows, gaze, blink(t, seed), sweat)
    ctx.restore()
    return {"head": (x, hy_), "hands": [h[0] for h in hands]}


def bust(ctx, x, y, s, L, t=0.0, **kw):
    """person cut at the waist (for behind tables/desks); y = waist line."""
    return person(ctx, x, y + 170 * s, s, L, t, legs=False, **kw)


# ---------------------------------------------------------------- dog
FUR = "#E8A65D"; FUR_D = "#C47F3C"; BELLY = "#FBE3BF"; EAR = "#8E5427"


def dog_head(ctx, x, hy, s, t=0.0, talk=0.0, eyes="open", brows=None, gaze=(0, 0), seed=0.0, tongue=False,
             sunglasses=False, ear_swing=None, hat=None):
    from draw import blink
    sw = ear_swing if ear_swing is not None else math.sin(t * 5 + seed) * 0.12
    for side in (-1, 1):
        ellipse(ctx, x + side * 98 * s, hy + 18 * s, 40 * s, 78 * s, EAR, True, side * (0.35 + sw), OUT_W * s)
    circle(ctx, x, hy, 108 * s, FUR, True, OUT_W * s)
    # forehead patch + shade
    ctx.save(); ctx.new_path(); ctx.arc(x, hy, 105 * s, 0, 2 * math.pi); ctx.clip()
    ellipse(ctx, x + 70 * s, hy + 60 * s, 90 * s, 110 * s, shade(FUR, 0.92), False)
    ellipse(ctx, x - 40 * s, hy - 52 * s, 34 * s, 26 * s, BELLY, False, -0.4)
    ctx.restore()
    # muzzle
    ellipse(ctx, x, hy + 48 * s, 66 * s, 48 * s, BELLY, True, 0, 5 * s)
    # mouth (opens downwards when talking)
    o = max(0.0, talk)
    my = hy + 66 * s
    if o > 0.05:
        ctx.new_path()
        ctx.move_to(x - 30 * s, my - 4 * s)
        ctx.curve_to(x - 22 * s, my + (8 + 34 * o) * s, x + 22 * s, my + (8 + 34 * o) * s, x + 30 * s, my - 4 * s)
        ctx.close_path(); fill_stroke(ctx, "#7A2E3A", True, 5 * s)
        ellipse(ctx, x, my + (4 + 20 * o) * s, 14 * s, (5 + 8 * o) * s, "#F07A8A", False)
    else:
        for side in (-1, 1):
            ctx.new_path(); ctx.arc(x + side * 15 * s, my - 6 * s, 15 * s, math.pi * 0.05, math.pi * 0.95)
            set_c(ctx, OUTLINE); ctx.set_line_width(5 * s); ctx.stroke()
        if tongue:
            ctx.new_path(); ctx.move_to(x - 13 * s, my + 4 * s)
            ctx.curve_to(x - 14 * s, my + 34 * s, x + 14 * s, my + 34 * s, x + 13 * s, my + 4 * s)
            fill_stroke(ctx, "#F07A8A", True, 4 * s)
    line(ctx, [(x, hy + 38 * s), (x, my - 4 * s)], OUTLINE, 5 * s, outline=False)
    # nose
    ellipse(ctx, x, hy + 30 * s, 24 * s, 16 * s, "#2B2233", True, 0, 4 * s)
    ellipse(ctx, x - 7 * s, hy + 25 * s, 7 * s, 4 * s, "#FFFFFF", False)
    ey = hy - 18 * s
    if sunglasses:
        for side in (-1, 1):
            rrect(ctx, x + side * 42 * s - 32 * s, ey - 20 * s, 64 * s, 40 * s, 14 * s, "#1E1A2E", True, 4 * s)
            line(ctx, [(x + side * 42 * s - 18 * s, ey - 10 * s), (x + side * 42 * s - 4 * s, ey - 10 * s)], "#6B6890", 5 * s, False)
        line(ctx, [(x - 12 * s, ey - 8 * s), (x + 12 * s, ey - 8 * s)], "#1E1A2E", 6 * s, False)
    else:
        ctx_lid_col[0] = FUR
        eyes_draw(ctx, x, ey, s, eyes, gaze[0], gaze[1], blink(t, seed + 2), gap=40, big=0.95)
        brows_draw(ctx, x, ey - 36 * s, s, brows, gap=40)
    for side in (-1, 1):
        ellipse(ctx, x + side * 68 * s, hy + 34 * s, 14 * s, 9 * s, CHEEK, False)
    if hat == "top":
        rrect(ctx, x - 80 * s, hy - 118 * s, 160 * s, 22 * s, 10 * s, "#1E1A2E", True, 4 * s)
        rrect(ctx, x - 52 * s, hy - 200 * s, 104 * s, 90 * s, 10 * s, "#1E1A2E", True, 4 * s)
        rrect(ctx, x - 52 * s, hy - 135 * s, 104 * s, 16 * s, 0, "#E2546B", False)


def dog(ctx, x, y, s=1.0, t=0.0, talk=0.0, eyes="open", brows=None, gaze=(0, 0), outfit=("collar",),
        wag=1.0, seed=0.0, tongue=False, bob=True, hold=None, paw_up=0.0, shadow_on=True, head_tilt=0.0):
    """Sitting dog, feet centre at (x, y). outfit: collar, tie, robe, sunglasses, tophat, bowtie."""
    b = math.sin(t * 4.6 + seed) * 3 * s if bob else 0
    if shadow_on:
        shadow(ctx, x, y + 2, 140 * s, 22 * s)
    body = "#F2F0FF" if "robe" in outfit else FUR
    if "suit" in outfit:
        body = "#2F3A5C"
    # tail
    wa = math.sin(t * 14 * wag + seed) * 0.5 * wag
    tx, ty = x + 100 * s, y - 60 * s
    curve(ctx, (tx, ty), (tx + 60 * s, ty - 10 * s), (tx + 70 * s + 40 * s * wa, ty - 70 * s),
          (tx + 50 * s + 60 * s * wa, ty - 120 * s), FUR, 26 * s, True, OUT_W * s)
    # haunches
    for side in (-1, 1):
        ellipse(ctx, x + side * 78 * s, y - 55 * s + b * 0.3, 70 * s, 55 * s, body if "robe" in outfit else FUR, True, 0, OUT_W * s)
        ellipse(ctx, x + side * 110 * s, y - 14 * s, 40 * s, 20 * s, FUR, True, 0, OUT_W * s)
    # body
    ellipse(ctx, x, y - 150 * s + b, 100 * s, 125 * s, body, True, 0, OUT_W * s)
    if "robe" in outfit:
        poly(ctx, [(x - 40 * s, y - 255 * s + b), (x, y - 150 * s + b), (x + 40 * s, y - 255 * s + b)], BELLY, True, 5 * s)
        line(ctx, [(x - 95 * s, y - 120 * s + b), (x + 95 * s, y - 120 * s + b)], "#B7A8F0", 14 * s, True, 4 * s)
    elif "suit" in outfit:
        poly(ctx, [(x - 40 * s, y - 262 * s + b), (x + 40 * s, y - 262 * s + b), (x, y - 160 * s + b)], "#FFFFFF", True, 5 * s)
    else:
        ellipse(ctx, x, y - 140 * s + b, 58 * s, 85 * s, BELLY, False)
    # front legs
    for side in (-1, 1):
        lx = x + side * 40 * s
        if side == 1 and paw_up > 0:
            continue
        rrect(ctx, lx - 22 * s, y - 150 * s + b, 44 * s, 140 * s + abs(b), 20 * s, FUR, True, OUT_W * s)
        ellipse(ctx, lx, y - 12 * s, 32 * s, 18 * s, BELLY, True, 0, OUT_W * s)
    hand = None
    if paw_up > 0:
        a = math.radians(30 + 110 * paw_up)
        sx, sy = x + 55 * s, y - 210 * s + b
        hx, hy = sx + math.sin(a) * 100 * s, sy + math.cos(a) * 100 * s
        line(ctx, [(sx, sy), (hx, hy)], FUR if "suit" not in outfit else body, 44 * s, True, OUT_W * s)
        circle(ctx, hx, hy, 26 * s, BELLY, True, OUT_W * s)
        hand = (hx, hy)
        if hold:
            hold(ctx, hx, hy, 1)
    # collar / tie
    ny = y - 262 * s + b
    if "collar" in outfit:
        rrect(ctx, x - 70 * s, ny - 12 * s, 140 * s, 26 * s, 13 * s, "#E2546B", True, 5 * s)
        circle(ctx, x, ny + 26 * s, 14 * s, "#F7C536", True, 4 * s)
    if "tie" in outfit:
        poly(ctx, [(x - 14 * s, ny + 4 * s), (x + 14 * s, ny + 4 * s), (x + 20 * s, ny + 100 * s), (x, ny + 125 * s),
                   (x - 20 * s, ny + 100 * s)], "#E2546B", True, 5 * s)
        poly(ctx, [(x - 20 * s, ny - 10 * s), (x + 20 * s, ny - 10 * s), (x + 14 * s, ny + 12 * s), (x - 14 * s, ny + 12 * s)], "#C93A55", True, 5 * s)
    if "bowtie" in outfit:
        poly(ctx, [(x, ny + 6 * s), (x - 34 * s, ny - 14 * s), (x - 34 * s, ny + 26 * s)], "#E2546B", True, 5 * s)
        poly(ctx, [(x, ny + 6 * s), (x + 34 * s, ny - 14 * s), (x + 34 * s, ny + 26 * s)], "#E2546B", True, 5 * s)
        circle(ctx, x, ny + 6 * s, 10 * s, "#C93A55", True, 4 * s)
    ctx.save()
    hx0, hy0 = x, y - 345 * s + b
    ctx.translate(hx0, hy0); ctx.rotate(head_tilt); ctx.translate(-hx0, -hy0)
    dog_head(ctx, hx0, hy0, s, t, talk, eyes, brows, gaze, seed, tongue, "sunglasses" in outfit,
             hat="top" if "tophat" in outfit else None)
    ctx.restore()
    return {"head": (hx0, hy0), "paw": hand}


def talk_curve(t, t0, t1, rate=11.0, seed=0.0):
    """mouth openness for lip-flap between t0 and t1."""
    if not (t0 <= t < t1):
        return 0.0
    v = 0.5 + 0.5 * math.sin((t - t0) * rate + seed) * math.sin((t - t0) * rate * 0.37 + 1 + seed)
    return max(0.0, min(1.0, 0.2 + v))
