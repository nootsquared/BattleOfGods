"""Hero step 3: hair grown lock by lock, brows, lashes. sculpt.blend -> hair.blend. colour attr: r=root..tip g=random lock b=kind"""
import bpy, json, math, random, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H=r"C:\BattleOfGods\Art\hero"+"\\"; bpy.ops.wm.open_mainfile(filepath=H+"sculpt.blend"); D=bpy.data.objects; rnd=random.Random(11)
def bvh(o): return BVHTree.FromPolygons([v.co for v in o.data.vertices],[p.vertices[:] for p in o.data.polygons])
hi=D["lo"]; T=bvh(hi); C=Vector((0,-.035,1.70))
def az(p): return math.degrees(math.atan2(abs(p.x),-(p.y+.035)))
LA=[0,20,38,48,56,66,84,104,118,140,160,180]; LZ=[1.758,1.759,1.752,1.742,1.727,1.720,1.717,1.708,1.694,1.672,1.662,1.660]
def line(p): return float(np.interp(az(p),LA,LZ))
V=[];F=[];CO=[];UV=[]
def lock(P,Wd,Nm,wid,thk,kind,col):
    """a tapered, slightly cupped blade of hair with a ridge"""
    n=len(P); b=len(V); m=4
    for i,p in enumerate(P):
        t=i/(n-1); d=(P[min(i+1,n-1)]-P[max(i-1,0)]).normalized(); w=Wd[i]; w=(w-d*w.dot(d)).normalized(); u=w.cross(d).normalized()
        if u.dot(Nm[i])<0: u=-u
        tw=wid*(min(1,.45+t*2.6)*max(0,1-t**2.4)**.85+.02); th=thk*(min(1,.6+t*2)*max(0,1-t**2)+.04)
        for a,(x,y) in enumerate(((-1,-.1),(.1,1.0),(1,-.1),(0,-.5))): V.append(p+w*(x*tw/2)+u*(y*th)); CO.append((t,col,kind,1)); UV.append((a/3,t))
    for i in range(n-1):
        for a in range(m): q=(a+1)%m; F.append((b+i*m+a,b+i*m+q,b+(i+1)*m+q,b+(i+1)*m+a))
def near(p): c,n,i,d=T.find_nearest(p); s=(p-c).dot(n); return c,n,(s if s>0 else -d)
def sm(a,b,x): t=min(1,max(0,(x-a)/(b-a))); return t*t*(3-2*t)
def top_(p): return sm(1.712,1.768,p.z)
def high(p):                                                                     # textured crop: boxy and full on top, short round the sides, nothing below the fade
    e=sm(0,.030,p.z-line(p)); k=top_(p); w=sm(.045,.080,abs(p.x)); return .0012+.0065*e+.0195*k*(1-.42*w)+.0050*k*sm(-.03,-.09,p.y)*(1-w)
def flow(p):                                                                     # everything leaves the crown: forward over the top, down the back, down and a touch forward at the sides
    sx=1 if p.x>0 else -1; ax=abs(p.x); k=top_(p); r=sm(.030,.070,p.y); f=max(sm(-.098,-.122,p.y),1-sm(1.752,1.768,p.z) if p.y<-.07 else 0)
    v=Vector((sx*.30*sm(.0,.06,ax),-1.0,-.05))*k+Vector((0,-.42,-1.0))*(1-k); v=v*(1-r)+Vector((sx*.35*sm(.01,.05,ax),.35,-1.0))*r; q=p-Vector((.006,.052,1.77)); g=math.exp(-(q.length/.032)**2); v=v*(1-f)+Vector((sx*.10,-.12,-1.0))*f; return (v*(1-g*.75)+Vector((-q.y,q.x,0))/max(q.length,.004)*g*1.1).normalized()   # a natural whorl at the crown
