"""EP21 'What If Your Dog Could Talk?' - one function per scene: draw(t) -> Frame (t = scene-local seconds)."""
import os, sys, json, math
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "lib"))
from draw import (Frame, W, H, camera, shake, prog, ease_out, ease_in_out, pop, clamp, lerp, countup, rrect,
                  circle, ellipse, line, curve, poly, set_c, vgrad, radial_glow, hexc, shade, tint, shadow)
from chars import person, bust, dog, dog_head, talk_curve, HERO, MOM, TEACHER
import bg
from bg import FLOOR
import ui
from timeline import VO, CAP_KEYS, BUBBLES, DUR, EP, TITLE_T

VOLEN = json.load(open(os.path.join(ROOT, "audio", "vo", "vo_lengths.json")))
LINES = VOLEN["lines"]
AGENT = dict(skin="#E0B088", hair="#1E1A2E", hair_style="buzz", top="#4B4466", top_style="suit",
             pants="#2E2A3E", shoes="#1E1A2E", sole="#1E1A2E", glasses=True)


def talking(scene, who, t):
    for (sc, w, text, t0, t1, *_r) in BUBBLES:
        if sc == scene and w == who:
            d = min(t1 - t0, 0.25 + 0.055 * len(text))
            v = talk_curve(t, t0 + 0.05, t0 + d, 13, seed=len(text))
            if v:
                return v
    return 0.0


def bubbles(fr, scene, t):
    for (sc, w, text, t0, t1, x, y, tx, tail) in BUBBLES:
        if sc == scene:
            ui.bubble(fr, text, x, y, t, t0, t1, tail=tail, tail_x=tx, shout=text.isupper())


def caps(fr, scene, t, y=1560):
    for key, (sc, t0) in VO.items():
        if sc == scene:
            kw, rd = CAP_KEYS.get(key, ((), ()))
            ui.captions(fr, t, LINES[key], t0, VOLEN["lengths"][key], y=y, keywords=kw, red=rd)


def intro_zoom(t):
    return 1.0 + 0.06 * (1 - ease_out(prog(t, 0, 0.45)))


class stage(camera):
    """house framing for indoor scenes: content scaled 1.12 and pushed down so captions sit on the floor."""

    def __init__(self, ctx):
        super().__init__(ctx, 1.12, 540, 1000, 0, 110)


def finish(fr, scene, t, cap_y=1330, mark=True):
    if scene != "s1":
        ui.flash(fr, t, 0.0, 0.16)
    if mark:
        ui.series_mark(fr, EP)


# ------------------------------------------------------------------ S1 bedroom, the dog talks
def s1(t):
    fr = Frame(); c = fr.ctx
    st = stage(c); st.__enter__()
    z = intro_zoom(t) + 0.05 * prog(t, 0, 7)
    dx, dy = shake(t, 3.25, 0.35, 16)
    woke = t >= 3.25
    with camera(c, z, 560, 1000, dx, dy):
        bg.room(c, "#7E6BE0", "#C3A6F5", "#5B4A9E", "#43357A")
        bg.window(c, 90, 300, 300, 330, ("#FF9E7A", "#FFE0A3"), True, t)
        bg.shelf(c, 600, 470, 380, ("book", "trophy", "ball", "plant"), "#5B3FA8")
        bg.poster(c, 640, 560, 150, 190, "#F27BA8", "#FFFFFF", "bone")
        bg.poster(c, 830, 560, 150, 190, "#3FB8E0", "#FFFFFF", "star")
        bg.lamp(c, 140, FLOOR - 10, 330, on=True)
        bg.clock(c, 470, 700, 46, 6, 0)
        top = bg.bed(c, 690, FLOOR, 600, "#F7C536")
        if not woke:
            bust(c, 690, 1090, 0.88, HERO, t, arms=((15, 5), (15, 5)), eyes="sleep", mouth="o", lean=-14, bob=True)
        else:
            k = ease_out(prog(t, 3.25, 3.5))
            bust(c, 690, 1090 - 30 * (1 - k), 0.88, HERO, t, arms=((150, 165), (150, 165)), eyes="wide",
                 mouth="scream", brows="up", sweat=t > 4.0, squash=-0.06 * (1 - k))
        bg.bed_front(c, 690, FLOOR, 600, "#F7C536")
        dog(c, 250, 1330, 0.9, t, talk=talking("s1", "dog", t), eyes="half" if t > 2.6 else "open",
            brows="smug" if t > 2.6 else None, outfit=("collar",), gaze=(0.6, -0.3), tongue=t < 2.6, wag=1.0)
        if not woke:
            for i in range(3):
                ph = (t * 0.6 + i / 3) % 1
                fr.text("Z", 800 + ph * 80, 640 - ph * 160, 40 + 30 * ph, (255, 255, 255), 900, stroke=6, alpha=1 - ph)
        else:
            k = pop(t, 3.25, 0.25)
            if k > 0 and t < 5.0:
                fr.text("!", 840, 520, 140 * k, ui.YELLOW, 900, stroke=10)
    bubbles(fr, "s1", t)
    st.__exit__()
    caps(fr, "s1", t)
    finish(fr, "s1", t)
    return fr


