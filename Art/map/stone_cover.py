"""every named stone people hide behind. args after --: names, or i n for a share of the list"""
import sys; sys.path[:0]=[r"C:\BattleOfGods\Art\map"]; from stone_parts import *
P={q["name"]:q for q in json.load(open(r"C:\BattleOfGods\Art\map\blend\stone_plan.json"))}; MK={}; FT=r"C:\BattleOfGods\Content\UI\Fonts\ProtestStrike.ttf"
def piece(f): MK[f.__name__]=f; return f
def se(a,b,n,z,m=28,cx=0,cy=0,wob=0,k=None): # squarish ring
    r=[]
    for i in range(m): t=2*pi*i/m; c,s=math.cos(t),math.sin(t); q=1+(k.u(-wob,wob) if wob else 0); r.append((cx+a*q*math.copysign(abs(c)**(2/n),c),cy+b*q*math.copysign(abs(s)**(2/n),s),z))
    return r
def loft(k,rings,slot="Old",breaks=(),bev=0,mat=None,sub=0,**a):
    bm=bmesh.new(); L=[[bm.verts.new(p) for p in r] for r in rings]; n=len(L[0])
    for p,q in zip(L,L[1:]):
        for i in range(n): bm.faces.new((p[i],p[(i+1)%n],q[(i+1)%n],q[i]))
    bm.faces.new(L[0][::-1]); bm.faces.new(L[-1]); bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    for co,no in breaks: cut(bm,Vector(co),Vector(no).normalized())
    if bev: arris(bm,bev,40)
    k.add(bm,slot,mat=mat,**a)
def body(k,w,d,h,ft=.34,cap=.30,ruin=0,course=.45,lw=(.7,1.4),inset=.07,slot="Stone",kind="cornice",**a):
    foot(k,w,d,ft,slot=slot); k.ashlar(w-2*inset,d-2*inset,h-ft-cap,(0,0,ft),course=course,lw=lw,ruin=ruin,low=2.62-ft,slot=slot,**a)
    if cap: k.rloft(w,d,up(mould(0,cap,kind),h-cap),slot=slot,wear=7)
def voussoirs(k,cx,y,z,r,t,dep,n=11,slot="Stone",key=1.18,a0=0,a1=180,**a):
    """an arch in the x,z plane, its middle depth at y"""
    for i in range(n):
        u0,u1=[math.radians(a0+(a1-a0)*(i+f)/n) for f in(.03,.97)]; big=key if i==n//2 else 1; q=[]
        for yy in(y-dep/2,y+dep/2): q+=[(cx+rr*math.cos(u),yy-(.03 if big>1 and yy<y else 0),z+rr*math.sin(u)) for rr,u in((r,u0),(r+t*big,u0),(r+t*big,u1),(r,u1))]
        k.hexa([q[0],q[1],q[5],q[4],q[3],q[2],q[6],q[7]],slot,warp=.004,step=1.2,**a)
def letter(k,ch,s,at,rz=0,arrow=0):
    """a sunk panel with a gilded letter; at = middle"""
    k.push(X_(at,rz)); t=.10; w=s*1.18; h=s*1.28
    k.plain(w,.05,h,(0,-.02,-h/2),slot="Pale",moss=.2)
    for q in((w+2*t,t,(0,-.05,h/2)),(w+2*t,t,(0,-.05,-h/2-t))): k.plain(q[0],.12,q[1],q[2],slot="Stone",moss=.3)
    for x in(-1,1): k.plain(t,.12,h,(x*(w+t)/2,-.05,-h/2),slot="Stone",moss=.3)
    k.text(ch,s*1.55,(0,-.055,0),depth=.05,slot="Gild",font=FT,moss=.08); k.pop()
SH=[False]
def offering(k,at,kind=None):
    x,y,z=at; q=kind or k.r.choice(["bowl","coins","candle","amph"])
    if q=="bowl": jar(k,.16,at,"bowl",slot=k.r.choice(["Terra","Bronze"]),band=None,moss=.1); [fruit(k,(x+k.u(-.04,.04),y+k.u(-.04,.04),z+.13+.03*i),.045,k.r.choice(["Red","Ochre"])) for i in range(3)]
    elif q=="coins": coinpile(k,at,9,.10)
    elif q=="amph": jar(k,k.u(.28,.42),at,k.r.choice(["hydria","krater"]),rz=k.u(0,180))
    elif not SH[0]: lamp(k,at,k.u(-40,40),1.25,k.r.random()<.7)
    else:
        for i in range(k.r.randint(2,4)): candle(k,(x+k.u(-.12,.12),y+k.u(-.08,.08),z),k.u(.05,.17),k.u(.022,.034),k.r.random()<.75)
def shrine(k,w,d,h,at=(0,0),ft=.55,nd=.45,roof="tile",cols=True,rs="Pale"):
    """a little temple front to -y: blank behind, a shallow niche between two columns"""
    rise=w*.21; H=h-rise; foot(k,w,d,ft); y0=-d/2; aw=.42; b=.09
    k.ashlar(w-2*b,d-nd-b-.02,H-ft-.34,(0,(nd-b+.02)/2+.0,ft),course=.42)
    for s in(-1,1): k.ashlar(aw,nd,H-ft-.34,(s*(w/2-b-aw/2),y0+b+nd/2,ft),course=.42,lw=(.4,.6),core=False)
    if cols:
        cx=w/2-b-aw-.24
        for s in(-1,1): column(k,.16,H-ft-.34,(s*cx,y0+b+.22,ft),flute=12,drums=2,slot="Pale")
    k.rloft(w-.12,d-.12,[(0,H-.36),(0,H-.18),(.0,H-.17)],wear=2); [k.plain(.13,.05,.16,(-w/2+.3+i*(w-.6)/8,y0+.05,H-.35),bev=.005) for i in range(9)]
    k.rloft(w,d,up(mould(0,.20),H-.20),wear=5); k.push(X_((0,0,0),90)); gable(k,w,d,0,0) if 0 else None; k.pop()
    k.push(X_((0,0,H))); k.prism([(-w/2+.10,0),(w/2-.10,0),(0,rise-.06)],d-.30); 
    if roof=="tile": k.pop(); tiles(k,d-.02,w,H+.02,rise,rz=90,slot=rs)
    else: k.pop(); gable(k,w,d,H,rise)
    rosette(k,rise*.42,(0,-d/2+.13,H+rise*.40)); acroter(k,.42,(0,-d/2+.2,H+rise+.03)); return dict(z=ft,y=y0+b+nd*.45,H=H)
# ---------------------------------------------------------------- Palm
@piece
def HandWall(k,w,d):
    body(k,w,d,3.05,cap=.34); hand=[(-.42,0),(.42,0),(.50,.35),(.46,.80),(-.46,.80),(-.50,.35)]
    for s in(-1,1):
        k.push(X_((0,s*(d/2-.06),.52),0 if s<0 else 180)); k.plain(2.3,.05,2.1,(0,.0,0),slot="Pale",moss=.3); 
        k.push(X_((0,-.07,.22),s=1.02)); k.prism(hand,.13,slot="Stone",bev=.05)
        for x,l,q in((-.36,.62,7),(-.12,.78,2),(.12,.74,-2),(.35,.56,-8)): k.block(.205,.13,l,(x,0,.80),ry=-q,bev=.06,chips=0,bite=0); 
        k.block(.21,.13,.62,(.45,0,.32),ry=42,bev=.06,chips=0,bite=0); k.lathe([(.16,0),(.15,.02),(.09,.02),(.08,.035),(.004,.035)],24,(0,-.065,.42),rx=90,slot="Gild",moss=.3); k.pop()
        for x in(-1.9,1.9): k.push(X_((x,0,.30))); rosette(k,.42,(0,-.0,1.15)); garland(k,1.05,.30,(0,-.02,.62)); k.pop()
        k.pop()
    for i in range(7): offering(k,(k.u(-2.8,2.8),-d/2+.13,3.05-0) if 0 else (k.u(-2.6,2.6),k.u(-.6,.6),3.05),"candle" if i%2 else "coins")
@piece
def Naiskos(k,w,d):
    k.push(X_(rz=90)); q=shrine(k,d,w,3.75); z,y=q["z"],q["y"]; k.block(.8,.30,.5,(0,y+.02,z)); jar(k,.42,(0,y,z+.5),"krater",slot="Bronze",band=None)
    for x in(-.62,.62): offering(k,(x,y,z),"candle")
    offering(k,(.33,y-.1,z),"bowl"); inscription(k,["ΧΕΙΡ ΑΡΙΣΤΕΡΑ"],.17,(0,-w/2+.015,q["H"]-.52+.0)); k.pop()
@piece
def Lion(k,w,d):
    body(k,w,d,2.15,cap=.32,lw=(.9,1.7)); k.push(X_(rz=90)); garland(k,2.2,.35,(-1.1,-w/2+.06,1.45)); garland(k,2.2,.35,(1.1,-w/2+.06,1.45)); inscription(k,["ΦΥΛΑΞ"],.42,(0,-w/2+.05,.72)); k.pop()
    k.push(X_(rz=-90)); inscription(k,["ΦΥΛΑΞ"],.42,(0,-w/2+.05,1.1)); k.pop(); scan(k,"lion",(0,-.35,2.12),4.1,rz=0,faces=26000,moss=.55)
@piece
def WineJars(k,w,d):
    body(k,w,d,1.55,cap=.22,slot="Stone")
    for i in range(3):
        for j in(-1,1): h=k.u(1.62,1.85); jar(k,h,(j*.61,-1.32+i*1.32,1.55-.42),"pithos",rz=k.u(0,90),slot="Pale",band="PaintRed",seg=26); 
        
    k.lathe([(.36,0),(.38,.03),(.36,.06)],16,(.61,0,2.93),slot="Wood",rz=8); k.block(.12,.1,.08,(.61,0,2.98),slot="Wood2"); k.lathe([(.36,0),(.38,.03),(.36,.06)],16,(-.61,-1.32,2.87),slot="Wood",rx=4); shard(k,(-.9,.6,1.57),.3,"Pale"); shard(k,(.05,.7,1.57),.22,"Pale"); k.tube([(.2,-1.95,1.6),(.25,-2.0,1.2),(.2,-2.01,.8)],.018,6,"Rope")
@piece
def Beehives(k,w,d):
    foot(k,w,d,.30); n=3; pw=.26; t=.17; zs=[.30,1.42,2.50]; cw=(w-.12-pw)/n; k.ashlar(w-.12,d-1.24,2.2,(0,0,.3),course=.44)
    for s in(-1,1):
        yc=s*(d/2-.33)
        for lv in(0,1):
            z=zs[lv]+(t if lv else 0); h=zs[lv+1]-z
            for i in range(n+1): k.ashlar(pw,.60,h,(-w/2+.06+pw/2+i*cw,yc,z),course=.37,lw=(.3,.5),core=False)
            if lv==0: k.ashlar(w-.06,.64,t,(0,yc,zs[1]),course=t,lw=(1.2,1.4),core=False)
            for i in range(n):
                if k.r.random()<.12: shard(k,(-w/2+.2+(i+.5)*cw,yc,z),.2,"Straw"); continue
                skep(k,k.u(.36,.41),k.u(.68,.82),(-w/2+.06+pw/2+(i+.5)*cw+k.u(-.04,.04),yc+.02*s,z),rz=(0 if s<0 else 180)+k.u(-14,14),moss=.25)
    k.ashlar(w,d,.26,(0,0,2.5),course=.26,lw=(1.1,1.7),core=False); k.ashlar(w-.3,d-.3,.12,(0,0,2.76),course=.12,lw=(.9,1.3),core=False)
# ---------------------------------------------------------------- Wrist, Orchard, Meadow
def pier(k,w,d,h,ch,sides,top="ball"):
    body(k,w,d,h,ft=.5,cap=.42,lw=(.9,1.6),course=.55); k.rloft(w-.5,d-.5,[(0,h),(0,h+.22),(-.12,h+.30),(-.35,h+.42)],wear=3)
    for rz in sides:
        dist=(d/2 if rz in(0,180) else w/2)-.07; k.push(X_(rz=rz)); letter(k,ch,1.25,(0,-dist-.0,h*.53)); k.pop()
    if top=="ball": k.lathe([(.30,0),(.34,.06),(.22,.14),(.20,.22)]+[(.52*math.sin(a),.72-.52*math.cos(a)) for a in np.linspace(.42,3.1,12)],28,(0,0,h+.40),breaks=[((.38,.1,1.0),(1,.3,.7))])