MX=6
def clump(P,W,N,wid,thk,col,kind=0,tipw=.0,pw=1.7,flat=False):
    """one broad flat lock: fine combed ridges across it, each finishing at its own length, gathering toward the end"""
    n=len(P); b=len(V); ph=rnd.uniform(0,9); ends=[]; e=1.
    for j in range(MX): ends.append(1-.26*abs((j/(MX-1))*2-1)**1.5-rnd.uniform(0,.12))
    D=[(P[min(i+1,n-1)]-P[max(i-1,0)]).normalized() for i in range(n)]; WW=[(W[i]-D[i]*W[i].dot(D[i])).normalized() for i in range(n)]; UU=[]
    for i in range(n):
        u=WW[i].cross(D[i]).normalized(); UU.append(u if u.dot(N[i])>0 else -u)
    for i in range(n):
        for j in range(MX):
            x=(j/(MX-1))*2-1; t=i/(n-1)*ends[j]; q=t*(n-1); a=min(n-2,int(q)); f=q-a; p=P[a].lerp(P[a+1],f); w=WW[a].lerp(WW[a+1],f); u=UU[a].lerp(UU[a+1],f); g=(min(1,.55+t*2.2)*(1-.90*sm(.28,1.0,t))); hh=thk*((1-abs(x)**2.4)*1.0-.45+ (.42 if j%2==0 else -.10)+.16*math.sin(j*2.3+ph))*(1-.75*sm(.55,1,t))*sm(-.05,.18,t+.02)
            V.append(p+w*(x*wid/2*g)+u*hh); r_=1. if j%2==0 else .55; CO.append((min(1,t*r_+.0),min(1,max(0,col+(.10 if j%2==0 else -.16))),kind,1)); UV.append((j/(MX-1),t))
    for i in range(n-1):
        for j in range(MX-1): F.append((b+i*MX+j,b+i*MX+j+1,b+(i+1)*MX+j+1,b+(i+1)*MX+j))
def grow(p0,L,wid,thk,lay,col,K=10,yaw=0.,bend=0.,wave=0.,lift=0.,flick=0.,fr=False):
    """walk a lock over the head. yaw: which way it was ruffled; bend and wave: how it curls; lift, flick: how far the end leaves the head"""
    c,n,_=near(p0); st=L/(K-1); p=c+n*(.0008+max(0,lay)*.4); P=[p.copy()]; N=[n]; ph=rnd.uniform(0,6.3); h0=high(c); d=None
    for i in range(1,K):
        t=i/(K-1); c,n,_=near(p); f=flow(c); f=(f-n*f.dot(n)).normalized(); a=yaw*(1-.45*t*fr)+bend*(t-.3)+wave*math.sin(ph+t*5.5); f=(f*math.cos(a)+n.cross(f)*math.sin(a)).normalized(); d=f if d is None else (d*.45+f*.75).normalized()
        q=p+d*st; c,n,h=near(q); hc=high(c); hc=max(hc,h0*(1-.62*t)) if fr else hc; want=hc*sm(0,.30,t)+lay+lift*t*t+flick*t**3; q=c+n*max(.0010,h+(want-h)*.75); d=(q-p).normalized(); p=q; P.append(p.copy()); N.append(n)
    if not fr:
        k=next((i for i,q in enumerate(P) if q.z<line(q)-.010),K)
        if k<5: return
        P=P[:k]; N=N[:k]; K=k
    W=[N[i].cross((P[min(i+1,K-1)]-P[max(i-1,0)]).normalized()).normalized() for i in range(K)]; clump(P,W,N,wid,thk,col)
# plain dark cap under the locks, so no gap ever shows scalp
me=hi.data; me.calc_loop_triangles(); ix={}; b0=len(V)
def earfree(c): return not (abs(c.x)>.06 and ((c.y+.035)/.031)**2+((c.z-1.660)/.040)**2<1)
for t in me.loop_triangles:
    c=sum((me.vertices[i].co for i in t.vertices),Vector())/3
    if c.z>line(c)+.011 and c.z>1.6 and earfree(c):
        for i in t.vertices:
            if i not in ix: v=me.vertices[i]; ix[i]=len(V); e=sm(.002,.034,v.co.z-line(v.co)); V.append(v.co+v.normal*(high(v.co)*.30*e+.0002)); CO.append((.02,.12,0,1)); UV.append((.5,.1))
        F.append(tuple(ix[i] for i in t.vertices))
print("cap",len(V)-b0)
# roots: spread over one half, then mirrored, each twin a shade different so it still looks cut by hand
S_=[(t,sum((me.vertices[i].co for i in t.vertices),Vector())/3) for t in me.loop_triangles]; S_=[(t,c) for t,c in S_ if c.x>-.002 and c.z>line(c)+.003 and earfree(c)]; cu=np.cumsum([t.area for t,_ in S_]); cu/=cu[-1]
def roots(n,gap,ok):
    R=[]; tries=0
    while len(R)<n and tries<n*80:
        tries+=1; t,_=S_[min(len(S_)-1,int(np.searchsorted(cu,rnd.random())))]; a,b=rnd.random(),rnd.random()
        if a+b>1: a,b=1-a,1-b
        q=[me.vertices[i].co for i in t.vertices]; p=q[0]+(q[1]-q[0])*a+(q[2]-q[0])*b
        if p.x>=0 and ok(p) and all((p-r).length>gap for r in R): R.append(p)
    return R
