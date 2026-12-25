"""Barrow: what is over your head. Cleft slate, Narrow brick, Burrow old stone and earth, Lych black stone and the gate-house, Shrine white marble, Vein cracked slabs, Shoulder one arch; and the land on top of them"""
import sys; sys.path[:0]=[r"C:\BattleOfGods\Art\map"]; from stone_arch import *
import stone_arch as SA; from stone_arch import _CV,_C,_RR; noise=SA.noise; AR.clear(); ZN=_CV["zone"]; NMS=[str(q) for q in _CV["names"]]; SPN=ED["spans"]
def span(z):
    a=np.array(SPN[z]); s=a[:,0]; ax_=0 if z in("Burrow","Lych","Vein") else 1; Q=np.concatenate([np.array(e["p"]) for e in ED["edges"]]); a[:,2]+=.25
    for i in range(len(a)):
        for c_ in(1,2):
            m=(abs(Q[:,0 if ax_==0 else 1]-a[i,0])<.3)&(abs(Q[:,1 if ax_==0 else 0]-a[i,c_])<.8)
            if m.any(): a[i,c_]=Q[m][:,1 if ax_==0 else 0].mean()
    sm=lambda v: np.convolve(np.r_[[v[0]]*8,v,[v[-1]]*8],np.ones(17)/17,'valid'); lo,hi,f=sm(a[:,1]),sm(a[:,2]),sm(a[:,3]); return lambda t: (float(np.interp(t,s,lo)),float(np.interp(t,s,hi)),float(np.interp(t,s,f)))
def pt(ax,s,l,z): return (s,l,z) if ax==0 else (l,s,z)
def ring(k,ax,s0,s1,S,n,slot="Stone",up=3.25,crown=4.86,out_=1.15,t=.34,rough=.05,pw=1.,lay=0,**a):
    """one ring of a barrel vault between s0 and s1"""
    L=[]
    for s in(s0+.008,s1-.008): lo,hi,f=S(s); L.append(((lo+hi)/2,(hi-lo)/2+out_,f))
    P=lambda q,u,o: pt(ax,(s0+.008,s1-.008)[q],L[q][0]-(L[q][1]+o)*math.copysign(abs(math.cos(u))**pw,math.cos(u)),L[q][2]+up+(crown-up+o)*math.sin(u)**pw)
    of=(.5/n if lay%2 else 0); us=[min(1,max(0,i/n+of)) for i in range(-1,n+1)]; us=sorted(set(us)|{0,1})
    for a0,a1 in zip(us,us[1:]):
        if a1-a0<.2/n: continue
        u0,u1=pi*(a0+.0012),pi*(a1-.0012); o=k.u(-rough,rough*.4); th=t+k.u(0,.1); hx(k,[P(0,u0,o),P(1,u0,o),P(1,u1,o),P(0,u1,o),P(0,u0,th),P(1,u0,th),P(1,u1,th),P(0,u1,th)],slot,**a)
def rib(k,ax,s,S,n,slot="Stone",dep=.7,drop=.24,up=3.25,crown=4.86,out_=1.15,t=.42,post=True,pw=1.,**a):
    """a stronger arch standing on two piers against the banks"""
    lo,hi,f=S(s); c,w=(lo+hi)/2,(hi-lo)/2+out_; pr=.30
    P=lambda q,u,o: pt(ax,s+q,c-(w+o)*math.copysign(abs(math.cos(u))**pw,math.cos(u)),f+up+(crown-up+o)*math.sin(u)**pw)
    u_in=math.acos(min(1,max(0,((w-out_+pr*.0-.02)/w))**(1/pw)))                      # where the pier's face meets the arch
    for i in range(n):
        u0,u1=[u_in*.72+(pi-1.44*u_in)*(i+q)/n for q in(.012,.988)]; e=.05 if i==n//2 else k.u(-.03,.03); d=drop*(1.3 if i==n//2 else 1)+k.u(-.02,.02); hx(k,[P(-dep/2-e,u0,-d),P(dep/2+e,u0,-d),P(dep/2+e,u1,-d),P(-dep/2-e,u1,-d),P(-dep/2-e,u0,t),P(dep/2+e,u0,t),P(dep/2+e,u1,t),P(-dep/2-e,u1,t)],slot,bev=.03,warp=.012,**a)
    if post:
        for sd,edge in((-1,lo),(1,hi)):
            x,y=(s,edge) if ax==0 else (edge,s); zb=G(x-(sd*.4 if ax else 0),y-(sd*.4 if ax==0 else 0)); z=zb-.35; zt=f+up+(crown-up)*.34; m=max(3,round((zt-z)/.62))
            for j in range(m):
                h=(zt-z)/m*1.0; o=(.10 if j==0 else 0)+(.07 if j==m-1 else 0)-k.u(0,.025); face=edge-sd*(.16+o); back=edge+sd*1.35; q=[pt(ax,s+a_,b_,z+(zt-z)*jj/m+(.004 if jj==j else -.006)) for jj in(j,j+1) for a_,b_ in((-dep/2-.05-o,face),(dep/2+.05+o,face),(dep/2+.05+o,back),(-dep/2-.05-o,back))]; hx(k,q,slot,bev=.04,warp=.012,chips=2,**a)
