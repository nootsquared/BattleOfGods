"""the game's icon: his shield seen from the front. This half reads the mesh, app_icon_put.py paints it"""
import bpy, numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=r"C:\BattleOfGods\Art\export\SM_Shield.fbx"); o=next(x for x in bpy.data.objects if x.type=='MESH'); bpy.context.view_layer.update(); me=o.data; me.transform(o.matrix_world); uv=me.uv_layers[0].data; me.calc_loop_triangles(); T=[]
for t in me.loop_triangles: T.append([[*me.vertices[v].co,*uv[l].uv] for v,l in zip(t.vertices,t.loops)])
np.save(r"C:\BattleOfGods\Saved\_icon.npy",np.array(T)); print("TRI",len(T))
