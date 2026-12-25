"""Props of the damage pass: the sword, the statue that swings it, the horse and the chariot, the serpent, the open stone hands, the wave. Metres, +X is forward."""
import sys; sys.argv=sys.argv if "--" in sys.argv else sys.argv+["--","none"]
src=open(r"C:\BattleOfGods\Art\scripts\cast_mesh.py").read().split('if PART=="rock":')[0]; exec(src)
def cid(c): q=c[1][0]; return (math.sin(q.x*127.1+q.y*311.7+q.z*74.7)*4375.85)%1
def lathe(name,prof,n=32,ax='X'):
    """prof: (along, radius)"""
    P=np.array([[(a,r*math.cos(t*2*math.pi/n),r*math.sin(t*2*math.pi/n)) for t in range(n)] for a,r in prof]); 
    if ax=='Y': P=P[...,[1,0,2]]
    if ax=='Z': P=P[...,[1,2,0]]
    o=grid(name,P,close_u=True); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o
def fix(o):
    bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o
def tube(name,pts,r,n=10):
    pts=[Vector(p) for p in pts]; R=r if callable(r) else (lambda u:r); P=[]; up=Vector((0,0,1))
    for i,p in enumerate(pts):
        d=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized(); s=d.cross(up if abs(d.z)<.95 else Vector((0,1,0))).normalized(); u=s.cross(d); k=R(i/(len(pts)-1)); P.append([p+s*math.cos(t*2*math.pi/n)*k+u*math.sin(t*2*math.pi/n)*k for t in range(n)])
    P=[[pts[0]]*n]+P+[[pts[-1]]*n]; return fix(grid(name,np.array([[tuple(v) for v in row] for row in P]),close_u=True))
if PART=="sword":
    reset()
    # a xiphos: leaf blade with a hard ridge and a groove either side, guard like two folded wings, ringed grip, lion-round pommel. Hand at 0, point at +X 1
    N=90; Y=13; P=np.zeros((N,Y*2-2,3))
    for i in range(N):
        u=i/(N-1); x=.085+.915*u; w=.034+.017*math.sin(min(1,u/.68)*math.pi*.86-.35)+.004 if u<.70 else (.0445*(1-((u-.70)/.30)**1.9)+.0008); w=w if u<.70 else min(w,.05); th=.0088*(1-u*.45)
        for j in range(Y): y=-1+2*j/(Y-1); a=abs(y); z=th*(1-a)**.80; z-=.0042*math.exp(-((a-.36)/.13)**2)*min(1,(1-u)*6)*min(1,u*20); P[i,j]=(x,y*w,max(z,.0004))
        for j in range(1,Y-1): q=P[i,Y-1-j]; P[i,Y-1+j]=(q[0],q[1],-q[2])
    b=fix(grid("b",P,close_u=True)); L=[b]
    for s in(-1,1): L.append(tube("g",[(.080+.030*math.sin(k/14*2.2),s*k/14*.105,0) for k in range(15)],lambda u:.0155*(1-u*.35)*(1.25 if u>.86 else 1)))
    L.append(lathe("gc",[(.050,0),(.052,.020),(.066,.026),(.086,.026),(.10,.015),(.105,0)])); pr=[(-.055,0)]; 
    for k in range(41): u=k/40; pr.append((-.055+.108*u,.0125+.0032*math.sin(u*math.pi)+.0016*math.cos(u*2*math.pi*7)))
    pr.append((.053,0)); L.append(lathe("gr",pr,24)); L.append(lathe("pm",[(-.108,0),(-.106,.012),(-.098,.021),(-.083,.0265),(-.068,.021),(-.060,.014),(-.055,0)]))
    o=join(L,"SM_Sword"); paint(o,lambda v:(min(1,max(0,v.co.x)),0,0)); out(o,26)
