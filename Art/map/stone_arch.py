"""Barrow: everything built that is not a cover. Each piece is modelled where it stands (map metres) or, when it repeats, round its own foot. Writes blend/stone_put_<piece>.json"""
import sys; sys.path[:0]=[r"C:\BattleOfGods\Art\map"]; from stone_lib import *; from stone_parts import *; import types
import stone_lib as _sl; _C,_RR=_sl._C,_sl._RR; noise=_sl.noise
ED=json.load(open(r"C:\BattleOfGods\Art\map\blend\stone_edges.json")); BL=r"C:\BattleOfGods\Art\map\blend"; FNT=r"C:\BattleOfGods\Content\UI\Fonts\ProtestStrike.ttf"
AR={}; PUT={}
def arch(f): AR[f.__name__]=f; return f
def place(n,mesh,x,y,z,yaw=0,scale=1,far=0,shadow=True): PUT.setdefault(n,[]).append(dict(mesh=mesh,at=[round(float(x),3),round(float(y),3),round(float(z),3)],yaw=round(float(yaw),1),scale=scale,shadow=shadow,far=far))
def G(x,y): return float(ground(x,y))
def done(k,n,name=None,here=True,rays=8,**a):
    """saves a piece that stands where it was modelled"""
    if not k.P: return
    name=name or "SM_St_"+n; ob=k.save(name,rays=rays,ground=False,**({**dict(world=(0,0),foot=lambda x,y: ground(x,y)),**a} if here else a)); print("ARCH",name,"tris",sum(len(p.vertices)-2 for p in ob.data.polygons)); 
    if here: place(n,name,0,0,0)
    return ob
def hx(k,p,slot="Stone",**a):
    p=[Vector(q) for q in p]
    if (p[1]-p[0]).cross(p[3]-p[0]).dot(p[4]-p[0])<0: p=[p[0],p[3],p[2],p[1],p[4],p[7],p[6],p[5]]
    k.hexa(p,slot,**a)
def boulder(k,sx,sy,sz,at,rz=0,rx=0,ry=0,slot="Stone",sub=2,lump=.16,facet=.0,**a):
    """a stone the river or many hands have rounded; at = its middle"""
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=.5); s=k.u(0,99)
    for v in bm.verts:
        c=v.co*2; m=max(abs(c.x),abs(c.y),abs(c.z)); q=c*(1-.38*(1-m)*0)+c*(.18*(1/m-1)); q*=1+lump*noise.noise(c*1.1+Vector((s,s*.3,-s)))+.05*noise.noise(c*2.7+Vector((s,0,0))); v.co=Vector((q.x*sx/2,q.y*sy/2,q.z*sz/2))
    for _ in range(int(facet)): n=Vector((k.u(-1,1),k.u(-1,1),k.u(-.6,1))).normalized(); cut(bm,Vector((n.x*sx,n.y*sy,n.z*sz))*k.u(.36,.44),n)
    k.add(bm,slot,mat=X_(at,rz,rx,ry),**a)
def oval(k,c,w,z0,rise,t,ax,s,dep,n,slot="Stone",over=0,**a):
    """an arch across a path: c middle, w half width at the spring, ax 0 the path runs along x, 1 along y"""
    P=lambda u,o,q: (lambda l,z:(q,l,z) if ax==0 else (l,q,z))(c+(w+o)*math.cos(u),z0+(rise+o)*math.sin(u))
    for i in range(n):
        u0,u1=pi*(i+.02)/n,pi*(i+.98)/n; big=1.22 if i==n//2 else 1; o=k.u(-.03,.03); e=.05 if big>1 else k.u(-.03,.03); hx(k,[P(u0,o,s-dep/2-e),P(u0,o,s+dep/2+e),P(u1,o,s+dep/2+e),P(u1,o,s-dep/2-e),P(u0,t*big,s-dep/2-e),P(u0,t*big,s+dep/2+e),P(u1,t*big,s+dep/2+e),P(u1,t*big,s-dep/2-e)],slot,bev=.035,warp=.02,**a)

