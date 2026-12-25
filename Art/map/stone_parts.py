"""Barrow stone: the smaller things the pieces are put together from"""
from stone_lib import *
def foot(k,w,d,h=.32,at=(0,0,0),bev=.03,**a):
    """the bottom course: long worn blocks right on the edge of the rectangle"""
    k.ashlar(w,d,h,at,course=h,lw=(.9,1.7),bev=bev,rough=.02,core=False,**a)
def meander(k,L,h,at,rz=0,slot="Stone",t=.03,**a):
    """key pattern along x, standing on a wall that faces -y"""
    n=max(1,int(L/(h*1.25))); u=L/n; b=h*.16; k.push(X_(at,rz)); P=lambda x0,x1,z0,z1: k.plain(x1-x0,t,z1-z0,((x0+x1)/2,0,z0),slot=slot,bev=.004,warp=0,step=9,**a)
    for i in range(n):
        x=-L/2+i*u; P(x,x+u,0,b); P(x+u*.10,x+u*.10+b,b,h); P(x+u*.10+b,x+u*.85,h-b,h); P(x+u*.85-b,x+u*.85,h*.36,h-b); P(x+u*.42,x+u*.85-b,h*.36,h*.36+b)
    k.pop()
def dentils(k,L,at,rz=0,s=.11,slot="Stone",**a):
    n=int(L/(s*1.7)); k.push(X_(at,rz))
    for i in range(n):
        if k.r.random()<.06: continue
        k.plain(s,s*1.1,s*1.15,(-L/2+(i+.5)*L/n,0,0),slot=slot,bev=.006,warp=.002,step=9,**a)
    k.pop()
def rosette(k,r,at,rz=0,slot="Stone",n=8,**a):
    k.push(X_(at,rz)); k.lathe([(r,0),(r,.02),(r*.92,.035),(r*.86,.02)],24,rx=90,slot=slot,**a)
    for i in range(n):
        t=2*pi*i/n; k.lathe([(r*.05,0),(r*.17,.02),(r*.18,.04),(r*.10,.06),(.004,.065)],8,(math.cos(t)*r*.52,-.01,math.sin(t)*r*.52),rx=90,slot=slot,squash=1.5 if i%2 else 1.2,**a)
    k.lathe([(r*.20,0),(r*.2,.05),(r*.12,.085),(.005,.095)],12,(0,-.01,0),rx=90,slot=slot,**a); k.pop()
def garland(k,L,sag,at,rz=0,slot="Stone",r=.075,**a):
    k.push(X_(at,rz)); P=[Vector((-L/2+L*t,-.02-.05*math.sin(pi*t),-sag*math.sin(pi*t)**.9)) for t in np.linspace(0,1,15)]; k.tube(P,lambda t:r*(.55+.6*math.sin(pi*t)),7,slot,**a)
    for i in range(1,14):
        for s in(-1,1): t=i/14; p=P[i]; k.block(r*1.3,r*.5,r*2.0,(p.x,p.y-r*.75,p.z-r*.9),rz=0,ry=s*38+(t-.5)*90,slot=slot,chips=0,bite=0,bev=.012,step=9,**a)
    for x in(-L/2,L/2): k.lathe([(.06,0),(.07,.03),(.03,.06)],10,(x,0,0),rx=90,slot=slot,**a); k.plain(.05,.03,.30,(x-.03,-.02,-.33),ry=6,slot=slot,**a); k.plain(.05,.03,.24,(x+.05,-.02,-.27),ry=-8,slot=slot,**a)
    k.pop()
def handles(k,r0,z0,r1,z1,out,rad,at,rz,slot,**a):
    for s in(0,180): k.push(X_(at,rz+s)); k.tube([(r0*.93,0,z0),(r0+out*.6,0,z0+(z1-z0)*.35),(r0+out*.75,0,z0+(z1-z0)*.75),(r1+out*.4,0,z1+rad),(r1*.9,0,z1-rad*.4)],rad,6,slot,**a); k.pop()
