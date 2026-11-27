"""Scene 4 - Month Three (12 s / 360 f): street walk, 'can I borrow $5?', freeze, zoom."""
import random
from common import run
import bpy
import larp_assets as A
import larp_world as W

FRAMES = 360


def street():
    c = A._coll("Street")
    random.seed(21)
    side = A.mat("sidewalk", color="#D3CEC6")
    A.box("St_Ground", (200, 200, 0.2), A.mat("asphalt", color="#6B7079"), loc=(0, 0, -0.1), coll=c)
    A.box("St_Sidewalk", (140, 5.2, 0.15), side, loc=(0, 0.4, 0.075), coll=c)
    A.box("St_Curb", (140, 0.25, 0.17), A.mat("curb", color="#BDB7AE"), loc=(0, -2.2, 0.085), coll=c)
    A.box("St_Sidewalk2", (140, 4, 0.15), side, loc=(0, -11.5, 0.075), coll=c)
    for k in range(-30, 31):
        A.box(f"St_Dash{k}", (2.0, 0.14, 0.02), A.mat("road_line", color="#EEE8D8"), loc=(k * 4, -5.6, 0.01), coll=c)
        A.box(f"St_Tile{k}", (0.03, 5.2, 0.005), A.mat("tile_line", color="#C4BEB5"), loc=(k * 2.2, 0.4, 0.152), coll=c)
    x = -46.0
    i = 0
    awn = ["#D9695F", "#5E86C2", "#6FA58C", "#E8B04F", "#B98DC9"]
    while x < 46:
        w = random.uniform(7, 10)
        h = random.uniform(7.5, 15)
        col = random.choice(W.BUILDING_COLS)
        W.building(f"Shop{i}", (x + w / 2, 7.6, 0.15), (w - 0.2, 9, h), col, coll=c)
        A.box(f"ShopBase{i}", (w - 0.2, 0.2, 3.2), A.mat("shop_base_" + col, color=col), loc=(x + w / 2, 3.05, 1.75), coll=c)
        A.box(f"ShopWin{i}", (w - 2.2, 0.12, 2.0), A.mat("shopglass", rough=0.1, spec=0.7, color="#3D4A5A", emit=0.05),
              loc=(x + w / 2 - 0.5, 2.98, 1.45), coll=c)
        A.box(f"ShopDoor{i}", (1.0, 0.1, 2.2), A.mat("door", color="#6E7A8A"), loc=(x + w - 1.2, 2.97, 1.25), coll=c)
        A.box(f"Awning{i}", (w - 1.6, 1.3, 0.12), A.mat("awn_" + str(i % 5), color=awn[i % 5]), loc=(x + w / 2 - 0.3, 2.45, 2.85),
              rot=(-18, 0, 0), coll=c, bevel=0.03)
        A.box(f"Sign{i}", (w * 0.5, 0.08, 0.5), A.mat("sign", color="#F6F1EA"), loc=(x + w / 2 - 0.3, 2.9, 3.55), coll=c, bevel=0.02)
        x += w
        i += 1
    for k in range(-6, 7):
        if -16 < k * 8 + 3 < 4:
            continue
        W.tree(f"St_Tree{k}", (k * 8 + 3, -1.5, 0.15), random.uniform(1.0, 1.25), coll=c)
        if k % 2 == 0 and not (-16 < k * 8 - 1 < 4):
            W.streetlight(f"St_Lamp{k}", (k * 8 - 1, -1.7, 0.15), 0, coll=c)
    for k, xx in enumerate((-26, -20, 8, 15)):
        W.car(f"St_Park{k}", (xx, -3.3, 0), 90, random.choice(["#D9695F", "#5E86C2", "#F2E3C6", "#6FA58C"]), coll=c)
    A.box("St_Bench", (1.8, 0.5, 0.45), A.mat("wood", color="#8C6A52"), loc=(4.5, 2.2, 0.38), coll=c, bevel=0.03)
    A.cyl("St_Hydrant", 0.12, 0.6, A.mat("hydrant", color="#D9534F"), 10, loc=(-6.5, -1.6, 0.45), coll=c)
    A.cyl("St_Bin", 0.25, 0.9, A.mat("bin"), 12, loc=(1.2, -1.6, 0.6), coll=c)
    # moving traffic
    for k, (y, x0, x1, col) in enumerate(((-7.2, 30, -40, "#E8B04F"), (-4.2, -50, 25, "#5E86C2"), (-7.2, 70, -10, "#F2E3C6"))):
        car = W.car(f"St_Drive{k}", (x0, y, 0), -90 if x1 < x0 else 90, col, coll=c)
        with A.interp("LINEAR"):
            A.key_loc(car, 1, (x0, y, 0)); A.key_loc(car, FRAMES, (x1, y, 0))
    for k in range(-8, 9):   # far side of the street
        W.building(f"Far{k}", (k * 9, -20, 0.0), (8.6, 8, random.uniform(5, 8.5)), random.choice(W.BUILDING_COLS), coll=c)
    W.build_city((0, 95, 0), R=2, seed=3, center_tower=False, tall=1.7, cars=False, coll_name="BgCity")
    return c