def portal(k,ax,s,face,S,slot="Stone",up=3.25,crown=4.86,out_=1.15,n=13,t=.62,course=.52,name=None,pw=1.,cap="Old",wide=2.4,top=.25,**a):
    """the mouth: an arch of long stones in a wall that runs back into the banks up to the top of the land. face: -1 looks towards lower s"""
    lo,hi,f=S(s); c,w=(lo+hi)/2,(hi-lo)/2+out_-.10; dep=.85; s0=s+face*.05; E=lambda l,z,o: (abs(l-c)/(w+o))**(2/pw)+(max(0,z-f-up)/(crown-up+o))**(2/pw)
    rib(k,ax,s0-face*.18,S,n,slot,dep=1.25,drop=.12,up=up,crown=crown,out_=out_,t=t,post=True,pw=pw,**a); x_=lambda l: (s,l) if ax==0 else (l,s)
    W=w+out_+wide; z=f+1.2; row=0; LT=lambda l: float(land(*x_(l)))+top+.18*math.sin(l*2.1)+.1*math.sin(l*5.3)
    def put(l0,l1,z0,z1,dp=0):
        inn=[E(l,q,.24)<1 or (q<f+up and abs(l-c)<w+.1) for l in(l0,l1,(l0+l1)/2) for q in(z0,z1)]
        if all(inn): return
        if any(inn):
            if dp<2: m=(l0+l1)/2; h=(z0+z1)/2; [put(*q,dp+1) for q in((l0,m,z0,h),(m,l1,z0,h),(l0,m,h,z1),(m,l1,h,z1))]
            return
        if z1>LT((l0+l1)/2)+.3: return
        if abs((l0+l1)/2-c)<(hi-lo)/2+.25 and z1<f+up+.6: return
        o=k.u(-.03,.02); a0,b0=s-face*(dep*.5),s+face*(dep*.12+o); hx(k,[pt(ax,a0,l0+.005,z0+.005),pt(ax,a0,l1-.005,z0+.005),pt(ax,b0,l1-.005,z0+.005),pt(ax,b0,l0+.005,z0+.005),pt(ax,a0,l0+.005,z1-.005),pt(ax,a0,l1-.005,z1-.005),pt(ax,b0,l1-.005,z1-.005),pt(ax,b0,l0+.005,z1-.005)],slot,bev=.025,warp=.012,**a)
    while z<max(LT(c-W),LT(c),LT(c+W))+.2:
        l=c-W-k.u(0,.6); h=course*k.u(.88,1.12)
        while l<c+W: d=k.u(.7,1.35)*course/.52; put(l,l+d,z,z+h); l+=d
        z+=h; row+=1
    l=c-W*.86                                                                    # a coping where the earth begins
    while l<c+W*.86:
        d=k.u(.8,1.5); m=l+d/2; h=k.u(.2,.3)
        if k.r.random()<.8 and E(m,LT(m)+.1,.5)>1: zz=LT(m)+.12; hx(k,[pt(ax,s-face*.62,l+.01,zz),pt(ax,s-face*.62,l+d-.01,zz+LT(l+d)-LT(m)),pt(ax,s+face*.20,l+d-.01,zz+LT(l+d)-LT(m)),pt(ax,s+face*.20,l+.01,zz)]+[pt(ax,s-face*.62,l+.01,zz+h),pt(ax,s-face*.62,l+d-.01,zz+h+LT(l+d)-LT(m)),pt(ax,s+face*.20,l+d-.01,zz+h+LT(l+d)-LT(m)),pt(ax,s+face*.20,l+.01,zz+h)],cap,bev=.05,warp=.02,chips=2)
        l+=d
    if name: lt=f+crown+1.35; x,y=pt(ax,s+face*.17,c,0)[:2]; k.text(name,.62,(x,y,lt),rz=(90*face if ax==0 else (0 if face<0 else 180)),depth=.05,slot="Gild",font=FNT)