JARS=dict(amphora=[(.05,0),(.09,.04),(.17,.16),(.235,.34),(.25,.50),(.225,.64),(.15,.74),(.085,.79),(.075,.93),(.105,.96),(.105,1.),(.075,1.)],
    hydria=[(.13,0),(.14,.03),(.10,.06),(.18,.20),(.28,.42),(.29,.55),(.22,.68),(.11,.76),(.10,.92),(.16,.97),(.16,1.),(.12,1.)],
    krater=[(.20,0),(.21,.05),(.09,.12),(.10,.20),(.27,.34),(.33,.52),(.32,.76),(.36,.92),(.42,.97),(.42,1.),(.36,1.),(.33,.90)],
    pithos=[(.16,0),(.18,.03),(.30,.25),(.38,.50),(.37,.68),(.27,.86),(.22,.90),(.26,.94),(.27,.98),(.24,1.),(.19,.98),(.19,.90)],
    pot=[(.27,0),(.29,.04),(.36,.45),(.41,.80),(.46,.82),(.47,.97),(.45,1.),(.40,1.),(.38,.90)],
    bowl=[(.18,0),(.20,.06),(.14,.12),(.30,.35),(.46,.72),(.52,.92),(.53,1.),(.49,1.),(.44,.80)])
def jar(k,h,at,kind="amphora",rz=0,rx=0,ry=0,slot="Terra",band="TerraDark",moss=None,var=None,soil=False,seg=20):
    P=JARS[kind]; v=k.r.uniform(.15,1) if var is None else var; mo=dict(moss=moss) if moss is not None else {}; k.push(X_(at,rz,rx,ry)); k.lathe([(r*h,z*h) for r,z in P],seg,slot=slot,var=v,**mo)
    rr=lambda z: float(np.interp(z,[q[1] for q in P[:-3]],[q[0] for q in P[:-3]]))
    bz=dict(amphora=(.30,.52,.70),hydria=(.36,.50,.66),krater=(.55,.60,.74),pithos=(.30,.55,.80),pot=(.40,.70),bowl=(.62,.80))[kind]
    if band:
        for z in bz: t=.035 if kind!="pithos" else .02; e=.006 if h<1 else .012; k.lathe([(rr(z)*h+e,z*h),(rr(z+t/2)*h+e*1.4,(z+t/2)*h),(rr(z+t)*h+e,(z+t)*h)],seg,slot=band,var=v,cap=False,**mo)
    if kind=="amphora": handles(k,.20*h,.68*h,.08*h,.90*h,.07*h,.022*h,(0,0,0),0,slot,var=v,**mo)
    if kind=="hydria": handles(k,.26*h,.58*h,.24*h,.66*h,.10*h,.022*h,(0,0,0),0,slot,var=v,**mo)
    if kind=="krater": handles(k,.32*h,.70*h,.38*h,.90*h,.14*h,.026*h,(0,0,0),20,slot,var=v,**mo)
    if soil: z=.90 if kind in("pot","bowl") else .92; r=rr(.80)*h*.96; k.lathe([(r,z*h-.02),(r*.7,z*h+.01*h),(r*.25,z*h+.03*h),(.004,z*h+.035*h)],12,slot="Soil",cap=False)
    k.pop()
def skep(k,r,h,at,rz=0,**a):
    pr=[]; n=11
    for i in range(n): t=i/n; rr=r*(1-t**2.6)**.55; pr+=[(rr*.97,h*t),(rr*1.05+.006,h*(t+.45/n)),(rr*.97,h*(t+.9/n))]
    k.lathe(pr+[(.01,h)],22,at,rz=rz,slot="Straw",**a); k.push(X_(at,rz)); k.lathe([(.055,0),(.055,.03)],10,(0,-r*1.0,h*.16),rx=90,slot="Dark"); k.pop()
