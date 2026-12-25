"""trees, bushes, hedges, vine rows, root walls"""
from plants_lib import *
import sys
def sph(r,n): v=nz(r.normal(size=(n,3))); return v
def crown(m,puffs,L,W,dark,light,dens=1.25,tpl=OVAL,core=.86,A=.16,down=.25,zr=None,bloom=None,corecol=None,jit=.16,flat=.35,upn=.25,cseg=(7,10),sat=2):
    """lumpy masses clad in leaves; shading normals follow the mass so it reads as big soft shapes"""
    r=m.r
    if sat:
        ex=[]
        for c,q in puffs:
            q=np.broadcast_to(np.asarray(q,float),3); c=np.asarray(c,float); o=nz(c-np.mean([p[0] for p in puffs],0)+1e-3)
            for _ in range(sat): d=nz(nz(r.normal(size=3))*c3(1,1,.8)+o*.75+c3(0,0,.35)); f=r.uniform(.36,.55); ex.append((c+d*q*.80,q*f))
        puffs=list(puffs)+ex
    C=np.array([p[0] for p in puffs],float); R=np.array([np.broadcast_to(p[1],3) for p in puffs],float); mid=(C*R.prod(1)[:,None]).sum(0)/R.prod(1).sum(); z0,z1=zr or ((C-R)[:,2].min(),(C+R)[:,2].max())
    AP=[];AN=[];AS=[]
    for i,(c,q) in enumerate(zip(C,R)):
        area=4*np.pi*np.mean([q[0]*q[1],q[0]*q[2],q[1]*q[2]]); n=int(area/(L*W*.55)*dens); D=sph(r,n); P=c+D*q*(1+.10*noise(D*3+i,1.,i)[:,None]); ins=np.zeros(n,bool)
        for j in range(len(C)):
            if j!=i: ins|=(((P-C[j])/R[j])**2).sum(1)<.86
        P=P[~ins]; D=nz(D[~ins]/q); AP.append(P); AN.append(D); AS.append(D)
        if core: m.ball(c,q*core,corecol if corecol is not None else dark*.8,cseg,A*.6,"Leaf",lump=.06,seed=i,colfn=lambda V,N,Cc,c=c:Cc*lerp(.6,1.1,np.clip(N[:,2:3]*.5+.5,0,1)))
    P=np.concatenate(AP); D=np.concatenate(AN); n=len(P); S=nz(D*.62+nz(P-mid)*.5+c3(0,0,upn)); N=nz(D+r.normal(size=(n,3))*flat); U,Wd=frame(N,r,c3(0,0,-down)+D*.35); hz_=np.clip((P[:,2]-z0)/(z1-z0),0,1); lit=np.clip(.12+.50*(D[:,2]*.5+.5)+.42*hz_+r.normal(size=n)*jit*.55,0,1); sz=r.uniform(.75,1.25,n)
    sel=np.zeros(n,bool)
    if bloom: g=noise(P,1.1,7)*.5+.5; sel=(r.random(n)<bloom[0]*(.35+.9*g)*(.45+.75*lit))
    q=~sel; m.leaves(*tpl,P[q],U[q],Wd[q],N[q],L*sz[q],W*sz[q],lerp(dark,light,lit[q][:,None]),A,A*1.35,bend=.12,N=S[q],tip=1.18,base=.86)
    if bloom:
        k=np.where(sel)[0]; B=P[k]+D[k]*L*.22; col=lerp(bloom[2],bloom[1],np.clip(lit[k]*1.1+r.normal(size=len(k))*.12,0,1)[:,None]); flowers(m,B,nz(D[k]+r.normal(size=(len(k),3))*.35),bloom[3]*r.uniform(.8,1.25,len(k)),5,col,bloom[4] if L<.2 else None,BLOOM,1.12,.35,A,cr=.2,base=.62,tip=1.18)
    return P,D
