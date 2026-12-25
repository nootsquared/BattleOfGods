import sys; sys.path.insert(0, r"C:\BattleOfGods\Art\scripts")
from kit import *
import re
# The ring was modelled as 48 bays round a 144 m floor. It is laid out as 64 bays round a 240 m floor (a whole Valorant map fits inside):
# each bay is bent to the wider circle, the wall grows 1.25x, seats and steps keep their human size.
def grow(o):
    n = o.name; wall = re.match(r"SM_(Wall|Pilaster|Face)", n); stand = re.match(r"SM_(Tier|Podium|Upper|Walk$|Balustrade)", n)
    if not (wall or stand): return
    assert o.matrix_world.is_identity or max(abs(c) for c in o.matrix_world.translation) < 1e-6, n
    v = np.empty(len(o.data.vertices)*3, 'f'); o.data.vertices.foreach_get("co", v); v = v.reshape(-1, 3).astype('f8'); r = np.hypot(v[:, 0], v[:, 1]); a = np.arctan2(v[:, 1], v[:, 0]); assert r.min() > 50 and abs(a).max() < .3, (n, r.min(), abs(a).max())
    r2 = np.where((r < 78.6) | bool(wall), r*1.25+30, r+49.65); a = a*.75; v = np.stack([r2*np.cos(a), r2*np.sin(a), v[:, 2]*(1.25 if wall else 1)], 1).astype('f'); o.data.vertices.foreach_set("co", v.ravel()); o.data.update(); print("GROW", n, round(r2.min(), 1), round(r2.max(), 1), "z", round(float(v[:, 2].max()), 1))
for f in sys.argv[sys.argv.index("--")+1:]:
    bpy.ops.wm.open_mainfile(filepath=ART+rf"\blend\{f}.blend")
    for o in [o for o in bpy.data.objects if o.name.startswith("SM_")]:
        grow(o)
        for x in bpy.data.objects: x.select_set(x == o)
        bpy.context.view_layer.objects.active = o
        if not o.data.uv_layers:                                   # box UVs, 1 unit = 4 m, mostly unused: textures are projected in the material
            l = o.data.uv_layers.new(name="UVMap"); 
            for p in o.data.polygons:
                n = p.normal; a = max(range(3), key=lambda i: abs(n[i])); ax = [i for i in range(3) if i != a]
                for li in p.loop_indices: c = o.data.vertices[o.data.loops[li].vertex_index].co; l.data[li].uv = (c[ax[0]]/4, c[ax[1]]/4)
        bpy.ops.export_scene.fbx(filepath=ART+rf"\export\{o.name}.fbx", use_selection=True, object_types={'MESH'}, colors_type='LINEAR', mesh_smooth_type='FACE', use_tspace=False, axis_forward='X', axis_up='Z', apply_unit_scale=True, add_leaf_bones=False)
        print("EXP", o.name, [m.name for m in o.data.materials])
