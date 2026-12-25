"""Landmark kit: the stone kit plus planks, rope, soft shapes grown in a voxel field, scans, and painted cloth. Run: blender -b -P lma_x.py -- names"""
import sys; sys.path[:0]=[r"C:\BattleOfGods\Art\map"]; from stone_lib import *; import openvdb as vdb
Z_=np.load(r"C:\BattleOfGods\Art\map\fields.npz"); FL,TP,PIT=Z_["floor"],Z_["top"],Z_["pit"]
def gz(x,y,both=True):
    """ground under a point: land beside the paths, or the floor"""
    i=min(895,max(0,int(round((y+112)/.25)))); j=min(895,max(0,int(round((x+112)/.25)))); f=FL[i,j]; return float(f) if (both and f==f) else float(TP[i,j])
MK={}
def piece(f): MK[f.__name__]=f; return f
def V3(*a): return Vector(a)
def bez(P,n=16):
    """smooth line through points"""
    P=[Vector(p) for p in P]; Q=[P[0]*2-P[1]]+P+[P[-1]*2-P[-2]]; out=[]
    for i in range(1,len(Q)-2):
        for t in np.linspace(0,1,n,endpoint=False): a,b,c,d=Q[i-1:i+3]; out.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return out+[P[-1]]
def sag(a,b,s,n=14): a,b=Vector(a),Vector(b); return [a.lerp(b,t)-Vector((0,0,4*s*t*(1-t))) for t in np.linspace(0,1,n+1)]
def rope(k,P,r=.03,slot="Rope",seg=6,strands=3,twist=3.2,**a):
    """laid rope: strands wound round the line when thick enough to see, else one round"""
    P=[Vector(p) for p in P]
    if strands<2: k.tube(P,r,seg,slot,**a); return
    L=[0]; [L.append(L[-1]+(q-p).length) for p,q in zip(P,P[1:])]; n=max(3,int(L[-1]/(r*3.2))); T=np.linspace(0,L[-1],n); A=np.array([p[:] for p in P]); C=[Vector([float(np.interp(t,L,A[:,j])) for j in range(3)]) for t in T]
    for s in range(strands):
        R=[]
        for i,c in enumerate(C):
            t=(C[min(i+1,n-1)]-C[max(i-1,0)]).normalized(); u=(Vector((0,0,1)) if abs(t.z)<.95 else Vector((1,0,0))); x=t.cross(u).normalized(); y=x.cross(t); w=T[i]/(r*2*twist)*2*pi+s*2*pi/strands; R.append(c+(x*math.cos(w)+y*math.sin(w))*r*.52)
        k.tube(R,r*.56,5,slot,**a)
def coil(k,at,R=.35,r=.035,n=4,slot="Rope",**a):
    P=[]; x,y,z=at
    for i in range(n*14): t=i/14; q=R*(1-.10*(t%1)*.6)*(1+.06*math.sin(t*7)); P.append((x+q*math.cos(t*2*pi),y+q*math.sin(t*2*pi),z+r+t*r*1.55))
    k.tube(P,r,6,slot,**a)
def beam(k,a,b,w,h,slot="Wood",roll=0,bev=.02,taper=1.,up=(0,0,1),wear=1,cuts=5,wob=.012,**kw):
    """a hewn timber from a to b: not quite straight, its corners struck off, ends sawn"""
    a,b=Vector(a),Vector(b); d=(b-a); L=d.length; d/=L; u=Vector(up); x=d.cross(u); x=x.normalized() if x.length>.05 else d.cross(Vector((1,0,0))).normalized(); y=x.cross(d).normalized(); r=k.r
    if roll: R=Matrix.Rotation(math.radians(roll),3,d); x=R@x; y=R@y
    bm=bmesh.new(); n=max(2,min(cuts,int(L/.8)+1)); rings=[]
    for i in range(n+1):
        t=i/n; f=1+(taper-1)*t; c=a+d*L*t+(x*r.uniform(-wob,wob)+y*r.uniform(-wob,wob))*(0<i<n); rings.append([bm.verts.new(c+x*sx*w/2*f*r.uniform(1-wob*2,1+wob*2)+y*sy*h/2*f*r.uniform(1-wob*2,1+wob*2)) for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1))])
    for p,q in zip(rings,rings[1:]):
        for i in range(4): bm.faces.new((p[i],p[(i+1)%4],q[(i+1)%4],q[i]))
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1]); bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    for _ in range(wear):
        e=r.choice([a,b]); s=1 if e is b else -1; q=e+x*r.choice([-1,1])*w/2+y*r.choice([-1,1])*h/2; no=(q-(a+b)/2); no=(d*s*r.uniform(.2,1)+(q-e).normalized()*r.uniform(.6,1.2)).normalized(); cut(bm,q-no*min(w,h)*r.uniform(.06,.22),no)
    arris(bm,min(bev,min(w,h)*.2),40); UV=[]; k.addt(bm,slot,a,d,x,y,**kw)