def ends(z): a=np.array(SPN[z])[:,0]; return float(a[0]),float(a[-1])
@arch
def RoofCleft(k):
    """slate laid dry: each course reaches further in until one flat stone closes it; a beam every three metres for the bells"""
    S=span("Cleft"); a,b=ends("Cleft"); s=a+.5
    while s<b-.3:
        d=min(k.u(.95,1.5),b-s); d=b-s if b-s-d<.5 else d
        for sd in(-1,1):
            for j in range(5):
                lo,hi,f=S(s+d/2); c,w=(lo+hi)/2,(hi-lo)/2; r0=w+.15-[-.0,.55,1.25,2.05,2.95][j]*(w/4.1); z=f+3.05+j*.36+k.u(-.02,.03); out=w+2.1; o=k.u(-.10,.08); hx(k,[pt(1,s+.01,c+sd*(r0+o),z),pt(1,s+d-.01,c+sd*(r0+o+k.u(-.06,.06)),z),pt(1,s+d-.01,c+sd*out,z),pt(1,s+.01,c+sd*out,z),pt(1,s+.01,c+sd*(r0+o),z+.345),pt(1,s+d-.01,c+sd*(r0+o),z+.345),pt(1,s+d-.01,c+sd*out,z+.345),pt(1,s+.01,c+sd*out,z+.345)],"Stone" if k.r.random()<.75 else "Old",bev=.02,warp=.025,chips=2,big=1.3)
        lo,hi,f=S(s+d/2); c=(lo+hi)/2; k.block(3.4,d-.02,.4,(c+k.u(-.1,.1),s+d/2,f+4.86+k.u(-.02,.04)),rz=k.u(-1.5,1.5),chips=2,warp=.02); s+=d
    y=a+1.6
    while y<b-1: lo,hi,f=S(y); k.block(hi-lo+1.6,.30,.34,((lo+hi)/2,y,f+4.46),rz=k.u(-1,1),slot="Wood",chips=3,bite=2,step=.9); [k.block(.34,.5,.42,(q,y,f+4.05),slot="Old",chips=2) for q in(lo-.15,hi+.15)]; y+=3
    for s_,fc in((a,-1),(b,1)): portal(k,1,s_,fc,S,pw=.62,crown=4.9,up=2.7,course=.40,n=11)
    done(k,"RoofCleft")
@arch
def RoofNarrow(k):
    """a brick barrel on brick ribs, stone at the mouths"""
    S=span("Narrow"); a,b=ends("Narrow"); m=round((b-a-.8)/.42)
    for i in range(m): ring(k,1,a+.4+(b-a-.8)*i/m,a+.4+(b-a-.8)*(i+1)/m,S,30,"Brick",lay=i,rough=.022,t=.2,bev=.014,warp=.004,chips=0 if i%3 else 1,bite=0,step=9)
    for j in range(5): s=a+2.4+(b-a-4.8)*j/4; [rib(k,1,s+q*.19,S,25,"Brick",dep=.36,drop=.20,t=.10,post=q>0 and False) for q in(-1,1)]; rib(k,1,s,S,1,dep=.8,drop=-.3)if 0 else None; lo,hi,f=S(s); [piers(k,1,s,e,sd,f+3.7,"Brick") for sd,e in((-1,lo),(1,hi))]
    for s_,fc in((a,-1),(b,1)): portal(k,1,s_,fc,S,course=.34,n=17,t=.55)
    done(k,"RoofNarrow",rays=6)
