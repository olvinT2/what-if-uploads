"""
LARP SIM - environment library: city, luxury sets, school, dinner, rooftop, props.
Builds on larp_assets primitives. All sets take an `origin` so several can live
in one .blend (cameras cut between them with timeline markers).
"""
import bpy, bmesh, math, random
from mathutils import Vector
from larp_assets import (box, cyl, sphere, quad, empty, mat, image_mat, seq_mat, hex2lin, _bsdf, _coll,
                         D2R, FACE_POS_X, FACE_NEG_Y, Boy, POSES, interp, key_loc, key_rot)

BUILDING_COLS = ["#E9C9A8", "#A9C3D8", "#D9B48C", "#A8BF9C", "#E4B2A8", "#B9ACD6", "#F0D9A8", "#8FAEC6", "#D6BFA2", "#C9A0A6"]


def O(origin, x, y, z):
    return (origin[0] + x, origin[1] + y, origin[2] + z)


# ------------------------------------------------------------ materials ----
def building_mat(name, base_hex, win_hex="#D6E6F2", glow=0.0, glow_hex="#FFD39A", du=0.55, dv=0.36, rough=0.8):
    """Procedural window grid (world-space) -> cheap readable low-poly facades."""
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    nt, b = _bsdf(m)
    N = nt.nodes
    L = nt.links.new
    geo = N.new("ShaderNodeNewGeometry")
    sp = N.new("ShaderNodeSeparateXYZ"); L(geo.outputs["Position"], sp.inputs[0])
    sn = N.new("ShaderNodeSeparateXYZ"); L(geo.outputs["Normal"], sn.inputs[0])

    def M(op, a, bval=None, c=None):
        n = N.new("ShaderNodeMath"); n.operation = op
        for i, v in enumerate((a, bval, c)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                L(v, n.inputs[i])
        return n.outputs[0]

    u = M("FRACT", M("MULTIPLY", M("ADD", sp.outputs["X"], sp.outputs["Y"]), du))
    v = M("FRACT", M("MULTIPLY", sp.outputs["Z"], dv))
    wu = M("LESS_THAN", u, 0.58)
    wv = M("LESS_THAN", v, 0.52)
    side = M("LESS_THAN", M("ABSOLUTE", sn.outputs["Z"]), 0.5)
    above = M("GREATER_THAN", sp.outputs["Z"], 1.6)
    mask = M("MULTIPLY", M("MULTIPLY", wu, wv), M("MULTIPLY", side, above))
    mix = N.new("ShaderNodeMix"); mix.data_type = "RGBA"
    L(mask, mix.inputs[0])
    mix.inputs[6].default_value = (*hex2lin(base_hex), 1)
    mix.inputs[7].default_value = (*hex2lin(win_hex), 1)
    L(mix.outputs[2], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    if glow:
        b.inputs["Emission Color"].default_value = (*hex2lin(glow_hex), 1)
        # vary glow per window with a noise so not every window is lit
        noise = N.new("ShaderNodeTexWhiteNoise"); noise.noise_dimensions = "3D"
        snap = N.new("ShaderNodeVectorMath"); snap.operation = "SNAP"
        snap.inputs[1].default_value = (1 / du, 1 / du, 1 / dv)
        L(geo.outputs["Position"], snap.inputs[0])
        L(snap.outputs[0], noise.inputs["Vector"])
        lit = M("GREATER_THAN", noise.outputs["Value"], 0.45)
        L(M("MULTIPLY", M("MULTIPLY", mask, lit), glow), b.inputs["Emission Strength"])
    m.diffuse_color = (*hex2lin(base_hex), 1)
    return m


# ------------------------------------------------------------ city kit ----
def tree(name, loc, h=1.0, coll=None, col="#7FA877"):
    t = empty(name, loc=loc, coll=coll)
    cyl(name + "_Trunk", 0.08 * h, 1.0 * h, mat("trunk", color="#8C6A52"), 8, parent=t, loc=(0, 0, 0.5 * h), coll=coll)
    sphere(name + "_Crown", 0.6 * h, mat("tree_" + col, color=col), 10, 7, parent=t, loc=(0, 0, 1.45 * h),
           scale=(1, 1, 1.15), coll=coll, smooth=False)
    return t


def streetlight(name, loc, rot=0, coll=None):
    s = empty(name, loc=loc, rot=(0, 0, rot), coll=coll)
    m = mat("lamp_post", color="#4A505C")
    cyl(name + "_Pole", 0.05, 4.2, m, 8, parent=s, loc=(0, 0, 2.1), coll=coll)
    box(name + "_Arm", (0.06, 0.9, 0.06), m, s, (0, -0.45, 4.15), coll=coll)
    box(name + "_Head", (0.22, 0.4, 0.1), mat("lamp_head", color="#F7F1E1", emit=0.3), s, (0, -0.85, 4.1), bevel=0.03, coll=coll)
    return s


def car(name, loc, rot=0, col="#D9695F", coll=None, sporty=False):
    c = empty(name, loc=loc, rot=(0, 0, rot), coll=coll)
    body = mat("car_" + col, rough=0.35, spec=0.6, color=col)
    glass = mat("car_glass", rough=0.1, spec=0.8, color="#33404F")
    if sporty:
        box(name + "_Body", (1.9, 4.4, 0.55), body, c, (0, 0, 0.42), bevel=0.2, coll=coll)
        box(name + "_Cabin", (1.5, 1.9, 0.42), glass, c, (0, 0.15, 0.85), bevel=0.18, coll=coll)
        box(name + "_Spoiler", (1.7, 0.2, 0.06), body, c, (0, 2.05, 0.82), coll=coll)
    else:
        box(name + "_Body", (1.8, 4.0, 0.7), body, c, (0, 0, 0.55), bevel=0.18, coll=coll)
        box(name + "_Cabin", (1.6, 2.1, 0.6), glass, c, (0, 0.2, 1.15), bevel=0.15, coll=coll)
    tire = mat("tire", color="#24262B")
    for i, (wx, wy) in enumerate(((-0.9, 1.3), (0.9, 1.3), (-0.9, -1.3), (0.9, -1.3))):
        cyl(f"{name}_W{i}", 0.34, 0.26, tire, 12, parent=c, loc=(wx, wy, 0.34), rot=(0, 90, 0), coll=coll)
    for s in (-1, 1):
        box(f"{name}_HL{s}", (0.35, 0.05, 0.12), mat("headlight", color="#FFF6D8", emit=0.6), c,
            (0.55 * s, -2.0 if not sporty else -2.2, 0.6 if not sporty else 0.45), bevel=0.02, coll=coll)
    return c


def building(name, loc, size, col, coll=None, glow=0.0, roof=True, crown=None, glass=False):
    sx, sy, h = size
    if glass:
        m = building_mat("bld_glass_%d" % int(glow * 10), "#7E9DB8", "#B9D3E6", glow, du=0.9, dv=0.5, rough=0.25)
    else:
        m = building_mat(f"bld_{col}_{int(glow * 10)}", col, glow=glow)
    b = box(name, (sx, sy, h), m, loc=(loc[0], loc[1], loc[2] + h / 2), coll=coll, bevel=0.05)
    if roof:
        box(name + "_Roof", (sx + 0.3, sy + 0.3, 0.35), mat("roof", color="#9AA3AD"), loc=(loc[0], loc[1], loc[2] + h + 0.1), coll=coll)
        if sx > 5 and random.random() < 0.6:
            box(name + "_AC", (1.6, 1.2, 0.9), mat("ac", color="#C7CDD3"), loc=(loc[0] + sx * 0.2, loc[1] - sy * 0.15, loc[2] + h + 0.7), coll=coll, bevel=0.06)
    if crown:
        cyl(name + "_Crown", min(sx, sy) * 0.42, 3.5, mat("gold", rough=0.25, spec=0.9, color="#E9B949"), 8, r2=0.15,
            loc=(loc[0], loc[1], loc[2] + h + 1.9), coll=coll, smooth=False)
    return b


def build_city(origin=(0, 0, 0), R=3, seed=7, glow=0.0, center_tower=True, coll_name="City", tall=1.0, block=22.0,
               cars=True, skip=()):
    """Grid city. Blocks of `block` m with 7 m roads. Returns collection."""
    random.seed(seed)
    c = _coll(coll_name)
    road = 7.0
    pitch = block + road
    ext = (2 * R + 1) * pitch + 60
    box(coll_name + "_Asphalt", (ext, ext, 0.2), mat("asphalt", color="#6B7079"), loc=O(origin, 0, 0, -0.1), coll=c)
    dash = mat("road_line", color="#EEE8D8")
    for k in range(-R, R + 1):
        for axis in (0, 1):
            pos = (k + 0.5) * pitch
            for d in range(-R * 3 - 2, R * 3 + 3):
                p = d * pitch / 3
                if axis == 0:
                    box(f"{coll_name}_dash{k}_{d}_{axis}", (2.0, 0.15, 0.02), dash, loc=O(origin, p, pos, 0.01), coll=c)
                else:
                    box(f"{coll_name}_dash{k}_{d}_{axis}", (0.15, 2.0, 0.02), dash, loc=O(origin, pos, p, 0.01), coll=c)
    side = mat("sidewalk", color="#D3CEC6")
    for i in range(-R, R + 1):
        for j in range(-R, R + 1):
            if (i, j) in skip:
                continue
            cx, cy = origin[0] + i * pitch, origin[1] + j * pitch
            box(f"{coll_name}_Blk{i}_{j}", (block, block, 0.25), side, loc=(cx, cy, origin[2] + 0.125), coll=c)
            dist = math.hypot(i, j)
            if center_tower and i == 0 and j == 0:
                continue
            hmax = (34 if dist < 1.5 else 22 if dist < 2.5 else 14) * tall
            lots = random.choice([1, 2, 2, 4])
            q = block / 2 - 1.2
            if lots == 1:
                spots = [(0, 0, block - 4, block - 4)]
            elif lots == 2:
                spots = [(-q / 2, 0, q - 0.8, block - 4), (q / 2, 0, q - 0.8, block - 4)]
            else:
                spots = [(sx * q / 2, sy * q / 2, q - 0.8, q - 0.8) for sx in (-1, 1) for sy in (-1, 1)]
            for n, (ox, oy, w, d) in enumerate(spots):
                h = random.uniform(0.35, 1.0) * hmax + 4
                building(f"{coll_name}_B{i}_{j}_{n}", (cx + ox, cy + oy, origin[2] + 0.25), (w, d, h),
                         random.choice(BUILDING_COLS), coll=c, glow=glow, glass=(h > 26 and random.random() < 0.5))
            for t in range(3):
                tree(f"{coll_name}_T{i}_{j}_{t}", (cx - block / 2 + 1.2 + t * (block - 2.4) / 2, cy - block / 2 + 1.0, origin[2] + 0.25),
                     random.uniform(0.9, 1.3), coll=c)
            if cars and random.random() < 0.55:
                car(f"{coll_name}_Car{i}_{j}", (cx + random.uniform(-6, 6), cy - block / 2 - road * 0.3, origin[2]), 90 * random.choice([1, -1]),
                    random.choice(["#D9695F", "#5E86C2", "#F2E3C6", "#6FA58C", "#E8B04F"]), coll=c)
    return c


def luxury_tower(origin, h=62, glow=0.0, coll=None, penthouse=True):
    c = coll or _coll("Tower")
    gm = building_mat("tower_glass_%d" % int(glow * 10), "#6F8FB0", "#BFD8EA", glow, du=0.8, dv=0.45, rough=0.2)
    gold = mat("gold", rough=0.25, spec=0.9, color="#E9B949")
    box("Tower_Base", (16, 16, 6), mat("tower_stone", color="#E9E1D3"), loc=O(origin, 0, 0, 3.2), coll=c, bevel=0.1)
    box("Tower_Shaft", (12, 12, h), gm, loc=O(origin, 0, 0, 6 + h / 2), coll=c, bevel=0.15)
    for k in range(1, 6):
        box(f"Tower_Band{k}", (12.25, 12.25, 0.35), gold, loc=O(origin, 0, 0, 6 + k * h / 6), coll=c)
    top = 6 + h
    box("Tower_Top", (13, 13, 0.6), gold, loc=O(origin, 0, 0, top + 0.3), coll=c)
    if penthouse:
        glass = mat("penthouse_glass", rough=0.05, spec=0.9, color="#CFE6F5", emit=0.35 + glow)
        box("Penthouse", (9, 9, 3.4), glass, loc=O(origin, -1, -1, top + 2.3), coll=c, bevel=0.1)
        box("PenthouseRoof", (9.6, 9.6, 0.3), gold, loc=O(origin, -1, -1, top + 4.15), coll=c)
        box("Pool", (3, 4.5, 0.15), mat("pool", rough=0.1, spec=0.8, color="#5EC5E8", emit=0.25), loc=O(origin, 4.4, 2.5, top + 0.68), coll=c)
    cyl("Tower_Spire", 0.25, 9, gold, 8, loc=O(origin, -1, -1, top + 8.5), coll=c)
    return c


# --------------------------------------------------------- screens/props ----
def monitor(name, loc, rot_z, w, h, material, coll=None, stand=True):
    m = empty(name, loc=loc, rot=(0, 0, rot_z), coll=coll)
    frame = mat("monitor", color="#20242C", rough=0.4)
    box(name + "_Frame", (w + 0.06, 0.05, h + 0.06), frame, m, (0, 0, h / 2), bevel=0.01, coll=coll)
    quad(name + "_Screen", w, h, material, m, loc=(0, -0.027, h / 2), rot=FACE_NEG_Y, coll=coll)
    if stand:
        box(name + "_Stand", (0.06, 0.06, 0.25), frame, m, (0, 0.05, -0.12), coll=coll)
    return m


def phone(name, parent=None, material=None, loc=(0, 0, 0), rot=(0, 0, 0), coll=None, size=1.0):
    p = empty(name, parent, loc, rot, coll=coll)
    box(name + "_Body", (0.075 * size, 0.012 * size, 0.15 * size), mat("phone", color="#1B1E24", rough=0.3), p, (0, 0, 0), bevel=0.008 * size, coll=coll)
    if material:
        quad(name + "_Screen", 0.066 * size, 0.138 * size, material, p, loc=(0, -0.0065 * size, 0), rot=FACE_NEG_Y, coll=coll)
    return p


def money_stack(name, loc, coll=None, rot=0):
    s = empty(name, loc=loc, rot=(0, 0, rot), coll=coll)
    box(name + "_Bills", (0.32, 0.16, 0.1), mat("cash", color="#8FC48A"), s, (0, 0, 0.05), coll=coll, bevel=0.005)
    box(name + "_Band", (0.06, 0.165, 0.102), mat("cash_band", color="#E9D27A"), s, (0, 0, 0.05), coll=coll)
    return s


def candlestick(name, loc, h=9.0, col="#E0514B", coll=None):
    c = empty(name, loc=loc, coll=coll, size=1)
    m = mat("candle_" + col, rough=0.5, color=col, emit=0.15)
    box(name + "_Body", (1.8, 1.8, h), m, c, (0, 0, h / 2), bevel=0.08, coll=coll)
    cyl(name + "_WickT", 0.12, 2.0, m, 8, parent=c, loc=(0, 0, h + 1.0), coll=coll)
    cyl(name + "_WickB", 0.12, 1.2, m, 8, parent=c, loc=(0, 0, -0.6), coll=coll)
    return c


def noodle_cup(name, loc, coll=None, parent=None):
    n = empty(name, parent, loc, coll=coll)
    cyl(name + "_Cup", 0.06, 0.12, mat("cup_noodle", color="#F5EEE0"), 14, r2=0.075, parent=n, loc=(0, 0, 0.06), coll=coll)
    cyl(name + "_Band", 0.071, 0.04, mat("cup_band", color="#E0514B"), 14, parent=n, loc=(0, 0, 0.09), coll=coll)
    cyl(name + "_Noodles", 0.07, 0.01, mat("noodle", color="#F0D59A"), 14, parent=n, loc=(0, 0, 0.115), coll=coll)
    return n


def lux_apartment(origin, coll=None, screen_mats=()):
    """Fantasy penthouse interior: huge window to a skyline, curved screens wall, leather chair, money."""
    c = coll or _coll("LuxApt")
    o = origin
    box("Lux_Floor", (12, 10, 0.2), mat("lux_floor", rough=0.25, spec=0.6, color="#EDE6DA"), loc=O(o, 0, 0, -0.1), coll=c)
    box("Lux_Rug", (5, 3.6, 0.03), mat("lux_rug", color="#C2A878"), loc=O(o, 0, -0.5, 0.015), coll=c, bevel=0.01)
    # window wall (frames) at +Y with city backdrop seen through
    gold = mat("gold", rough=0.25, spec=0.9, color="#E9B949")
    box("Lux_WinSill", (12, 0.4, 0.3), mat("lux_wall", color="#F4EFE6"), loc=O(o, 0, 5, 0.15), coll=c)
    for k in range(7):
        box(f"Lux_Mull{k}", (0.12, 0.25, 4.6), mat("lux_mull", color="#2A2F38"), loc=O(o, -6 + k * 2, 5, 2.3), coll=c)
    box("Lux_Header", (12, 0.4, 0.3), mat("lux_mull", color="#2A2F38"), loc=O(o, 0, 5, 4.6), coll=c)
    box("Lux_WallL", (0.3, 10, 4.8), mat("lux_wall", color="#F4EFE6"), loc=O(o, -6, 0, 2.4), coll=c)
    # screens wall: 2 rows x 3 curved
    for r in range(2):
        for k in range(3):
            ang = (k - 1) * 22
            x = math.sin(ang * D2R) * 2.6
            y = 1.6 - (1 - math.cos(ang * D2R)) * 2.6
            m = screen_mats[(r * 3 + k) % len(screen_mats)] if screen_mats else mat("screen_green", color="#3BC47A", emit=1)
            monitor(f"Lux_Mon{r}{k}", O(o, x, y, 0.95 + r * 0.95), -ang, 1.5, 0.85, m, coll=c, stand=False)
    box("Lux_Desk", (3.6, 1.0, 0.08), mat("lux_desk", rough=0.3, spec=0.6, color="#1F2329"), loc=O(o, 0, 0.6, 0.78), coll=c, bevel=0.03)
    box("Lux_DeskLeg", (3.0, 0.7, 0.74), mat("lux_desk", rough=0.3, spec=0.6, color="#1F2329"), loc=O(o, 0, 0.7, 0.37), coll=c, bevel=0.05)
    # leather chair
    ch = empty("Lux_Chair", loc=O(o, 0, -0.35, 0), rot=(0, 0, 0), coll=c)
    lm = mat("leather", rough=0.45, spec=0.4, color="#5B3A2A")
    box("Lux_ChairSeat", (0.8, 0.75, 0.2), lm, ch, (0, 0, 0.42), bevel=0.08, coll=c)
    box("Lux_ChairBack", (0.8, 0.22, 1.05), lm, ch, (0, -0.4, 0.95), rot=(10, 0, 0), bevel=0.09, coll=c)
    for s in (-1, 1):
        box(f"Lux_ChairArm{s}", (0.16, 0.7, 0.18), lm, ch, (0.44 * s, -0.02, 0.62), bevel=0.06, coll=c)
    cyl("Lux_ChairPole", 0.05, 0.3, gold, 10, parent=ch, loc=(0, 0, 0.17), coll=c)
    cyl("Lux_ChairBase", 0.32, 0.05, gold, 16, parent=ch, loc=(0, 0, 0.03), coll=c)
    # sofa, plant, sculpture, money
    box("Lux_Sofa", (3.0, 1.0, 0.45), mat("sofa", color="#E9E2D6"), loc=O(o, 3.8, -2.6, 0.32), rot=(0, 0, -30), coll=c, bevel=0.15)
    box("Lux_SofaBack", (3.0, 0.3, 0.6), mat("sofa", color="#E9E2D6"), loc=O(o, 4.05, -2.2, 0.75), rot=(0, 0, -30), coll=c, bevel=0.12)
    tree("Lux_Plant", O(o, -5.0, 3.8, 0), 0.9, coll=c, col="#5E9A68")
    sphere("Lux_Sculpt", 0.45, gold, 16, 10, loc=O(o, -4.4, -2.5, 1.3), coll=c)
    cyl("Lux_Plinth", 0.4, 0.9, mat("lux_wall", color="#F4EFE6"), 16, loc=O(o, -4.4, -2.5, 0.45), coll=c)
    for i in range(8):
        money_stack(f"Lux_Cash{i}", O(o, -1.4 + (i % 4) * 0.36, 0.25 + (i // 4) * 0.2, 0.82 + (i % 3) * 0.1), coll=c, rot=i * 9)
    return c


def classroom(origin, coll=None):
    c = coll or _coll("School")
    o = origin
    box("Cls_Floor", (10, 9, 0.2), mat("cls_floor", color="#D8C7AE"), loc=O(o, 0, 0, -0.1), coll=c)
    box("Cls_WallB", (10, 0.2, 3.2), mat("cls_wall", color="#E9E4D3"), loc=O(o, 0, 4.5, 1.6), coll=c)
    box("Cls_WallL", (0.2, 9, 3.2), mat("cls_wall2", color="#C9D9D2"), loc=O(o, -5, 0, 1.6), coll=c)
    box("Cls_Board", (4.2, 0.06, 1.4), mat("chalkboard", color="#35584A"), loc=O(o, 0.3, 4.38, 1.75), coll=c)
    box("Cls_BoardFrame", (4.4, 0.05, 1.6), mat("board_frame", color="#B98D6A"), loc=O(o, 0.3, 4.4, 1.75), coll=c)
    chalk = mat("chalk", color="#F2F2EA", emit=0.2)
    for i, (x, z, w) in enumerate(((-1.0, 2.15, 1.4), (-1.2, 1.85, 1.0), (0.6, 2.1, 0.9), (0.9, 1.7, 1.5), (-0.4, 1.45, 1.2))):
        box(f"Cls_Chalk{i}", (w, 0.01, 0.05), chalk, loc=O(o, x, 4.34, z), coll=c)
    box("Cls_Clock", (0.4, 0.05, 0.4), mat("clock", color="#F2F0EA"), loc=O(o, 3.4, 4.38, 2.6), coll=c, bevel=0.15)
    for wz in range(3):
        box(f"Cls_Win{wz}", (0.05, 1.3, 1.4), mat("glass", rough=0.05, spec=0.6, emit=0.55), loc=O(o, -4.88, -2.5 + wz * 2.4, 1.7), coll=c)
    desk_m, leg_m = mat("cls_desk", color="#E2C79F"), mat("desk_leg")
    seats = []
    for r in range(3):
        for k in range(3):
            x, y = -2.4 + k * 2.4, 1.6 - r * 1.8
            box(f"Cls_Desk{r}{k}", (1.0, 0.6, 0.05), desk_m, loc=O(o, x, y, 0.72), coll=c, bevel=0.01)
            for s in (-1, 1):
                box(f"Cls_DeskLeg{r}{k}{s}", (0.04, 0.5, 0.7), leg_m, loc=O(o, x + 0.45 * s, y, 0.36), coll=c)
            box(f"Cls_Chair{r}{k}", (0.45, 0.42, 0.05), mat("cls_chair", color="#7FA4C9"), loc=O(o, x, y - 0.55, 0.4), coll=c)
            box(f"Cls_ChairB{r}{k}", (0.45, 0.04, 0.4), mat("cls_chair", color="#7FA4C9"), loc=O(o, x, y - 0.78, 0.68), coll=c)
            seats.append(O(o, x, y - 0.5, 0))
    return c, seats


def dining_room(origin, coll=None):
    c = coll or _coll("Dining")
    o = origin
    box("Din_Floor", (8, 8, 0.2), mat("din_floor", color="#C9A27E"), loc=O(o, 0, 0, -0.1), coll=c)
    box("Din_WallB", (8, 0.2, 3), mat("din_wall", color="#E7D3C0"), loc=O(o, 0, 4, 1.5), coll=c)
    box("Din_WallL", (0.2, 8, 3), mat("din_wall2", color="#BFCDBA"), loc=O(o, -4, 0, 1.5), coll=c)
    box("Din_Table", (2.0, 1.1, 0.07), mat("din_table", color="#B5835E"), loc=O(o, 0, 0, 0.75), coll=c, bevel=0.02)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box(f"Din_Leg{sx}{sy}", (0.07, 0.07, 0.74), mat("din_table", color="#B5835E"), loc=O(o, 0.9 * sx, 0.48 * sy, 0.37), coll=c)
    plate = mat("plate", color="#F7F5F0")
    food = mat("food", color="#E2A44F")
    for i, (x, y) in enumerate(((-0.6, 0.0), (0.6, 0.0), (0.0, -0.32))):
        cyl(f"Din_Plate{i}", 0.17, 0.02, plate, 18, loc=O(o, x, y, 0.8), coll=c)
        sphere(f"Din_Food{i}", 0.09, food, 10, 6, loc=O(o, x, y, 0.82), scale=(1, 1, 0.45), coll=c)
    cyl("Din_Vase", 0.07, 0.25, mat("vase", color="#7FA4C9"), 12, loc=O(o, 0.1, 0.3, 0.9), coll=c)
    sphere("Din_Flowers", 0.13, mat("flowers", color="#E69AA0"), 10, 8, loc=O(o, 0.1, 0.3, 1.1), coll=c)
    box("Din_Lamp", (0.5, 0.5, 0.3), mat("lamp", emit=0.6), loc=O(o, 0, 0, 2.2), coll=c, bevel=0.12)
    cyl("Din_LampCord", 0.01, 0.8, mat("desk_leg"), 6, loc=O(o, 0, 0, 2.7), coll=c)
    box("Din_Frame", (0.9, 0.04, 0.6), mat("frame_art", color="#E8C25A"), loc=O(o, -0.5, 3.88, 1.7), coll=c, bevel=0.01)
    box("Din_Art", (0.75, 0.03, 0.45), mat("art", color="#8FA7C4"), loc=O(o, -0.5, 3.86, 1.7), coll=c)
    for i, (x, y, r) in enumerate(((-1.25, 0, 90), (1.25, 0, -90), (0, -0.85, 180))):
        ch = empty(f"Din_Chair{i}", loc=O(o, x, y, 0), rot=(0, 0, r), coll=c)
        box(f"Din_Seat{i}", (0.46, 0.44, 0.06), mat("din_chair", color="#8C6A52"), ch, (0, 0, 0.45), coll=c, bevel=0.01)
        box(f"Din_Back{i}", (0.46, 0.05, 0.5), mat("din_chair", color="#8C6A52"), ch, (0, 0.22, 0.75), coll=c, bevel=0.01)
    return c


def rooftop(origin, coll=None):
    c = coll or _coll("Rooftop")
    o = origin
    box("Roof_Slab", (16, 16, 0.4), mat("roof_floor", color="#B9B2A8"), loc=O(o, 0, 0, -0.2), coll=c)
    box("Roof_Body", (16, 16, 30), building_mat("bld_roof_bldg", "#D8C3A5", glow=0.0), loc=O(o, 0, 0, -15.4), coll=c)
    lm = mat("ledge", color="#D9D2C6")
    for nm, sz, lc in (("N", (16.4, 0.4, 1.0), (0, 8, 0.5)), ("S", (16.4, 0.4, 1.0), (0, -8, 0.5)),
                       ("E", (0.4, 16.4, 1.0), (8, 0, 0.5)), ("W", (0.4, 16.4, 1.0), (-8, 0, 0.5))):
        box("Roof_Ledge" + nm, sz, lm, loc=O(o, *lc), coll=c)
    box("Roof_Door", (2.2, 2.0, 2.8), mat("roof_hut", color="#C9BFB2"), loc=O(o, -5, -5, 1.4), coll=c, bevel=0.04)
    box("Roof_DoorLeaf", (1.0, 0.05, 2.0), mat("door", color="#6E7A8A"), loc=O(o, -5, -3.98, 1.0), coll=c)
    for i, (x, y) in enumerate(((4, -5), (5.5, -5))):
        box(f"Roof_AC{i}", (1.2, 1.2, 1.0), mat("ac", color="#C7CDD3"), loc=O(o, x, y, 0.5), coll=c, bevel=0.05)
    wt = empty("Roof_WaterTower", loc=O(o, 5, 4.5, 0), coll=c)
    for k in range(4):
        a = k * 90 + 45
        cyl(f"Roof_WTLeg{k}", 0.06, 2.2, mat("wood", color="#8C6A52"), 6, parent=wt,
            loc=(math.cos(a * D2R) * 0.8, math.sin(a * D2R) * 0.8, 1.1), coll=c)
    cyl("Roof_WTTank", 1.1, 2.0, mat("wood", color="#A97D5D"), 16, parent=wt, loc=(0, 0, 3.2), coll=c)
    cyl("Roof_WTCap", 1.2, 0.8, mat("roof", color="#9AA3AD"), 16, r2=0.05, parent=wt, loc=(0, 0, 4.6), coll=c, smooth=False)
    cyl("Roof_Antenna", 0.04, 5, mat("lamp_post", color="#4A505C"), 6, loc=O(o, -6, 5.5, 2.5), coll=c)
    sphere("Roof_AntennaLight", 0.12, mat("antenna_red", color="#FF5A4A", emit=3), 8, 6, loc=O(o, -6, 5.5, 5.05), coll=c)
    box("Roof_Bench", (1.6, 0.45, 0.45), mat("wood", color="#8C6A52"), loc=O(o, 1.5, 5.5, 0.23), coll=c, bevel=0.03)
    for i in range(6):
        box(f"Roof_Planter{i}", (0.6, 0.6, 0.5), mat("plant_pot"), loc=O(o, -7.2 + i * 2.6, 7.3, 0.25), coll=c, bevel=0.03)
        sphere(f"Roof_Shrub{i}", 0.36, mat("leaf"), 10, 6, loc=O(o, -7.2 + i * 2.6, 7.3, 0.75), coll=c, smooth=False)
    # string lights
    for i in range(14):
        sphere(f"Roof_Bulb{i}", 0.06, mat("bulb", color="#FFE3A8", emit=4), 8, 6,
               loc=O(o, -6.5 + i, 5.0 - 0.3 * math.sin(i / 13 * math.pi) , 2.6 - 0.5 * math.sin(i / 13 * math.pi * 2 % math.pi)), coll=c)
    return c


# ------------------------------------------------------------ animation ----
def walk(person, f0, f1, p0, p1, heading, step=16, stride=24, arm=20, bob=0.025, skip=()):
    """Root slides linearly p0->p1 while limbs cycle. heading in degrees (root rot z)."""
    root = person.p["root"]
    root.rotation_euler = (0, 0, heading * D2R)
    root.keyframe_insert("rotation_euler", frame=f0)
    with interp("LINEAR"):
        key_loc(root, f0, p0)
        key_loc(root, f1, p1)
    half = step // 2
    f = f0
    k = 0
    while f <= f1:
        s = 1 if k % 2 == 0 else -1
        pz = {"hipL": (-stride * s, 0, 0), "hipR": (stride * s, 0, 0),
              "kneeL": (8 + (22 if s < 0 else 0), 0, 0), "kneeR": (8 + (22 if s > 0 else 0), 0, 0),
              "shoulderL": (arm * s, -4, 0), "shoulderR": (-arm * s, 4, 0),
              "elbowL": (-18, 0, 0), "elbowR": (-18, 0, 0), "spine": (3, 0, 4 * s),
              "hips": ("loc", (0, 0, 0.86 - bob))}
        person.pose({k: v for k, v in pz.items() if k not in skip}, f)
        if f + half // 2 <= f1:
            person.pose({"hips": ("loc", (0, 0, 0.86 + bob)), "kneeL": (12, 0, 0), "kneeR": (12, 0, 0)}, f + half // 2)
        f += half
        k += 1
