"""the hound, the raven, the stag. Heads of hound (Vacossin's pack hounds) and body of the raven (Saint Louis striding eagle) start from Three D Scans, everything else is grown here"""
import sys; sys.path[:0]=[r"C:\BattleOfGods\Art\map"]; from lma_lib import *
from stone_parts import candle
def flamelet_z(ob): pass
@piece
def Hound():
    """asleep, chin on his paws, tail round his feet. nose +x, north flank +y"""
    c=Clay((-13,-5.4,-1.2),(12.4,6.6,6.4),.085); g=.0
    # trunk
    c.ell((1.0,0,2.55),(4.3,2.35,2.62),(0,4,0),.1); c.ell((3.3,0,2.7),(2.3,1.95,2.35),(0,10,0),.9); c.ell((-3.7,0,2.45),(3.7,1.75,2.15),(0,-3,0),.9); c.ell((-7.4,0,2.5),(2.7,1.95,2.35),(0,8,0),.9)
    c.line([(-9.4,0,2.9),(-8,0,4.35),(-5.2,0,4.42),(-1.5,0,4.85),(1.8,0,5.02),(3.6,0,4.75)],[.45,.5,.42,.40,.42,.40],.7)
    for x,z in zip(np.linspace(-8.2,3.2,15),np.interp(np.linspace(-8.2,3.2,15),[-8.2,-5.2,-1.5,1.8,3.2],[4.62,4.66,5.1,5.30,5.1])): c.ell((x,0,z),(.30,.24,.16),(0,0,0),.28)
    for s in(1,-1):
        c.ell((-6.3,s*1.85,2.15),(2.75,1.05,2.1),(0,28,s*-6),.55)                                                   # haunch
        c.line([(-5.2,s*2.45,1.9),(-3.7,s*2.85,1.15)],[1.05,.72],.5); c.line([(-3.8,s*2.9,.95),(-6.0,s*3.05,.72),(-8.3,s*3.0,.62)],[.62,.46,.40],.35)                      # stifle, shin
        c.line([(-8.35,s*3.1,.55),(-6.4,s*3.45,.40),(-4.6,s*3.55,.36)],[.42,.34,.36],.25)                                              # hock to foot
        c.ell((-3.75,s*3.55,.38),(.85,.52,.42),(0,0,0),.25); [c.ell((-3.05+.05*(1-abs(q)),s*3.55+q*.27,.32),(.42,.17,.30),(0,0,q*9),.07) for q in(-1.5,-.5,.5,1.5)]
        c.ell((3.0,s*1.55,3.0),(1.05,.85,2.0),(0,-32,s*4),.55); c.line([(4.3,s*1.85,2.1),(2.4,s*2.45,1.05)],[.85,.68],.5); c.line([(2.3,s*2.5,.80),(5.0,s*2.35,.62),(7.5,s*1.75,.52)],[.66,.50,.42],.35)      # shoulder, elbow, forearm
        c.ell((8.35,s*1.45,.55),(1.05,.62,.50),(0,0,-s*10),.25); [c.ell((9.25+.10*(1-abs(q)),s*1.38+q*.30,.40),(.55,.19,.36),(0,0,-s*8+q*7),.07) for q in(-1.5,-.5,.5,1.5)]
        for i in range(8):                                                                                             # ribs under the skin: soft ridges
            x=-1.7+i*.70; n_=9; A_=np.linspace(.62,1.72,n_); ry=2.35*math.sqrt(max(.2,1-((x-1.0)/4.6)**2))+.02; P=[(x+.30*math.sin(a)-.75*(1-math.cos(a))*.6,s*(ry-.055)*math.sin(a),2.55+2.52*math.sqrt(max(.2,1-((x-1.0)/4.6)**2))*math.cos(a)) for a in A_]; c.line(P,[.03,.13,.15,.14,.03],.34,n=2)
        c.line([(-4.6,s*1.86,3.5),(-3.75,s*2.12,2.6),(-3.6,s*2.35,1.9)],[.02,.09,.03],.75,op="cut")
    c.line([(-9.4,0,2.3),(-11.2,1.0,1.15),(-11.4,3.1,.62),(-9.8,4.75,.48),(-7.2,5.15,.42),(-4.6,4.95,.34),(-3.2,4.55,.26)],[.66,.60,.50,.44,.38,.28,.13],.4)     # tail
    c.line([(6.4,0,2.35),(4.6,0,3.2),(3.0,0,3.4)],[1.35,1.6,1.8],.7); [c.line([(5.6-.75*i,1.7*math.sin(a)*1.0,2.5+.35*i+1.55*math.cos(a)) for a in np.linspace(-2.2,2.2,13)],[.02,.10,.11,.02],.4,n=2) for i in range(3)]     # neck and its folds
    # head
    S_=24.; H=X_((11.0,0,2.35),0,0,3)@Matrix.Scale(S_,4)@R_(6.7)@Matrix.Translation(Vector((-.497,.139,-.256)))
    bm=scan("vac",cuts=[((.300,0,.255),(-1,0,-.26))]); bmesh.ops.transform(bm,matrix=H,verts=bm.verts)
    bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,0,0),plane_no=(0,1,0),clear_outer=True); r=bmesh.ops.duplicate(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:]); nv=[v for v in r['geom'] if isinstance(v,bmesh.types.BMVert)]; nf=[f for f in r['geom'] if isinstance(f,bmesh.types.BMFace)]
    for v in nv: v.co.y=-v.co.y
    bmesh.ops.reverse_faces(bm,faces=nf); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.02); bmesh.ops.holes_fill(bm,edges=[e for e in bm.edges if e.is_boundary]); bmesh.ops.triangulate(bm,faces=bm.faces); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); c.mesh(bm,.35)
    e=H@Vector((.413,-.139-.035,.271)); print("eye",e)
    c.rough(.055,1.5,3,2); bm=c.out(1,230000)
    # cracks: long, thin, few; a broken ear tip and a lost toe
    k=K(5); k.moss=.55; k.push(X_((0,0,0))); k.add(bm,"Hound",var=.5,uvax=0); k.pop()
    k.save("SM_Lm_Hound",rays=14,dist=2.6,ground=True,sharp=70)
    shot("hound",[((3,26,-4),(-.5,0,2.4),35),((22,14,1),(4,0,2),35),((14,9,5),(8,0,1.8),40),((-20,20,8),(-2,0,2),35)])