# ------------------------------------------------------------------ S2 kitchen, snitching
def s2(t):
    fr = Frame(); c = fr.ctx
    st = stage(c); st.__enter__()
    dx, dy = shake(t, 5.1, 0.4, 20)
    with camera(c, intro_zoom(t), 540, 900, dx, dy):
        bg.room(c, "#3FB8AF", "#8EE0D0", "#F4E3C1", "#E2C99A", skirting="#FFFFFF")
        # cabinets + window
        for i in range(4):
            bg.rrect(c, 40 + i * 250, 250, 230, 230, 16, "#FFF6E8", True)
            bg.rrect(c, 60 + i * 250, 270, 190, 190, 12, "#F4E3C1", True, 4)
            circle(c, 230 + i * 250, 370, 8, "#C98E2E", True, 3)
        bg.window(c, 380, 540, 320, 260, ("#8FD3FF", "#E0F6FF"), True, t)
        bg.clock(c, 900, 640, 56, 7, 30)
        bg.plant(c, 120, 1000, 0.8)
        mom_angry = t >= 5.1
        bust(c, 230, 1110, 0.95, MOM, t, arms=((150, 175), (150, 175)) if mom_angry else ((25, 60), (25, 60)),
             eyes="wide" if mom_angry else "open", brows="angry" if mom_angry else None,
             mouth="scream" if mom_angry else "smile", talk=talking("s2", "mom", t), gaze=(0.8, 0), seed=1.0)
        boy_caught = t >= 3.0
        bust(c, 560, 1110, 0.88, HERO, t, arms=((20, 40), (20, 40)), eyes="wide" if boy_caught else "open",
             mouth="flat" if boy_caught else "smile", brows="worried" if boy_caught else None,
             sweat=boy_caught, gaze=(0.8, 0) if t < 5.1 else (-0.8, 0), seed=2.0)
        bg.chair_back(c, 870, 1150, 230, 330, "#F27BA8")
        dog(c, 870, 1160, 0.82, t, talk=talking("s2", "dog", t), eyes="half", brows="smug", outfit=("collar",),
            gaze=(-0.8, 0), shadow_on=False, seed=3)
        bg.table(c, 1080, 190, "#FFF6E8", "#F0506E")
        bg.bowl(c, 560, 1100, "#3FB8E0")
        bg.bowl(c, 860, 1100, "#F7C536", "#C47F3C")
        bg.mug(c, 250, 1110, "#8A5CD6", True, t)
    if t >= 2.4:
        ui.pill(fr, "SECRETS LEAKED", "1", 165, ui.BAD, t, 2.4)
    bubbles(fr, "s2", t)
    st.__exit__()
    caps(fr, "s2", t)
    finish(fr, "s2", t)
    return fr


