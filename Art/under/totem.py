"""the thing they fight over: a floating golden totem, 2.6 m tall, and the two broken rings that turn about it"""
import sys; sys.path[:0]=[r"C:\BattleOfGods\Art\under"]; from npz2fbx import *; from mathutils import Matrix
reset(); G=lambda o:(o.data.materials.clear(),o.data.materials.append(mat("UTotem",(.9,.6,.15))),o)[2]
def sm(o,a=34): me=o.data; me.polygons.foreach_set("use_smooth",[True]*len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(a)); return o
def face(k,ang,h,rad,z):
    A=set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=rf"C:\BattleOfGods\Art\export\SM_Face_{k}.fbx"); n=[o for o in bpy.data.objects if o not in A and o.type=='MESH']; bpy.context.view_layer.objects.active=n[0]; [o.select_set(o in n) for o in bpy.data.objects]
    if len(n)>1: bpy.ops.object.join()
    o=bpy.context.view_layer.objects.active; o.data.transform(o.matrix_world); o.matrix_world=Matrix(); v=np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get("co",v); v=v.reshape(-1,3); c=(v.min(0)+v.max(0))/2; far=np.hypot(v[:,1]-c[1],v[:,2]-c[2])>3.75
    bm=bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); L=np.zeros(len(v),int); e=np.array([[a.index for a in q.verts] for q in bm.edges]); l=np.arange(len(v))
    while True:
        m=np.minimum(l[e[:,0]],l[e[:,1]]); w=l.copy(); np.minimum.at(w,e[:,0],m); np.minimum.at(w,e[:,1],m); w=w[w]
        if (w==l).all(): break
        l=w
    bad=np.zeros(len(v),bool); bad[np.unique(l[far])]=True; kill=bad[l]; print("face",k,"kept",(~kill).sum(),"islands",len(np.unique(l)))
    if (~kill).sum()<3000: kill=far
    bmesh.ops.delete(bm,geom=[bm.verts[i] for i in np.where(kill)[0]],context='VERTS'); bm.to_mesh(o.data); bm.free(); v=v[~kill]; print(v.min(0).round(2),v.max(0).round(2)); c=np.array([v[:,0].max(),(v[:,1].min()+v[:,1].max())/2,(v[:,2].min()+v[:,2].max())/2]); s=h/np.ptp(v[:,2]); return o,c,s,0
def put(o,c,s,ang,rad,z,flip=0):
    o.data.transform(Matrix.Rotation(ang,4,'Z')@Matrix.Translation((0,-rad,z))@Matrix.Rotation(flip,4,'Z')@Matrix.Scale(s,4)@Matrix.Translation(-Vector(c))); return o
P=[]
# the point it hangs by: four long hollow sides drawn down to a needle
n=48; zs=np.linspace(-1.42,-.46,26); T=np.linspace(0,2*np.pi,n,endpoint=False); Q=np.zeros((len(zs),n,3))
for i,z in enumerate(zs):
    t=(z+1.42)/.96; r=.012+.30*t**1.25; sq=1/np.maximum(np.abs(np.cos(T-math.pi/4*0)),np.abs(np.sin(T))); rr=r*(.78*sq*.82+.22)*(1-.10*np.abs(np.sin(2*T))*t); Q[i]=np.stack([rr*np.cos(T),rr*np.sin(T),np.full(n,z)],-1)
P.append(sm(grid("pt",Q,close_u=True),28))
for z,w in ((-.95,.030),(-.70,.036)): r=.05+.30*((z+1.42)/.96)**1.25; P.append(sm(lathe("rg",[(r*.98,z-w)]+arc(r*1.12,z,w,-90,90,6)+[(r*.98,z+w)],48)))
col=lambda z0,s=1:lathe("c",[(.0,z0-.10*s),(.30,z0-.10*s)]+arc(.29,z0-.055*s,.040,-90,90,6)+[(.31,z0),(.345,z0+.03*s)]+arc(.35,z0+.065*s,.035,-90,90,6)+[(.32,z0+.11*s),(.0,z0+.11*s)],72)
P+=[sm(col(-.42)),sm(col(.44))]
P.append(sm(lathe("core",[(0,-.40),(.27,-.40),(.22,-.2),(.20,.1),(.26,.44),(0,.44)],48)))
for i in range(12): a=i*math.pi/6; b=box("bd",.07,.05,.07,(0,0,0),.016,2); b.data.transform(Matrix.Rotation(a,4,'Z')@Matrix.Translation((.335,0,.555))@Matrix.Rotation(math.pi/4,4,'X')); P.append(sm(b))
fl=float(sys.argv[-1]) if sys.argv[-1].replace('.','').replace('-','').isdigit() else 0.
for k,a in (("Hercules",0),("Parthenos",2.0944),("Ammon",4.18879)):
    o,c,s,th=face(k,a,.90,.2,0); P.append(put(o,c,s,a,.10,.03,math.radians(fl)))
