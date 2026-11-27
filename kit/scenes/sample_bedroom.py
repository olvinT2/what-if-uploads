"""5-second style sample: the boy at his cheap desk, Day 0.
usage: python3 scenes/sample_bedroom.py [--stills 1,60,120] [--anim] [--pct 50]
"""
import sys, os, argparse
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "lib"))
import bpy
import larp_assets as A
import textures as T

ap = argparse.ArgumentParser()
ap.add_argument("--stills", default="")
ap.add_argument("--anim", action="store_true")
ap.add_argument("--pct", type=int, default=50)
ap.add_argument("--samples", type=int, default=16)
args = ap.parse_args()

A.clear_scene()
scn = bpy.context.scene
A.setup_render(scn, samples=args.samples, pct=args.pct)
scn.frame_start, scn.frame_end = 1, 150

A.world("#C9D8E6", 0.45, backdrop="#7F97AE", backdrop_strength=1.0)
A.sun((-0.62, 0.42, -0.66), energy=5.0, angle=3)
A.area("WindowGlow", (-0.5, 1.9, 1.6), (-0.6, 0.5, 0.6), energy=40, size=1.4, color="#FFE2BF")

screen = T.wallet_screen("$43.00", "+0.00%  today")
A.build_bedroom(screen_img=screen,
                poster_imgs=[(T.poster_moon(), 420, 600, 0.95), (T.poster_chart(), 420, 320, -0.55)])

chair = bpy.data.objects["Chair"]
boy = A.Boy("Boy", loc=(-1.1, 0.0, 0.0), rot_z=-90)
boy.p["root"].parent = chair          # boy rides the swivel chair
boy.p["root"].location = (0, 0.0, 0)
boy.p["root"].rotation_euler = (0, 0, 0)

# ---------------------------------------------------------------- animate ----
P = A.POSES
boy.pose(P["sit_type"]); boy.key_all(1)
# typing: alternate forearms + tiny head bob, frames 1-84
for f in range(1, 86, 4):
    up = (f // 4) % 2
    boy.pose({"elbowL": (-62 - (5 if up else 0), 0, 0), "elbowR": (-62 - (0 if up else 5), 0, 0),
              "wristL": (10 + (8 if up else 0), 0, 0), "wristR": (10 + (0 if up else 8), 0, 0),
              "head": (10 + (1.5 if (f // 12) % 2 else 0), 0, 0)}, f)
boy.pose(P["sit_type"], 86)
# beat: pause, look at screen closer (frame 86-94)
boy.pose({"spine": (14, 0, 0), "head": (14, 0, 4)}, 94)
# lean back, hands behind head, swivel toward camera (98-114)
boy.pose(P["sit_lean_back"], 114)
A.key_rot(chair, 1, (0, 0, -90)); A.key_rot(chair, 96, (0, 0, -90)); A.key_rot(chair, 118, (0, 0, -62))
# settle + smug breathing
boy.pose({"spine": (-12, 0, 0), "head": (6, 0, -10)}, 132)
boy.pose({"spine": (-14, 0, 0), "head": (8, 0, -8)}, 150)

# camera: wide elevated dollhouse view -> slow push-in to 3/4 front
cam, tgt = A.camera("Cam", lens=30)
A.key_loc(cam, 1, (2.7, -4.9, 3.3));    A.key_loc(tgt, 1, (-0.6, 0.35, 1.15))
A.key_loc(cam, 150, (0.45, -2.75, 1.9)); A.key_loc(tgt, 150, (-1.3, 0.1, 1.0))

os.makedirs(os.path.join(ROOT, "blend"), exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, "blend", "sample_bedroom.blend"))

out = os.path.join(ROOT, "renders", "sample")
os.makedirs(out, exist_ok=True)
if args.stills:
    for f in [int(x) for x in args.stills.split(",")]:
        scn.frame_set(f)
        scn.render.filepath = os.path.join(out, f"still_{f:04d}.png")
        bpy.ops.render.render(write_still=True)
if args.anim:
    scn.render.filepath = os.path.join(out, "f_")
    bpy.ops.render.render(animation=True)
