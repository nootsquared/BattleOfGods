"""Decimate raw museum scans to a workable density and render contact sheets. args after --: src out"""
import sys; sys.path.insert(0, r"C:\BattleOfGods\Art\scripts")
from kit import *
src, out = sys.argv[sys.argv.index("--")+1:][:2]; reset()
(bpy.ops.wm.stl_import if src.lower().endswith("stl") else bpy.ops.wm.obj_import)(filepath=src)
ob = max((o for o in bpy.data.objects if o.type == 'MESH'), key=lambda o: len(o.data.polygons)); raw = len(ob.data.polygons)
bpy.context.view_layer.objects.active = ob; ob.select_set(True); bpy.ops.object.transform_apply()
m = ob.modifiers.new("d", "DECIMATE"); m.ratio = min(1, 260000/raw); apply_mods(ob)
c = np.zeros(len(ob.data.vertices)*3); ob.data.vertices.foreach_get("co", c); c = c.reshape(-1, 3); lo, hi = c.min(0), c.max(0); s = 1/max(hi-lo)
c = (c-(lo+hi)/2)*s; ob.data.vertices.foreach_set("co", c.ravel()); ob.data.update(); ob.name = out; ob.data.materials.clear()
print(out, "raw", raw, "size", hi-lo)
bpy.ops.wm.save_as_mainfile(filepath=ART+rf"\blend\scan_{out}.blend")
from preview import stage, shot
stage((420, 420)); bpy.context.scene.world.node_tree.nodes["Background"].inputs[1].default_value = .6
for i, d in enumerate([(0, -2.2, 0), (2.2, 0, 0), (0, 0, 2.2)]): shot(ART+rf"\previews\scan_{out}_{i}.png", d, (0, 0, 0), 60)