def addt(k,bm,slot,o,d,x,y,**kw):
    """takes a part in with its grain running along d"""
    M=Matrix(((d.x,x.x,y.x,o.x),(d.y,x.y,y.y,o.y),(d.z,x.z,y.z,o.z),(0,0,0,1))); bmesh.ops.transform(bm,matrix=M.inverted(),verts=bm.verts); k.add(bm,slot,uvax=0,mat=M,**kw)
K.addt=addt
def nails(k,P,r=.022,slot="Iron",n=(0,0,1),h=.012):
    """round nail heads, a little proud"""
    q=Vector(n).to_track_quat('Z','Y').to_matrix().to_4x4()
    for p in P: k.push(Matrix.Translation(Vector(p))@q); k.lathe([(r,-.01),(r,h*.4),(r*.6,h)],7,slot=slot,moss=0); k.pop()
def bmof(ob):
    bm=bmesh.new(); bm.from_mesh(ob.data); return bm
def scan(n,M=Matrix.Identity(4),cuts=(),biggest=True,ratio=None):
    """a thinned scan turned by M, then cut by planes (point, outward normal); returns verts, tris of the largest closed piece"""
    p=rf"C:\BattleOfGods\Art\map\blend\lma_{n}.blend"
    with bpy.data.libraries.load(p) as (a,b): b.objects=[x for x in a.objects if x==n]
    ob=b.objects[0]; bm=bmof(ob); bmesh.ops.transform(bm,matrix=M,verts=bm.verts)
    for c,no in cuts:
        r=bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=c,plane_no=no,clear_outer=True)
    if biggest:
        seen=set(); best=[]
        for v in bm.verts:
            if v in seen: continue
            st=[v]; seen.add(v); g=[]
            while st:
                q=st.pop(); g.append(q)
                for e in q.link_edges:
                    o=e.other_vert(q)
                    if o not in seen: seen.add(o); st.append(o)
            if len(g)>len(best): best=g
        keep=set(best); bmesh.ops.delete(bm,geom=[v for v in bm.verts if v not in keep],context='VERTS')
    bmesh.ops.holes_fill(bm,edges=[e for e in bm.edges if e.is_boundary]); bmesh.ops.triangulate(bm,faces=bm.faces); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); return bm
