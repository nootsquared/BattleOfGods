"""Water sheets, creatures, petals, grate, waterfall and the golden field. Creatures carry two poses: resting in the vertices, flying in U1 (x,y) + U2.x (z); U2.y is how far out along the wing (0 body, up to 1), legs/tail are plain body."""
import sys; sys.path[:0]=[r"C:\BattleOfGods\Art\map"]; from bl_b import *
import math, random; from mathutils import noise as mn, Vector as Ve
reset(); PI=math.pi
def make(name,V,F,col=None,uv=None,u1=None,u2=None,slots=("Air",),fm=None,smooth=True):
    V=np.asarray(V,'f').reshape(-1,3); me=bpy.data.meshes.new(name); me.from_pydata(V.tolist(),[],[tuple(int(i) for i in f) for f in F]); L=np.empty(len(me.loops),'i'); me.loops.foreach_get("vertex_index",L)
    for n,a in (("UVMap",uv),("U1",u1),("U2",u2)):
        a=np.zeros((len(V),2),'f') if a is None else np.asarray(a,'f'); l=me.uv_layers.new(name=n); l.data.foreach_set("uv",a[L].ravel())
    c=me.color_attributes.new("Col","FLOAT_COLOR","POINT"); k=np.ones((len(V),4),'f'); 
    if col is not None: k[:,:np.asarray(col).shape[1]]=col
    c.data.foreach_set("color",k.ravel()); me.color_attributes.active_color=c
    for s in slots: me.materials.append(mat(s,(.5,.5,.5)))
    me.polygons.foreach_set("use_smooth",np.full(len(me.polygons),smooth)); 
    if fm is not None: me.polygons.foreach_set("material_index",np.asarray(fm,'i'))
    me.update(); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); out(o); return o
def sheet(n,m,off=0): return [(off+i*m+j,off+i*m+j+1,off+(i+1)*m+j+1,off+(i+1)*m+j) for i in range(n-1) for j in range(m-1)]
# ---- water
Z=np.load(r"C:\BattleOfGods\Art\map\blend\air_water.npz"); X,Y,big=Z["X"][::2,::2],Z["Y"][::2,::2],Z["big"][::2,::2]; g=lambda k:Z[k][::2,::2]
def water(name,x0,x1):
    m=big&(X>=x0-1e-3)&(X<=x1+1e-3); q=m[:-1,:-1]&m[1:,:-1]&m[1:,1:]&m[:-1,1:]; idx=-np.ones(m.shape,int); use=np.zeros_like(m); 
    for a in (slice(0,-1),slice(1,None)):
        for b in (slice(0,-1),slice(1,None)): use[a,b]|=q
    idx[use]=np.arange(use.sum()); F=np.stack([idx[:-1,:-1][q],idx[:-1,1:][q],idx[1:,1:][q],idx[1:,:-1][q]],1); V=np.stack([X[use],Y[use],np.full(use.sum(),-1.75)],1)
    make(name,V,F,col=np.stack([g("sun")[use]]*3,1),uv=np.stack([X[use]/8,Y[use]/8],1),u1=np.stack([g("phi")[use]-(57-X[use]),g("psi")[use]],1),u2=np.stack([g("dist")[use],g("churn")[use]],1))
