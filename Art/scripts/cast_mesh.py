"""Everything solid that the casts throw: boulders, torn-up slabs, ice, the fist, the lance of light, the oracle's eye, and smooth shells. Metres."""
import sys; sys.path.insert(0, r"C:\BattleOfGods\Art\scripts")
from kit import *
import mathutils
from mathutils import Matrix
PART=sys.argv[sys.argv.index("--")+1]
def out(o,shade=None):
    if shade: o.data.set_sharp_from_angle(angle=math.radians(shade))
    if not o.data.materials: o.data.materials.append(mat("A",(.5,.5,.5)))
    if not o.data.uv_layers: o.data.uv_layers.new(name="UVMap")
    for x in bpy.data.objects: x.select_set(x==o)
    bpy.context.view_layer.objects.active=o; bpy.ops.export_scene.fbx(filepath=ART+rf"\export\{o.name}.fbx",use_selection=True,object_types={'MESH'},mesh_smooth_type='FACE',colors_type='LINEAR',axis_forward='-Y',axis_up='Z',apply_unit_scale=True,use_tspace=False); print("EXP",o.name,len(o.data.polygons),[round(c,2) for c in o.dimensions])
def paint(o,fn):
    a=o.data.color_attributes.new("Mask","FLOAT_COLOR","POINT") if "Mask" not in o.data.color_attributes else o.data.color_attributes["Mask"]
    for v in o.data.vertices: a.data[v.index].color=(*fn(v),1)
def cutrock(name,rn,R,planes,flat=None,sq=(1,1,1)):
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=5,radius=R)
    for v in bm.verts: v.co=Vector((v.co.x*sq[0],v.co.y*sq[1],v.co.z*sq[2]))
    for i in range(planes):      # hewn by flat blows: that is what makes it read as rock in flat colour
        n=Vector(rn.normal(0,1,3)).normalized(); ext=max(v.co.dot(n) for v in bm.verts); d=ext*rn.uniform(.70,.90)
        for v in bm.verts:
            k=v.co.dot(n)-d
            if k>0: v.co-=n*k*.97
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o)
    s=Vector(rn.uniform(-9,9,3)); me.update(); N=[v.normal.copy() for v in me.vertices]; cr=[]
    for v,n in zip(me.vertices,N):
        p=v.co/R; w=noise.noise(p*1.7+s); c=abs(noise.noise(p*1.35+s*2+Vector((w,w,w))*.35)); k=max(0,1-c/.045); cr.append(k); v.co+=n*R*(.028*noise.noise(p*4+s)+.012*noise.noise(p*11+s)-.055*k)
    me.update(); paint(o,lambda v:(cr[v.index],.5+.5*noise.noise(v.co*3/R+s),max(0,v.normal.z)))
    for p in me.polygons: p.use_smooth=True
    return o
if PART=="rock":
    reset()
    for i in range(3): out(cutrock(f"SM_Rock{i+1}",np.random.default_rng(20+i),.5,13+i*3,sq=(1,.86,.80)),28)
    for i in range(3):     # slabs of the arena floor, standing up out of it
        o=cutrock(f"SM_Slab{i+1}",np.random.default_rng(40+i),.5,10,sq=(1.0,.42,1.25)); 
        out(o,28)