class Clay:
    """shapes that melt into each other: a distance field on a grid, turned into a mesh"""
    def __init__(s,lo,hi,h): s.h=h; s.lo=np.array(lo,float); s.n=np.ceil((np.array(hi)-s.lo)/h).astype(int)+1; s.F=np.full(s.n,9e3,'f4'); s.ax=[s.lo[i]+h*np.arange(s.n[i]) for i in range(3)]
    def _box(s,lo,hi): a=np.clip(np.floor((np.array(lo)-s.lo)/s.h).astype(int),0,s.n); b=np.clip(np.ceil((np.array(hi)-s.lo)/s.h).astype(int)+1,0,s.n); return tuple(slice(i,j) for i,j in zip(a,b))
    def _g(s,b): return np.meshgrid(*[s.ax[i][b[i]] for i in range(3)],indexing='ij',sparse=True)
    def put(s,b,d,k,op="add"):
        f=s.F[b]
        if op=="cut": d=-d; q=np.clip(.5-.5*(d-f)/max(k,1e-4),0,1) ; s.F[b]=np.maximum(f,d) if k<=0 else (f*q+d*(1-q)+k*q*(1-q)); return
        if k<=0: s.F[b]=np.minimum(f,d); return
        q=np.clip(.5+.5*(f-d)/k,0,1); s.F[b]=f*(1-q)+d*q-k*q*(1-q)
    def cap(s,a,b,ra,rb,k=.3,flat=None,op="add"):
        """a tapering limb; flat=(axis vector, factor) squeezes it along that axis"""
        a,b=np.array(a,float),np.array(b,float); m=max(ra,rb)+(k/min(1,flat[1]*1.3) if flat else k)+s.h*4; bx=s._box(np.minimum(a,b)-m,np.maximum(a,b)+m); X,Y,Z=s._g(bx); ab=b-a; L=ab@ab+1e-9; t=np.clip(((X-a[0])*ab[0]+(Y-a[1])*ab[1]+(Z-a[2])*ab[2])/L,0,1); dx,dy,dz=X-a[0]-t*ab[0],Y-a[1]-t*ab[1],Z-a[2]-t*ab[2]; q=dx*dx+dy*dy+dz*dz
        if flat: v=np.array(flat[0],float); v/=np.linalg.norm(v); p=dx*v[0]+dy*v[1]+dz*v[2]; q=q+p*p*(1/flat[1]**2-1)
        s.put(bx,(np.sqrt(q)-(ra+(rb-ra)*t)).astype('f4')*(min(1,flat[1]*1.3) if flat else 1),k,op)
    def line(s,P,R,k=.3,flat=None,op="add",n=6):
        P=bez(P,n); m=len(P); R=np.interp(np.linspace(0,1,m),np.linspace(0,1,len(R)),R)
        for i in range(m-1): s.cap(P[i],P[i+1],R[i],R[i+1],k,flat,op)
    def ell(s,c,r,rot=(0,0,0),k=.3,op="add"):
        c=np.array(c,float); r=np.array(r,float); m=r.max()+k+s.h*3; b=s._box(c-m,c+m); X,Y,Z=s._g(b); R=np.array(Euler([math.radians(q) for q in rot],'XYZ').to_matrix()).T; p=[(X-c[0])*R[i][0]+(Y-c[1])*R[i][1]+(Z-c[2])*R[i][2] for i in range(3)]; k0=np.sqrt(sum((p[i]/r[i])**2 for i in range(3))); k1=np.sqrt(sum((p[i]/r[i]**2)**2 for i in range(3)))+1e-9; s.put(b,(k0*(k0-1)/k1).astype('f4'),k,op)
    def mesh(s,bm,k=.3,op="add"):
        """melts a closed mesh in"""
        V=np.array([v.co[:] for v in bm.verts]); 
        for i,v in enumerate(bm.verts): v.index=i
        T=np.array([[v.index for v in f.verts] for f in bm.faces]); hw=max(4,k/s.h+2); g=vdb.FloatGrid.createLevelSetFromPolygons((V-s.lo)/s.h,triangles=T.astype('u4'),transform=vdb.createLinearTransform(1.),halfWidth=float(hw)); A=np.full(s.n,hw,'f4'); g.copyToArray(A); s.put((slice(None),)*3,A*s.h,k,op); bm.free()
    def rough(s,amp,scale,seed=0,oct=2):
        """worn, lumpy stone"""
        r=np.random.default_rng(seed); D=np.zeros(s.n,'f4')
        for o in range(oct):
            sc=scale/2**o; m=np.maximum(2,(s.n*s.h/sc).astype(int)+3); L=r.normal(size=m); 
            for a in range(3):
                x=np.arange(s.n[a])*s.h/sc; i=np.minimum(x.astype(int),m[a]-2); f=x-i; f=f*f*(3-2*f); sh=[1,1,1]; sh[a]=-1; L=np.take(L,i,a)*(1-f.reshape(sh))+np.take(L,i+1,a)*f.reshape(sh)
            D+=L.astype('f4')*amp/1.8**o
        s.F+=D
    def out(s,smooth=1,tris=None,adapt=0.):
        g=vdb.FloatGrid(9e3); g.copyFromArray(np.clip(s.F,-3*s.h,3*s.h)); P,T,Q=g.convertToPolygons(0.,adapt); P=P*s.h+s.lo; me=bpy.data.meshes.new("c"); F=[tuple(map(int,q[::-1])) for q in Q]+[tuple(map(int,q[::-1])) for q in T]; me.from_pydata([tuple(p) for p in P],[],F); ob=bpy.data.objects.new("c",me); bpy.context.scene.collection.objects.link(ob)
        if smooth: m=ob.modifiers.new("s","CORRECTIVE_SMOOTH"); m.iterations=smooth; m.use_only_smooth=True; 
        if tris and len(F)*2>tris: m=ob.modifiers.new("d","DECIMATE"); m.ratio=tris/(len(F)*2)
        apply_mods(ob)
        bm=bmof(ob); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); v=bm.calc_volume(signed=True)
        if v<0: bmesh.ops.reverse_faces(bm,faces=bm.faces)
        bpy.data.objects.remove(ob); print("   clay",len(P),"points"); return bm