if PART=="chariot":
    reset(); W=[]
    # wheel: rim with studs, eight turned spokes, lion hub. Axle along Y, centre at 0
    R=.52; n=72; T=16; P=np.array([[((R+.034*math.cos(t*2*math.pi/T))*math.cos(a*2*math.pi/n),.030*math.sin(t*2*math.pi/T)*1.15,(R+.034*math.cos(t*2*math.pi/T))*math.sin(a*2*math.pi/n)) for a in range(n)] for t in range(T+1)]); W.append(fix(grid("r",P,close_u=True)))
    for k in range(8):
        a=k*math.pi/4; d=Vector((math.cos(a),0,math.sin(a))); pts=[d*(.06+.45*i/16) for i in range(17)]; W.append(tube("s",pts,lambda u:.016+.012*math.exp(-((u-.5)/.10)**2)+.010*math.exp(-(u/.12)**2)+.010*math.exp(-((1-u)/.12)**2)))
    W.append(lathe("h",[(-.13,0),(-.125,.035),(-.10,.052),(-.05,.075),(.05,.075),(.10,.052),(.125,.035),(.13,0)],24,'Y'))
    for k in range(16): a=(k+.5)*math.pi/8; W.append(lathe("st",[(-.052,0),(-.045,.018),(.045,.018),(.052,0)],8,'Y')); W[-1].data.transform(Matrix.Translation((math.cos(a)*R,0,math.sin(a)*R)))
    o=join(W,"SM_Wheel"); paint(o,lambda v:(0,0,0)); out(o,40)
    # body: a curved shield of a front, open at the back, on an axle, with a long pole and a yoke. The axle is at 0, forward +X
    L=[]; m=60; H=24; P=np.zeros((H,m,3)); Q=np.zeros((H,m,3))
    for i in range(m):
        a=(i/(m-1)-.5)*2*2.45; fr=max(0,math.cos(a*.5)); top=.46+.42*fr**1.5
        for j in range(H):
            v=j/(H-1); r=1+.10*v; x=.12+.46*math.cos(a)*r; y=.44*math.sin(a)*r; z=.10+top*v; e=.018 if v<.97 else .034; P[j,i]=(x,y,z); d=Vector((math.cos(a),math.sin(a),0)); Q[j,i]=(x-d.x*.03,y-d.y*.03,z)
    for A in(P,Q): L.append(grid("w",A))
    rim=[tuple((P[-1,i]+Q[-1,i])/2) for i in range(m)]; L.append(tube("rim",rim,.030)); L.append(tube("bot",[tuple((P[0,i]+Q[0,i])/2) for i in range(m)],.028))
    for s in(0,-1): L.append(tube("e",[tuple((P[j,s]+Q[j,s])/2) for j in range(H)],.030)); c=P[-1,s]; L.append(lathe("k",[(-.055,0),(-.04,.04),(0,.056),(.04,.04),(.055,0)],16)); L[-1].data.transform(Matrix.Translation(c))
    # a sun beaten into the front
    for k in range(14):
        a=k*2*math.pi/14; r0,r1=.115,.24 if k%2 else .19
        def on(p,q): ang=p/.50; f=.50; return Vector((.12+.46*math.cos(ang)*1.05+.022,.44*math.sin(ang)*1.05,.55+q))
        L.append(tube("ry",[on(math.cos(a)*(r0+(r1-r0)*t/6),math.sin(a)*(r0+(r1-r0)*t/6)) for t in range(7)],lambda u:.017*(1-u)+.002,6))
    L.append(lathe("sd",[(-.02,0),(0,.095),(.02,.085),(.045,.05),(.055,0)],24)); L[-1].data.transform(Matrix.Translation((.60,0,.55)))
    fl=lathe("f",[(-.02,0),(-.02,.45),(.02,.45),(.02,0)],40,'Z'); fl.data.transform(Matrix.Translation((.10,0,.10))@Matrix.Diagonal((1.06,1,1,1))); L.append(fl); L.append(tube("ax",[(0,-.62,0),(0,0,0),(0,.62,0)],.040)); L.append(tube("pole",[(.40,0,.06),(.8,0,.02),(1.4,0,.08),(2.0,0,.30),(2.5,0,.62),(2.75,0,.80)],.034)); L.append(tube("yk",[(2.62,y/10*.72,.78+.10*math.cos(y/10*math.pi*2)) for y in range(-10,11)],.030))
    o=join(L,"SM_Chariot"); paint(o,lambda v:(0,0,0)); out(o,40)