def feather(bm,root,d,n,L,W,bend=.12,thick=.03,tip=1.,split=None):
    """one feather: vane, quill, a little cupped"""
    d=Vector(d).normalized(); n=Vector(n); x=d.cross(n).normalized(); n=x.cross(d).normalized(); R=[];na=9; cx=[-1,-.55,-.09,0,.09,.55,1]; sh=[(0,.16),(.10,.42),(.25,.70),(.45,.92),(.65,1.),(.80,.92),(.90,.70),(.965,.40),(1,.05)]
    top=[];bot=[]
    for t,w in sh:
        a=[];b=[]
        for q in cx:
            ww=W/2*w*(1 if q<0 else .72); p=Vector(root)+d*(L*t-abs(q)*L*.05*(1 if t<.95 else 0))+x*q*ww-n*bend*L*t*t+n*(.13*W*(1-q*q)*w); h=.045*W if abs(q)<.1 else 0
            if split and split[0]<t<split[1] and abs(q)>.5: p-=x*q*ww*.35
            a.append(bm.verts.new(p+n*(thick/2+h))); b.append(bm.verts.new(p-n*(thick/2)))
        top.append(a); bot.append(b)
    m=len(cx)
    for i in range(na-1):
        for j in range(m-1): bm.faces.new((top[i][j],top[i][j+1],top[i+1][j+1],top[i+1][j])); bm.faces.new((bot[i][j+1],bot[i][j],bot[i+1][j],bot[i+1][j+1]))
        bm.faces.new((top[i][0],top[i+1][0],bot[i+1][0],bot[i][0])); bm.faces.new((top[i+1][m-1],top[i][m-1],bot[i][m-1],bot[i+1][m-1]))
    bm.faces.new(top[0][::-1]+bot[0]); bm.faces.new(top[-1]+bot[-1][::-1])