@piece
def PillarA(k,w,d): pier(k,w,d,3.3,"A",(0,90,180,270)); [offering(k,(k.u(-.8,.8),s*k.u(1.4,1.6),3.3),"candle") for s in(-1,1)]
@piece
def PillarE(k,w,d): pier(k,w,d,3.2,"A",(0,90,180,270),"none"); jar(k,1.35,(0,0,3.55),"krater",slot="Stone",band=None,seg=28); k.lathe([(.4,0),(.2,.10),(.01,.13)],14,(0,0,4.8),slot="Soil")
@piece
def PillarB(k,w,d): pier(k,w,d,3.3,"B",(0,90,180,270)); garland(k,1.3,.25,(0,-w/2+.02,3.02))
@piece
def Dovecote(k,w,d):
    foot(k,w,d,.4); k.ashlar(w-.16,d-.16,2.75,(0,0,.4),course=.36,lw=(.5,1.0)); H=3.15; k.rloft(w,d,up(mould(0,.22),H),wear=5); tiles(k,w-.02,d-.02,H+.24,1.0,slot='Bronze')
    for x in(-1,1): k.prism([(-d/2+.12,0),(d/2-.12,0),(0,.92)],.22,(x*(w/2-.2),0,H+.22),rz=90)
    for rz,W,D in((0,w,d),(90,d,w),(180,w,d),(270,d,w)):
        k.push(X_(rz=rz)); y=-D/2+.075
        for j in range(3):
            z=1.55+j*.50; k.plain(W-.55,.10,.07,(0,y+.02,z-.10),slot="Pale"); 
            for i in range(5):
                x=(i-2)*.50+(.12 if j%2 else -.12)*0; k.plain(.24,.04,.25,(x,y,z),slot="Dark",moss=0,bev=.0); [k.plain(.06,.09,.27,(x+s*.15,y,z-.03),slot="Stone") for s in(-1,1)]; k.plain(.38,.10,.07,(x,y,z+.25))
                if k.r.random()<.30: dove(k,(x+k.u(-.1,.1),y-.05+.03,z-.03),k.u(-60,60))
        k.pop()
    k.push(X_(rz=180)); k.pop(); dove(k,(.4,.1,H+1.36),30); dove(k,(-.5,-.05,H+1.36),200)
def dove(k,at,rz=0,s=1.):
    k.push(X_(at,rz,s=s)); k.lathe([(.004,-.13),(.035,-.09),(.062,-.02),(.066,.05),(.045,.11),(.036,.14)],10,(0,0,.085),rx=62,slot="Pale",moss=0,var=.9); k.lathe([(.01,0),(.034,.02),(.040,.05),(.03,.08),(.004,.09)],10,(0,-.105,.14),slot="Pale",moss=0,var=.9); k.block(.014,.03,.012,(0,-.155,.172),slot="Ochre",chips=0,bev=.003); k.plain(.055,.16,.012,(0,.17,.03),rx=14,slot="Stone",moss=0); [k.plain(.012,.17,.07,(s*.062,.02,.065),rx=20,slot="Stone",moss=0,bev=.004) for s in(-1,1)]; k.pop()
@piece
def Colonnade(k,w,d):
    foot(k,w,d,.42); k.ashlar(w-.08,d-.08,.60,(0,0,.42),course=.60,lw=(1.1,1.9)); k.rloft(w,d,up(mould(0,.16),1.0),wear=6); z=1.16; top=4.35; n=8; cut_=5.2
    k.ashlar(w-.3,1.75,top-z,(0,0,z),course=.55,lw=(.9,1.6),ruin=1.0,low=2.2)
    for s in(-1,1):
        for i in range(n):
            x=-w/2+.75+i*(w-1.5)/(n-1); t=(x/w+.5); full=x<cut_-w/2+7.5; column(k,.40,(top-z) if full else k.u(1.75,2.6),(x,s*.80,z),flute=16,drums=3,top=full,brk=0 if full else .5,ent=.10,slot="Pale")
        for i in range(n-1):
            x=-w/2+.75+(i+.5)*(w-1.5)/(n-1); k.push(X_((x,s*.885,z),0 if s<0 else 180))
            if i%2==0: k.lathe([(.55,0),(.56,.05),(.50,.10),(.42,.12),(.20,.17),(.12,.24),(.02,.27)],32,(0,-.02,.95),rx=90,slot="Bronze"); rosette(k,.24,(0,-.23,.95),slot="Bronze")
            else: garland(k,1.25,.34,(0,-.03,1.25))
            k.pop()
    L=cut_+7.6-w/2+w/2; x0=-w/2; x1=x0+12.6
    k.push(X_(((x0+x1)/2,0,0))); W=x1-x0; k.ashlar(W,2.2,.36,(0,0,top),course=.36,lw=(2.1,2.7),core=False); k.ashlar(W-.05,2.0,.42,(0,0,top+.36),course=.42,lw=(1.5,2.2),core=False)
    for s in(-1,1):
        k.push(X_((0,s*1.0,top+.36),0 if s<0 else 180)); m=17
        for i in range(m): x=-W/2+.35+i*(W-.7)/(m-1); [k.plain(.085,.08,.40,(x+q*.125,-.03,0),bev=.02,step=9) for q in(-1,0,1)]; k.plain(.42,.10,.05,(x,-.03,.37),bev=.006,step=9)
        k.pop()
    k.ashlar(W,2.45,.24,(0,0,top+.78),course=.24,lw=(1.6,2.4),core=False); k.pop()
    inscription(k,["ΣΙΓΑ  ΚΟΙΜΑΤΑΙ"],.36,(-2.4,-1.115,top+.18)); inscription(k,["ΣΙΓΑ  ΚΟΙΜΑΤΑΙ"],.36,(-2.4,1.115,top+.18),180); rubble(k,16,(4.8,-.7,8.4,.7),3.3,(.12,.4)) if 0 else None
    k.block(1.5,1.3,.55,(6.6,.0,z+2.2),rz=8,rx=2); [offering(k,(k.u(-8,8),s*1.17,1.16),None) for s in(-1,1) for _ in range(5)]
@piece
def TempleCorner(k,w,d):
    k.push(X_(rz=90)); w,d=d,w; foot(k,w,d,.36); foot(k,w-.14,d-.14,.34,(0,0,.36)); k.ashlar(w-.3,d-.3,.95,(0,0,.70),course=.95,lw=(1.3,1.9)); k.ashlar(w-.4,d-.4,3.4,(0,0,1.65),course=.48,lw=(.8,1.5),ruin=2.6,low=1.1)
    for s in(-1,1): meander(k,w-.8,.26,(0,s*(d/2-.15),1.24),0 if s<0 else 180,slot="Pale")
    k.pop()
@piece
def Aqueduct(k,w,d):
    k.push(X_(rz=90)); w,d=d,w; foot(k,w,d,.36); pw=.95; r=(w-.2-3*pw)/4; H=3.9; hs=1.55; b=.10
    k.ashlar(w-.6,d-.86,H-.7,(0,0,.36),course=.5)
    for s in(-1,1):
        y=s*(d/2-b-.20)
        for i in range(3): x=(i-1)*(pw+2*r); k.ashlar(pw,.42,hs-.36,(x,y,.36),course=.42,lw=(.6,1.0),core=False); k.rloft(pw+.02,.46,[(0,hs),(.04,hs+.04),(.04,hs+.12),(0,hs+.13)],(x,y,0),wear=2)
        for i in(-1,1):
            cx=i*(pw+2*r)/2; voussoirs(k,cx,y,hs+.13,r-.03,.36,.44,11)
            for j in range(9):
                for q in(0,1):
                    a=j; x=cx-(r+.42)+ (j+.5)*(2*r+.84)/9; zt=hs+.13+math.sqrt(max(0,(r+.33)**2-(x-cx)**2)); z1=3.18
                    if q==0 and z1-zt>.06: k.block((2*r+.84)/9-.01,.38,z1-zt,(x,y+.01*s,zt))
        k.ashlar(w-.2,.42,.24,(0,y,3.18),course=.24,lw=(1.,1.8),core=False)
        k.push(X_((0,y,0),0 if s<0 else 180)); [k.lathe([(.16,0),(.18,.06),(.1,.08)],14,(q*(pw+2*r),-.22,2.55),rx=90) for q in(-1,0,1)]; k.pop()
    k.rloft(w,d,up(mould(0,.22),3.42),wear=6)
    for s in(-1,1): k.ashlar(w-.1,.34,.46,(0,s*(d/2-.24),3.64),course=.46,lw=(1.,1.7),core=False)
    k.plain(w-.12,d-.8,.10,(0,0,3.88),slot="Water",moss=0); k.ashlar(.3,d-.7,.46,(-w/2+.22,0,3.64),course=.46,core=False); k.block(.55,.62,.14,(w/2-.22,0,3.70),slot="Bronze"); k.pop()
def thatch(k,L,w,z,rise):
    """bundled straw, laid in shaggy courses"""
    k.push(X_((0,0,z),90)); h=w/2+.02; S=math.hypot(h,rise); an=math.degrees(math.atan2(rise,h))
    for s in(0,180):
        k.push(X_((0,0,0),s)@X_((0,-h,0),rx=an)); k.plain(L-.1,S,.12,(0,S/2,-.06),slot="Straw")
        for j in range(5):
            n=int(L/.24)
            for i in range(n): k.block(L/n*1.12,S/5*1.45,.10,(-L/2+(i+.5)*L/n+k.u(-.02,.02),(j+.62)*S/5+k.u(-.03,.03),.04+.01*(j%2)),rx=-5+k.u(-1,1),rz=k.u(-3,3),slot="Straw",chips=2,bite=0,bev=.03,moss=.45,step=9)
        k.pop()
    m=int(L/.4); [k.block(L/m*1.05,.55,.16,(-L/2+(i+.5)*L/m,0,rise-.03),rz=k.u(-4,4),slot="Straw",chips=2,bev=.05,moss=.6) for i in range(m)]; [k.tube([(-L/2+.1,y,rise+.02),(0,y,rise+.05),(L/2-.1,y,rise+.02)],.025,6,"Wood") for y in(-.24,.24)]; k.pop()
@piece
def Hut(k,w,d):
    foot(k,w,d,.3); k.ashlar(w-.16,d-.16,2.25,(0,0,.3),course=.30,lw=(.35,.85),rough=.03,gap=.02,slot="Old"); H=2.55; k.ashlar(w,d,.16,(0,0,H),course=.16,lw=(.9,1.4),core=False); thatch(k,d,w,H+.14,1.35)
    for s in(-1,1): k.prism([(-w/2+.15,0),(w/2-.15,0),(0,1.02)],.26,(0,s*(d/2-.22),H+.14),slot="Old"); [k.block(.13,.5,.13,(x,s*(d/2-.1),H+.16),slot="Wood") for x in(-1.2,0,1.2)]
    k.push(X_((-w/2+.05,.5,0),-90)); k.plain(1.02,.05,2.02,(0,0,.05),slot="Dark",bev=0); [k.block(.19,.07,1.92,(-.39+i*.195,-.035,.08),slot="Wood",chips=1,bite=0) for i in range(5)]; [k.plain(.98,.03,.09,(0,-.08,z),slot="Iron") for z in(.45,1.55)]; k.lathe([(.05,0),(.05,.02)],10,(.32,-.08,1.0),rx=90,slot="Iron"); k.tube([(.32+.06*math.cos(a),-.11,.95+.06*math.sin(a)) for a in np.linspace(0,2*pi,9)],.010,5,"Iron")
    [k.ashlar(.24,.14,2.05,(s*.63,-.02,.0),course=.4,lw=(.2,.3),core=False,slot="Pale") for s in(-1,1)]; k.block(1.65,.18,.30,(0,-.02,2.06),slot="Pale"); k.block(1.2,.10,.14,(0,-.03,.0),slot="Pale"); k.pop()
    k.push(X_((-w/2+.06,-1.35,1.25),-90)); window(k); k.pop()
    k.push(X_((.55,-d/2+.06,1.25),0)); window(k); k.pop(); tool(k,"rake",(-.55,-d/2-.06+.0,.0),0,3); tool(k,"spade",(-.85,-d/2-.06,.0),0,3); tool(k,"scythe",(-1.2,-d/2-.05,.0),0,2); ladder(k,2.6,(.0,d/2+.06,0),180,2); jar(k,.42,(-.0,-d/2+.0+.16,2.72) if 0 else (.55,-d/2+.0,1.12),"pot",slot="Pale",band=None,soil=True)
def window(k): k.plain(.52,.04,.62,(0,0,0),slot="Dark",bev=0); k.block(.82,.14,.13,(0,-.02,.62),slot="Pale"); k.block(.86,.18,.10,(0,-.03,-.10),slot="Pale"); [k.block(.06,.05,.62,(x,-.03,0),slot="Wood") for x in(-.1,.1)]; [(k.push(X_((s*.27,-.03,0),s*-14)),[k.block(.13,.035,.62,(s*(.07+i*.135),0,0),slot="Blue",chips=1,bite=0) for i in range(2)],k.plain(.28,.03,.06,(s*.14,-.03,.12),slot="Blue"),k.plain(.28,.03,.06,(s*.14,-.03,.44),slot="Blue"),k.pop()) for s in(-1,1)]
# ---------------------------------------------------------------- Basin
@piece
def HighAltar(k,w,d):
    foot(k,w,d,.38,bev=.04); foot(k,w-.12,d-.12,.30,(0,0,.38)); k.rloft(w-.2,d-.2,up(mould(0,.26,"base"),.68)); k.ashlar(w-.46,d-.46,1.35,(0,0,.94),course=1.35,lw=(1.2,1.8)); k.rloft(w,d,up(mould(0,.38),2.27),wear=8)
    for rz,L,D in((0,w,d),(180,w,d),(90,d,w),(270,d,w)):
        k.push(X_((0,0,0),rz)); y=-D/2+.24; m=2 if L>4 else 1; u=(L-.7)/m; [garland(k,u*.92,.42,(-(m-1)*u/2+i*u,y,2.0),r=.10,slot="Pale") for i in range(m)]; [rosette(k,.24,(-(m-1)*u/2+i*u,y,1.72),slot="Bronze") for i in range(m)]; dentils(k,L-.3,(0,-D/2+.16,2.21-.02),s=.10); k.pop()
    for s in(-1,1): k.push(X_((s*(w/2-.42),0,2.65))); [volute(k,.36,(0,q*(d/2-.35)*0,.34),rz=0 if q<0 else 180,dep=d-.3,slot="Stone") for q in(-1,1)]; k.pop()
    k.plain(w-1.8,d-.7,.10,(0,0,2.64),slot="Stone"); k.lathe([(.9,0),(1.0,.05),(.95,.10),(.80,.06),(.004,.05)],28,(0,0,2.72),slot="Bronze"); [k.block(k.u(.3,.6),.09,.09,(k.u(-.35,.35),k.u(-.35,.35),2.80+i*.05),rz=k.u(0,180),slot="Dark" if i%2 else "Wood",moss=0) for i in range(8)]
