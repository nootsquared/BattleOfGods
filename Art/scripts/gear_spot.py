"""the gear that waits in an open friend spot: the hero's own shield on its own, foot at the origin, and the little heap of sand it is driven into"""
import bpy, bmesh, math, mathutils, random
from mathutils import Vector, noise
ART=r"C:\BattleOfGods\Art"
bpy.ops.wm.open_mainfile(filepath=ART+r"\hero\rigged.blend")
src=[o for o in bpy.data.objects if o.type=='MESH' and any(m and m.name.startswith("MI_HeroShield") for m in o.data.materials)]
print("SRC",[(o.name,len(o.data.polygons),[m.name for m in o.data.materials],[u.name for u in o.data.uv_layers]) for o in src])
o=max(src,key=lambda q:len(q.data.polygons)); me=o.data.copy(); me.transform(o.matrix_world); ob=bpy.data.objects.new("SM_Shield",me); bpy.context.scene.collection.objects.link(ob)
bm=bmesh.new(); bm.from_mesh(me); si=[i for i,m in enumerate(me.materials) if m and m.name.startswith("MI_HeroShield")]
bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.material_index not in si],context='FACES'); bm.to_mesh(me); bm.free()
import numpy as np
P=np.array([v.co for v in me.vertices]); c=P.mean(0); w,E=np.linalg.eigh(np.cov((P-c).T)); n=Vector(E[:,0]); up=Vector(E[:,2]); print("size along axes",[(round(float(((P-c)@E[:,k]).min()),3),round(float(((P-c)@E[:,k]).max()),3)) for k in range(3)],"n",n,"up",up)
if up.z<0: up=-up
body=[v.co for x in bpy.data.objects if x.type=='ARMATURE' for v in []]; 
ctr=Vector(c); hero=Vector((0,0,ctr.z))
if n.dot(ctr-hero)<0: n=-n      # the face looks away from him
y=-n; x=y.cross(up).normalized(); up=x.cross(y).normalized(); M=mathutils.Matrix((x,y,up)); me.transform(M.to_4x4()@mathutils.Matrix.Translation(-ctr)); lo=min(v.co.z for v in me.vertices); me.transform(mathutils.Matrix.Translation((0,0,-lo)))
ob.modifiers.clear(); ob.vertex_groups.clear()
while len(me.materials)>1: me.materials.pop(index=next(i for i,m in enumerate(me.materials) if not m or not m.name.startswith("MI_HeroShield")))
for p in me.polygons: p.material_index=0
print("shield",len(me.polygons),[round(d,3) for d in ob.dimensions],[m.name for m in me.materials])
# heap
random.seed(4); R=30; K=72; V=[];F=[]
for r in range(R+1):
    for k in range(K):
        a=k/K*2*math.pi; q=r/R; rr=.36*q*(1+.20*noise.noise(Vector((math.cos(a)*1.3,math.sin(a)*1.3,3)))); xx,yy=rr*math.cos(a)*1.25,rr*math.sin(a); h=.075*(1-q*q)**2*(1+.5*noise.noise(Vector((xx*6,yy*6,1))))+.012*noise.noise(Vector((xx*17,yy*17,7)))*(1-q)-.004*q; V.append((xx,yy,h))
for r in range(R):
    for k in range(K): F.append((r*K+k,(r+1)*K+k,(r+1)*K+(k+1)%K,r*K+(k+1)%K))
mh=bpy.data.meshes.new("SM_Heap"); mh.from_pydata(V,[],F); mh.materials.append(bpy.data.materials.new("Heap")); mh.uv_layers.new(name="UVMap"); at=mh.color_attributes.new("Col",'BYTE_COLOR','CORNER')
for d in at.data: d.color=(1,1,1,1)
for p in mh.polygons: p.use_smooth=True
hp=bpy.data.objects.new("SM_Heap",mh); bpy.context.scene.collection.objects.link(hp)
for q in(ob,hp):
    bpy.ops.object.select_all(action='DESELECT'); q.hide_set(False); q.select_set(True); bpy.context.view_layer.objects.active=q
    bpy.ops.export_scene.fbx(filepath=ART+r"\export\%s.fbx"%q.name,use_selection=True,object_types={'MESH'},mesh_smooth_type='FACE',colors_type='LINEAR',axis_forward='-Y',axis_up='Z',apply_unit_scale=True,use_tspace=False)
