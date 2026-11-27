"""
LARP SIM - reusable low-poly asset library (Blender 4.2+ / 5.x, Eevee)

Everything is built procedurally with bmesh (no bpy.ops), so it runs headless
and inside an open Blender session alike.

Conventions
  * Z is up, 1 unit = 1 metre.
  * Characters face -Y in their local space; their left side is +X.
  * Character rig = hierarchy of Empties ("pivots") with keyframeable Euler
    rotations. No armature, so poses are just rotation values (see POSES).
"""
import bpy, bmesh, math
from mathutils import Vector

D2R = math.pi / 180.0

# ---------------------------------------------------------------- palette ----
PALETTE = {
    # character
    "skin": "#F2C9A8", "hair": "#2B211C", "eye": "#141414",
    "hoodie": "#3F74C9", "hoodie_dk": "#2F5CA6", "pants": "#22252B",
    "shoe": "#F4F4F2", "sole": "#C9CCD1", "string": "#F4F4F2",
    # bedroom
    "floor": "#C9A27E", "wall_back": "#B9C9BE", "wall_side": "#EDE3D6",
    "trim": "#F6F1EA", "desk": "#E4DDD2", "desk_leg": "#9A948C",
    "bed_frame": "#B98D6A", "mattress": "#F3EFE8", "blanket": "#D98C7A",
    "pillow": "#F7F3EC", "rug": "#8FA7C4", "chair": "#3A3F4A",
    "chair_seat": "#5A6170", "laptop": "#B8BDC6", "plant_pot": "#D9B38C",
    "leaf": "#6E9E6B", "book1": "#E3B85C", "book2": "#7FA4C9",
    "book3": "#C97F7F", "book4": "#8FB08A", "shelf": "#C9A27E",
    "lamp": "#F2E9D8", "curtain": "#E8D9C4", "window_frame": "#FAF7F2",
    "glass": "#CFE4F2", "bin": "#A8B3BF", "cup": "#E06C5B",
}


def hex2lin(h):
    h = h.lstrip("#")
    out = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255.0
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return out


def _bsdf(m):
    if m.node_tree is None:
        try:
            m.use_nodes = True
        except Exception:
            pass
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    if b is None:
        b = nt.nodes.new("ShaderNodeBsdfPrincipled")
        out = nt.nodes.get("Material Output") or nt.nodes.new("ShaderNodeOutputMaterial")
        nt.links.new(b.outputs[0], out.inputs[0])
    return nt, b


def mat(key, rough=0.8, spec=0.25, emit=0.0, color=None):
    """Get/create a palette material. `key` is a PALETTE name or a new name with `color`."""
    name = "M_" + key
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    nt, b = _bsdf(m)
    col = hex2lin(color or PALETTE[key])
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Roughness"].default_value = rough
    for nm in ("Specular IOR Level", "Specular"):
        if nm in b.inputs:
            b.inputs[nm].default_value = spec
            break
    if emit:
        b.inputs["Emission Color"].default_value = (*col, 1)
        b.inputs["Emission Strength"].default_value = emit
    m.diffuse_color = (*col, 1)
    return m


def image_mat(name, path, emit=1.0):
    """Image-textured material; emit>0 makes it glow like a screen."""
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    nt, b = _bsdf(m)
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(path, check_existing=True)
    nt.links.new(tex.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.5
    if emit:
        nt.links.new(tex.outputs["Color"], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = emit
    return m


# ------------------------------------------------------------- primitives ----
def _coll(name):
    c = bpy.data.collections.get(name)
    if c is None:
        c = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(c)
    return c


def _finish(name, bm, material, parent, loc, rot, scale, smooth, bevel, coll):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    (coll or bpy.context.scene.collection).objects.link(ob)
    if material:
        me.materials.append(material)
    if parent:
        ob.parent = parent
    ob.location = loc
    ob.rotation_euler = [a * D2R for a in rot]
    ob.scale = scale
    if bevel:
        md = ob.modifiers.new("Bevel", "BEVEL")
        md.width = bevel
        md.segments = 2
        md.limit_method = "ANGLE"
    return ob


def box(name, size, material=None, parent=None, loc=(0, 0, 0), rot=(0, 0, 0),
        scale=(1, 1, 1), bevel=0.0, coll=None, smooth=False):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    return _finish(name, bm, material, parent, loc, rot, scale, smooth, bevel, coll)


def cyl(name, r, depth, material=None, segs=16, r2=None, parent=None, loc=(0, 0, 0),
        rot=(0, 0, 0), scale=(1, 1, 1), bevel=0.0, coll=None, smooth=True):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs,
                          radius1=r, radius2=(r if r2 is None else r2), depth=depth)
    return _finish(name, bm, material, parent, loc, rot, scale, smooth, bevel, coll)


def sphere(name, r, material=None, u=20, v=12, parent=None, loc=(0, 0, 0), rot=(0, 0, 0),
           scale=(1, 1, 1), coll=None, smooth=True, cut=None):
    """cut(co)->True deletes that vertex (used for hair caps)."""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=u, v_segments=v, radius=r)
    if cut:
        bmesh.ops.delete(bm, geom=[vt for vt in bm.verts if cut(vt.co)], context="VERTS")
    return _finish(name, bm, material, parent, loc, rot, scale, smooth, 0, coll)