@piece
def LycianTomb(k,w,d):
    foot(k,w,d,.42,bev=.04); foot(k,w-.10,d-.10,.38,(0,0,.42)); k.rloft(w-.16,d-.16,[(0,.80),(0,.92),(-.12,.98)]); 
    k.plain(w-.5,d-.46,1.15,(0,0,.98),bev=.03); 
    for s in(-1,1):
        for i in range(4): x=-w/2+.35+i*(w-.7)/3; k.block(.20,.16,1.15,(x,s*(d/2-.20),.98)); 
        for z in(1.0,1.52,1.96): k.block(w-.35,.10,.13,(0,s*(d/2-.20),z))
        [k.block(.16,.34,.16,(x,s*(d/2-.20),2.10)) for x in np.linspace(-w/2+.35,w/2-.35,7)]
    for s in(-1,1): k.push(X_((s*(w/2-.22),0,.98),90*s)); [k.block(.16,.14,1.15,(x,0,0)) for x in(-.85,0,.85)]; k.plain(.72,.06,.9,(-.42,-.0,.1),slot="Dark",bev=0); k.block(.70,.10,.88,(.42,-.02,.12)); k.pop()
    pr=[(-d/2+.02,2.26),(-d/2+.02,2.46)]+[(-(d/2-.10)*math.cos(t)**.8,2.46+1.55*math.sin(t)**1.15) for t in np.linspace(.12,pi/2-.02,9)]; pr=pr+[(-x,z) for x,z in pr[::-1][1:]] if 0 else pr+[(-x,z) for x,z in pr[::-1]]
    k.prism(pr,w-.12,(0,0,0),rz=90,bev=.03); k.block(w-.02,.20,.26,(0,0,3.92),bev=.04)
    for s in(-1,1): [k.lathe([(.20,0),(.21,.10),(.15,.16),(.06,.14)],16,(x,s*.94,2.86),rx=s*62,slot="Stone") for x in(-1.25,1.25)]
    inscription(k,["ΟΝΕΙΡΟΣ"],.30,(0,-d/2-.0+.085,.62)); offering(k,(-1.6,-d/2+.1,.98)); offering(k,(1.4,-d/2+.1,.98),"candle")
@piece
def FallenCapital(k,w,d):
    a=w/2-.03; pr=[]
    for q in range(4):
        for t in np.linspace(-1,1,9)[:-1]: x=a*t; y=-(a-.26*(1-t*t)); r=q*pi/2; pr.append((x*math.cos(r)-y*math.sin(r),x*math.sin(r)+y*math.cos(r)))
    L=[(1.0,0),(1.0,.22),(.965,.26),(.93,.34),(.95,.44),(.92,.50)]; loft(k,[[(x*s,y*s,z) for x,y in pr] for s,z in L],"Pale",bev=.02,breaks=[((1.45,-1.45,.3),(1,-.8,.35))])
    k.lathe([(1.62,.45),(1.58,.62),(1.46,.95),(1.36,1.5),(1.32,2.2),(1.34,2.42),(1.42,2.48),(1.42,2.62),(1.32,2.68),(1.30,2.78)],40,slot="Pale",breaks=[((.75,-.7,2.62),(.6,-.5,.9))])
    for H,W,n,r,ph in((1.05,1.06,8,1.36,0),(1.62,1.12,8,1.38,.5)):
        for i in range(n):
            if (i,n) in((3,8),) and ph==0: continue
            an=360*(i+ph)/n; o=acanthus(f"l{i}",H*.96,W,curl=.17,seed=i,sides=4,res=(4,11)); bm=bmesh.new(); bm.from_mesh(o.data); bpy.data.objects.remove(o); k.add(bm,"Pale",mat=X_((0,0,2.50),an-90)@X_((0,r-.02,0),rx=180,rz=0)@X_(s=(1,-1,1)))
    for q in range(4): k.push(X_((0,0,0),45+90*q)); volute(k,.34,(1.62,0,.86),rz=0,dep=.26,slot="Pale"); volute(k,.34,(1.62,0,.86),rz=180,dep=.26,slot="Pale"); k.pop()
    foot(k,w-.2,d-.2,.12)
@piece
def BrokenColumn(k,w,d):
    body(k,w,d,1.45,cap=.26,ft=.34,lw=(.9,1.6)); k.push(X_((-.58,0,1.45))); k.lathe([(1.12,0),(1.17,.08),(1.12,.17),(1.02,.20),(1.06,.28),(1.02,.34)],40,slot="Pale"); k.push(X_((0,0,.34),rz=5)); column(k,.96,3.3,flute=20,drums=3,top=False,brk=1.1,slot="Pale"); k.pop(); k.pop()
    k.block(.92,2.0,1.22,(1.18,.05,1.45),rz=2,big=1.6,chips=3,bite=2); k.block(.7,1.1,.5,(1.2,-.2,2.67),rz=-7); offering(k,(.62,-.95,1.45),"candle")
@piece
def Sundial(k,w,d):
    foot(k,w,d,.40,bev=.04); foot(k,w-.16,d-.16,.36,(0,0,.40)); k.ashlar(w-.36,d-.36,1.05,(0,0,.76),course=1.05,lw=(1.3,2.0)); k.rloft(w-.1,d-.1,up(mould(0,.30),1.81),wear=8)
    for s in(-1,1): meander(k,w-1.0,.34,(0,s*(d/2-.19),1.18),0 if s<0 else 180,slot="Pale")
    k.push(X_((0,.25,2.05))); k.prism([(-1.35,0),(1.35,0),(.55,1.5),(-.55,1.5)],.8,(0,.35,0),bev=.03); k.push(X_((0,0,1.42),rx=38)); k.lathe([(1.70,-.16),(1.78,-.10),(1.78,.10),(1.70,.15),(1.46,.15),(1.44,.11),(.004,.11)],56,slot="Pale")
    for i in range(24): t=2*pi*i/24; L=.26 if i%6==0 else .15; k.plain(.045 if i%6==0 else .028,L,.02,((1.30-L/2)*math.cos(t),(1.30-L/2)*math.sin(t),.108),rz=math.degrees(t)-90,slot="Bronze",bev=.004)
    for i,c in enumerate("ΑΒΓΔΕΖΗΘΙΚ"): t=math.radians(200+i*140/9); k.text(c,.23,(1.60*math.cos(t),1.60*math.sin(t),.156),rz=math.degrees(t)+90,rx=0,depth=.012,slot="Red",moss=.1)
    k.lathe([(.12,.1),(.10,.16),(.05,.18)],14,slot="Bronze"); k.tube([(0,0,.10),(0,0,1.15)],lambda t:.05*(1-.6*t),8,"Bronze"); k.lathe([(.004,0),(.09,.08),(.004,.17)],10,(0,0,1.12),slot="Gild"); k.pop(); k.pop()
    offering(k,(-2.0,-1.3,2.11),"bowl"); offering(k,(1.9,-1.35,2.11),"candle")
# ---------------------------------------------------------------- Jaw
def tooth(k,w,d,h,at=(0,0,0),rz=0,flat=False,crack=True,slot="Tooth"):
    a,b=w/2,d/2; Z=[(.86,-.3),(.90,.02),(.96,.12),(1.0,.35),(1.0,.62),(.95,.80),(.86,.90)]; k.push(X_(at,rz)); R=[se(a*q,b*q,3.6,z*h,40) for q,z in Z]
    m=40; top=[]
    for q,dz in((.72,.95),(.45,.90),(.2,.86),(.02,.85)):
        ring=[]
        for i in range(m): t=2*pi*i/m; cusp=(.075*max(0,math.cos(2*(t-pi/4))) if q>.3 else 0)*(1 if not flat else .15); ring.append((*se(a*q,b*q,3.0,0,m)[i][:2],h*((dz if not flat else .97)+cusp)))
        top.append(ring)
    br=[((a*.5,-b*.5,h*.94),(.6,-.5,1))] if crack else []; loft(k,R+top,slot,breaks=br); k.pop()
@piece
def ToothFront(k,w,d): tooth(k,w-.04,d-.04,3.25); k.ashlar(w-.1,d-.1,.22,(0,0,-.05),course=.2,slot="Old",core=False)
@piece
def ToothBack(k,w,d): tooth(k,w-.04,d-.04,2.95); 
@piece
def ToothRow(k,w,d): [tooth(k,w-.05,d/4+.03,1.2,(0,-d/2+(i+.5)*d/4,0),flat=True,crack=False) for i in range(4)]; k.plain(w-.35,d-.3,.06,(0,0,1.13),slot="Tooth")
# ---------------------------------------------------------------- Lych, Burrow
@piece
def BlockStack(k,w,d):
    [k.block(.24,d-.1,.20,(x,0,0),slot="Wood",bite=0) for x in(-1.2,0,1.2)]; z=.20
    for i,h in enumerate((.92,.86,.80)):
        sp=[(-1,0),(1,0)] if i%2==0 else [(0,-1),(0,1)]
        for sx,sy in sp: k.block(w/2-.03 if sx else w-.06+k.u(-.1,0),d-.05 if sx else d/2-.03,h,(sx*w/4+k.u(-.02,.02),sy*d/4+k.u(-.02,.02),z),rz=k.u(-.6,.6),chips=3,bite=3,bev=.028,big=1.5)
        z+=h
        if i<2: [k.block(.14,d-.3,.09,(x,0,z),slot="Wood",chips=1,bite=0) for x in(-1.05,0,1.05)]; z+=.09
    k.block(1.3,1.9,.42,(-.5,.4,z),rz=7,chips=3)
    for y in(-.8,.7): k.tube([(-w/2-.02,y,.22),(-w/2-.03,y,z-.1),(-w/2+.1,y+.03,z+.03),(w/2-.1,y,z+.03),(w/2+.03,y,z-.1),(w/2+.02,y,.22)],.030,7,"Rope")
    k.tube([(.7,-.7,z),(.7,-.7,z+.32),(.80,-.7,z+.42),(.9,-.7,z+.32),(.9,-.7,z)],.03,7,"Iron"); inscription(k,["ΤΕΚΤΩΝ"],.26,(.75,-d/2-.0+.02,.65)); inscription(k,["Κ Δ"],.32,(-.8,-d/2+.02,.65))
@piece
def Lararium(k,w,d):
    k.push(X_(rz=-90)); w,d=d,w; q=shrine(k,w,d,3.6,cols=False,nd=.42,rs='Old'); z,y=q["z"],q["y"]; voussoirs(k,0,-d/2+.12,1.85,.62,.24,.16,9,slot="Pale"); [k.block(.24,.14,1.3,(s*.74,-d/2+.13,z),slot="Pale") for s in(-1,1)]; k.block(1.5,.40,.42,(0,y,z)); jar(k,.55,(0,y,z+.42),"hydria"); offering(k,(.42,y-.05,z+.42),"candle"); offering(k,(-.42,y-.05,z+.42),"candle"); offering(k,(-1.05,y,z),"bowl"); offering(k,(1.05,y,z),"amph"); garland(k,1.9,.3,(0,-d/2+.04,2.72)); k.pop()
