"""blender: final arrays -> fbx. names after --"""
import sys; sys.path[:0]=[r"C:\BattleOfGods\Art\map"]; from bl_b import *
W=r"C:\BattleOfGods\Art\map\blend\giant"; reset()
for n in os.environ["PARTS"].split(","):
    d=np.load(rf"{W}\{n}.npz"); P,Q,c=d["P"],d["Q"],d["col"]; me=bpy.data.meshes.new(n); k=Q.shape[1]; keep=np.ones(Q.shape,bool)
    for i in range(k): keep[:,i]&=Q[:,i]!=Q[:,(i+1)%k]
    cnt=keep.sum(1); q=Q[keep]; me.vertices.add(len(P)); me.vertices.foreach_set("co",P.ravel()); me.loops.add(len(q)); me.loops.foreach_set("vertex_index",q); me.polygons.add(len(Q)); me.polygons.foreach_set("loop_start",np.r_[0,np.cumsum(cnt)[:-1]]); me.update(calc_edges=True); me.polygons.foreach_set("use_smooth",np.ones(len(Q),bool))
    a=me.color_attributes.new("Mask","BYTE_COLOR","POINT"); a.data.foreach_set("color",c.ravel()); me.color_attributes.active_color=a
    ms=str(d["mat"]).split(","); [me.materials.append(mat(m,(.7,.65,.5))) for m in ms]
    if "mi" in d.files: me.polygons.foreach_set("material_index",d["mi"])
    o=bpy.data.objects.new(n,me); bpy.context.scene.collection.objects.link(o); out(o); bpy.data.objects.remove(o)