@arch
def Stairs(k):
    """the blue stairs: glazed tiles, white fishes swimming up and down the risers"""
    ys=np.linspace(7.6,16.6,400); hs=np.array([G(-22.5,y) for y in ys]); z0,z1=hs.min(),hs.max(); n=17; F=[float(np.interp(z0+(z1-z0)*(i+.0)/n,np.maximum.accumulate(hs)+np.arange(400)*1e-6,ys)) for i in range(n+1)]; W0,W1=-26.35,-18.65; dz=(z1-z0)/n
    def fish(x,y,z,s,f):
        b=[(-.13,0),(-.08,.042),(0,.055),(.08,.036),(.125,.004),(.08,-.034),(0,-.05),(-.08,-.038)]; t=[(-.11,0),(-.185,.055),(-.165,0),(-.185,-.055)]
        for P in(b,t): k.prism([(q[0]*s*f,q[1]*s) for q in (P if f>0 else P[::-1])],.014,(x,y-.012,z),slot="Fish",bev=.003,step=9,moss=.15)
        k.prism([(-.02*s*f,.05*s),(.03*s*f,.05*s),(-.03*s*f,.085*s)][::(1 if f>0 else -1)],.012,(x,y-.011,z),slot="Fish",bev=0,step=9); k.lathe([(.009*s,0),(.004,.006)],7,(x+.075*s*f,y-.019,z+.008*s),rx=90,slot="Glaze",moss=0)
    for i in range(n):
        y0,y1=F[i],F[i+1]; zt=z0+dz*(i+1); y1=max(y1,y0+.2); x=W0
        while x<W1-.01:
            l=k.u(.8,1.5); e=W1 if W1-x-l<.6 else x+l; wear=.018*math.exp(-((x+l/2+22.5)/1.6)**2); hx(k,[(x+.005,y0-.035,zt-.075),(e-.005,y0-.035,zt-.075),(e-.005,y1+.06,zt-.075),(x+.005,y1+.06,zt-.075),(x+.005,y0-.035,zt-.028-wear),(e-.005,y0-.035,zt-.028-wear),(e-.005,y1+.06,zt+.006),(x+.005,y1+.06,zt+.006)],"Pale",bev=.014,warp=.003,step=1.,moss=.35); x=e
        k.plain(W1-W0,.10,dz-.01,((W0+W1)/2,y0+.07,zt-dz-.06),slot="Stone",step=9); u=.335; x=W0+.02; j=0
        while x<W1-.1:
            if k.r.random()>.03:
                k.plain(u-.012,.03,dz-.075,(x+u/2,y0+.008,zt-dz+.0),slot="Glaze",bev=.006,warp=.002,step=9,moss=.3,var=k.r.random())
                if (j+i)%2==0 and k.r.random()>.06: fish(x+u/2,y0-.008,zt-dz*.5-.035,1.0,1 if i%2 else -1)
            x+=u; j+=1
    for s,x in((-1,W0-.05),(1,W1+.05)):                                # stringers of whole stones, a carp's head at the foot of each
        y=7.7
        while y<16.4: l=k.u(.9,1.5); a,b=G(-22.5,y),G(-22.5,y+l); hx(k,[(x-.24,y+.01,a-.3),(x+.24,y+.01,a-.3),(x+.24,y+l-.01,b-.3),(x-.24,y+l-.01,b-.3),(x-.24,y+.01,a+.36),(x+.24,y+.01,a+.36),(x+.24,y+l-.01,b+.36),(x-.24,y+l-.01,b+.36)],bev=.035,warp=.02); y+=l
    done(k,"Stairs",zone=(-22.5,12),world=None)
