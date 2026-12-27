"""every built thing of the new map, block by block. parts.py -- group ..."""
import sys; sys.path[:0]=[r"C:\BattleOfGods\Art\under"]; from npz2fbx import *; import pickle,json
D=pickle.load(open(r"C:\BattleOfGods\Art\under\npz\parts.pkl","rb")); Z=np.load(r"C:\BattleOfGods\Art\under\fields.npz"); FH=Z["floor"]; C,R=float(Z["C"]),float(Z["R"]); RIM=8.8
def ht(x,y): v=FH[int(round((y+R)/C)),int(round((x+R)/C))]; return float(v) if v==v else 0.
class Bl:
    """hewn blocks: eight corners each, joined, edges worn, shaded"""
    def __init__(s,seed=1): s.V=[];s.F=[];s.r=random.Random(seed)
    def hexa(s,c):
        k=len(s.V); s.V+=[tuple(map(float,p)) for p in c]; s.F+=[(k+3,k+2,k+1,k),(k+4,k+5,k+6,k+7),(k,k+1,k+5,k+4),(k+1,k+2,k+6,k+5),(k+2,k+3,k+7,k+6),(k+3,k,k+4,k+7)]
    def box(s,x0,y0,x1,y1,z0,z1,j=0.,rot=0.,tilt=0.):
        r=s.r; cx,cy,cz=(x0+x1)/2,(y0+y1)/2,(z0+z1)/2; M=Matrix_(rot+r.uniform(-j,j)*1.2,tilt+r.uniform(-j,j)*.3); P=[]
        for z in (z0,z1):
            for x,y in ((x0,y0),(x1,y0),(x1,y1),(x0,y1)): v=M@Vector((x-cx,y-cy,z-cz)); P.append((v.x+cx+r.uniform(-j,j)*.25,v.y+cy+r.uniform(-j,j)*.25,v.z+cz))
        s.hexa(P)
    def done(s,name,m="UBlock",bev=.035,rays=16,dist=1.6,seg=2,chipn=0,keep=False):
        o=mesh_obj(name,s.V,s.F,smooth=True); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free(); b=o.modifiers.new("b","BEVEL"); b.width=bev; b.segments=seg; b.limit_method='ANGLE'; b.angle_limit=math.radians(25); apply_mods(o); return fin_(o,name,m,rays,dist,keep)
def fin_(o,name,m,rays=16,dist=1.6,keep=False):
    if m: o.data.materials.clear(); o.data.materials.append(mat(m,(.5,.5,.5)))
    bake_masks(o,rays,dist); me=o.data; me.set_sharp_from_angle(angle=math.radians(38)); n=len(me.vertices); e=np.zeros(len(me.edges)*2,int); me.edges.foreach_get("vertices",e); e=e.reshape(-1,2); lab=islands(e,n); rv=np.random.default_rng(3).random(lab.max()+1); ca=me.color_attributes[0]
    if ca.domain=="POINT": a=np.zeros(len(ca.data)*4); ca.data.foreach_get("color",a); a=a.reshape(-1,4); a[:,2]=rv[lab]
    else: L=np.empty(len(me.loops),int); me.loops.foreach_get("vertex_index",L); a=np.zeros(len(ca.data)*4); ca.data.foreach_get("color",a); a=a.reshape(-1,4); a[:,2]=rv[lab[L]]
    ca.data.foreach_set("color",a.ravel()); u=me.uv_layers[0] if me.uv_layers else me.uv_layers.new(name="UVMap"); o.name=name
    if not keep: outu(o)
    return o
def islands(e,n):
    l=np.arange(n)
    while True:
        m=np.minimum(l[e[:,0]],l[e[:,1]]); k=l.copy(); np.minimum.at(k,e[:,0],m); np.minimum.at(k,e[:,1],m); k=k[k]
        if (k==l).all(): break
        l=k
    return np.unique(l,return_inverse=True)[1]
