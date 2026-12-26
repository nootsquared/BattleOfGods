"""what makes each area a place: things that stand against or hang on its walls. x along the wall, y out into the room, z up, 0 at the foot of the wall. props_u.py -- name ..."""
import sys; A_=sys.argv[sys.argv.index("--")+1:]; sys.argv=sys.argv[:sys.argv.index("--")+1]
src=open(r"C:\BattleOfGods\Art\under\parts.py",encoding="utf8").read(); exec(src[:src.rindex("reset()")]); reset()
from mathutils import Matrix
class K:
    """one thing, built of parts in several materials"""
    def __init__(s,name,seed=1): s.n=name; s.P=[]; s.B={}; s.r=random.Random(seed)
    def b(s,m): return s.B.setdefault(m,Bl(len(s.B)*7+3))
    def add(s,o,m,sm=34): o.data.materials.clear(); o.data.materials.append(mat(m,(.5,.5,.5))); o.data.polygons.foreach_set("use_smooth",[True]*len(o.data.polygons)); o.data.set_sharp_from_angle(angle=math.radians(sm)); s.P.append(o); return o
    def box(s,m,x0,x1,y0,y1,z0,z1,j=.004,rot=0,tilt=0): s.b(m).box(x0,y0,x1,y1,z0,z1,j,rot,tilt)
    def rod(s,m,a,b,r0,r1=None,n=10):
        a,b=Vector(a),Vector(b); r1=r0 if r1 is None else r1; d=(b-a).normalized(); u=d.orthogonal().normalized(); w=d.cross(u); P=np.array([[tuple(c+(u*math.cos(t)+w*math.sin(t))*r) for t in np.linspace(0,2*math.pi,n,endpoint=False)] for c,r in ((a,1e-3),(a,r0),(b,r1),(b,1e-3))]); return s.add(grid("rod",P,close_u=True),m,40)
    def lathe(s,m,prof,at=(0,0,0),rx=0,rz=0,sc=1,n=40): o=lathe("l",prof,n,math.dist(prof[0],prof[-1])>1e-4); o.data.transform(Matrix.Translation(at)@Matrix.Rotation(rz,4,'Z')@Matrix.Rotation(rx,4,'X')@Matrix.Scale(sc,4)); return s.add(o,m)
    def plank(s,m,a,b,w,t):       # a beam from a to b, w wide (along x), t thick
        a,b=Vector(a),Vector(b); d=(b-a); L=d.length; o=box("pl",w,t,L,(0,0,0),.02,2); q=Vector((0,0,1)).rotation_difference(d.normalized()).to_matrix().to_4x4(); o.data.transform(Matrix.Translation((a+b)/2)@q); return s.add(o,m)
    def out(s,rays=14,dist=.8,seg=1):
        for m,b in s.B.items():
            o=mesh_obj("bl",b.V,b.F,smooth=True); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free(); q=o.modifiers.new("b","BEVEL"); q.width=.022; q.segments=2; q.limit_method='ANGLE'; q.angle_limit=math.radians(25); apply_mods(o); o.data.materials.append(mat(m,(.5,.5,.5))); s.P.append(o)
        for o in s.P:
            bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free()
        o=join(s.P,s.n); fin_(o,s.n,None,rays,dist)
W,BZ,IR,GO,MA,DK,TE,RD,VO="UWood","UBronze","UIron","UGold","UMarble","UDark","UTerra","UCloth","UVoid"
def spear(k,x,y0,y1,L,m=BZ,lean=0.):
    a=Vector((x,y0,.10)); b=Vector((x+lean,y1,L)); d=(b-a).normalized(); k.rod(W,a,b,.028,.022,8); u=d; o=lathe("bl",[(0,-.06),(.034,-.06),(.034,.10),(.02,.13),(.055,.26),(.072,.34),(.05,.50),(.002,.66)],10); q=Vector((0,0,1)).rotation_difference(d).to_matrix().to_4x4(); o.data.transform(Matrix.Translation(b)@q@Matrix.Diagonal((1,.35,1,1))); k.add(o,m,30)