def capsule(name, r, length, material=None, parent=None, loc=(0, 0, 0), rot=(0, 0, 0),
            coll=None, u=14, v=10):
    """Capsule hanging DOWN from its origin (top ball centred on the pivot)."""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=u, v_segments=v, radius=r)
    for vt in bm.verts:
        if vt.co.z < -1e-5:
            vt.co.z -= length
    return _finish(name, bm, material, parent, loc, rot, (1, 1, 1), True, 0, coll)


def quad(name, w, h, material, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), coll=None):
    """UV-mapped plane in local XY facing +Z (u->+X, v->+Y), centred."""
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    vs = [bm.verts.new((x * w / 2, y * h / 2, 0)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    f = bm.faces.new(vs)
    for loop, (a, b) in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
        loop[uv].uv = (a, b)
    return _finish(name, bm, material, parent, loc, rot, (1, 1, 1), False, 0, coll)


def empty(name, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), coll=None, size=0.05):
    ob = bpy.data.objects.new(name, None)
    ob.empty_display_size = size
    (coll or bpy.context.scene.collection).objects.link(ob)
    if parent:
        ob.parent = parent
    ob.location = loc
    ob.rotation_euler = [a * D2R for a in rot]
    return ob


# Orientations for quads: face +X (on a wall at -X) / face -Y (on a wall at +Y)
FACE_POS_X = (90, 0, 90)
FACE_NEG_Y = (90, 0, 0)


# ----------------------------------------------------------- the character ----
class Boy:
    """Low-poly teen in a blue hoodie. `b.p[...]` are pivots to keyframe."""

    def __init__(self, name="Boy", loc=(0, 0, 0), rot_z=0.0, sunglasses=False, colors=None,
                 hair="short", hood=True, chain=False, scale=1.0, coll=None):
        c = coll or _coll(name)
        self.coll = c
        p = self.p = {}
        colors = colors or {}
        M = {k: (mat(f"{name}_{k}", color=colors[k]) if k in colors else mat(k))
             for k in ("skin", "hair", "hoodie", "hoodie_dk", "pants", "shoe", "sole", "string")}
        M["eye"] = mat("eye", rough=0.3, spec=0.6)

        p["root"] = root = empty(f"{name}_Root", loc=loc, rot=(0, 0, rot_z), coll=c, size=0.3)
        root.scale = (scale, scale, scale)
        p["hips"] = hips = empty(f"{name}_Hips", root, (0, 0, 0.86), coll=c)
        p["spine"] = spine = empty(f"{name}_Spine", hips, coll=c)

        # torso / hoodie
        box(f"{name}_Torso", (0.42, 0.27, 0.52), M["hoodie"], spine, (0, 0, 0.27), bevel=0.085, coll=c)
        box(f"{name}_Pocket", (0.24, 0.03, 0.12), M["hoodie_dk"], spine, (0, -0.128, 0.13), bevel=0.012, coll=c)
        box(f"{name}_Hem", (0.43, 0.28, 0.06), M["hoodie_dk"], spine, (0, 0, 0.04), bevel=0.025, coll=c)
        if hood:
            sphere(f"{name}_Hood", 0.16, M["hoodie_dk"], parent=spine, loc=(0, 0.085, 0.52), scale=(1.05, 0.62, 0.42), coll=c)
            for s in (-1, 1):
                cyl(f"{name}_String{'L' if s > 0 else 'R'}", 0.009, 0.12, M["string"], 6, parent=spine,
                    loc=(0.045 * s, -0.138, 0.42), coll=c)
        else:
            box(f"{name}_Collar", (0.2, 0.2, 0.04), M["hoodie_dk"], spine, (0, -0.01, 0.53), bevel=0.015, coll=c)
        if chain:
            bm = bmesh.new()
            bmesh.ops.create_cone(bm, cap_ends=False, segments=20, radius1=0.15, radius2=0.15, depth=0.022)
            _finish(f"{name}_Chain", bm, mat("gold", rough=0.25, spec=0.9, color="#E9B949"), spine,
                    (0, -0.04, 0.49), (32, 0, 0), (1, 0.9, 1), True, 0, c)
            sphere(f"{name}_Medal", 0.04, mat("gold", rough=0.25, spec=0.9, color="#E9B949"), 12, 8, parent=spine,
                   loc=(0, -0.155, 0.38), scale=(1, 0.35, 1), coll=c)

        p["neck"] = neck = empty(f"{name}_Neck", spine, (0, 0, 0.55), coll=c)
        cyl(f"{name}_NeckMesh", 0.06, 0.1, M["skin"], 12, parent=neck, loc=(0, 0, 0.0), coll=c)
        p["head"] = head = empty(f"{name}_Head", neck, (0, 0, 0.03), coll=c)
        hc = (0, 0, 0.19)
        sphere(f"{name}_HeadMesh", 0.21, M["skin"], 24, 16, parent=head, loc=hc, scale=(1, 0.96, 1), coll=c)
        for s in (-1, 1):
            sphere(f"{name}_Eye{'L' if s > 0 else 'R'}", 0.023, M["eye"], 10, 8, parent=head,
                   loc=(0.074 * s, -0.183, 0.215), scale=(1, 0.55, 1.15), coll=c)
            sphere(f"{name}_Ear{'L' if s > 0 else 'R'}", 0.042, M["skin"], 10, 8, parent=head,
                   loc=(0.205 * s, 0.0, 0.185), scale=(0.45, 0.8, 1), coll=c)
        if hair in ("short", "bun", "curly"):
            sphere(f"{name}_Hair", 0.223, M["hair"], 24, 16, parent=head, loc=(0, 0.012, 0.205),
                   scale=(1.0, 0.98, 0.98), coll=c,
                   cut=lambda co: co.z < -0.075 or (co.y < -0.03 and co.z < 0.095) or
                   (co.y < 0.06 and abs(co.x) > 0.17 and co.z < 0.03))
            sphere(f"{name}_Fringe", 0.09, M["hair"], 12, 8, parent=head, loc=(-0.05, -0.155, 0.33),
                   scale=(1.5, 0.6, 0.55), rot=(15, 0, -12), coll=c)
        if hair == "curly":
            for i, (hx, hy, hz) in enumerate(((-0.12, -0.05, 0.35), (0.0, -0.08, 0.4), (0.12, -0.05, 0.35),
                                              (-0.08, 0.1, 0.37), (0.08, 0.1, 0.37), (0, 0.04, 0.42))):
                sphere(f"{name}_Curl{i}", 0.1, M["hair"], 10, 8, parent=head, loc=(hx, hy, hz), coll=c)
        if hair == "bun":
            sphere(f"{name}_Bun", 0.09, M["hair"], 12, 8, parent=head, loc=(0, 0.12, 0.38), coll=c)
        if hair == "long":
            sphere(f"{name}_Hair", 0.228, M["hair"], 24, 16, parent=head, loc=(0, 0.015, 0.2),
                   scale=(1.03, 1.0, 1.0), coll=c,
                   cut=lambda co: (co.y < -0.03 and co.z < 0.09) or co.z < -0.2)
            box(f"{name}_HairBack", (0.42, 0.14, 0.34), M["hair"], head, (0, 0.11, 0.02), bevel=0.06, coll=c)
        if hair == "buzz":
            sphere(f"{name}_Hair", 0.214, M["hair"], 24, 16, parent=head, loc=(0, 0.006, 0.195), coll=c,
                   cut=lambda co: co.z < -0.04 or (co.y < -0.05 and co.z < 0.12))
        if sunglasses:
            self.add_sunglasses()

        # arms
        for s, side in ((1, "L"), (-1, "R")):
            sh = p[f"shoulder{side}"] = empty(f"{name}_Shoulder{side}", spine, (0.262 * s, 0, 0.465), rot=(0, -4 * s, 0), coll=c)
            capsule(f"{name}_UpperArm{side}", 0.064, 0.24, M["hoodie"], sh, coll=c)
            el = p[f"elbow{side}"] = empty(f"{name}_Elbow{side}", sh, (0, 0, -0.25), coll=c)
            capsule(f"{name}_Forearm{side}", 0.058, 0.17, M["hoodie"], el, coll=c)
            cyl(f"{name}_Cuff{side}", 0.06, 0.04, M["hoodie_dk"], 12, parent=el, loc=(0, 0, -0.2), coll=c)
            wr = p[f"wrist{side}"] = empty(f"{name}_Wrist{side}", el, (0, 0, -0.235), coll=c)
            sphere(f"{name}_Hand{side}", 0.058, M["skin"], 12, 8, parent=wr, loc=(0, 0, -0.035), scale=(0.85, 0.7, 1.05), coll=c)

        # legs
        for s, side in ((1, "L"), (-1, "R")):
            hp = p[f"hip{side}"] = empty(f"{name}_Hip{side}", hips, (0.105 * s, 0, 0.0), coll=c)
            capsule(f"{name}_Thigh{side}", 0.088, 0.33, M["pants"], hp, coll=c)
            kn = p[f"knee{side}"] = empty(f"{name}_Knee{side}", hp, (0, 0, -0.40), coll=c)
            capsule(f"{name}_Shin{side}", 0.077, 0.31, M["pants"], kn, coll=c)
            an = p[f"ankle{side}"] = empty(f"{name}_Ankle{side}", kn, (0, 0, -0.385), coll=c)
            box(f"{name}_Shoe{side}", (0.13, 0.27, 0.1), M["shoe"], an, (0, -0.05, -0.02), bevel=0.04, coll=c)
            box(f"{name}_Sole{side}", (0.135, 0.275, 0.03), M["sole"], an, (0, -0.05, -0.068), bevel=0.012, coll=c)

    def add_sunglasses(self):
        n = self.p["root"].name.replace("_Root", "")
        m = mat("shades", rough=0.45, spec=0.25, color="#0E0E10")
        for s in (-1, 1):
            box(f"{n}_Lens{'L' if s > 0 else 'R'}", (0.09, 0.02, 0.055), m, self.p["head"],
                (0.074 * s, -0.198, 0.215), bevel=0.015, coll=self.coll)
        box(f"{n}_Bridge", (0.07, 0.015, 0.012), m, self.p["head"], (0, -0.2, 0.232), coll=self.coll)
        box(f"{n}_Arms", (0.4, 0.012, 0.012), m, self.p["head"], (0, -0.06, 0.225), coll=self.coll)

    # -- posing ------------------------------------------------------------
    def pose(self, pose, frame=None):
        """Apply a pose dict {pivot: (x,y,z) degrees | ('loc', (x,y,z))}; key it if frame given."""
        for k, v in pose.items():
            ob = self.p[k]
            if isinstance(v, tuple) and v and v[0] == "loc":
                ob.location = v[1]
                if frame is not None:
                    ob.keyframe_insert("location", frame=frame)
            else:
                ob.rotation_euler = [a * D2R for a in v]
                if frame is not None:
                    ob.keyframe_insert("rotation_euler", frame=frame)

    def key_all(self, frame):
        for ob in self.p.values():
            ob.keyframe_insert("rotation_euler", frame=frame)
            ob.keyframe_insert("location", frame=frame)


def mirror(pose_left):
    """Build symmetric entries: given {'shoulder': (x,y,z)} -> L and R (Y/Z negated for R)."""
    out = {}
    for k, (x, y, z) in pose_left.items():
        out[k + "L"] = (x, y, z)
        out[k + "R"] = (x, -y, -z)
    return out


POSES = {
    "stand": {"hips": ("loc", (0, 0, 0.86)), "spine": (0, 0, 0), "neck": (0, 0, 0), "head": (0, 0, 0),
              **mirror({"shoulder": (0, -4, 0), "elbow": (-8, 0, 0), "wrist": (0, 0, 0),
                        "hip": (0, 0, 0), "knee": (0, 0, 0), "ankle": (0, 0, 0)})},
    "sit_type": {"hips": ("loc", (0, 0, 0.49)), "spine": (9, 0, 0), "neck": (4, 0, 0), "head": (10, 0, 0),
                 **mirror({"shoulder": (-38, 14, 0), "elbow": (-62, 0, 0), "wrist": (10, 0, 0),
                           "hip": (-88, 3, 0), "knee": (88, 0, 0), "ankle": (0, 0, 0)})},
    "sit_lean_back": {"hips": ("loc", (0, 0.03, 0.49)), "spine": (-14, 0, 0), "neck": (-4, 0, 0), "head": (-6, 0, 0),
                      **mirror({"shoulder": (8, -150, 0), "elbow": (20, -118, 0), "wrist": (0, 0, 0),
                                "hip": (-80, 6, 0), "knee": (70, 0, 0), "ankle": (14, 0, 0)})},
}


# ---------------------------------------------------------------- bedroom ----
def build_bedroom(name="Bedroom", screen_img=None, poster_imgs=()):
    """Cut-away dollhouse bedroom: floor 4.5x4.5 centred at origin,
    back wall at +Y, left wall at -X. Desk on the left wall (user sits facing -X)."""
    c = _coll(name)
    M = lambda k: mat(k)
    W, H, T = 4.5, 2.75, 0.14
    h = W / 2
    box("Ground", (60, 60, 0.1), mat("ground", color="#D9CFC3"), loc=(0, 0, -0.2), coll=c)
    box("Floor", (W + 0.3, W + 0.3, 0.12), M("floor"), loc=(0, 0, -0.06), coll=c, bevel=0.02)
    # floor boards (thin lines)
    lm = mat("board_line", color="#B48E6C")
    for i in range(1, 9):
        box(f"Board{i}", (0.012, W + 0.3, 0.004), lm, loc=(-h - 0.15 + i * (W + 0.3) / 9, 0, 0.001), coll=c)
    # left wall (solid)
    box("WallLeft", (T, W + 0.3, H), M("wall_side"), loc=(-h - T / 2, 0, H / 2), coll=c)
    box("SkirtLeft", (0.03, W, 0.1), M("trim"), loc=(-h + 0.015, 0, 0.05), coll=c)
    # back wall with window opening x[-1.1,0.2] z[0.95,2.15]
    wx0, wx1, wz0, wz1 = -1.15, 0.15, 0.95, 2.15
    y = h + T / 2
    box("WallBack_L", (wx0 + h + 0.15, T, H), M("wall_back"), loc=((-h - 0.15 + wx0) / 2, y, H / 2), coll=c)
    box("WallBack_R", (h - wx1, T, H), M("wall_back"), loc=((wx1 + h) / 2, y, H / 2), coll=c)
    box("WallBack_B", (wx1 - wx0, T, wz0), M("wall_back"), loc=((wx0 + wx1) / 2, y, wz0 / 2), coll=c)
    box("WallBack_T", (wx1 - wx0, T, H - wz1), M("wall_back"), loc=((wx0 + wx1) / 2, y, (H + wz1) / 2), coll=c)
    box("SkirtBack", (W, 0.03, 0.1), M("trim"), loc=(0, h - 0.015, 0.05), coll=c)
    # window frame + mullions + glass + sill
    wf = M("window_frame")
    cx, cz, ww, wh = (wx0 + wx1) / 2, (wz0 + wz1) / 2, wx1 - wx0, wz1 - wz0
    for nm, sz, lc in (("WinTop", (ww + 0.1, 0.18, 0.06), (cx, y, wz1)), ("WinBot", (ww + 0.1, 0.18, 0.06), (cx, y, wz0)),
                       ("WinL", (0.06, 0.18, wh), (wx0, y, cz)), ("WinR", (0.06, 0.18, wh), (wx1, y, cz)),
                       ("WinMidV", (0.035, 0.05, wh), (cx, y, cz)), ("WinMidH", (ww, 0.05, 0.035), (cx, y, cz))):
        box(nm, sz, wf, loc=lc, coll=c)
    box("Sill", (ww + 0.25, 0.26, 0.05), wf, loc=(cx, h - 0.05, wz0 - 0.03), coll=c, bevel=0.01)
    g = mat("glass", rough=0.05, spec=0.6, emit=0.55)
    box("Glass", (ww, 0.01, wh), g, loc=(cx, y + 0.03, cz), coll=c)
    for s in (-1, 1):
        box(f"Curtain{s}", (0.32, 0.06, 1.75), M("curtain"), loc=(cx + s * (ww / 2 + 0.2), h - 0.08, 1.48), coll=c, bevel=0.025)
    cyl("CurtainRod", 0.015, ww + 1.0, M("desk_leg"), 8, loc=(cx, h - 0.08, 2.38), rot=(0, 90, 0), coll=c)
    sphere("Cactus", 0.06, M("leaf"), 10, 8, loc=(cx + 0.35, h - 0.06, wz0 + 0.1), scale=(1, 1, 1.6), coll=c)
    cyl("CactusPot", 0.055, 0.08, M("plant_pot"), 10, loc=(cx + 0.35, h - 0.06, wz0 + 0.04), coll=c)

    # desk on left wall
    dx0, dx1, dy, dh = -h, -h + 0.66, 1.2, 0.73
    box("DeskTop", (dx1 - dx0, dy, 0.035), M("desk"), loc=((dx0 + dx1) / 2, 0, dh), coll=c, bevel=0.008)
    for i, (lx, ly) in enumerate(((dx0 + 0.05, -dy / 2 + 0.05), (dx0 + 0.05, dy / 2 - 0.05),
                                  (dx1 - 0.05, -dy / 2 + 0.05), (dx1 - 0.05, dy / 2 - 0.05))):
        box(f"DeskLeg{i}", (0.035, 0.035, dh), M("desk_leg"), loc=(lx, ly, dh / 2), coll=c)
    # laptop (screen faces +X towards the user)
    lp = M("laptop")
    lap = empty("Laptop", loc=(-1.86, 0.0, dh + 0.018), coll=c)
    box("LaptopBase", (0.25, 0.36, 0.018), lp, lap, (0, 0, 0), bevel=0.006, coll=c)
    box("LaptopKeys", (0.12, 0.3, 0.004), mat("keys", color="#5B616C"), lap, (-0.03, 0, 0.01), coll=c)
    hinge = empty("LaptopHinge", lap, (-0.12, 0, 0.01), rot=(0, -16, 0), coll=c)
    box("LaptopLid", (0.014, 0.36, 0.24), lp, hinge, (0, 0, 0.12), bevel=0.004, coll=c)
    if screen_img:
        quad("LaptopScreen", 0.33, 0.215, image_mat("M_Screen", screen_img, emit=1.6), hinge,
             loc=(0.0075, 0, 0.12), rot=FACE_POS_X, coll=c)
    # desk props
    cyl("Mug", 0.04, 0.09, M("cup"), 14, loc=(-1.72, -0.5, dh + 0.06), coll=c)
    lamp = empty("DeskLamp", loc=(-2.1, 0.45, dh + 0.02), coll=c)
    cyl("LampBase", 0.07, 0.025, M("lamp"), 14, parent=lamp, coll=c)
    cyl("LampArm", 0.012, 0.36, M("desk_leg"), 8, parent=lamp, loc=(0.03, 0, 0.18), rot=(0, 12, 0), coll=c)
    cyl("LampShade", 0.05, 0.12, M("lamp"), 14, r2=0.09, parent=lamp, loc=(0.1, 0, 0.36), rot=(0, 125, 0), coll=c)
    for i, col in enumerate(("book1", "book3", "book2")):
        box(f"DeskBook{i}", (0.2, 0.15, 0.03), M(col), loc=(-2.05, -0.4, dh + 0.035 + i * 0.032), rot=(0, 0, i * 7), coll=c, bevel=0.004)
    # posters on left wall
    for i, (img, wpx, hpx, py) in enumerate(poster_imgs):
        ph = 0.62 if hpx > wpx else 0.42
        pw = ph * wpx / hpx
        quad(f"Poster{i}", pw, ph, image_mat(f"M_Poster{i}", img, emit=0.0), loc=(-h + 0.006, py, 1.55 + (0.08 if i == 0 else -0.02)),
             rot=FACE_POS_X, coll=c)

    # gaming/office chair (swivels about its pivot)
    ch = empty("Chair", loc=(-1.1, 0, 0), rot=(0, 0, -90), coll=c, size=0.3)
    cm, cs = M("chair"), M("chair_seat")
    box("ChairSeat", (0.48, 0.46, 0.08), cs, ch, (0, 0.02, 0.37), bevel=0.03, coll=c)
    box("ChairBack", (0.44, 0.07, 0.56), cs, ch, (0, 0.26, 0.72), rot=(-8, 0, 0), bevel=0.03, coll=c)
    cyl("ChairPole", 0.025, 0.3, cm, 10, parent=ch, loc=(0, 0.02, 0.18), coll=c)
    for i in range(5):
        a = i * 72 * D2R
        box(f"ChairFoot{i}", (0.04, 0.26, 0.03), cm, ch, (math.sin(a) * 0.13, 0.02 + math.cos(a) * 0.13, 0.04), rot=(0, 0, -i * 72), coll=c)
        sphere(f"ChairWheel{i}", 0.025, cm, 8, 6, parent=ch, loc=(math.sin(a) * 0.25, 0.02 + math.cos(a) * 0.25, 0.025), coll=c)

    # bed along back-right
    bx, by = 1.35, 1.15
    box("BedFrame", (1.6, 2.1, 0.28), M("bed_frame"), loc=(bx, by - 0.02, 0.14), coll=c, bevel=0.02)
    box("Headboard", (1.6, 0.08, 0.85), M("bed_frame"), loc=(bx, h - 0.06, 0.43), coll=c, bevel=0.02)
    box("Mattress", (1.5, 2.0, 0.2), M("mattress"), loc=(bx, by - 0.02, 0.38), coll=c, bevel=0.06)
    box("Blanket", (1.56, 1.35, 0.06), M("blanket"), loc=(bx, by - 0.36, 0.48), rot=(0, 0, 1.5), coll=c, bevel=0.03)
    box("BlanketFold", (1.56, 0.18, 0.08), mat("blanket_fold", color="#E7A898"), loc=(bx, by + 0.3, 0.5), coll=c, bevel=0.035)
    box("Pillow", (0.75, 0.38, 0.13), M("pillow"), loc=(bx, h - 0.33, 0.53), rot=(8, 0, 3), coll=c, bevel=0.06)
    # nightstand-ish crate with alarm clock
    box("Crate", (0.42, 0.38, 0.44), M("shelf"), loc=(0.3, h - 0.26, 0.22), coll=c, bevel=0.015)
    box("Clock", (0.14, 0.07, 0.1), mat("clock", color="#F2F0EA"), loc=(0.3, h - 0.3, 0.5), coll=c, bevel=0.02)
    # wall shelf with books (back wall, right)
    box("Shelf", (0.9, 0.22, 0.03), M("shelf"), loc=(1.35, h - 0.11, 1.75), coll=c, bevel=0.005)
    x = 0.98
    for i, (col, bw, bh) in enumerate((("book1", 0.06, 0.26), ("book2", 0.05, 0.22), ("book3", 0.07, 0.28),
                                       ("book4", 0.05, 0.2), ("book2", 0.06, 0.24))):
        box(f"Book{i}", (bw, 0.17, bh), M(col), loc=(x, h - 0.12, 1.765 + bh / 2), coll=c, bevel=0.004)
        x += bw + 0.012
    sphere("ShelfBall", 0.07, mat("ball", color="#E8C25A"), 12, 8, loc=(1.62, h - 0.12, 1.835), coll=c)
    # rug
    cyl("Rug", 0.95, 0.012, M("rug"), 40, loc=(0.1, -0.35, 0.006), scale=(1.25, 1, 1), coll=c, smooth=True)
    # plant in front-left corner
    cyl("Pot", 0.17, 0.32, M("plant_pot"), 14, r2=0.13, loc=(-1.9, -1.8, 0.16), rot=(180, 0, 0), coll=c)
    for i in range(6):
        a = i * 60 * D2R
        sphere(f"Leaf{i}", 0.13, M("leaf"), 10, 6, loc=(-1.9 + math.cos(a) * 0.12, -1.8 + math.sin(a) * 0.12, 0.48 + (i % 2) * 0.12),
               scale=(0.7, 0.7, 1.4), rot=(math.sin(a) * 25, -math.cos(a) * 25, 0), coll=c)
    # bin + a crumpled paper or two
    cyl("Bin", 0.13, 0.32, M("bin"), 14, r2=0.15, loc=(-2.0, 0.85, 0.16), coll=c)
    for i, (px, py) in enumerate(((-1.62, 0.95), (-1.45, 0.62))):
        sphere(f"Paper{i}", 0.04, mat("paper", color="#F7F5F0"), 6, 4, loc=(px, py, 0.035), coll=c, smooth=False)
    return c


# ---------------------------------------------------------- scene helpers ----
def setup_render(scene=None, res=(1080, 1920), fps=30, samples=24, pct=100):
    s = scene or bpy.context.scene
    s.render.engine = "BLENDER_EEVEE"
    s.render.resolution_x, s.render.resolution_y = res
    s.render.resolution_percentage = pct
    s.render.fps = fps
    for attr, val in (("taa_render_samples", samples), ("use_shadows", True), ("shadow_ray_count", 2),
                      ("shadow_step_count", 6), ("use_raytracing", False),
                      ("fast_gi_method", "GLOBAL_ILLUMINATION"), ("use_fast_gi", True),
                      ("horizon_quality", 0.5), ("fast_gi_distance", 1.5)):
        try:
            setattr(s.eevee, attr, val)
        except Exception as e:
            print("eevee setting skipped:", attr, e)
    s.view_settings.view_transform = "AgX"
    try:
        s.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass
    s.render.film_transparent = False
    s.render.image_settings.file_format = "PNG"


def world(color="#BFD3E6", strength=0.9, backdrop="#EFE3D3", backdrop_strength=1.0):
    """World light = `color`; what the camera sees behind the set = flat pastel `backdrop`."""
    w = bpy.data.worlds.get("LARP_World") or bpy.data.worlds.new("LARP_World")
    bpy.context.scene.world = w
    if w.node_tree is None:
        try:
            w.use_nodes = True
        except Exception:
            pass
    nt = w.node_tree
    bg = nt.nodes.get("Background")
    bg.inputs[0].default_value = (*hex2lin(color), 1)
    bg.inputs[1].default_value = strength
    if backdrop:
        bd = nt.nodes.new("ShaderNodeBackground")
        bd.inputs[0].default_value = (*hex2lin(backdrop), 1)
        bd.inputs[1].default_value = backdrop_strength
        lp = nt.nodes.new("ShaderNodeLightPath")
        mx = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(lp.outputs["Is Camera Ray"], mx.inputs[0])
        nt.links.new(bg.outputs[0], mx.inputs[1])
        nt.links.new(bd.outputs[0], mx.inputs[2])
        out = nt.nodes.get("World Output")
        nt.links.new(mx.outputs[0], out.inputs[0])
    return w


def sun(direction=(-0.55, 0.45, -0.7), energy=3.6, color="#FFF0DC", angle=4.0, name="Sun"):
    ld = bpy.data.lights.new(name, "SUN")
    ld.energy = energy
    ld.color = hex2lin(color)
    ld.angle = angle * D2R
    ob = bpy.data.objects.new(name, ld)
    bpy.context.scene.collection.objects.link(ob)
    ob.rotation_euler = Vector(direction).normalized().to_track_quat("-Z", "Y").to_euler()
    return ob


def area(name, loc, target, energy=60, size=2.0, color="#FFE7CC"):
    ld = bpy.data.lights.new(name, "AREA")
    ld.energy, ld.size, ld.color = energy, size, hex2lin(color)
    ob = bpy.data.objects.new(name, ld)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return ob


def camera(name="Cam", lens=30):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.sensor_fit = "VERTICAL"
    cd.sensor_height = 36
    ob = bpy.data.objects.new(name, cd)
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.scene.camera = ob
    tgt = empty(name + "_Target", size=0.2)
    con = ob.constraints.new("TRACK_TO")
    con.target = tgt
    con.track_axis = "TRACK_NEGATIVE_Z"
    con.up_axis = "UP_Y"
    return ob, tgt


def key_loc(ob, frame, loc, interp=None):
    ob.location = loc
    ob.keyframe_insert("location", frame=frame)
    _apply_interp(ob, "location", frame)


_INTERP = [None]


def fcurves_of(idb):
    ad = getattr(idb, "animation_data", None)
    act = ad.action if ad else None
    if not act:
        return []
    try:
        return list(act.fcurves)
    except AttributeError:
        pass
    out = []
    for layer in act.layers:
        for strip in layer.strips:
            for cb in strip.channelbags:
                out += list(cb.fcurves)
    return out


def set_interp_all(idb, kind="CONSTANT"):
    for fc in fcurves_of(idb):
        for kp in fc.keyframe_points:
            kp.interpolation = kind


def _apply_interp(owner, prop, frame):
    kind = _INTERP[0]
    if not kind:
        return
    idb = getattr(owner, "id_data", owner)
    for fc in fcurves_of(idb):
        if fc.data_path.endswith(prop):
            for kp in fc.keyframe_points:
                if abs(kp.co[0] - frame) < 0.01:
                    kp.interpolation = kind


class interp:
    """with interp('LINEAR'): keyframes inserted via key_* helpers inside use that interpolation."""
    def __init__(self, kind):
        self.kind = kind

    def __enter__(self):
        self.old = _INTERP[0]
        _INTERP[0] = self.kind

    def __exit__(self, *a):
        _INTERP[0] = self.old


def key_prop(owner, prop, frame, value):
    setattr(owner, prop, value)
    owner.keyframe_insert(prop, frame=frame)
    _apply_interp(owner, prop, frame)


def key_hide(ob, frames_visible, total=10000):
    """frames_visible = list of (start, end) ranges where ob renders (inclusive)."""
    with interp("CONSTANT"):
        ob.hide_render = True; ob.hide_viewport = True
        ob.keyframe_insert("hide_render", frame=-100); ob.keyframe_insert("hide_viewport", frame=-100)
        for a, b in frames_visible:
            ob.hide_render = False; ob.hide_viewport = False
            ob.keyframe_insert("hide_render", frame=a); ob.keyframe_insert("hide_viewport", frame=a)
            ob.hide_render = True; ob.hide_viewport = True
            ob.keyframe_insert("hide_render", frame=b + 1); ob.keyframe_insert("hide_viewport", frame=b + 1)


def cut_to(cam, frame, scene=None):
    s = scene or bpy.context.scene
    m = s.timeline_markers.new(cam.name + f"_{frame}", frame=frame)
    m.camera = cam
    return m


def seq_mat(name, first_frame_path, n_frames, emit=1.4):
    """Material showing an image SEQUENCE (frame_0001.png...) - animated screens."""
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    nt, b = _bsdf(m)
    tex = nt.nodes.new("ShaderNodeTexImage")
    img = bpy.data.images.load(first_frame_path)
    img.source = "SEQUENCE"
    tex.image = img
    iu = tex.image_user
    iu.frame_duration = n_frames
    iu.frame_start = 1
    iu.frame_offset = 0
    iu.use_auto_refresh = True
    iu.use_cyclic = False
    nt.links.new(tex.outputs["Color"], b.inputs["Base Color"])
    nt.links.new(tex.outputs["Color"], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = emit
    b.inputs["Roughness"].default_value = 0.4
    return m


def world_gradient(light="#BFD3E6", strength=0.6, stops=(("#F3C9A0", 0.0), ("#C9A3C2", 0.25), ("#7F8FB8", 0.6)),
                   backdrop_strength=1.0):
    """Lighting colour + camera-only vertical gradient backdrop (by view elevation)."""
    w = bpy.data.worlds.new("LARP_WorldGrad")
    bpy.context.scene.world = w
    if w.node_tree is None:
        try:
            w.use_nodes = True
        except Exception:
            pass
    nt = w.node_tree
    bg = nt.nodes.get("Background")
    bg.inputs[0].default_value = (*hex2lin(light), 1)
    bg.inputs[1].default_value = strength
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = stops[0][1], (*hex2lin(stops[0][0]), 1)
    els[1].position, els[1].color = stops[-1][1], (*hex2lin(stops[-1][0]), 1)
    for hx, pos in stops[1:-1]:
        e = els.new(pos); e.color = (*hex2lin(hx), 1)
    nt.links.new(sep.outputs["Z"], ramp.inputs[0])
    bd = nt.nodes.new("ShaderNodeBackground")
    nt.links.new(ramp.outputs[0], bd.inputs[0])
    bd.inputs[1].default_value = backdrop_strength
    lp = nt.nodes.new("ShaderNodeLightPath")
    mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Camera Ray"], mx.inputs[0])
    nt.links.new(bg.outputs[0], mx.inputs[1])
    nt.links.new(bd.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], nt.nodes.get("World Output").inputs[0])
    return w, bg, bd


def key_rot(ob, frame, rot_deg):
    ob.rotation_euler = [a * D2R for a in rot_deg]
    ob.keyframe_insert("rotation_euler", frame=frame)
    _apply_interp(ob, "rotation_euler", frame)


def move_collection(coll, offset):
    for ob in coll.all_objects:
        if ob.parent is None:
            ob.location = Vector(ob.location) + Vector(offset)


def set_mat(obname, m):
    ob = bpy.data.objects[obname]
    ob.data.materials.clear()
    ob.data.materials.append(m)


def clear_scene():
    bpy.context.scene.timeline_markers.clear()
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    for coll in list(bpy.data.collections):
        bpy.data.collections.remove(coll)
    for blocks in (bpy.data.meshes, bpy.data.materials, bpy.data.lights, bpy.data.cameras, bpy.data.images):
        for b in list(blocks):
            blocks.remove(b)