if PART=="ice":
    reset()
    def crystal(rn,h,r,tilt,base=(0,0,0),sides=6):
        V=[];F=[]; az=rn.uniform(0,6.28); a0=rn.uniform(0,6.28); rr=[r*rn.uniform(.8,1.2) for _ in range(sides)]; T=Matrix.Rotation(tilt,4,Vector((math.cos(az),math.sin(az),0))); tip=Vector((rn.uniform(-.2,.2)*r,rn.uniform(-.2,.2)*r,h)); sh=[h*rn.uniform(.56,.80) for _ in range(sides)]
        for lv,(k,z) in enumerate(((.82,-.12),(1,h*.18),(.80,None))):
            for i in range(sides): a=a0+i*2*math.pi/sides; V.append(Vector((math.cos(a)*rr[i]*k,math.sin(a)*rr[i]*k,sh[i] if z is None else z)))
        V.append(tip); n=sides
        for lv in(0,1):
            for i in range(n): j=(i+1)%n; F.append((lv*n+i,lv*n+j,lv*n+n+j,lv*n+n+i))
        for i in range(n): F.append((2*n+i,2*n+(i+1)%n,3*n))
        return mesh_obj("c",[T@v+Vector(base) for v in V],F,smooth=False)
    for i in range(3):
        rn=np.random.default_rng(60+i); L=[crystal(rn,1.0,.15,rn.uniform(.0,.10))]
        for k in range(5+i): a=k*2.4+rn.uniform(-.4,.4); d=rn.uniform(.10,.24); L.append(crystal(rn,rn.uniform(.30,.68),rn.uniform(.06,.11),0,(math.cos(a)*d,math.sin(a)*d,0))); o=L[-1]; ax=Vector((-math.sin(a),math.cos(a),0)); M=Matrix.Rotation(rn.uniform(.25,.62),4,ax); c=Vector((math.cos(a)*d,math.sin(a)*d,0)); o.data.transform(Matrix.Translation(c)@M@Matrix.Translation(-c))
        o=join(L,f"SM_Ice{i+1}"); paint(o,lambda v:(min(1,max(0,v.co.z)),0,0)); out(o)
    rn=np.random.default_rng(9); o=crystal(rn,.62,.085,0); p=crystal(rn,.40,.085,0); p.data.transform(Matrix.Rotation(math.pi,4,'X')@Matrix.Translation((0,0,.10))); o=join([o,p],"SM_IceShard"); paint(o,lambda v:(.6,0,0)); out(o)
if PART=="shell":
    reset(); n=64; m=128
    P=np.array([[(math.sin(t*math.pi/n)*math.cos(p*2*math.pi/m),math.sin(t*math.pi/n)*math.sin(p*2*math.pi/m),math.cos(t*math.pi/n)) for p in range(m+1)] for t in range(n+1)]); U=np.array([[(p/m,t/n) for p in range(m+1)] for t in range(n+1)]); out(grid("SM_Ball",P,uv=U,flip=False))
    P=np.array([[(math.cos(p*2*math.pi/m),math.sin(p*2*math.pi/m),1-t/24) for p in range(m+1)] for t in range(25)]); U=np.array([[(p/m,t/24) for p in range(m+1)] for t in range(25)]); out(grid("SM_Tube",P,uv=U))
if PART=="eye":
    reset(); G=mat("Gold",(.8,.55,.15)); W=mat("White",(.9,.88,.8)); I=mat("Iris",(.1,.6,.5)); L=[]
    # looks along +X. An almond of gold leaf round a ball, lashes like the arena's sun
    def add(o,m): o.data.materials.clear(); o.data.materials.append(m); L.append(o); return o
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64,ring_count=32,radius=.205,rotation=(0,math.pi/2,0)); add(bpy.context.object,W); bpy.ops.object.transform_apply()
    def disc(r,x,m,k=64): V=[(math.sqrt(max(.2095**2-(r*q)**2,0))+x,math.cos(a*2*math.pi/k)*r*q,math.sin(a*2*math.pi/k)*r*q) for q in(.25,.5,.75,1) for a in range(k)]+[(.2095+x,0,0)]; F=[(q*k+a,q*k+(a+1)%k,q*k+k+(a+1)%k,q*k+k+a) for q in range(3) for a in range(k)]+[(4*k,(a+1)%k,a) for a in range(k)]; add(mesh_obj("d",V,[f[::-1] for f in F]),m)
    disc(.125,0,I)
    def almond(u,s): return Vector((0,u*.40,s*.215*(1-abs(u)**1.7)))
    for s in(1,-1):
        rows=[]
        for i in range(49):
            u=i/24-1; c=almond(u,s); w=.030*(1-.62*abs(u)**3); b=math.sqrt(max(0,.225**2-c.y**2*.55-c.z**2*.55)); rows.append([(b+.02*math.cos(a)*(w/.03),c.y,c.z+w*math.sin(a)*s) for a in np.linspace(0,2*math.pi,12,endpoint=False)])
        o=grid("lid",np.array(rows),close_u=True); add(o,G); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data)
    for k in range(14):
        a=(k+.5)/14*2*math.pi; r0=.30; r1=.44+(.10 if k%2 else 0); d=Vector((0,math.cos(a)*1.25,math.sin(a)*.95)); t=Vector((0,-math.sin(a),math.cos(a))); w=.020; V=[d*r0+t*w,d*r0-t*w,d*r1]; V=[Vector((.06+e,v.y,v.z)) for e in(-.012,.012) for v in V]; o=mesh_obj("l",V,[(0,1,2),(5,4,3),(0,3,4,1),(1,4,5,2),(2,5,3,0)],smooth=False); add(o,G); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data)
    o=join(L,"SM_Eye"); paint(o,lambda v:(1,0,0)); out(o,35)