def shield(k,x,y,z,r,face=BZ,rim=GO,boss=GO,tilt=0.):
    M=Matrix.Translation((x,y,z))@Matrix.Rotation(-math.pi/2+tilt,4,'X')
    for p,m in (([(0,.20),(.25*r,.19),(.55*r,.155),(.80*r,.09),(.90*r,.045)],face),([(.88*r,.02),(.88*r,.07),(.94*r,.095),(1.*r,.07),(1.01*r,.02),(.96*r,-.02),(.88*r,-.02)],rim),([(0,.30),(.06*r,.29),(.12*r,.25),(.16*r,.205),(.17*r,.18)],boss)): o=lathe("sh",p,48,math.dist(p[0],p[-1])>1e-4); o.data.transform(M); k.add(o,m,40)
    for i in range(12):
        t=i*math.pi/6; V=[(.20*r*math.cos(t-.10),.20*r*math.sin(t-.10),.205),(.20*r*math.cos(t+.10),.20*r*math.sin(t+.10),.205),(.62*r*math.cos(t),.62*r*math.sin(t),.155),(.38*r*math.cos(t),.38*r*math.sin(t),.225)]; o=mesh_obj("ray",V,[(0,1,3),(1,2,3),(2,0,3)]); o.data.transform(M); k.add(o,rim,20)