if PART=="horse":
    import glob
    reset(); bpy.ops.import_scene.gltf(filepath=r"C:\BattleOfGods\Art\dl_horse\30b503df-69cf-4086-b323-f1dcbb95a7c4.glb"); A=next(o for o in bpy.data.objects if o.type=="ARMATURE"); H=bpy.data.objects["Horse"]; act=next(a for a in bpy.data.actions if a.name.endswith("Run")); A.animation_data_create(); A.animation_data.action=act
    for tr in A.animation_data.nla_tracks: tr.mute=True
    for mt in H.modifiers: print("[mod",mt.type)
    bm=bmesh.new(); bm.from_mesh(H.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.0005); bm.to_mesh(H.data); bm.free(); sb=H.modifiers.new("s","SUBSURF"); sb.levels=sb.render_levels=2; sm=H.modifiers.new("m","SMOOTH"); sm.factor=.5; sm.iterations=2; sc=bpy.context.scene; F=[]; K=20
    for k in range(K):
        sc.frame_set(k); bpy.context.view_layer.update(); e=H.evaluated_get(bpy.context.evaluated_depsgraph_get()); me=e.to_mesh(); v=np.zeros(len(me.vertices)*3); me.vertices.foreach_get("co",v); M=np.array(H.matrix_world); v=v.reshape(-1,3)@M[:3,:3].T+M[:3,3]; F.append(v)
        if k==0: faces=[tuple(p.vertices) for p in me.polygons]
        e.to_mesh_clear()
    F=np.stack(F); print("[ frames",F.shape,F.min((0,1)),F.max((0,1)), "loop gap",abs(F[0]-F[-1]).max()); 
    zlo=F[...,2].min(); lo,hi=F.min((0,1)),F.max((0,1)); front=1; hd=F.mean(0); top=hd[hd[:,2]>hd[:,2].max()-.8]; sgn=1 if top[:,1].mean()>0 else -1; print("[ head side",sgn); S=2.75/(hi[1]-lo[1]); G=np.stack([F[...,1]*sgn*S,-F[...,0]*sgn*S,(F[...,2]-zlo)*S],-1); G[...,0]-=(G[...,0].max()+G[...,0].min())/2
    t=np.arange(K)*2*math.pi/K; mean=G.mean(0); c=[(G*np.cos(t*h)[:,None,None]).sum(0)*2/K for h in(1,2)]; s=[(G*np.sin(t*h)[:,None,None]).sum(0)*2/K for h in(1,2)]; rec=mean+sum(c[h-1]*np.cos(t*h)[:,None,None]+s[h-1]*np.sin(t*h)[:,None,None] for h in(1,2)); print("[ fourier error max",abs(rec-G).max(),"mean",abs(rec-G).mean(),"size",mean.min(0),mean.max(0))
    o=mesh_obj("SM_Horse",G[4],faces); fl=np.concatenate([c[0],s[0],c[1],s[1]],1); off=mean-G[4]; me=o.data; print("[ verts",len(G[4]))
    li=np.zeros(len(me.loops),int); me.loops.foreach_get("vertex_index",li); u0=me.uv_layers.new(name="UV0"); D=np.concatenate([fl,off],1)    # 15 numbers; the mesh itself is one frozen stride, for its normals
    D[:,[1,4,7,10,13]]*=-1; prs=[(0,1),(2,3),(4,5),(6,7),(8,9),(10,11),(12,13)]
    for i,(a,b) in enumerate(prs): l=me.uv_layers.new(name=f"M{i}"); d=np.stack([D[li,a],1-D[li,b]],1).astype(np.float32); l.data.foreach_set("uv",d.ravel())
    oz=D[:,14]; print("[ oz",oz.min(),oz.max()); paint(o,lambda v:(min(1,max(0,.5+oz[v.index]*1.0)),0,0)); out(o)
