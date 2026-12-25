import bpy,numpy as np
bpy.ops.wm.open_mainfile(filepath="C:/BattleOfGods/Art/hero/rigged.blend"); o=bpy.data.objects["SK_Hero"]; m=o.data; P=np.empty(len(m.vertices)*3,'f'); m.vertices.foreach_get("co",P); P=P.reshape(-1,3)/100
MI=np.zeros(len(P),int); L=np.empty(len(m.loops),'i'); m.loops.foreach_get("vertex_index",L)
for p in m.polygons: MI[list(p.vertices)]=p.material_index
nm=[x.name for x in m.materials]; print("MATS",nm); cl=nm.index("MI_HeroCloth"); sk=nm.index("MI_HeroSkin"); ge=nm.index("MI_HeroGear")
for z in np.arange(.66,1.12,.03):
    b=(np.abs(P[:,2]-z)<.012)&(np.abs(P[:,0])<.30)
    r=[]
    for k in(sk,cl,ge):
        q=P[b&(MI==k)]; q=q[(q[:,1]>-.24)&(q[:,1]<.18)]
        r.append("x%.3f f%.3f b%.3f"%(np.abs(q[:,0]).max(),q[:,1].min(),q[:,1].max()) if len(q) else "-")
    print("Z%.2f body %s | cloth %s | gear %s"%(z,*r))