def build(s):
    A.world("#C9D8E6", 0.5, backdrop="#9DB3C9", backdrop_strength=1.0)
    A.sun((-0.5, 0.45, -0.75), energy=4.8, color="#FFE9CF", angle=3)
    street()
    boy = A.Boy("Boy", sunglasses=True)
    fr = A.Boy("Friend", colors={"hoodie": "#E58E5A", "hoodie_dk": "#C9744A", "pants": "#5B6F8C", "hair": "#3B2A20",
                                 "skin": "#C68A5E", "shoe": "#3E4452"}, hair="curly", hood=False)
    by, fy = 0.25, 0.95
    W.walk(boy, 1, 198, (-9.3, by, 0.15), (-1.7, by, 0.15), 90, step=26, stride=18, skip=("shoulderR", "elbowR"))
    W.walk(fr, 1, 198, (-8.5, fy, 0.15), (-0.9, fy, 0.15), 90, step=26, stride=18)
    # boy's right arm: bragging gestures while walking
    for f, (sh, el) in ((1, ((-20, 4, 0), (-20, 0, 0))), (40, ((-40, 10, 0), (-70, 0, 0))), (52, ((-55, 14, 10), (-90, 0, 0))),
                        (64, ((-40, 10, 0), (-60, 0, 0))), (76, ((-60, 14, -10), (-95, 0, 0))), (92, ((-35, 8, 0), (-50, 0, 0))),
                        (110, ((-62, 16, 0), (-100, 0, 0))), (130, ((-30, 6, 0), (-40, 0, 0))), (160, ((-10, 4, 0), (-20, 0, 0)))):
        boy.pose({"shoulderR": sh, "elbowR": el}, f)
    # stop & face each other
    stand = A.POSES["stand"]
    boy.pose(stand, 206); fr.pose(stand, 206)
    A.key_rot(boy.p["root"], 198, (0, 0, 90)); A.key_rot(boy.p["root"], 210, (0, 0, 131)); A.key_rot(boy.p["root"], 247, (0, 0, 131))
    with A.interp("CONSTANT"):
        A.key_rot(boy.p["root"], 248, (0, 0, 158))
    A.key_rot(fr.p["root"], 198, (0, 0, 90)); A.key_rot(fr.p["root"], 210, (0, 0, -48))
    # boy: hand on chest, chin up (still bragging)
    boy.pose({"shoulderR": (-30, 25, 0), "elbowR": (-115, 0, 0), "head": (-10, 0, 0), "spine": (-5, 0, 0)}, 222)
    # friend asks, palm out
    fr.pose({"shoulderR": (-55, -5, 0), "elbowR": (-35, 0, 0), "wristR": (-30, 0, 0), "head": (5, 0, 8)}, 238)
    fr.pose({"shoulderR": (-55, -5, 0), "elbowR": (-35, 0, 0)}, 330)
    # FREEZE
    boy.pose({"shoulderR": (-30, 25, 0), "elbowR": (-115, 0, 0)}, 248)
    boy.pose({"shoulderL": (2, -10, 0), "shoulderR": (2, 10, 0), "elbowL": (0, 0, 0), "elbowR": (0, 0, 0),
              "spine": (-4, 0, 0), "head": (0, 0, 0), "neck": (0, 0, 0)}, 251)
    boy.pose({"spine": (-5, 0, 0), "head": (-2, 0, 0)}, 360)
    for nm in ("Boy_LensL", "Boy_LensR", "Boy_Bridge", "Boy_Arms"):
        ob = bpy.data.objects[nm]
        z = ob.location.z
        A.key_loc(ob, 262, tuple(ob.location))
        A.key_loc(ob, 268, (ob.location.x, ob.location.y - 0.01, z - 0.075))
    for nm in ("Boy_EyeL", "Boy_EyeR"):
        ob = bpy.data.objects[nm]
        A.key_prop(ob, "scale", 266, tuple(ob.scale))
        A.key_prop(ob, "scale", 271, (1.5, 0.7, 1.7))
    drop = A.sphere("SweatDrop", 0.02, A.mat("sweat", color="#8FD3F5", emit=0.5), 10, 8, parent=boy.p["head"],
                    loc=(0.16, -0.14, 0.34), scale=(0.001, 0.001, 0.001))
    A.key_prop(drop, "scale", 279, (0.001,) * 3); A.key_prop(drop, "scale", 284, (1, 1, 1.4))
    A.key_loc(drop, 284, (0.16, -0.14, 0.34)); A.key_loc(drop, 340, (0.18, -0.12, 0.16))

    cam, tgt = A.camera("Cam_Track", lens=30)
    with A.interp("LINEAR"):
        A.key_loc(cam, 1, (-8.6, -5.3, 1.9)); A.key_loc(tgt, 1, (-8.6, 0.6, 1.3))
        A.key_loc(cam, 198, (-1.1, -5.1, 1.85)); A.key_loc(tgt, 198, (-1.3, 0.6, 1.3))
    A.key_loc(cam, 247, (-0.9, -4.6, 1.85)); A.key_loc(tgt, 247, (-1.3, 0.6, 1.35))
    cam2, tgt2 = A.camera("Cam_Freeze", lens=32)
    A.key_loc(cam2, 248, (-2.6, 2.5, 1.68)); A.key_loc(tgt2, 248, (-1.65, 0.25, 1.45))
    A.key_loc(cam2, 360, (-2.05, 1.25, 1.64)); A.key_loc(tgt2, 360, (-1.7, 0.25, 1.6))
    A.cut_to(cam, 1); A.cut_to(cam2, 248)
    s.camera = cam
    A.empty("ANCHOR_BoyHead", parent=boy.p["head"], loc=(0, 0, 0.45))
    A.empty("ANCHOR_FrHead", parent=fr.p["head"], loc=(0, 0, 0.45))


if __name__ == "__main__":
    run(build, FRAMES, "s4", anchors=("ANCHOR_BoyHead", "ANCHOR_FrHead"))