@arch
def Cairn(k):
    """round stones, eleven metres, a fire on top"""
    X0,Y0=0,86.5; b=min(float(land(X0+a,Y0+c)) for a in(-2.5,0,2.5) for c in(-2.2,0,2.2))-.5; H=11.; z=b; i=0; R0=lambda t: 3.0*(1-t)**1.05+.85*t+.16*math.sin(t*8)
    while z<b+H-.4:
        t=(z-b)/H; r=R0(t); h=(.98-.42*t)*k.u(.9,1.1); n=max(5,round(2*pi*r/(1.25-.45*t))); off=k.u(0,1)
        for j in range(n): a=2*pi*(j+off+k.u(-.12,.12))/n; l=2*pi*r/n*k.u(1.02,1.22); boulder(k,h*k.u(1.0,1.35),l,h*k.u(1.12,1.3),(X0+(r-.35*h)*math.cos(a),Y0+(r-.35*h)*math.sin(a),z+h/2+k.u(-.06,.06)),rz=math.degrees(a),rx=k.u(-9,9),ry=k.u(-9,9),slot="Stone" if k.r.random()<.8 else "Pale",facet=k.r.choice([0,0,1,2]))
        if r>.9: k.lathe([(r-.45*h,z),(r-.45*h,z+h)],14,(X0,Y0,0),slot="Dark",moss=0)
        z+=h*.86; i+=1
    zt=z+.1; k.lathe([(1.15,zt-.25),(1.25,zt-.1),(1.2,zt+.05),(.3,zt+.06)],18,(X0,Y0,0),slot="Old"); k.lathe([(.34,zt),(.42,zt+.08),(.30,zt+.22),(.62,zt+.42),(1.12,zt+.74),(1.26,zt+.98),(1.30,zt+1.0),(1.22,zt+1.03),(1.05,zt+.84),(.3,zt+.72)],28,(X0,Y0,0),slot="Bronze",moss=.3)
    for j in range(3): a=2*pi*j/3+.4; k.tube([(X0+q*math.cos(a),Y0+q*math.sin(a),zt+h) for q,h in((.62,.02),(.9,.28),(.86,.55))],.05,7,"Bronze")
    for j in range(9): a=k.u(0,6.3); k.tube([(X0+.8*math.cos(a),Y0+.8*math.sin(a),zt+.86),(X0-.3*math.cos(a),Y0-.3*math.sin(a),zt+1.42+k.u(-.1,.1))],.085,6,"Wood2",moss=0)
    for j in range(13): a=2*pi*j/13+k.u(-.2,.2); q=k.u(.05,.75); s=k.u(.8,1.35)*(1.25-q); k.lathe([(.05*s,0),(.26*s,.28*s),(.29*s,.55*s),(.17*s,1.0*s),(.07*s,1.45*s),(.004,1.85*s)],9,(X0+q*math.cos(a),Y0+q*math.sin(a),zt+.86),rx=k.u(-9,9),ry=k.u(-9,9),slot="Fire",moss=np.repeat([.0,.18,.38,.62,.85,1.],9),var=k.u(0,1))
    print("FIRE",X0,Y0,round(zt+1.6,2)); done(k,"Cairn",foot=lambda x,y: np.full(len(x),b+.4))
@arch
def Bridge(k):
    """red lacquered planks on stone arches, bronze caps on the posts"""
    y0,y1=-21.7,-12.8; y=y0; X=3.5
    while y<y1-.05:
        w=min(k.u(.24,.34),y1-y); a=k.u(-.04,.05); k.plain(2*X+.36+a,w-.016,.085,(k.u(-.03,.03),y+w/2,-.082+k.u(-.004,.012)),rz=k.u(-.25,.25),slot="PaintRed" if k.r.random()<.86 else "Wood2",bev=.012,warp=.004,step=.9,moss=.12); y+=w
    for x in(-3.2,-1.1,1.1,3.2): k.block(.30,y1-y0,.30,(x,(y0+y1)/2,-.38),slot="Wood",chips=2)
    for s in(-1,1):
        x=s*3.52; k.block(.20,y1-y0-.1,.24,(x,(y0+y1)/2,.02),slot="PaintRed",bev=.03,chips=2,step=.6,moss=.1); xo=s*3.80
        for i in range(6):
            yy=y0+.35+i*(y1-y0-.7)/5; e=i in(0,5); h=1.75 if e else 1.02; k.block(.26 if e else .20,.26 if e else .20,h+1.1,(xo,yy,-1.1),slot="PaintRed",bev=.025,chips=1,moss=.15); c=1.35 if e else 1; k.lathe([(.13*c,0),(.165*c,.02),(.165*c,.07),(.10*c,.10),(.09*c,.13),(.15*c,.22),(.155*c,.29),(.10*c,.39),(.03*c,.46),(.004,.52)],16,(xo,yy,h-.01),slot="Bronze",moss=.3); [k.lathe([(.02,0),(.05,.0),(.04,.03),(.004,.04)],8,(xo+s*(.13 if e else .10),yy,z),rx=0,ry=90*s,slot="Bronze") for z in(.1,-.35)]
        # stone below: three low arches over the water
        c0=[-20.2,-17.25,-14.3]; r=1.12; zf=-1.55
        for c in c0:
            m=lambda u,o,q: (q,c+(r+o)*math.cos(u),zf+(r-.05+o)*math.sin(u)*.92)
            for i in range(9): u0,u1=pi*(i+.03)/9,pi*(i+.97)/9; t=.30 if i!=4 else .36; hx(k,[m(u0,0,s*3.15),m(u0,0,s*3.68),m(u1,0,s*3.68),m(u1,0,s*3.15),m(u0,t,s*3.15),m(u0,t,s*3.68),m(u1,t,s*3.68),m(u1,t,s*3.15)],"Stone",bev=.025)
        for yy in(-21.7,-18.72,-15.78,-12.8):
            for j in range(3): k.block(.62,.78 if yy in(-18.72,-15.78) else .7,.42,(s*3.4,yy,-2.35+j*.40),chips=2)
            if yy in(-18.72,-15.78): k.prism([(-.36,0),(.36,0),(0,.55)],1.05,(s*3.7,yy,-1.82),rx=0,rz=-90*s,bev=.04)
        for yy in(-21.55,-18.72,-15.78,-12.95): k.block(.5,.75,.62,(s*3.42,yy,-1.02),chips=2,bite=2)
    done(k,"Bridge")