water("SM_WaterStream",-17,19); water("SM_WaterVein",19,58)
# the flat stones in the bed, worn by water: low domes with a lip, wet side darker
V=[];F=[];C=[]; rnd=random.Random(5)
for sx,sy,a,b,t in Z["stones"]:
    s=rnd.random()*50; n0=len(V); rings=((1.0,0),(1.04,.09),(.95,.185),(.70,.262),(.33,.295)); M=11
    for k,h in rings:
        for j in range(M):
            q=j/M*2*PI; r=1+.42*mn.noise(Ve((math.cos(q)*1.3+s,math.sin(q)*1.3,s)))+.05*mn.noise(Ve((math.cos(q)*4+s,math.sin(q)*4,k*3))); u,v=a*k*r*math.cos(q),b*k*r*math.sin(q); V.append((sx+u*math.cos(t)-v*math.sin(t),sy+u*math.sin(t)+v*math.cos(t),-2.03+h*1.13*(1+.22*mn.noise(Ve((math.cos(q)*1.7,math.sin(q)*1.7+s,1))))+.006*u)); C.append((.55 if h<.2 else .95,.7 if .19<=h<.27 else .1,s/50,0))
    for i in range(len(rings)-1): F+=[(n0+i*M+j,n0+i*M+(j+1)%M,n0+(i+1)*M+(j+1)%M,n0+(i+1)*M+j) for j in range(M)]
    V.append((sx,sy,-2.03+.338)); C.append((1,0,s/50,0)); F+=[(n0+4*M+j,n0+4*M+(j+1)%M,len(V)-1) for j in range(M)]
make("SM_StreamStones",V,F,col=C,slots=("Marble",),smooth=False)
# ---- the fall at the head of the Vein: a sheet that leaves a cracked stone lip in the end wall, 57 m east, and lands a metre out
nu,nv=17,22; V=[];U=[]
for layer,(w,ofs) in enumerate(((4.6,0),(2.7,-.12))):
    for i in range(nv):
        v=i/(nv-1); z=.42-v*2.2; x=57.12-ofs-1.05*(v**.5 if v>0 else 0)*.86
        for j in range(nu):
            u=j/(nu-1)-.5; bulge=.10*math.cos(u*PI)+.05*mn.noise(Ve((u*5,layer*9,1))); V.append((x-bulge*(.3+v),-17.2+u*w*(1-.10*v)+.06*mn.noise(Ve((u*3,v*2,layer))),z-.05*abs(u))); U.append((u+.5,v*2.4+layer*7))
F=sheet(nv,nu)+sheet(nv,nu,nv*nu); make("SM_FallVein",V,F,uv=U)
V=[];F=[];C=[]                                    # the lip: five broken slabs, wet on top
for k,(y,w,z,d,h) in enumerate(((-20.0,.95,.42,.42,.40),(-19.05,1.2,.30,.62,.28),(-17.95,1.25,.25,.72,.32),(-16.7,1.3,.29,.66,.26),(-15.55,1.15,.31,.56,.30),(-14.6,.9,.45,.40,.44))):
    n0=len(V); s=k*3.7
    for iz,(zz,kk) in enumerate(((z-h,.72),(z-h*.55,.95),(z-.04,1.),(z,.93))):
        for (cx,cy) in ((57.35,-w/2),(57.30-d*kk*.55,-w/2*kk),(57.25-d*kk,-w*.32*kk),(57.22-d*kk*1.04,w*.10),(57.26-d*kk*.93,w*.36*kk),(57.32-d*kk*.5,w/2*kk),(57.35,w/2)): V.append((cx+.05*mn.noise(Ve((cx*3+s,cy*3,iz))),y+cy+.04*mn.noise(Ve((s,cy*4,iz+4))),zz+.03*mn.noise(Ve((cy*3,s,2))))); C.append((.5+.15*iz,.8 if iz>1 else .1,k/5+.1,0))
    m=7; F+=[(n0+i*m+j,n0+i*m+j+1,n0+(i+1)*m+j+1,n0+(i+1)*m+j) for i in range(3) for j in range(m-1)]+[tuple(n0+3*m+j for j in range(m)),tuple(n0+j for j in range(m))[::-1]]