def piers(k,ax,s,edge,sd,zt,slot,w=.9):
    x,y=pt(ax,s,edge,0)[:2]; z=G(*pt(ax,s,edge-sd*.4,0)[:2])-.3; n=max(4,round((zt-z)/.23)); h=(zt-z)/n
    k.block(*((w+.2,1.5,.5) if ax==0 else (1.5,w+.2,.5)),pt(ax,s,edge+sd*.53,z),chips=2,bev=.04)
    for j in range(2,n):
        for i in range(3 if j%2 else 2): m=(3 if j%2 else 2); l=w/m; k.block(*((l-.014,1.3,h-.012) if ax==0 else (1.3,l-.014,h-.012)),pt(ax,s-w/2+l*(i+.5),edge+sd*(.52+k.u(-.015,.015)),z+j*h),slot=slot,chips=0,bite=0,bev=.014,step=9,warp=.004)
    k.block(*((w+.22,1.6,.26) if ax==0 else (1.6,w+.22,.26)),pt(ax,s,edge+sd*.5,zt-.02),chips=1,bev=.04)
@arch
def RoofBurrow(k):
    """dolmens in a row under the earth: rough uprights, one great stone across; soil and roots hang between"""
    S=span("Burrow"); a,b=ends("Burrow"); s=a+3.2; far=[]
    while s<b-2:
        lo,hi,f=S(s); c=(lo+hi)/2; zb=f+4.72
        for sd,e in((-1,lo),(1,hi)): g=G(s,e-sd*.4); boulder(k,k.u(1.0,1.35),1.7,zb-g+.75,(s+k.u(-.1,.1),e+sd*.55,(g-.5+zb+.25)/2),rx=sd*k.u(-1,4),ry=k.u(-3,3),slot="Old",sub=3,lump=.12,facet=5)
        boulder(k,k.u(1.3,1.7),hi-lo+3.2,1.05,(s,c,zb+.52),rz=k.u(-3,3),rx=k.u(-1.5,1.5),slot="Old",sub=3,lump=.10,facet=6)
        for j in range(5): sd=k.r.choice([-1,1]); e=hi if sd>0 else lo; boulder(k,k.u(.5,.9),k.u(.5,.8),k.u(.35,.6),(s+k.u(.9,2.4)*k.r.choice([-1,1]),e+sd*.25,G(s,e-sd*.4)+k.u(-.02,.2)),rz=k.u(0,360),facet=3,lump=.12)
        s+=k.u(4.6,5.6)
    bm=bmesh.new(); X=np.arange(a-.1,b+.3,.42); V=[]                       # the soil overhead
    for x in X:
        lo,hi,f=S(x); c,w=(lo+hi)/2,(hi-lo)/2+1.25; L=[]
        for q in np.linspace(-1,1,19): h=f+4.98-.95*abs(q)**5-1.0*max(0,abs(q)-.93)*8+.30*noise.noise(Vector((x*.5,q*2.6,3)))+.13*noise.noise(Vector((x*1.6,q*8,7))); L.append(bm.verts.new((x,c+w*q,h)))
        V.append(L)
    for p,q in zip(V,V[1:]):
        for j in range(18): bm.faces.new((p[j],p[j+1],q[j+1],q[j]))
    k.add(bm,"Soil",moss=.3)
    for s_,fc in((a,-1),(b,1)): portal(k,0,s_,fc,S,slot="Old",course=.62,n=9,t=.8)
    done(k,"RoofBurrow")