def wing(k,r,s,S,E,W,a0=64,a1=-28,L=2.35):
    """s: side. S shoulder, E elbow, W wrist; feathers fan in the plane facing +x"""
    S,E,W=[Vector((p[0],p[1]*s,p[2])) for p in(S,E,W)]; face=Vector((1,0,.0)); arm=lambda t: S.lerp(E,t*2) if t<.5 else E.lerp(W,t*2-1)
    D=lambda a,back=.0: Vector((-back,s*math.cos(math.radians(a)),math.sin(math.radians(a))))
    for row,(off,ln,wd,dx) in enumerate(((0,1.,.42,0),(0,.60,.34,.075),(0,.36,.28,.14),(0,.21,.22,.195))):
        bm=bmesh.new(); n1=10 if row==0 else 11
        for i in range(n1):                                                                            # hand
            t=i/(n1-1); a=a0+(a1-a0)*t**.92+r.uniform(-1.5,1.5); l=L*ln*(1-.10*abs(t-.25)-.18*t)*r.uniform(.96,1.04); feather(bm,W+D(a)*.02+Vector((dx+.012*i,0,0))+(E-W)*.03*i,D(a,.10),face,l,wd*(1.05 if row==0 else 1),.10,.03,split=(.55,.72) if r.random()<.18 else None)
        n2=9 if row==0 else 12
        for i in range(n2):                                                                            # forearm
            t=(i+.6)/n2; c=W.lerp(E,t); a=a1-8-34*t+r.uniform(-2,2); feather(bm,c+Vector((dx+.10+.01*i,0,0)),D(a,.08),face,L*ln*(.74-.10*t)*r.uniform(.95,1.05),wd*1.02,.10,.03)
        for i in range(6 if row<3 else 7):                                                                   # upper arm
            t=(i+.5)/6; c=E.lerp(S,t); a=-72-22*t+r.uniform(-2,2); feather(bm,c+Vector((dx+.18+.01*i,0,0)),D(a,.10),face,L*ln*(.62-.12*t)*r.uniform(.95,1.05),wd,.10,.03)
        k.add(bm,"Raven",uvax=2,moss=.2)
    P=bez([S,E,W,W+D(a0)*.55],8); k.tube([p+Vector((.12,0,0)) for p in P],lambda t:.30*(1-t*.80)+.02,9,"Raven",moss=.4)
    bm=bmesh.new(); 
    for i in range(34): t=i/33; q=arm(min(t*1.0,.999)); u=(arm(min(.999,t+.02))-arm(max(0,t-.02))).normalized(); feather(bm,q+Vector((.30-.14*t,0,.10)),Vector((-.10,0,-1))+u*.5+Vector((0,r.uniform(-.1,.1),0)),Vector((1,0,.35)),.48,.27,.12,.03)
    k.add(bm,"Raven",uvax=2,moss=.3)
def raven_(k,wings=True,S_=4.45):
    r=k.r; M=Matrix.Scale(S_,4)@Matrix.Translation(Vector((-.02,-.05,.42)))
    c=Clay((-2.6,-2.2,-.12),(2.9,2.2,4.6),.032); bm=scan("eagle",cuts=[((0,-.105,0),(0,-1,0)),((0,.215,0),(0,1,0)),((0,0,-.428),(0,0,-1))]); bmesh.ops.transform(bm,matrix=M,verts=bm.verts); c.mesh(bm,.05)
    hd=M@Vector((.2475,.0225,.45)); d=Vector((.72,.69,-.10)).normalized(); b0=M@Vector((.315,.090,.432)); x=d.cross(Vector((0,0,1))).normalized(); u=x.cross(d)
    c.cap(b0-d*.20+u*.02,b0+d*.34+u*.05,.25,.19,.10); c.cap(b0+d*.30+u*.05,b0+d*.68-u*.01,.192,.105,.05); c.cap(b0+d*.66-u*.0,b0+d*.82-u*.13,.105,.030,.04); c.cap(b0-d*.1-u*.13,b0+d*.62-u*.17,.13,.05,.05)       # a raven's beak: long, heavy, barely hooked
    [c.cap(b0+d*.02+x*q*.17-u*.075,b0+d*.78-u*.10,.022,.018,.03,op="cut") for q in(1,-1)]
    for q in(1,-1): e=b0-d*.28+x*q*.235+u*.10; c.ell(e,(.085,.085,.085),(0,0,0),.05,op="cut"); c.ell(e-x*q*.035,(.075,.075,.075),(0,0,0),.0); c.line([e-d*.18+u*.10-x*q*.02,e+u*.13,e+d*.17+u*.05-x*q*.03],[.02,.035,.02],.06)
    bm=c.out(1,120000); k.add(bm,"Raven",uvax=2,moss=.3); bm=bmesh.new()
    for i in range(26): a=r.uniform(-1.1,1.1); t=r.random(); p=b0-d*(.18+.10*t)-u*(.30+.95*t); side=d*math.cos(a)+x*math.sin(a); feather(bm,p+side*(.20+.10*t),Vector((0,0,-1))+side*.45,side,.42,.13,-.05,.03)      # shaggy throat
    k.add(bm,"Raven",uvax=2,moss=.2)
    if wings:
        for s in(1,-1): wing(k,r,s,(.55,.52,2.85),(-.10,1.30,3.15),(.30,2.05,4.05))