def tiles(k,w,d,z,rise,at=(0,0),slot="Terra",miss=.05,ridge=True,moss=.7,rz=0):
    """a tiled gable, ridge along x"""
    h=d/2; L=math.hypot(h,rise); ang=math.degrees(math.atan2(rise,h)); n=max(3,round(w/.30)); rows=max(2,round(L/.42)); u=w/n; rl=L/rows; k.push(X_((*at,0),rz))
    for s in(0,180):
        k.push(X_((0,0,z),s)@X_((0,-h,0),rx=ang)); k.plain(w-.04,L,.06,(0,L/2,-.05),slot="Wood",moss=.3,step=9)
        for i in range(n):
            for j in range(rows):
                if k.r.random()<miss: continue
                x=-w/2+(i+.5)*u; k.block(u*.98,rl*1.10,.030,(x,(j+.5)*rl,.024),rx=-2.5,rz=k.u(-1.5,1.5),slot=slot,chips=k.r.choice([0,0,1]),bite=0,bev=.007,moss=moss,step=9)
                if i<n-1: k.lathe([(u*.235,-rl*.55),(u*.20,rl*.55)],10,(x+u/2,(j+.5)*rl,.035),rx=-92,rz=k.u(-2,2),slot=slot,moss=moss)
        k.pop()
    if ridge:
        m=max(3,int(w/.45))
        for i in range(m): k.lathe([(.12,-w/m*.54),(.105,w/m*.54)],10,(-w/2+(i+.5)*w/m,0,z+rise+.02),ry=90,slot=slot,moss=moss)
    k.pop()
def gable(k,w,d,z,rise,at=(0,0),slot="Stone",t=.16,**a):
    """solid stone gable with raking cornice, front to -y and back"""
    k.push(X_((at[0],at[1],z))); k.prism([(-w/2+.05,0),(w/2-.05,0),(0,rise-.02)],d-.14,slot=slot,**a)
    for s in(-1,1):
        L=math.hypot(w/2,rise); ang=math.degrees(math.atan2(rise,w/2)); n=max(2,round(L/.8))
        for i in range(n): f=(i+.5)/n; k.block(L/n-.01,d,t,(s*(w/2)*(1-f),0,rise*f-t*.15),ry=s*ang,slot=slot,**a)
    k.block(.30,d,.22,(0,0,rise-.02),slot=slot,**a); k.pop()
def acroter(k,h,at,rz=0,slot="Stone",n=7,**a):
    """palmette"""
    k.push(X_(at,rz)); k.plain(h*.5,h*.22,h*.16,(0,0,0),slot=slot,**a)
    for i in range(n): t=(i/(n-1)-.5)*2.5; L=h*(.86-.24*abs(t)); k.block(h*.13,h*.11,L,(math.sin(t)*h*.06,0,h*.13),ry=math.degrees(t),slot=slot,chips=0,bite=0,bev=.02*h,step=9,**a)
    k.lathe([(h*.13,-h*.08),(h*.13,h*.08)],12,(0,0,h*.18),rx=90,slot=slot,**a); k.pop()
def volute(k,r,at,rz=0,dep=.2,flip=1,slot="Stone",turns=2.3,**a):
    P=[]; n=44
    for i in range(n): t=i/(n-1); q=r*(1-t)**1.05*.88+r*.10; an=turns*2*pi*t; P.append((flip*q*math.cos(an),-dep/2,q*math.sin(an)))
    k.push(X_(at,rz)); k.tube(P,lambda t:r*.12*(1-.6*t),6,slot,**a); k.lathe([(r*.98,-dep/2),(r*.98,dep/2)],28,rx=90,slot=slot,bev=.01,**a); k.lathe([(r*.17,0),(r*.15,.04),(.005,.06)],12,(0,-dep/2-.01,0),rx=90,slot=slot,**a); k.pop()
def column(k,r,h,at=(0,0,0),rz=0,rx=0,ry=0,drums=None,flute=16,ent=.13,top=True,slot="Stone",brk=0,**a):
    """doric: drums a hair off each other; brk: broken off crooked"""
    k.push(X_(at,rz,rx,ry)); n=drums or max(1,round(h/(r*2.1))); f=lambda t: r*(1-ent*t**1.3); hc=r*.62 if top else 0; H=h-hc
    for i in range(n):
        a0,a1=i/n,(i+1)/n; last=i==n-1; B=[((k.u(-.2,.2)*r,k.u(-.2,.2)*r,H-brk*.5),(k.u(-.8,.8),k.u(-.8,.8),1)),((r*.4*k.r.choice([-1,1]),0,H-brk*.25),(k.u(.4,1)*k.r.choice([-1,1]),k.u(-.6,.6),.8))] if last and brk else []
        k.lathe([(f(a0)*.965,H*a0+.004),(f(a0),H*a0+.02),(f((a0+a1)/2),H*(a0+a1)/2),(f(a1),H*a1-.02),(f(a1)*.965,H*a1-.004)],flute=flute,at=(k.u(-.012,.012),k.u(-.012,.012),0),rz=k.u(-2,2),breaks=B,slot=slot,**a)
    if top: q=f(1); k.lathe([(q*.98,H-.01),(q*1.02,H+.03),(q*1.30,H+hc*.42),(q*1.36,H+hc*.52),(q*1.30,H+hc*.56)],36,slot=slot,**a); k.block(q*2.75,q*2.75,hc*.44,(0,0,H+hc*.56),slot=slot,**a)
    k.pop()