make("SM_FallLip",V,F,col=C,slots=("Marble",),smooth=False)
# ---- where the water leaves: a low drain under the west bank, old bronze bars, one bent, one missing
V=[];F=[];fm=[];C=[]
def tube(P,r,n,mi,c=(1,.3,.5,0)):
    n0=len(V); P=[Ve(p) for p in P]
    for i,p in enumerate(P):
        d=(P[min(i+1,len(P)-1)]-P[max(i-1,0)]).normalized(); a=d.orthogonal().normalized() if abs(d.z)<.9 else Ve((1,0,0)); b=d.cross(a).normalized(); a=b.cross(d); rr=r[i] if isinstance(r,(list,tuple)) else r
        for j in range(n): q=j/n*2*PI; V.append(tuple(p+a*math.cos(q)*rr+b*math.sin(q)*rr)); C.append(c)
    for i in range(len(P)-1): F.extend([(n0+i*n+j,n0+i*n+(j+1)%n,n0+(i+1)*n+(j+1)%n,n0+(i+1)*n+j) for j in range(n)]); fm.extend([mi]*n)
    F.append(tuple(n0+j for j in range(n))[::-1]); F.append(tuple(n0+(len(P)-1)*n+j for j in range(n))); fm.extend([mi]*2)
def block(c,s,rot,mi,seed,bev=.05):               # a worn block: chamfered box, each corner nudged
    n0=len(V); c=Ve(c); 
    for z in (-1,1):
        for lv,ins in ((1-bev*2/s[2],0),(1,bev)) if z>0 else ((1,bev),(1-bev*2/s[2],0)):
            for (px,py) in ((-1,-1),(1,-1),(1,1),(-1,1)):
                p=Ve((px*(s[0]/2-ins),py*(s[1]/2-ins),z*s[2]/2*lv)); p+=Ve((mn.noise(p*2+Ve((seed,0,0))),mn.noise(p*2+Ve((0,seed,0))),mn.noise(p*2+Ve((0,0,seed)))))*.05; p=Ve((p.x,p.y*math.cos(rot)-p.z*math.sin(rot),p.y*math.sin(rot)+p.z*math.cos(rot))); V.append(tuple(c+p)); C.append((.85,.6 if ins else .2,(seed*.37)%1,0))
    for i in range(3): F.extend([(n0+i*4+j,n0+i*4+(j+1)%4,n0+(i+1)*4+(j+1)%4,n0+(i+1)*4+j) for j in range(4)]); fm.extend([mi]*4)
    F.append((n0+3,n0+2,n0+1,n0)); F.append((n0+12,n0+13,n0+14,n0+15)); fm.extend([mi]*2)
cy,hw,zs=-17.25,2.3,-1.15                         # opening 4.6 m wide, springing at -1.15, crown 0.0
for k in range(11):
    a=PI*(k+.5)/11; rx,rz=hw+.27,1.15+.27; block((-16.24,cy+math.cos(a)*rx,zs+math.sin(a)*rz),(.62+.06*(k%3),.60 if k!=5 else .52,.56 if k!=5 else .72),a-PI/2,0,k*1.7+1)
for sd in (-1,1):
    for i in range(2): block((-16.24,cy+sd*(hw+.27+.03*i),-2.0+.42*i+.2),(.60,.56,.44),0,0,30+sd*3+i)
for k in range(9):
    y=cy-hw+.26+k*(2*hw-.52)/8; t=(y-cy)/hw; top=zs+1.12*math.sqrt(max(0,1-t*t))
    if k==6: continue
    bend=.16 if k==5 else 0; tube([(-16.05,y,-2.1),(-16.05+bend*.3,y+bend*.5,-1.5),(-16.05+bend,y+bend*1.2,-1.0),(-16.05,y+bend*.4,top+.08)],.045,6,1)
