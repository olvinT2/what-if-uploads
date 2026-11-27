"""Scene 2 - The First Trade (11 s / 330 f)."""
import os
from common import run, TEXD
import bpy
import larp_assets as A
import textures as T
import screens as S

FRAMES = 330


def build(s):
    A.world("#C9D8E6", 0.45, backdrop="#7F97AE", backdrop_strength=1.0)
    A.sun((-0.62, 0.42, -0.66), energy=5.0, angle=3)
    A.area("WindowGlow", (-0.5, 1.9, 1.6), (-0.6, 0.5, 0.6), energy=40, size=1.4, color="#FFE2BF")
    seq = S.s2_laptop_sequence(os.path.join(TEXD, "s2_laptop"), FRAMES)
    A.build_bedroom(screen_img=seq, poster_imgs=[(T.poster_moon(), 420, 600, 0.95), (T.poster_chart(), 420, 320, -0.55)])
    A.set_mat("LaptopScreen", A.seq_mat("M_S2Laptop", seq, FRAMES, emit=1.7))
    chair = bpy.data.objects["Chair"]
    boy = A.Boy("Boy", loc=(-1.1, 0, 0), rot_z=-90)
    root = boy.p["root"]
    P = A.POSES

    boy.pose(P["sit_type"]); boy.key_all(1)
    for f in range(1, 100, 4):
        up = (f // 4) % 2
        boy.pose({"elbowL": (-62 - 5 * up, 0, 0), "elbowR": (-62 - 5 * (1 - up), 0, 0),
                  "wristL": (10 + 8 * up, 0, 0), "wristR": (10 + 8 * (1 - up), 0, 0)}, f)
    boy.pose(P["sit_type"], 100)
    boy.pose({"wristR": (30, 0, 0), "elbowR": (-56, 0, 0), "head": (14, 0, 0)}, 106)   # click BUY
    boy.pose({"wristR": (8, 0, 0), "elbowR": (-62, 0, 0)}, 112)
    boy.pose({"spine": (9, 0, 0), "head": (10, 0, 0)}, 150)
    boy.pose({"spine": (17, 0, 0), "head": (16, 0, 0), "neck": (8, 0, 0)}, 196)        # leaning in, balance pumping
    A.key_loc(root, 200, (-1.1, 0, 0)); A.key_rot(root, 200, (0, 0, -90))
    boy.key_all(200)
    # stand up + turn to camera
    A.key_rot(root, 212, (0, 0, 15)); A.key_loc(root, 212, (-1.0, -0.05, 0))
    boy.pose({**P["stand"], "shoulderL": (-60, -10, 0), "shoulderR": (-60, 10, 0), "spine": (-4, 0, 0)}, 212)
    # crouch
    boy.pose({"hips": ("loc", (0, 0, 0.72)), "hipL": (-45, 0, 0), "hipR": (-45, 0, 0), "kneeL": (75, 0, 0), "kneeR": (75, 0, 0),
              "ankleL": (-30, 0, 0), "ankleR": (-30, 0, 0), "spine": (18, 0, 0),
              "shoulderL": (35, -10, 0), "shoulderR": (35, 10, 0), "elbowL": (-20, 0, 0), "elbowR": (-20, 0, 0)}, 219)
    A.key_loc(root, 219, (-1.0, -0.05, 0))
    # jump
    A.key_loc(root, 228, (-0.95, -0.12, 0.45))
    boy.pose({"hips": ("loc", (0, 0, 0.86)), "hipL": (-35, 0, 0), "hipR": (-10, 0, 0), "kneeL": (60, 0, 0), "kneeR": (30, 0, 0),
              "ankleL": (10, 0, 0), "ankleR": (10, 0, 0), "spine": (-8, 0, 0), "head": (-12, 0, 0),
              "shoulderL": (-166, 24, 0), "shoulderR": (-166, -24, 0), "elbowL": (-5, 0, 0), "elbowR": (-5, 0, 0)}, 228)
    A.key_loc(root, 237, (-0.92, -0.15, 0))
    boy.pose({"hips": ("loc", (0, 0, 0.76)), "hipL": (-30, 0, 0), "hipR": (-30, 0, 0), "kneeL": (50, 0, 0), "kneeR": (50, 0, 0),
              "ankleL": (-20, 0, 0), "ankleR": (-20, 0, 0), "spine": (6, 0, 0)}, 237)
    boy.pose({**P["stand"], "shoulderL": (-158, 28, 0), "shoulderR": (-158, -28, 0), "elbowL": (-10, 0, 0), "elbowR": (-10, 0, 0),
              "head": (-10, 0, 0), "spine": (-6, 0, 0)}, 245)
    # fist pumps
    for i, f in enumerate(range(253, 318, 8)):
        b = i % 2
        boy.pose({"elbowL": (-75 if b else -10, 0, 0), "elbowR": (-10 if b else -75, 0, 0),
                  "hips": ("loc", (0, 0, 0.84 if b else 0.86)), "head": (-12 + 6 * b, 0, -8 + 16 * b)}, f)
    # chair rolls away
    A.key_loc(chair, 200, (-1.1, 0, 0)); A.key_rot(chair, 200, (0, 0, -90))
    A.key_loc(chair, 224, (-0.25, 0.35, 0)); A.key_rot(chair, 224, (0, 0, -20))
    A.key_loc(chair, 300, (0.1, 0.55, 0)); A.key_rot(chair, 300, (0, 0, 30))

    c1, t1 = A.camera("Cam_OTS", lens=32)
    A.key_loc(c1, 1, (-0.5, 0.78, 1.58)); A.key_loc(t1, 1, (-1.95, -0.05, 0.86))
    A.key_loc(c1, 200, (-1.12, 0.52, 1.3)); A.key_loc(t1, 200, (-1.95, -0.02, 0.87))
    c2, t2 = A.camera("Cam_Wide", lens=30)
    A.key_loc(c2, 201, (0.55, -2.6, 1.7)); A.key_loc(t2, 201, (-1.05, 0.0, 1.05))
    A.key_loc(c2, 330, (0.2, -2.15, 1.45)); A.key_loc(t2, 330, (-1.0, -0.1, 1.15))
    A.cut_to(c1, 1); A.cut_to(c2, 201)
    s.camera = c1
    A.empty("ANCHOR_Laptop", loc=(-1.95, 0, 0.92))
    A.empty("ANCHOR_Head", parent=boy.p["head"], loc=(0, 0, 0.45))


if __name__ == "__main__":
    run(build, FRAMES, "s2", anchors=("ANCHOR_Laptop", "ANCHOR_Head"))