@arch
def Quay(k):
    """the dressed edge where the garden drops two metres into the stream, and the red dark cut of the Vein"""
    H=np.load(r"C:\BattleOfGods\Art\map\fields.npz")["floor"]; C,R=_C,_RR; n=H.shape[0]; W=~np.isnan(H); seg=[]
    for ax in(0,1):
        a=H; b=np.roll(H,-1,ax); m=W&np.roll(W,-1,ax)&(abs(np.nan_to_num(a)-np.nan_to_num(b))>.85); j,i=np.where(m)
        for q,p in zip(j,i): lo=min(a[q,p],b[q,p]); hi=max(a[q,p],b[q,p]); x,y=p*C-R,q*C-R; seg.append((ax,x+(C/2 if ax==1 else 0),y+(C/2 if ax==0 else 0),float(lo),float(hi),1 if a[q,p]<b[q,p] else -1))
    runs={}
    for s in seg:
        if abs(s[1])<3.9 and -22<s[2]<-12.5: continue                    # the bridge has its own
        runs.setdefault((s[0],round(s[2] if s[0]==0 else s[1],2),s[5]),[]).append(s)
    m=0
    for (ax,c,up_),L in runs.items():
        L.sort(key=lambda s:s[1] if ax==0 else s[2]); v=[s[1] if ax==0 else s[2] for s in L]; st=0
        for e in range(1,len(v)+1):
            if e<len(v) and v[e]-v[e-1]<.3: continue
            A,B=v[st]-C/2,v[e-1]+C/2; q=L[st:e]; st=e
            if B-A<.4: continue
            lo=lambda t: float(np.interp(t,[s[1] if ax==0 else s[2] for s in q],[s[3] for s in q])); hi=lambda t: float(np.interp(t,[s[1] if ax==0 else s[2] for s in q],[s[4] for s in q])); t=A; k.push(Matrix.Identity(4)); m+=1
            for row in range(4):
                t=A-(.35 if row%2 else 0)
                while t<B-.02:
                    l=k.u(.7,1.45) if row<3 else k.u(.9,1.7); a,b=max(t,A),min(t+l,B); b=B if B-b<.35 else b; t=b; g=lo((a+b)/2); h=hi((a+b)/2); dz=(h-g+.35-.17)/3; z0=(g-.35+dz*row) if row<3 else h-.17; z1=z0+(dz if row<3 else .185); o=k.u(-.03,.02)+(.07 if row==3 else 0); f=c-up_*(.10+o); bk=c+up_*.42
                    P=lambda t_,d_,z: (t_,d_,z) if ax==0 else (d_,t_,z); hx(k,[P(a+.008,f,z0+.006),P(b-.008,f,z0+.006),P(b-.008,bk,z0+.006),P(a+.008,bk,z0+.006),P(a+.008,f,z1-.006),P(b-.008,f,z1-.006),P(b-.008,bk,z1-.006),P(a+.008,bk,z1-.006)],"Stone" if row<3 else "Old",bev=.03,warp=.012,chips=2)
            k.pop()
    print("quays",m); done(k,"Quay")
# --- the two gates: closed they fill their frame, round their own foot, long side along y
def rivet(k,at,rz=0,r=.05,s="GBronze"): k.lathe([(r*1.2,0),(r*1.15,r*.25),(r*.8,r*.7),(r*.3,r*.95),(.004,r)],10,at,rz=rz,rx=0,ry=90,slot=s,moss=0)
def strap(k,y0,y1,z,h,x,sl="GBronze",step=.55):
    for s in(-1,1):
        k.block(.07,y1-y0,h,(s*x,(y0+y1)/2,z),slot=sl,chips=1,bite=1,bev=.012,step=1.2); n=int((y1-y0)/step)
        for i in range(n): k.push(X_((s*(x+.03),y0+(i+.5)*(y1-y0)/n,z+h/2),0 if s>0 else 180)); rivet(k,(0,0,0),s=sl,r=.055); k.pop()