class C_:
    """painted cloth, thin wood shavings, paper: flat colour per face. colours are linear, 0..1"""
    def __init__(s,seed=0): s.r=random.Random(seed*31+7); s.V=[];s.F=[];s.C=[];s.U=[];s.W=[];s.M=Matrix.Identity(4); s.A=[]
    def sheet(s,P,col,uv=None,sway=None,ph=None,shade=None,close=False,flip=False):
        """P: rows x cols of points. col: colour or f(row, col). sway(r,c)->metres it may move"""
        R,C=len(P),len(P[0]); n0=len(s.V); ph=s.r.random() if ph is None else ph
        for r in range(R):
            for c in range(C): s.V.append(tuple(s.M@Vector(P[r][c]))); s.U.append(uv(r,c) if uv else (c/(C-1),r/(R-1))); s.W.append(((sway(r,c) if callable(sway) else (sway or 0))/3,ph)); s.A.append(shade(r,c) if shade else 1)
        for r in range(R-1):
            for c in range(C if close else C-1):
                k=col(r,c) if callable(col) else col
                if k is None: continue
                q=(n0+r*C+c,n0+r*C+(c+1)%C,n0+(r+1)*C+(c+1)%C,n0+(r+1)*C+c); s.F.append(q[::-1] if flip else q); s.C.append(k)
    def strip(s,a,L,w,col,dirv=(0,0,-1),across=(1,0,0),n=9,curl=.3,sway=None,tail=0,base=0,ph=None):
        """a ribbon hanging from a"""
        a=Vector(a); d=Vector(dirv).normalized(); x=Vector(across).normalized(); y=d.cross(x).normalized(); tw=s.r.uniform(-1,1)*curl; b0=s.r.uniform(-.5,.5); P=[]
        for i in range(n+1):
            t=i/n; q=x*math.cos(tw*3*t+b0)+y*math.sin(tw*3*t+b0); c=a+d*L*t+y*math.sin(t*5+b0*4)*L*.035*curl*3+x*math.sin(t*3.4+b0*9)*L*.03; ww=w*(1-.15*t); P.append([c-q*ww/2,c+d*(-w*.6 if (i==n and tail) else 0),c+q*ww/2])
        s.sheet(P,col,uv=lambda r,c:(c*w*4,r/n*L*2),sway=lambda r,c: base+(sway if sway is not None else L*.8)*(r/n)**1.25,ph=ph)
    def save(s,name,slot="Cloth",ao=0,sharp=50):
        me=bpy.data.meshes.new(name); me.from_pydata(s.V,[],s.F); me.update(); u=me.uv_layers.new(name="UVMap"); w=me.uv_layers.new(name="Sway"); c=me.color_attributes.new("Mask",'BYTE_COLOR','CORNER'); li=[i for f in s.F for i in f]; me.uv_layers["UVMap"].data.foreach_set("uv",np.array(s.U,'f4')[li].ravel()); W=np.array(s.W,'f4'); W[:,1]=1-W[:,1]; me.uv_layers["Sway"].data.foreach_set("uv",W[li].ravel())
        lens=[len(f) for f in s.F]; C=np.sqrt(np.clip(np.repeat(np.array(s.C,'f4')[:,:3],lens,0),0,1)); me.color_attributes["Mask"].data.foreach_set("color",np.c_[C,np.array(s.A,'f4')[li]].astype('f4').ravel()); me.color_attributes.active_color=me.color_attributes["Mask"]; me.uv_layers.active=me.uv_layers["UVMap"]
        for p in me.polygons: p.use_smooth=True
        me.set_sharp_from_angle(angle=math.radians(sharp)); cc=np.array(s.C).mean(0) if s.C else (.5,.5,.5); me.materials.append(mat(slot,tuple(cc[:3]))); ob=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(ob); out(ob); return ob
COL.update(Hull=(.27,.155,.082),Deck=(.46,.32,.19),Spar=(.38,.25,.14),BlueWood=(.055,.19,.40),WhiteWood=(.86,.82,.7),OchreWood=(.72,.42,.1),Press=(.3,.165,.085),PressPale=(.5,.33,.19),PolePale=(.62,.55,.44),Stain=(.17,.045,.13),Hound=(.52,.55,.56),Raven=(.05,.05,.065),Stag=(.95,.93,.88),LBone=(.9,.8,.6),Gold=(.9,.58,.15),Clay=(.7,.28,.13),Slate=(.16,.165,.18),Rock=(.16,.085,.09),EyeWhite=(.95,.9,.8),WheelWood=(.34,.195,.1),WheelPale=(.5,.33,.18),WheelIron=(.09,.09,.09),BellBronze=(.5,.29,.095),BellRope=(.6,.46,.28),BellWood=(.22,.15,.1),LanternWood=(.1,.055,.035),Crystal=(.7,.05,.04))
def shot(name,views,size=(900,560)): look(rf"C:\BattleOfGods\Art\map\shots\lma_b_{name}_%d.png",views,size)
def main():
    a=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else list(MK)
    for n in a or MK:
        if n not in MK: continue
        reset(); t=time.time(); 
        try: MK[n](); print("DONE",n,round(time.time()-t),"s")
        except Exception: import traceback; print("BROKE",n); traceback.print_exc()