@piece
def Kiln(k,w,d):
    k.push(X_(rz=90)); w,d=d,w; foot(k,w,d,.3); k.ashlar(w-.1,d-.1,.95,(0,0,.3),course=.32,lw=(.5,.9),slot="Old"); k.ashlar(w,d,.16,(0,0,1.25),course=.16,lw=(.8,1.3),core=False)
    k.ashlar(w-.36,d-.36,.95,(0,0,1.41),course=.135,lw=(.26,.34),slot="Soot",gap=.014,bev=.008,rough=.012); n=9; pr=[(-(d/2-.2)*math.cos(t),2.36+.62*math.sin(t)) for t in np.linspace(0,pi,13)]; k.prism(pr,w-.5,rz=90,slot="Soot",bev=.02)
    for i in range(7): voussoirs(k,0,0,2.34,1.30,.10,.12,17,slot="Soot") if i==9 else None
    for x in np.linspace(-w/2+.4,w/2-.4,6): k.push(X_((x,0,2.36),90,s=(1,1,.50))); voussoirs(k,0,0,0,1.27,.09,.16,19,slot="Soot",key=1,chips=0,bite=0); k.pop()
    k.lathe([(.26,0),(.24,.5),(.30,.52),(.30,.60),(.2,.6)],16,(.9,0,2.9),slot="Soot"); k.lathe([(.2,0),(.2,.02)],12,(.9,0,3.5),slot="Dark")
    for s in(-1,1):
        k.push(X_((0,s*(d/2-.06),0),0 if s<0 else 180)); [ (k.lathe([(.36,0),(.36,.06)],24,(x,0,.62),rx=90,slot="Dark",moss=0),k.plain(.72,.05,.60,(x,.0,.05),slot="Dark",moss=0,bev=0),voussoirs(k,x,.0,.62,.36,.18,.16,9,slot="Soot")) for x in(-1.0,1.0)]; [k.block(.5,.08,.08,(-1+k.u(-.15,.15),-.02,.06+i*.09),rz=k.u(-20,20),slot="Wood",moss=0) for i in range(3)]; k.pop()
    for i in range(6): jar(k,k.u(.3,.5),(-1.6+i*.62,-d/2+.16*0+.12,1.41),k.r.choice(["hydria","pot","krater"]),rz=k.u(0,90),slot="TerraDark",band="Ochre")
    k.pop()
# ---------------------------------------------------------------- Elbow
@piece
def Fountain(k,w,d):
    foot(k,w,d,.34); H=2.85; nd=.62
    k.ashlar(w-.14,d-nd-.1,H-.34-.26,(0,-nd/2+.0,.34),course=.44,lw=(.8,1.4))
    for s in(-1,1): k.ashlar(.42,nd+.05,H-.6,(s*(w/2-.28),d/2-nd/2-.06,.34),course=.44,lw=(.4,.5),core=False)
    k.push(X_((0,d/2-nd,0),180)); y=-.02
    for i in range(9):
        for j in range(8):
            if k.r.random()>.05: k.plain(.205,.04,.205,(-.92+i*.23-.0,y,.98+j*.215),slot="Jade" if (i+j)%5 else "Pale",bev=.012,warp=.003,step=9,moss=.6)
    for x in(-.52,.52): k.push(X_((x,-.02,1.75))); bronze_face(k); k.pop(); k.tube([(x,-.30,1.70),(x,-.38,1.62),(x,-.42,1.3),(x,-.42,.92)],lambda t:.035+.025*t,9,"Water",moss=0)
    k.block(w-.95,.16,.72,(0,-nd+.10,.32),slot="Pale",bev=.04,bite=2); k.plain(w-.96,nd-.1,.05,(0,-nd/2+.06,.86),slot="Water",moss=0,step=.3); k.block(w-.9,.26,.10,(0,-nd+.10,1.0),slot="Pale",bev=.03); k.pop()
    k.push(X_((0,0,0),180)); voussoirs(k,0,-d/2+.24,1.72,1.02,.24,.34,11,slot="Pale"); k.pop()
    for s in(-1,1): k.block(w/2-.55,.3,.42,(s*(w/4+.32),d/2-.24,2.18))
    k.rloft(w,d,up(mould(0,.26),H-.26),wear=6); k.push(X_((0,-.1,H-.02))); k.block(1.7,1.15,.86,(0,-.62,0),chips=3,bite=3,big=1.6,slot="Pale"); scan(k,"oceanus",(0,-.05,0),2.0,rz=180,faces=26000,pre=OCE,moss=.6,slot="Pale"); k.pop()
    for rz in(90,270): k.push(X_(rz=rz)); [k.plain(.27,.04,.27,(-d/2+.40+i*.31,-w/2+.055,1.95),slot="Jade",bev=.012,step=9) for i in range(int((d-.6)/.31))]; k.pop()
    inscription(k,["ΩΚΕΑΝΟΣ"],.34,(0,-d/2+.035,1.75)); coinpile(k,(0,d/2-.33,.72),20,.5)
def bronze_face(k): scan(k,"zeus_ammon",(0,.02,-.42),.86,rz=0,faces=4500,pre=HEA,vox=.009,crop=[((0,.08,0),(0,1,0))],slot="Bronze")
OCE=R_(rx=-90)
def basin(k,w,d,h,t=.2,water=None,z0=0,fill="Water",slot="Stone",split=0,wear=6):
    """an open stone tank, rim flat at h"""
    for s in(-1,1): k.block(w,t,h-z0,(0,s*(d/2-t/2),z0),slot=slot,bev=.03); k.block(t,d-2*t+.01,h-z0,(s*(w/2-t/2),0,z0),slot=slot,bev=.03)
    for i in range(1,split): k.block(t*.8,d-2*t,h-z0-.02,(-w/2+w*i/split,0,z0),slot=slot)
    k.plain(w-2*t,d-2*t,.1,(0,0,z0+.1),slot=slot)
    if water: k.plain(w-2*t+.02,d-2*t+.02,.06,(0,0,water-.06),slot=fill,moss=0 if fill=="Water" else .9,bev=0,warp=0,step=.5)
# ---------------------------------------------------------------- Nape, Lee
@piece
def Owl(k,w,d):
    body(k,w,d,1.95,cap=.32,lw=(.9,1.6),course=.5); k.rloft(2.5,2.3,[(0,1.95),(0,2.15),(-.08,2.2)],wear=3); k.push(X_((0,.05,2.18),0,s=1.18)); S="Pale"
    B=[(.55,.45,0),(.82,.72,.25),(.98,.86,.75),(.98,.86,1.2),(.86,.76,1.6),(.74,.66,1.85),(.80,.68,2.05),(.86,.70,2.3),(.80,.62,2.55),(.5,.4,2.72),(.05,.05,2.76)]; loft(k,[se(a,b,2.4,z,30) for a,b,z in B],S)
    for row in range(8):
        z=.45+row*.17; f=np.interp(z,[q[2] for q in B],[q[0] for q in B]); g=np.interp(z,[q[2] for q in B],[q[1] for q in B]); n=9
        for i in range(n): t=math.radians(-90-52+104*(i+.5*(row%2))/n+3); k.block(.17,.05,.24,(f*.99*math.cos(t),g*.99*math.sin(t),z),rz=math.degrees(t)+90,rx=8,slot=S,chips=0,bite=0,bev=.035,step=9)
    for s in(-1,1):
        k.push(X_((s*.93,.12,.35),rz=s*78)); [k.block(.30,.07,.95-.10*j,(-.30+j*.27,-.07-.02*j,.0+.10*j),rx=2,ry=s*3,slot=S,chips=0,bite=0,bev=.05) for j in range(4)]; [k.block(.26,.06,.40,(-.24+j*.26,-.09,.95),slot=S,chips=0,bite=0,bev=.05) for j in range(3)]; k.pop()
        k.lathe([(.36,0),(.38,.04),(.33,.09),(.29,.05),(.20,.05),(.19,.10),(.11,.12),(.10,.07),(.004,.07)],28,(s*.33,-.55,2.22),rx=90,rz=s*16,slot=S); k.lathe([(.30,0),(.27,.035),(.004,.05)],24,(s*.335,-.585,2.22),rx=90,rz=s*16,slot="Gild",moss=0); k.lathe([(.12,0),(.10,.025),(.004,.03)],16,(s*.35,-.64,2.22),rx=90,rz=s*16,slot="Dark",moss=0); k.block(.55,.18,.14,(s*.40,-.48,2.52),ry=-s*22,rz=s*12,slot=S,bev=.04,chips=0)
        for j in range(3): k.lathe([(.10,0),(.11,.12),(.07,.34),(.02,.40)],10,(s*.36+(j-1)*.17,-.52,.10),rx=80,slot=S)
    k.prism([(-.12,.36),(.12,.36),(.05,.08),(0,-.04),(-.05,.08)],.26,(0,-.70,1.92),slot=S,bev=.03); k.pop(); inscription(k,["ΑΓΡΥΠΝΟΣ"],.34,(0,-d/2+.06,1.05))
@piece
def Dolmen(k,w,d):
    B=dict(slot="Old",chips=5,bite=4,big=3.2,warp=.09,bev=.07); [k.block(1.75,d-.12,2.15,(x,0,-.1),rz=k.u(-1,1),ry=k.u(-1,1),**B) for x in(-w/2+.95,.03,w/2-.95)]; k.block(w-.35,d-.45,1.9,(0,0,0),slot="Old",var=.1); k.block(w-.02,d-.02,.85,(0,0,2.08),rx=1.2,**dict(B,chips=7)); k.block(1.5,1.3,.42,(1.2,.2,2.93),rz=20,**dict(B,warp=.04))
    for s in(-1,1): k.push(X_((0,s*(d/2-.04),0),0 if s<0 else 180)); [spiral(k,r,(x,.0,z)) for x,z,r in((-1.7,1.25,.42),(-.0,1.45,.30),(.1,.78,.22),(1.75,1.15,.46))]; k.pop()
    [lamp(k,(k.u(-2.3,2.3),-d/2+.35,2.93),k.u(-30,30),1.3) for _ in range(3)]
def spiral(k,r,at,slot="Red"): x,y,z=at; k.tube([(x+r*(t**.9)*math.cos(t*17),y,z+r*(t**.9)*math.sin(t*17)) for t in np.linspace(.04,1,54)],.022,5,slot,moss=.3)
@piece
def Ram(k,w,d):
    body(k,w,d,1.95,cap=.32,lw=(.9,1.7),course=.5); S="Pale"; k.push(X_((0,.55,1.95),0,s=1.45))
    H=[(.62,.55,-.0,.9,.55),(.60,.60,.15,.95,.2),(.52,.62,.2,1.05,-.25),(.40,.50,.1,.95,-.75),(.32,.36,.02,.72,-1.20),(.30,.28,.0,.60,-1.45),(.16,.16,.0,.55,-1.56)]
    loft(k,[[(x,yy,zc+z) for x,z,_ in se(a,b,2.5,0,26)] for a,b,_,zc,yy in H],S); k.block(1.35,1.2,1.35,(0,.75,0),slot=S,bev=.12,chips=2)
    for s in(-1,1):
        Q=[]; n=40
        for i in range(n): t=i/(n-1); an=1.9+t*2*pi*1.25; r=.74*(1-t*.62); Q.append((s*(.44+.55*t**1.2),.25-r*math.cos(an)*1.0-.05,1.05+r*math.sin(an)))
        k.tube(Q,lambda t:.27*(1-t)**.75*(1+.10*(int(t*26)%2))+.03,12,S); k.lathe([(.10,0),(.09,.03),(.004,.06)],12,(s*.49,-.42,1.28),rx=90,rz=s*70,slot="Dark",moss=0); k.lathe([(.05,0),(.004,.02)],8,(s*.14,-1.52,.70),rx=90,slot="Dark",moss=0); k.block(.16,.36,.07,(s*.75,.32,1.0),rz=s*40,ry=s*30,slot=S,bev=.03)
    for i in range(7):
        for j in range(3): k.lathe([(.14,0),(.12,.08),(.05,.11),(.004,.11)],9,(-.42+i*.14,.02+j*.26,1.46+.06*math.sin(i)-.05*j),slot=S)
    k.pop(); [rosette(k,.36,(x,-d/2+.08,1.05)) for x in(-1.1,1.1)]; k.push(X_(rz=180)); garland(k,2.4,.35,(0,-d/2+.06,1.45)); k.pop()
@piece
def GreatWall(k,w,d):
    foot(k,w,d,.45,bev=.035); k.ashlar(w-.12,d-.12,1.15,(0,0,.45),course=1.15,lw=(1.3,2.1)); k.rloft(w-.02,d-.02,up(mould(0,.18),1.60),wear=5); k.ashlar(w-.24,d-.24,1.95,(0,0,1.78),course=.49,lw=(.9,1.7),ruin=.9,low=1.5)
    for s in(-1,1):
        k.push(X_((0,s*(d/2-.09),0),0 if s<0 else 180)); 
        k.push(X_((0,.0,1.86))); k.plain(8.4,.06,1.42,(0,0,0),slot="Pale",moss=.3); [k.plain(8.7,.14,.12,(0,-.03,z)) for z in(-.02,1.42)]; [k.plain(.14,.14,1.44,(x,-.03,0)) for x in(-4.3,4.3)]; sleeper(k); k.pop()
        for x in(-9.4,-6.4,6.4,9.4): k.lathe([(.58,0),(.60,.05),(.53,.11),(.45,.12),(.20,.19),(.10,.25),(.02,.27)],32,(x,-.0,2.45),rx=90,slot="Bronze"); [k.lathe([(.03,0),(.02,.03)],6,(x+.50*math.cos(a),-.10,2.45+.50*math.sin(a)),rx=90,slot="Bronze") for a in np.linspace(0,2*pi,13)[:-1]]
        for x in(-7.9,-4.9,4.9,7.9): k.plain(.5,.08,.62,(x,-.02,1.95),slot="Dark",moss=0,bev=0); [k.block(.10,.16,.7,(x+q*.30,-.04,1.92)) for q in(-1,1)]; k.block(.76,.18,.12,(x,-.04,2.60)); k.block(.80,.22,.10,(x,-.06,1.84)); lamp(k,(x,-.05,1.94),0,1.2)
        k.pop()
    k.block(1.4,.9,.5,(-8.6,.1,3.35),rz=5,ry=2); offering(k,(-2,-1.18,1.78),"candle"); offering(k,(3.1,1.18,1.78),"candle"); offering(k,(5.6,-1.18,1.78),"amph")