@piece
def Raven():
    """faces +x; stands on the stump of a broken black pillar"""
    k=K(11); r=k.r; k.moss=.35; k.push(X_((0,0,1.05),s=.86)); raven_(k); k.pop()
    k.block(1.95,1.75,.62,(0,.02,-.05),rz=-3,slot="Slate",bev=.035,bite=2,moss=.6); k.block(2.25,2.0,.34,(-.02,0,.56),rz=2,slot="Slate",bev=.04,bite=3,moss=.5); k.lathe([(.95,.89),(.98,1.0),(.90,1.06)],20,slot="Slate",moss=.4)
    k.block(2.5,2.15,.40,(0,0,-.42),rz=1,slot="Slate",bev=.03,bite=2,moss=.8); k.block(2.15,1.95,.9,(0,0,-1.28),slot="Slate",bev=.03,moss=.8)
    k.save("SM_Lm_Raven",rays=12,dist=.8,ground=True,sharp=48)
    shot("raven",[((14,-1,-3),(0,0,3),38),((9,9,-1),(0,0,3),38),((-10,8,2),(0,0,3),38),((5,4,3),(1,.5,4),38)])
@piece
def Crow():
    k=K(12); k.push(X_((0,0,0),s=.125)); raven_(k,False); k.pop(); k.save("SM_Lm_Crow",rays=8,dist=.12,ground=False,sharp=48)