tube([(-16.0,cy-hw+.1,-1.02),(-16.0,cy,-1.04),(-16.0,cy+hw-.1,-1.02)],.05,6,1)
n0=len(V); V+=[(-16.55,cy-hw-.2,-2.2),(-16.55,cy+hw+.2,-2.2),(-16.55,cy+hw+.2,.1),(-16.55,cy-hw-.2,.1)]; C+=[(1,0,0,0)]*4; F.append((n0,n0+1,n0+2,n0+3)); fm.append(2)
make("SM_Drain",V,F,col=C,slots=("Marble","Bronze","Dark"),fm=fm,smooth=False)
# ---- cards (x,z in -.5 .. .5) and small falling things
def card(n,k=1): make(n,[(x/k-.5,0,z/k-.5) for z in range(k+1) for x in range(k+1)],sheet(k+1,k+1),uv=[(x/k,z/k) for z in range(k+1) for x in range(k+1)])
card("SM_AirDot"); card("SM_AirPuff"); card("SM_AirBreath"); card("SM_AirShaft",4)
def blade(n,w,cup,tip,nu=3,nv=6,notch=0):
    V=[];U=[]
    for i in range(nv):
        v=i/(nv-1); ww=w*math.sin(PI*min(1,v*(1-tip)+tip*.55+.02))**.75
        for j in range(nu): u=j/(nu-1)*2-1; V.append((v-.5-notch*(1-abs(u))*(v>.99),u*ww/2,cup*(u*u*.5+(v-.4)**2))); U.append((v,(u+1)/2))
    make(n,V,sheet(nv,nu),uv=U)
