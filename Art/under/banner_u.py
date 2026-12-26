"""the banner of the halls below: hangs on its own wind, and the fringe goes where the cloth goes"""
import sys; sys.path[:0]=[r"C:\BattleOfGods\Art\scripts"]; import props; from props import *
reset(); banner("SM_U_Banner",2.0,6.0,8); o=bpy.data.objects["SM_U_Banner"]; me=o.data; G=[i for i,m in enumerate(me.materials) if m and m.name.startswith("Gold")]; me.materials.append(mat("Fringe",(.8,.5,.1))); fr=len(me.materials)-1; u=me.uv_layers.active or me.uv_layers.new(name="UVMap"); n=0
zmin=lambda p:min(me.vertices[v].co.z for v in p.vertices)
for p in me.polygons:
    if p.material_index in G and zmin(p)<-3.: 
        p.material_index=fr; n+=1
        for l in p.loop_indices: u.data[l].uv=(.4995,.6818)
print("FRINGE",n,[m.name for m in me.materials])
for x in bpy.data.objects: x.select_set(x==o)
bpy.context.view_layer.objects.active=o
bpy.ops.export_scene.fbx(filepath=r"C:\BattleOfGods\Art\under\fbx\SM_U_Banner.fbx",use_selection=True,object_types={'MESH'},colors_type='LINEAR',mesh_smooth_type='FACE',use_tspace=False,axis_forward='X',axis_up='Z',apply_unit_scale=True,add_leaf_bones=False); print("OUT",[round(v,2) for v in o.dimensions])