@arch
def RoofLych(k):
    """black stone: round arches every three metres, long slabs from arch to arch; the gate-house stands up through the land and swallows the gate"""
    S=span("Lych"); a,b=ends("Lych"); g0,g1=39.72,41.78; xs=[]; x=a+1.6
    while x<b-1: xs.append(x); x+=3.05
    xs=[x for x in xs if not(g0-1.3<x<g1+1.3)]+[g0-.42,g1+.42]; xs.sort()
    for x in xs: rib(k,0,x,S,13,"Stone",dep=.62,drop=.26)
    cuts=[a+.4,*xs,b-.4]
    for p,q in zip(cuts,cuts[1:]):
        if abs((p+q)/2-40.75)<.8: continue
        ring(k,0,p-.02,q+.02,S,11,"Old",rough=.05,t=.3,bev=.02,warp=.02,step=1.3,chips=1)
    for s_,fc in((a,-1),(b,1)): portal(k,0,s_,fc,S,course=.46,n=13)
    lo,hi,f=S(40.75); c=(lo+hi)/2; zt=f+9.75; y0,y1=lo-1.0,hi+1.0                      # the shaft
    for sx,x0 in((-1,g0-.34),(1,g1+.34)): k.ashlar(y1-y0+1.2,.7,zt-(f+4.95),(x0,c,f+4.95),rz=90,course=.46,lw=(.8,1.5),rough=.03,core=False)
    for sd,y in((-1,y0-.0),(1,y1+.0)): k.ashlar(g1-g0+.1,.8,zt-(f+4.4),((g0+g1)/2,y,f+4.4),course=.46,lw=(.6,1.1),core=False)
    for sd,e in((-1,lo),(1,hi)): z=G(40.75,e-sd*.4)-.3; k.ashlar(g1-g0+.9,1.25,f+4.5-z,((g0+g1)/2,e+sd*(.625-.05+.12),z),course=.52,lw=(.8,1.4),core=False); [k.block(.26,.30,f+4.5-z,(xx,e-sd*.02,z),chips=2,bev=.03,slot="Old") for xx in(g0+.12,g1-.12)]
    k.block(1.9,y1-y0-.7,.2,(40.75,c,f+9.3),slot="Dark")
    W=y1-y0+2.6; D=g1-g0+2.9; k.push(X_((40.75,c,0),90)); k.block(W-.5,D-.55,.3,(0,0,zt-.05),slot="Old",chips=3,bite=3)
    for q in np.linspace(-W/2+.3,W/2-.3,9): k.block(.18,D+.5,.2,(q,0,zt+.24),slot="Wood",chips=2)
    tiles(k,W+.3,D+.7,zt+.42,1.75,slot="Slate",moss=1.); gable(k,W-.4,D-.4,zt+.42,1.5,slot="Stone") if 0 else None
    for sd in(-1,1):
        z0=zt+.44; k.prism([(-D/2+.1,0),(D/2-.1,0),(0,1.52)],.24,(sd*(W/2-.35),0,z0),rz=90,slot="Wood",bev=.02); k.prism([(-.34,0),(.34,0),(.34,.5),(0,.86),(-.34,.5)],.06,(sd*(W/2-.21),0,z0+.12),rz=90,slot="Dark",bev=0)
    k.tube([(0,0,zt+2.1),(0,0,zt+3.3)],.05,7,"Iron"); k.lathe([(.05,0),(.14,.08),(.16,.18),(.05,.28)],12,(0,0,zt+2.75),slot="Bronze"); k.prism([(-.7,0),(-.35,.10),(.1,.05),(.55,.28),(.5,.02),(.6,-.16),(.1,-.05),(-.35,-.08)],.03,(0,0,zt+3.32),rz=25,slot="Iron",bev=.004); k.pop()
    done(k,"RoofLych")
