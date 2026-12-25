"""scans -> plain arrays (Art/map/blend/giant/scan_*.npz) so numpy tools outside Blender can sculpt with them"""
import bpy,numpy as np
for f in ('zeus_ammon','hercules_head','oceanus','thetis','neptune','apollo_belvedere','zeus_artemision','portrait'):
    with bpy.data.libraries.load(rf"C:\BattleOfGods\Art\blend\scan_{f}.blend") as (a,b): b.objects=[n for n in a.objects if n==f]
    m=b.objects[0].data; m.calc_loop_triangles(); v=np.zeros(len(m.vertices)*3); m.vertices.foreach_get("co",v); t=np.zeros(len(m.loop_triangles)*3,int); m.loop_triangles.foreach_get("vertices",t)
    v=v.reshape(-1,3); np.savez(rf"C:\BattleOfGods\Art\map\blend\giant\scan_{f}.npz",v=v,t=t.reshape(-1,3)); print(f,v.min(0),v.max(0))