# between the faces, three upright horns that open at the top
for i in range(3):
    a=math.pi/3+i*2.0944; p=[]
    for t in np.linspace(0,1,18): p.append(Vector((.32+.17*math.sin(t*2.6)*(1-.2*t)+.13*t**3,0,-.36+1.30*t)))
    V=[];F=[]; m=10
    for j,q in enumerate(p):
        t=j/17; w=.052*(1-t**3)+.004; d=.070*(1-t**2)+.004
        for h in range(m): b=2*math.pi*h/m; V.append((q.x+d*math.cos(b)*(.6 if math.cos(b)<0 else 1),w*math.sin(b),q.z))
    F=[(j*m+h,j*m+(h+1)%m,(j+1)*m+(h+1)%m,(j+1)*m+h) for j in range(17) for h in range(m)]; o=mesh_obj("h",V,F); o.data.transform(Matrix.Rotation(a-math.pi/2,4,'Z')); P.append(sm(o,60))
# the sun over them, facing two ways, with rays cut like blades
zc=1.02; d=lathe("sun",[(0,.085),(.13,.075),(.17,.05)]+[(.185,.05),(.20,.075),(.235,.075),(.25,.045),(.27,.03),(.27,-.03),(.25,-.045),(.235,-.075),(.20,-.075),(.185,-.05),(.17,-.05),(.13,-.075),(0,-.085)],72); d.data.transform(Matrix.Translation((0,0,zc))@Matrix.Rotation(math.pi/2,4,'X')); P.append(sm(d,30))
for i in range(16):
    a=i*math.pi/8; L=.27 if i%2==0 else .17; w=.055 if i%2==0 else .038; V=[(-w,0,0),(w,0,0),(0,-.034,.03),(0,.034,.03),(0,0,L)]; o=mesh_obj("ry",V,[(0,2,4),(2,1,4),(1,3,4),(3,0,4),(0,3,2),(1,2,3)],smooth=False); o.data.transform(Matrix.Translation((0,0,zc))@Matrix.Rotation(a,4,'Y')@Matrix.Translation((0,0,.265))); P.append(o)
P.append(sm(lathe("nk",[(0,.52),(.17,.52),(.12,.60),(.075,.70),(.07,.78),(0,.78)],40)))
P=[G(o) for o in P]; o=join(P,"SM_U_Totem"); o.name="SM_U_Totem"; bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free(); bake_masks(o,20,.35); outu(o); O=[o]
# broken rings: arcs of a square band, their ends cut on the slant
for nm,R,W,arcs in (("SM_U_TotemRingA",.98,.075,((0,1.55),(1.80,3.55),(3.78,5.0),(5.2,6.05))),("SM_U_TotemRingB",1.26,.045,((.2,2.35),(2.6,3.2),(3.5,5.9)))):
    B=[]
    for a0,a1 in arcs:
        m=max(4,int((a1-a0)*14)); V=[];F=[]; pf=[(-W*.34,-W),(W*.34,-W*.72),(W*.34,W*.72),(-W*.34,W),(-W*.62,0)]; k=len(pf)
        for j in range(m+1):
            for dr,dz in pf: a=a0+(a1-a0)*j/m+dz*.9*(1 if j in(0,m) else 0); V.append(((R+dr)*math.cos(a),(R+dr)*math.sin(a),dz))
        F=[(j*k+h,j*k+(h+1)%k,(j+1)*k+(h+1)%k,(j+1)*k+h) for j in range(m) for h in range(k)]+[tuple(range(k))[::-1],tuple(m*k+h for h in range(k))]; B.append(G(sm(mesh_obj("a",V,F),30)))
    r=join(B,nm); r.name=nm; bm=bmesh.new(); bm.from_mesh(r.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(r.data); bm.free(); bake_masks(r,8,.2); outu(r); O.append(r)
# a quick look
sc=bpy.context.scene; sc.render.engine='BLENDER_WORKBENCH'; sc.display.shading.light='STUDIO'; sc.display.shading.show_cavity=True; sc.display.shading.color_type='SINGLE'; sc.display.shading.single_color=(.9,.62,.2); sc.render.resolution_x=1200; sc.render.resolution_y=900
for ob in bpy.data.objects: ob.hide_render=ob not in O
O[1].rotation_euler=(.35,.2,0); O[2].rotation_euler=(-.25,.4,0); r2=O[0].copy(); bpy.context.scene.collection.objects.link(r2); r2.location=(2.6,0,0); r2.rotation_euler=(0,0,2.0944); r3=O[0].copy(); bpy.context.scene.collection.objects.link(r3); r3.location=(4.4,0,0); r3.rotation_euler=(0,0,1.0472)
cam=bpy.data.objects.new("c",bpy.data.cameras.new("c")); sc.collection.objects.link(cam); cam.location=(2,-7.5,.4); cam.rotation_euler=(math.radians(89),0,0); cam.data.lens=42; sc.camera=cam; sc.render.filepath=r"C:\BattleOfGods\Art\map\shots\totem.png"; bpy.ops.render.render(write_still=True)