def tooth(k,y,z,h,r,down,brk=None,seg=18):
    pr=[(.86,0),(.98,.06),(1.0,.2),(.93,.42),(.78,.62),(.55,.80),(.30,.93),(.10,.995),(.004,1.0)]; pr=[(a*r*(1+k.u(-.015,.015)),b*h) for a,b in pr]; a=k.u(0,60)
    k.push(X_((0,y,z),rx=180 if down else 0)@X_(rz=90)); k.lathe(pr,seg,slot="GStone",squash=.92,breaks=brk or (),bev=.0); k.pop()
def jaw(k,ys,lowh=3.2,uph=3.4):
    pass
@arch
def JawGate(k):
    W=9.; k.plain(.42,W-.06,4.94,(0,0,.03),slot="GIron",step=1.,moss=.2); n=8; u=W/n; k.moss=.35
    for i in range(n): tooth(k,-W/2+u*(i+.5),4.7,3.55+k.u(-.15,.1),u*.52,True)
    for i in range(n+1): y=-W/2+u*i; y=min(max(y,-W/2+.30),W/2-.30); tooth(k,y,.12,2.75+k.u(-.2,.15),u*(.5 if 0<i<n else .30),False)
    k.block(1.30,W,.52,(0,0,4.48),slot="GStone",bev=.05,chips=3,bite=4,step=.8); strap(k,-W/2+.03,W/2-.03,4.60,.26,.66); k.block(1.24,W,.36,(0,0,0),slot="GStone",bev=.05,chips=3,bite=4,step=.8); strap(k,-W/2+.03,W/2-.03,.08,.20,.63)
    for z,h in((2.08,.24),(3.30,.20)):                                   # bands forged round the teeth
        for s in(-1,1):
            Y=np.linspace(-W/2+.04,W/2-.04,65); bm=bmesh.new(); L=[]
            for y in Y: q=(y+W/2)/u; e=.40+.17*abs(math.cos(pi*(q+.5)))**.7*(1 if z>2.6 else .9)+.02; L.append([bm.verts.new((s*(e+o),y,zz)) for o,zz in((0,z),(.07,z+.02),(.07,z+h-.02),(0,z+h))])
            for a,b in zip(L,L[1:]):
                for j in range(4): bm.faces.new((a[j],a[(j+1)%4],b[(j+1)%4],b[j]))
            bmesh.ops.recalc_face_normals(bm,faces=bm.faces); k.add(bm,"GBronze",moss=.2)
            for i in range(n): k.push(X_((s*.63,-W/2+u*(i+.5),z+h/2),0 if s>0 else 180)); rivet(k,(0,0,0),r=.075); k.pop()
    for s in(-1,1): k.push(X_((s*.66,0,4.62),0 if s>0 else 180)); k.lathe([(.42,0),(.44,.05),(.36,.10),(.30,.08),(.12,.16),(.004,.18)],28,ry=90,slot="GBronze",moss=.2); k.pop(); [k.tube([(s*(.70+.05*math.sin(t*5)),y+.05*math.sin(t*9),4.9-t*.0) for t in(0,1)],.03,6,"GIron") for y in()]
    done(k,"JawGate","SM_JawGate",here=False,rays=12)
@arch
def JawGate_Broken(k):
    W=9.; u=W/8
    for s in(-1,1):
        tooth(k,s*(W/2-.30),.12,2.9,.36,False,brk=[((0,0,1.7),(.5*s,.3,1))]); tooth(k,s*(W/2-.52),4.95,2.5,.5,True,brk=[((0,0,1.5),(.3,.5*s,1))]); k.block(1.25,.95,.34,(0,s*(W/2-.48),0),slot="GStone",chips=4,bite=3,big=2,bev=.05); k.block(1.28,.8,.5,(0,s*(W/2-.4),4.5),slot="GStone",chips=5,bite=3,big=2.4,bev=.05)
        k.tube([(.66,s*(W/2-.05),4.72),(.70,s*(W/2-.7),4.66),(.92,s*(W/2-1.15),4.3),(1.0,s*(W/2-1.2),3.8)],lambda t:.06*(1-.4*t),4,"GBronze"); k.tube([(-.64,s*(W/2-.05),.2),(-.70,s*(W/2-.6),.22),(-1.0,s*(W/2-.95),.30)],.06,4,"GBronze")
    for i in range(26): y=k.u(-4.3,4.3); q=k.u(.10,.30); k.block(q*1.5,q,min(.26,q*.8),(k.u(-1.1,1.1),y,-.03),rz=k.u(0,360),rx=k.u(-14,14),slot="GStone",chips=3,bev=.02,step=9)
    done(k,"JawGate_Broken","SM_JawGate_Broken",here=False)