BLOOM=([(0,0,0),(.6,-.5,.08),(.6,.5,.08),(1,0,.05)],[(0,2,1),(1,2,3)])
def trunk(m,prof,lobes=5,tw=.5,flare=(6,.55,.42),dep=.16,seg=30,rows=18,seed=0,col=BARK,sway=(0,0),sq=0.,slot="Bark"):
    """prof: (z, radius). Twisted, grooved, running out into roots at the foot"""
    r=np.random.default_rng(seed); z=np.linspace(0,1,rows)**1.25*prof[-1][0]; R=np.interp(z,[p[0] for p in prof],[p[1] for p in prof]); a=np.linspace(0,2*np.pi,seg,endpoint=False); ph=r.uniform(0,6,4); fa=r.uniform(0,6.28)
    g=.5+.5*np.cos(lobes*a[None]+ph[0]+z[:,None]*tw)+.35*np.cos((lobes*2+1)*a[None]+ph[1]-z[:,None]*tw*.6); g=g/1.35; big=np.cos(2*a[None]+ph[2]+z[:,None]*tw*.5)*.07+np.cos(3*a[None]+ph[3])*.05
    q=np.clip(np.cos(flare[0]*(a[None]+fa+z[:,None]*.2)+.6*np.sin(a[None]*2+ph[1])),0,1)**1.5; fl=np.exp(-z[:,None]/flare[2])*flare[1]*q
    rr=R[:,None]*(1-dep*(1-np.clip(g,0,1))+big)*(1+fl)
    if sq: rr=np.minimum(rr,sq/np.maximum(np.abs(np.cos(a)),np.abs(np.sin(a)))[None])
    cx=sway[0]*(z/prof[-1][0])**1.6; cy=sway[1]*(z/prof[-1][0])**1.6; V=np.stack([cx[:,None]+rr*np.cos(a),cy[:,None]+rr*np.sin(a),np.broadcast_to(z[:,None]-.12*(z[:,None]==0),rr.shape)],-1); V[...,2]+=noise(V.reshape(-1,3),.6,seed).reshape(rows,seg)*.05*(z[:,None]>.1)
    def cf(W,N,C): mo=np.clip((noise(W*c3(1,1,.6),.7,seed)+.35)*1.4,0,1)[:,None]*np.clip(N[:,2:3]*1.2+.75-W[:,2:3]*.12,0,1)*np.clip(1.5-W[:,2:3]*.35,0,1); return lerp(C*lerp(.75,1.2,np.clip(N[:,2:3]+.6,0,1)),c3(.13,.19,.05),np.clip(mo,0,1)*.85)
    m.sheet(V,col,0,slot,shade=1-np.clip(g,0,1),dark=.50,cap=True,colfn=cf); return c3(sway[0],sway[1],prof[-1][0])
def limb(m,a,b,r0_,r1,bow=.3,seed=0,k=9,seg=8,col=BARK,A=0.):
    r=np.random.default_rng(seed); t=np.linspace(0,1,k)[:,None]; L=np.linalg.norm(b-a); side=nz(r.normal(size=3))*c3(1,1,.2); P=lerp(a,b,t)+side*np.sin(t*np.pi)*bow*L*.35+c3(0,0,1)*np.sin(t*np.pi)*bow*L*.12+side[[1,0,2]]*c3(1,-1,1)*np.sin(t*7+seed)*L*.03*np.sin(t*np.pi); m.tube(P,lerp(r0_,r1,np.linspace(0,1,k)**.7),seg,col,np.linspace(0,1,k)**2*A,ridge=.14,k=4,seed=seed,wob=.10); return P
def tree(name,seed,prof,puffs,L,W,dark,light,tr={},limbs=5,r0_=.26,bow=.3,**k):
    m=M(seed); top=trunk(m,prof,seed=seed,**tr); order=sorted(range(len(puffs)),key=lambda i:-np.prod(np.broadcast_to(puffs[i][1],3)))
    for n,i in enumerate(order[:limbs]): c=np.array(puffs[i][0],float); q=np.broadcast_to(puffs[i][1],3); limb(m,top*c3(1,1,.90)+nz((c-top)*c3(1,1,0)+1e-6)*prof[-1][1]*.35,c-c3(0,0,q[2]*.35),r0_*(1-.05*n),.06,bow,seed*7+n,A=.10)
    crown(m,puffs,L,W,dark,light,**k); m.save(name)
def ring(r,n,R,z,q,jr=.15,a0=0): return [((R*(1+r.normal()*jr)*math.cos(a0+6.283*i/n+r.normal()*.12),R*(1+r.normal()*jr)*math.sin(a0+6.283*i/n+r.normal()*.12),z+r.normal()*.25),np.array(q)*r.uniform(.88,1.12)) for i in range(n)]
WB=c3(.88,.76,.72); PB=c3(.80,.42,.46); LD=c3(.050,.110,.035); LL=c3(.27,.37,.10)
def fruit():
    for j,(nm,sd) in enumerate((("SM_TreeFruitA",71),("SM_TreeFruitB",72),("SM_TreeFruitC",73))):
        r=np.random.default_rng(sd); sw=((.35,.1),(-.3,.25),(.1,-.4))[j]; pf=[(0,.74),(.5,.66),(1.6,.62),(2.6,.60),(3.3,.50)]
        pu=ring(r,5+j%2,2.05,5.95,(1.35,1.35,1.02),a0=j)+[((sw[0],sw[1],6.9),(1.7,1.6,1.15))]+ring(r,3,1.3,7.3,(1.0,1.0,.8),a0=j+1)
        tree(nm,sd,pf,pu,.26,.15,LD,LL,dict(sway=sw,sq=.86,lobes=5+j,tw=(.9,-.7,.5)[j],dep=.20,flare=(6,.42,.40)),6,.27,.35,bloom=(.74,(WB,WB,c3(.86,.60,.60))[j],(c3(.72,.50,.54),PB*.8,PB*.8)[j],.135,c3(.80,.52,.16)),A=.13)