def layer(n,gap,ok,L,wid,lay,yaw=.3,bend=.4,wave=.15,lift=(0,.002),flick=(0,.002),K=9,fr=False,order=None):
    R=roots(n,gap,ok); R.sort(key=order or (lambda p:p.z))
    for p in R:                                                                  # the same roots left and right, so both sides carry the same amount; each lock then falls its own way
        for sx in (1,-1):
            if sx<0 and p.x<.003: continue
            w=rnd.uniform(*wid); q=Vector((p.x*sx,p.y,p.z))+Vector((rnd.uniform(-1,1),rnd.uniform(-1,1),0))*gap*.3; grow(q,rnd.uniform(*L),w,.0009+w*.085,lay+rnd.uniform(0,.0024),rnd.random(),K=K,yaw=rnd.gauss(0,yaw),bend=rnd.uniform(-bend,bend),wave=wave*rnd.uniform(.4,1.2),lift=rnd.uniform(*lift),flick=rnd.uniform(*flick),fr=fr)
    print("layer",len(R))
layer(240,.0044,lambda p:p.z<1.728 and p.z>line(p)+.001,(.016,.025),(.0036,.0060),-.0008,yaw=.16,bend=.2,K=6)                                                    # where the fade meets the length
layer(250,.0045,lambda p:1.694<p.z<1.752 and p.y>-.075,(.024,.038),(.0050,.0085),-.0002,yaw=.24,bend=.3,K=8,flick=(0,.003))                                        # upper sides and back
layer(170,.0050,lambda p:p.z>1.725 and p.y>.018,(.036,.056),(.0065,.0110),.0006,yaw=.42,bend=.6,wave=.25,lift=(0,.004),flick=(.001,.006))                        # crown
layer(240,.0051,lambda p:p.z>1.738 and -.085<p.y<.030,(.042,.068),(.0065,.0125),.0006,yaw=.50,bend=.7,wave=.30,lift=(0,.005),flick=(.001,.006),order=lambda p:-p.y)   # top, ruffled forward
layer(120,.0056,lambda p:p.y<-.060 and p.z>line(p)+.003 and abs(p.x)<.058,(.040,.066),(.0055,.0105),.0004,yaw=.30,bend=.6,wave=.28,lift=(0,.003),flick=(.001,.008),K=11,fr=True)      # the fringe is simply the front of the top, let down
layer(60,.0085,lambda p:p.y<-.035 and p.z>1.772 and abs(p.x)<.050,(.058,.088),(.0050,.0095),.0024,yaw=.45,bend=.8,wave=.35,lift=(.001,.005),flick=(.003,.012),K=12,fr=True)            # longer pieces that fall over it and kick out at the ends
layer(60,.0105,lambda p:p.z>1.752 and p.y>-.07,(.032,.056),(.0034,.0062),.0030,yaw=.75,bend=1.1,wave=.45,lift=(.004,.011),flick=(.002,.010))                         # tips standing up out of the mess
layer(70,.0052,lambda p:(p-Vector((0,.055,1.77))).length<.042,(.036,.054),(.0065,.0110),.0010,yaw=.55,bend=.7,wave=.3,lift=(0,.004),flick=(.001,.006))                       # and over the crown
layer(26,.0050,lambda p:(p-Vector((0,.052,1.77))).length<.030,(.040,.056),(.0065,.0110),.0016,yaw=2.2,bend=.7,wave=.3,lift=(0,.003),flick=(.001,.005))
# a few pieces laid straight across the whorl so no scalp shows at its centre
for i in range(13):
    a=rnd.uniform(-.75,.75); d0=Vector((math.sin(a),.80,-.50)); p0=Vector((-.013+rnd.uniform(-.011,.011),.058,1.775+rnd.uniform(-.004,.004)))-d0*.024; P=[];N=[]
    for k in range(9):
        t=k/8; c,n,_=near(p0+d0*.050*t+Vector((.8,-d0.x,0))*.004*math.sin(t*3+i)); P.append(c+n*(high(c)*sm(0,.25,t)+.0012+.0022*rnd.random()*(1-t))); N.append(n)
    W=[N[k].cross((P[min(k+1,8)]-P[max(k-1,0)]).normalized()).normalized() for k in range(9)]; w=rnd.uniform(.0070,.0105); clump(P,W,N,w,.0009+w*.085,rnd.random())
