"""Barrow stonework kit: chiselled blocks, courses, mouldings, columns. A piece is a K(); every part goes in with add(); save() bakes shade and writes the FBX.
Vertex colour Mask: R open to the air, G worn arris, B random per stone, A ink in the joints. UV0: along/across in metres (wood grain). UV1: x how mossy, y height above the ground."""
import sys; sys.path[:0]=[r"C:\BattleOfGods\Art\map"]; from bl_b import *
from mathutils import Matrix, Euler
from mathutils.bvhtree import BVHTree
import json, time
pi=math.pi; T0=time.time()
def R_(rz=0,rx=0,ry=0): return Euler((math.radians(rx),math.radians(ry),math.radians(rz)),'XYZ').to_matrix().to_4x4()
def X_(at=(0,0,0),rz=0,rx=0,ry=0,s=1): return Matrix.Translation(Vector(at))@R_(rz,rx,ry)@Matrix.Diagonal((*( (s,s,s) if not hasattr(s,'__len__') else s),1))
def cut(bm,co,no,clear=True):
    r=bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=co,plane_no=no,clear_outer=clear,dist=1e-5)
    if clear:
        e=[x for x in r['geom_cut'] if isinstance(x,bmesh.types.BMEdge) and x.is_valid and x.is_boundary]
        if len(e)>2:
            try: bmesh.ops.holes_fill(bm,edges=e)
            except Exception: pass
def arris(bm,bev,ang=28,seg=1):
    """knocks the sharp edges off; those faces are the worn ones"""
    el=bm.faces.layers.int.get("arr") or bm.faces.layers.int.new("arr"); bm.normal_update()
    if bev<=0: return
    E=[e for e in bm.edges if len(e.link_faces)==2 and e.calc_face_angle(0)>math.radians(ang)]
    if not E: return
    r=bmesh.ops.bevel(bm,geom=E,offset=bev,offset_type='OFFSET',segments=seg,profile=.5,affect='EDGES',clamp_overlap=True,miter_outer='SHARP')
    for f in r['faces']:
        if f.is_valid: f[el]=1
def lines(bm,step=.7):
    """extra lines across big faces so baked shade has points to sit on"""
    c=np.array([v.co[:] for v in bm.verts]); lo,hi=c.min(0),c.max(0)
    for a in range(3):
        n=int((hi[a]-lo[a])/step)
        for i in range(1,n+1): p=[0,0,0]; p[a]=lo[a]+(hi[a]-lo[a])*i/(n+1); d=[0,0,0]; d[a]=1; cut(bm,p,d,False)
