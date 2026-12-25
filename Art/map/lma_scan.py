"""reads one downloaded scan, thins it, saves blend/lma_<name>.blend and three pictures. args: folder"""
import sys; sys.path[:0]=[r"C:\BattleOfGods\Art\map"]; from stone_lib import *
n=sys.argv[-1]; reset(); bpy.ops.wm.obj_import(filepath=rf"C:\BattleOfGods\Art\map\dl\lma\{n}\m.obj")
ob=max((o for o in bpy.data.objects if o.type=='MESH'),key=lambda o:len(o.data.polygons)); bpy.context.view_layer.objects.active=ob; ob.select_set(True); bpy.ops.object.transform_apply(); raw=len(ob.data.polygons)
m=ob.modifiers.new("d","DECIMATE"); m.ratio=min(1,160000/raw); apply_mods(ob); c=np.zeros(len(ob.data.vertices)*3); ob.data.vertices.foreach_get("co",c); c=c.reshape(-1,3); lo,hi=c.min(0),c.max(0); c=(c-(lo+hi)/2)/max(hi-lo); ob.data.vertices.foreach_set("co",c.ravel()); ob.data.update(); ob.name=n; ob.data.materials.clear(); print(n,raw,hi-lo)
bpy.ops.wm.save_as_mainfile(filepath=rf"C:\BattleOfGods\Art\map\blend\lma_{n}.blend")
look(rf"C:\BattleOfGods\Art\map\shots\lma_s_{n}_%d.png",[((0,-2.2,.3),(0,0,0),50),((2.2,0,.3),(0,0,0),50),((0,2.2,.3),(0,0,0),50),((-2.2,0,.3),(0,0,0),50)],(480,480))
