import sys; sys.path[:0]=[r"C:\BattleOfGods\Art\map",r"C:\BattleOfGods\Art\scripts"]; from bl_b import *
import glob
def outu(o):
    for x in bpy.data.objects: x.select_set(x==o)
    bpy.context.view_layer.objects.active=o
    bpy.ops.export_scene.fbx(filepath=rf"C:\BattleOfGods\Art\under\fbx\{o.name}.fbx",use_selection=True,object_types={'MESH'},colors_type='LINEAR',mesh_smooth_type='FACE',use_tspace=False,axis_forward='X',axis_up='Z',apply_unit_scale=True,add_leaf_bones=False); print("OUT",o.name,len(o.data.polygons),[round(v,1) for v in o.dimensions],[m.name for m in o.data.materials])
if __name__=="__main__":
    reset(); want=sys.argv[sys.argv.index("--")+1:]
    for n in want:
        z=np.load(rf"C:\BattleOfGods\Art\under\npz\{n}.npz"); V,F=z["V"],z["F"]; me=bpy.data.meshes.new(n); k=F.shape[1]; me.vertices.add(len(V)); me.vertices.foreach_set("co",V.ravel()); me.loops.add(len(F)*k); me.loops.foreach_set("vertex_index",F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set("loop_start",np.arange(len(F),dtype='i4')*k); me.polygons.foreach_set("use_smooth",np.full(len(F),bool(z["smooth"]))); me.materials.append(mat(str(z["mat"]),(.5,.5,.5))); me.update(calc_edges=True)
        L=np.empty(len(me.loops),'i4'); me.loops.foreach_get("vertex_index",L); u=me.uv_layers.new(name="UVMap")
        if len(z["uv"]): u.data.foreach_set("uv",z["uv"][L].astype('f4').ravel())
        if len(z["col"]): c=me.color_attributes.new("Mask","FLOAT_COLOR","POINT"); c.data.foreach_set("color",z["col"].ravel()); me.color_attributes.active_color=c
        o=bpy.data.objects.new(n,me); bpy.context.scene.collection.objects.link(o)
        if n in("SM_U_Wall","SM_U_Ledge"): me.set_sharp_from_angle(angle=math.radians(33))
        outu(o)