def frame_arch(k,w,h,m=MA,dep=.34,th=.34,y=0.,jamb=None):
    r=w/2; zs=h-r
    for s_ in (-1,1):
        x0,x1=(-r-th,-r) if s_<0 else (r,r+th); n=max(2,round(zs/.62)); [k.box(m,x0,x1,y-.42,y+dep,zs*i/n,zs*(i+1)/n-.006) for i in range(n)]; k.box(m,x0-.05,x1+.05,y-.42,y+dep+.06,zs-.10,zs+.10)
    B=k.b(m); N=11
    for i in range(N):
        t0,t1=math.pi*i/N+.004,math.pi*(i+1)/N-.004; T=th+(.12 if i==N//2 else 0); e=.05 if i==N//2 else 0; P=[]
        for yy in (y-.42,y+dep+e):
            for q,rr in ((t0,r),(t0,r+T),(t1,r+T),(t1,r)): P.append((-rr*math.cos(q),yy,zs+.10+rr*math.sin(q)))
        B.hexa(P)
def void(k,w,h,y=.012,flat=False,m=VO):
    r=w/2; P=[(-r,0),(r,0)]+([(r,h),(-r,h)] if flat else [(r*math.cos(t),h-r+.10+r*math.sin(t)) for t in np.linspace(0,math.pi,17)]); o=mesh_obj("v",[(x,y,z) for x,z in P],[tuple(range(len(P)))]); u=o.data.uv_layers.new(name="UVMap"); [setattr(u.data[l.index],"uv",(P[l.vertex_index][0],-1-P[l.vertex_index][1] if m==DK else P[l.vertex_index][1])) for l in o.data.loops]; k.add(o,"UDeep")
# ------------------------------------------------ the armoury
def p_Rack():
    k=K("SM_U_Rack",3); 
    for x in (-1.75,1.75): k.box(W,x-.09,x+.09,.12,.32,0,2.95); k.plank(W,(x,.95,.05),(x,.30,1.15),.14,.12); k.box(BZ,x-.12,x+.12,.09,.35,2.86,3.02)
    for z,y in ((.20,.62),(1.30,.36),(2.55,.36)): k.box(W,-1.95,1.95,y-.13,y-.01,z,z+.16)
    for i in range(9): x=-1.5+i*.375; spear(k,x,.66,.44,3.0+k.r.uniform(-.12,.25),lean=k.r.uniform(-.05,.05))
    for x in (-1.0,1.0): shield(k,x,.86,1.62,.56,BZ if x<0 else RD); k.box(IR,x-.05,x+.05,.30,.90,1.98,2.06); k.box(IR,x-.05,x+.05,.84,.90,1.80,2.06)
    k.out()
def p_Shields():
    k=K("SM_U_Shields",4); 
    for x,z,r,f in ((0,3.25,1.02,RD),(-1.62,2.35,.70,BZ),(1.62,2.35,.70,BZ)): shield(k,x,.19,z,r,f)
    for s in (-1,1):
        yy=.05 if s<0 else .115; a,b=Vector((-s*1.75,yy,1.35)),Vector((s*1.55,yy,5.0)); k.rod(W,a,b,.035,.03,8); o=lathe("t",[(0,0),(.05,.0),(.04,.10),(.10,.30),(.0,.80)],10); q=Vector((0,0,1)).rotation_difference((b-a).normalized()).to_matrix().to_4x4(); o.data.transform(Matrix.Translation(b)@q@Matrix.Diagonal((1,.4,1,1))); k.add(o,GO,30)
    k.out()
# ------------------------------------------------ cells and beasts
def p_Cell():
    k=K("SM_U_Cell",5); w,h=2.7,3.5; void(k,w,h); frame_arch(k,w,h,"UTrav")
    for i in range(9):
        x=-w/2+w*(i+.5)/9; top=h-w/2+.1+math.sqrt(max(0,(w/2)**2-x*x)); bend=.10 if i==5 else 0
        k.rod(IR,(x,.16,0),(x+bend,.16+bend*.5,1.7),.042,n=8); k.rod(IR,(x+bend,.16+bend*.5,1.7),(x,.16,top),.042,n=8)
    for z in (.45,1.25,2.45): k.box(IR,-w/2,w/2,.11,.20,z,z+.11)
    k.box(BZ,.50,.92,.12,.30,1.22,1.66); [k.lathe(BZ,[(0,.05),(.05,.045),(.06,0)],(x,.21,z),-math.pi/2) for x in (-1.1,-.5,.1,1.1) for z in (.505,1.305,2.505)]
    # a chain and its ring beside the door
    for i in range(9):
        o=lathe("ln",arc(.075,0,.018,0,360,8),14,False); o.data.transform(Matrix.Translation((2.15,.12+.02*(i%2),2.5-i*.14))@Matrix.Rotation((i%2)*math.pi/2,4,'Z')@Matrix.Rotation(math.pi/2,4,'X')@Matrix.Diagonal((.8,1.25,1,1))); k.add(o,IR)
    k.lathe(IR,arc(.17,0,.032,0,360,8),(2.15,.14,1.05),math.pi/2); k.lathe(BZ,[(0,.10),(.06,.09),(.10,.04),(.14,.0)],(2.15,.0,2.58),-math.pi/2); k.out()
def p_Crate():
    k=K("SM_U_Crate",6); s,h=1.15,2.3
    for f in range(4):
        R=lambda x,y,f=f:[(x,y),(-y,x),(-x,-y),(y,-x)][f]; n=6
        for i in range(n): x0,x1=-s+2*s*i/n+.012,-s+2*s*(i+1)/n-.012; q=[R(x0,s-.07),R(x1,s)]; X=sorted((q[0][0],q[1][0])); Y=sorted((q[0][1],q[1][1])); k.box(W,*X,*Y,.12,h-.1)
        for z in (.12,h/2-.1,h-.28): q=[R(-s-.05,s-.02),R(s+.05,s+.07)]; X=sorted((q[0][0],q[1][0])); Y=sorted((q[0][1],q[1][1])); k.box(IR,*X,*Y,z,z+.17); [k.lathe(BZ,[(0,.05),(.045,.04),(.055,0)],(*R(x,s+.07),z+.085),-math.pi/2,[0,math.pi/2,math.pi,-math.pi/2][f],n=10) for x in (-.95,-.32,.32,.95)]
    for x in (-1,1):
        for y in (-1,1): k.box(W,x*s-.13,x*s+.13,y*s-.13,y*s+.13,0,h+.04)
    k.box(DK,-s+.08,s-.08,-s+.08,s-.08,.05,h-.14); k.box(W,-s,s,-s,s,h-.10,h+.0); [k.box(W,-s+2*s*i/6+.012,-s+2*s*(i+1)/6-.012,-s,s,h,h+.05) for i in range(6)]; k.out()
# ------------------------------------------------ halls of the great
def head(k,which,h,at):
    A=set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=rf"C:\BattleOfGods\Art\export\SM_Face_{which}.fbx"); n=[o for o in bpy.data.objects if o not in A and o.type=='MESH']; bpy.context.view_layer.objects.active=n[0]; [o.select_set(o in n) for o in bpy.data.objects]
    if len(n)>1: bpy.ops.object.join()
    o=bpy.context.view_layer.objects.active; o.data.transform(o.matrix_world); o.matrix_world=Matrix(); v=np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get("co",v); v=v.reshape(-1,3); c=(v.min(0)+v.max(0))/2; far=np.hypot(v[:,1]-c[1],v[:,2]-c[2])>3.75
    e=np.array([tuple(q.vertices) for q in o.data.edges]); l=islands(e,len(v)); bad=np.zeros(l.max()+1,bool); bad[np.unique(l[far])]=True; kill=bad[l]; kill=far if (~kill).sum()<3000 else kill
    bm=bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[bm.verts[i] for i in np.where(kill)[0]],context='VERTS'); bm.to_mesh(o.data); bm.free(); v=v[~kill]; s=h/np.ptp(v[:,2]); c=((v[:,0].min()+v[:,0].max())/2,(v[:,1].min()+v[:,1].max())/2,v[:,2].min()); return o,c,s