def big():
    r=np.random.default_rng(80); O=c3(.090,.130,.075); OL=c3(.33,.37,.21)
    tree("SM_TreeOlive",81,[(0,.62),(.8,.50),(1.7,.46),(2.3,.40)],ring(r,5,1.9,3.9,(1.25,1.25,.95))+[((.3,.2,4.9),(1.5,1.4,1.0)),((-.9,.6,5.4),(.95,.95,.7))],.24,.075,O,OL,dict(sway=(.4,.15),lobes=4,tw=1.3,dep=.30,flare=(5,.6,.5)),6,.22,.45,tpl=LANCE,dens=1.0,A=.14,down=-.4)
    m=M(82); trunk(m,[(0,.24),(1.2,.18)],seed=82); H=12.; pu=[]; 
    for i in range(9): t=i/8; pu.append(((r.normal()*.10,r.normal()*.10,1.35+t*(H-2.6)),(1.12*(1-t**2.2)**.8*(.62+.38*min(1,t*5))+.22,)*2+(1.25,)))
    crown(m,pu,.34,.14,c3(.030,.070,.034),c3(.13,.21,.075),tpl=LANCE,dens=1.0,sat=0,A=.10,down=-1.6,upn=.1,jit=.22,flat=.25); m.save("SM_TreeCypress")
    tree("SM_TreeOakA",83,[(0,.78),(.7,.60),(2.4,.52),(3.6,.46)],ring(r,6,3.1,5.4,(1.9,1.9,1.35))+ring(r,4,1.7,7.3,(1.9,1.9,1.4),a0=.4)+[((0,.2,8.8),(1.9,1.8,1.25))],.34,.21,c3(.038,.090,.030),c3(.22,.33,.080),dict(sway=(.3,-.2),lobes=6,dep=.2),8,.32,.3,A=.20,cseg=(8,12))
    tree("SM_TreeOakB",84,[(0,.64),(.7,.50),(2.8,.42),(4.4,.36)],ring(r,5,2.2,5.9,(1.7,1.7,1.3))+ring(r,3,1.2,7.8,(1.6,1.6,1.3),a0=.4)+[((.2,0,9.4),(1.35,1.35,1.15))],.32,.20,c3(.060,.105,.028),c3(.34,.38,.085),dict(sway=(-.35,.2),lobes=5,dep=.2),7,.27,.3,A=.20,cseg=(8,12))
    # the weeping one
    m=M(85); r=m.r; pf=[(0,.70),(.7,.52),(2.6,.44),(3.8,.38)]; top=trunk(m,pf,seed=85,sway=(.5,.2),lobes=5,tw=.8,dep=.22); pu=ring(r,6,2.3,6.3,(1.5,1.5,1.0))+[((.4,.2,7.3),(1.9,1.8,1.15))]
    for i,(c,q) in enumerate(pu): limb(m,top*c3(1,1,.9),np.array(c)-c3(0,0,.3),.24,.06,.4,i+3,A=.1)
    WD,WL=c3(.075,.135,.040),c3(.33,.42,.12); crown(m,pu,.30,.10,WD,WL,tpl=LANCE,A=.18,down=1.2,dens=1.0); n=64
    for i in range(n):
        a=6.283*i/n+r.normal()*.05; R=r.uniform(2.6,3.9); l=r.uniform(2.6,5.4)*(1-.25*(R<3.1)); z0=6.4-(R-2.6)*.55; k=int(l/.105); s=np.linspace(0,1,k); o=c3(math.cos(a),math.sin(a),0); w=c3(-o[1],o[0],0); P=o*(R+.35*np.sin(s*1.6)[:,None])+w*(np.sin(s*3+i)*.12)[:,None]+c3(0,0,1)*(z0-l*s)[:,None]; AA=.15+.75*s**1.5; col=lerp(WD,WL,(.35+.55*r.random())*(1-.25*s)[:,None]+.1); m.tube(P[::4],.012,3,c3(.20,.19,.07),AA[::4],slot="Leaf")
        for sd in (-1,1): U=nz(c3(0,0,-1)+w*sd*.55+o*r.normal(size=(k,1))*.35); Wd=nz(np.cross(np.broadcast_to(o,U.shape),U)); m.leaves(*LANCE,P,U,Wd,np.broadcast_to(o,U.shape),.24*(1-.35*s),.052,col,AA,AA,N=np.broadcast_to(nz(o+c3(0,0,.45)),U.shape))
    m.save("SM_TreeWillow")