class K:
    def __init__(s,seed=0): s.r=random.Random(seed*7919+13); s.P=[]; s.M=Matrix.Identity(4); s.moss=.5; s.st=[]
    def push(s,m): s.st.append(s.M); s.M=s.M@m
    def pop(s): s.M=s.st.pop()
    def u(s,a,b): return s.r.uniform(a,b)
    # --- take a bmesh in
    def add(s,bm,slot="Stone",var=None,moss=None,uvax=None,free=True,mat=None):
        bm.normal_update(); bad=[f for f in bm.faces if len(f.verts)>4]
        if bad: bmesh.ops.triangulate(bm,faces=bad)
        el=bm.faces.layers.int.get("arr"); V=np.array([v.co[:] for v in bm.verts],float).reshape(-1,3)
        for i,v in enumerate(bm.verts): v.index=i
        M=np.array(s.M@mat if mat is not None else s.M); W=V@M[:3,:3].T+M[:3,3]; flip=np.linalg.det(M[:3,:3])<0
        F=[[v.index for v in f.verts] for f in bm.faces]; A=[f[el] if el else 0 for f in bm.faces]
        if flip: F=[f[::-1] for f in F]
        if uvax is None: uvax=int(np.argmax(np.ptp(V,0)))
        o=[a for a in range(3) if a!=uvax]; j=s.r.uniform(0,9); U=np.stack([V[:,uvax]+j,V[:,o[0]]+V[:,o[1]]+j],1)
        s.P.append((W,F,A,slot,s.r.random() if var is None else var,s.moss if moss is None else moss,U))
        if free: bm.free()
    def addob(s,ob,slot="Stone",**k):
        bm=bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.transform(bm,matrix=ob.matrix_world,verts=bm.verts); bpy.data.objects.remove(ob); s.add(bm,slot,**k)
    # --- stones
    def hexa(s,p,slot="Stone",bev=.018,chips=None,bite=None,warp=.008,step=.8,var=None,moss=None,mat=None,big=1.):
        """a stone from its eight corners (bottom four round, top four round), hewn: corners struck off, bites out of the edges, arrises rubbed"""
        r=s.r; p=[Vector(q)+Vector((r.uniform(-warp,warp),r.uniform(-warp,warp),r.uniform(-warp,warp))) for q in p]; bm=bmesh.new(); v=[bm.verts.new(q) for q in p]
        for f in((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)): bm.faces.new([v[i] for i in f])
        c=sum(p,Vector())/8; L=min((p[1]-p[0]).length,(p[3]-p[0]).length,(p[4]-p[0]).length); vol=(p[1]-p[0]).length*(p[3]-p[0]).length*(p[4]-p[0]).length
        if chips is None: chips=r.choice([0,1,1,2]) if vol>.02 else r.choice([0,0,1])
        if bite is None: bite=r.choice([0,1,1,2]) if vol>.12 else 0
        ed=[(4,5),(5,6),(6,7),(7,4),(4,5),(6,7),(0,4),(1,5),(2,6),(3,7),(0,1),(2,3)]
        for _ in range(bite):
            a,b=r.choice(ed); d=p[b]-p[a]; ln=d.length
            if ln<.3: continue
            d/=ln; t=r.uniform(.12,.88)*ln; w=min(r.uniform(.05,.20)*big,ln*.22); dp=min(w*r.uniform(.25,.6),L*.2)
            q=p[a]+d*t; inn=c-q; inn-=d*inn.dot(d)
            fs=[f for f in bm.faces if abs((q-f.calc_center_median()).dot(f.normal if f.normal.length else Vector((0,0,1))))<.02]
            for o in(-w,-w*r.uniform(.2,.5),w*r.uniform(.1,.5),w): cut(bm,q+d*o,d,False)
            ax=[(p[0]-p[1]),(p[0]-p[3]),(p[0]-p[4])]; ax=[x.normalized() for x in ax if abs(x.normalized().dot(d))<.7]; iv=Vector((0,0,0))
            for x in ax: x=x if x.dot(inn)>0 else -x; cut(bm,q+x*dp*r.uniform(1.2,2.2),x,False); iv+=x*r.uniform(.6,1.2)
            for x in bm.verts:
                e=x.co-q; al=e.dot(d)
                if abs(al)<w*.8 and (e-d*al).length<.02: x.co+=iv*dp*r.uniform(.8,1.15)
        for _ in range(chips):
            i=r.choice([4,5,6,7,4,5,6,7,0,1,2,3]); q=p[i]; n=Vector((0,0,0))
            for x in((p[0]-p[1]),(p[0]-p[3]),(p[0]-p[4])): x=x.normalized(); n+=(x if x.dot(q-c)>0 else -x)*r.uniform(.35,1.2)
            n.normalize(); cut(bm,q-n*min(r.uniform(.02,.13)*big,L*.26),n)
        arris(bm,min(bev*r.uniform(.8,1.3),L*.12)); lines(bm,step); s.add(bm,slot,var,moss,mat=mat)
    def block(s,sx,sy,sz,at=(0,0,0),rz=0,rx=0,ry=0,slot="Stone",base=True,**k):
        """at: middle of the foot (base) or of the block"""
        z0,z1=(0,sz) if base else (-sz/2,sz/2); a,b=sx/2,sy/2; m=X_(at,rz,rx,ry); s.hexa([m@Vector(q) for q in((-a,-b,z0),(a,-b,z0),(a,b,z0),(-a,b,z0),(-a,-b,z1),(a,-b,z1),(a,b,z1),(-a,b,z1))],slot,**k)
    def plain(s,sx,sy,sz,at=(0,0,0),rz=0,rx=0,ry=0,slot="Stone",bev=.01,**k): s.block(sx,sy,sz,at,rz,rx,ry,slot,chips=0,bite=0,bev=bev,**k)
    def prism(s,poly,d,at=(0,0,0),rz=0,rx=90,ry=0,slot="Stone",bev=.012,step=.8,**k):
        """outline in x,z (when rx=90) pushed to depth d, centred on y"""
        bm=bmesh.new(); a=[bm.verts.new((x,y,d/2)) for x,y in poly]; b=[bm.verts.new((x,y,-d/2)) for x,y in poly]; n=len(poly); bm.faces.new(a); bm.faces.new(b[::-1])
        for i in range(n): bm.faces.new((a[i],b[i],b[(i+1)%n],a[(i+1)%n]))
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces); arris(bm,bev,34); lines(bm,step); s.add(bm,slot,mat=X_(at,rz,rx,ry),**k)
    def rloft(s,w,d,prof,at=(0,0,0),rz=0,slot="Stone",bev=.01,wear=5,step=.32,**k):
        """a moulded block: prof = (how far out, height) from foot to top"""
        bm=bmesh.new(); R=[[bm.verts.new((sx*(w/2+o),sy*(d/2+o),z)) for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1))] for o,z in prof]; bm.faces.new(R[0][::-1]); bm.faces.new(R[-1])
        for a,b in zip(R,R[1:]):
            for i in range(4): bm.faces.new((a[i],a[(i+1)%4],b[(i+1)%4],b[i]))
        r=s.r; top=prof[-1][1]; om=max(o for o,z in prof)
        for _ in range(wear):
            q=Vector((r.choice([-1,1])*(w/2+om),r.choice([-1,1])*(d/2+om),r.choice([top,top,prof[0][1]]))); n=Vector((math.copysign(r.uniform(.3,1),q.x),math.copysign(r.uniform(.3,1),q.y),(1 if q.z==top else -1)*r.uniform(.1,.9))).normalized(); cut(bm,q-n*r.uniform(.02,.10)*min(1,w,d),n)
        arris(bm,bev,34); lines(bm,step); s.add(bm,slot,mat=X_(at,rz),**k)
    def lathe(s,prof,seg=32,at=(0,0,0),rz=0,rx=0,ry=0,slot="Stone",flute=0,fd=.06,breaks=(),bev=0,cap=True,squash=1,**k):
        """turned: prof = (radius, height). flute: number of hollows cut into the shaft where the profile's third value is 1"""
        n=flute*6 if flute else seg; bm=bmesh.new(); L=[]
        for q in prof:
            rr,z=q[0],q[1]; fl=q[2] if len(q)>2 else (1 if flute else 0); ring=[]
            for i in range(n):
                a=2*pi*i/n; k_=rr*(1-fd*fl*math.sin(pi*((i%6)/6))**.8) if flute else rr; ring.append(bm.verts.new((k_*math.cos(a),k_*math.sin(a)*squash,z)))
            L.append(ring)
        for a,b in zip(L,L[1:]):
            for i in range(n): j=(i+1)%n; bm.faces.new((a[i],a[j],b[j],b[i]))
        if cap: bm.faces.new(L[0][::-1]); bm.faces.new(L[-1])
        for co,no in breaks: cut(bm,Vector(co),Vector(no).normalized())
        if bev: arris(bm,bev,40)
        s.add(bm,slot,mat=X_(at,rz,rx,ry),uvax=2,**k)
    def tube(s,path,rad,seg=8,slot="Iron",**k):
        P=[Vector(p) for p in path]; bm=bmesh.new(); L=[]; n=len(P); up=None
        for i,p in enumerate(P):
            t=(P[min(i+1,n-1)]-P[max(i-1,0)]).normalized(); up=(up if up else (Vector((0,0,1)) if abs(t.z)<.9 else Vector((1,0,0)))); a=t.cross(up).normalized(); b=a.cross(t).normalized(); up=b; rr=rad(i/(n-1)) if callable(rad) else rad
            L.append([bm.verts.new(p+a*rr*math.cos(2*pi*j/seg)+b*rr*math.sin(2*pi*j/seg)) for j in range(seg)])
        for a,b in zip(L,L[1:]):
            for j in range(seg): bm.faces.new((a[j],b[j],b[(j+1)%seg],a[(j+1)%seg]))
        bm.faces.new(L[0]); bm.faces.new(L[-1][::-1]); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); s.add(bm,slot,**k)
    def text(s,t,size,at,rz=0,rx=90,depth=.03,slot="Gild",font=None,**k):
        c=bpy.data.curves.new("t",'FONT'); c.body=t; c.size=size; c.extrude=depth/2; c.bevel_depth=min(.012,size*.02); c.bevel_resolution=0; c.align_x='CENTER'; c.align_y='CENTER'; c.resolution_u=6
        if font: c.font=bpy.data.fonts.load(font,check_existing=True)
        o=bpy.data.objects.new("t",c); bpy.context.scene.collection.objects.link(o); dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o)
        bm=bmesh.new(); bm.from_mesh(me); s.add(bm,slot,mat=X_(at,rz,rx),**k)
    # --- masonry
    def ashlar(s,w,d,h,at=(0,0,0),rz=0,course=.45,lw=(.7,1.4),ruin=0,cap=0,gap=.012,rough=.012,slot="Stone",low=2.62,core=True,bev=.018,holes=None,**k):
        """a solid pile of dressed blocks w x d x h. ruin: how much of the top is missing (never under `low`); cap: height of a cap course; holes(x,z)->True leaves the block out"""
        r=s.r; s.push(X_(at,rz)); n=max(1,round((h-cap)/course)); ch=(h-cap)/n; nd=max(1,round(d/1.3)); zs=[0]
        for i in range(n): zs.append(zs[-1]+ch*r.uniform(.85,1.15))
        zs=[z*(h-cap)/zs[-1] for z in zs]; prof=[max(0,noise.noise(Vector((r.random()*50,0,0)))) for _ in range(9)]; side=r.choice([-1,1])
        def keep(x,z0,z1):
            if z1<=low+.01 or not ruin: return True
            t=(x/w+.5); lim=h-ruin*(.15+.85*(t if side>0 else 1-t))-ruin*.5*prof[min(8,int(t*9))]; return z1<=lim
        for i in range(n):
            z0,z1=zs[i],zs[i+1]; x=-w/2; xs=[x]; first=r.uniform(*lw)*(.55 if i%2 else 1)
            while x<w/2-.01:
                l=first if len(xs)==1 else r.uniform(*lw); x=x+l
                if x>w/2-lw[0]*.6: x=w/2
                xs.append(x)
            for a,b in zip(xs,xs[1:]):
                if not keep((a+b)/2,z0,z1) or (holes and holes((a+b)/2,(z0+z1)/2)): continue
                j=[-d/2+d*q/nd for q in range(nd+1)]
                for c0,c1 in zip(j,j[1:]):
                    g=gap/2; f=lambda edge: r.uniform(0,rough) if edge else -g*0+g
                    xa=a+f(a<=-w/2+.001); xb=b-f(b>=w/2-.001); ya=c0+f(c0<=-d/2+.001); yb=c1-f(c1>=d/2-.001); za,zb=z0+(g if i else -.02),z1-g*(i<n-1)
                    s.hexa([(xa,ya,za),(xb,ya,za),(xb,yb,za),(xa,yb,za),(xa,ya,zb),(xb,ya,zb),(xb,yb,zb),(xa,yb,zb)],slot,bev=bev,**k)
        if core:
            for i in range(n):
                xk=[x for x in np.linspace(-w/2+.05,w/2-.05,max(2,int(w/.7))) if keep(x,zs[i],zs[i+1])]
                if len(xk)>1 and not holes: s.plain(xk[-1]-xk[0],d-.09,zs[i+1]-zs[i]-.03,((xk[-1]+xk[0])/2,0,zs[i]),slot=slot,var=.1,warp=0,step=9)
        if cap:
            x=-w/2-.0
            while x<w/2-.01:
                l=r.uniform(lw[0]*1.2,lw[1]*1.4); b=min(w/2,x+l); b=w/2 if w/2-b<lw[0]*.6 else b; s.hexa([(x+.006,-d/2,h-cap),(b-.006,-d/2,h-cap),(b-.006,d/2,h-cap),(x+.006,d/2,h-cap),(x+.006,-d/2,h),(b-.006,-d/2,h),(b-.006,d/2,h),(x+.006,d/2,h)],slot,bev=.022,warp=.003,**k); x=b
        s.pop()
    # --- write
    def save(s,name,rays=12,dist=.55,ground=True,sharp=26,out_=True,zone=None,world=None,foot=None):
        """zone: map x,y whose stone colour the whole piece takes; world: map offset, then every stone takes the colour of the place it lies in; foot(x,y): ground height under the piece"""
        V=[];F=[];mi=[];slots=[];vv=[];ms=[];arr=[];U=[];Zc=[];n=0
        for W,f,a,sl,var,mo,u in s.P:
            if sl not in slots: slots.append(sl)
            V.append(W); F+=[[i+n for i in q] for q in f]; mi+=[slots.index(sl)]*len(f); arr+=a; vv.append(np.full(len(W),var)); ms.append(np.full(len(W),mo) if np.ndim(mo)==0 else np.resize(mo,len(W))); U.append(u); n+=len(W); zc=(W[:,0].mean()+world[0],W[:,1].mean()+world[1]) if world else zone or (-112,-112); Zc.append(np.tile([(zc[0]+112)/224,(zc[1]+112)/224],(len(W),1)))
        V=np.concatenate(V); vv=np.concatenate(vv); ms=np.concatenate(ms); U=np.concatenate(U); Zc=np.concatenate(Zc); fh=foot(V[:,0],V[:,1]) if foot else np.zeros(len(V)); me=bpy.data.meshes.new(name); lens=np.fromiter((len(f) for f in F),int); st=np.r_[0,np.cumsum(lens)[:-1]]; li=np.fromiter((i for f in F for i in f),int)
        me.vertices.add(len(V)); me.vertices.foreach_set("co",V.ravel()); me.loops.add(len(li)); me.loops.foreach_set("vertex_index",li); me.polygons.add(len(F)); me.polygons.foreach_set("loop_start",st); me.polygons.foreach_set("material_index",mi); me.polygons.foreach_set("use_smooth",np.ones(len(F),bool)); me.update(calc_edges=True)
        if me.validate(): print("mended",name); 
        if len(me.loops)!=len(li): li=np.zeros(len(me.loops),int); me.loops.foreach_get("vertex_index",li); arr=[0]*len(me.polygons); lens=np.fromiter((p.loop_total for p in me.polygons),int)
        for sl in slots: me.materials.append(mat(sl,COL.get(sl,(.6,.58,.5))))
        me.set_sharp_from_angle(angle=math.radians(sharp))
        BV=[tuple(q) for q in V]; BF=[tuple(f) for f in F]
        if ground is True: a=max(np.ptp(V[:,0]),np.ptp(V[:,1]))+2; m0=V[:,:2].mean(0); k0=len(BV); BV+=[(m0[0]+x*a,m0[1]+y*a,0.) for x,y in((-1,-1),(1,-1),(1,1),(-1,1))]; BF.append((k0,k0+1,k0+2,k0+3))
        bvh=BVHTree.FromPolygons(BV,BF); no=np.zeros(len(V)*3); me.vertices.foreach_get("normal",no); no=no.reshape(-1,3); rng=random.Random(5); D=[]
        while len(D)<rays:
            q=Vector((rng.gauss(0,1),rng.gauss(0,1),rng.gauss(0,1)))
            if q.length>.2: D.append(q.normalized())
        ao=np.ones(len(V)); rc=bvh.ray_cast
        for i in range(len(V)):
            nn=Vector(no[i]); o=Vector(V[i])+nn*.006; hit=tot=0.
            for q in D:
                c=q.dot(nn)
                if c<0: q=-q; c=-c
                tot+=c; h=rc(o,q,dist)[3]
                if h is not None: hit+=c*(1-h/dist)
            ao[i]=1-hit/max(tot,1e-6)
        lo=np.repeat(np.array(arr,float),lens); A=ao[li]; ink=np.clip((.30-A)*2.6,0,1); col=np.stack([A,lo,vv[li],ink],1).astype('f4'); ca=me.color_attributes.new("Mask",'BYTE_COLOR','CORNER'); ca.data.foreach_set("color",col.ravel()); me.color_attributes.active_color=ca
        u0=me.uv_layers.new(name="UVMap"); u0.data.foreach_set("uv",U[li].astype('f4').ravel()); u1=me.uv_layers.new(name="Moss"); u1.data.foreach_set("uv",np.stack([ms[li],V[li][:,2]-fh[li]],1).astype('f4').ravel()); u2=me.uv_layers.new(name="Zone"); u2.data.foreach_set("uv",Zc[li].astype('f4').ravel()); me.uv_layers.active=u0
        ob=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(ob); s.ob=ob
        if out_: out(ob)
        print("   lo",V.min(0).round(2),"hi",V.max(0).round(2),f"{time.time()-T0:.0f}s"); return ob