if PART=="serpent":
    reset(); rn=np.random.default_rng(5)
    def scaly(P,nu,nv,amt):      # raised plates like the arena's paving
        return P
    # one ring of the body: a collar of overlapping slabs. Axis X, length 1, radius .5
    L=[]; n=11
    for k in range(n):
        a=k*2*math.pi/n+.12*rn.uniform(-1,1); o=cutrock("s",rn,.5,9,sq=(1.25,.36,.17)); o.data.transform(Matrix.Rotation(a-math.pi/2,4,'X')@Matrix.Translation((0,0,.40))@Matrix.Rotation(-.20,4,'Y')@Matrix.Rotation(rn.uniform(-.12,.12),4,'Z')); L.append(o)
    for k in range(3): o=cutrock("sp",rn,.5,9,sq=(.52,.12,.42)); o.data.transform(Matrix.Translation((-.30+.30*k,0,.52))@Matrix.Rotation(-.75,4,'Y')); L.append(o)
    c=lathe("c",[(-.66,.30),(-.6,.38),(0,.42),(.6,.38),(.66,.30)],24); L.append(c); paint(c,lambda v:(.95,.5,0)); o=join(L,"SM_SnakeBody"); [v.co.__setitem__(slice(None),v.co) for v in ()]; 
    m=o.modifiers.new("d","DECIMATE"); m.ratio=.30; apply_mods(o); out(o,28)
    # head: broad and flat like a viper's, brow slabs, nostrils, eyes sunk under the brow, long fangs. Neck at 0, snout at +X 1.5
    def loft(name,ks,n=40):
        P=[]
        for x,w,zt,zb,p in ks:
            row=[]
            for t in range(n):
                a=t*2*math.pi/n; c_,s_=math.cos(a),math.sin(a); y=w*math.copysign(abs(c_)**p,c_); z=(zt if s_>0 else -zb)*abs(s_)**p; row.append((x,y,z))
            P.append(row)
        P=[[(ks[0][0],0,0)]*n]+P+[[(ks[-1][0],0,(ks[-1][2]-ks[-1][3])/2)]*n]; return fix(grid(name,np.array(P),close_u=True))
    def rocky(o,s,amt,pl=0):
        for i in range(3): m=o.modifiers.new("s","SUBSURF"); m.levels=1
        apply_mods(o); 
        me=o.data; me.update(); N=[v.normal.copy() for v in me.vertices]; cr=[]; so=Vector((s,s*2,s*3))
        for v,n in zip(me.vertices,N):
            q=v.co*1.0; V_=noise.voronoi(v.co*3.6+so); cell=V_[0]; k=max(0,1-(cell[1]-cell[0])/.10); cr.append(k*.9); v.co+=n*amt*(.9*noise.noise(v.co*2.5+so)+.35*noise.noise(v.co*7+so)-.85*k+ 1.1*(cid(V_)-.5)*(1-k))
        me.update(); paint(o,lambda v:(cr[v.index],.5,max(0,v.normal.z))); return o
    up=rocky(loft("u",[(-.10,.40,.36,.20,.9),(.15,.56,.44,.12,.85),(.42,.66,.46,.05,.8),(.68,.60,.40,.04,.8),(.95,.46,.32,.05,.8),(1.22,.36,.26,.07,.8),(1.42,.27,.20,.08,.85),(1.52,.15,.10,.06,.9)]),3,.040); L=[up]
    for s in(-1,1):
        b=cutrock("br",rn,.5,9,sq=(.74,.24,.22)); b.data.transform(Matrix.Translation((.78,s*.42,.33))@Matrix.Rotation(s*-.32,4,'Z')@Matrix.Rotation(.30,4,'Y')@Matrix.Rotation(s*.35,4,'X')); L.append(b)
        e=lathe("ey",[(-.07,0),(-.05,.05),(0,.075),(.05,.05),(.07,0)],14); e.data.transform(Matrix.Translation((.84,s*.50,.20))); paint(e,lambda v:(1,1,1)); L.append(e)
        h=cutrock("hn",rn,.5,8,sq=(1.05,.17,.17)); h.data.transform(Matrix.Translation((-.06,s*.40,.50))@Matrix.Rotation(s*-.30+math.pi,4,'Z')@Matrix.Rotation(-.55,4,'Y')); L.append(h)
        for fx_,ln in((1.30,.44),(1.05,.22),(.86,.18),(.66,.15)):
            f=tube("fg",[(fx_-.10*(k/8)**2*ln*4,s*(.30 if fx_>1.2 else .40 if fx_>1 else .46),.02-ln*k/8) for k in range(9)],lambda u:(.052 if ln>.3 else .034)*(1-u)**.8+.002,8); paint(f,lambda v:(0,.9,1)); L.append(f)
    for k in range(5): o=cutrock("cr",rn,.5,8,sq=(.40-.03*k,.10,.34-.03*k)); o.data.transform(Matrix.Translation((.10+.24*k,0,.50-.05*k))@Matrix.Rotation(-.8,4,'Y')); L.append(o)
    o=join(L,"SM_SnakeHead"); m=o.modifiers.new("d","DECIMATE"); m.ratio=.35; apply_mods(o); out(o,30)
    # jaw: hinge at 0
    J=[rocky(loft("j",[(-.12,.34,.05,.18,.9),(.15,.50,.03,.24,.85),(.5,.54,.02,.24,.8),(.85,.40,.03,.19,.8),(1.12,.28,.04,.14,.85),(1.28,.14,.04,.08,.9)]),8,.034)]
    for s in(-1,1):
        for fx_,ln in((1.12,.28),(.86,.16),(.62,.14)): f=tube("fg",[(fx_-.05*(k/6)**2,s*(.22 if fx_>1 else .36),ln*k/6) for k in range(7)],lambda u:(.040 if ln>.2 else .030)*(1-u)**.8+.002,8); paint(f,lambda v:(0,.9,1)); J.append(f)
    o=join(J,"SM_SnakeJaw"); m=o.modifiers.new("d","DECIMATE"); m.ratio=.35; apply_mods(o); out(o,30)