def oak(k,y0,y1,z0,z1,x,low=None,top=None):
    y=y0
    while y<y1-.02: w=min(k.u(.30,.46),y1-y); w=y1-y if y1-y-w<.14 else w; h1=top(y+w/2) if top else z1; h0=low(y+w/2) if low else z0; k.block(.13,w-.014,h1-h0,(x+k.u(-.015,.015),y+w/2,h0),slot="GWood",chips=k.r.choice([0,1,2]),bite=k.r.choice([0,1]),bev=.014,step=.9,warp=.006); y+=w
@arch
def LychGate(k):
    W=6.5; H=4.6; k.plain(.60,W-.1,H-.1,(0,0,.05),slot="GIron",step=2)
    for s in(-1,1):
        oak(k,-W/2,W/2,.0,H-.02,s*.42)
        for z in(.22,1.62,3.02,4.12): k.block(.20,W-.06,.30,(s*.56,0,z),slot="GWood",chips=2,bite=2,bev=.03,step=.9)
        for y in(-W/2+.17,0,W/2-.17): k.block(.24,.34,H,(s*.60,y,0),slot="GWood",chips=2,bite=2,bev=.035,step=.9)
        for a,b in((-1,0),(1,0)):                                         # braces
            for z in(.55,1.95,): L=math.hypot(W/2-.5,1.05); k.push(X_((s*.55,a*W/4,z+.54),rx=a*math.degrees(math.atan2(1.05,W/2-.5)))); k.block(.14,L-.1,.20,(0,0,-.1),slot="GWood",chips=2,bev=.02); k.pop()
        for z in(.33,1.73,3.13,4.22): k.push(X_()); [k.block(.05,1.5,.11,(s*.68,q*(W/2-.85),z),slot="GIron",chips=1,bev=.01) for q in(-1,1)]; [ (k.push(X_((s*.70,q*(W/2-.25-i*.36),z+.055),0 if s>0 else 180)),rivet(k,(0,0,0),r=.045,s="GIron"),k.pop()) for q in(-1,1) for i in range(4)]; [k.tube([(s*.69,q*(W/2-1.6),z+.055),(s*.69,q*(W/2-1.85),z+.16),(s*.69,q*(W/2-1.75),z+.24)],lambda t:.035*(1-.6*t),6,"GIron") for q in(-1,1)]; k.pop()
        for y in(-1.0,1.0): k.push(X_((s*.52,y,2.6),0 if s>0 else 180)); k.lathe([(.15,0),(.15,.03),(.07,.06),(.05,.12)],16,ry=90,slot="GIron"); k.tube([(.12+.02*math.cos(t),.19*math.sin(t),-.16+.19*math.cos(t)) for t in np.linspace(0,2*pi,17)],.024,7,"GIron"); k.pop()
        for y in np.arange(-W/2+.6,W/2-.3,.62):
            for z in(1.25,2.62,3.7): k.push(X_((s*.485,y+k.u(-.02,.02),z),0 if s>0 else 180)); k.prism([(-.05,0),(0,-.05),(.05,0),(0,.05)],.05,rz=90,slot="GIron",bev=.012); k.pop()
    done(k,"LychGate","SM_LychGate",here=False,rays=12)
@arch
def LychGate_Broken(k):
    W=6.5; H=4.6
    for s in(-1,1):
        k.block(.40,.34,H*.94,(0,s*(W/2-.17),0),slot="GWood",chips=3,bite=3,big=1.6,bev=.035); q=(W/2-.95) if s>0 else -W/2; oak(k,q,q+.95,0,H,.0,top=lambda y: H*(.35+.55*abs(y)/(W/2))**1.6*k.u(.82,1.05)*1.05)
        for z in(.3,1.7,3.1): k.block(.26,.8,.24,(.12,s*(W/2-.42),z),rx=s*k.u(-9,4),slot="GWood",chips=4,big=2,bev=.02); k.tube([(.28,s*(W/2-.05),z+.1),(.31,s*(W/2-.8),z+.08),(.5,s*(W/2-1.15),z-.12)],lambda t:.045*(1-.5*t),4,"GIron")
    for i in range(20): y=k.u(-3.0,3.0); k.block(k.u(.4,1.1),k.u(.08,.16),.07,(k.u(-1,1),y,.01),rz=k.u(0,360),rx=k.u(-6,6),ry=k.u(-7,7),slot="GWood",chips=3,big=1.6,bev=.01,step=9)
    done(k,"LychGate_Broken","SM_LychGate_Broken",here=False)