blade("SM_AirPetal",.74,.42,.10,notch=.12); blade("SM_AirLeaf",.44,.30,.04); blade("SM_AirFeather",.21,.30,.05,nu=5,nv=8)
# ---- creatures: nose along +x, feet at 0
class Cr:
    def __init__(s): s.a=[];s.b=[];s.w=[];s.c=[];s.F=[]
    def loft(s,A,B,n,col,cap=True,wing=0):      # A,B: rings [(centre),(ry),(rz)] in the resting and flying pose
        k=len(s.a)
        for i,(ra,rb) in enumerate(zip(A,B)):
            for R,L in ((ra,s.a),(rb,s.b)):
                c,ry,rz=R[0],R[1],R[2]; pit=R[3] if len(R)>3 else 0
                for j in range(n): q=j/n*2*PI; y,z=ry*math.cos(q),rz*math.sin(q); L.append((c[0]-z*math.sin(pit),c[1]+y,c[2]+z*math.cos(pit)))
            cc=col(i) if callable(col) else col; s.c+=[cc if not callable(cc) else cc(j/n) for j in range(n)]; s.w+=[wing]*n
        s.F+=[(k+i*n+j,k+(i+1)*n+j,k+(i+1)*n+(j+1)%n,k+i*n+(j+1)%n) for i in range(len(A)-1) for j in range(n)]
        if cap: e=k+(len(A)-1)*n; s.F+=[tuple(k+j for j in range(n)),tuple(e+j for j in range(n))[::-1]]
    def surf(s,A,B,W,col,nu):                      # a sheet given point by point in both poses
        k=len(s.a); s.a+=A; s.b+=B; s.w+=W; s.c+=col; s.F+=sheet(len(A)//nu,nu,k)
    def done(s,name,scale=1.):
        a=np.array(s.a)*scale; b=np.array(s.b)*scale; d=b-a; make(name,a,s.F,col=s.c,u1=d[:,:2],u2=np.stack([d[:,2],np.array(s.w)],1),uv=np.stack([np.array(s.w),a[:,0]],1))
def bird(name,body,back,belly,wingc,tip,beak,scale,neck=None,legs=None,span_=1.05,chord=1.):
    B=Cr(); sh=lambda c,q:tuple(x*(.80+.20*math.sin(q*2*PI)) for x in c)
    col=lambda i:(lambda q:(back if math.sin(q*2*PI)>-.15 else belly))
    rest=[((.62,0,.98),.035,.035,.3),((.54,0,.99),.11,.12,.3),((.42,0,.99),.19,.19,.3),((.26,0,.86),.21,.23,.7),((.08,0,.62),.27,.29,.8),((-.16,0,.40),.25,.26,.7),((-.42,0,.24),.12,.12,.5),((-.52,0,.19),.09,.05,.4)]
    fly=[((.80,0,.60),.035,.035),((.70,0,.61),.10,.11),((.58,0,.61),.17,.17),((.40,0,.58),.20,.21),((.12,0,.55),.25,.24),((-.18,0,.55),.22,.20),((-.46,0,.57),.11,.10),((-.56,0,.58),.09,.04)]
    if neck: rest,fly=neck
    B.loft(rest,fly,8,col)
    k0,k1=rest[0],fly[0]; bl=.17 if not neck else .42; pr=k0[3] if len(k0)>3 else 0; B.loft([((k0[0][0]-.02,0,k0[0][2]),.045,.045),((k0[0][0]+bl,0,k0[0][2]-bl*.18),.004,.004)],[((k1[0][0]-.02,0,k1[0][2]),.045,.045),((k1[0][0]+bl,0,k1[0][2]-bl*.05),.004,.004)],5,lambda i:beak)
    if not neck:
        for sgn in (-1,1):                          # a dark bead of an eye
            B.loft([((.52,sgn*.095,1.03),.018,.03),((.50,sgn*.112,1.03),.008,.02)],[((.68,sgn*.092,.645),.018,.03),((.66,sgn*.108,.645),.008,.02)],5,(.012,.010,.014))
    e0,e1=rest[-1][0],fly[-1][0]; tl=.42 if not neck else .30                                 # tail: fans open in flight
    B.surf([(e0[0]+.04-t*tl,(j-1)*(.06+.04*t),e0[2]-t*tl*.42+.01*(j==1)) for t in (0,.5,1) for j in range(3)],[(e1[0]+.04-t*tl,(j-1)*(.07+.20*t),e1[2]-.02*t+.015*(j==1)) for t in (0,.5,1) for j in range(3)],[0]*9,[back if t<1 else tip for t in (0,.5,1) for j in range(3)],3)
    span=[0,.22,.46,.72,1.0]; sp=span_ if not neck else 1.15; bx,bz=(.10,.66) if not neck else (.16,.80); fx,fz=(.12,.62) if not neck else (.14,.87)
    for sgn in (-1,1):
        A=[];G=[];W=[];K=[]
        for t in span:
            ch=(.46 if t<.5 else .46-.52*(t-.5)*1.45)*(chord if not neck else .95); lead=(.10*math.sin(t*PI)-.22*t*t)
            for j,q in enumerate((0,.5,1)):
                G.append((fx+.12+lead-q*ch,sgn*(.16+t*sp),fz+.03*math.sin(q*PI)-.02*t)); f=.30+.62*t                      # folded: laid back along the flank, tips crossing over the tail
                A.append((bx+.10-t*(.62 if not neck else .72)-q*.10*(1-t),sgn*((.235 if not neck else .145)*(1-t*.80)+.012+.02*math.sin(q*PI)),bz+.06-t*(.40 if not neck else .20)-q*(.27*(1-.6*t)))); W.append(max(.02,t)); K.append(tip if (t>.8 or q>.9) else tuple(wingc[i]*(1.12 if q<.3 else .92) for i in range(3)))
        B.surf(A,G,W,K,3)
    if legs is None: lg=[((.02,sgn*.09),.30,.0) for sgn in (-1,1)]
    else: lg=legs
    for (x,y),h,up in lg: B.loft([((x-.04,y,h+.08),.022,.022),((x+.02,y,up+.02),.014,.014),((x+.12,y,up+.004),.012,.004)],[((x-.18,y,.45),.02,.02),((x-.32,y,.42),.012,.012),((x-.40,y,.42),.008,.004)],4,lambda i:beak)
    B.done(name,scale)
bird("SM_AirFinch",None,(.20,.115,.075),(.82,.60,.36),(.115,.085,.080),(.035,.030,.036),(.75,.38,.06),.165)          # warm garden bird, 16 cm
bird("SM_AirDove",None,(.62,.60,.60),(.86,.80,.74),(.55,.54,.57),(.16,.15,.19),(.62,.24,.18),.26)                   # pale stone dove
bird("SM_AirCrow",None,(.030,.030,.040),(.022,.022,.028),(.040,.042,.060),(.012,.012,.016),(.055,.050,.050),.36)
bird("SM_AirGull",None,(.50,.55,.60),(.92,.90,.86),(.52,.57,.62),(.05,.05,.06),(.85,.48,.05),.44,span_=1.55,chord=.82)
bird("SM_AirEagle",None,(.17,.095,.045),(.30,.17,.075),(.20,.115,.055),(.055,.035,.028),(.80,.52,.08),1.05,span_=1.75,chord=1.25)
# heron: long S neck, one leg tucked. sizes in metres straight away
nr=[((.30,0,1.36),.022,.022,0),((.20,0,1.38),.042,.045,0),((.10,0,1.35),.040,.042,.6),((.08,0,1.22),.030,.030,1.4),((.16,0,1.06),.032,.032,1.2),((.20,0,.92),.060,.070,.7),((.08,0,.80),.13,.15,.35),((-.14,0,.72),.13,.14,.25),((-.36,0,.62),.055,.055,.3)]
nf=[((.62,0,.98),.022,.022,0),((.52,0,1.0),.042,.045,0),((.42,0,.97),.040,.042,.3),((.36,0,.90),.034,.034,.9),((.40,0,.82),.036,.040,.4),((.30,0,.80),.065,.080,.1),((.10,0,.80),.13,.14,0),((-.14,0,.80),.12,.12,0),((-.38,0,.82),.05,.05,0)]
nr=[nr[0]]+nr[1:]; bird("SM_AirHeron",None,(.36,.42,.50),(.88,.86,.82),(.30,.36,.45),(.050,.055,.080),(.80,.46,.08),1.,neck=(nr,nf),legs=[((-.02,.05),.62,0.),((.02,-.05),.60,.42)])
# butterfly: resting with wings shut above the back, flying with them open. w tells the wing
def fly_(name,wg,body,scale,shut):
    B=Cr(); B.loft([((.5,0,.06),.05,.05),((.3,0,.07),.09,.09),((0,0,.08),.07,.07),((-.55,0,.04),.03,.03)],[((.5,0,.3),.05,.05),((.3,0,.31),.09,.09),((0,0,.30),.07,.07),((-.55,0,.26),.03,.03)],5,body)
    for sgn in (-1,1):
        for pts in wg:                               # each wing: a leading and a trailing edge
            A=[];G=[];W=[];K=[]
            for (r,xl,xt,kc) in pts:
                for q in (0,.5,1):
                    x=xl+(xt-xl)*q; G.append((x,sgn*r,.32)); A.append((x-.1,sgn*(.02+.05*r),.10+r*.96) if shut else (x,sgn*r,.32)); W.append(max(.02,r/1.3)); K.append(kc[int(q*2)] )
            B.surf(A,G,W,K,3)
    B.done(name,scale)
w_,m_,d_=(1,1,1),(.62,.62,.62),(.03,.022,.03)       # white is tinted per insect in the material, dark stays dark
fly_("SM_AirButterfly",[[(.03,.36,.05,(d_,m_,m_)),(.45,.62,.02,(d_,w_,w_)),(.95,.90,.18,(d_,w_,w_)),(1.25,.86,.42,(d_,d_,d_))],[(.03,.10,-.22,(m_,m_,m_)),(.42,.04,-.62,(w_,w_,d_)),(.78,-.06,-.72,(w_,w_,d_)),(.92,-.24,-.56,(d_,d_,d_))]],(.05,.035,.03),.052,True)
fly_("SM_AirDragonfly",[[(.03,.36,.24,(d_,w_,w_)),(.8,.52,.22,(d_,w_,w_)),(1.5,.50,.30,(d_,w_,d_))],[(.03,.14,-.02,(d_,w_,w_)),(.8,.06,-.26,(d_,w_,w_)),(1.4,-.02,-.20,(d_,w_,d_))]],(.02,.30,.26),.05,False)
# dragonfly tail: its own long body, joined as a second loft (kept simple: the body above is the thorax)
B=Cr(); bc=lambda i:((.05,.028,.015) if i%2 else (.86,.50,.05)); q_=[((.5,0,.0),.05,.05),((.34,0,.01),.17,.17),((.18,0,.02),.20,.20),((.02,0,.0),.23,.23),((-.16,0,-.02),.23,.23),((-.34,0,-.05),.18,.18),((-.52,0,-.10),.05,.05)]; B.loft(q_,q_,6,bc)
for sgn in (-1,1):
    A=[(.22-j*.16+t*.10-(.10*t*t),sgn*(.08+t*.62),.17+.05*t) for t in (0,.5,1) for j in (0,1)]; B.surf(A,A,[max(.03,t) for t in (0,.5,1) for j in (0,1)],[(.74,.80,.80)]*6,2)
B.done("SM_AirBee",.05)
# koi: 14 rings, tail and fins; U2.y holds distance from the nose for the swimming wave
B=Cr(); prof=[(0,.012,.014),(.05,.045,.045),(.14,.068,.070),(.28,.078,.085),(.45,.068,.072),(.62,.044,.048),(.76,.024,.030),(.84,.016,.026)]
def kc(i): return lambda q:(1,.0,prof[i][0],1)
r=[((.45-x,0,.09),a,b) for x,a,b in prof]; k=len(B.a); B.loft(r,r,8,lambda i:(1.,1.,1.)); B.w=[.45-v[0] for v in B.a]
def fin(P):
    k=len(B.a); B.a+=P; B.b+=P; B.w+=[.45-p[0] for p in P]; B.c+=[(.82,.82,.86)]*len(P); B.F.append(tuple(range(k,k+len(P))))
fin([(-.38,0,.09),(-.60,.0,.20),(-.54,0,.09)]); fin([(-.38,0,.09),(-.54,0,.09),(-.60,0,-.01)]); fin([(.18,0,.17),(-.02,0,.215),(-.12,0,.155)])
for sgn in (-1,1): fin([(.27,sgn*.06,.06),(.16,sgn*.20,.045),(.12,sgn*.07,.055)]); fin([(-.05,sgn*.05,.05),(-.14,sgn*.13,.04),(-.17,sgn*.05,.05)])
B.done("SM_AirKoi",1.)
# ---- a box round the Vein, seen from inside: its shader finds the vault behind each pixel and plays water light on it
bx=[(x,y,z) for z in (-2.3,1.7) for y in (-21.7,-12.7) for x in (15.5,57.6)]; make("SM_VeinLight",bx,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],smooth=False)
bx=[(x,y,z) for z in (-4,14) for y in (-109,109) for x in (-109,109)]; make('SM_AirTint',bx,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],smooth=False)
# ---- the golden field: a curtain on the balustrade ring. u: metres along the ring, v: 0 at the stone, 1 at the hem
N=512; R=124.36; H=14.; rows=(0,.12,.26,.40,.53,.65,.76,.86,.94,1.0); V=[];U=[]
for v in rows:
    for i in range(N+1): a=i/N*2*PI; V.append((R*math.cos(a),R*math.sin(a),49.85+v*H)); U.append((i/N,v))
m=N+1; make("SM_Field",V,[(i*m+j,i*m+j+1,(i+1)*m+j+1,(i+1)*m+j) for i in range(len(rows)-1) for j in range(N)],uv=U)
bpy.ops.wm.save_as_mainfile(filepath=r"C:\BattleOfGods\Art\map\blend\air.blend")
