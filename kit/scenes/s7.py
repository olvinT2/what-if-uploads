"""Scene 7 - Day 365 (rendered 14 s / 420 f, +1 s freeze in post): sunset rooftop."""
import os, math
from common import run, TEXD
import bpy
from mathutils import Vector
import larp_assets as A
import larp_world as W
import screens as S

FRAMES = 420
RZ = 30.0          # roof height


def build(s):
    w, bg, bd = A.world_gradient("#E8B9A0", 0.6, stops=(("#FFB37A", 0.0), ("#F08A7E", 0.1), ("#B07AA8", 0.28), ("#4F5A92", 0.62)))
    A.sun((0.42, -0.88, -0.2), energy=4.8, color="#FFB070", angle=2)
    W.build_city((0, 0, 0), R=3, seed=23, glow=1.4, center_tower=False, tall=1.55, skip=((0, 0), (0, 1)), cars=True)
    W.luxury_tower((0, 58, 0.25), h=70, glow=1.2)
    A.box("Park", (22, 22, 0.3), A.mat("grass", color="#8DB27F"), loc=(0, 29, 0.15))
    for i in range(9):
        W.tree(f"ParkTree{i}", (-8 + (i % 3) * 8, 21 + (i // 3) * 8, 0.3), 1.6)
    W.rooftop((0, 0, RZ))

    boy = A.Boy("Boy")
    root = boy.p["root"]
    p0, p1 = Vector((-3.0, -1.6, RZ)), Vector((-0.8, 5.4, RZ))
    d = (p1 - p0).normalized()
    head = math.degrees(math.atan2(d.x, -d.y))        # facing (sin, -cos)
    W.walk(boy, 1, 160, tuple(p0), tuple(p1), head, step=26, stride=20)
    stand = A.POSES["stand"]
    boy.pose(stand, 168)
    # phone up
    ui = S.phone_screen(os.path.join(TEXD, "phone_final.png"), [
        ("@FROG_WHALE", 26, S.MUTED, 600, 110), ("37", 150, S.TXT, 900, 230), ("FOLLOWERS", 30, S.MUTED, 700, 330),
        ("$0.82", 104, S.GOLD, 900, 500), ("WALLET BALANCE", 28, S.MUTED, 700, 590), ("-98.1%", 34, S.RED, 800, 660)])
    ph = W.phone("Phone", boy.p["wristR"], A.image_mat("M_PhoneFinal", ui, emit=1.6), loc=(0, 0.012, -0.19), rot=(0, 180, 0), coll=boy.coll, size=1.3)
    A.key_prop(ph, "scale", 170, (0.001,) * 3); A.key_prop(ph, "scale", 174, (1, 1, 1))
    A.key_prop(ph, "scale", 296, (1, 1, 1)); A.key_prop(ph, "scale", 300, (0.001,) * 3)
    look = {"shoulderR": (-50, -6, 0), "elbowR": (-92, 0, 0), "head": (14, 0, 0), "neck": (6, 0, 0)}
    boy.pose(look, 182)
    boy.pose({"head": (16, 0, 2)}, 240)
    boy.pose({"head": (12, 0, -2), "spine": (2, 0, 0)}, 286)
    # hands on hips, chin up, looking at the skyline
    hips = {**stand, "shoulderL": (14, -38, 0), "shoulderR": (14, 38, 0), "elbowL": (0, 62, 0), "elbowR": (0, -62, 0),
            "spine": (-6, 0, 0), "head": (-5, 0, 0), "neck": (0, 0, 0), "hipL": (0, -6, 0), "hipR": (0, 6, 0)}
    boy.pose({**look, "head": (10, 0, 0)}, 296)
    boy.pose(hips, 314)
    boy.pose({"spine": (-8, 0, 0), "head": (-6, 0, 6)}, 380)
    boy.pose({"spine": (-8, 0, 0), "head": (-7, 0, 4)}, 420)

    # cameras --------------------------------------------------------------
    c1, t1 = A.camera("Cam_Follow", lens=28)
    back = -d
    for f, pos in ((1, p0), (160, p1), (198, p1)):
        A.key_loc(c1, f, tuple(pos + back * 3.4 + Vector((0.9, 0, 2.0))))
        A.key_loc(t1, f, tuple(pos + d * 6 + Vector((0, 0, 1.2))))
    c2 = bpy.data.objects.new("Cam_Phone", bpy.data.cameras.new("Cam_Phone")); s.collection.objects.link(c2)
    c2.data.lens, c2.data.sensor_fit, c2.data.sensor_height = 45, "VERTICAL", 36
    c2.parent = root
    tgt2 = A.empty("Cam_Phone_Target", ph, (0, 0, 0))
    con = c2.constraints.new("TRACK_TO"); con.target = tgt2; con.track_axis = "TRACK_NEGATIVE_Z"; con.up_axis = "UP_Y"
    A.key_loc(c2, 199, (-0.38, 0.5, 1.6)); A.key_loc(c2, 292, (-0.26, 0.3, 1.5))
    c3, t3 = A.camera("Cam_Orbit", lens=30)
    centre = p1 + Vector((0, 0, 1.25))
    base = math.atan2(d.y, d.x)
    for f, ang, r, z in ((293, 75, 2.5, 1.55), (340, 105, 2.5, 1.45), (380, 140, 2.6, 1.3), (420, 166, 2.8, 1.15)):
        a = base + math.radians(ang)
        A.key_loc(c3, f, tuple(p1 + Vector((math.cos(a) * r, math.sin(a) * r, z))))
        A.key_loc(t3, f, tuple(centre + Vector((0, 0, 0.25)) + d * (0.0 if f < 340 else 0.5 if f < 400 else 1.4)))
    A.cut_to(c1, 1); A.cut_to(c2, 199); A.cut_to(c3, 293)
    s.camera = c1
    A.empty("ANCHOR_Phone", ph, (0, 0, 0))
    A.empty("ANCHOR_Head", parent=boy.p["head"], loc=(0, 0, 0.45))


if __name__ == "__main__":
    run(build, FRAMES, "s7", anchors=("ANCHOR_Phone", "ANCHOR_Head"))