@arch
def GateBits(k):
    for i in range(1,5):
        k=K(90+i)
        if i==1: k.push(X_((0,0,-.55))); k.lathe([(.36,0),(.40,.2),(.34,.55),(.20,.9),(.04,1.12),(.004,1.14)],14,slot="GStone",squash=.9,breaks=[((0,0,.18),(.4,.2,-1))]); k.pop()
        if i==2: k.block(.75,.62,.5,(0,0,-.25),slot="GStone",chips=5,bite=3,big=2.5,bev=.04); k.block(.80,.08,.16,(0,.33,-.08),slot="GBronze",chips=2); [k.push(X_((q,.37,0),90)) or rivet(k,(0,0,0)) or k.pop() for q in(-.2,.2)]
        if i==3: [k.block(1.5+k.u(-.3,.1),.17,.12,(k.u(-.1,.1),-.17+.175*j,-.06),rz=k.u(-3,3),slot="GWood",chips=5,big=2.2,bev=.012) for j in range(3)]; k.block(.12,.56,.06,(.2,0,.06),slot="GIron",chips=2)
        if i==4: k.tube([(-.55,0,.0),(-.3,.02,.10),(0,0,.08),(.25,-.04,-.05),(.5,.02,-.02)],.055,4,"GIron"); [k.lathe([(.04,0),(.035,.03),(.004,.04)],8,(x,0,.13),slot="GIron") for x in(-.28,0)]
        done(k,"GateBit",f"SM_GateBit{i}",here=False)
@arch
def Chain(k):
    """origin: the handle. The arm at the top reaches along +x into the wall"""
    k.tube([(0,.19*math.sin(t),-.0+.19*math.cos(t)) for t in np.linspace(0,2*pi,25)],lambda t:.030+.012*abs(math.cos(t*pi)),9,"GBronze"); k.lathe([(.035,.17),(.06,.20),(.05,.26),(.035,.30)],12,slot="GBronze"); k.lathe([(.004,-.36),(.06,-.33),(.085,-.27),(.06,-.21),(.03,-.18)],14,slot="GBronze")
    z=.33; i=0
    while z<2.42:
        a=.048; h=.075; P=[(a*math.cos(t),0,z+h*math.sin(t)+(.0)) for t in np.linspace(0,2*pi,13)]; k.push(X_(rz=90*(i%2)+k.u(-8,8))); k.tube(P,.0145,6,"GIron",moss=.2); k.pop(); z+=.118; i+=1
    k.block(.95,.12,.12,(.40,0,2.46),slot="GIron",chips=1,bev=.02); k.tube([(.05,0,2.46),(.45,0,2.30),(.80,0,1.98)],.028,7,"GIron"); k.block(.10,.36,.75,(.84,0,1.92),slot="GStone",chips=2,bite=2,bev=.03); k.lathe([(.07,-.05),(.07,.05)],12,(0,0,2.46),rx=90,slot="GIron")
    done(k,"Chain","SM_Chain",here=False,rays=12)
    for x,y,yaw in((3.4,26.2,90),(8.2,17.9,-90),(37.6,-31.9,90),(43.8,-37.6,-90)): place("Chain","SM_Chain",x,y,G(x,y)+1.9,yaw)
def rim(zone,off=.5,step=1.,top=False):
    """points along the walkable edge of an area, a little inside it, with the direction to the middle"""
    o=[]
    for e in ED["edges"]:
        if e["zone"]!=zone: continue
        p,n,h=np.array(e["p"]),np.array(e["n"]),np.array(e["h"]); m=max(1,int(step/.25)); q=p+n*off
        for i in range(0,len(p),m): o.append((*q[i],*n[i],h[i]))
    return o
_CV={q:v for q,v in np.load(r"C:\BattleOfGods\Art\map\fields.npz").items()}
def clear(x,y,r=1.0):
    j,i=int(round((y+_RR)/_C)),int(round((x+_RR)/_C)); m=int(r/_C); return not (_CV["cover"][j-m:j+m+1,i-m:i+m+1]>0).any()