def bushes():
    def b(nm,sd,n,R,h,q,L,W,d,l,**k): m=M(sd); r=m.r; crown(m,ring(r,n,R,h*.42,(q,q,h*.40),a0=sd)+[((0,0,h*.60),(q*1.1,q*1.1,h*.42))],L,W,d,l,cseg=(6,9),**k); m.save(nm)
    b("SM_BushA",91,4,.55,1.25,.55,.17,.095,c3(.040,.095,.032),c3(.22,.33,.085),A=.07); b("SM_BushB",92,5,.70,1.0,.55,.16,.09,LD,c3(.26,.36,.10),A=.06,bloom=(.30,WB,PB,.075,c3(.80,.52,.16))); b("SM_BushC",93,5,.80,.85,.60,.20,.065,c3(.095,.125,.045),c3(.40,.39,.13),tpl=LANCE,A=.07,down=-.8)
    for nm,sd in (("SM_BrambleA",94),("SM_BrambleB",95)):
        m=M(sd); r=m.r
        for i in range(9):
            a=6.283*i/9+r.normal()*.25; R=r.uniform(.8,1.5); h=r.uniform(.7,1.25); t=np.linspace(0,1,12); d=c3(math.cos(a),math.sin(a),0); P=d*(R*t)[:,None]+c3(0,0,1)*(h*4*(t*.9)*(1-t*.9))[:,None]+c3(-d[1],d[0],0)*(np.sin(t*4+i)*.10)[:,None]; m.tube(P,.016*(1-.6*t),5,c3(.22,.09,.075),t*.08,slot="Bark")
            n=30; s=r.uniform(.1,1,n); Q=np.stack([np.interp(s,t,P[:,j]) for j in range(3)],1); N=nz(c3(0,0,1)+d*.5+r.normal(size=(n,3))*.45); U,W=frame(N,r); m.leaves(*FOLD,Q,U,W,N,r.uniform(.10,.17,n),r.uniform(.06,.10,n),lerp(c3(.055,.12,.035),c3(.21,.31,.08),r.random((n,1))),.04+.05*s,N=nz(N+c3(0,0,.6))); q=r.uniform(.4,1,7); m.balls(np.stack([np.interp(q,t,P[:,j]) for j in range(3)],1)+r.normal(size=(7,3))*.03-c3(0,0,.03),r.uniform(.02,.032,7),lerp(CORAL,c3(.10,.02,.09),r.random((7,1))**2),.08)
        m.save(nm)
    # a mat of ivy that lies on a back or a shoulder
    m=M(96); r=m.r; n=420; a=r.random(n)*6.283; q=1.35*r.random(n)**.62*(1+.25*np.sin(a*3+1)); P=np.stack([q*np.cos(a),q*np.sin(a),r.uniform(.02,.12,n)*(1.25-q/1.7)],1); N=nz(c3(0,0,1)+r.normal(size=(n,3))*.28); U,W=frame(N,r); s=r.uniform(.75,1.3,n)*(1.1-.3*q/1.35); m.leaves(*IVY,P,U,W,N,.16*s,.15*s,lerp(c3(.055,.12,.035),c3(.17,.28,.07),r.random((n,1))),.015,.03,N=nz(N*.4+c3(0,0,.7))); m.save("SM_IvyMat")