def sleeper(k):
    """the giant asleep on his side, flat relief: head left, hand forward"""
    S=dict(slot="Stone",bev=.03,moss=.35); y=-.07; pr=lambda p,t=.12: k.prism(p,t,(0,y,0),**S)
    pr([(-2.5,.22),(-1.2,.18),(.4,.20),(1.6,.16),(3.4,.14),(3.75,.20),(3.75,.40),(2.6,.62),(1.7,.92),(.9,.86),(.1,.66),(-.9,.92),(-1.7,1.12),(-2.4,1.02),(-2.75,.6)]); 
    k.lathe([(.44,-.09),(.44,.06),(.38,.09),(.004,.10)],28,(-3.05,-.03,.66),rx=90,squash=.86,slot="Stone",moss=.35); k.prism([(-.10,0),(.10,.02),(.02,.22)],.1,(-3.50,y,.55),ry=-80,**S)
    k.push(X_((0,-.07,0))); k.tube([(-2.0,-.0,.95),(-2.2,-.05,.5),(-2.9,-.05,.25),(-3.7,-.03,.20)],lambda t:.17*(1-.35*t),9,**{q:S[q] for q in("slot","moss")}); [k.tube([(-3.65,-.03,.17+.05*i),(-3.88,-.03,.13+.08*i)],.035,6,"Stone") for i in range(4)]; k.pop(); k.plain(.22,.03,.03,(-3.12,-.14,.68),slot="Dark",moss=0)
    for i in range(6): k.tube([(-1.5+i*.24,-.12,.98-.035*i),(-1.58+i*.24,-.15,.62),(-1.45+i*.24,-.12,.28)],.022,5,"Stone",moss=.3)
    for x,h in((-.35,.34),(.1,.44),(.35,.28),(1.25,.40),(1.75,.30),(2.7,.36),(-2.5,.30)): k.tube([(x,y,.62),(x+.03,y-.02,.72+h)],.025,5,"Leaf"); [k.block(.12,.05,.15,(x+q*.07,y-.03,.76+h*(.45+.2*abs(q))),ry=q*40,slot="Leaf",bev=.03,chips=0) for q in(-1,0,1)]
    k.plain(8.0,.07,.13,(0,-.05,.04),slot="Stone")
@piece
def Obelisk(k,w,d):
    foot(k,w,d,.45,bev=.04); foot(k,w-.12,d-.12,.40,(0,0,.45)); k.ashlar(w-.3,d-.3,1.45,(0,0,.85),course=.72,lw=(1.1,1.8)); k.rloft(w-.06,d-.06,up(mould(0,.36),2.30),wear=8); k.rloft(2.4,2.4,[(0,2.66),(0,2.95),(-.1,3.0)],wear=3)
    k.push(X_((0,0,2.98),rz=3,rx=1.6,ry=1.0)); hs=[0,1.55,3.3,4.9,6.0]; f=lambda z: .86-.055*z
    for a,b in zip(hs,hs[1:]): A,B=f(a),f(b); k.hexa([(-A,-A,a),(A,-A,a),(A,A,a),(-A,A,a),(-B,-B,b-.012),(B,-B,b-.012),(B,B,b-.012),(-B,B,b-.012)],"Pale",bev=.025,chips=1,bite=2,warp=.004)
    A=f(6.0); k.lathe([(A*1.38,6.0),(.05,6.85)],4,rz=45,slot="Bronze"); [ (k.push(X_(rz=rz)),inscription(k,list("ΗΛΙΟΣ"),.42,(0,-f(3.6)+.015-.0,4.55),gap=1.2),k.pop()) for rz in(0,90,180,270)]; k.pop()
    for rz in(0,90,180,270): k.push(X_(rz=rz)); letter(k,"B",.98,(0,-w/2+.13,1.56)); k.pop()
@piece
def BoundaryStone(k,w,d):
    foot(k,w,d,.30,slot="Old"); B=dict(slot="Old",chips=6,bite=5,big=3.,bev=.08,warp=.06); k.block(w-.10,d-.10,2.15,(0,0,.28),**B); a,b=w/2-.06,w/2-.55
    k.hexa([(-a,-a,2.42),(a,-a,2.42),(a,a,2.42),(-a,a,2.42),(-b,-b+.2,3.35),(b-.3,-b,3.25),(b,b,3.5),(-b,b,3.45)],**B)
    for rz in(0,180): k.push(X_(rz=rz)); inscription(k,["ΟΡΟΣ","ΕΙΜΙ"],.62,(0,-d/2+.045,1.75),gap=1.25); k.pop()
    for rz in(90,270): k.push(X_(rz=rz)); spiral(k,.62,(0,-w/2+.02,1.45)); k.pop()
@piece
def ThreeSisters(k,w,d):
    foot(k,w,d,.36); foot(k,w-.12,d-.12,.22,(0,0,.36)); 
    for i,(h,rz) in enumerate(((3.35,1),(3.85,-1.2),(3.05,.8))):
        y=(i-1)*(d-.12)/3; k.push(X_((0,y,.58),rz,rx=k.u(-.8,.8))); a=w/2-.10; b=(d-.12)/6-.012; R=[(1,1,0),(1,1,.62*h),(.99,1,.70*h),(.80,.98,.755*h),(.42,.86,.775*h),(.36,.80,.80*h),(.42,.86,.86*h),(.43,.86,.92*h),(.34,.72,.975*h),(.12,.3,h)]
        loft(k,[se(a*p,b*q,7 if z<.7*h else 2.6,z,36) for p,q,z in R],"Pale" if i==1 else "Stone",bev=.02)
        for s in(-1,1):
            for j in range(9): x=-a+.22+j*(2*a-.44)/8; k.tube([(x,s*b*.98,.05),(x+k.u(-.03,.03),s*(b+.01),.30*h),(x*.86+k.u(-.03,.03),s*b*.99,.66*h)],lambda t:.045*(1-.5*t),6,"Pale" if i==1 else "Stone")
        for s in(-1,1): k.tube([(s*a*1.0,q,.60*h) for q in(-b,0,b)],.05,6,"Stone"); [k.tube([(s*(a+.0),yy,.05),(s*(a+.012),yy+.02,.58*h)],.04,6,"Pale" if i==1 else "Stone") for yy in np.linspace(-b*.8,b*.8,5)]
        k.pop()
    offering(k,(-1.6,-1.8,.58),"candle"); k.push(X_(rz=180)); offering(k,(-1.2,-1.86,.58),"candle"); k.pop()