def Matrix_(yaw,tilt): from mathutils import Matrix; return Matrix.Rotation(yaw,3,'Z')@Matrix.Rotation(tilt,3,'X')
# ---- broken walls: courses of blocks, the top torn away
def ruin(b,x0,y0,x1,y1,z,h,flat=False):
    r=b.r; lx=x1-x0>=y1-y0; U0,U1,V0,V1=(x0,x1,y0,y1) if lx else (y0,y1,x0,x1); L,T=U1-U0,V1-V0; nT=max(1,round(T/1.75)); put=lambda u0,u1,v0,v1,z0,z1,j,t=0:b.box(u0,v0,u1,v1,z0,z1,j,0,t) if lx else b.box(v0,u0,v1,u1,z0,z1,j,0,t)
    put(U0-.12,U1+.12,V0-.12,V1+.12,z-.9,z+.42,0); put(U0-.04,U1+.04,V0-.04,V1+.04,z+.42,z+.58,0); ch=(h-.58)/round((h-.58)/.98); nc=round((h-.58)/ch); lean=r.choice((-1,1)); n=max(2,round(L/1.95))
    for c in range(nc):
        zz=z+.58+c*ch; edge=[U0]+[U0+L*(i+(.5 if c%2 else 0)+r.uniform(-.07,.07))/n for i in range(1 if not c%2 else 0,n)]+[U1]; f=c/max(1,nc-1)
        for i in range(len(edge)-1):
            t=((edge[i]+edge[i+1])/2-U0)/L; tear=1.04-.62*max(0,(t if lean>0 else 1-t)-.18)+r.uniform(-.10,.10)
            if not flat and f>tear: continue
            for k in range(nT):
                if not flat and f>tear-.16 and nT>1 and r.random()<.35: continue
                e=.05; q=(.0 if flat or c==0 else .012 if f<tear-.2 else .05); put(edge[i]+.004,edge[i+1]-.004,V0+e+(T-2*e)*k/nT+.003,V0+e+(T-2*e)*(k+1)/nT-.003,zz,zz+ch-.006,q)
    if flat:
        m=max(2,round(L/2.6)); [put(U0-.14+(L+.28)*i/m,U0-.14+(L+.28)*(i+1)/m-.008,V0-.14,V1+.14,z+h,z+h+.36,.004) for i in range(m)]
def g_blocks():
    b=Bl(4)
    for k,p in D["cover"]:
        xs=[q[0] for q in p]; ys=[q[1] for q in p]; x0,x1,y0,y1=map(float,(min(xs),max(xs),min(ys),max(ys))); z=ht((x0+x1)/2,(y0+y1)/2)
        if k=="S" and len(p)==4: ruin(b,x0,y0,x1,y1,z,5.3 if max(x1-x0,y1-y0)<9 else 4.9,max(x1-x0,y1-y0)>9)
        elif k=="L" and len(p)==4 and abs(p[0][1]-p[1][1])<.01: lx=x1-x0>=y1-y0; L=(x1-x0) if lx else (y1-y0); n=max(1,round(L/2.4)); [b.box(*((x0+L*i/n+.01,y0,x0+L*(i+1)/n-.01,y1) if lx else (x0,y0+L*i/n+.01,x1,y0+L*(i+1)/n-.01)),z-.6,z+1.18+b.r.uniform(-.05,.02),.015) for i in range(n)]
    b.done("SM_U_Blocks")
def g_stairs():
    b=Bl(8)
    for nme,x0,x1,y0,y1,ax,a,c,h0,h1 in D["stairs"]:
        n=max(1,round(abs(h1-h0)/.20)); 
        for i in range(n):
            t0,t1=i/n,(i+1)/n; p0,p1=a+(c-a)*t0,a+(c-a)*t1; z=h0+(h1-h0)*(i+(1 if h1>h0 else 0))/n; lo,hi=min(p0,p1),max(p0,p1); up=(c>a)==(h1>h0); lo2,hi2=(lo-.035,hi+.30) if up else (lo-.30,hi+.035); ew=0. if nme.startswith("Pool") else .5; w=(y0-ew,y1+ew) if ax=="x" else (x0-ew,x1+ew); m=max(1,round((w[1]-w[0])/4.6)); of=(b.r.uniform(.25,.75) if m>1 else 0); ed=[w[0]]+[w[0]+(w[1]-w[0])*(k+of)/m for k in range(m) if (k+of)>0.08]+[w[1]]
            for q0,q1 in zip(ed[:-1],ed[1:]): zz=z+b.r.uniform(-.008,.008); b.box(*((lo2,q0+.003,hi2,q1-.003) if ax=="x" else (q0+.003,lo2,q1-.003,hi2)),z-.62,zz,0)
    b.done("SM_U_Stairs",bev=.022,rays=12,dist=.8)