def hedge(name,sd,LX,LY,H,bloom=None,dark=c3(.045,.105,.034),light=c3(.24,.36,.085),L=.155,W=.095):
    """a clipped hedge that has grown out a little: solid to look at, plainly leaves"""
    m=M(sd); r=m.r; z0=.10; hx,hy=LX/2,LY/2
    def surf(u,v,ins=0.):
        # superellipse walls, domed shoulders, a wavy top
        a=u*2*np.pi; ca,sa=np.cos(a),np.sin(a); e=.16; x=np.sign(ca)*abs(ca)**e; y=np.sign(sa)*abs(sa)**e; z=v; top=np.clip((v-.80)/.20,0,1); sh=(1-top**2.2)**.5*(1-.05*np.exp(-v/.05)); lump=noise(np.stack([x*hx,y*hy,z*H],-1).reshape(-1,3),.55,sd).reshape(np.shape(a)); hh=H*(1+.035*np.sin(x*hx*1.9+sd))
        k=1+(lump*.045-.045-ins)/np.maximum(np.minimum(hx,hy),.5); return np.stack([x*(hx+lump*.045-.05-ins)*np.maximum(sh,.0),y*(hy+lump*.045-.05-ins)*np.maximum(sh,.0),z0+(hh-z0-ins)*np.minimum(z,1)*(1+.0*k)],-1)
    # sample evenly by area: walls and top separately
    def put(n,kind):
        if kind=="wall":
            per=2*(LX+LY); s=r.random(n)*per; x=np.where(s<LX,s-hx,np.where(s<LX+LY,hx,np.where(s<2*LX+LY,hx-(s-LX-LY),-hx))); y=np.where(s<LX,-hy,np.where(s<LX+LY,s-LX-hy,np.where(s<2*LX+LY,hy,hy-(s-2*LX-LY)))); N=np.stack([np.where((s>=LX)&(s<LX+LY),1,np.where(s>=2*LX+LY,-1,0)),np.where(s<LX,-1,np.where((s>=LX+LY)&(s<2*LX+LY),1,0)),0*s],1).astype(float); z=z0+r.random(n)*(H-.12-z0); P=np.stack([x,y,z],1)
            c=.22; dx=hx-abs(x); dy=hy-abs(y); rx=np.clip(1-dx/c,0,1); ry=np.clip(1-dy/c,0,1); rz=np.clip(1-(H-z)/.30,0,1); N=nz(N+np.stack([np.sign(x)*rx,np.sign(y)*ry,rz*1.0],1)*.9); P[:,0]-=np.sign(x)*c*.35*(rx*ry+rz**2*.8); P[:,1]-=np.sign(y)*c*.35*(rx*ry+rz**2*.8)
        else: x=r.uniform(-hx+.06,hx-.06,n); y=r.uniform(-hy+.06,hy-.06,n); e=np.minimum(hx-abs(x),hy-abs(y)); P=np.stack([x,y,H-.10*np.clip(1-e/.22,0,1)**2+0*x],1); N=nz(np.stack([np.sign(x)*np.clip(1-(hx-abs(x))/.22,0,1)*.7,np.sign(y)*np.clip(1-(hy-abs(y))/.22,0,1)*.7,1+0*x],1))
        lum=noise(P,.42,sd); lum2=noise(P,.95,sd+3); return P+N*(lum*.035+lum2*.04-.075)[:,None],N,lum
    aw=2*(LX+LY)*H; at=LX*LY; dn=1.35/(L*W*.55); 
    P1,N1,l1=put(int(aw*dn),"wall"); P2,N2,l2=put(int(at*dn),"top"); P=np.concatenate([P1,P2]); D=np.concatenate([N1,N2]); lum=np.concatenate([l1,l2]); n=len(P)
    # inner body, dark
    b=.13; seg=44; a=np.linspace(0,2*np.pi,seg,endpoint=False); ca,sa=np.cos(a),np.sin(a); ex=np.sign(ca)*abs(ca)**.25*(hx-b); ey=np.sign(sa)*abs(sa)**.25*(hy-b); V=np.stack([np.stack([ex*q,ey*q,np.full(seg,z)],1) for q,z in ((.9,z0+.06),(1,z0+.2),(1,H*.5),(1,H-.3),(.93,H-.17))]); m.sheet(V,dark*.62,.02,"Leaf",cap=True)
    ns=max(3,int(LX/.9))
    for i in range(ns): x=-hx+LX*(i+.5)/ns+r.normal()*.08; y=r.uniform(-.25,.25)*hy; m.tube([(x,y,-.05),(x+r.normal()*.05,y,.2),(x+r.normal()*.1,y,.5)],[.09,.06,.05],7,BARK,ridge=.2,k=3)
    sel=np.zeros(n,bool)
    if bloom: sel=r.random(n)<bloom[0]*np.clip(noise(P,.8,sd+9)*1.3+.35,0,1.4)
    N=nz(D+r.normal(size=(n,3))*.34); U,Wd=frame(N,r,c3(0,0,.45)); lit=np.clip(.30+.34*D[:,2]+.20*P[:,2]/H+.22*lum+r.normal(size=n)*.13,0,1); S=nz(D*.75+N*.2+c3(0,0,.22)); s=r.uniform(.75,1.25,n); q=~sel; Aw=.03+.06*(P[:,2]/H)**2
    m.leaves(*FOLD,P[q],U[q],Wd[q],N[q],L*s[q],W*s[q],lerp(dark,light,lit[q][:,None]),Aw[q],Aw[q]*1.4,bend=.1,N=S[q],tip=1.2,base=.85)
    # shoots the shears missed
    k=int(LX*5); x=r.uniform(-hx+.2,hx-.2,k); y=r.uniform(-hy+.2,hy-.2,k); h=r.uniform(.10,.26,k); T,d=m.blades(np.stack([x,y,0*x+H-.10],1),r.random(k)*6.283,h+.05,np.full(k,.010),np.full(k,.3),light*.6,light*.8,1,gb=0)
    for t in (.45,.75,1.): Q=np.stack([x,y,H-.10+h*t],1); N=nz(r.normal(size=(k,3))*.5+c3(0,0,.6)); U,Wd=frame(N,r); m.leaves(*FOLD,Q,U,Wd,N,.11,.06,light*1.15,.09,N=nz(N*.3+c3(0,0,.8)))
    if bloom: i=np.where(sel)[0]; flowers(m,P[i]+D[i]*.045,nz(D[i]+r.normal(size=(len(i),3))*.3),bloom[3]*r.uniform(.8,1.2,len(i)),bloom[5],np.broadcast_to(bloom[1],(len(i),3)),bloom[2],PETAL if bloom[5]>4 else BLOOM,1.1,.35,Aw[i],cr=.28)
    m.save(name)
