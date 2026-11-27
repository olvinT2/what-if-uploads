"""Scene 6 - Month Nine (11 s / 330 f): school, dinner, 3:47 AM, +1%, giant red candle."""
import os, random
from common import run, TEXD
import bpy
import larp_assets as A
import larp_world as W
import textures as T
import screens as S

FRAMES = 330
SCH, DIN = (300, 0, 0), (600, 0, 0)
NIGHT0, NIGHT1, CANDLE = 121, 180, 236


def hide_coll(coll, ranges):
    for ob in list(coll.all_objects):
        A.key_hide(ob, ranges)


def phone_in_hand(boy, name):
    ph = W.phone(name, boy.p["wristR"], None, loc=(0, 0.01, -0.1), coll=boy.coll)
    A.box(name + "_Glow", (0.062, 0.004, 0.13), A.mat("phone_glow", color="#9FD8FF", emit=2.0), ph, (0, -0.007, 0), coll=boy.coll)
    return ph


HEADDOWN = {"spine": (18, 0, 0), "neck": (10, 0, 0), "head": (24, 0, 0), "shoulderL": (-22, 18, 0), "shoulderR": (-22, -18, 0),
            "elbowL": (-85, 0, 0), "elbowR": (-85, 0, 0), "wristL": (0, 0, 0), "wristR": (0, 0, 0)}