@arch
def RoofShrine(k):
    """white marble: a round eye in the middle lets one shaft of day fall on the altar"""
    S=span("Shrine"); a,b=ends("Shrine"); x0,x1=77.5,86.5; cx,cy=82.,-22.9; f=G(82,-26); z=f+4.86; RO=1.75; hx_,hy=(x1-x0)/2+1.25,(b-a)/2+.4; my=(a+b)/2
    n=20                                                                     # rings of coffers that grow square towards the walls
    def at(u,t): r=RO+.32; X,Y=r*math.cos(u),r*math.sin(u); m=max(abs(math.cos(u))/hx_,abs(math.sin(u))/hy); E=(math.cos(u)/m+82-cx,math.sin(u)/m+my-cy); return (cx+X*(1-t)+E[0]*t,cy+Y*(1-t)+E[1]*t)
    for i in range(n):
        for j in range(3):
            t0,t1=[(0,.27),(.27,.61),(.61,1)][j]; u0,u1=2*pi*i/n,2*pi*(i+1)/n; zz=z-.0-j*.05; q=[at(u0,t0),at(u1,t0),at(u1,t1),at(u0,t1)]; c=np.mean(q,0); q_=lambda e,h: [(*(np.array(p)*(1-e)+c*e),h) for p in q]; hx(k,q_(.005,zz+.24)+q_(.005,zz+.5),"Pale",bev=0,chips=0,step=9)
            for e0,e1,h0,h1 in((.0,.17,zz,.30),(.17,.30,zz+.10,.25)):
                A,B=q_(e0+.004,h0),q_(e1,h0)
                for s in range(4): hx(k,[A[s],A[(s+1)%4],B[(s+1)%4],B[s]]+[(p[0],p[1],p[2]+h1) for p in(A[s],A[(s+1)%4],B[(s+1)%4],B[s])],"Pale",bev=.012,chips=0,warp=.003,step=.9,moss=.3)
            c3=(c[0],c[1],zz+.235); [k.prism([(0,0),(.5*w_,.10*w_),(w_,0),(.5*w_,-.10*w_)],.03,c3,rx=0,rz=a_,slot="Gild",bev=0) for w_ in(.15+.07*j,) for a_ in range(0,360,60)]
    for i in range(18): u0,u1=2*pi*(i+.01)/18,2*pi*(i+.99)/18; P=lambda u,r,h:(cx+r*math.cos(u),cy+r*math.sin(u),h); hx(k,[P(u0,RO,z-.14),P(u1,RO,z-.14),P(u1,RO+.42,z-.14),P(u0,RO+.42,z-.14),P(u0,RO,z+.5),P(u1,RO,z+.5),P(u1,RO+.42,z+.5),P(u0,RO+.42,z+.5)],"Pale",bev=.035,chips=1)
    top=float(land(cx,cy))+.55; m=max(3,round((top-z-.4)/.5))                 # the well of light up through the earth
    for j in range(m):
        for i in range(14): u0,u1=[2*pi*(i+q+(j%2)*.5)/14 for q in(.01,.99)]; h0,h1=z+.45+(top-z-.45)*j/m,z+.45+(top-z-.45)*(j+1)/m-.01; o=.03*k.u(-1,1)+(.0 if j<m-1 else -.05); P=lambda u,r,h:(cx+r*math.cos(u),cy+r*math.sin(u),h); hx(k,[P(u0,RO+.05+o,h0),P(u1,RO+.05+o,h0),P(u1,RO+.6,h0),P(u0,RO+.6,h0),P(u0,RO+.05+o,h1),P(u1,RO+.05+o,h1),P(u1,RO+.6,h1),P(u0,RO+.6,h1)],"Pale" if j%2 else "Stone",bev=.03,chips=1)
    for sd,e in((-1,a),(1,b)):                                                # columns against the two banks, a lintel over them; the long sides are open under wide arches
        for x in np.linspace(x0+.9,x1-.9,5):
            g=G(x,e-sd*.4)-.2; k.push(X_((x,e+sd*.30,g))); k.block(1.0,1.0,.42,(0,0,0),slot="Pale",bev=.03,chips=1); k.lathe([(.44,.42),(.46,.50),(.43,.58),(.38,.62),(.375,.7,1),(.36,2.4,1),(.335,z-g-.62,1),(.36,z-g-.58),(.36,z-g-.52),(.50,z-g-.34)],32,slot="Pale",flute=16); k.block(1.05,1.05,.22,(0,0,z-g-.34),slot="Pale",bev=.02,chips=1); k.pop()
        k.block(x1-x0+.6,1.5,.34,(82,e+sd*.55,z-.16),slot="Pale",bev=.03,chips=3,bite=3)
    S2=lambda s:(a-.1,b+.1,G(min(max(s,78),86),-22.5))
    for s_,fc in((x0-.1,-1),(x1+.1,1)): portal(k,0,s_,fc,S2,slot="Pale",cap="Pale",up=2.9,crown=4.95,course=.55,n=15,out_=.6)
    done(k,"RoofShrine"); print("EYE",cx,cy,round(top,2),"r",RO)
@arch
def RoofVein(k):
    """old slabs just over your head, cracked through; the cracks let thin light down"""
    S=span("Vein"); a,b=ends("Vein"); x=a; L=[]; i=0
    while x<b-.2:
        l=min(k.u(1.1,1.9),b-x); l=b-x if b-x-l<.6 else l; lo,hi,f=S(x+l/2); lo-=1.3; hi+=1.3; c=k.r.uniform(.3,.7)*(hi-lo)+lo; gap=(.10 if i%5==2 else .012); L+=[(x+l,)] if i%5==2 else []; sk=k.u(-.35,.35)
        for y0,y1,s0,s1 in((lo,c,0,sk),(c+.02,hi,sk,0)): dz=k.u(-.03,.06); hx(k,[(x+.01,y0+s0*.5,.80+dz),(x+l-gap,y0-s0*.5,.80+dz),(x+l-gap,y1-s1*.5,.80+dz+k.u(-.03,.03)),(x+.01,y1+s1*.5,.80+dz),(x+.01,y0+s0*.5,1.25+dz),(x+l-gap,y0-s0*.5,1.25+dz),(x+l-gap,y1-s1*.5,1.25+dz),(x+.01,y1+s1*.5,1.25+dz)],"Stone" if k.r.random()<.6 else "Old",bev=.03,warp=.03,chips=3,bite=2,big=1.4)
        if i%5==2: k.plain(gap*1.6,(hi-lo)*.8,.03,(x+l-gap/2,(lo+hi)/2,1.24),slot="Glow",bev=0,step=9,var=.2)
        x+=l; i+=1
    x=a+1.2
    while x<b-.6:                                                              # props: squat piers in the banks, a short corbel each side
        lo,hi,f=S(x)
        for sd,e in((-1,lo),(1,hi)): [k.block(.8-.05*j,1.2+.0*j,.62,(x+k.u(-.03,.03),e+sd*(.52-(.0 if j<3 else .22*(j-2))),-2.3+j*.62),slot="Old",chips=2,bite=1,bev=.04) for j in range(5)]
        x+=k.u(3.6,4.8)
    print("CRACKS",[round(q[0],1) for q in L]); done(k,"RoofVein")
