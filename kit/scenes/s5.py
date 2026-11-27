"""Scene 5 - Month Six (13 s / 390 f): imaginary empire fly-through -> instant noodles, $2.74."""
import os, random
from common import run, TEXD
import bpy
import larp_assets as A
import larp_world as W
import textures as T
import screens as S

FRAMES = 390
OFF, BED = (500, 0, 0), (1000, 0, 0)
CUT = 251


def build(s):
    w, bg, bd = A.world_gradient("#B9A9C9", 0.9, stops=(("#F7B98C", 0.0), ("#D58FB0", 0.18), ("#5A5F99", 0.55)), backdrop_strength=1.0)
    sun = A.sun((-0.75, 0.4, -0.45), energy=4.0, color="#FFB894", angle=3)
    # ------------------------------------------------------------- fantasy city
    W.build_city((0, 0, 0), R=3, seed=17, glow=2.2, center_tower=True, tall=1.45, cars=False)
    W.luxury_tower((0, 0, 0.25), h=62, glow=1.5)
    for i, (x, col) in enumerate(((-7, "#E9B949"), (-1.5, "#D94B3F"), (4, "#22252B"))):
        W.car(f"Lambo{i}", (x, -14.5 - (i % 2) * 1.6, 0), 90, col, sporty=True)
    # ------------------------------------------------------------- trading floor
    mons = []
    for i in range(3):
        p = S.trading_monitor_sequence(os.path.join(TEXD, f"mon5_seq{i}"), FRAMES, seed=i + 7, kind="candles" if i != 1 else "line",
                                       title=["SOL/USD", "$FROGCEO", "EMPIRE"][i])
        mons.append(A.seq_mat(f"M_Mon5Seq{i}", p, FRAMES, emit=1.6))
    W.lux_apartment(OFF, screen_mats=mons)
    bpy.data.objects["Lux_Chair"].location.x += 2.2
    for side in (-1, 1):
        for r in range(3):
            x, y = OFF[0] + side * 3.6, OFF[1] - 1.8 + r * 1.6
            A.box(f"TDesk{side}{r}", (2.2, 0.8, 0.06), A.mat("lux_desk", rough=0.3, spec=0.6, color="#1F2329"), loc=(x, y, 0.76), bevel=0.01)
            A.box(f"TDeskLeg{side}{r}", (2.0, 0.6, 0.72), A.mat("lux_desk", rough=0.3, spec=0.6, color="#1F2329"), loc=(x, y + 0.05, 0.37))
            for k in (-1, 0, 1):
                W.monitor(f"TMon{side}{r}{k}", (x + k * 0.68, y + 0.28, 0.92), 0, 0.6, 0.36, mons[(r + k) % 3])
    A.area("OfficeKey", (OFF[0] + 1.0, OFF[1] - 3.2, 3.0), (OFF[0], OFF[1] - 0.2, 1.3), energy=500, size=2.5, color="#FFE6CC")
    rich = A.Boy("BoyRich", loc=(OFF[0], OFF[1] - 0.25, 0), sunglasses=True, chain=True)
    crossed = dict(A.POSES["stand"])
    crossed.update({"shoulderL": (-28, 20, 0), "shoulderR": (-28, -20, 0), "elbowL": (-100, 0, -55), "elbowR": (-100, 0, 55),
                    "spine": (-4, 0, 0), "head": (-8, 0, 0)})
    rich.pose(crossed); rich.key_all(171)
    rich.pose({"head": (-10, 0, 8)}, 210); rich.pose({"head": (-8, 0, -4)}, 250)
    # ------------------------------------------------------------- reality: night bedroom
    wal = S.wallet(os.path.join(TEXD, "wallet_274.png"), "$2.74", "-97.0%  from peak", col=S.RED, trend=-0.035, seed=8)
    bed = A.build_bedroom(screen_img=wal, poster_imgs=[(T.poster_moon(), 420, 600, 0.95), (T.poster_chart(), 420, 320, -0.55)])
    boy = A.Boy("Boy")
    chair = bpy.data.objects["Chair"]
    boy.p["root"].parent = chair
    W.noodle_cup("Noodles", (-1.66, -0.12, 0.75))
    A.move_collection(bed, BED)
    bpy.data.objects["Noodles"].location.x += BED[0]
    eat = dict(A.POSES["sit_type"])
    eat.update({"spine": (16, 0, 0), "head": (12, 0, 0), "shoulderL": (-30, 12, 0), "elbowL": (-75, 0, 0)})
    fork = A.cyl("Fork", 0.006, 0.18, A.mat("fork", color="#D8DCE2"), 6, parent=boy.p["wristR"], loc=(0, -0.03, -0.1), rot=(70, 0, 0))
    A.capsule("NoodleBite", 0.012, 0.07, A.mat("noodle", color="#F0D59A"), fork, loc=(0, 0, -0.08))
    boy.pose(eat); boy.key_all(CUT)
    for i, f in enumerate(range(CUT, FRAMES + 1, 34)):
        boy.pose({"shoulderR": (-42, -18, 0), "elbowR": (-58, 0, 0), "head": (14, 0, 0)}, f)          # dip into cup
        boy.pose({"shoulderR": (-38, -30, 0), "elbowR": (-128, 0, 0), "head": (6, 0, 0)}, f + 14)     # to mouth
        boy.pose({"shoulderR": (-38, -30, 0), "elbowR": (-124, 0, 0), "head": (8, 0, 0)}, f + 22)
    A.key_rot(chair, CUT, (0, 0, -90))
    # night lighting switch at the cut
    lamp = bpy.data.lights.new("DeskLampLight", "POINT"); lamp.energy = 0; lamp.color = A.hex2lin("#FFC98A"); lamp.shadow_soft_size = 0.04
    lo = bpy.data.objects.new("DeskLampLight", lamp); bpy.context.scene.collection.objects.link(lo)
    lo.location = (BED[0] - 1.98, 0.45, 1.0)
    glow = A.area("LaptopGlow", (BED[0] - 1.75, 0.0, 0.95), (BED[0] - 1.2, 0, 1.2), energy=0, size=0.4, color="#9FC4FF")
    with A.interp("CONSTANT"):
        for f, (se, we, be, le, ge, gl) in ((1, (4.0, 0.9, 1.0, 0, 0, 0.55)), (CUT, (0.0, 0.14, 0.3, 40, 10, 0.06))):
            A.key_prop(sun.data, "energy", f, se)
            bg.inputs[1].default_value = we; bg.inputs[1].keyframe_insert("default_value", frame=f)
            bd.inputs[1].default_value = be; bd.inputs[1].keyframe_insert("default_value", frame=f)
            A.key_prop(lamp, "energy", f, le)
            A.key_prop(glow.data, "energy", f, ge)
            gm = bpy.data.materials["M_glass"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
            gm.default_value = gl; gm.keyframe_insert("default_value", frame=f)
    A.set_interp_all(w.node_tree, "CONSTANT")
    A.set_interp_all(bpy.data.materials["M_glass"].node_tree, "CONSTANT")
    # ------------------------------------------------------------- cameras
    c1, t1 = A.camera("Cam_Fly", lens=28)
    c1.data.clip_end = 3000
    A.key_loc(c1, 1, (-16.5, -15.6, 1.2)); A.key_loc(t1, 1, (-2, -14.8, 0.8))
    A.key_loc(c1, 70, (-14.5, -14.8, 12)); A.key_loc(t1, 70, (0, 0, 28))
    A.key_loc(c1, 170, (-15.5, -16.5, 79)); A.key_loc(t1, 170, (-1, -1, 70.5))
    c2, t2 = A.camera("Cam_Office", lens=30)
    A.key_loc(c2, 171, (OFF[0] + 0.15, OFF[1] - 1.5, 1.55)); A.key_loc(t2, 171, (OFF[0], OFF[1] - 0.25, 1.5))
    A.key_loc(c2, 250, (OFF[0] + 1.2, OFF[1] - 5.6, 2.6)); A.key_loc(t2, 250, (OFF[0], OFF[1] + 0.3, 1.35))
    c3, t3 = A.camera("Cam_Noodles", lens=30)
    A.key_loc(c3, CUT, (BED[0] - 0.2, -2.25, 1.55)); A.key_loc(t3, CUT, (BED[0] - 1.4, 0.0, 1.0))
    A.key_loc(c3, FRAMES, (BED[0] - 0.8, -1.45, 1.3)); A.key_loc(t3, FRAMES, (BED[0] - 1.45, 0.0, 1.02))
    A.cut_to(c1, 1); A.cut_to(c2, 171); A.cut_to(c3, CUT)
    s.camera = c1
    A.empty("ANCHOR_Cars", loc=(-1.5, -15, 1.0))
    A.empty("ANCHOR_Penthouse", loc=(-1, -1, 71))
    A.empty("ANCHOR_Laptop", loc=(BED[0] - 1.95, 0, 0.95))
    A.empty("ANCHOR_Head", parent=boy.p["head"], loc=(0, 0, 0.45))


if __name__ == "__main__":
    run(build, FRAMES, "s5", anchors=("ANCHOR_Cars", "ANCHOR_Penthouse", "ANCHOR_Laptop", "ANCHOR_Head"))