if PART=="lance":
    reset(); L=[]    # long bow of light laid along +Z: two swept wings, a long barrel of blades, an open sight ring
    def blade(P,w,th):   # P centre line [(x,z)], width profile
        rows=[]
        for i,(x,z) in enumerate(P):
            a=P[max(i-1,0)]; b=P[min(i+1,len(P)-1)]; t=Vector((b[0]-a[0],0,b[1]-a[1])).normalized(); n=Vector((t.z,0,-t.x)); k=i/(len(P)-1); W=w*math.sin(math.pi*min(1,(k*.92+.08)))**.7+.0015; c=Vector((x,0,z)); rows.append([c-n*W,c-n*W*.2+Vector((0,th*W/w,0)),c+n*W,c-n*W*.2-Vector((0,th*W/w,0))])
        o=grid("b",np.array([[tuple(q) for q in r] for r in rows]),close_u=True); L.append(o); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.holes_fill(bm,edges=bm.edges); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data)
    blade([(0,z) for z in np.linspace(-.75,2.05,40)],.034,.020)
    for s in(-1,1):
        blade([(s*(.045+.012*math.sin(z*3)),z) for z in np.linspace(.15,1.75,30)],.013,.008)
        for q in range(4): b=.34-q*.10; blade([(s*(.03+u*(.62-q*.13)),b+.42*u**1.7*(1-q*.12)+.05*u) for u in np.linspace(0,1,24)],.030-.003*q,.012)
    a=np.linspace(0,2*math.pi,48,endpoint=False); P=np.array([[((.075+.008*math.cos(p))*math.cos(t),.115+(.075+.008*math.cos(p))*math.sin(t),.05+.008*math.sin(p)) for p in np.linspace(0,2*math.pi,10,endpoint=False)] for t in list(a)+[a[0]]]); L.append(grid("s",P,close_u=True))
    o=join(L,"SM_Lance"); paint(o,lambda v:(min(1,abs(v.co.x)/.6),max(0,v.co.z/2),0)); out(o,30)