@arch
def ArchShoulder(k):
    """a single hammered arch where the ramp climbs out"""
    E=[e for e in ED["edges"] if e["zone"]=="Shoulder"]; P=np.concatenate([np.array(e["p"]) for e in E]); x=24.6; m=abs(P[:,0]-x)<.6; ys=np.sort(P[m][:,1]); lo,hi=float(ys.min()),float(ys.max()); print("shoulder",lo,hi); f=G(x,(lo+hi)/2); S=lambda s:(lo,hi,G(s,(lo+hi)/2)); w=(hi-lo)/2; portal(k,0,x,-1,S,slot="Stone",up=2.2,crown=5.6,out_=.9,n=17,t=.8,course=.6,wide=2.,top=.5); portal(k,0,x+1.0,1,S,slot="Stone",up=2.2,crown=5.6,out_=.9,n=17,t=.8,course=.6,wide=2.,top=.5); done(k,"ArchShoulder")
@arch
def Land(k):
    """the land goes on over the roofs"""
    Z=_CV; n=Z["floor"].shape[0]; rf=(Z["roof"]<90)&(ZN!=NMS.index("Jaw")); d=np.load(BL+r"\stone_roofd.npz")["d"]; J=np.arange(0,n,2); V={}; bm=bmesh.new()
    def v(j,i):
        if (j,i) not in V: x,y=i*_C-_RR,j*_C-_RR; V[j,i]=bm.verts.new((x,y,float(land(x,y))+.10*noise.noise(Vector((x*.4,y*.4,1)))+.03-(.35 if d[j,i]>1.2 else 0)))
        return V[j,i]
    ok=lambda j,i: d[j,i]<1.75 and not (abs(i*_C-_RR-40.75)<1.7 and -40<j*_C-_RR<-29.8) and math.hypot(i*_C-_RR-82,j*_C-_RR+22.9)>1.95 and (np.isnan(Z["floor"][j,i]) or rf[j,i])
    for j in J[:-1]:
        for i in J[:-1]:
            if ok(j,i) and ok(j+2,i) and ok(j,i+2) and ok(j+2,i+2): bm.faces.new((v(j,i),v(j,i+2),v(j+2,i+2),v(j+2,i)))
    k.add(bm,"Mound",moss=0); done(k,"Land",rays=1)
c=lambda x,y,z,X,Y,Z,l=20: ((x,y,z),(X,Y,Z),l)
SEE.update(RoofCleft=[c(-9,-68,2,-9,-50,3),c(-8,-58,2.4,-8.5,-46,3.6)],RoofNarrow=[c(11,-68,1.5,11,-50,3),c(10,-59,1.4,11.5,-46,2.6)],RoofBurrow=[c(-10,-35,2,-30,-35.5,3),c(-22,-34,1.6,-44,-36,2.6)],RoofLych=[c(64,-33,3,45,-35,4.5),c(36,-34,2.2,46,-35,3.6)],RoofShrine=[c(69,-24,2.5,82,-22.5,3),c(78.5,-26.5,1.8,84,-20.5,3.8)],RoofVein=[c(14,-17,0,30,-17.5,-.5),c(26,-17,-.3,45,-17.5,-.3)],ArchShoulder=[c(14,0,3,25,0,3.5),c(33,2,6,24,0,4)])
CTX.update({n:1 for n in AR})
if __name__=="__main__": main()
