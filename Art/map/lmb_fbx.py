"""npz -> fbx for the engine. env LMB = names, or everything that is newer than its fbx"""
import sys; sys.path.insert(0,r"C:\BattleOfGods\Art\map")
from bl_b import *
import glob
W=r"C:\BattleOfGods\Art\map\blend\lmb"; F=r"C:\BattleOfGods\Art\map\fbx"; L=[]
names=os.environ.get("LMB","").split() or [os.path.basename(f)[:-4] for f in glob.glob(W+r"\SM_Lm_*.npz") if not os.path.exists(F+"\\"+os.path.basename(f)[:-4]+".fbx") or os.path.getmtime(f)>os.path.getmtime(F+"\\"+os.path.basename(f)[:-4]+".fbx")]
for n in names:
    reset(); d=np.load(rf"{W}\{n}.npz",allow_pickle=True); P,T=d['P'],d['T']; me=bpy.data.meshes.new(n); me.vertices.add(len(P)); me.vertices.foreach_set("co",P.ravel()); me.loops.add(len(T)*3); me.loops.foreach_set("vertex_index",T.ravel()); me.polygons.add(len(T)); me.polygons.foreach_set("loop_start",np.arange(0,len(T)*3,3)); me.update(calc_edges=True)
    for k in d['names']: me.materials.append(bpy.data.materials.new(str(k)))
    me.polygons.foreach_set("material_index",d['slot']); me.polygons.foreach_set("use_smooth",np.ones(len(T),bool)); q=T.ravel()
    a=me.uv_layers.new(name="UVMap"); uv=np.stack([P[q,0]+P[q,1],P[q,2]],1); a.data.foreach_set("uv",uv.astype('f4').ravel()); b=me.uv_layers.new(name="UV1"); b.data.foreach_set("uv",d['uv1'][q].astype('f4').ravel())
    c=me.color_attributes.new("Mask",'BYTE_COLOR','POINT'); c.data.foreach_set("color",d['col'].astype('f4').ravel()); me.color_attributes.active_color=c
    ob=bpy.data.objects.new(n,me); bpy.context.scene.collection.objects.link(ob); me.validate(); me.set_sharp_from_angle(angle=math.radians(52)); L.append(n); out(ob)
open(r"C:\BattleOfGods\Art\map\out\lmb_do.txt","a").write(" ".join(L)+" ")