def build(s):
    w = A.world("#C9D8E6", 0.45, backdrop="#7F97AE", backdrop_strength=1.0)
    bg, bd = w.node_tree.nodes["Background"], w.node_tree.nodes["Background.001"]
    sun = A.sun((-0.62, 0.42, -0.66), energy=5.0, angle=3)
    random.seed(9)
    # ------------------------------------------------------------- a) school
    cls, seats = W.classroom(SCH)
    looks = [("#E58E5A", "curly"), ("#6FAE7B", "short"), ("#C9798A", "long"), ("#E8C25A", "bun"), (None, None),
             ("#8E7CC3", "buzz"), ("#5E86C2", "long"), ("#D9695F", "short"), ("#7FB3B0", "curly")]
    skins = ["#F2C9A8", "#C68A5E", "#E8B894", "#9A6A4A", "#F0D2B8"]
    for i, (pos, (top, hair)) in enumerate(zip(seats, looks)):
        if top is None:
            boy = A.Boy("BoySchool", loc=pos, rot_z=180)
            boy.pose({**A.POSES["sit_type"], **HEADDOWN}); boy.key_all(1)
            phone_in_hand(boy, "PhoneSchool")
            for f in range(1, 61, 8):
                boy.pose({"elbowR": (-85 + (4 if (f // 8) % 2 else 0), 0, 0)}, f)
            continue
        st = A.Boy(f"Student{i}", loc=pos, rot_z=180, hair=hair, hood=random.random() < 0.5,
                   colors={"hoodie": top, "hoodie_dk": top, "skin": random.choice(skins), "hair": random.choice(["#2B211C", "#5A3A28", "#8C5A3C", "#1B1B1B"]),
                           "pants": random.choice(["#2F3440", "#4F5D7A", "#6A5D50"])})
        st.pose({**A.POSES["sit_type"], "head": (-4, 0, random.uniform(-10, 10)), "spine": (2, 0, 0)}); st.key_all(1)
    teacher = A.Boy("Teacher", loc=(SCH[0] + 2.0, 3.5, 0), rot_z=10, hair="long", hood=False,
                    colors={"hoodie": "#9C8AC9", "hoodie_dk": "#7F6EAD", "pants": "#4A4A55", "hair": "#6B4A3A", "skin": "#EAC0A0"})
    teacher.pose(A.POSES["stand"]); teacher.key_all(1)
    teacher.pose({"shoulderL": (-100, 30, 0), "elbowL": (-10, 0, 0), "head": (0, 0, 30)}, 20)
    teacher.pose({"shoulderL": (-110, 34, 0), "elbowL": (-5, 0, 0), "head": (0, 0, 0)}, 50)
    # ------------------------------------------------------------- b) dinner
    W.dining_room(DIN)
    mom = A.Boy("Mom", loc=(DIN[0] - 1.25, 0, 0.07), rot_z=90, hair="long", hood=False,
                colors={"hoodie": "#C9798A", "hoodie_dk": "#B3667A", "pants": "#4F5866", "hair": "#4A3326", "skin": "#EAC0A0"})
    dad = A.Boy("Dad", loc=(DIN[0] + 1.25, 0, 0.07), rot_z=-90, hair="buzz", hood=False,
                colors={"hoodie": "#6C8FB3", "hoodie_dk": "#5A7BA0", "pants": "#4A4F59", "hair": "#2B2522", "skin": "#E2B18F"})
    A.area("DinFill", (DIN[0] + 1.8, 2.8, 2.9), (DIN[0], -0.4, 0.9), energy=350, size=3.0, color="#FFE9D2")
    kid = A.Boy("BoyDinner", loc=(DIN[0], -0.85, 0.07), rot_z=180)
    kid.pose({**A.POSES["sit_type"], **HEADDOWN}); kid.key_all(61)
    phone_in_hand(kid, "PhoneDinner")
    for p_, ph in ((mom, 0), (dad, 9)):
        p_.pose({**A.POSES["sit_type"], "head": (6, 0, 0)}); p_.key_all(61)
        for f in range(61 + ph, 121, 18):
            p_.pose({"shoulderR": (-45, -14, 0), "elbowR": (-60, 0, 0)}, f)
            p_.pose({"shoulderR": (-40, -28, 0), "elbowR": (-125, 0, 0), "head": (0, 0, 0)}, f + 8)
    dad.pose({"head": (0, 0, 25)}, 100); mom.pose({"head": (0, 0, -20)}, 108)   # parents glance at him
    # ------------------------------------------------------------- bedroom (c, d, e)
    plus = S.wallet(os.path.join(TEXD, "wallet_plus1.png"), "$2.77", "+1.02%  today", col=S.GREEN, trend=0.01, seed=12)
    bed = A.build_bedroom(screen_img=plus, poster_imgs=[(T.poster_moon(), 420, 600, 0.95), (T.poster_chart(), 420, 320, -0.55)])
    chair = bpy.data.objects["Chair"]
    desk = A.Boy("BoyDesk")
    desk.p["root"].parent = chair
    hide_coll(desk.coll, [(1, NIGHT0 - 1), (NIGHT1 + 1, FRAMES)])
    sleep = A.Boy("BoySleep", loc=(1.38, 0.22, 0.6))
    sleep.p["root"].rotation_euler = (-90 * A.D2R, 0, 0)
    sleep.pose({**A.POSES["stand"], "shoulderL": (8, -14, 0), "shoulderR": (-60, 30, 0), "elbowR": (-90, 0, 0), "head": (0, 0, 28)})
    sleep.key_all(NIGHT0)
    for f in range(NIGHT0, NIGHT1, 20):     # breathing
        sleep.pose({"spine": (2 if (f // 20) % 2 else 0, 0, 0)}, f)
    for nm in ("BoySleep_EyeL", "BoySleep_EyeR"):
        bpy.data.objects[nm].scale = (1.3, 0.55, 0.18)
    hide_coll(sleep.coll, [(NIGHT0, NIGHT1)])
    lap = A.empty("BedLaptop", loc=(0.88, 1.55, 0.51), rot=(0, 0, 25))
    lp = A.mat("laptop")
    A.box("BedLapBase", (0.25, 0.36, 0.018), lp, lap, (0, 0, 0), bevel=0.006)
    hinge = A.empty("BedLapHinge", lap, (-0.12, 0, 0.01), rot=(0, -18, 0))
    A.box("BedLapLid", (0.014, 0.36, 0.24), lp, hinge, (0, 0, 0.12), bevel=0.004)
    night_img = S.phone_chart(os.path.join(TEXD, "bed_chart.png"), S.GREEN, "+0.3%", seed=31, w=640, h=420)
    A.quad("BedLapScreen", 0.33, 0.215, A.image_mat("M_BedScreen", night_img, emit=2.0), hinge, loc=(0.0075, 0, 0.12), rot=A.FACE_POS_X)
    for ob in (lap, hinge, bpy.data.objects["BedLapBase"], bpy.data.objects["BedLapLid"], bpy.data.objects["BedLapScreen"]):
        A.key_hide(ob, [(NIGHT0, NIGHT1)])
    glow = A.area("BedGlow", (1.05, 1.6, 0.85), (1.4, 1.6, 0.6), energy=0, size=0.5, color="#9FC4FF")
    # d) celebrate +1 %
    P = A.POSES
    desk.pose(P["sit_type"]); desk.key_all(NIGHT1 + 1)
    A.key_rot(chair, NIGHT1 + 1, (0, 0, -90)); A.key_rot(chair, NIGHT1 + 12, (0, 0, -40))
    up = {"shoulderL": (-160, 26, 0), "shoulderR": (-160, -26, 0), "elbowL": (-12, 0, 0), "elbowR": (-12, 0, 0),
          "spine": (-10, 0, 0), "head": (-14, 0, 0)}
    desk.pose(up, NIGHT1 + 12)
    for i, f in enumerate(range(NIGHT1 + 18, 259, 7)):
        desk.pose({"elbowL": (-70 if i % 2 else -10, 0, 0), "elbowR": (-10 if i % 2 else -70, 0, 0), "head": (-14, 0, -10 + 20 * (i % 2))}, f)
    # e) giant red candle + fall backwards
    cnd = W.candlestick("RedCandle", (-1.3, 5.2, 40), h=6.5)
    cnd_parts = [cnd] + list(cnd.children)
    for ob in cnd_parts:
        A.key_hide(ob, [(CANDLE, FRAMES)])
    with A.interp("LINEAR"):
        for f, z in ((CANDLE, 40), (247, 30), (253, 16), (258, 0)):
            A.key_loc(cnd, f, (-1.3, 5.2, z))
    A.key_loc(cnd, 262, (-1.3, 5.2, 0.7)); A.key_loc(cnd, 267, (-1.3, 5.2, 0))
    desk.pose({"shoulderL": (-170, 40, 0), "shoulderR": (-170, -40, 0), "elbowL": (-30, 0, 0), "elbowR": (-30, 0, 0),
               "head": (-20, 0, 25)}, 260)
    A.key_rot(chair, 262, (0, 0, -40))
    A.key_rot(chair, 276, (-84, 0, -40))
    A.key_loc(chair, 262, (-1.1, 0, 0)); A.key_loc(chair, 276, (-0.75, 0.3, 0.12))
    desk.pose({"hipL": (-70, 10, 0), "hipR": (-50, -10, 0), "kneeL": (30, 0, 0), "kneeR": (60, 0, 0),
               "shoulderL": (-120, 70, 0), "shoulderR": (-120, -70, 0), "head": (20, 0, 0)}, 278)
    desk.pose({"hipL": (-80, 10, 0), "hipR": (-60, -10, 0), "kneeL": (20, 0, 0), "kneeR": (45, 0, 0)}, 290)
    for i, f in enumerate(range(294, FRAMES + 1, 6)):
        desk.pose({"kneeL": (20 + 18 * (i % 2), 0, 0), "kneeR": (45 - 18 * (i % 2), 0, 0)}, f)   # legs flailing
    dust = A.mat("dust", color="#E6DDD2")
    for i in range(7):
        d = A.sphere(f"Dust{i}", 0.8, dust, 10, 6, loc=(-1.3 + random.uniform(-2.5, 2.5), 5.2 + random.uniform(-0.5, 2.5), 0.4))
        A.key_hide(d, [(258, FRAMES)])
        A.key_prop(d, "scale", 258, (0.01,) * 3); A.key_prop(d, "scale", 268, (1.4,) * 3); A.key_prop(d, "scale", 300, (0.01,) * 3)
    # lighting day/night/day
    with A.interp("CONSTANT"):
        for f, (se, we, be, ge, gl) in ((1, (5.0, 0.45, 1.0, 0, 0.55)), (NIGHT0, (0.0, 0.07, 0.22, 14, 0.05)),
                                       (NIGHT1 + 1, (5.0, 0.45, 1.0, 0, 0.55))):
            A.key_prop(sun.data, "energy", f, se)
            bg.inputs[1].default_value = we; bg.inputs[1].keyframe_insert("default_value", frame=f)
            bd.inputs[1].default_value = be; bd.inputs[1].keyframe_insert("default_value", frame=f)
            A.key_prop(glow.data, "energy", f, ge)
            gm = bpy.data.materials["M_glass"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
            gm.default_value = gl; gm.keyframe_insert("default_value", frame=f)
    A.set_interp_all(w.node_tree, "CONSTANT")
    A.set_interp_all(bpy.data.materials["M_glass"].node_tree, "CONSTANT")
    # ------------------------------------------------------------- cameras
    bx, by = seats[4][0], seats[4][1]
    ca, ta = A.camera("Cam_School", lens=28)
    A.key_loc(ca, 1, (bx + 1.8, by - 4.4, 4.6)); A.key_loc(ta, 1, (bx, by + 0.6, 0.8))
    A.key_loc(ca, 60, (bx + 0.85, by - 1.5, 1.95)); A.key_loc(ta, 60, (bx, by + 0.15, 0.85))
    cb, tb = A.camera("Cam_Dinner", lens=30)
    A.key_loc(cb, 61, (DIN[0] + 1.6, 2.6, 2.0)); A.key_loc(tb, 61, (DIN[0], -0.6, 0.95))
    A.key_loc(cb, 120, (DIN[0] + 1.15, 1.7, 1.75)); A.key_loc(tb, 120, (DIN[0], -0.75, 1.05))
    cc, tc = A.camera("Cam_Night", lens=30)
    A.key_loc(cc, NIGHT0, (3.1, -0.4, 2.7)); A.key_loc(tc, NIGHT0, (1.2, 1.35, 0.6))
    A.key_loc(cc, NIGHT1, (2.6, 0.2, 2.2)); A.key_loc(tc, NIGHT1, (1.2, 1.45, 0.6))
    cd, td = A.camera("Cam_Plus", lens=30)
    A.key_loc(cd, NIGHT1 + 1, (0.3, -2.0, 1.5)); A.key_loc(td, NIGHT1 + 1, (-1.05, 0.0, 1.1))
    A.key_loc(cd, CANDLE - 1, (0.05, -1.75, 1.45)); A.key_loc(td, CANDLE - 1, (-1.05, 0.0, 1.15))
    ce, te = A.camera("Cam_Candle", lens=24)
    A.key_loc(ce, CANDLE, (3.2, -5.6, 3.4)); A.key_loc(te, CANDLE, (-1.6, 0.4, 2.6))
    A.key_loc(ce, 257, (3.0, -5.4, 3.3))
    random.seed(2)
    for f in range(259, 278, 2):
        a = (278 - f) / 19 * 0.12
        A.key_loc(ce, f, (3.0 + random.uniform(-a, a), -5.4 + random.uniform(-a, a), 3.3 + random.uniform(-a, a)))
    A.key_loc(ce, FRAMES, (2.4, -4.6, 2.6)); A.key_loc(te, FRAMES, (-1.2, 0.3, 1.6))
    for c_, f in ((ca, 1), (cb, 61), (cc, NIGHT0), (cd, NIGHT1 + 1), (ce, CANDLE)):
        A.cut_to(c_, f)
    s.camera = ca
    A.empty("ANCHOR_SleepHead", loc=(1.38, 1.9, 0.95))
    A.empty("ANCHOR_Laptop", loc=(-1.95, 0, 0.95))
    A.empty("ANCHOR_DeskHead", parent=desk.p["head"], loc=(0, 0, 0.45))


if __name__ == "__main__":
    run(build, FRAMES, "s6", anchors=("ANCHOR_SleepHead", "ANCHOR_Laptop", "ANCHOR_DeskHead"))