def mould(o=.0,h=.3,kind="cornice"):
    """(out, height) profiles; `o` is the furthest reach"""
    if kind=="cornice": return [(o-.16,0),(o-.16,h*.10),(o-.12,h*.16),(o-.10,h*.38),(o-.03,h*.46),(o-.03,h*.52),(o,h*.56),(o,h*.88),(o-.03,h)]
    return [(o,0),(o,h*.40),(o-.03,h*.46),(o-.02,h*.56),(o-.035,h*.66),(o-.10,h*.78),(o-.10,h*.86),(o-.13,h)]
def up(pr,z): return [(a,b+z) for a,b in pr]
def inscription(k,lines_,size,at,rz=0,slot="Red",gap=1.25,font=None):
    for i,t in enumerate(lines_): m=X_(at,rz)@Vector((0,0,-i*size*gap)); k.text(t,size,m,rz=rz,depth=.012,slot=slot,moss=.2,font=font)
def flamelet(k,at,s=1.): x,y,z=at; k.lathe([(.002,0),(.013*s,.018*s),(.015*s,.032*s),(.008*s,.055*s),(.001,.085*s)],7,at,slot="Glow",moss=1,var=.8)
def candle(k,at,h=.12,r=.03,lit=True):
    x,y,z=at; k.lathe([(r*1.5,0),(r*1.7,.008),(r*1.05,.02),(r,h*.5),(r*.96,h*.97),(r*.7,h)],10,at,slot="Wax",moss=0)
    if lit: flamelet(k,(x,y,z+h+.005))
def lamp(k,at,rz=0,s=1.,lit=True):
    k.push(X_(at,rz,s=s)); k.lathe([(.05,0),(.085,.02),(.095,.045),(.07,.065),(.035,.06),(.03,.05)],16,slot="Terra",moss=.1); k.prism([(-.028,.02),(.028,.02),(.022,.06),(-.022,.06)],.10,(0,-.12,0),slot="Terra",moss=.1); k.tube([(0,.085,.03),(0,.13,.05),(0,.12,.085),(0,.07,.065)],.010,6,"Terra")
    if lit: flamelet(k,(0,-.15,.055))
    k.pop()
def fruit(k,at,r,slot): k.lathe([(r*.35,.02*r),(r*.85,.35*r),(r,.95*r),(r*.75,1.55*r),(r*.25,1.75*r),(r*.08,1.62*r)],10,at,slot=slot,moss=0,rx=k.u(-25,25),ry=k.u(-25,25))
def basket(k,at,r=.24,h=.2,fill=("Red","Ochre","Red"),rz=0):
    k.push(X_(at,rz)); n=6
    for i in range(n): t=i/n; k.lathe([(r*(.72+.28*t),h*t),(r*(.76+.28*t)+.012,h*(t+.5/n)),(r*(.73+.28*t),h*(t+1/n))],18,rz=i*10,slot="Straw",moss=.2,cap=i==0)
    k.tube([(r*math.cos(a),0,h+r*1.0*math.sin(a)) for a in np.linspace(0,pi,11)],.014,6,"Straw",moss=.2)
    if fill:
        for i in range(11): a=k.u(0,6.3); q=r*.72*math.sqrt(k.r.random()); fruit(k,(q*math.cos(a),q*math.sin(a),h*.72+(r-q)*.35),r*.23,k.r.choice(fill))
    k.pop()
def ladder(k,h,at,rz=0,lean=14,w=.46):
    k.push(X_(at,rz,rx=-lean)); [k.block(.06,.045,h*k.u(.97,1.0),(s*w/2,0,0),ry=s*-1.2,slot="Wood",chips=1,bite=0) for s in(-1,1)]
    [k.block(w+.12,.035,.04,(0,-.01,.25+i*.32),ry=k.u(-3,3),slot="Wood2",chips=0,bite=0) for i in range(int(h/.32))]; k.pop()
