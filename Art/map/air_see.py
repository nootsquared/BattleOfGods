import bpy, sys, numpy as np, math
bpy.ops.wm.open_mainfile(filepath=r"C:\BattleOfGods\Art\map\blend\air.blend"); sc=bpy.context.scene
N=["SM_AirFinch","SM_AirDove","SM_AirCrow","SM_AirGull","SM_AirEagle","SM_AirHeron","SM_AirButterfly","SM_AirDragonfly","SM_AirBee","SM_AirKoi","SM_AirFeather","SM_FallLip"]
for o in list(bpy.data.objects):
    if o.name not in N: bpy.data.objects.remove(o)
for i,n in enumerate(N):
    o=bpy.data.objects[n]; 
    if n in("SM_FallLip",): bpy.data.objects.remove(o); continue
    o.data.materials.clear(); k=1/max(o.dimensions)*.9; me=o.data; u1=np.zeros(len(me.loops)*2,'f'); u2=u1.copy(); me.uv_layers["U1"].data.foreach_get("uv",u1); me.uv_layers["U2"].data.foreach_get("uv",u2); L=np.empty(len(me.loops),'i'); me.loops.foreach_get("vertex_index",L)
    o.location=(i%6*1.5,0,-(i//6)*3); o.scale=(k,)*3; p=o.copy(); p.data=me.copy(); bpy.context.scene.collection.objects.link(p); p.location.z-=1.4; c=np.empty(len(me.vertices)*3,'f'); p.data.vertices.foreach_get("co",c); c=c.reshape(-1,3); d=np.zeros_like(c); d[L,:2]=u1.reshape(-1,2); d[L,2]=u2.reshape(-1,2)[:,0]; c+=d; p.data.vertices.foreach_set("co",c.ravel()); 
    if n not in("SM_AirKoi","SM_AirBee","SM_AirFeather"): kk=1/max(c.max(0)-c.min(0)); p.scale=(kk,)*3
cam=bpy.data.cameras.new("c"); cam.type="ORTHO"; cam.ortho_scale=9.4; co=bpy.data.objects.new("c",cam); sc.collection.objects.link(co); co.location=(3.75+6,-12,-1.9+7); co.rotation_euler=(math.radians(61),0,math.radians(27)); sc.camera=co
sc.render.engine="BLENDER_WORKBENCH"; sc.display.shading.light="STUDIO"; sc.display.shading.color_type="VERTEX"; sc.display.shading.show_object_outline=True; sc.display.shading.show_backface_culling=False; sc.render.resolution_x=1500; sc.render.resolution_y=1000; sc.render.filepath=r"C:\BattleOfGods\Art\map\shots\air_creatures.png"; bpy.ops.render.render(write_still=True)