def bust(k,which,at,m):
    """a whole head and shoulders, closed all round (busts.py), standing at a point and looking along +y"""
    z=np.load(rf"C:\BattleOfGods\Art\under\npz\bust_{which}.npz"); h=0.
    if which!="Athena": k.lathe(DK,[(0,0),(.27,0),(.275,.03),(.27,.055),(.20,.085),(.135,.16),(.145,.22),(.23,.275),(.235,.30),(0,.30)],at); h=.285
    o=mesh_obj("bs",[tuple(p) for p in z["V"]],[tuple(int(i) for i in t) for t in z["T"]]); o.data.transform(Matrix.Translation(Vector(at)+Vector((0,0,h)))); k.add(o,m,50)
WHO=("Zeus",GO),("Athena",MA),("Apollo",GO)
def p_Bust():
    for i,(f,mm) in enumerate(WHO,1):
        k=K(f"SM_U_Bust{i}",10+i); w,h=1.9,3.9; void(k,w,h,m=DK); frame_arch(k,w,h,MA,.30,.30)
        k.box(DK,-.62,.62,.0,.80,0,.24); k.box(MA,-.50,.50,.0,.70,.24,1.55); k.box(MA,-.60,.60,.0,.78,1.55,1.74); k.box(GO,-.505,.505,.0,.705,.42,.47); k.box(GO,-.505,.505,.0,.705,1.36,1.41); k.nof=1; bust(k,f,(0,.42,1.735),mm); k.out()
def p_Door():
    k=K("SM_U_Door",7); w,h=3.3,4.35; void(k,w,h,flat=True)
    for s in (-1,1):
        k.box(MA,s*(w/2+.02) if s>0 else -w/2-.42,(w/2+.42) if s>0 else -w/2-.02,-.42,.36,0,h+.02); x0,x1=(.015,w/2) if s>0 else (-w/2,-.015); k.box(BZ,x0,x1,.05,.16,.02,h)
        for z0,z1 in ((.22,1.42),(1.58,2.62),(2.78,h-.18)):
            a,b=x0+.16,x1-.16; k.box(BZ,a,b,.15,.20,z0,z1); [k.box(GO,*q) for q in ((a,b,.19,.235,z0,z0+.05),(a,b,.19,.235,z1-.05,z1),(a,a+.05,.19,.235,z0,z1),(b-.05,b,.19,.235,z0,z1))]
        c=(x0+x1)/2; shield(k,c,.17,2.10,.36,BZ); k.lathe(GO,arc(.15,0,.026,0,360,8),(s*.32,.27,1.50-.10),math.pi/2)
        for z in (.12,1.50,2.70,h-.09): [k.lathe(GO,[(0,.055),(.04,.045),(.055,0)],(x0+(x1-x0)*(i+.5)/5,.16,z),-math.pi/2,n=10) for i in range(5)]
    k.box(MA,-w/2-.50,w/2+.50,-.42,.44,h+.02,h+.40); k.box(MA,-w/2-.62,w/2+.62,-.42,.56,h+.40,h+.54); k.b(MA).hexa([(-w/2-.62,-.42,h+.54),(w/2+.62,-.42,h+.54),(w/2+.62,.50,h+.54),(-w/2-.62,.50,h+.54),(-.05,-.42,h+1.18),(.05,-.42,h+1.18),(.05,.50,h+1.18),(-.05,.50,h+1.18)]); shield(k,0,.42,h+.80,.20,GO); k.out()
def p_Herm():      # a great one on a tall square stone, standing free
    for i,(f,mm) in enumerate((("Zeus",MA),("Athena",GO),("Apollo",MA)),1):
        k=K(f"SM_U_Herm{i}",20+i); k.box(DK,-.50,.50,-.50,.50,0,.22); k.box(MA,-.40,.40,-.40,.40,.22,1.52); k.box(MA,-.48,.48,-.48,.48,1.52,1.68); [k.box(GO,-.405,.405,-.405,.405,z,z+.045) for z in (.36,1.34)]; bust(k,f,(0,0,1.675),mm); k.out()