def tool(k,kind,at,rz=0,lean=12):
    k.push(X_(at,rz,rx=-lean,ry=k.u(-6,6))); k.tube([(0,0,0),(0.01,0,.7),(-.005,0,1.42)],.019,7,"Wood2",moss=.1)
    if kind=="rake": k.plain(.44,.035,.04,(0,0,1.40),slot="Wood"); [k.plain(.018,.10,.018,(-.2+i*.057,-.05,1.41),slot="Wood",bev=.003,step=9) for i in range(8)]
    if kind=="spade": k.prism([(-.10,0),(.10,0),(.10,.22),(0,.31),(-.10,.22)],.012,(0,0,1.38),slot="Iron")
    if kind=="hoe": k.prism([(-.09,0),(.09,0),(.07,.17),(-.07,.17)],.014,(0,-.05,1.38),rx=60,slot="Iron")
    if kind=="scythe": k.tube([(0,0,1.40),(.2,0,1.50),(.42,0,1.47),(.62,0,1.34)],lambda t:.028*(1-.85*t),5,"Iron")
    k.pop()
def coinpile(k,at,n=12,r=.3,slot="Bronze"):
    for _ in range(n): a=k.u(0,6.3); q=r*math.sqrt(k.r.random()); k.lathe([(.022,0),(.024,.003),(.022,.006)],9,(at[0]+q*math.cos(a),at[1]+q*math.sin(a),at[2]+k.u(0,.012)),rx=k.u(-14,14),slot=slot if k.r.random()<.8 else "Gild",moss=.2)
def shard(k,at,s=.12,slot="Terra"): k.block(s*k.u(.7,1.4),s*k.u(.5,1),s*.14,at,rz=k.u(0,360),rx=k.u(-25,25),ry=k.u(-20,20),slot=slot,chips=2,bite=0,bev=.004,step=9)
def rubble(k,n,area,z=0,s=(.06,.22),slot="Stone"):
    x0,y0,x1,y1=area
    for _ in range(n): q=k.u(*s); k.block(q*k.u(.8,1.6),q*k.u(.7,1.2),q*k.u(.5,.9),(k.u(x0,x1),k.u(y0,y1),z-q*.12),rz=k.u(0,360),rx=k.u(-16,16),ry=k.u(-16,16),slot=slot,chips=2,bite=0,bev=.012,step=9)
SCANS={}
def scan(k,name,at,H,rz=0,slot="Stone",faces=14000,crop=(),pre=None,vox=.0055,**a):
    """an old museum scan (Three D Scans, no copyright restrictions), cut down and roughed over until it looks hewn by our masons. crop: planes in the scan's own upright unit space"""
    key=(name,faces,str(crop))
    if key not in SCANS:
        with bpy.data.libraries.load(ART+rf"\blend\scan_{name}.blend") as (s,t): t.objects=[o for o in s.objects if o==name]
        o=t.objects[0]; bpy.context.scene.collection.objects.link(o); o.data.transform(pre or R_(ry=180)); bm=bmesh.new(); bm.from_mesh(o.data)
        for co,no in crop: cut(bm,Vector(co),Vector(no))
        bm.to_mesh(o.data); bm.free(); m=o.modifiers.new("r","REMESH"); m.mode='VOXEL'; m.voxel_size=vox; m=o.modifiers.new("s","SMOOTH"); m.iterations=2; m.factor=.4; apply_mods(o); m=o.modifiers.new("d","DECIMATE"); m.ratio=min(1,faces/max(1,len(o.data.polygons)*2)); apply_mods(o)
        c=np.zeros(len(o.data.vertices)*3); o.data.vertices.foreach_get("co",c); c=c.reshape(-1,3); lo,hi=c.min(0),c.max(0); c=(c-np.array([(lo[0]+hi[0])/2,(lo[1]+hi[1])/2,lo[2]]))/(hi[2]-lo[2]); o.data.vertices.foreach_set("co",c.ravel()); me=o.data.copy(); SCANS[key]=me; print("scan",name,len(me.polygons),"size",np.ptp(c,0).round(2)); bpy.data.objects.remove(o)
    bm=bmesh.new(); bm.from_mesh(SCANS[key]); k.add(bm,slot,mat=X_(at,rz,s=H),**a)