COL=dict(Fire=(.95,.5,.1),ClothA=(.07,.13,.32),ClothB=(.8,.74,.6),Brick=(.45,.17,.10),Slate=(.17,.19,.23),Mound=(.4,.5,.2),Jade=(.16,.42,.34),Glaze=(.05,.14,.36),Fish=(.86,.84,.76),Soot=(.16,.08,.06),PaintRed=(.55,.09,.05),Tooth=(.74,.68,.54),Must=(.22,.03,.10),Dark=(.02,.02,.02),TerraDark=(.07,.05,.05),Wood2=(.5,.36,.22),GWood=(.3,.19,.11),GStone=(.6,.56,.46),GIron=(.12,.11,.11),GBronze=(.27,.36,.28),Stone=(.60,.56,.46),Pale=(.76,.72,.62),Old=(.47,.46,.40),Wood=(.30,.19,.11),Bronze=(.27,.36,.28),Iron=(.12,.11,.11),Terra=(.60,.27,.14),Soil=(.13,.08,.05),Cloth=(.55,.07,.05),Banner=(.55,.07,.05),Gild=(.75,.52,.18),Wax=(.85,.78,.6),Straw=(.70,.52,.24),Water=(.12,.5,.5),Red=(.6,.10,.05),Leaf=(.2,.33,.1),Glow=(1,.6,.2),Rope=(.5,.4,.25),Blue=(.12,.3,.42),Ochre=(.66,.42,.12))
# --- the ground under a piece
_F=np.load(r"C:\BattleOfGods\Art\map\blend\stone_floor.npz"); _FN,_FT,_C,_RR=_F["near"],_F["top"],float(_F["C"]),float(_F["R"])
def bil(a,x,y):
    x=(np.asarray(x,float)+_RR)/_C; y=(np.asarray(y,float)+_RR)/_C; n=a.shape[0]; i=np.clip(np.floor(x).astype(int),0,n-2); j=np.clip(np.floor(y).astype(int),0,n-2); u=np.clip(x-i,0,1); v=np.clip(y-j,0,1); return a[j,i]*(1-u)*(1-v)+a[j,i+1]*u*(1-v)+a[j+1,i]*(1-u)*v+a[j+1,i+1]*u*v