def p_Torch():
    k=K("SM_U_Torch",24); k.box(IR,-.13,.13,-.06,.05,-.62,.22); k.rod(IR,(0,.03,-.42),(0,.46,-.12),.035); k.rod(IR,(0,.03,.02),(0,.46,-.02),.03); [k.lathe(BZ,[(0,.05),(.045,.04),(.055,0)],(0,.05,z),-math.pi/2,n=10) for z in (-.52,.12)]; k.lathe(BZ,[(0,-.24),(.05,-.22),(.07,-.14),(.16,-.06),(.25,.10),(.29,.13),(.29,.19),(.24,.18),(.16,.05),(0,.02)],(0,.50,0),n=28); [k.rod(IR,(.265*math.cos(a),.50+.265*math.sin(a),.12),(.20*math.cos(a+.4),.50+.20*math.sin(a+.4),.44),.018,.012,6) for a in np.linspace(0,2*math.pi,7)[:-1]]; k.out()
# ------------------------------------------------ the victors' street
def p_Shop():
    k=K("SM_U_Shop",8); w,h=2.1,2.9; void(k,w,h,flat=True); [k.box(MA,a,b,-.42,.24,0,h) for a,b in ((-w/2-.30,-w/2),(w/2,w/2+.30))]; k.box(MA,-w/2-.42,w/2+.42,-.42,.32,h,h+.32); k.box(MA,-w/2-.1,w/2+.1,0,.5,-.05,.10)
    for i in range(6): x0=-w/2+w*i/6; k.box(W,x0+.01,x0+w/6-.01,.03,.12,.02,h)
    for z in (.4,1.45,2.45): k.box(BZ,-w/2,w/2,.11,.17,z,z+.12); [k.lathe(GO,[(0,.05),(.04,.04),(.05,0)],(-w/2+w*(i+.5)/6,.17,z+.06),-math.pi/2,n=10) for i in range(6)]
    k.box(W,1.55,2.55,.0,.75,0,.95); k.box(MA,1.45,2.65,.0,.85,.95,1.06)
    for x,s_ in ((1.75,.42),(2.12,.50),(2.45,.38)): amph(k,(x,.42,1.06),s_)
    # cloth over the door: striped, hung from the wall and held out on two bronze arms
    nu,nv=57,14; H0,H1,D=3.95,3.30,1.65; X=np.linspace(-2.1,2.1,nu)
    for c in range(8):
        a,b=c*7,c*7+7; P=np.array([[(x,.02+D*v,H0+(H1-H0)*v-.16*math.sin(math.pi*v)-.045*abs(math.sin((x+2.1)/4.2*math.pi*4))*v) for x in X[a:b+1]] for v in np.linspace(0,1,nv)]); o=grid("aw",P); F=np.array([[(x,D+.02+.03*math.sin(x*9)*t,P[-1][i][2]-.42*t*(.72+.28*math.sin((i)/7*math.pi))) for i,x in enumerate(X[a:b+1])] for t in np.linspace(0,1,4)]); q=grid("fl",F)
        for z_ in (o,q): m=z_.modifiers.new("s","SOLIDIFY"); m.thickness=.02; apply_mods(z_); k.add(z_,RD if c%2==0 else "UCream",50)
    for x in (-2.0,2.0): k.rod(BZ,(x,0,2.75),(x,D-.05,H1-.03),.03); k.rod(BZ,(x,0,H1+.45),(x,D-.05,H1),.022)
    k.rod(BZ,(-2.2,D-.04,H1-.02),(2.2,D-.04,H1-.02),.034); k.out()
def amph(k,at,h,m=TE,rx=0,rz=0,band=DK):
    p=[(0,0),(.10,.01),(.11,.05),(.07,.09),(.20,.30),(.30,.52),(.31,.66),(.24,.80),(.11,.88),(.085,.97),(.10,1.06),(.135,1.10),(.13,1.14),(.09,1.14),(.07,1.05),(0,1.0)]; k.lathe(m,[(a*h,b*h) for a,b in p],at,rx,rz,n=24)
    M=Matrix.Translation(at)@Matrix.Rotation(rz,4,'Z')@Matrix.Rotation(rx,4,'X')@Matrix.Scale(h,4); o=lathe("bd",[(.318,.60),(.318,.655),(.30,.655)],24); o.data.transform(M); k.add(o,band)
    for s in (-1,1):
        L=[M@Vector((s*x,0,z)) for x,z in ((.09,1.02),(.20,1.03),(.245,.94),(.235,.80))]; [k.rod(m,L[i],L[i+1],.026*h,n=6) for i in range(3)]