def vine(name,sd,LX,LY=1.4,H=2.55):
    """a row of vines on weathered chestnut frames, heavy with grapes"""
    m=M(sd); r=m.r; hx,hy=LX/2-.07,LY/2-.07; WC=c3(.26,.185,.120); nf=round(LX/2.4)+1
    def post(a,b,w,s):
        a,b=np.array(a,float),np.array(b,float); t=nz(b-a); u=nz(np.cross(t,c3(.13,.2,1.) if abs(t[2])<.9 else c3(1,.02,0))); v=np.cross(t,u); q=np.array([(-1,-.78),(-.78,-1),(.78,-1),(1,-.78),(1,.78),(.78,1),(-.78,1),(-1,.78)])*w/2; k=5; T=np.linspace(0,1,k); V=np.stack([lerp(a,b,x)+(u*q[:,:1]+v*q[:,1:])*(1+.06*math.sin(x*9+s)) for x in T]); m.sheet(V,WC*(1+.16*math.sin(s*5)),0,"Bark",cap=True,colfn=lambda W,N,C:C*(1+.22*noise(W*c3(2.5,2.5,.5),.3,s)[:,None]))
    xs=np.linspace(-hx,hx,nf)
    for i,x in enumerate(xs):
        for sy in (-1,1): post((x+r.normal()*.015,sy*hy,-.1),(x+r.normal()*.03,sy*(hy-.03),H-.02+r.uniform(0,.10)),.115,i*2+sy)
        post((x,-hy-.03,H-.14),(x,hy+.03,H-.14+r.normal()*.02),.085,i+40)
    for z in (.75,1.55,H-.05):
        for sy in (-1,1): post((-hx-.05,sy*(hy-.02),z+r.normal()*.02),(hx+.05,sy*(hy-.02),z+r.normal()*.02),.05,int(z*10)+sy)
    # stems winding up
    nv=round(LX/1.15)
    for i in range(nv):
        for sy in (-1,1):
            x=-hx+.35+(LX-.85)*i/(nv-1)+r.normal()*.08; t=np.linspace(0,1,14); P=np.stack([x+np.sin(t*7+i)*.07+t*r.normal()*.25,sy*(hy-.05+.05*np.cos(t*6+i)),-.05+t*(H-.05)],1); m.tube(P,.052*(1-.62*t)*(1+.2*np.sin(t*21+i)),7,BARK*1.05,ridge=.22,k=3,twist=.25,seed=i)
            for z in (.8,1.6,2.4): s=np.linspace(0,1,8); d=r.choice([-1,1]); m.tube(np.stack([np.clip(x+d*s*r.uniform(.6,1.1),-hx,hx),sy*(hy-.03+.04*np.sin(s*9)),z+.05*np.sin(s*6+i)],1),.016*(1-.6*s),5,c3(.22,.20,.08),.01,slot="Leaf")
    # hidden middle: a loose dark body so nobody is seen through it
    V=np.stack([np.stack([np.sign(np.cos(a))*abs(np.cos(a))**.3*(hx-.16)*q,np.sign(np.sin(a))*abs(np.sin(a))**.3*(hy-.20)*q,0*a+z+.05*np.sin(a*9)],1) for a in [np.linspace(0,2*np.pi,48,endpoint=False)] for q,z in ((.96,.34),(1,.5),(1,1.4),(1,H-.35),(.95,H-.18))]); m.sheet(V,c3(.030,.058,.022),.02,"Leaf",cap=True)
    L,W=.215,.20; 
    def pan(n,f): P,D=f(n); lum=noise(P,.6,sd); N=nz(D+r.normal(size=(n,3))*.30); U,Wd=frame(N,r,c3(0,0,-1.)); s=r.uniform(.7,1.2,n); lit=np.clip(.32+.22*P[:,2]/H+.25*D[:,2]+.22*lum+r.normal(size=n)*.15,0,1); m.leaves(*GRAPE,P,U,Wd,N,L*s,W*s*1.12,lerp(c3(.055,.120,.034),c3(.30,.39,.085),lit[:,None]),.03,.07,bend=.22,N=nz(D*.7+N*.25+c3(0,0,.3)),tip=1.12,base=.9)
    def side(n): s=r.choice([-1,1],n); z=.30+(H-.34)*r.random(n)**.85; return np.stack([r.uniform(-hx-.02,hx+.02,n),s*(hy-.03+r.uniform(-.09,.05,n)),z],1),np.stack([0*z,s*1.,0*z],1)
    def ends(n): s=r.choice([-1,1],n); return np.stack([s*(hx-.03+r.uniform(-.08,.04,n)),r.uniform(-hy,hy,n),.30+(H-.34)*r.random(n)],1),np.stack([s*1.,0.*s,0.*s],1)
    def tp(n): return np.stack([r.uniform(-hx,hx,n),r.uniform(-hy,hy,n),H+r.uniform(-.08,.10,n)],1),np.broadcast_to(c3(0,0,1),(n,3))
    dn=1.75/(L*W*.6); pan(int(2*LX*(H-.3)*dn),side); pan(int(2*LY*(H-.3)*dn),ends); pan(int(LX*LY*dn*.85),tp)
    # grapes
    for i in range(int(LX*2.6)):
        sy=r.choice([-1,1]); x=r.uniform(-hx+.1,hx-.1); z=r.choice([.95,1.05,1.65,1.8,2.2])+r.normal()*.07; y=sy*(hy+.03); k=26; t=r.random(k)**.8; a=r.random(k)*6.283; q=(1-t)**.6*.062+.008; P=np.stack([x+q*np.cos(a),y+q*np.sin(a)*.8,z-t*.21],1); m.balls(P,r.uniform(.021,.028,k),lerp(c3(.17,.055,.20),c3(.34,.12,.25),r.random((k,1))) if i%4 else lerp(c3(.34,.38,.10),c3(.46,.44,.13),r.random((k,1))),.03)
    m.save(name)