if PART=="fist":
    # his own armoured right hand, closed hard, cut off at the forearm
    bpy.ops.wm.open_mainfile(filepath=ART+r"\hero\rigged.blend"); A=next(o for o in bpy.data.objects if o.type=="ARMATURE"); M=max((o for o in bpy.data.objects if o.type=="MESH" and o.find_armature()),key=lambda o:len(o.data.vertices)); print("[ ",M.name,len(M.data.vertices),A.matrix_world.to_scale()); bpy.context.scene.frame_set(1); A.data.pose_position='POSE'; pb=A.pose.bones
    for b in pb: b.matrix_basis=Matrix.Identity(4)
    bpy.context.view_layer.update(); H=lambda n: pb[n].head.copy()
    f=(H("middle_01_r")-H("hand_r")).normalized(); y=(H("pinky_01_r")-H("index_01_r")); y=(y-f*y.dot(f)).normalized(); dn=f.cross(y); probe=(H("middle_03_r")-H("middle_01_r")).normalized(); sg=1 if probe.dot(dn)>0 else -1; palm=dn*sg
    def spin(n,ax,a): b=pb[n]; h=b.head.copy(); b.matrix=Matrix.Translation(h)@Matrix.Rotation(a,4,ax)@Matrix.Translation(-h)@b.matrix; bpy.context.view_layer.update()
    ax=f.cross(palm).normalized()
    for n in("index","middle","ring","pinky"):
        for j,a in((1,1.32),(2,1.62),(3,1.12)): spin(f"{n}_0{j}_r",ax,a)
    t=(H("thumb_03_r")-H("thumb_02_r")).normalized(); tx=t.cross((-ax*0+y*.75+palm*.55).normalized()).normalized()
    for j,a in((1,.30),(2,.55),(3,.75)): spin(f"thumb_0{j}_r",tx,a)
    keep={g.index for g in M.vertex_groups if g.name.endswith("_r") and any(k in g.name for k in("hand","thumb","index","middle","ring","pinky","lowerarm"))}; ev=M.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); W=M.matrix_world; h=W@A.matrix_world.inverted()@A.matrix_world@H("hand_r"); h=A.matrix_world@H("hand_r"); el=A.matrix_world@H("lowerarm_r"); R3=A.matrix_world.to_3x3(); F3=(R3@f).normalized(); 
    ok=[sum(g.weight for g in v.groups if g.group in keep)>.5 for v in M.data.vertices]; P=[W@v.co for v in ev.vertices]; L=(h-el).length; ok=[k and (p-h).dot((h-el).normalized())>-L*.62 for k,p in zip(ok,P)]
    X=(R3@f).normalized(); Z=-(R3@palm).normalized(); Y=Z.cross(X); idx={}; V=[]; Fc=[]
    for q in ev.polygons:
        if all(ok[i] for i in q.vertices):
            for i in q.vertices:
                if i not in idx: idx[i]=len(V); d=P[i]-h; V.append(Vector((d.dot(X),d.dot(Y),d.dot(Z))))
            Fc.append([idx[i] for i in q.vertices])
    c=sum(V,Vector())/len(V); s=max(v.x for v in V)-min(v.x for v in V); print("[ size",s,len(V)); k=1/ (max(v.y for v in V)-min(v.y for v in V))*.62; V=[v*k for v in V]; mx=max(v.x for v in V); mz=sum(v.z for v in V)/len(V); my=sum(v.y for v in V)/len(V); V=[Vector((v.x-mx,v.y-my,v.z-mz)) for v in V]
    o=mesh_obj("SM_Fist",V,Fc); 
    for x in list(bpy.data.objects):
        if x!=o: bpy.data.objects.remove(x)
    bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.0008); lo0=min(v.co.x for v in bm.verts); ed=[e for e in bm.edges if e.is_boundary and max(v.co.x for v in e.verts)<lo0*.72]; fl=bmesh.ops.holes_fill(bm,edges=ed,sides=0)["faces"]; fl=[g for g in fl if g.calc_area()>.01]; pk=bmesh.ops.poke(bm,faces=fl) if fl else dict(verts=[]); [setattr(v.co,"x",v.co.x-.13) for v in pk["verts"]]; bmesh.ops.recalc_face_normals(bm,faces=bm.faces); print("[ wrist closed",len(ed),len(fl)); bm.to_mesh(o.data); lo=min(v.co.x for v in o.data.vertices); paint(o,lambda v:((v.co.x-lo)/(-lo),0,0)); out(o,40)
    sc=bpy.context.scene; import mathutils
    for i,(l) in enumerate(((2.2,-1.2,.8),(-.3,-2.4,.6))):
        cam=bpy.data.objects.new("c",bpy.data.cameras.new("c")); sc.collection.objects.link(cam); cam.location=l; cam.rotation_euler=(Vector((-.4,0,0))-cam.location).to_track_quat('-Z','Y').to_euler(); sc.camera=cam; sc.render.engine='BLENDER_WORKBENCH'; sc.display.shading.show_cavity=True; sc.render.resolution_x=sc.render.resolution_y=600; sc.render.filepath=rf"C:\BattleOfGods\Saved\_fist{i}.png"; bpy.ops.render.render(write_still=True)