def p_Jars():
    k=K("SM_U_Jars",9)
    for x in (-2.0,0,2.0): k.box(W,x-.07,x+.07,.05,.72,0,3.35)
    for z in (.32,1.40,2.48): k.box(W,-2.1,2.1,.05,.75,z-.08,z); k.box(W,-2.1,2.1,.70,.77,z,z+.10)
    for z in (.32,1.40,2.48):
        for i in range(8): 
            x=-1.75+i*.5+(0 if i<4 else 0)
            if k.r.random()<.12: continue
            amph(k,(x,.42+k.r.uniform(-.03,.03),z),.80+k.r.uniform(-.10,.02),TE if k.r.random()<.72 else (DK if k.r.random()<.5 else "UCream"),rz=k.r.uniform(-.6,.6),band=DK if k.r.random()<.6 else GO)
    k.out()
# ------------------------------------------------ what lifts and holds things up
def wheel(k,at,r,m=W,t=.14,sp=6,hub=.16):
    M=Matrix.Translation(at)@Matrix.Rotation(math.pi/2,4,'X')
    for p,mm in (([(r*.80,-t/2),(r,-t/2),(r*.94,-t*.2),(r*.94,t*.2),(r,t/2),(r*.80,t/2),(r*.80,-t/2)],m),([(0,-t*.8),(hub,-t*.8),(hub,t*.8),(0,t*.8)],BZ)): o=lathe("w",p,40,math.dist(p[0],p[-1])>1e-4); o.data.transform(M); k.add(o,mm)
    for i in range(sp): a=i*2*math.pi/sp+.3; k.rod(m,(at[0]+hub*math.cos(a),at[1],at[2]+hub*math.sin(a)),(at[0]+r*.86*math.cos(a),at[1],at[2]+r*.86*math.sin(a)),.05*r/.7,n=8)
def rope(k,pts,r=.028): [k.rod("UCream",pts[i],pts[i+1],r,n=7) for i in range(len(pts)-1)]
def p_Hoist():
    k=K("SM_U_Hoist",12)
    for x in (-1.9,1.9): k.box(W,x-.17,x+.17,.02,.38,0,4.7); k.box(IR,x-.20,x+.20,.0,.42,.10,.32); k.box(IR,x-.20,x+.20,.0,.42,3.9,4.05); k.plank(W,(x,.20,3.35),(x*.45,.20,4.62),.24,.22)
    k.box(W,-2.5,2.5,.0,.42,4.62,5.02); wheel(k,(.0,.62,4.15),.62); wheel(k,(-1.25,.52,1.35),.80,sp=8); k.box(W,-.10,.10,.30,.94,4.10,4.66); k.lathe(W,[(0,-.5),(.17,-.5),(.17,.0),(0,.0)],(-1.25,.42,1.35),math.pi/2)
    for i in range(4): a=i*math.pi/2+.5; k.rod(W,(-1.25,.62,1.35),(-1.25+1.08*math.cos(a),.62,1.35+1.08*math.sin(a)),.032,n=7)
    rope(k,[(-1.08,.40,1.35),(-.60,.62,4.15)]); rope(k,[(.60,.62,4.15),(.60,.62,2.05)]); k.box("UTrav",.22,.98,.26,.98,1.05,1.85); [k.box(IR,*q) for q in ((.19,1.01,.55,.68,1.02,1.88),(.53,.66,.23,1.01,1.02,1.88))]; rope(k,[(.6,.62,2.05),(.6,.62,1.86)],.04); k.out()
def p_Crane():
    """leans out from the edge above: y out over the room. foot at 0"""
    k=K("SM_U_Crane",13); top=(0,4.6,10.6)
    for s in (-1,1): k.plank(W,(s*2.0,0,-.2),(s*.22,top[1],top[2]),.36,.36); k.box("UTrav",s*2.0-.5,s*2.0+.5,-.5,.5,-.3,.35)
    for t in (.28,.55,.80): a=Vector((-2.0,0,0)).lerp(Vector((-.22,top[1],top[2])),t); k.box(W,a.x-.2,-a.x+.2,a.y-.12,a.y+.12,a.z-.12,a.z+.12)
    k.plank(W,(0,-4.2,0),(0,top[1]-.1,top[2]-.1),.24,.24); wheel(k,(0,0,0),.01) if 0 else None
    for q in ((.0,top[1]+.05,top[2]-.3),): wheel(k,q,.55)
    wheel(k,(1.15,.55,1.75),1.25,sp=8,t=.5); k.rod(W,(-1.8,.55,1.75),(1.9,.55,1.75),.12)
    rope(k,[(.1,.6,1.85),(-.05,top[1]-.4,top[2]-.2)],.045); rope(k,[(0,top[1]+.55,top[2]-.3),(0,top[1]+.55,3.4)],.045)
    y=top[1]+.55; [rope(k,[(0,y,3.4),(x,y+w,2.35)],.035) for x in (-.8,.8) for w in (-.5,.5)]; k.box(MA,-1.0,1.0,y-.7,y+.7,1.0,2.3); [k.box(IR,x-.07,x+.07,y-.74,y+.74,.96,2.36) for x in (-.65,.65)]; k.out(dist=1.4)
