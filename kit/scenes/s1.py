"""Scene 1 - Day Zero (8 s / 240 f): skyline -> the dream penthouse -> the real bedroom."""
import os, random, math
from common import run, TEXD, ROOT
import bpy
import larp_assets as A
import larp_world as W
import textures as T
import screens as S

FRAMES = 240
CITY, LUX, BED = (0, 0, 0), (500, 0, 0), (1000, 0, 0)


def build(s):
    A.world("#C9D8E6", 0.5, backdrop="#8FA6BD", backdrop_strength=1.0)
    A.sun((-0.55, 0.62, -0.56), energy=4.6, color="#FFE9CF", angle=3)

    # --- city + tower -------------------------------------------------------
    W.build_city(CITY, R=3, seed=11, center_tower=True, tall=1.15)
    W.luxury_tower((0, 0, 0.25), h=62)

    # --- dream penthouse ----------------------------------------------------
    mons = []
    for i in range(3):
        p = S.trading_monitor_sequence(os.path.join(TEXD, f"mon_seq{i}"), 240, seed=i + 1,
                                       kind="candles" if i != 1 else "line", title=["SOL/USD", "$FROGCEO", "PORTFOLIO"][i])
        mons.append(A.seq_mat(f"M_MonSeq{i}", p, 240, emit=1.6))
    W.lux_apartment(LUX, screen_mats=mons)
    random.seed(4)
    for i in range(10):   # skyline outside the window
        h = random.uniform(15, 45)
        W.building(f"LuxView{i}", (LUX[0] - 30 + i * 7, LUX[1] + 30 + random.uniform(0, 25), -10), (5, 5, h),
                   random.choice(W.BUILDING_COLS), roof=False)
    rich = A.Boy("BoyLux", loc=(LUX[0], LUX[1] - 0.35, 0.11), rot_z=180, sunglasses=True, chain=True)
    rich.pose(A.POSES["sit_lean_back"]); rich.key_all(1)
    rich.pose({"head": (2, 0, 8)}, 110); rich.pose({"head": (2, 0, -6)}, 150)
    # floating cash bills
    cash = A.mat("cash", color="#8FC48A")
    for i in range(14):
        b = A.box(f"Bill{i}", (0.17, 0.08, 0.004), cash, loc=(0, 0, 0))
        a0 = i / 14 * 6.283
        r = random.uniform(1.0, 2.2)
        for f, da in ((70, 0), (160, 0.8)):
            A.key_loc(b, f, (LUX[0] + math.cos(a0 + da) * r, LUX[1] - 0.2 + math.sin(a0 + da) * r * 0.7,
                             0.8 + (i % 5) * 0.35 + da * 0.3))
            A.key_rot(b, f, (random.uniform(-40, 40) + da * 90, random.uniform(-40, 40), a0 * 57 + da * 120))

    # --- the real bedroom ---------------------------------------------------
    scr = S.wallet(os.path.join(TEXD, "wallet_43.png"), "$43.00", "+0.00%  today", col=S.MUTED, seed=2)
    bed = A.build_bedroom(screen_img=scr, poster_imgs=[(T.poster_moon(), 420, 600, 0.95), (T.poster_chart(), 420, 320, -0.55)])
    boy = A.Boy("Boy", loc=(0, 0, 0))
    chair = bpy.data.objects["Chair"]
    boy.p["root"].parent = chair
    A.move_collection(bed, BED)
    boy.pose(A.POSES["sit_type"]); boy.key_all(150)
    for f in range(151, 241, 4):
        up = (f // 4) % 2
        boy.pose({"elbowL": (-62 - 5 * up, 0, 0), "elbowR": (-62 - 5 * (1 - up), 0, 0),
                  "wristL": (10 + 8 * up, 0, 0), "wristR": (10 + 8 * (1 - up), 0, 0)}, f)
    boy.pose({"head": (14, 0, 0), "spine": (12, 0, 0)}, 200)
    boy.pose({"head": (6, 0, -18), "spine": (6, 0, 0)}, 222)   # glances at camera
    A.key_rot(chair, 222, (0, 0, -90)); A.key_rot(chair, 236, (0, 0, -78))

    # --- cameras --------------------------------------------------------------
    c1, t1 = A.camera("Cam_City", lens=28)
    c1.data.clip_end = 2000
    A.key_loc(c1, 1, (-95, -150, 48)); A.key_loc(t1, 1, (0, 0, 42))
    A.key_loc(c1, 80, (-26, -42, 70)); A.key_loc(t1, 80, (-1, -1, 69))
    c2, t2 = A.camera("Cam_Lux", lens=26)
    A.key_loc(c2, 81, (LUX[0] + 3.2, LUX[1] - 2.9, 2.0)); A.key_loc(t2, 81, (LUX[0] - 0.2, LUX[1] + 0.2, 1.2))
    A.key_loc(c2, 150, (LUX[0] + 3.3, LUX[1] + 0.1, 2.0)); A.key_loc(t2, 150, (LUX[0] - 0.2, LUX[1] - 0.3, 1.05))
    c3, t3 = A.camera("Cam_Bed", lens=30)
    A.key_loc(c3, 151, (BED[0] + 2.4, -4.6, 3.1)); A.key_loc(t3, 151, (BED[0] - 0.7, 0.3, 1.05))
    A.key_loc(c3, 240, (BED[0] + 0.5, -2.8, 1.85)); A.key_loc(t3, 240, (BED[0] - 1.25, 0.1, 1.0))
    A.cut_to(c1, 1); A.cut_to(c2, 81); A.cut_to(c3, 151)
    s.camera = c1
    A.empty("ANCHOR_Penthouse", loc=(-1, -1, 70.5))
    A.empty("ANCHOR_Laptop", loc=(BED[0] - 1.9, 0, 0.92))
    A.empty("ANCHOR_Rich", loc=(LUX[0], LUX[1] - 0.3, 1.5))


if __name__ == "__main__":
    run(build, FRAMES, "s1", anchors=("ANCHOR_Penthouse", "ANCHOR_Laptop", "ANCHOR_Rich"))