@piece
def Stag():
    """white stone, one foreleg lifted, head turned to whoever comes. nose +x. feet at the top of the plinth, 1.15 up"""
    k=K(21); r=k.r; k.moss=0; c=Clay((-1.7,-.75,-.05),(2.35,1.15,3.5),.0165); K0=.10
    c.ell((.52,0,1.50),(.52,.29,.47),(0,-14,0),.02); c.ell((0,0,1.53),(.72,.30,.375),(0,2,0),.18); c.ell((-.55,0,1.64),(.50,.245,.29),(0,-4,0),.18); c.ell((-.93,0,1.62),(.40,.275,.36),(0,20,0),.18); c.line([(-1.2,0,1.83),(-.8,0,1.95),(-.2,0,1.90),(.3,0,1.96),(.62,0,2.02)],[.06,.09,.07,.09,.08],.15)
    Hd=Matrix.Translation(Vector((1.10,0,2.62)))@R_(38,0,6)@Matrix.Translation(Vector((-1.10,0,-2.62))); h=lambda *p: Hd@(Vector((1.14,0,2.80))+(Vector(p)-Vector((1.14,0,2.80)))*1.13)
    c.line([(.50,0,1.66),(.88,0,1.98),(1.06,0,2.35),(1.12,.01,2.70)],[.36,.30,.215,.165],.16); c.line([(.80,0,1.42),(1.05,0,1.75),(1.22,.02,2.15),(1.22,.05,2.45)],[.15,.19,.15,.07],.12)
    for i in range(30):                                                                                # the ruff, in locks
        a=r.uniform(-1.9,1.9); t=r.random(); q=Vector((.94+.24*t,0,1.62+.78*t)); d=Vector((math.cos(a),math.sin(a)*.95,-.1)); R=.33-.13*t; p=q+d*R*.86; c.cap(p,p+Vector((.02,0,-.20))+d*.05,.042,.010,.035)
    c.ell(h(1.24,0,2.86),(.215,.128,.150),(0,18,38),.10); c.cap(h(1.30,0,2.84),h(1.66,0,2.675),.112,.066,.06); c.ell(h(1.71,0,2.655),(.062,.056,.058),(0,0,38),.04); c.cap(h(1.22,0,2.76),h(1.60,0,2.605),.085,.040,.05); c.line([h(1.28,0,2.98),h(1.45,0,2.875),h(1.64,0,2.745)],[.055,.045,.035],.05)
    for s in(1,-1):
        c.ell(h(1.36,s*.103,2.885),(.040,.026,.034),(0,20,38+s*8),.0); c.cap(h(1.29,s*.10,2.945),h(1.42,s*.095,2.925),.028,.018,.035); c.line([h(1.46,s*.075,2.79),h(1.58,s*.055,2.74)],[.012,.016],.02,op="cut"); c.ell(h(1.725,s*.040,2.665),(.018,.012,.012),(0,0,0),.01,op="cut")
        a_,b_,c_=h(1.12,s*.10,2.96),h(1.03,s*.30,3.03),h(.95,s*.45,3.00); nn=(h(1.2,0,0)-h(0,0,0)).normalized()
        c.line([a_,b_,c_],[.045,.105,.018],.04,flat=(nn,.34)); c.line([a_+nn*.05,b_+nn*.055,c_+nn*.03],[.02,.055,.01],.03,flat=(nn,.5),op="cut")          # ears
        c.line([h(1.17,s*.065,2.97),h(1.14,s*.10,3.06)],[.052,.050],.04)
        c.ell((.50,s*.20,1.50),(.19,.105,.42),(0,-16,0),.10); c.ell((-.92,s*.17,1.42),(.30,.135,.44),(0,-18,0),.12); c.line([(.28,s*.318,1.78),(.27,s*.345,1.45),(.33,s*.30,1.22)],[.005,.030,.005],.16,op="cut"); c.line([(-.56,s*.275,1.72),(-.60,s*.30,1.40),(-.50,s*.27,1.2)],[.005,.028,.005],.16,op="cut")
        c.line([(-.78,s*.20,1.18),(-.98,s*.19,.98),(-1.20,s*.18,.80)],[.145,.095,.060],.07); c.ell((-1.225,s*.18,.80),(.055,.048,.085),(0,24,0),.04); c.line([(-1.20,s*.18,.76),(-1.13,s*.18,.45),(-1.08,s*.18,.21)],[.056,.044,.042],.03); c.ell((-1.07,s*.18,.185),(.056,.052,.060),(0,0,0),.03); c.cap((-1.06,s*.18,.17),(-.98,s*.18,.085),.043,.050,.02); [c.cap((-.975,s*.18+q*.027,.075),(-.92,s*.18+q*.022,.018),.036,.026,.004) for q in(1,-1)]
    s=-1; c.line([(.52,s*.19,1.25),(.56,s*.175,.98),(.60,s*.165,.74)],[.125,.080,.058],.06); c.ell((.615,s*.165,.72),(.060,.054,.075),(0,0,0),.03); c.line([(.615,s*.165,.68),(.615,s*.165,.21)],[.046,.041],.03); c.ell((.615,s*.165,.185),(.053,.050,.058),(0,0,0),.03); c.cap((.62,s*.165,.17),(.69,s*.165,.085),.042,.050,.02); [c.cap((.695,s*.165+q*.027,.075),(.75,s*.165+q*.022,.018),.036,.026,.004) for q in(1,-1)]
    s=1; c.line([(.55,s*.19,1.28),(.80,s*.18,1.16),(1.03,s*.17,1.10)],[.125,.085,.060],.06); c.ell((1.045,s*.17,1.085),(.066,.055,.066),(0,0,0),.03); c.line([(1.05,s*.17,1.05),(.98,s*.17,.78),(.90,s*.17,.63)],[.046,.041,.040],.03); c.ell((.89,s*.17,.615),(.054,.050,.055),(0,0,0),.03); c.cap((.88,s*.17,.60),(.80,s*.17,.535),.042,.050,.02); [c.cap((.79,s*.17+q*.027,.525),(.73,s*.17+q*.022,.475),.036,.026,.004) for q in(1,-1)]
    c.line([(-1.28,0,1.80),(-1.40,0,1.66),(-1.38,0,1.52)],[.07,.075,.02],.06); c.line([(-.7,0,1.33),(-.3,0,1.2),(.2,0,1.10)],[.05,.03,.02],.10)
    bm=c.out(1,150000); k.push(X_((0,0,1.15))); k.add(bm,"Stag",var=.5,uvax=0)
    for s in(1,-1):                                                                                    # antlers, seven points a side
        B=[h(1.14,s*.10,3.05),h(1.07,s*.20,3.24),h(.90,s*.44,3.55),h(.88,s*.66,3.92),h(1.02,s*.74,4.24),h(1.16,s*.68,4.46)]; k.tube(bez(B,6),lambda t:.070*(1-t*.60),9,"Gold",moss=0); k.lathe([(.07,-.025),(.082,0),(.07,.03)],12,h(1.137,s*.104,3.07),slot="Gold",moss=0)
        for a,b,e,R in((.06,(1.30,.17,3.18),(1.42,.20,3.42),.052),(.17,(1.18,.34,3.38),(1.36,.38,3.60),.046),(.42,(1.10,.62,3.72),(1.30,.62,3.95),.048),(.66,(.80,.92,4.06),(.84,1.02,4.34),.044),(.80,(.92,.92,4.38),(.98,.98,4.66),.040),(.86,(1.00,.66,4.50),(.96,.62,4.74),.038)):
            q=bez(B,6); p=q[int(a*(len(q)-1))]; k.tube(bez([p,h(b[0],s*b[1],b[2]),h(e[0],s*e[1],e[2])],5),lambda t,R=R:R*(1-t*.86),7,"Gold",moss=0)
    k.lathe([(.034,0),(.034,.02)],10,h(1.36,.128,2.885),slot="Gold",moss=0,rx=-90,rz=38) if 0 else None
    k.pop()
    # plinth: two steps, a moulded drum block, a chipped corner; candles burned down along it
    k.block(3.9,2.05,.26,(0,0,-.12),rz=1.2,slot="Pale",bev=.03,bite=2,moss=.12); k.rloft(3.0,1.15,[(.18,.12),(.18,.24),(.10,.27),(.10,.33),(.0,.40),(0,.88),(.05,.91),(.12,.98),(.12,1.08),(.06,1.15)],slot="Pale",bev=.012,wear=5,moss=.05)
    for x in(-1.0,0,1.0): k.lathe([(.235,-.03),(.235,.012),(.19,.03),(.17,.012),(.08,.012),(.05,.045),(.01,.05)],20,(x,-.575,.64),slot="Gold",moss=0,rx=90); k.lathe([(.235,-.03),(.235,.012),(.19,.03),(.17,.012),(.08,.012),(.05,.045),(.01,.05)],20,(x,.575,.64),slot="Gold",moss=0,rx=-90)
    for i in range(34): a=r.uniform(-1.85,1.85); s=r.choice([1,1,-1]); candle(k,(a,s*r.uniform(.74,.95),.14),r.uniform(.10,.42),r.uniform(.035,.058),r.random()<.85)
    for i in range(9): candle(k,(r.choice([-1,1])*r.uniform(1.62,1.85),r.uniform(-.7,.7),.14),r.uniform(.10,.36),r.uniform(.035,.055),r.random()<.85)
    k.save("SM_Lm_Stag",rays=12,dist=.5,ground=True,sharp=48)
    shot("stag",[((1.5,11,1.8),(0,0,2.7),38),((9,7,1),(0,0,2.7),38),((4,3.2,4.6),(1.1,.2,3.9),38),((-6,8,2),(0,0,2.7),38)])
@piece
def Candles():
    k=K(31); r=k.r
    for v in range(3):
        k=K(31+v); r=k.r
        for i in range((9,6,12)[v]): a=r.uniform(0,6.28); q=r.random()**.7*(.42,.30,.6)[v]; candle(k,(q*math.cos(a),q*.6*math.sin(a),0),r.uniform(.08,.30)*(1 if v<2 else .8),r.uniform(.03,.055),r.random()<.85)
        for i in range(3): q=.25; k.lathe([(r.uniform(.08,.16),0),(.06,.012),(.01,.016)],9,(r.uniform(-.3,.3),r.uniform(-.2,.2),0),slot="Wax",moss=0)
        k.save("SM_Lm_Candles"+"ABC"[v],rays=8,dist=.2)
main()