def p_Slabs():
    k=K("SM_U_Slabs",14); 
    for x,w,h,y,t,a,m in ((-1.5,1.5,2.7,.55,.24,-.16,MA),(-.35,1.2,2.1,.80,.20,-.22,MA),(1.35,1.7,3.1,.60,.30,-.15,"UTrav")): k.b(m).box(x-w/2,y-t/2,x+w/2,y+t/2,0,h,.01,0,-a)
    # a column drum half cut, a mallet's work left where it was
    k.lathe(MA,[(0,0),(.62,0),(.62,.12),(.56,.16),(.56,1.05),(.60,1.10),(0,1.10)],(2.05,.95,0) if 0 else (.55,1.15,0),n=20); k.box(W,-2.3,2.6,.35,.50,.0,.14); k.out()
# ------------------------------------------------ the sea god's place, and what is won
def trident(k,a,b,m=GO):
    a,b=Vector(a),Vector(b); d=(b-a).normalized(); s=d.cross(Vector((0,1,0))).normalized(); k.rod(BZ,a,b,.04,.035,8); k.rod(m,b-s*.34,b+s*.34,.045,n=8)
    for q in (-1,0,1): p=b+s*.34*q; e=p+d*(.85 if q==0 else .66); k.rod(m,p,e,.042,.03,8); o=lathe("t",[(0,-.02),(.05,0),(.085,.10),(.0,.32)],8); r_=Vector((0,0,1)).rotation_difference(d).to_matrix().to_4x4(); o.data.transform(Matrix.Translation(e)@r_@Matrix.Diagonal((1,.5,1,1))); k.add(o,m,30)
def p_Trident():
    k=K("SM_U_Trident",15); trident(k,(-1.5,.10,1.1),(1.35,.10,4.6)); trident(k,(1.5,.18,1.1),(-1.35,.18,4.6))
    # a scallop shell of bronze over the crossing
    n=49; P=[]; 
    for r in np.linspace(.06,1,12): P.append([(1.05*r*math.sin(t)*(1+.05*abs(math.cos(t*11))*r),.20+.26*math.sin(math.pi*(1-r*.55))*(1)-.05*abs(math.sin(t*11))*r,2.35+1.10*r*math.cos(t)*(1+.05*abs(math.cos(t*11))*r)) for t in np.linspace(-2.0,2.0,n)])
    o=grid("shell",np.array(P)); m=o.modifiers.new("s","SOLIDIFY"); m.thickness=.05; apply_mods(o); k.add(o,GO,26); k.box(GO,-.42,.42,.16,.36,2.12,2.34); k.out()
MOUTH=(.37,2.41)
def p_Spout():
    k=K("SM_U_Spout",16); k.box(MA,-1.7,1.7,0,1.25,0,.18); k.box(MA,-1.6,1.6,0,1.15,.18,.26)
    for q in ((-1.6,1.6,.95,1.15,.26,.92),(-1.6,-1.40,0,.96,.26,.92),(1.40,1.6,0,.96,.26,.92)): k.box(DK,*q)
    k.box(MA,-1.7,1.7,.90,1.22,.92,1.04); [k.box(MA,a,b,0,.92,.92,1.04) for a,b in ((-1.7,-1.35),(1.35,1.7))]; o=mesh_obj("wa",[(-1.4,0,.80),(1.4,0,.80),(1.4,.96,.80),(-1.4,.96,.80)],[(0,1,2,3)]); k.add(o,"UPool")
    k.box(MA,-1.15,1.15,-.42,.16,1.04,3.5); k.box(MA,-1.32,1.32,-.42,.30,3.5,3.72); o,c,s=head(k,"Ammon",1.25,None); o.data.transform(Matrix.Translation((0,.18,1.95))@Matrix.Rotation(math.pi/2*float(HR),4,'Z')@Matrix.Scale(s,4)@Matrix.Translation(-Vector(c))); k.add(o,GO,40)
    from mathutils.bvhtree import BVHTree
    B_=BVHTree.FromPolygons([v.co.copy() for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons]); pf=[]
    for z in np.arange(2.0,3.2,.04): h_=B_.ray_cast(Vector((0,3,z)),Vector((0,-1,0))); pf.append((round(float(z),2),round(h_[0].y,3) if h_[0] else 0))
    print("OUT face",pf); y0,z0=MOUTH; P=[]
    for t in np.linspace(0,1,16):
        y=y0-.12+.12*min(1,t*9)+.20*math.sqrt(t); z=z0-(z0-.77)*t**1.25; rx,ry=.085+.045*t,.070+.035*t; P.append([(rx*math.cos(a),y+ry*math.sin(a),z+.02*math.cos(a*3+t*9)*t) for a in np.linspace(0,2*math.pi,14,endpoint=False)])
    k.add(grid("wf",np.array(P),close_u=True),"UPool"); k.lathe("UPool",[(.36,.80),(.31,.825),(.25,.815),(.17,.85),(.09,.83),(0,.83)],(0,y0+.20,0)); k.out()