if PART=="bow":
    # the god's bow, one limb at a time so the pair can bend, a sun he shoots through, and the arrow. Limbs run up +Z, the shot goes along +X; the arrow runs along +Z
    def blade(P,w,th,prof=None,name="b"):   # P: 3D centre line; flat side in the XZ plane
        P=[Vector(p) for p in P]; rows=[]; n_=len(P)
        for i,c in enumerate(P):
            t=(P[min(i+1,n_-1)]-P[max(i-1,0)]).normalized(); n=Vector((t.z,0,-t.x)); n=n.normalized() if n.length>1e-4 else Vector((1,0,0)); k=i/(n_-1); W=w*(prof(k) if prof else math.sin(math.pi*min(1,k*.92+.08))**.7)+.0012; h=th*W/w; y=Vector((0,1,0)); rows.append([c-n*W,c-n*W*.35+y*h,c+n*W*.35+y*h,c+n*W,c+n*W*.35-y*h,c-n*W*.35-y*h])
        o=grid(name,np.array([[tuple(q) for q in r] for r in rows]),close_u=True); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.holes_fill(bm,edges=bm.edges); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o
    def ring(R,r,n=72,x=0,sq=1): return grid("r",np.array([[(x+r*sq*math.cos(p),(R+r*math.sin(p))*math.cos(t),(R+r*math.sin(p))*math.sin(t)) for p in np.linspace(0,2*math.pi,8,endpoint=False)] for t in np.linspace(0,2*math.pi,n+1)]),close_u=True)
    bez=lambda a,b,c,d,t:((1-t)**3*np.array(a)+3*(1-t)**2*t*np.array(b)+3*(1-t)*t*t*np.array(c)+t**3*np.array(d))
    reset(); L=[]
    spine=[tuple(bez((.02,0,.10),(.22,0,.30),(.08,0,.66),(-.17,0,.86),t)) for t in np.linspace(0,1,30)]+[tuple(bez((-.17,0,.86),(-.25,0,.925),(-.20,0,1.02),(-.045,0,1.05),t)) for t in np.linspace(.08,1,16)]
    L.append(blade(spine,.050,.030,lambda k:(.55+.6*math.sin(math.pi*min(1,k*1.25))**1.2 if k<.8 else .55+.0*k)*(1-k**5*.92)))
    L.append(blade([(x+.075*(1-abs(2*i/45-.75))**1.0*.9,0,z) for i,(x,_,z) in enumerate(spine)][6:34],.010,.010))      # a second thin line running in front of it
    for q in range(6):      # feathers of light sweeping off the front of the limb, longest near the middle
        i=6+q*4; b=Vector(spine[i]); ln=.40*math.sin(math.pi*(q+1.4)/8)+.07; L.append(blade([tuple(b+Vector((.03+ln*(.30*u+.10*math.sin(u*3)),0,ln*(1.05*u-.10*u*u)))) for u in np.linspace(0,1,18)],.030,.010,lambda k:math.sin(math.pi*min(1,k*.80+.2))**.8))
    o=join(L,"SM_BowLimb"); paint(o,lambda v:(min(1,max(0,v.co.z)),0,0)); out(o,32)
    reset(); L=[ring(.155,.012),ring(.115,.0045)]
    for k in range(16):
        a=(k+.5)/16*2*math.pi; r1=.245 if k%2 else .205; d=Vector((0,math.cos(a),math.sin(a))); t=Vector((0,-math.sin(a),math.cos(a))); V=[d*.170+t*.013,d*.170-t*.013,d*r1]; V=[v+Vector((e,0,0)) for e in(-.007,.007) for v in V]; p=mesh_obj("l",V,[(0,1,2),(5,4,3),(0,3,4,1),(1,4,5,2),(2,5,3,0)],smooth=False); L.append(p); bm=bmesh.new(); bm.from_mesh(p.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(p.data); bm.free()
    o=join(L,"SM_BowSun"); paint(o,lambda v:(1,0,0)); out(o,32)
    # arrow: point at z=2, nock at z=-2
    reset(); L=[]
    leaf=lambda k:math.sin(math.pi*min(1,k**.62))**.9
    for r in range(2):
        b=blade([(0,0,z) for z in np.linspace(1.16,2.0,34)],.150 if r==0 else .095,.036,lambda k:(k/.30)**.8 if k<.30 else (1-((k-.30)/.70))**.88); 
        if r: b.data.transform(Matrix.Rotation(math.pi/2,4,'Z'))
        L.append(b)
    for s in range(4):      # barbs, swept back
        b=blade([(.05+.27*u-.05*u*u,0,1.24-.42*u**1.5) for u in np.linspace(0,1,20)],.040,.014,lambda k:(1-k)**.8*(.5+.5*min(1,k*5))); b.data.transform(Matrix.Rotation(s*math.pi/2+math.pi/4,4,'Z')); L.append(b)
    L.append(grid("s",np.array([[(math.cos(p)*w,math.sin(p)*w,z) for p in np.linspace(0,2*math.pi,10,endpoint=False)] for z,w in zip(np.linspace(-1.98,1.25,60),.022+.010*np.sin(np.linspace(0,math.pi,60)))]),close_u=True))
    for s in range(3):      # cords wound round the shaft, opening toward the head
        ph=s*2*math.pi/3; rows=[]
        for u in np.linspace(0,1,150):
            a=ph+u*4.6*math.pi; R_=.040+.060*u**2+.018*math.sin(u*math.pi); c=np.array([math.cos(a)*R_,math.sin(a)*R_,-1.25+2.40*u]); w=.0135*math.sin(math.pi*min(1,u*.96+.04))**.4+.001; e=np.array([math.cos(a),math.sin(a),0]); rows.append([tuple(c+e*w*math.cos(p)+np.array([0,0,1])*w*1.7*math.sin(p)) for p in np.linspace(0,2*math.pi,6,endpoint=False)])
        g=grid("c",np.array(rows),close_u=True); bm=bmesh.new(); bm.from_mesh(g.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(g.data); bm.free(); L.append(g)
    for s in range(3):      # fletching: five long feathers a side, like a wing folding
        for q in range(5):
            b=blade([(.03+(.30-.035*q)*(u**.8)*(1-.18*u),0,-1.18-.135*q-(.44+.02*q)*u**1.35) for u in np.linspace(0,1,20)],.043-.003*q,.009,lambda k:math.sin(math.pi*min(1,k*.80+.2))**.8); b.data.transform(Matrix.Rotation(s*2*math.pi/3+.5,4,'Z')); L.append(b)
    for z,R_ in((1.10,.13),(-1.10,.085)): r=ring(R_,.011,40); r.data.transform(Matrix.Translation((0,0,z))@Matrix.Rotation(math.pi/2,4,'Y')); L.append(r)
    o=join(L,"SM_GodArrow"); paint(o,lambda v:(min(1,max(0,v.co.z*.25+.5)),0,0)); out(o,32)
    # a look at all three together
    if "look" in sys.argv:
        import glob
        reset(); M=mat("g",(.9,.55,.12))
        for n_,ms in(("SM_BowLimb",[Matrix.Identity(4),Matrix.Rotation(math.pi,4,'X')]),("SM_BowSun",[Matrix.Identity(4)]),("SM_GodArrow",[Matrix.Rotation(math.pi/2,4,'Y')@Matrix.Scale(.5,4)])):
            bpy.ops.import_scene.fbx(filepath=ART+rf"\export\{n_}.fbx"); b=[o for o in bpy.context.selected_objects if o.type=="MESH"][0]; me=b.data; mw=b.matrix_world.copy()
            for m in ms: c=bpy.data.objects.new(n_,me); c.matrix_world=m@mw; bpy.context.scene.collection.objects.link(c)
            me.materials.clear(); me.materials.append(M); bpy.data.objects.remove(b)
        s=bpy.context.scene; ca=bpy.data.objects.new("c",bpy.data.cameras.new("c")); s.collection.objects.link(ca); ca.location=(1.6,-4.3,1.0); ca.rotation_euler=(Vector((.1,0,0))-ca.location).to_track_quat('-Z','Y').to_euler(); s.camera=ca; s.render.engine="BLENDER_WORKBENCH"; s.display.shading.light='STUDIO'; s.display.shading.show_cavity=True; s.render.resolution_x=1500; s.render.resolution_y=1100; s.render.filepath=r"C:\BattleOfGods\Saved\_bow.png"; bpy.ops.render.render(write_still=True)