if PART=="wave":
    # a wall of water about to fall: thick back, hollow face, a lip that breaks into claws. Moves to +X, 1 wide (Y), 1 high. UV: x across, y from the back foot over the crest to the front foot
    reset(); nu,nv=240,110; rn=np.random.default_rng(2)
    cp=[(-.95,0),(-.62,.10),(-.38,.36),(-.20,.68),(-.02,.93),(.20,1.0),(.38,.90),(.46,.74),(.40,.66),(.26,.72),(.14,.70),(.05,.50),(.06,.26),(.18,.08),(.36,0)]
    def cr(P,t):
        n=len(P)-1; i=min(int(t*n),n-1); f=t*n-i; g=lambda k:np.array(P[min(max(k,0),n)],float); a,b,c,d=g(i-1),g(i),g(i+1),g(i+2); return .5*((2*b)+(-a+c)*f+(2*a-5*b+4*c-d)*f*f+(-a+3*b-3*c+d)*f**3)
    pr=np.array([cr(cp,j/(nv-1)) for j in range(nv)]); P=np.zeros((nv,nu,3)); U=np.zeros((nv,nu,2)); C=np.zeros((nv,nu)); lip=6.6/14
    fing=lambda y:abs(noise.noise(Vector((y*9.0,1.3,0))))*1.0+.55*abs(noise.noise(Vector((y*23,4.1,0))))
    for i in range(nu):
        y=i/(nu-1)-.5; ed=min(1,(.5-abs(y))/.17); ed=ed*ed*(3-2*ed); h=(.36+.64*ed)*(1+.16*noise.noise(Vector((y*4.2,0,0)))); sx=.12*noise.noise(Vector((y*3,7,0)))-.22*(1-ed); fg=fing(y)
        for j in range(nv):
            v=j/(nv-1); x,z=pr[j]; k=math.exp(-((v-lip-.045)/.055)**2); x+=k*(fg*.55-.10)*ed; z-=k*(fg*.38-.06)*ed; w=noise.noise(Vector((y*7,v*5,2)))*.030*min(1,z*3); P[j,i]=(x*(.55+.45*h)+sx+w,y*(1+.05*z),max(0,z*h+w*.5) if 0<j<nv-1 else 0); U[j,i]=(i/(nu-1),v); C[j,i]=k*min(1,fg*1.6)
    o=grid("SM_Wave",P,uv=U); Cf=C.reshape(-1); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); f=min(bm.faces,key=lambda f:f.calc_center_median().x); 
    if f.normal.x>0: bmesh.ops.reverse_faces(bm,faces=bm.faces)
    bm.to_mesh(o.data); bm.free(); paint(o,lambda v:(float(Cf[v.index]),max(0,min(1,v.co.z)),0)); out(o)