def p_Trophy():
    k=K("SM_U_Trophy",17); k.box(DK,-.7,.7,0,1.1,0,.35); k.box(MA,-.55,.55,.08,.95,.35,.75); k.rod(W,(0,.5,.7),(0,.5,3.6),.09,.07); k.rod(W,(-1.05,.5,2.65),(1.05,.5,2.65),.06)
    # the armour of someone who lost: breastplate, helmet, shields, spears
    n=33; P=[]
    for z,a,b in ((0,.36,.25),(.12,.34,.24),(.32,.33,.23),(.55,.40,.27),(.74,.43,.27),(.88,.36,.21),(.94,.20,.15)): P.append([(a*math.cos(t)*(1),.5+b*math.sin(t)+(.03*math.cos(2*t)**2 if math.sin(t)>0 else 0),1.92+z) for t in np.linspace(0,2*math.pi,n)[:-1]])
    k.add(grid("cui",np.array(P),close_u=True),BZ,40); k.lathe(GO,[(.37,-.03),(.385,0),(.37,.05)],(0,.5,1.98)); 
    for i in range(11): t=math.pi*2*i/11; k.b(RD).box(.33*math.cos(t)-.07,.5+.24*math.sin(t)-.03,.33*math.cos(t)+.07,.5+.24*math.sin(t)+.03,1.50,1.95,.01)
    k.lathe(BZ,[(.20,0),(.215,.03),(.20,.10),(.205,.20),(.17,.33),(.09,.41),(0,.43)],(0,.5,3.12)); 
    C=np.array([[(.028*s,.5-.30*math.cos(t)*r,3.36+.30*math.sin(t)*r) for s,r in ((-1,.70),(-1,1.45),(1,1.45),(1,.70))] for t in np.linspace(-.35,math.pi+.5,20)]); k.add(grid("cr",C,close_u=True),RD,40)
    shield(k,-1.0,.62,2.25,.55,RD); shield(k,1.0,.62,2.25,.55,BZ); [spear(k,x,.20,.16 if l<0 else .10,3.7,GO,lean=l) for x,l in ((-.35,-1.0),(.35,1.0))]; k.out()
def p_Stand():      # a tall lamp of bronze that stands by itself on the edge
    k=K("SM_U_Stand",18); [k.rod(BZ,(.42*math.cos(a),.42*math.sin(a),0),(.05*math.cos(a),.05*math.sin(a),1.0),.04,.035,8) for a in (0.5,2.6,4.7)]; k.lathe(BZ,[(0,.9),(.07,.9),(.05,1.2),(.09,1.24),(.05,1.30),(.045,1.9),(.10,1.95),(.06,2.0),(.10,2.02),(.38,2.12),(.50,2.28),(.55,2.30),(.56,2.36),(.50,2.36),(.40,2.22),(0,2.16)]); k.out()
def p_Pit():      # what is under it all, so that no crack ever shows the sky
    k=K("SM_U_Pit",30); k.box(VO,-112,112,-112,112,-3.4,-3.0,0); [k.box(DK,x-3.7,x+3.7,y-3.7,y+3.7,-.75,-.35,0) for x,y in ((20.5,-5.5),(-19,5.5))]
    for x,y in ((20.5,-5.5),(-19,5.5)): [k.box(IR,x+a-.14,x+a+.14,y-3.5,y+3.5,-.36,-.20,0) for a in (-2.2,2.2)]; k.box(IR,x-.6,x+.6,y-.6,y+.6,-.36,-.12,0)
    k.out(rays=2)
HR=3.
for n in A_: globals()["p_"+n]()
