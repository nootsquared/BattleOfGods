"""npz meshes -> fbx. blender -b -P plants_bl.py (names in env PL, default all)"""
import sys,os,glob; sys.path[:0]=[r"C:\BattleOfGods\Art\map"]
from bl_b import *
S=r"C:\BattleOfGods\Art\map\blend\plants"; names=os.environ.get("PL","").split() or [os.path.basename(f)[:-4] for f in glob.glob(S+r"\*.npz")]
for n in names:
    reset(); z=np.load(f"{S}\\{n}.npz"); V,F=z["V"],z["F"]; me=bpy.data.meshes.new(n); k=len(F)
    me.vertices.add(len(V)); me.vertices.foreach_set("co",V.astype('f4').ravel()); me.loops.add(k*3); me.loops.foreach_set("vertex_index",F.astype('i4').ravel()); me.polygons.add(k); me.polygons.foreach_set("loop_start",np.arange(k,dtype='i4')*3); me.polygons.foreach_set("material_index",z["m"].astype('i4'))
    me.polygons.foreach_set("use_smooth",np.ones(k,bool)); uv=me.uv_layers.new(name="UVMap"); uv.data.foreach_set("uv",z["T"][F.ravel()].astype('f4').ravel())
    ca=me.color_attributes.new("Mask",'FLOAT_COLOR','CORNER'); ca.data.foreach_set("color",z["C"][F.ravel()].astype('f4').ravel()); me.color_attributes.active_color=ca; me.update()
    for s in z["slots"]: me.materials.append(mat(str(s),(.3,.5,.2)))
    me.normals_split_custom_set_from_vertices(z["N"].astype('f4')); o=bpy.data.objects.new(n,me); bpy.context.scene.collection.objects.link(o); out(o)