def vous(b,cx,cy,r,th,dep,along,z,n,a0=0.,a1=math.pi,j=.01,key=0):
    """a ring of wedge stones; along: the way people walk through it"""
    for i in range(n):
        t0,t1=a0+(a1-a0)*i/n+.0035,a0+(a1-a0)*(i+1)/n-.0035; o=b.r.uniform(-j,j); T=th+(.16 if key and i==n//2 else 0); P=[]
        for s in (-dep/2+o,dep/2+o):
            for q,rr in ((t0,r),(t0,r+T),(t1,r+T),(t1,r)): u=-rr*math.cos(q); v=z+rr*math.sin(q); P.append((cx+u,cy+s,v) if along=="y" else (cx+s,cy+u,v))
        b.hexa(P)
def gate(b,cx,cy,w,along,z,spring,dep=1.7):
    """an arched way through: piers, ring, and level courses up to the rim"""
    r=w/2-.35; put=lambda u0,u1,z0,z1,d,j=0:b.box(cx+u0,cy-d/2,cx+u1,cy+d/2,z0,z1,j) if along=="y" else b.box(cx-d/2,cy+u0,cx+d/2,cy+u1,z0,z1,j); k=min(1,(RIM-.55-z-spring-.75)/r)
    for s in (-1,1):
        u0,u1=(-w/2-.35,-r) if s<0 else (r,w/2+.35); n=max(2,round(spring/1.0)); [put(u0,u1,z+spring*i/n-(0 if i else .8),z+spring*(i+1)/n-.006,dep,.006) for i in range(n)]; put(u0-(0 if s<0 else .10),u1+(.10 if s<0 else 0),z+spring,z+spring+.24,dep+.2)
    m=len(b.V); n=13; vous(b,cx,cy,r,.78,dep+.12,along,z+spring+.24,n,key=1); b.V[m:]=[(x,y,z+spring+.24+(v-z-spring-.24)*k) for x,y,v in b.V[m:]]
    top=RIM+.02; ch=.62; zz=z+spring+.24
    while zz<top-.1:
        z1=min(top,zz+ch); vv=(zz+.0-z-spring-.24)/k; a=math.sqrt(max(0,(r+.70)**2-vv**2)) if vv<r+.70 else 0
        if a>.25:
            for s in (-1,1): (u0,u1)=(-w/2-.35,-a) if s<0 else (a,w/2+.35); (u1-u0>.15) and put(u0,u1,zz,z1-.006,dep-.10,.004)
        else: q=max(2,round(w/2)); [put(-w/2-.35+(w+.7)*i/q,-w/2-.35+(w+.7)*(i+1)/q-.008,zz,z1-.006,dep-.10,.004) for i in range(q)]
        zz=z1
    q=max(2,round(w/2.3)); [put(-w/2-.4+(w+.8)*i/q,-w/2-.4+(w+.8)*(i+1)/q-.008,top,top+.34,dep+.35,.004) for i in range(q)]
def g_arch():
    b=Bl(12)
    for q in D["gates"]: gate(b,*q)
    b.done("SM_U_Arches",m="UArch",dist=2.2)
def g_start():
    """the gate houses on the steps: three ways through, a tall wall over them so nobody sees into the other start, and the bronze doors that go up into it"""
    class PL: STARTS=[(-86.25,3.36),(78.6,3.36)]; WAYS=(-7.9,0.,7.9); WAY=3.15; HOUSE=13.2     # as in plan.py
    b=Bl(77); r=PL.WAY; sp=2.9; top=PL.HOUSE; dep=1.9; k=(RIM-.62-PL.STARTS[0][1]-sp-.24)/r; E=13.3
    for cy,z in PL.STARTS:
        put=lambda u0,u1,z0,z1,d,j=0:b.box(u0,cy-d/2,u1,cy+d/2,z0,z1,j); P=[(-E,-7.9-r),(-7.9+r,-r),(r,7.9-r),(7.9+r,E)]
        for u0,u1 in P:
            put(u0-.12,u1+.12,z-1.5,z+.55,dep+.5); put(u0-.05,u1+.05,z+.55,z+.72,dep+.3); [put(u0,u1,z+.72+(sp-.72)*i/2,z+.72+(sp-.72)*(i+1)/2-.006,dep,.004) for i in range(2)]; put(u0-.12,u1+.12,z+sp,z+sp+.24,dep+.34)
        for c in PL.WAYS:
            m=len(b.V); vous(b,c,cy,r,.72,dep+.14,"y",z+sp+.24,11,key=1); b.V[m:]=[(x,y,z+sp+.24+(v-z-sp-.24)*k) for x,y,v in b.V[m:]]
        zz=z+sp+.24; ch=.70; row=0
        while zz<top-1.2:
            z1=min(top-1.1,zz+ch); vv=(zz-z-sp-.24)/k; a=math.sqrt(max(0,(r+.66)**2-vv**2)) if vv<r+.66 else 0; ed=[-E]+[q for c in PL.WAYS for q in (c-a,c+a)]+[E] if a>.2 else [-E,E]
            for u0,u1 in zip(ed[::2],ed[1::2]):
                if u1-u0<.12: continue
                q=max(1,round((u1-u0)/2.1)); of=.5 if row%2 and q>1 else 0; cut=[u0]+[u0+(u1-u0)*(i+of)/q for i in range(0 if of else 1,q)]+[u1]; [put(s0,s1-.008,zz,z1-.006,dep-.08,.004) for s0,s1 in zip(cut[:-1],cut[1:])]
            zz=z1; row+=1
        # a string course where the ground outside is, a cornice in two steps, and a low block over the middle way
        for h0,h1,d in ((RIM+.25,RIM+.55,dep+.42),(top-1.1,top-.78,dep+.30),(top-.78,top-.36,dep+.62)): q=11; [put(-E-.15+(2*E+.3)*i/q,-E-.15+(2*E+.3)*(i+1)/q-.008,h0,h1,d,.003) for i in range(q)]
        for u0,u1,h1 in ((-E,-10.2,top+.55),(10.2,E,top+.55),(-4.2,4.2,top+.35),(-2.9,2.9,top+1.15)): put(u0,u1,top-.36,h1,dep+.1)
        for u0,u1,h1 in ((-E-.12,-10.05,top+.75),(10.05,E+.12,top+.75),(-3.05,3.05,top+1.35)): put(u0,u1,h1-.2,h1,dep+.36)
        for u in (-11.9,-3.95,3.95,11.9):          # flat piers up the wall, standing on the ones below
            for sd in (-1,1): y0,y1=sorted((cy+sd*(dep/2-.1),cy+sd*(dep/2+.17))); b.box(u-.62,y0,u+.62,y1,RIM+.55,top-1.1); b.box(u-.74,*sorted((cy+sd*(dep/2-.1),cy+sd*(dep/2+.24)))[:1],u+.74,sorted((cy+sd*(dep/2-.1),cy+sd*(dep/2+.24)))[1],top-1.42,top-1.1)
    s=b.done("t",m="UArch",bev=.04,rays=12,dist=2.2,keep=True); g=[]
    # bronze: a shield on the wall over each way, plain rings and a boss, both sides
    prof=[(1.22,0.),(1.22,.10),(1.14,.17),(1.03,.17),(.98,.10),(.80,.12),(.52,.20),(.47,.27),(.36,.27),(.33,.24),(.22,.34),(.09,.40),(0,.41)]
    for cy,z in PL.STARTS:
        for c in PL.WAYS:
            for sd in (-1,1):
                o=lathe("g",prof,56); f=1.15 if c==0 else .92; o.rotation_euler=(math.radians(90 if sd<0 else -90),0,0); o.scale=(f,f,1); o.location=(c,cy+sd*(dep/2-.05),10.75); bpy.context.view_layer.objects.active=o; [x.select_set(x==o) for x in bpy.data.objects]; bpy.ops.object.transform_apply(location=True,rotation=True,scale=True); [setattr(p,"use_smooth",True) for p in o.data.polygons]; g.append(o)
    g=join(g,"sh"); g.data.materials.clear(); g.data.materials.append(mat("UBronze",(.5,.3,.1))); bm=bmesh.new(); bm.from_mesh(g.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(g.data); bm.free(); g=fin_(g,"sh",None,12,.4,True); outu(join([s,g],"SM_U_Start"))
    # the doors of one house, all three, foot at 0,0,0
    b=Bl(78); H=5.0; st=[]
    for c in PL.WAYS:
        n=7; L=2*r+.3; w=L/n; x0=c-L/2
        for i in range(n+1): u=x0+w*i; b.box(u-.09,-.13,u+.09,.13,-.35,H)
        for zz in (-.1,1.05,2.2,3.35,4.5): b.box(x0,-.17,x0+L,.17,zz,zz+.24)
        for i in range(n): u=x0+w*(i+.5); b.box(u-.045,-.06,u+.045,.06,-.42,H)
        for i in range(n+1):
            for zz in (1.17,2.32,3.47):
                for sg in (-1,1): st.append((x0+w*i,sg*.17,zz))
    o=b.done("SM_U_GateS",m="UBronze",bev=.018,seg=1,rays=10,dist=.5,keep=True); q=[]
    for u,y,zz in st: bpy.ops.mesh.primitive_uv_sphere_add(radius=.085,segments=10,ring_count=6,location=(u,y,zz)); q.append(bpy.context.object); q[-1].data.materials.append(mat("Gold",(.8,.5,.1)))
    q=join(q,"st"); [setattr(p,"use_smooth",True) for p in q.data.polygons]; bake_masks(q,6,.2); outu(join([o,q],"SM_U_GateS"))
def g_ribs():
    b=Bl(21); y0=-9.
    for y,a,c in ((21.5,0,1),(13.5,0,1),(5.5,0,.60),(-2.5,0,.26),(-2.5,.80,1),(-10,.87,1),(5.5,.93,1)):
        r=20.; n=34; i0,i1=round(a*n),round(c*n); cx=70.
        for i in range(i0,i1):
            t0,t1=math.pi*i/n+.0015,math.pi*(i+1)/n-.0015; e=min(i-i0 if a>0 else 9,i1-1-i if c<1 else 9); o=b.r.uniform(-.015,.015)+(b.r.uniform(-.12,.12) if e<2 else 0); w=2.0; T=1.75
            for part,(ra,rb,dw) in enumerate(((r,r+T,0),(r+T,r+T+.32,.16))):
                if part and e<3: continue
                P=[]
                for s in (-w/2-dw+o,w/2+dw+o):
                    for q,rr in ((t0,ra),(t0,rb),(t1,rb),(t1,ra)): P.append((cx-rr*math.cos(q),y+s,-.4+rr*math.sin(q)*.86))
                b.hexa(P)
        for s,on in ((-1,a==0),(1,c==1)):
            if on: x=cx+s*(r+T/2); b.box(x-1.5,y-1.6,x+1.5,y+1.6,-1,.75); b.box(x-1.3,y-1.4,x+1.3,y+1.4,.75,1.0)
    b.done("SM_U_Ribs",bev=.05,dist=2.6)
def drumcol(name,seed,h,R=1.,N=20):
    """a broken fluted column of radius one: base, shaft, torn top"""
    rnd=random.Random(seed); parts=[]; bx=box("p",2.34,2.34,.34,(0,0,.10),.04,2); parts.append(bx); parts.append(lathe("b",[(1.12,.26)]+arc(1.06,.40,.13,-90,90,8)+[(1.02,.56),(1.,.66)],64)); sub=[-.5,-.44,-.40,-.30,0,.30,.40,.44]; th=np.array([(k+.5+s)/N*2*math.pi for k in range(N) for s in sub]); tt=np.tile(np.array(sub),N); zs=[.55,.72,.80,.88]+list(np.linspace(1.05,h,26)); P=np.zeros((len(zs),len(th),3)); jl=[h*.36,h*.70]; ph=rnd.uniform(0,6.28)
    tz=np.array([.84+.20*math.sin(a+ph)+.09*math.sin(3*a+ph*2)+.06*math.sin(7*a+ph*3)+.03*math.sin(13*a) for a in th])
    for i,z in enumerate(zs):
        e=min(1,max(0,(z-.72)/.16)); rad=.965*(1-.05*z/h); d=.105*e*np.sqrt(np.clip(1-(tt/.43)**2,0,1)); jd=sum(.02*math.exp(-((z-j_)/.03)**2) for j_ in jl); q=rad-d-jd; zz=np.where(z>1.,1.+(z-1.)*np.minimum(1.,(tz*h-1.)/(h-1.)),z); P[i]=np.stack([q*np.cos(th),q*np.sin(th),zz],-1)
    sh=grid("s",P,close_u=True); bm=bmesh.new(); bm.from_mesh(sh.data); bm.verts.ensure_lookup_table(); m=len(th); base=(len(zs)-1)*m; prev=[bm.verts[base+i] for i in range(m)]
    for f_,dz in ((.80,-.10),(.52,.12),(.22,-.06)):
        ring=[bm.verts.new((v.co.x*f_/(1 if prev[0].index>=0 else 1),v.co.y*f_,v.co.z)) for v in [bm.verts[base+i] for i in range(m)]]; mz=sum(v.co.z for v in ring)/m
        for v in ring: v.co.z=v.co.z*(f_)+mz*(1-f_)+dz+.10*noise.noise(Vector((v.co.x*2.2,v.co.y*2.2,seed)))
        for i in range(m): bm.faces.new((prev[i],prev[(i+1)%m],ring[(i+1)%m],ring[i]))
        prev=ring; bm.verts.ensure_lookup_table()
    bm.faces.new(prev); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(sh.data); bm.free(); nick(sh,[(math.cos(a)*.98,math.sin(a)*.98,h*rnd.uniform(.2,.95)) for a in [rnd.uniform(0,6.28) for _ in range(9)]],.10,seed); parts.append(sh); o=join(parts,name); return fin_(o,name,"UBlock",14,.7)
def g_drums(): [drumcol(f"SM_U_Drum{i}",i*7,h) for i,h in ((1,2.35),(2,2.9),(3,2.0))]
def g_small():
    b=Bl(31)                                                      # where a totem hangs: two low rounds of dark stone
    for r0,r1,z0,z1,n in ((1.35,2.45,-.5,.345,12),(2.42,3.05,-.5,.175,18)):
        for i in range(n):
            a,c=2*math.pi*i/n+.004,2*math.pi*(i+1)/n-.004; st=3; 
            for k in range(st): q0,q1=a+(c-a)*k/st,a+(c-a)*(k+1)/st; b.hexa([(rr*math.cos(q),rr*math.sin(q),z) for z in (z0,z1) for rr,q in ((r0,q0),(r1,q0),(r1,q1),(r0,q1))])
    v=np.array(b.V); o=b.done("SM_U_Seat",m="UDark",bev=.02,rays=16,dist=.5,keep=True); g=lathe("g",[(1.34,.0),(1.34,.33),(1.30,.352),(1.18,.352),(1.14,.33),(.98,.30),(0,.30)],72); g.data.materials.append(mat("Gold",(.8,.5,.1))); bake_masks(g,12,.3); o=join([o,g],"SM_U_Seat"); outu(o)
    # bars of the old cages
    b=Bl(33)
    for k,p in D["cover"]:
        if k!="T": continue
        xs=[q[0] for q in p]; ys=[q[1] for q in p]; x0,x1,y0,y1=map(float,(min(xs),max(xs),min(ys),max(ys))); lx=x1-x0>y1-y0; L=x1-x0 if lx else y1-y0; cx,cy=(x0+x1)/2,(y0+y1)/2; n=round(L/.62); z=ht(cx,cy)
        for i in range(n+1):
            t=i/n; bx,by=(x0+L*t,cy) if lx else (cx,y0+L*t); big=i in(0,n) or i%9==0; w=.17 if big else .055; top=4.7 if big else 4.35+b.r.uniform(-.05,.05); bend=0 if big or b.r.random()>.12 else b.r.uniform(-.16,.16); b.box(bx-w,by-w,bx+w,by+w,z-.4,z+top,0,0 if big else .785,bend)
        for zz in (.35,2.3,4.1): b.box(*((x0,cy-.11,x1,cy+.11) if lx else (cx-.11,y0,cx+.11,y1)),z+zz,z+zz+.17)
    b.done("SM_U_Bars",m="UBronze",bev=.018,seg=1,rays=8,dist=.5)
    # the two gates: ribbed bronze doors that hang in their slots. centre of the foot at 0,0,0, across x
    for nm_,L in (("SM_U_GateX",9.),("SM_U_GateG",8.5)):
        b=Bl(35); n=round(L/.95); w=L/n
        for i in range(n):
            u=-L/2+w*i; b.box(-.16,u+.03,.16,u+w-.03,.25,4.55)
            for zz in (.55,1.75,2.95): b.box(-.24,u+.16,.24,u+w-.16,zz,zz+.98)
            b.box(-.10,u+w*.5-.10,.10,u+w*.5+.10,-.02,.27)
        for zz in (.27,4.4): b.box(-.30,-L/2,.30,L/2,zz,zz+.2)
        o=b.done(nm_,m="UBronze",bev=.02,seg=1,rays=12,dist=.5,keep=True); s=[]
        for i in range(n):
            for zz in (1.64,2.84):
                for sg in (-1,1): bpy.ops.mesh.primitive_uv_sphere_add(radius=.105,segments=14,ring_count=8,location=(sg*.17,-L/2+w*(i+.5),zz)); q=bpy.context.object; q.scale=(.6,1,1); bpy.ops.object.transform_apply(location=True,scale=True); q.data.materials.append(mat("Gold",(.8,.5,.1))); s.append(q)
        s=join(s,"st"); [setattr(p,"use_smooth",True) for p in s.data.polygons]; bake_masks(s,8,.2); outu(join([o,s],nm_))
    # cracked walls people can break, across x
    for nm_,L in (("SM_U_CrackA",8.5),("SM_U_CrackB",8.2)):
        b=Bl(41); H=5.2; nc=5; L0=-L/2-.3; LL=L+.6; b.r.seed(len(nm_)*7+int(L*10))
        for c in range(nc):
            n=4; ed=[L0]+[L0+LL*(i+(.5 if c%2 else 0)+b.r.uniform(-.1,.1))/n for i in range(1 if not c%2 else 0,n)]+[-L0]
            for i in range(len(ed)-1):
                mid=((ed[i]+ed[i+1])/2)/(L/2); weak=max(0,1-abs(mid)*1.3)*(1-abs(c-2)/3.4); b.box(-.72+b.r.uniform(-.22,.12)*weak,ed[i]+.01+.03*weak,.72+b.r.uniform(-.12,.22)*weak,ed[i+1]-.01-.03*weak,H*c/nc-(.4 if c==0 else 0),H*(c+1)/nc-.01-.04*weak,.02+.13*weak)
        b.done(nm_,m="UCrack",bev=.05,rays=16,dist=.6)
    b=Bl(51); b.box(-3.5,-3.5,3.5,3.5,-5.3,-.30); b.box(-3.5,-3.5,3.5,3.5,-.30,0); v=b.done("SM_U_Lift",bev=.05,rays=8,keep=True,dist=1.); b=Bl(52); [b.box(*q,-.42,-.10) for q in ((-3.56,-3.56,3.56,-3.44),(-3.56,3.44,3.56,3.56),(-3.56,-3.56,-3.44,3.56),(3.44,-3.56,3.56,3.56))]; w=b.done("t",m="Gold",bev=.02,rays=6,keep=True); outu(join([v,w],"SM_U_Lift"))
def g_spill():
    """the mouth in the wall the water comes out of: cheeks, a lintel, a worn sill on brackets, iron bars, the dark behind"""
    X=34.; b=Bl(61)
    for sd in (-1,1):
        for i,(z0,z1) in enumerate(((5.95,6.72),(6.74,7.50),(7.52,8.28))): e=(.10,0.,.06)[i]; x0,x1=sorted((X+sd*1.66,X+sd*(2.55+e))); b.box(x0,-21.4,x1,-19.92+e*.5,z0,z1)
        x0,x1=sorted((X+sd*1.62,X+sd*1.98)); b.box(x0,-20.4,x1,-19.22,6.52,6.98); x0,x1=sorted((X+sd*.75,X+sd*1.25)); b.box(x0,-21.2,x1,-19.72,5.15,5.92); b.box(x0+.05,-21.2,x1-.05,-20.05,4.62,5.15)
    b.box(X-1.66,-21.4,X+1.66,-19.34,5.94,6.60)
    for i in range(5): u=-2.6+i*1.04; b.box(X+u+.01,-21.4,X+u+1.03,-19.84+(.10 if i==2 else 0),8.30-(.10 if i==2 else 0),9.02)
    b.box(X-2.85,-21.4,X+2.85,-19.70,9.04,9.24); v=b.done("SM_U_Spill",m="UArch",bev=.05,rays=12,keep=True)
    b=Bl(62); [b.box(X+u-.035,-20.22,X+u+.035,-20.15,6.5,8.3) for u in np.linspace(-1.32,1.32,7)]; b.box(X-1.66,-20.24,X+1.66,-20.13,7.42,7.50); w=b.done("t",m="UIron",bev=.012,rays=6,keep=True)
    P=[(X-1.7,-20.34,6.5),(X+1.7,-20.34,6.5),(X+1.7,-20.34,8.35),(X-1.7,-20.34,8.35)]; o=mesh_obj("vv",P,[(3,2,1,0)]); u=o.data.uv_layers.new(name="UVMap"); [setattr(u.data[l.index],"uv",(P[l.vertex_index][0]-X,P[l.vertex_index][2]-6.5)) for l in o.data.loops]; o.data.materials.append(mat("UDeep",(.01,.01,.01))); outu(join([v,w,o],"SM_U_Spill"))
def g_chunk():
    """what flies when stone breaks, about 30 cm across"""
    for i in (1,2,3):
        r=random.Random(60+i); bm=bmesh.new(); s=[(.20,.15,.12),(.26,.13,.10),(.15,.15,.16)][i-1]
        for _ in range(15): v=Vector((r.gauss(0,1),r.gauss(0,1),r.gauss(0,1))).normalized(); m=max(abs(v.x),abs(v.y),abs(v.z)); v=v.lerp(v/m,.7); bm.verts.new((v.x*s[0],v.y*s[1],v.z*s[2]))
        g=bmesh.ops.convex_hull(bm,input=bm.verts); bmesh.ops.delete(bm,geom=[e for e in g["geom_interior"] if isinstance(e,bmesh.types.BMVert)],context='VERTS'); me=bpy.data.meshes.new("c"); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new(f"SM_U_Chunk{i}",me); bpy.context.scene.collection.objects.link(o); b=o.modifiers.new("b","BEVEL"); b.width=.012; b.segments=1; bpy.context.view_layer.objects.active=o; o.select_set(True); bpy.ops.object.modifier_apply(modifier="b"); fin_(o,f"SM_U_Chunk{i}","UBlock",8,.2)
reset()
for g in sys.argv[sys.argv.index("--")+1:]: globals()["g_"+g]()
