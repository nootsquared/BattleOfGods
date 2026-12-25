"""his own shield broken in eight, each piece on its own origin; prints where each belongs and how the shield sits on him"""
import bpy,bmesh,random,json
from mathutils import Vector,Matrix
import numpy as np
ART=r"C:\BattleOfGods\Art"
bpy.ops.wm.open_mainfile(filepath=ART+r"\hero\rigged.blend")
src=[o for o in bpy.data.objects if o.type=='MESH' and any(m and m.name.startswith("MI_HeroShield") for m in o.data.materials)]
o=max(src,key=lambda q:len(q.data.polygons)); me=o.data.copy(); me.transform(o.matrix_world); bm=bmesh.new(); bm.from_mesh(me); si=[i for i,m in enumerate(me.materials) if m and m.name.startswith("MI_HeroShield")]
bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.material_index not in si],context='FACES'); bm.to_mesh(me); bm.free()
P=np.array([v.co for v in me.vertices]); c=P.mean(0); w,E=np.linalg.eigh(np.cov((P-c).T)); n=Vector(E[:,0]); up=Vector(E[:,2]); up=-up if up.z<0 else up; ctr=Vector(c)
if n.dot(ctr-Vector((0,0,ctr.z)))<0: n=-n
y=-n; x=y.cross(up).normalized(); up=x.cross(y).normalized(); M=Matrix((x,y,up)); me.transform(M.to_4x4()@Matrix.Translation(-ctr)); P=np.array([v.co for v in me.vertices]); print("SIT",json.dumps(dict(c=list(ctr),x=list(x),y=list(y),up=list(up))),"box",P.min(0).round(3),P.max(0).round(3))
random.seed(11); lo,hi=P.min(0),P.max(0); S=[Vector((lo[0]+(hi[0]-lo[0])*u,0,lo[2]+(hi[2]-lo[2])*v)) for u,v in((.25,.88),(.76,.86),(.18,.58),(.52,.66),(.84,.52),(.36,.34),(.70,.26),(.50,.08))]
mt=next(m for m in me.materials if m and m.name.startswith("MI_HeroShield")); L=[]
for k,s in enumerate(S):
    bm=bmesh.new(); bm.from_mesh(me)
    for j,q in enumerate(S):
        if j==k: continue
        d=(q-s); mid=(q+s)/2; nn=d.normalized()+Vector((random.uniform(-.12,.12),random.uniform(-.3,.3),random.uniform(-.12,.12))); r=bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=mid,plane_no=nn.normalized(),clear_outer=True); ed=[e for e in r["geom_cut"] if isinstance(e,bmesh.types.BMEdge)]
        try: bmesh.ops.holes_fill(bm,edges=ed,sides=0)
        except Exception: pass
    bmesh.ops.triangulate(bm,faces=bm.faces[:]); m2=bpy.data.meshes.new(f"SM_Bit{k+1}"); bm.to_mesh(m2); bm.free(); V=np.array([v.co for v in m2.vertices]); g=(V.min(0)+V.max(0))/2; m2.transform(Matrix.Translation(-Vector(g))); m2.materials.clear(); m2.materials.append(mt)
    for p in m2.polygons: p.material_index=0
    ob=bpy.data.objects.new(f"SM_Bit{k+1}",m2); bpy.context.scene.collection.objects.link(ob); L.append(ob); print("BIT",k+1,len(m2.polygons),(g*np.array([100,-100,100])).round(1).tolist())
for ob in L:
    bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active=ob; bpy.ops.export_scene.fbx(filepath=ART+rf"\export\{ob.name}.fbx",use_selection=True,object_types={'MESH'},mesh_smooth_type='FACE',colors_type='LINEAR',axis_forward='-Y',axis_up='Z',apply_unit_scale=True,use_tspace=False)