@arch
def Pots(k0):
    """pots with soil. 1 to 3 terracotta (only among the vines), 4 to 6 stone"""
    D={1:("pot",.62,"Terra","TerraDark"),2:("krater",.78,"Terra","TerraDark"),3:("pithos",.95,"Terra","TerraDark"),4:("pot",.60,"Pale",None),5:("krater",.82,"Stone",None),6:("bowl",.55,"Old",None)}; rad={}
    for i,(kd,h,sl,b) in D.items():
        k=K(300+i)
        if i>=4: k.rloft(h*.72,h*.72,[(0,0),(0,.07),(-.05,.09)],slot=sl); k.push(X_((0,0,.08)))
        jar(k,h if kd!="bowl" else .9,(0,0,0),kd,rz=20,slot=sl,band=b,soil=True,seg=28)
        if i>=4: k.pop()
        r=max(p[0][:,0].max() for p in k.P if p[3]==sl); so=[p[0] for p in k.P if p[3]=="Soil"]; rad[i]=(r,float(max(q[:,2].max() for q in so)),float(max(q[:,0].max() for q in so))); done(k,"Pot",f"SM_Pot{i}",here=False,rays=14)
    r=random.Random(4); P=[]; spots=dict(Trellis=((1,2,3),9,3.),Shrine=((4,),5,2),Landing=((5,),4,5),Lee=((5,6),7,6),Basin=((6,5),7,6),Hip=((6,),3,8),Orchard=((5,),4,6),Elbow=((6,),3,5),Eye=((4,),2,5)); used=[]; PP=[q["at"][:2] for q in json.load(open(r"C:\BattleOfGods\Art\map\out\plants.json")) if "Pot" in q["mesh"] or "Drift" in q["mesh"]]
    for z,(ks,n,sp) in spots.items():
        c=[q for q in rim(z,.46,.5) if clear(q[0],q[1],1.1) and not any(math.hypot(q[0]-a,q[1]-b)<1.7 for a,b in PP)]; r.shuffle(c); m=0
        for q in c:
            if m>=n: break
            if any(math.hypot(q[0]-a,q[1]-b)<sp for a,b in used): continue
            grp=r.choice([1,2,3]) if z=="Trellis" else r.choice([1,1,2])
            for g in range(grp):
                i=r.choice(ks); s=r.uniform(.85,1.15); t=(-q[3],q[2]); R_0=rad[i][0]*s; x,y=q[0]+t[0]*g*.78+q[2]*(R_0-.42),q[1]+t[1]*g*.78+q[3]*(R_0-.42); zz=G(x,y)-.03; place("Pot",f"SM_Pot{i}",x,y,zz,r.uniform(0,360),round(s,2),far=70); P.append([round(x,3),round(y,3),round(zz+rad[i][1]*s,3),round(rad[i][2]*s,3)])
            used.append((q[0],q[1])); m+=1
    json.dump(P,open(r"C:\BattleOfGods\Art\map\out\pots.json","w")); print("pots",len(P))
def main():
    a=sys.argv[sys.argv.index("--")+1:]; N=[n for i,n in enumerate(AR) if i%int(a[1])==int(a[0])] if a[0].isdigit() else a
    for n in N:
        reset(); SCANS.clear(); PUT.clear(); k=K(sum(map(ord,n)))
        try: AR[n](k)
        except Exception: import traceback; print("BROKE",n,traceback.format_exc()[-900:]); continue
        for q,L in PUT.items(): json.dump(L,open(BL+rf"\stone_put_{q}.json","w"))
        V=np.array([ob.matrix_world@Vector(c) for ob in bpy.data.objects if ob.type=="MESH" for c in ob.bound_box]); lo,hi=V.min(0),V.max(0); c=(lo+hi)/2; s=max(hi-lo); (n in CTX and context(lo,hi)); look(BL+rf"\ar_{n}_%d.png",SEE.get(n) or [((c[0]+s*.75,c[1]-s*.95,c[2]+s*.42),tuple(c),32),((c[0]-s*.95,c[1]+s*.6,c[2]+s*.3),tuple(c),32)],(960,640))
SEE={}; CTX={}
def context(lo,hi):
    for n,cc in(("Bank",(.42,.36,.28)),("Floor",(.36,.42,.24))):
        z=np.load(BL+rf"\SM_B_{n}.npz"); V,F=z["V"],z["F"]; m=((V[:,:2]>lo[:2]-14)&(V[:,:2]<hi[:2]+14)).all(1); F=F[m[F].all(1)]; u,i=np.unique(F,return_inverse=True); me=bpy.data.meshes.new(n); me.from_pydata(V[u].tolist(),[],i.reshape(F.shape).tolist()); me.materials.append(mat("Ctx"+n,cc)); bpy.context.scene.collection.objects.link(bpy.data.objects.new(n,me))
if __name__=="__main__": main()