if PART=="hand":
    # both of his hands, open and a little cupped, turned to stone. Fingers up (+Z), palm to +X, wrist at 0, 1 high
    bpy.ops.wm.open_mainfile(filepath=ART+r"\hero\rigged.blend"); A=next(o for o in bpy.data.objects if o.type=="ARMATURE"); M=max((o for o in bpy.data.objects if o.type=="MESH" and o.find_armature()),key=lambda o:len(o.data.vertices)); bpy.context.scene.frame_set(1); A.data.pose_position='POSE'; pb=A.pose.bones
    for b in pb: b.matrix_basis=Matrix.Identity(4)
    bpy.context.view_layer.update(); H=lambda n: pb[n].head.copy(); f=(H("middle_01_r")-H("hand_r")).normalized(); y=(H("pinky_01_r")-H("index_01_r")); y=(y-f*y.dot(f)).normalized(); dn=f.cross(y); probe=(H("middle_03_r")-H("middle_01_r")).normalized(); sg=1 if probe.dot(dn)>0 else -1; palm=dn*sg
    def spin(n,ax,a): b=pb[n]; h=b.head.copy(); b.matrix=Matrix.Translation(h)@Matrix.Rotation(a,4,ax)@Matrix.Translation(-h)@b.matrix; bpy.context.view_layer.update()
    ax=f.cross(palm).normalized()
    for i,n in enumerate(("index","middle","ring","pinky")):
        spin(f"{n}_01_r",palm,(-.16,-.04,.08,.20)[i]*(-1 if y.cross(f).dot(palm)>0 else 1))
        for j,a in((1,.10),(2,.22),(3,.16)): spin(f"{n}_0{j}_r",ax,a)
    spin("thumb_01_r",f.cross(y).normalized(),.0)
    keep={g.index for g in M.vertex_groups if g.name.endswith("_r") and any(k in g.name for k in("hand","thumb","index","middle","ring","pinky","lowerarm"))}; ev=M.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); W=M.matrix_world; h=A.matrix_world@H("hand_r"); el=A.matrix_world@H("lowerarm_r"); R3=A.matrix_world.to_3x3(); L=(h-el).length
    P=[W@v.co for v in ev.vertices]; ok=[sum(g.weight for g in v.groups if g.group in keep)>.5 and (p-h).dot((h-el).normalized())>-L*.40 for v,p in zip(M.data.vertices,P)]; Z=(R3@f).normalized(); X=(R3@palm).normalized(); X=(X-Z*X.dot(Z)).normalized(); Y=Z.cross(X); idx={}; V=[]; Fc=[]
    for q in ev.polygons:
        if all(ok[i] for i in q.vertices):
            for i in q.vertices:
                if i not in idx: idx[i]=len(V); d=P[i]-h; V.append(Vector((d.dot(X),d.dot(Y),d.dot(Z))))
            Fc.append([idx[i] for i in q.vertices])
    lo=min(v.z for v in V); k=1/(max(v.z for v in V)-lo); V=[Vector((v.x*k*1.10,v.y*k*1.06,(v.z-lo)*k)) for v in V]; o=mesh_obj("SM_HandR",V,Fc)
    for x in list(bpy.data.objects):
        if x!=o: bpy.data.objects.remove(x)
    bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.0012); bmesh.ops.holes_fill(bm,edges=[e for e in bm.edges if e.is_boundary],sides=0); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); print("[ open edges",sum(e.is_boundary for e in bm.edges),len(bm.verts)); bm.to_mesh(o.data); bm.free(); ds=o.modifiers.new("s","SUBSURF"); ds.levels=1 if len(o.data.vertices)>4000 else 2; ds=o.modifiers.new("s","SMOOTH"); ds.factor=.5; ds.iterations=2; apply_mods(o); so=Vector((4,9,2)); me=o.data; me.update(); N=[v.normal.copy() for v in me.vertices]; ck=[]
    for v,n in zip(me.vertices,N):
        V_=noise.voronoi(v.co*8.5+so+noise.noise_vector(v.co*5)*.25); c=V_[0]; e=max(0,1-(c[1]-c[0])/.085); ck.append(e); q=cid(V_)-.5; v.co+=n*(.022*q*(1-e)-.014*e+.010*noise.noise(v.co*6+so)+.004*noise.noise(v.co*22+so))
    me.update(); paint(o,lambda v:(ck[v.index]*.85,.5,max(0,v.normal.z))); mm=o.modifiers.new("d","DECIMATE"); mm.ratio=min(1,26000/len(me.polygons)); apply_mods(o); o2=o.copy(); o2.data=o.data.copy(); o2.name=o2.data.name="SM_HandL"; bpy.context.scene.collection.objects.link(o2); print("[ hand",len(o.data.vertices),[round(c,2) for c in o.dimensions]); out(o,30)
    for v in o2.data.vertices: v.co.y=-v.co.y
    o2.data.flip_normals(); out(o2,30)
