"""Export per-frame 2D screen positions of named objects (for overlay labels).
usage: python3 lib/project_points.py file.blend out.json Obj1 Obj2 ..."""
import sys, json, bpy
from bpy_extras.object_utils import world_to_camera_view

blend, out, names = sys.argv[1], sys.argv[2], sys.argv[3:]
bpy.ops.wm.open_mainfile(filepath=blend)
s = bpy.context.scene
res = {n: [] for n in names}
for f in range(s.frame_start, s.frame_end + 1):
    s.frame_set(f)
    for n in names:
        ob = bpy.data.objects[n]
        co = world_to_camera_view(s, s.camera, ob.matrix_world.translation)
        res[n].append((co.x, 1 - co.y, co.z))  # x,y in 0..1 from top-left
json.dump(res, open(out, "w"))
print("wrote", out)