@piece
def Oven(k,w,d):
    k.push(X_(rz=90)); w,d=d,w; foot(k,w,d,.3); k.ashlar(w-.1,d-.1,1.75,(0,0,.3),course=.35,lw=(.5,1.),slot="Old"); k.ashlar(w,d,.16,(0,0,2.05),course=.16,lw=(.9,1.4),core=False)
    R=[(1.52,0),(1.50,.25),(1.36,.55),(1.10,.80),(.70,.98),(.3,1.05)]; k.lathe(R,40,(-.55,0,2.2),slot="Terra")
    for r_,(a,b) in enumerate(zip(R,R[1:])):
        n=int(2*pi*a[0]/.34); 
        for i in range(n): t=2*pi*(i+.5*(r_%2))/n; rr=(a[0]+b[0])/2; sl=math.degrees(math.atan2(a[0]-b[0],b[1]-a[1])); k.block(.30,.07,math.hypot(b[0]-a[0],b[1]-a[1])*.94,(-.55+(a[0]+.015)*math.cos(t),(a[0]+.015)*math.sin(t),2.2+a[1]),rz=math.degrees(t)+90,rx=-sl,slot="Terra",bev=.014,chips=0,bite=0,step=9)
    k.ashlar(.75,.75,1.6,(1.65,0,2.2),course=.27,lw=(.3,.45),slot="Terra",core=False); k.block(.95,.95,.14,(1.65,0,3.8)); k.plain(.5,.5,.03,(1.65,0,3.93),slot="Dark")
    for s in(-1,1):
        k.push(X_((0,s*(d/2-.05),0),0 if s<0 else 180)); k.lathe([(.55,0),(.55,.05)],24,(-.7,0,1.05),rx=90,slot="Dark",moss=0); k.plain(1.1,.05,.45,(-.7,.02,.62),slot="Dark",moss=0,bev=0); voussoirs(k,-.7,.0,1.05,.55,.24,.16,11,slot="Terra"); k.block(1.9,.20,.12,(-.7,-.0,.52)); [k.lathe([(.13,0),(.15,.03),(.11,.09),(.004,.11)],12,(-.7+x,-.02,.64),slot="Ochre",moss=0) for x in(-.3,.02,.33)]
        k.plain(1.3,.05,1.05,(1.35,.02,.42),slot="Dark",moss=0,bev=0); [k.lathe([(.085,-.12),(.085,.12)],9,(.82+.18*(i%7)+(.09 if (i//7)%2 else 0),-.02,.52+.16*(i//7)),rx=90,rz=k.u(-6,6),slot="Wood2" if i%3 else "Wood",moss=.1) for i in range(41) if (i//7)<6]; [k.block(.18,.2,1.15,(1.35+q*.72,-.02,.36)) for q in(-1,1)]; k.block(1.75,.22,.2,(1.35,-.02,1.5)); k.pop()
    k.pop()
@piece
def TripodBase(k,w,d):
    for i,h in enumerate((.42,.38,.36)): foot(k,w-.10*i,d-.10*i,h,(0,0,sum((.42,.38,.36)[:i])),bev=.04)
    k.ashlar(w-.36,d-.36,1.25,(0,0,1.16),course=.62,lw=(1.,1.7)); k.rloft(w-.08,d-.08,up(mould(0,.34),2.41),wear=8); z=2.75; S="Bronze"
    for i in range(3): t=math.radians(90+120*i); c,s=math.cos(t),math.sin(t); k.tube([(1.25*c,1.25*s,z),(1.12*c,1.12*s,z+1.0),(1.02*c,1.02*s,z+2.2),(1.0*c,1.0*s,z+2.75)],lambda t:.085-.02*t,8,S); k.lathe([(.18,0),(.19,.08),(.10,.16)],10,(1.25*c,1.25*s,z),slot=S); k.tube([(1.02*c+.26*math.cos(a)*-s,1.02*s+.26*math.cos(a)*c,z+3.0+.26*math.sin(a)) for a in np.linspace(0,2*pi,17)],.045,7,S)
    [k.tube([(r*math.cos(a),r*math.sin(a),z+q) for a in np.linspace(0,2*pi,25)],.04,6,S) for r,q in((1.15,.8),)]; k.lathe([(.12,z+1.55),(.55,z+1.68),(.88,z+2.0),(1.0,z+2.4),(.97,z+2.68),(1.08,z+2.74),(1.08,z+2.82),(.95,z+2.80),(.90,z+2.55),(.004,z+2.5)],36,slot=S)
    for rz in(0,90,180,270): k.push(X_(rz=rz)); L=(d if rz%180 else w); y=-(w if rz%180 else d)/2; meander(k,L-.8,.30,(0,y+.19,1.95),slot="Pale"); k.pop()
    [offering(k,(k.u(-1.4,1.4),s*k.u(1.75,1.9),2.75),"candle") for s in(-1,1,1)]
# ---------------------------------------------------------------- Knuckles: his dice
def die(k,w,d,h,rz,f):
    k.push(X_((0,0,-.12),rx=.8,ry=-.9)); R=[(.93,-.3),(.985,.06),(1,.16),(1,h-.14),(.985,h-.05),(.93,h)]; loft(k,[se(w/2*q,d/2*q,9,z,44) for q,z in R],"Tooth",breaks=[((w*.43,-d*.43,h*.95),(1,-.9,.8))])
    for face,n in f.items():
        rot,dist,A=dict(S=(0,d/2,w),N=(180,d/2,w),E=(90,w/2,d),W=(270,w/2,d))[face]; pp={1:[(0,0)],2:[(-1,1),(1,-1)],3:[(-1,1),(0,0),(1,-1)],4:[(-1,1),(1,-1),(-1,-1),(1,1)],5:[(-1,1),(1,-1),(-1,-1),(1,1),(0,0)],6:[(-1,1),(1,-1),(-1,-1),(1,1),(-1,0),(1,0)]}[n]; k.push(X_(rz=rot))
        for x,z in pp: q=A*.10; c=(x*A*.25,-dist+.012,h/2+z*h*.26); k.lathe([(q*1.22,0),(q*1.20,.02),(q*1.04,.025),(q*.98,.012)],28,c,rx=90,slot="Tooth"); k.lathe([(q*1.02,0),(q*.98,.018),(.004,.014)],24,c,rx=90,slot="Red",moss=.25)
        k.pop()
    k.pop()
@piece
def DieBig(k,w,d): die(k,w-.06,d-.06,3.55,0,dict(S=5,N=2,E=3,W=4)); rubble(k,7,(-w/2,-d/2,w/2,-d/2+.1),0,(.08,.18))
@piece
def DieSmall(k,w,d): die(k,w-.06,d-.06,2.98,0,dict(S=3,N=4,E=6,W=1))
# ---------------------------------------------------------------- Trellis
@piece
def JarWall(k,w,d):
    k.push(X_(rz=90)); w,d=d,w; foot(k,w,d,.30); n=11; H=2.62; k.ashlar(w-.2,d-1.5,H-.3,(0,0,.3),course=.45); cw=(w-.62)/n
    for s in(-1,1):
        k.push(X_((0,s*(d/2-.40),0),0 if s<0 else 180)); [k.ashlar(.30,.74,H-.3,(x*(w/2-.16),0,.3),course=.4,lw=(.3,.4),core=False) for x in(-1,1)]
        for lv in range(4):
            z=.32+lv*.575; k.block(w-.6,.66,.09,(0,.02,z),slot="Wood",bite=0,chips=1)
            for i in range(n):
                if k.r.random()<.08: continue
                x=-w/2+.31+(i+.5)*cw; jar(k,.98,(x,.52,z+.09+.235),"amphora",rx=90+k.u(-2,3),rz=k.u(-3,3),seg=14,band=k.r.choice(["TerraDark","TerraDark","Pale",None]),slot=k.r.choice(["Terra","Terra","Terra","Pale"]),moss=.25) if (i+lv)%3 else k.lathe([(.235,-.16),(.24,.0),(.17,.16),(.09,.27),(.05,.33),(.01,.34)],14,(x,-.10,z+.09+.235),rx=90,slot="Terra",moss=.3)
        k.pop()
    k.ashlar(w,d,.24,(0,0,H),course=.24,lw=(1.,1.6),core=False); basket(k,(1.2,-.6,H+.24),.3,.22,("Leaf","Blue","Blue")); jar(k,.7,(-1.6,.3,H+.24),"amphora",rx=88,rz=30); k.pop()
@piece
def WineVat(k,w,d):
    k.push(X_(rz=90)); w,d=d,w; foot(k,w,d,.36); k.ashlar(w-.14,d-.14,1.85,(0,0,.36),course=.46,lw=(.7,1.3)); k.rloft(w,d,up(mould(0,.22),2.12),wear=5); k.push(X_((0,0,2.34))); 
    for s in(-1,1): k.ashlar(w-.04,.26,.36,(0,s*(d/2-.15),0),course=.36,lw=(1.1,1.7),core=False); k.ashlar(.26,d-.5,.36,(s*(w/2-.15),0,0),course=.36,core=False)
    k.plain(w-.5,d-.5,.08,(0,0,.14),slot="Must",moss=0); [fruit(k,(k.u(-2,2),k.u(-1,1),.19),.07,"Must") for _ in range(46)]
    for i in range(150): a_=k.u(0,6.3); q=1.25*math.sqrt(k.r.random()); fruit(k,(-.6+q*1.1*math.cos(a_),q*.75*math.sin(a_),.16+.75*(1-q/1.25)),.095,"Must")
    basket(k,(1.5,.35,.18),.42,.36,("Must","Must","Leaf")); basket(k,(1.65,-.6,.18),.36,.30,("Must","Must","Leaf")); k.pop()
    for s in(-1,1): k.push(X_((0,s*(d/2-.06),0),0 if s<0 else 180)); k.prism([(-.18,0),(.18,0),(.18,.12),(.1,.12),(.08,.05),(-.08,.05),(-.1,.12),(-.18,.12)],.35,(1.4,-.02,1.55)); k.plain(.10,.03,.95,(1.4,-.06,.62),slot="Must",moss=0); k.lathe([(.40,.36),(.42,.60),(.40,.62)],18,(1.4,.12,0),slot="Terra") if 0 else None; [rosette(k,.30,(x,-.01,1.25)) for x in(-1.6,-.2)]; garland(k,1.3,.32,(-.9,-.02,1.62)); k.pop()
    k.pop()
# ---------------------------------------------------------------- Hip, Shrine, Ribs, Collar
@piece
def RibsGate(k,w,d):
    body(k,w,d,1.05,cap=.22,ft=.34,lw=(.9,1.5)); k.block(w-.25,d-.75,1.5,(0,0,1.05),bev=.05); k.block(w-.9,d-.85,.9,(0,0,2.55),bev=.08)
    for s in(-1,1): k.push(X_((0,s*(d/2-.36),1.05),0 if s<0 else 180)); mask(k); k.pop()
def mask(k,S="Pale"):
    """a tragic mask as wide as a cart"""
    O=[(-1.15,0),(-1.35,.55),(-1.45,1.3),(-1.3,2.0),(-.8,2.42),(0,2.55)]; k.prism(O+[(-x,z) for x,z in O[::-1][1:]],.34,(0,-.0,0),slot=S,bev=.12)
    for s in(-1,1): k.prism([(-.40,0),(.05,-.16),(.36,-.04),(.30,.16),(-.05,.28),(-.38,.20)] if s>0 else [(.40,0),(-.05,-.16),(-.36,-.04),(-.30,.16),(.05,.28),(.38,.20)],.05,(s*.60,-.19,1.42),slot="Dark",moss=0,bev=.01); k.tube([(s*.16,-.24,1.56),(s*.45,-.27,1.92),(s*.85,-.25,1.86),(s*1.12,-.17,1.62)],lambda t:.10-.035*t,8,S); k.tube([(s*.42,-.22,.98),(s*.72,-.24,.80),(s*.80,-.22,.38)],.045,6,S)
    k.prism([(-.12,1.62),(.12,1.62),(.24,.98),(.12,.90),(-.12,.90),(-.24,.98)],.30,(0,-.22,0),slot=S,bev=.06); M=[(-.62,.32),(-.42,.70),(0,.80),(.42,.70),(.62,.32),(.38,.40),(0,.44),(-.38,.40)]; k.prism([(-.62,.22),(-.42,.70),(0,.80),(.42,.70),(.62,.22),(.3,.12),(-.3,.12)],.05,(0,-.19,0),slot="Dark",moss=0,bev=.01); k.tube([(x,-.21,z) for x,z in((-.66,.2),(-.44,.74),(0,.86),(.44,.74),(.66,.2),(.32,.08),(-.32,.08),(-.66,.2))],.06,7,S)
    for i in range(13): t=math.radians(-12+i*17); r=1.0; k.lathe([(.26,0),(.27,.08),(.20,.16),(.10,.14),(.09,.20),(.004,.22)],14,(1.34*math.cos(t),-.12,1.42+1.12*math.sin(t)),rx=90,slot=S)
@piece
def ShrineAltar(k,w,d):
    SH[0]=True; k.push(X_(rz=-90)); w,d=d,w; q=shrine(k,w,d,3.45,cols=False,nd=.38,rs="Pale"); z,y=q["z"],q["y"]; k.block(1.3,.34,.40,(0,y,z),slot="Pale"); [candle(k,(x,y+k.u(-.10,.10),z+.40),k.u(.10,.34),k.u(.03,.045)) for x in np.linspace(-.56,.56,9)]; [candle(k,(x,y-.10+k.u(-.05,.05),z),k.u(.08,.30),k.u(.028,.042)) for x in np.linspace(-.85,.85,9)]; k.lathe([(.34,0),(.35,.03),(.29,.05),(.26,.03),(.004,.03)],24,(0,-d/2+.12+.36,1.78),rx=90,slot="Gild"); [k.plain(.03,.02,.16,(.42*math.cos(t),-d/2+.46,1.78+.42*math.sin(t)-.08),slot="Gild",ry=90-math.degrees(t)) for t in np.linspace(0,2*pi,13)[:-1]]
    k.pop(); w,d=d,w; G=k.gz
    for i in range(58):
        t=k.u(0,1)*(2*(w+d)); o=k.u(.08,.42); a,b=w/2+o,d/2+o; x,y=((-a+t,-b) if t<w else (a,-b+t-w) if t<w+d else (a-(t-w-d),b) if t<2*w+d else (-a,b-(t-2*w-d))); g=G(x,y)
        if x<-a+.05 or k.r.random()<.55: candle(k,(x,y,g),k.u(.05,.24),k.u(.028,.045),k.r.random()<.8)
    SH[0]=False
@piece
def UrnStack(k,w,d):
    foot(k,w,d,.34); k.ashlar(w-.1,d-.1,.98,(0,0,.34),course=.49,lw=(.7,1.3)); k.ashlar(w,d,.18,(0,0,1.32),course=.18,lw=(.9,1.4),core=False); z=1.5
    for i in range(4):
        for j in(-1,1): kd=["hydria","pithos","krater","pithos"][(i+(j>0)*2)%4]; h=1.35 if kd!="krater" else 1.18; jar(k,h,(j*.60,-1.65+i*1.10,z),kd,rz=k.u(0,360),slot=["Bronze","Pale","TerraDark","Pale"][(i+(j>0))%4],band=["Gild","TerraDark","Ochre","PaintRed"][(i+(j>0))%4],seg=24)
    k.lathe([(.22,0),(.26,.05),(.10,.13),(.05,.2),(.004,.22)],14,(-.6,-1.65,z+1.33),slot="Bronze"); k.push(X_(rz=90)); [rosette(k,.27,(x,-w/2+.03,.83)) for x in(-1.4,0,1.4)]; k.pop(); k.push(X_(rz=-90)); [rosette(k,.27,(x,-w/2+.03,.83)) for x in(-1.4,0,1.4)]; k.pop(); shard(k,(.9,-2.0,z+.02),.2)
@piece
def HeadStone(k,w,d):
    foot(k,w,d,.36,slot="Old"); foot(k,w-.12,d-.12,.30,(0,0,.36),slot="Old"); k.block(w-.5,d-.5,.6,(0,0,.6),slot="Old",chips=4,big=2); scan(k,"athena_parthenos",(.0,.0,.95),2.55,rz=12,faces=22000,pre=R_(rx=-8,ry=68),slot="Pale",moss=.6); rubble(k,8,(-1.4,-1.4,1.4,-1.2),.66,(.15,.35)); rubble(k,6,(-1.4,1.2,1.4,1.4),.66,(.15,.4))
HEA=R_()
@piece
def Cistern(k,w,d):
    foot(k,w,d,.36); k.ashlar(w-.14,d-.14,1.95,(0,0,.36),course=.48,lw=(.7,1.4)); k.rloft(w,d,up(mould(0,.24),2.31),wear=5); k.push(X_((0,0,2.5))); basin(k,w-.06,d-.06,.42,.3,water=.36); k.pop()
    for rz in(90,180,0): k.push(X_(rz=rz)); letter(k,"B",1.02,(0,-(w if rz%180 else d)/2+.05,1.35)); k.pop()
    k.push(X_((-w/2+.06,0,0),-90)); k.lathe([(.30,0),(.31,.04),(.24,.07),(.08,.08),(.07,.22),(.085,.24),(.05,.24)],20,(0,0,1.7),rx=90,slot="Bronze"); k.tube([(0,-.2,1.68),(0,-.24,1.4),(0,-.22,.05)],lambda t:.03+.02*t,7,"Water",moss=0); k.pop()
ZC={}; SEAT={}
# ================================================================ low stones: 1.2 m, flat on top
def lng(f):
    """drawn along x, turned for the ones that lie north to south"""
    def g(k,w,d):
        if d>w: k.push(X_(rz=90)); f(k,d,w); k.pop()
        else: f(k,w,d)
    g.__name__=f.__name__; return g
def coping(k,w,d,t=.18,slot="Stone",h=1.2,lw=(.9,1.5)): k.ashlar(w,d,t,(0,0,h-t),course=t,lw=lw,core=False,bev=.028,slot=slot)
def beam(k,w,d,kind="tri",split=.55):
    x=-w/2; L=[w*split-.03,w*(1-split)-.03]
    for i,l in enumerate(L):
        cx=x+l/2; k.push(X_((cx,0,0),rz=0)); k.block(l,d-.16,1.2,(0,0,0),chips=1,bite=1,big=1.6,bev=.03); 
        for s in(-1,1):
            k.push(X_((0,s*(d/2-.08),0),0 if s<0 else 180)); k.plain(l-.04,.12,.10,(0,-.01,.40)); k.plain(l-.02,.14,.17,(0,-.0,1.03))
            if kind=="tri":
                n=max(2,round(l/1.05)); 
                for j in range(n): q=-l/2+l*(j+.5)/n; [k.plain(.10,.07,.46,(q+z*.15,-.03,.53),bev=.022,step=9) for z in(-1,0,1)]; k.plain(.50,.10,.05,(q,-.03,.98),bev=.006); [rosette(k,.19,(q+l/n/2,-.0,.75))] if j<n-1 else None
            else: meander(k,l-.2,.34,(0,-.02,.56),slot="Pale"); dentils(k,l-.1,(0,-.03,.93),s=.085)
            k.pop()
        k.pop(); x+=l+.06
@piece
@lng
def Trough(k,w,d): foot(k,w,d,.26); basin(k,w-.08,d-.08,1.2,.24,water=1.02,z0=.24,split=1); [k.push(X_((0,s*(d/2-.05),0),0 if s<0 else 180)) or [rosette(k,.26,(x,0,.72)) for x in(-1.75,0,1.75)] and garland(k,1.3,.26,(-.88,0,.98),r=.06) or garland(k,1.3,.26,(.88,0,.98),r=.06) or k.pop() for s in(-1,1)]; coinpile(k,(.6,0,.50),20,.5)
@piece
@lng
def OfferTable(k,w,d):
    foot(k,w,d,.22); k.ashlar(w-.5,d-.36,.74,(0,0,.22),course=.74,lw=(.9,1.4)); coping(k,w,d,.24,lw=(1.8,2.2))
    for s in(-1,1): [k.push(X_((x,s*(d/2-.17),.22),0 if s<0 else 180)) or lionfoot(k) or k.pop() for x in(-w/2+.35,0,w/2-.35)]
    offering(k,(-1.4,.2,1.2),"bowl"); offering(k,(-.5,-.25,1.2),"candle"); offering(k,(1.5,.1,1.2),"bowl"); offering(k,(.6,.25,1.2),"coins"); basket(k,(1.0,-.2,1.2),.2,.14)
def lionfoot(k,h=.74,S="Stone"): k.block(.34,.22,h*.8,(0,.03,h*.2),bev=.05,chips=0,bite=0,slot=S); k.block(.40,.30,h*.24,(0,-.01,0),bev=.06,chips=0,bite=0,slot=S); [k.lathe([(.055,-.06),(.062,.04),(.03,.09)],8,(x,-.12,.07),rx=90,slot=S) for x in(-.13,-.04,.05,.14)]; volute(k,.13,(0,-.08,h*.84),dep=.14,slot=S)
@piece
@lng
def HerbTrough(k,w,d): foot(k,w,d,.2); basin(k,w-.06,d-.06,1.2,.2,water=1.10,z0=.18,split=3,fill="Soil"); [k.push(X_((0,s*(d/2-.04),0),0 if s<0 else 180)) or meander(k,w-.7,.36,(0,0,.46),slot="Pale") or k.pop() for s in(-1,1)]
@piece
@lng
def Planter(k,w,d): foot(k,w,d,.2); basin(k,w-.06,d-.06,1.2,.2,water=1.10,z0=.18,split=2,fill="Soil",slot="Pale"); [k.push(X_((0,s*(d/2-.04),0),0 if s<0 else 180)) or garland(k,1.5,.34,(-.95,0,.95),r=.075) or garland(k,1.5,.34,(.95,0,.95),r=.075) or k.pop() for s in(-1,1)]
@piece
@lng
def Architrave(k,w,d): beam(k,w,d,"tri",.62)
@piece
@lng
def BrokenBeam(k,w,d): beam(k,w,d,"key",.42)
@piece
@lng
def Sarcophagus(k,w,d,S="Pale"):
    k.rloft(w,d,mould(0,.24,"base"),slot=S); k.plain(w-.3,d-.3,.72,(0,0,.22),slot=S,bev=.02); k.rloft(w,d,[(-.13,.90),(-.05,.95),(-.05,.985),(0,1.0),(0,1.14),(-.03,1.2)],slot=S,wear=6)
    for rz,L,D in((0,w,d),(180,w,d),(90,d,w),(270,d,w)):
        k.push(X_((0,-D/2+.15 if 0 else 0,0),rz)); n=int((L-.4)/.15)
        for i in range(n): x=-L/2+.2+(i+.5)*(L-.4)/n; m=1 if x<0 else -1; k.tube([(x+m*.05,-D/2+.15,.27),(x-m*.04,-D/2+.135,.45),(x+m*.04,-D/2+.135,.68),(x-m*.05,-D/2+.15,.87)],.028,5,S)
        k.lathe([(.27,0),(.28,.05),(.22,.06),(.20,.03),(.004,.05)],24,(0,-D/2+.14,.58),rx=90,slot=S); k.pop()
@piece
@lng
def DryWall(k,w,d): drystone(k,w,d,1.04); coping(k,w,d,.17,slot="Old",lw=(.5,.95))
def drystone(k,w,d,h,at=(0,0,0),rz=0,slot="Old",**a): k.ashlar(w,d,h,at,rz,course=.19,lw=(.22,.62),gap=.028,rough=.035,bev=.032,slot=slot,**a)
@piece
@lng
def OlivePress(k,w,d):
    foot(k,w,d,.3); k.ashlar(w-.1,d-.1,.62,(0,0,.3),course=.62,lw=(1.,1.6)); coping(k,w,d,.28,lw=(2.3,2.7)); k.lathe([(.56,0),(.56,.05),(.48,.055),(.46,.02),(.004,.02)],36,(-1.3,0,1.15),slot="Stone"); k.plain(1.5,.10,.012,(.0,0,1.198),slot="Dark"); 
    for s in(-1,1): k.push(X_((0,s*(d/2-.06),0),0 if s<0 else 180)); [k.lathe([(.36,-.04),(.37,.02),(.33,.06),(.10,.06),(.09,.02),(.004,.02)],28,(x,0,.60),rx=90,slot="Old") for x in(-1.4,1.3)]; k.pop()
    jar(k,.34,(1.9,.3,1.2),"hydria"); basket(k,(1.3,-.1,1.2),.24,.16,("Leaf","Leaf","TerraDark"))
@piece
@lng
def FallenStele(k,w,d):
    foot(k,w-.05,d-.05,.42,slot="Old"); k.block(w,d,.80,(0,0,.40),slot="Pale",chips=2,bite=5,big=2.,bev=.035)
    for s in(-1,1): k.push(X_((0,0,0),0 if s<0 else 180)); inscription(k,["ΟΝΕΙΡΟΣ ΓΙΓΑΝΤΟΣ","ΜΗ ΕΓΕΙΡΕ ΤΟΝ ΥΠΝΟΝ"],.21,(0,-d/2-.002,.95)); k.pop()
@piece
@lng
def SeatRow(k,w,d):
    foot(k,w,d,.24); n=4; u=w/n; k.ashlar(w-.1,d-.26,.72,(0,0,.24),course=.72,lw=(1.,1.4)); coping(k,w,d,.24,lw=(1.15,1.3))
    for s in(-1,1): k.push(X_((0,s*(d/2-.12),.24),0 if s<0 else 180)); [k.push(X_((-w/2+.24+i*(w-.48)/n,0,0))) or lionfoot(k,.72) or k.pop() for i in range(n+1)]; [k.plain(u*.55,.05,.40,(-w/2+.24+(i+.5)*(w-.48)/n,.02,.16),slot="Pale") for i in range(n)]; k.pop()
@piece
@lng
def Balustrade(k,w,d,S="Pale"):
    foot(k,w,d,.24); k.plain(w-.5,d-.62,.8,(0,0,.22),slot="Stone"); coping(k,w,d,.22,lw=(1.2,2.)); n=int((w-.7)/.34); [k.ashlar(.34,d-.06,.74,(x*(w/2-.20),0,.24),course=.74,core=False) for x in(-1,1)]
    for s in(-1,1): [k.lathe([(.10,.24),(.11,.30),(.06,.36),(.13,.52),(.14,.58),(.07,.76),(.055,.84),(.10,.90),(.11,.98)],12,(-w/2+.55+i*(w-1.1)/(n-1),s*(d/2-.17),0),slot=S) for i in range(n) if k.r.random()>.05]
@piece
@lng
def Wells(k,w,d):
    foot(k,w,d,.26); u=w/2
    for s in(-1,1):
        k.push(X_((s*u/2,0,0))); r=.46
        for i in range(12): # curb stones round the mouth, square outside
            t0,t1=[2*pi*(i+f)/12-pi/4 for f in(.012,.988)]; o=lambda t:(lambda c,q: ((d/2-.03)/max(abs(c),abs(q))*c*((u/2-.02)/(d/2-.03)),(d/2-.03)/max(abs(c),abs(q))*q))(math.cos(t),math.sin(t)); a,b=o(t0),o(t1); A,B=(r*math.cos(t0),r*math.sin(t0)),(r*math.cos(t1),r*math.sin(t1))
            for z0,z1 in((.24,.72),(.735,1.2)): k.hexa([(*A,z0),(*a,z0),(*b,z0),(*B,z0),(*A,z1),(*a,z1),(*b,z1),(*B,z1)],bev=.022,bite=0)
        k.lathe([(r+.02,.40),(r+.02,.42)],20,slot="Water",moss=0); k.pop()
    
    for x in(-2.12,2.12): k.block(.15,.15,3.0,(x,0,1.1),slot="Wood",chips=2); k.block(.10,.62,.10,(x,0,3.72),slot="Wood"); [k.block(.07,.07,.62,(x,q*.02,3.35),rx=-q*38,slot="Wood") for q in(-1,1)]
    k.block(4.7,.17,.17,(0,0,4.0),slot="Wood",chips=2); tiles(k,4.75,1.36,3.98,.62,slot="Pale",moss=.9)
    for x,z in((-u/2,1.75),(u/2,2.45)): k.lathe([(.16,-.04),(.10,-.02),(.10,.02),(.16,.04)],16,(x,0,3.72),rx=90,slot="Wood2"); k.tube([(x+.10,0,3.72),(x+.10,0,z+.45)],.018,6,"Rope"); k.push(X_((x+.10,0,z))); k.lathe([(.13,0),(.18,.28),(.19,.29),(.16,.29),(.15,.25),(.004,.22)],16,slot="Wood2"); [k.lathe([(.14+.05*q/.28+.012,q),(.14+.05*q/.28+.014,q+.03)],16,slot="Iron",cap=False) for q in(.05,.20)]; k.tube([(-.17,0,.27),(-.12,0,.44),(.12,0,.44),(.17,0,.27)],.012,5,"Iron"); k.pop()
@piece
@lng
def StoneChest(k,w,d):
    foot(k,w,d,.2); k.ashlar(w-.14,d-.14,.70,(0,0,.2),course=.70,lw=(2.6,2.7)); k.block(w,d,.30,(0,0,.90),bev=.05,bite=2)
    for x in(-.95,.95): [k.plain(.12,.03,.9,(x,s*(d/2-.04),.22),slot="Iron") for s in(-1,1)]; k.plain(.12,d+.03,.03,(x,0,1.185),slot="Iron"); [k.lathe([(.03,0),(.02,.02)],7,(x,s*(d/2-.02),z),rx=90*(-s),slot="Iron") for s in(-1,1) for z in(.35,.62,.86)]
    for s in(-1,1): k.push(X_((0,s*(d/2-.05),0),0 if s<0 else 180)); k.lathe([(.20,0),(.21,.05),(.16,.07)],20,(0,0,.72),rx=90,slot="Bronze"); k.prism([(-.025,-.06),(.025,-.06),(.012,.02),(0,.05),(-.012,.02)],.03,(0,-.08,.72),slot="Dark"); k.pop()
def parapet(k,w,d,motif):
    foot(k,w,d,.24); k.ashlar(w-.12,d-.12,.76,(0,0,.24),course=.76,lw=(1.,1.6)); coping(k,w,d,.22,lw=(1.2,1.8)); n=max(1,round(w/1.3)); u=(w-.2)/n
    for s in(-1,1):
        k.push(X_((0,s*(d/2-.06),.62),0 if s<0 else 180))
        for i in range(n): k.push(X_((-w/2+.1+(i+.5)*u,0,0))); motif(k,u-.16,i); k.pop()
        k.pop()
def m_lattice(k,u,i): [k.plain(.06,.05,t,(0,-.0,-t/2),ry=a,slot="Pale",bev=.01) for a in(-48,48) for t in(.82,)]; [k.plain(u,.05,.06,(0,0,z),slot="Pale") for z in(-.33,.27)]; [k.plain(.06,.05,.66,(x*u/2,0,-.33),slot="Pale") for x in(-1,1)]; k.lathe([(.10,0),(.09,.05),(.02,.07)],14,(0,-.02,0),rx=90,slot="Bronze")
def m_shield(k,u,i): k.lathe([(.30,0),(.31,.04),(.26,.07),(.10,.10),(.02,.14)],26,rx=90,slot="Bronze" if i%2 else "Pale")
def m_wave(k,u,i): [spiral(k,.24,(x*u*.26,-.01,0),"Pale") for x in(-1,1)]
def m_moon(k,u,i):
    k.plain(u,.03,.66,(0,.0,-.33),slot="Blue"); A=np.linspace(.62,2*pi-.62,15); o=[(.30*math.cos(a),.30*math.sin(a)) for a in A]; n=[(.10+.225*math.cos(a),.225*math.sin(a)) for a in np.linspace(.80,2*pi-.80,15)]
    for q in range(14): k.prism([o[q],o[q+1],n[q+1],n[q]],.06,(0,-.03,0),ry=[0,55,120][i%3],slot="Pale",bev=0,step=9)
@piece
@lng
def ParapetW(k,w,d): parapet(k,w,d,m_lattice)
@piece
@lng
def ParapetE(k,w,d): parapet(k,w,d,m_wave)
@piece
@lng
def CollarS(k,w,d): parapet(k,w,d,m_shield)
@piece
@lng
def MoonBench(k,w,d): parapet(k,w,d,m_moon)
@piece
@lng
def CollarN(k,w,d):
    foot(k,w,d,.24); k.ashlar(w-.1,d-.1,.56,(0,0,.24),course=.28,lw=(.7,1.2)); 
    for s in(-1,1): k.ashlar(w,.36,.40,(0,s*(d/2-.18),.80),course=.40,lw=(1.,1.6),core=False,bev=.03)
    k.plain(w-.02,d-.7,.08,(0,0,1.02),slot="Water",moss=0); [k.block(.16,d-.7,.36,(x,0,.80)) for x in(-w/2+.10,w/2-.10)]
@piece
@lng
def GameBoard(k,w,d):
    foot(k,w,d,.24); k.ashlar(w-.3,d-.34,.72,(0,0,.24),course=.72,lw=(1.,1.5)); coping(k,w,d,.24,lw=(1.6,1.8)); 
    for x in(-1.6,1.5): 
        s=1.04; k.plain(s,s,.012,(x,0,1.196),slot="Pale",bev=.002,warp=0); [k.plain(s/8-.008,s/8-.008,.012,(x-s/2+(i+.5)*s/8,-s/2+(j+.5)*s/8,1.200),slot="TerraDark" if (i+j)%2 else "Ochre",bev=.0,warp=0,moss=0) for i in range(8) for j in range(8)]
        for c in range(13): i,j=k.r.randrange(8),k.r.randrange(8); k.lathe([(.035,0),(.045,.015),(.035,.035),(.004,.04)],10,(x-s/2+(i+.5)*s/8,-s/2+(j+.5)*s/8,1.212),slot="Pale" if c%2 else "Red",moss=0)
    for s in(-1,1): k.push(X_((0,s*(d/2-.16),.24),0 if s<0 else 180)); [k.push(X_((x,0,0))) or lionfoot(k,.72) or k.pop() for x in(-w/2+.3,-.8,.8,w/2-.3)]; k.pop()
@piece
@lng
def LowTomb(k,w,d):
    foot(k,w,d,.26); k.ashlar(w-.16,d-.16,.60,(0,0,.26),course=.60,lw=(1.2,1.7)); k.block(w,d,.34,(0,0,.86),slot="Pale",bev=.05,bite=3)
    for s in(-1,1): k.push(X_((0,s*(d/2-.07),0),0 if s<0 else 180)); inscription(k,["ΟΔΕ ΚΟΙΜΑΤΑΙ ΚΑΙ Ο ΚΗΠΟΥΡΟΣ"],.20,(0,0,.56)); k.pop()
    P_=[Vector((.52*math.cos(a)-1.6,.36*math.sin(a),1.21)) for a in np.linspace(.5,2*pi-.5,24)]; k.tube(P_,.03,6,"Pale"); [k.block(.05,.10,.03,(p.x*1+k.u(-.03,.03),p.y,1.215),rz=i*17,slot="Pale",chips=0,bite=0,bev=.01,step=9) for i,p in enumerate(P_)]; tool(k,"spade",(1.0,-.45,1.23),90,90) if 0 else None; offering(k,(1.9,.2,1.2),"candle")
@piece
@lng
def Knucklebone(k,w,d):
    X=np.linspace(-w/2,w/2,17); f=[.70,.90,1.,.99,.92,.84,.78,.75,.74,.75,.79,.86,.93,.99,1.,.9,.68]; R=[]
    for x,q in zip(X,f): R.append([(x,(d/2-.01)*q*y,max(-.25,min(1.2,.52+ (.90*z if z>0 else .80*z)*(.85+.15*q)*.92+.0))) for y,z,_ in se(1,1,3.4,0,28)])
    loft(k,R,"Tooth"); 
    for s in(-1,1): k.lathe([(.26,0),(.20,.02),(.004,.03)],18,(s*1.15,-.0,1.185),slot="Tooth",squash=1.4)
@piece
@lng
def Laver(k,w,d): foot(k,w,d,.24); basin(k,w-.06,d-.06,1.2,.18,water=1.05,z0=.22,split=3,slot="Pale"); [k.push(X_((0,s*(d/2-.04),0),0 if s<0 else 180)) or [volute(k,.20,(x,0,.66),dep=.08,flip=f) for x in(-1.35,0,1.35) for f in(1,)] and k.pop() for s in(-1,1)]; jar(k,.30,(-.66,.42,1.2),"hydria",slot="Bronze",band=None) if 0 else None
@piece
@lng
def FallenShaft(k,w,d):
    foot(k,w,d,.16,slot="Old"); x=-w/2
    for i,l in enumerate((1.9,1.55,1.5)):
        k.push(X_((x+l/2,0,.12),rx=k.u(-.8,.8))); n=6; r=d/2-.03; pr=[]
        for j in range(33): a=2*pi*j/32; c,s=math.cos(a),math.sin(a); q=1-.06*abs(math.sin(a*8)); pr.append((r*q*math.copysign(abs(c)**.62,c),max(-.1,min(1.08,.54+.60*q*math.copysign(abs(s)**.62,s)))))
        k.prism(pr[:-1],l-.035,(0,0,0),rz=90,slot="Pale",bev=.012); k.pop(); x+=l+.025
@piece
@lng
def LongBench(k,w,d): foot(k,w,d,.24); k.ashlar(w-.12,d-.3,.72,(0,0,.24),course=.36,lw=(.8,1.3)); coping(k,w,d,.24,lw=(1.4,2.0)); [k.push(X_((x,s*(d/2-.15),.24),0 if s<0 else 180)) or volute(k,.24,(0,0,.44),dep=.2) or k.pop() for x in(-2.4,-.8,.8,2.4) for s in(-1,1)]
@piece
def FallenRib(k,w,d):
    L=9.15; W=1.62; k.push(X_(rz=-math.degrees(math.atan2(4.5,8)))); X=np.linspace(-L/2,L/2,31); R=[]
    for i,x in enumerate(X): t=x/L*2; q=.86+.14*abs(t)**3 if abs(t)<.97 else .80; hh=1.2; R.append([(x,(W/2)*q*y,max(-.3,min(hh,.45+(.95*z if z>0 else .8*z)))) for y,z,_ in se(1,1,3.2,0,26)])
    loft(k,R,"Tooth",breaks=[((L/2-.12,-.5,.9),(1,-.5,.5))]); [k.tube([(k.u(-4,3),s*W*.42,z),(0,s*W*.44,z+k.u(-.05,.05)),(k.u(1,4),s*W*.42,z+k.u(-.1,.1))],.02,5,"Tooth") for s in(-1,1) for z in(.5,.85)]; k.pop()
@piece
@lng
def MarrowStone(k,w,d):
    X=np.linspace(-w/2,w/2,13); R=[[(x,(d/2)*(1 if 1<i<11 else .93)*y,max(-.3,min(1.2,.45+(.95*z if z>0 else .8*z)))) for y,z,_ in se(1,1,4.,0,26)] for i,x in enumerate(X)]; loft(k,R,"Tooth"); spiral(k,.34,(-.6,-d/2-.0,.62)); spiral(k,.24,(.7,-d/2-.0,.62)); k.push(X_(rz=180)); spiral(k,.34,(.1,-d/2,.62)); k.pop(); lamp(k,(1.1,.25,1.2),20,1.2)
@piece
@lng
def FingerRing(k,w,d):
    foot(k,w-.1,d-.1,.12,slot="Old"); loft(k,[se(w/2*q,d/2*q,4.5,z,40) for q,z in((.86,-.2),(.93,.3),(.96,.55),(1.,.78),(1.,.95),(.94,1.02),(.94,1.10),(.99,1.14),(.99,1.18),(.95,1.2))],"Bronze"); k.lathe([(.70,1.195),(.70,1.21),(.66,1.212),(.66,1.198)],40,slot="Gild"); k.push(X_((0,0,1.198),s=(1.0,.62,1))); k.pop(); k.text("Ω",.8,(0,0,1.205),rx=0,depth=.02,slot="Gild"); [k.push(X_(rz=rz)) or meander(k,(w if rz%180==0 else d)-.5,.24,(0,-(d if rz%180==0 else w)/2+.045,.40),slot="Bronze") or k.pop() for rz in(0,180,90,270)]
def views(q):
    s=max(q["w"],q["d"])*.62+2.2; return [((s*.95,-s*1.25,2.2),(0,0,1.35 if q["kind"]=="S" else .5),30),((-s*1.15,s*1.05,3.4),(0,0,1.3 if q["kind"]=="S" else .5),30)]
if __name__=="__main__":
    a=sys.argv[sys.argv.index("--")+1:]; N=[n for i,n in enumerate(P) if i%int(a[1])==int(a[0])] if a[0].isdigit() else a
    for n in N:
        reset(); SCANS.clear(); q=P[n]; sd=list(P).index(n)+3; k=K(sd); w,d,X0,Y0=q["w"],q["d"],q["x"],q["y"]; S_=q["kind"]=="S"; gx,gy=np.meshgrid(np.linspace(-w/2,w/2,15),np.linspace(-d/2,d/2,15)); gx,gy=gx.ravel(),gy.ravel()
        if n=="FallenRib": m=(abs((gx*4.5+gy*8)/9.18)<.9); gx,gy=gx[m],gy[m]
        g=ground(gx+X0,gy+Y0); hi,lo=float(np.percentile(g,99)),float(g.min()); T_=lambda x,y: np.stack([np.ones_like(x),x,y,x*x,x*y,y*y],1); co=np.linalg.lstsq(T_(gx,gy),g,rcond=None)[0]; Z0=hi if S_ else float(co[0]); k.gz=lambda x,y: float(ground(x+X0,y+Y0))-Z0
        try: MK[n](k,w,d)
        except Exception as e: import traceback; print("BROKE",n,traceback.format_exc()[-700:]); continue
        cut_=[np.max(p[0][(np.abs(p[0][:,0])>w/2-.2)|(np.abs(p[0][:,1])>d/2-.2)][:,2],initial=0) for p in k.P if p[3] in("Stone","Pale","Old")]; top=max(cut_) if cut_ else 0; tooth_=n in("ToothFront","ToothBack","DieBig","DieSmall")
        if S_:
            if not tooth_: k.ashlar(w,d,hi-lo+.45,(0,0,-(hi-lo)-.45),course=.42,lw=(.8,1.6),rough=.03,bev=.03,slot="Old" if n in("Dolmen","BoundaryStone","HeadStone") else "Stone")
            if not tooth_: weather(k,w,d,sd,lean=0 if tooth_ else {"Obelisk":.5}.get(n,1.),sag=0 if tooth_ else .05+.03*min(1,max(w,d)/12),bites=0 if tooth_ else int(2+max(w,d)/3),top=top if top>2.75 else None,worn=9 if not tooth_ else 40)
        else:
            weather(k,w,d,sd,flat=True,worn=9 if n!="FallenRib" else 60)
            for i,p in enumerate(k.P):
                V=p[0]; sh=T_(V[:,0],V[:,1])@co-Z0
                if p[3]=="Water": sh=np.full(len(V),(T_(gx,gy)@co).min()-Z0)
                elif np.ptp(V,0).max()<.6 or p[3]=="Wood": c_=V.mean(0,keepdims=True); sh=np.full(len(V),float((T_(c_[:,0],c_[:,1])@co)[0]-Z0))
                V=V.copy(); V[:,2]+=sh-np.where(V[:,2]<.06,.35,0); k.P[i]=(V,*p[1:])
        zx,zy=ZC.get(n,(X0,Y0)); ob=k.save("SM_St_"+n,rays=10,zone=(zx,zy),ground=False,foot=lambda x,y: ground(x+X0,y+Y0)-Z0)
        V=np.concatenate([p[0] for p in k.P if p[3] not in("Wax","Glow")]); G=ground(V[:,0]+X0,V[:,1]+Y0)-Z0; h=V[:,2]-G; v=V[(h>.35)&(h<3)]; ex=max(-w/2-v[:,0].min(),v[:,0].max()-w/2,-d/2-v[:,1].min(),v[:,1].max()-d/2); r_=[round(float(x),2) for x in(-v[:,0].min(),v[:,0].max(),-v[:,1].min(),v[:,1].max())]; st=np.concatenate([p[0] for p in k.P if p[3] in("Stone","Pale","Old","Tooth","Bronze")]); hs=st[:,2]-(ground(st[:,0]+X0,st[:,1]+Y0)-Z0); print("CHECK",n,q["kind"],"out by",round(float(ex),2),"half",w/2,d/2,"reach",r_,"top",round(float(hs.max()),2),"tris",sum(len(p.vertices)-2 for p in ob.data.polygons)); SEAT[n]=[X0,Y0,round(Z0,3)]
        look(rf"C:\BattleOfGods\Art\map\blend\cv_{n}_%d.png",views(q),(640,420))
    f=rf"C:\BattleOfGods\Art\map\blend\stone_seat_{a[0]}_{len(a)}.json"; json.dump(SEAT,open(f,"w"))