# ------------------------------------------------------------------ S3 classroom, homework
def s3(t):
    fr = Frame(); c = fr.ctx
    st = stage(c); st.__enter__()
    dx, dy = shake(t, 5.9, 0.4, 18)
    with camera(c, intro_zoom(t), 540, 900, dx, dy):
        bg.room(c, "#F3C969", "#F7DFA0", "#B07A48", "#8E5E34")
        pos = bg.chalkboard(c, 130, 270, 820, 360, ("HOMEWORK", "DUE TODAY!"))
        fr.text("HOMEWORK", 540, 340, 64, (240, 240, 230), 800)
        fr.text("DUE TODAY!", 540, 425, 64, (255, 214, 64), 800)
        bg.clock(c, 990, 230, 44, 9, 0)
        angry = t >= 6.0
        person(c, 220, FLOOR, 0.95, TEACHER, t,
               arms=((40, 130), (40, 130)) if angry else ((25, 20), (100, 160)),
               eyes="half" if angry else "open", brows="angry" if angry else None,
               mouth="frown" if angry else "smile", talk=talking("s3", "teacher", t), gaze=(0.8, 0.2), seed=1.4)
        bg.desk(c, 790, FLOOR - 10, 440, 230, "#C98E2E")
        bust(c, 790, 1060, 0.86, HERO, t, arms=((95, 150), (95, 150)) if 2.7 <= t < 4.3 else ((20, 60), (20, 60)),
             eyes="wide" if t >= 4.0 else "open", brows="worried" if t >= 4.0 else None,
             mouth="flat" if t >= 4.0 else "smile", talk=talking("s3", "boy", t), sweat=t >= 4.3,
             gaze=(-0.8, 0.3), seed=0.6)
        rrect(c, 570, 1000, 440, 40, 10, "#E0A955", True)
        back, front = bg.backpack(c, 520, 1330, 1.05, "#F27BA8", open_=t >= 3.9)
        back()
        if t >= 3.9:
            k = ease_out(prog(t, 3.9, 4.3))
            hy = lerp(1250, 975, k)
            for sx in (-1, 1):
                circle(c, 520 + sx * 80, 1112, 26, "#FBE3BF", True)
            dog_head(c, 520, hy, 0.74, t, talk=talking("s3", "dog", t), eyes="half" if t > 5.0 else "wide",
                     brows="smug" if t > 5.0 else "up", gaze=(0.6, -0.2))
        front()
    if t >= 6.0:
        ui.pill(fr, "SECRETS LEAKED", "2", 165, ui.BAD, t, 6.0)
    bubbles(fr, "s3", t)
    st.__exit__()
    caps(fr, "s3", t)
    finish(fr, "s3", t)
    return fr


def fmt(n):
    return f"{int(round(n)):,}"


# ------------------------------------------------------------------ S4 stream room, viral
def s4(t):
    fr = Frame(); c = fr.ctx
    st = stage(c); st.__enter__()
    famous = t >= 2.9
    with camera(c, intro_zoom(t) + 0.04 * prog(t, 0, 8.5), 540, 950):
        bg.room(c, "#2E2068", "#5B3FA8", "#2A1E50", "#1E1640", skirting="#3FE0D0")
        for i, col in enumerate(("#3FE0D0", "#F27BA8")):
            line(c, [(0, 380 + i * 26), (W, 380 + i * 26)], col, 8, False)
        bg.shelf(c, 60, 560, 260, ("led", "led", "led"), "#4B3A8A")
        bg.shelf(c, 760, 560, 260, ("led", "trophy", "led"), "#4B3A8A")
        bg.ring_light(c, 540, 860, 270, 1.0)
        bg.chair_back(c, 540, 1240, 320, 470, "#F0506E")
        dog(c, 540, 1250, 0.98, t, talk=talking("s4", "dog", t), eyes="open", outfit=("collar", "sunglasses") if famous else ("collar",),
            gaze=(0, 0), tongue=not famous, wag=1.6, seed=4)
        # boy filming from the left edge
        bust(c, 110, 1260, 0.8, HERO, t, arms=((80, 120), (115, 120)), eyes="happy" if famous else "open",
             mouth="grin" if famous else "smile", seed=2)
        bg.phone(c, 260, 1010, 0.85, 0.15, "#1E1A2E", rec=True, t=t)
        # hearts
        if t > 0.8:
            for i in range(10):
                ph = ((t - 0.8) * (0.5 + 0.08 * i) + i * 0.13) % 1
                if t - 0.8 < i * 0.15:
                    continue
                hx = 720 + 260 * math.sin(i * 2.1) * 0.5 + 40 * math.sin(t * 3 + i)
                ui.heart(c, hx + 60, 1150 - ph * 650, 22 + 8 * (i % 3), ("#F0506E", "#F27BA8", "#F7C536")[i % 3])
    # LIVE tag
    rrect(c, 100, 300, 150, 56, 14, "#F0506E", True)
    circle(c, 132, 328, 9, "#FFFFFF" if int(t * 2) % 2 == 0 else "#F0506E", False)
    fr.text("LIVE", 188, 329, 32, (255, 255, 255), 900)
    ui.pill(fr, "FOLLOWERS", fmt(countup(t, 0.6, 4.6, 0, 3_000_000)), 165, ui.GOOD, t, 0.4)
    if t >= 3.0:
        ui.pill(fr, "WALLET", "$" + fmt(countup(t, 3.2, 5.5, 0, 90_000)), 255, ui.GOLD, t, 3.0, size=36)
    for i, tt in enumerate((1.2, 1.9, 2.6, 3.3, 4.0)):
        ui.floater(fr, "+" + ("10K", "50K", "250K", "1M", "1M")[i], 880 - (i % 2) * 90, 1000, t, tt, 1.0, (58, 208, 122), 56)
    bubbles(fr, "s4", t)
    st.__exit__()
    caps(fr, "s4", t)
    finish(fr, "s4", t)
    return fr


