import sys; sys.path[:0]=[r"C:\BattleOfGods\Art\map"]; from bl_b import *
import glob
reset()
for f in sorted(glob.glob(r"C:\BattleOfGods\Art\map\blend\SM_B_*.npz")):
    z=np.load(f); V,F=z["V"],z["F"]; n=f.split("\\")[-1][:-4]; me=bpy.data.meshes.new(n); k=F.shape[1]; me.vertices.add(len(V)); me.vertices.foreach_set("co",V.ravel()); me.loops.add(len(F)*k); me.loops.foreach_set("vertex_index",F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set("loop_start",np.arange(len(F),dtype='i4')*k); me.polygons.foreach_set("use_smooth",np.full(len(F),bool(z["smooth"])))
    me.materials.append(mat(str(z["mat"]),(.5,.5,.5))); me.update(calc_edges=True); me.validate()
    if len(z["col"]): c=me.color_attributes.new("Col","FLOAT_COLOR","POINT"); c.data.foreach_set("color",z["col"].ravel()); me.color_attributes.active_color=c
    o=bpy.data.objects.new(n,me); bpy.context.scene.collection.objects.link(o); out(o)
