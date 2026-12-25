import sys; sys.path.insert(0, r"C:\BattleOfGods\Art\scripts")
import bpy, math, numpy as np
from faces import SPEC, ART
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; i = 0
for key, (f, rot, *_ ) in SPEC.items():
    with bpy.data.libraries.load(ART+rf"\blend\scan_{f}.blend") as (a, b): b.objects = [n for n in a.objects if n == f]
    me = b.objects[0].data; c = np.zeros(len(me.vertices)*3); me.vertices.foreach_get("co", c); c = c.reshape(-1, 3); r = math.radians(rot+180); R = np.array([[math.cos(r), -math.sin(r)], [math.sin(r), math.cos(r)]]); c[:, :2] = c[:, :2] @ R.T
    print("HEAD", key, c.min(0).round(3), c.max(0).round(3)); lo, hi = c.min(0), c.max(0); s = 1/(hi[2]-lo[2])
    for v in (0, 1):
        q = (c-(lo+hi)/2)*s
        if v: q = np.stack([q[:, 1], -q[:, 0], q[:, 2]], 1)
        m2 = me.copy(); q = q+np.array([i*1.15, 0, -v*1.12]); m2.vertices.foreach_set("co", q.ravel()); m2.update(); o = bpy.data.objects.new("h", m2); sc.collection.objects.link(o); m2.materials.clear()
    for t in range(11):                                       # height ruler in tenths of the scan's height
        bpy.ops.mesh.primitive_cube_add(size=1, location=(i*1.15, .9, -.5+t/10)); bpy.context.object.scale = (1.1, .004, .003 if t != 5 else .008)
    i += 1
cam = bpy.data.cameras.new("c"); cam.type = 'ORTHO'; cam.ortho_scale = 4.7; o = bpy.data.objects.new("c", cam); sc.collection.objects.link(o); o.location = (1.72, 8, -.56); o.rotation_euler = (math.pi/2, 0, math.pi); sc.camera = o
sc.render.engine = 'BLENDER_WORKBENCH'; sc.display.shading.show_cavity = True; sc.render.resolution_x = 1900; sc.render.resolution_y = 980; sc.render.filepath = r"C:\BattleOfGods\Art\previews\_heads.png"; bpy.ops.render.render(write_still=True)