def roots(name,sd,W_,H=4.6,cut=False):
    """a wall of living roots across W_ metres (y), 1.5 deep (x)"""
    m=M(sd); r=m.r; RC=c3(.215,.140,.090); RL=c3(.36,.25,.15); 
    def cf(k):
        def f(W,N,C): g=np.clip((noise(W*c3(1,1,.7),.5,k)+.1)*1.5,0,1)[:,None]*np.clip(N[:,2:3]+.15,0,1); return lerp(C*lerp(.62,1.22,np.clip(N[:,2:3]*.6+.5,0,1)),c3(.15,.215,.055),g*.8)
        return f
    def root(P,R,i,c=RC,seg=9,rd=.16):
        P=np.array(P,float); P[:,0]=np.clip(P[:,0],-.80+R.max()*.9,.80-R.max()*.9); m.tube(P,R,seg,c*r.uniform(.82,1.18),ridge=rd,k=4,twist=.12,seed=i,wob=.12,dark=.55,colfn=cf(i))
        return P
    buds=[]
    def bud(P,i,n):
        for _ in range(n):
            j=r.integers(2,len(P)-2); sx=1 if P[j,0]>=0 else -1; a=r.normal()*.7; buds.append((P[j],nz(c3(sx*1.0,math.sin(a)*.6,.35+.4*r.random()))))
    def cutit(P,R):
        """keep only what hangs at the sides and the top; ends taper to a splintered point"""
        keep=(abs(P[:,1])>W_/2-.42)|(P[:,2]>H-.45+.30*np.clip(abs(P[:,1])/(W_/2)*2-1,0,1)*-1); out=[];i=0
        while i<len(P):
            if keep[i]:
                j=i
                while j+1<len(P) and keep[j+1]: j+=1
                if j-i>=2: q=P[i:j+1].copy(); rr=R[i:j+1].copy(); 
                if j-i>=2:
                    if i>0: rr[0]*=.25; rr[1]*=.8
                    if j<len(P)-1: rr[-1]*=.25; rr[-2]*=.8
                    out.append((q,rr))
                i=j+1
            else: i+=1
        return out
    todo=[]
    # inner palisade: roots standing close
    n=int(W_/.31); 
    for i in range(n):
        y=-W_/2+W_*(i+.5)/n; t=np.linspace(0,1,15); R=np.full(15,.225)*(1+.55*np.exp(-t/.07)+.35*np.exp(-(1-t)/.08)+.10*np.sin(t*13+i*3))*r.uniform(.85,1.2); P=np.stack([.17*np.sin(t*6+i*1.7),y+.17*np.sin(t*5+i*2.3),-.12+t*(H+.2)],1); todo.append((P,R,RC*.62,.16,0))
    # great roots weaving across, over and under
    big=max(6,int(W_*1.05))
    for i in range(big):
        z0=r.uniform(.2,H-.3); z1=np.clip(z0+r.uniform(-2.2,2.2),.2,H-.3); L=W_*r.uniform(.45,1.) if W_>9 else W_+.3; y0=r.uniform(-W_/2-.1,W_/2+.1-L) if W_>9 else -W_/2-.15; k=int(L/.28)+4; t=np.linspace(0,1,k); s=1 if i%2 else -1; P=np.stack([s*(.44+.10*np.sin(t*L*1.3+i))*np.sign(np.sin(t*L*.55+i))**0*np.cos(t*L*.5+i*.6)**0,y0+t*L,lerp(z0,z1,t)+.32*np.sin(t*L*.9+i*2.1)],1); P[:,0]=s*(.40+.16*np.sin(t*L*1.1+i)); R=r.uniform(.13,.24)*(1+.12*np.sin(t*17+i))*(1-.25*t); todo.append((P,R,RC,.18,3))
        for j in range(3): q=int(r.integers(3,k-3)); sg=r.choice([-1,1]); tt=np.linspace(0,1,9); l=r.uniform(.8,1.7); Pb=P[q]+np.stack([s*(.10*np.sin(tt*3)),sg*l*tt*.8,r.choice([-1,1])*l*(tt**1.6)*.8],1); Pb[:,1]=np.clip(Pb[:,1],-W_/2,W_/2); Pb[:,2]=np.clip(Pb[:,2],0,H); todo.append((Pb,R[q]*(.72-.60*tt),RC*1.1,.12,1))
    # diagonals from floor to roof, twisting round each other
    for i in range(int(W_*1.5)):
        y=r.uniform(-W_/2+.2,W_/2-.2); dy=r.uniform(-1.6,1.6); s=1 if i%2 else -1; t=np.linspace(0,1,22); P=np.stack([s*(.50+.14*np.sin(t*8+i)),np.clip(y+dy*t+.18*np.sin(t*7+i),-W_/2+.05,W_/2-.05),-.12+t*(H+.2)],1); R=r.uniform(.075,.15)*(1+.5*np.exp(-t/.07)+.4*np.exp(-(1-t)/.07)); todo.append((P,R,RL,.14,2))
    for i in range(int(W_*2.6)):
        y=r.uniform(-W_/2+.1,W_/2-.1); L=r.uniform(1.2,3.2); s=1 if i%2 else -1; t=np.linspace(0,1,14); z=r.uniform(.3,H-.8); an=r.uniform(-1.2,1.2); P=np.stack([s*(.60+.08*np.sin(t*11+i)),np.clip(y+L*t*math.sin(an),-W_/2,W_/2),np.clip(z+L*t*math.cos(an)*r.choice([-1,1])+.12*np.sin(t*9),-.05,H)],1); todo.append((P,r.uniform(.028,.055)*(1-.6*t),RL*.95,.0,0))
    # feet running out over the floor (ankle high)
    for i,(P,R,c,rd,nb) in enumerate(todo):
        for q,rr in (cutit(P,R) if cut else [(P,R)]):
            if cut and len(q)<3: continue
            q=root(q,rr,i,c,9 if rr.max()>.1 else 5,rd)
            if nb and len(q)>5 and not cut: bud(q,i,nb)
    if not cut:                                  # small amber buds, each in a cup of two green leaves
        for i,(p,n_) in enumerate(buds):
            p=np.array(p); p[0]=np.sign(n_[0])*.70; s=r.uniform(.045,.080); u=n_; t=np.linspace(0,1,6); A_=nz(np.cross(u,c3(0,0,1))); B_=np.cross(A_,u); a=np.linspace(0,6.283,7,endpoint=False); V=np.stack([p+u*(s*2.3*z-.02)+(A_*np.cos(a)[:,None]+B_*np.sin(a)[:,None])*s*q for q,z in ((.45,0),(.85,.25),(.80,.5),(.45,.78),(.10,1))]); m.sheet(V,c3(.92,.46,.08),.0,"Bud",cap=True)
            k=4; a=r.random()*6+np.arange(k)*1.571; D=A_*np.cos(a)[:,None]+B_*np.sin(a)[:,None]; U=nz(D+u*.8); Wd=nz(np.cross(np.broadcast_to(u,U.shape),D)); m.leaves(*OVAL,np.broadcast_to(p-u*.02,(k,3)),U,Wd,np.cross(U,Wd),s*2.0,s*1.0,c3(.16,.27,.07),0,N=nz(D+u))
    m.save(name)