# ------------------------------------------------------------------ S5 agent office, 90/10
def s5(t):
    fr = Frame(); c = fr.ctx
    st = stage(c); st.__enter__()
    with camera(c, intro_zoom(t), 540, 900):
        bg.room(c, "#26305E", "#3E4F94", "#5B4A9E", "#43357A", skirting="#F7C536")
        rrect(c, 230, 280, 620, 100, 20, "#F7C536", True)
        fr.text("BIG BONE TALENT", 540, 332, 52, (30, 26, 46), 900)
        bg.frame(c, 70, 470, 200, 240, "#2E2068", "disc")
        bg.frame(c, 830, 470, 180, 220, "#3FB8E0", "mountain")
        bg.plant(c, 990, FLOOR - 10, 0.9)
        bust(c, 330, 1040, 0.9, AGENT, t, arms=((30, 80), (30, 80)), talk=talking("s5", "agent", t),
             eyes="open", mouth="smile", brows="smug", gaze=(0.6, 0), seed=1.1)
        bg.chair_back(c, 760, 1080, 270, 400, "#1E1A2E")
        dog(c, 760, 1070, 0.84, t, talk=talking("s5", "dog", t), outfit=("suit", "tie", "sunglasses"),
            shadow_on=False, seed=5, wag=0.6)
        bg.desk(c, 540, FLOOR + 40, 980, 300, "#8E5427")
        rrect(c, 230, 960, 200, 56, 10, "#F7C536", True, 5)
        fr.text("AGENT", 330, 989, 30, (30, 26, 46), 900)
        bg.mug(c, 900, 985, "#F0506E", True, t, 0.8)
    # contract card
    if 3.8 <= t < 7.0:
        k_in = pop(t, 3.8, 0.35)
        out = ease_in_out(prog(t, 6.5, 6.9))
        c.new_path(); c.rectangle(0, 0, W, H); c.set_source_rgba(0.08, 0.05, 0.16, 0.5 * min(1, k_in) * (1 - out)); c.fill()
        cy = 860 + 1100 * out
        with camera(c, max(0.01, k_in), 540, cy, 0, 0, -0.03):
            rrect(c, 190, cy - 400, 700, 800, 24, "#FFF9EC", True, 7)
            fr.text("CONTRACT", 540, cy - 320, 64, (30, 26, 46), 900)
            line(c, [(260, cy - 260), (820, cy - 260)], "#D9CDB0", 5, False)
            fr.text("DOG", 280, cy - 170, 60, (30, 26, 46), 900, anchor="lm")
            fr.text("90%", 800, cy - 170, 80, (46, 170, 98), 900, anchor="rm")
            fr.text("YOU", 280, cy - 40, 60, (30, 26, 46), 900, anchor="lm")
            fr.text("10%", 800, cy - 40, 80, (230, 70, 95), 900, anchor="rm")
            for yy in (cy + 50, cy + 90, cy + 130):
                line(c, [(270, yy), (810, yy)], "#E6DCC4", 10, False)
            fr.text("SIGN HERE:", 280, cy + 230, 36, (120, 110, 140), 800, anchor="lm")
            line(c, [(480, cy + 260), (810, cy + 260)], "#1E1A2E", 4, False)
            p = prog(t, 4.6, 5.7)
            if p > 0:
                pts = []
                n = int(60 * p) + 2
                for i in range(n):
                    u = i / 59
                    pts.append((500 + 290 * u, cy + 225 + 22 * math.sin(u * 19) * (1 - u * 0.4) - 10 * u))
                line(c, pts, "#2F5BD0", 7, False)
                if p < 1:
                    hx, hy = pts[-1]
                    line(c, [(hx, hy), (hx + 60, hy + 110)], "#F7C536", 14, True, 4)
                    circle(c, hx + 70, hy + 135, 34, HERO["skin"], True)
    wal = 90_000 if t < 6.0 else countup(t, 6.0, 6.8, 90_000, 9_000)
    ui.pill(fr, "WALLET", "$" + fmt(wal), 165, ui.GOLD if t < 6.0 else ui.BAD, t, 0.0, flash=1.0 if 6.0 <= t < 6.8 else 0)
    if t >= 6.0:
        ui.floater(fr, "-90%", 760, 260, t, 6.0, 1.4, (240, 80, 110), 70, 60)
    bubbles(fr, "s5", t)
    st.__exit__()
    caps(fr, "s5", t)
    finish(fr, "s5", t)
    return fr