# brows
def brow():
    for s in (1,-1):
        for r in range(4):
            for i in range(34):
                t=(i+rnd.uniform(-.3,.3))/33; t=min(1,max(0,t)); x=s*(.0155+.0400*t); z=1.6965+.0078*math.sin(min(1,t/.76)*1.571)-.0070*max(0,(t-.66)/.34)**1.4+(r-1.5)*(.0029*(1-t*.72))+rnd.uniform(-.0006,.0006); hit=T.ray_cast(Vector((x,-.4,z)),Vector((0,1,0)))
                if not hit[0] or (s>0 and abs(x-(.0372-(z-1.700)*.45))<.0026): continue      # the scar cuts the brow
                p,n=hit[0],hit[1]; d=Vector((s*(.35+.85*t),0,(1.0-1.5*t)+(1-r)*.35*(t))); d=(d-n*d.dot(n)).normalized(); L=rnd.uniform(.0075,.0110)*(1-.25*t); P=[];N=[]
                for k in range(5): u=k/4; q=p+d*L*u+Vector((s*.0012*u*u,0,-.0018*u*u*(1-t*.3))); c,nn,_h=near(q); P.append(c+nn*(.0003+.0007*math.sin(u*2.8))); N.append(nn)
                W=[N[k].cross(d).normalized() for k in range(5)]; lock(P,W,N,.0015,.0005,1,rnd.random())
brow()
# lashes: a dark wing along the upper lid, a hint below
for s,nm in((1,"eye_L"),(-1,"eye_R")):
    ev=np.array([v.co for v in D[nm].data.vertices]); c=Vector(ev.mean(0)); R=(np.ptp(ev[:,0]))/2; EB=bvh(D[nm]); up=[];lw=[]
    for i in range(23):
        x=c.x+s*(-.0140+.0305*i/22); prev=None; z=c.z+.018; zz=[]
        for q in range(72):
            zq=c.z+.013-q*.00035; h1=T.ray_cast(Vector((x,-.3,zq)),Vector((0,1,0))); h2=EB.ray_cast(Vector((x,-.3,zq)),Vector((0,1,0))); eye=h2[0] is not None and (h1[0] is None or h2[0].y<h1[0].y); zz.append((zq,eye,h1[0]))
        ix=[q for q,a in enumerate(zz) if a[1]]
        if len(ix)<3: continue
        a,b=ix[0],ix[-1]
        if a>0 and zz[a-1][2]: up.append((zz[a-1][2].copy()))
        if b<71 and zz[b+1][2]: lw.append((zz[b+1][2].copy()))
    print(nm,len(up),len(lw),[round(q.x,4) for q in (up[0],up[-1])])
    for pts,sg,Lm in((up,1,.0046),):
        n=len(pts)
        for i in range(n):                                                      # overlapping short blades
            for j in range(5 if sg>0 else 1):
                f=min(n-1,i+j/5); a=int(f); p=pts[a].lerp(pts[min(n-1,a+1)],f-a); t=(p.x-c.x)*s/.0165; o_=max(0,t+.3); L=Lm*(.45+.55*min(1,o_))*rnd.uniform(.85,1.1); d=Vector((s*(.15+.75*max(0,t)),-.85,.62*sg+ (.1 if sg>0 else 0))).normalized(); P=[p+Vector((0,.0004,0))+d*(L*k/4)+Vector((0,0,sg*L*.35*(k/4)**2)) for k in range(5)]; W=[Vector((1,0,0))]*5; N=[Vector((0,-.4,sg*.9))]*5; lock(P,W,N,.0014 if sg>0 else .0008,.0003,2,rnd.random())
        for i in range(n-1): pass
        rim=[p+Vector((0,-.0004,sg*.0001)) for p in pts]
        if sg>0:
            for q in range(0,n-3,2): seg=rim[q:min(n,q+5)]; K=len(seg); lock(seg,[Vector((0,-.6,.8))]*K,[Vector((0,-.9,.3))]*K,.0024,.0006,2,.5)
mh=bpy.data.meshes.new("hair"); mh.from_pydata([v[:] for v in V],[],F); ca=mh.color_attributes.new("Col",'FLOAT_COLOR','POINT'); ca.data.foreach_set("color",np.array(CO,'f').ravel()); uv=mh.uv_layers.new(name="UVMap"); L_=np.empty(len(mh.loops),'i'); mh.loops.foreach_get("vertex_index",L_); uv.data.foreach_set("uv",np.array(UV,'f')[L_].ravel()); mh.polygons.foreach_set("use_smooth",[True]*len(mh.polygons))
if "hair" in D: bpy.data.objects.remove(D["hair"])
ho=bpy.data.objects.new("hair",mh); bpy.context.scene.collection.objects.link(ho); m=bpy.data.materials.new("Hair"); m.diffuse_color=(.20,.115,.065,1); mh.materials.append(m); print("hair verts",len(V),"tris",len(F)*2)
sk=bpy.data.materials.new("Skin"); sk.diffuse_color=(.80,.58,.45,1)
for n in("lo","hi"): D[n].data.materials.clear(); D[n].data.materials.append(sk)
bpy.ops.wm.save_as_mainfile(filepath=H+"hair.blend")