if PART=="statue":
    # the thunder god of the rim, his bolt taken away and his throwing arm cut free at the shoulder so that it can swing. Faces +X, feet at 0
    bpy.ops.wm.open_mainfile(filepath=ART+r"\blend\god_Zeus.blend"); o=next(x for x in bpy.data.objects if x.type=="MESH"); me=o.data; n=len(me.vertices); par=np.arange(n)
    E=np.zeros(len(me.edges)*2,int); me.edges.foreach_get("vertices",E); E=E.reshape(-1,2)
    lab=np.arange(n)
    for _ in range(400):
        m=np.minimum(lab[E[:,0]],lab[E[:,1]]); new=lab.copy(); np.minimum.at(new,E[:,0],m); np.minimum.at(new,E[:,1],m); new=new[new]
        if (new==lab).all(): break
        lab=new
    V=np.zeros(n*3); me.vertices.foreach_get("co",V); V=V.reshape(-1,3); u,cn=np.unique(lab,return_counts=True); print("[ parts",len(u),sorted(cn)[-6:])
    keep=np.zeros(n,bool)
    for a,c in zip(u,cn):
        q=V[lab==a]; e=q.max(0)-q.min(0); bolt=c<4000 and q[:,2].min()>8 and q[:,1].mean()>2.2
        if not bolt: keep[lab==a]=True
    V2=V.copy(); V2[:,0]=-V[:,0]; V2[:,1]=-V[:,1]                # turned to face +X; the throwing arm is now at -Y
    big=V2[keep]; print("[ box",big.min(0),big.max(0))
    for yy in np.arange(-6,5,.5): s=big[abs(big[:,1]-yy)<.12]; s=s[s[:,2]>7.5]; print("[ y",round(yy,1),len(s),s.min(0).round(2) if len(s) else "",s.max(0).round(2) if len(s) else "")
    a=math.radians(-41.5); ca,sa=math.cos(a),math.sin(a); V3=np.stack([V2[:,0]*ca-V2[:,1]*sa,V2[:,0]*sa+V2[:,1]*ca,V2[:,2]],1); keep&=~((V3[:,1]>1.75)&(V3[:,0]<-3.6)); me.vertices.foreach_set("co",V3.ravel()); bm=bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[v for v,k in zip(bm.verts,keep) if not k],context='VERTS'); bm.to_mesh(me); bm.free(); me.update()
    m=o.modifiers.new("d","DECIMATE"); m.ratio=60000/len(me.polygons); apply_mods(o)
    SH=Vector((-2.35,.95,10.25)); nr=Vector((-1,0,.18)).normalized()      # the shoulder he swings from
    def part(name,arm):
        x=o.copy(); x.data=o.data.copy(); x.name=x.data.name=name; bpy.context.scene.collection.objects.link(x); bm=bmesh.new(); bm.from_mesh(x.data); c=SH+nr*(.42 if not arm else -.10)
        def is_arm(v): return 9.2<v.z<12.4 and (v-SH).dot(nr)>-1.0 and (v.z<11.35 or v.x<-4)
        g=[f for f in bm.faces if is_arm(f.calc_center_median())]; gs=set(g); ed={e for f in g for e in f.edges}; vs={v for f in g for v in f.verts}; bmesh.ops.bisect_plane(bm,geom=list(gs|ed|vs),dist=1e-4,plane_co=c,plane_no=nr); kill=[f for f in bm.faces if (is_arm(f.calc_center_median()) and (f.calc_center_median()-c).dot(nr)>0)!=arm]; bmesh.ops.delete(bm,geom=kill,context='FACES'); bmesh.ops.holes_fill(bm,edges=[e for e in bm.edges if e.is_boundary and is_arm(e.verts[0].co) and abs((e.verts[0].co-c).dot(nr))<.01],sides=0); bmesh.ops.recalc_face_normals(bm,faces=bm.faces) if arm else None; bm.to_mesh(x.data); bm.free(); return x
    b=part("SM_StatueBody",False); r=part("SM_StatueArm",True)
    # a round beaten shoulder plate over the joint, with a sun's rays round it
    pl=lathe("p",[(-.62,1.02),(-.30,1.12),(.05,1.08),(.36,.90),(.60,.60),(.72,.24),(.74,0)],40,'X'); pl.data.transform(Matrix.Translation(SH+Vector((0,0,.05)))@Matrix.Rotation(math.pi,4,'Z')@Matrix.Rotation(-.25,4,'Y')@Matrix.Diagonal((1,.92,.86,1))); r2=[r,pl]
    for k in range(12): a=k*math.pi/6; f=tube("t",[(-.62+.02*q,math.cos(a)*(1.02+.055*q),math.sin(a)*(1.02+.055*q)) for q in range(9)],lambda u:.13*(1-u)+.004,6); f.data.transform(Matrix.Translation(SH+Vector((0,0,.05)))@Matrix.Rotation(math.pi,4,'Z')@Matrix.Rotation(-.25,4,'Y')@Matrix.Diagonal((1,.92,.86,1))); r2.append(f)
    for q in r2: q.data.materials.clear(); [p.__setattr__("use_smooth",True) for p in q.data.polygons]
    r=join(r2,"SM_StatueArm"); r.data.transform(Matrix.Translation(-SH)); b.data.materials.clear(); h=max((v.co for v in r.data.vertices),key=lambda p:-p.x); print("[ shoulder",SH,"hand",h)
    for q in(b,r): paint(q,lambda v:(0,0,0)); out(q,50)