def ground(x,y): return bil(_FN,x,y)
def land(x,y): return bil(_FT,x,y)
def nz3(V,f,s): return np.array([noise.noise(Vector((p[0]*f+s,p[1]*f-s*.7,p[2]*f+s*.3))) for p in V])
def weather(k,w,d,seed=0,lean=1.,worn=9.,sag=.05,bites=3,top=None,flat=False):
    """centuries of settling: corners rubbed round, courses sagging, the whole thing leaning a little, bites out of the upper edges"""
    r=random.Random(seed*31+7); a,b=w/2,d/2; lx,ly=(math.tan(math.radians(r.choice([-1,1])*r.uniform(.4,1.)*lean)) for _ in(0,1)); cr=np.array([[r.uniform(.75,1.5) for _ in(0,1)] for _ in(0,1)]); B=[]
    if top:
        for _ in range(bites): B.append((np.array([r.choice([-1,1])*a*r.uniform(.55,1.05),r.choice([-1,1])*b*r.uniform(.75,1.05),top+r.uniform(-.05,.18)]),r.uniform(.22,.48)))
    for i,q in enumerate(k.P):
        V=q[0].copy(); R0=min(1.,a,b); px,py=1-(a-abs(V[:,0]))/R0,1-(b-abs(V[:,1]))/R0; ok=(px>0)&(py>0)&(px<1.08)&(py<1.08); n=worn*np.where(V[:,0]>0,np.where(V[:,1]>0,cr[0,0],cr[0,1]),np.where(V[:,1]>0,cr[1,0],cr[1,1])); X_1,Y_1=np.clip(px,1e-3,2),np.clip(py,1e-3,2); f=np.minimum(np.maximum(X_1,Y_1)/(X_1**n+Y_1**n)**(1/n),1); V[:,0]=np.where(ok,np.sign(V[:,0])*(a-R0+R0*X_1*f),V[:,0]); V[:,1]=np.where(ok,np.sign(V[:,1])*(b-R0+R0*Y_1*f),V[:,1])
        if q[3] in("Stone","Pale","Old","Tooth"):
            for c,R in B: e=V-c; L=np.linalg.norm(e,axis=1)+1e-9; t=np.clip((R-L)/R,0,1); V+=np.where(L<R,1,0)[:,None]*np.stack([-np.sign(V[:,0])*abs(e[:,0])*0-np.sign(c[0])*t*R*.7*(abs(c[0])/a>.8),-np.sign(c[1])*t*R*.6*(abs(c[1])/b>.8),-t*R*.6],1)
        if not flat: g=nz3(V*np.array([1,1,0]),.42,seed+3.); h=np.clip(V[:,2]/2.,0,1); V[:,2]+=g*sag*h
        else: V[:,2]+=nz3(V*np.array([1,1,0]),.6,seed+3.)*.02*np.clip(V[:,2],0,1)
        o=nz3(V,.8,seed+9.); V[:,0]+=o*.022*np.sign(V[:,0])+lx*V[:,2]*(not flat); V[:,1]+=nz3(V,.8,seed+19.)*.022*np.sign(V[:,1])+ly*V[:,2]*(not flat); k.P[i]=(V,*q[1:])
# --- a quick look: several views of what is in the scene
def look(path,views,size=(960,600),light=1.):
    """views: (from, to, lens)"""
    S=bpy.context.scene; S.render.engine='BLENDER_WORKBENCH'; S.display.shading.light='STUDIO'; S.display.shading.color_type='MATERIAL'; S.display.shading.show_cavity=True; S.display.shading.cavity_type='BOTH'; S.display.shading.show_shadows=True; S.display.shading.show_object_outline=True; S.render.resolution_x,S.render.resolution_y=size; S.render.image_settings.file_format='PNG'; S.display.shading.shadow_intensity=.35
    cd=bpy.data.cameras.new("c"); c=bpy.data.objects.new("c",cd); S.collection.objects.link(c); S.camera=c
    for i,(a,b,l) in enumerate(views): c.location=a; c.rotation_euler=(Vector(b)-Vector(a)).to_track_quat('-Z','Y').to_euler(); cd.lens=l; cd.clip_end=900; S.render.filepath=path%i if '%' in path else path; bpy.ops.render.render(write_still=True)
