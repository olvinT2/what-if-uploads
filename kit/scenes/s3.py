"""Scene 3 - Month One (12 s / 360 f): calendar flip -> sunglasses influencer -> real $19."""
import os, random, math
from common import run, TEXD
import bpy
import larp_assets as A
import larp_world as W
import textures as T
import screens as S

FRAMES = 360
CAL = (300, 0, 0)


def pop(ob, f, s=1.0):
    A.key_prop(ob, "scale", f - 1, (0.001, 0.001, 0.001))
    A.key_prop(ob, "scale", f + 5, (1.15 * s,) * 3)
    A.key_prop(ob, "scale", f + 9, (s,) * 3)


def build(s):
    A.world("#C9D8E6", 0.45, backdrop="#7F97AE", backdrop_strength=1.0)
    A.sun((-0.62, 0.42, -0.66), energy=5.0, angle=3)
    A.area("WindowGlow", (-0.5, 1.9, 1.6), (-0.6, 0.5, 0.6), energy=40, size=1.4, color="#FFE2BF")

    # ---- calendar set ----------------------------------------------------------
    A.box("Cal_Desk", (2.4, 1.4, 0.06), A.mat("desk"), loc=(CAL[0], 0.2, 0.7), bevel=0.01)
    A.box("Cal_Wall", (6, 0.1, 4), A.mat("wall_back"), loc=(CAL[0], 1.2, 1.5))
    A.box("Cal_Stand", (0.5, 0.12, 0.06), A.mat("desk_leg"), loc=(CAL[0], 0.05, 0.76), bevel=0.01)
    A.box("Cal_Back", (0.44, 0.03, 0.52), A.mat("bed_frame"), loc=(CAL[0], 0.02, 1.0), bevel=0.01)
    A.cyl("Cal_Ring", 0.012, 0.42, A.mat("desk_leg"), 8, loc=(CAL[0], -0.03, 1.25), rot=(0, 90, 0))
    pages = [("DAY", "1", "OF 365"), ("DAY", "4", "OF 365"), ("DAY", "9", "OF 365"), ("DAY", "15", "OF 365"),
             ("DAY", "22", "OF 365"), ("DAY", "27", "OF 365"), ("MONTH 1", "30", "DAYS IN")]
    N = len(pages)
    random.seed(5)
    for i, (top, big, sub) in enumerate(pages):
        img = S.calendar_page(os.path.join(TEXD, f"cal_{i}.png"), top, big, sub)
        hinge = A.empty(f"Cal_Hinge{i}", loc=(CAL[0], -0.004 * (N - i) - 0.02, 1.23))
        A.box(f"Cal_PageBack{i}", (0.4, 0.002, 0.46), A.mat("paper", color="#F7F5F0"), hinge, (0, 0.0015, -0.23))
        A.quad(f"Cal_Page{i}", 0.4, 0.46, A.image_mat(f"M_Cal{i}", img, emit=0.15), hinge, loc=(0, 0, -0.23), rot=A.FACE_NEG_Y)
        if i < N - 1:
            f0 = 6 + i * 8
            A.key_rot(hinge, f0, (0, 0, 0)); A.key_loc(hinge, f0, tuple(hinge.location))
            A.key_rot(hinge, f0 + 6, (-150, 0, random.uniform(-20, 20)))
            A.key_rot(hinge, f0 + 20, (-260, random.uniform(-60, 60), random.uniform(-120, 120)))
            A.key_loc(hinge, f0 + 20, (CAL[0] + random.uniform(-1.2, 1.2), -1.4, 1.9 + random.uniform(0, 0.8)))
    c0, t0 = A.camera("Cam_Cal", lens=38)
    A.key_loc(c0, 1, (CAL[0] + 0.25, -1.75, 1.25)); A.key_loc(t0, 1, (CAL[0], 0, 1.0))
    A.key_loc(c0, 75, (CAL[0] - 0.05, -1.25, 1.08)); A.key_loc(t0, 75, (CAL[0], 0, 1.0))

    # ---- bedroom, month one ------------------------------------------------------
    real = S.wallet(os.path.join(TEXD, "wallet_19.png"), "$19.00", "-55.8%  this month", col=S.RED, trend=-0.02, seed=4)
    A.build_bedroom(screen_img=real, poster_imgs=[(T.poster_moon(), 420, 600, 0.95), (T.poster_chart(), 420, 320, -0.55)])
    chair = bpy.data.objects["Chair"]
    bx, by = -0.55, -0.25
    chair.location = (bx, by, 0)
    chair.rotation_euler = (0, 0, 0)
    boy = A.Boy("Boy", sunglasses=True)
    boy.p["root"].parent = chair
    sit = dict(A.POSES["sit_type"])
    sit.update({"spine": (-4, 0, 0), "neck": (0, 0, 0), "head": (8, 0, 0),
                "shoulderR": (-48, -6, 0), "elbowR": (-82, 0, 0), "wristR": (0, 0, 0),
                "shoulderL": (-25, 8, 0), "elbowL": (-55, 0, 0),
                "hipL": (-86, 10, 0), "hipR": (-80, -4, 0), "kneeL": (80, 0, 0), "kneeR": (95, 0, 0)})
    boy.pose(sit); boy.key_all(76)
    for f in range(80, 250, 6):
        boy.pose({"elbowR": (-82 + (5 if (f // 6) % 2 else 0), 0, 0)}, f)
    boy.pose({"head": (2, 0, 10), "spine": (-8, 0, 0)}, 180)    # smug head tilt
    boy.pose({"head": (6, 0, -6)}, 240)
    A.key_rot(chair, 76, (0, 0, 0)); A.key_rot(chair, 200, (0, 0, 12)); A.key_rot(chair, 300, (0, 0, -6))
    ph = W.phone("Phone", boy.p["wristR"], None, loc=(0, 0.01, -0.1), rot=(0, 0, 0), coll=boy.coll)
    A.box("Phone_Glow", (0.062, 0.004, 0.13), A.mat("phone_glow", color="#9FD8FF", emit=2.0), ph, (0, -0.007, 0))

    # floating social panels
    posts = [S.social_post(os.path.join(TEXD, "post1.png"), "FROG_WHALE", "Another easy day at the office", "+$184,200", 3),
             S.social_post(os.path.join(TEXD, "post2.png"), "FROG_WHALE", "Passive income hits different", "+$92,450", 1),
             S.social_post(os.path.join(TEXD, "post3.png"), "FROG_WHALE", "Called it. Again.", "+1,240%", 2, col=S.GOLD),
             S.profile_card(os.path.join(TEXD, "profile12.png"), "12")]
    spots = [(-0.95, 0.35, 1.55, 18, 100, (0.48, 0.56)), (0.95, 0.3, 1.7, -18, 128, (0.48, 0.56)),
             (-0.55, 0.55, 2.25, 8, 156, (0.48, 0.56)), (0.62, 0.5, 2.3, -10, 184, (0.6, 0.375))]
    card = A.mat("card_back", color="#FFFFFF", emit=0.4)
    for i, (img, (dx, dy, z, rz, f, (w, h))) in enumerate(zip(posts, spots)):
        e = A.empty(f"Panel{i}", loc=(bx + dx, by + dy, z), rot=(0, 0, rz))
        A.box(f"PanelBack{i}", (w + 0.05, 0.02, h + 0.05), card, e, (0, 0.012, 0), bevel=0.02)
        A.quad(f"PanelFace{i}", w, h, A.image_mat(f"M_Post{i}", img, emit=0.9), e, loc=(0, -0.003, 0), rot=A.FACE_NEG_Y)
        pop(e, f)
        for k, ff in enumerate(range(f + 10, FRAMES + 1, 40)):
            A.key_loc(e, ff, (bx + dx, by + dy, z + (0.04 if k % 2 else -0.03)))
    # tiny 3D hearts that pop up
    heart = A.mat("heart", color="#F06A7E", emit=0.6)
    for i in range(3):
        hh = A.sphere(f"Heart{i}", 0.06, heart, 10, 8, loc=(bx - 0.4 + i * 0.35, by - 0.2, 1.9), scale=(1, 0.5, 1))
        pop(hh, 130 + i * 20, 1.0)
        A.key_loc(hh, 130 + i * 20, (bx - 0.4 + i * 0.35, by - 0.2, 1.75)); A.key_loc(hh, 175 + i * 20, (bx - 0.4 + i * 0.35, by - 0.2, 2.4))
        A.key_prop(hh, "scale", 175 + i * 20, (0.001,) * 3)

    c1, t1 = A.camera("Cam_Orbit", lens=30)
    A.key_loc(c1, 76, (bx + 2.0, by - 2.7, 1.75)); A.key_loc(t1, 76, (bx, by, 1.45))
    A.key_loc(c1, 160, (bx + 0.2, by - 3.1, 1.6)); A.key_loc(t1, 160, (bx, by, 1.5))
    A.key_loc(c1, 255, (bx - 1.6, by - 2.6, 1.7)); A.key_loc(t1, 255, (bx, by, 1.5))
    c2, t2 = A.camera("Cam_Real", lens=32)
    A.key_loc(c2, 256, (-0.7, -0.75, 1.25)); A.key_loc(t2, 256, (-1.95, 0.0, 0.86))
    A.key_loc(c2, 360, (-1.32, -0.3, 1.02)); A.key_loc(t2, 360, (-1.95, 0.0, 0.87))
    A.cut_to(c0, 1); A.cut_to(c1, 76); A.cut_to(c2, 256)
    s.camera = c0
    A.empty("ANCHOR_Laptop", loc=(-1.95, 0, 0.95))
    A.empty("ANCHOR_Head", parent=boy.p["head"], loc=(0, 0, 0.45))


if __name__ == "__main__":
    run(build, FRAMES, "s3", anchors=("ANCHOR_Laptop", "ANCHOR_Head"))