# ------------------------------------------------------------------ S6 backyard, the doghouse
def s6(t):
    fr = Frame(); c = fr.ctx
    zk = ease_in_out(prog(t, 0.6, 2.8))
    z = lerp(1.45, 1.0, zk)
    cx, cy = lerp(420, 540, zk), lerp(680, 960, zk)
    with camera(c, z, cx, cy):
        vgrad(c, 0, 0, W, 1100, "#151A44", "#4B3A8A")
        bg.stars(c, t, 45, 900)
        radial_glow(c, 900, 300, 200, "#FFF6D6", 0.25)
        circle(c, 900, 300, 64, "#FFF6D6", False)
        circle(c, 875, 285, 64, "#2A2A62", False)
        bg.grass(c, 1080, "#2F7A5B", "#1F4A3A")
        bg.fence(c, 1090, "#B7A8F0", 160)
        wx, wy, ww, wh = bg.house(c, 420, 1100, 700, 560, "#F2D6A2", "#B5523B", True)
        c.save(); c.new_path(); c.rectangle(wx, wy, ww, wh); c.clip()
        def hold_mug(ctx, hx, hy, side):
            bg.mug(ctx, hx + 10, hy + 30, "#F27BA8", True, t, 0.6)
        dog(c, 420, wy + wh + 110, 0.6, t, talk=talking("s6", "dog", t), outfit=("robe",), eyes="half",
            brows="smug", paw_up=0.55, hold=hold_mug, shadow_on=False, gaze=(0.5, 0.5), seed=6, wag=0.4)
        c.restore()
        bg.window_front(c, wx, wy, ww, wh)
        # doghouse
        shadow(c, 760, 1530, 300, 40)
        dx_, dtop, dw, front = bg.doghouse(c, 760, 1530, 500, 400, "#E2546B", "#6B3FA0")
        sad = t >= 2.5
        from chars import head
        head(c, 760, 1405, 0.78, HERO, t, eyes="open", mouth="frown" if sad else "flat",
             brows="worried", look=(-0.4, -0.6), blink_k=1.0)
        for sx in (-1, 1):
            circle(c, 760 + sx * 118, 1470, 24, HERO["skin"], True)
        if t > 5.4:
            ph = ((t - 5.4) * 0.8) % 1
            ellipse(c, 718, 1420 + ph * 60, 8, 12, (0.56, 0.83, 1.0, 1 - ph), False)
        # shoes sticking out the back
        for i in range(2):
            ellipse(c, 1035, 1440 + i * 50, 46, 22, "#F4F4F4", True, 0.1)
            rrect(c, 1010, 1452 + i * 50 - 4, 60, 10, 4, "#E2546B", False)
        sx_, sy_ = front()
        fr.text("BOY", sx_, sy_ - 1, 42, (30, 26, 46), 900)
    ui.pill(fr, "HOME OWNER", "THE DOG", 165, ui.GOLD, t, 1.2)
    bubbles(fr, "s6", t)
    if t < TITLE_T:
        caps(fr, "s6", t, y=1730)
    else:
        a = clamp((t - TITLE_T) / 0.3)
        c.new_path(); c.rectangle(0, 0, W, H); c.set_source_rgba(0.06, 0.04, 0.14, 0.55 * a); c.fill()
        ui.title_card(fr, t, TITLE_T, "WHO'S A", "GOOD BOY?", y=760, sub="(the dog kept the Wi-Fi password)")
    finish(fr, "s6", t)
    if t >= TITLE_T + 1.2:
        ui.series_mark(fr, EP, y=1130, alpha=clamp((t - TITLE_T - 1.2) / 0.3))
    return fr


SCENE_FN = {"s1": s1, "s2": s2, "s3": s3, "s4": s4, "s5": s5, "s6": s6}