def bits():
    for i in range(4):
        m=M(120+i); r=m.r; L=(.95,.75,.6,.5)[i]; k=9
        for j in range((2,1,2,1)[i]): t=np.linspace(-.5,.5,k); P=np.stack([t*L,.07*np.sin(t*4+j*2)+j*.10-.05+j*t*.25,.06*np.sin(t*5+i)+j*.05],1); R=(.105,.10,.075,.085)[i]*(1-.3*j)*(1+.2*np.sin(t*9+i)); R[0]*=.35;R[-1]*=.2;R[1]*=.85;R[-2]*=.8; m.tube(P,R,9,c3(.215,.140,.090)*1.05,ridge=.18,k=4,seed=i+j,wob=.14)
        m.save(f"SM_RootBit{i+1}")
J=dict(fruit=fruit,big=big,bushes=bushes,bits=bits,
 hedges=lambda:[hedge(*a) for a in (("SM_HedgePalm",101,4.,1.5,2.5,(.13,c3(.86,.56,.07),c3(.70,.30,.03),.060,0,5)),("SM_HedgeWrist",102,4.,1.5,2.6,(.10,WHITE,YEL,.055,0,5)),("SM_HedgeOrchard",103,6.,1.4,2.5,(.12,WB,YEL,.060,0,5)),("SM_HedgeMeadow",104,7.,1.4,2.55),("SM_HedgeBasin",105,4.,1.5,2.5,(.12,c3(.36,.18,.60),YEL,.060,0,5)),("SM_HedgeLee",106,4.,1.4,2.6,(.08,c3(.86,.56,.07),c3(.7,.3,.03),.05,0,5)),("SM_HedgeHip",107,4.,1.5,2.5,(.11,CORAL,CORAL*.6,.062,0,6)),("SM_HedgeRibs",108,5.,1.5,2.5))],
 vines=lambda:(vine("SM_Vine10",111,10.),vine("SM_Vine9",112,9.)),rootsA=lambda:(roots("SM_Roots_Burrow",115,7.),roots("SM_Roots_Burrow_Cut",115,7.,cut=True)),rootsB=lambda:(roots("SM_Roots_Shoulder",116,16.),roots("SM_Roots_Shoulder_Cut",116,16.,cut=True)))
if __name__=="__main__":
    for k in sys.argv[1:] or J: J[k]()
