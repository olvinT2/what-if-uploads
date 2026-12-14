"""Shared scene runner. Each sN.py defines build() and FRAMES, then calls run(build, FRAMES, 'sN')."""
import sys, os, json, argparse
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "lib"))
import bpy
from bpy_extras.object_utils import world_to_camera_view
import larp_assets as A

TEXD = os.path.join(ROOT, "assets", "textures")
os.makedirs(TEXD, exist_ok=True)


def args():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", default="")
    ap.add_argument("--anim", action="store_true")
    ap.add_argument("--start", type=int, default=0)
    ap.add_argument("--end", type=int, default=0)
    ap.add_argument("--pct", type=int, default=50)
    ap.add_argument("--samples", type=int, default=3)
    a, _ = ap.parse_known_args()
    return a


def setup(frames, a):
    A.clear_scene()
    s = bpy.context.scene
    A.setup_render(s, samples=a.samples, pct=a.pct)
    for attr, val in (("use_fast_gi", False), ("shadow_resolution_scale", 0.5)):
        try:
            setattr(s.eevee, attr, val)
        except Exception:
            pass
    try:
        s.render.filter_size = 1.6
    except Exception:
        pass
    s.frame_start, s.frame_end = 1, frames
    return s


def anchors_export(scene, tag, names):
    res = {n: [] for n in names}
    for f in range(scene.frame_start, scene.frame_end + 1):
        scene.frame_set(f)
        cam = scene.camera
        for n in names:
            ob = bpy.data.objects.get(n)
            if ob is None:
                res[n].append(None); continue
            co = world_to_camera_view(scene, cam, ob.matrix_world.translation)
            res[n].append((round(co.x, 4), round(1 - co.y, 4), round(co.z, 3)))
    out = os.path.join(ROOT, "renders", tag)
    os.makedirs(out, exist_ok=True)
    json.dump(res, open(os.path.join(out, "anchors.json"), "w"))


def camera_for_frame(scene, f):
    """Marker-bound camera active at frame f."""
    cam = None
    best = -1e9
    for m in scene.timeline_markers:
        if m.camera and m.frame <= f and m.frame > best:
            best, cam = m.frame, m.camera
    return cam or scene.camera


def run(build, frames, tag, anchors=()):
    a = args()
    s = setup(frames, a)
    build(s)
    os.makedirs(os.path.join(ROOT, "blend"), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, "blend", f"{tag}.blend"))
    try:
        bpy.ops.file.make_paths_relative()
        bpy.ops.wm.save_mainfile()
    except Exception as e:
        print("relative paths:", e)
    # anchors (need per-frame active camera)
    if anchors:
        res = {n: [] for n in anchors}
        for f in range(1, frames + 1):
            s.frame_set(f)
            cam = camera_for_frame(s, f)
            for n in anchors:
                ob = bpy.data.objects.get(n)
                co = world_to_camera_view(s, cam, ob.matrix_world.translation)
                res[n].append((round(co.x, 4), round(1 - co.y, 4), round(co.z, 3)))
        out = os.path.join(ROOT, "renders", tag); os.makedirs(out, exist_ok=True)
        json.dump(res, open(os.path.join(out, "anchors.json"), "w"))
    out = os.path.join(ROOT, "renders", tag)
    os.makedirs(out, exist_ok=True)
    if a.stills:
        for f in [int(x) for x in a.stills.split(",")]:
            s.frame_set(f)
            s.camera = camera_for_frame(s, f)
            s.render.filepath = os.path.join(out, f"still_{f:04d}.png")
            bpy.ops.render.render(write_still=True)
    if a.anim:
        if a.start:
            s.frame_start = a.start
        if a.end:
            s.frame_end = a.end
        s.render.filepath = os.path.join(out, "f_")
        s.render.use_overwrite = False
        bpy.ops.render.render(animation=True)
