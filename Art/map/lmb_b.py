"""crown, buckle, belt, beads, arrows, die, ring. python lmb_b.py [names]"""
from lmb_lib import *
def crown():
    """a ring of tall laurel leaves; origin the middle of the band's foot"""
    v=Vol((-5.3,-5.3,-.2),(5.3,5.3,7.4),.05); X,Y,Z=v.X,v.Y,v.Z; Rh=np.sqrt(X*X+Y*Y); T=np.arctan2(Y,X); z=v.Z
    R0=3.55; lean=(.055*z+.055*np.clip(z-2.2,0,None)**1.75).astype(f32); u=T*R0; pat=2*pi*R0; D=np.full((v.n[0],v.n[1],v.n[2]),9.,f32); H=np.zeros_like(D); r=np.random.default_rng(12)
    def leaf(a,z0,L,W_,tilt,h0,cut=None):
        w_=((T-a+pi)%(2*pi)-pi)*R0; c,s=math.cos(tilt),math.sin(tilt); p=(z-z0)*c+w_*s; q=-(z-z0)*s+w_*c; t=np.clip(p/L,0,1); hw=W_*np.clip(np.sin(pi*t**.72),0,1)**.85+.02; d=np.where(p<0,np.hypot(np.minimum(p,0),q)-.02,np.where(p>L,np.hypot(p-L,q)-.02,(np.abs(q)-hw)*.9))
        if cut is not None: d=np.maximum(d,p-cut-.10*np.sin(q*14)-.08*np.sin(q*31+1))
        m=d<.02; e=np.clip(-d/ .16,0,1); vein=np.abs(((p*1.35-np.abs(q)*1.1)%.52)-.26)/.26; rel=h0+.13*np.sqrt(e)-.10*np.clip(np.abs(q)/W_,0,1)+.16*np.clip(1-(np.abs(q)/.12)**2,0,1)*(1-.5*t)-.035*sst(.35,.0,vein)*(np.abs(q)>.12); return d.astype(f32),np.where(m,rel,0).astype(f32)
    n=9
    for i in range(n):
        a=2*pi*(i+.5)/n+r.normal()*.03
        for sg in(-1,1): d,h=leaf(a+sg*.215,1.05,2.95*r.uniform(.94,1.06),.44,sg*.30,.03); H=np.where(d<0,np.maximum(H,h),H); D=np.minimum(D,d)
        big=dict(cut=2.6) if i==2 else {}; d,h=leaf(a,1.0,(5.35 if i%2==0 else 4.7)*r.uniform(.97,1.03),.74,r.normal()*.05,.16,**big); H=np.where(d<0,np.maximum(H,h),H); D=np.minimum(D,d)
        k0=2*pi*i/n; w_=((T-k0+pi)%(2*pi)-pi)*R0; b=np.hypot(w_,z-1.95); st=np.hypot(np.where(z>1.95,9,w_),0)-.07; st=np.maximum(np.abs(w_)-.07,np.maximum(z-1.8,.9-z)); db=np.minimum(b-.30,st); H=np.where(db<0,np.maximum(H,.10+.30*np.sqrt(np.clip(1-(b/.31)**2,0,1))),H); D=np.minimum(D,db.astype(f32))
    band=np.maximum(z-1.42,-z); zb=z; hb=.12+.16*np.clip(1-((zb-.16)/.16)**2,0,1)**.5+.16*np.clip(1-((zb-1.26)/.16)**2,0,1)**.5; bd=np.hypot((u%(.42))-.21,z-.71); hb=hb+.20*np.sqrt(np.clip(1-(bd/.17)**2,0,1))+.05*(np.abs(z-.71)<.29)*0
    inb=(z>0)&(z<1.42); H=np.where(inb,np.maximum(H,hb),H); D=np.minimum(D,band.astype(f32)); n1=noise3(v,2.6,3,2); n2=noise3(v,.6,4,2); 
    bend=(.55*np.exp(-((((T-(2*pi*5.5/n)+pi)%(2*pi)-pi)*R0)/.8)**2)*np.clip(z-2.4,0,None)*.75).astype(f32); rc=R0+lean+bend+.09*n1; o=Rh-rc; sh=np.maximum(np.maximum(o-H-.018*n2,-(o+.11)),D*.85); P,Q=nets(v,sh); P,Q=drop_bits(P,Q,300); P=relax(P,Q,1,.4); P,Tt=reduce(P,Q,170000); k=Kit("SM_Lm_Crown",6); g=.35+.35*np.clip(pnoise(P,1.4,2)+.3,0,1)+.35*(1-np.clip(P[:,2]/3,0,1)); k.add((P,Tt),"LmCrown",g,var=.5); k.move(rot(20)@rot(0,0,24)); k.save(2.2,40)
def laurel():
    k=Kit("SM_Lm_LaurelLeaf",7)
    for i in range(3): n=22; u=np.linspace(0,1,n); w=np.linspace(-1,1,9); U,Wg=np.meshgrid(u,w,indexing='ij'); hw=.17*np.clip(np.sin(pi*U**.75),0,1)**.8+.004; P=np.stack([Wg*hw,U*.62,.05+.10*np.sin(U*2.6+i)+.05*np.abs(Wg)],-1); k.add(orient(*plate(P,.012,.012)),"LmCord",.2,M=rot(120*i+20*i,0,0),at=((.35,.1,0),(-.3,.25,.02),(0,-.4,.01))[i])
    k.save(.5,16)
def buckle():
    """stands facing -y, origin the middle of its foot; 9 m square, horns rise above it"""
    v=Vol((-5.5,-3.7,-.2),(5.5,1.2,11.6),.047); X,Y,Z=v.X,v.Y,v.Z; ax=np.abs(X); z=Z-4.5
    n1=noise3(v,2.5,3,2); n2=noise3(v,.55,4,2)
    sq=np.sqrt(np.maximum(ax-3.75,0)**2+np.maximum(np.abs(z)-3.75,0)**2)-.75; sq=np.maximum(sq,np.maximum(ax,np.abs(z))-4.5); e=-sq                       # metres in from the edge
    rim=.30*np.clip(1-((e-.30)/.30)**2,0,1)**.5+.40*sst(.55,.68,e)*(1-sst(1.28,1.50,e))+.16*np.clip(1-((e-1.62)/.12)**2,0,1)**.5; s1=np.where(ax>np.abs(z),z,X+0*z); wave=np.clip(1-((e-.96-.17*np.sin(s1*3.4))/.085)**2,0,1)**.5; rim=rim+.13*wave*(e>.6)*(e<1.3)
    ang=np.arctan2(z+.2,X); rad=np.hypot(X,z+.2); ray=np.clip(1-np.abs(((ang*20/(2*pi))%1)-.5)*4.2,0,1); fld=.10*ray*sst(1.6,3.0,rad)*(e>1.75); face=(rim+fld+.05*n1+.016*n2).astype(f32)
    dent=.5*np.clip(1-((X-3.3)**2+(z+2.9)**2)/1.6**2,0,1)**1.4+.3*np.clip(1-((X+3.9)**2+(z-1.2)**2)/1.1**2,0,1)**1.4; pl=np.maximum(np.maximum(-(Y+.0)-face+dent-.02,Y-.42),sq); corner=np.sqrt((X-4.7)**2+(z-4.6)**2)-1.15+.12*np.sin(X*8)+.1*np.sin(z*9); pl=smax(pl.astype(f32),-corner.astype(f32),.05); v.d=pl.astype(f32)
    # the bull
    O=lambda c,r,rt=None: ellipsoid(v,c,r,rt); zz=4.35; h=O((0,-.35,zz+1.05),(1.80,1.35,1.9)); h=smin(h,O((0,-.75,zz+2.05),(1.62,.95,.85)),.5); h=smin(h,capsule(v,(0,-1.15,zz+1.3),(0,-1.95,zz-1.9),1.02,.84),.45); h=smin(h,O((0,-1.95,zz-2.35),(1.22,1.0,.90)),.35)
    for sg in(-1,1):
        h=smin(h,O((sg*1.12,-.45,zz-.25),(.72,.95,1.65)),.45); h=smin(h,capsule(v,(sg*.55,-2.0,zz+1.38),(sg*1.62,-1.28,zz+1.28),.30,.24),.18); h=smin(h,O((sg*2.55,-.75,zz+1.62),(1.05,.26,.44),rot(0,-10*0,sg*16).T),.22)
    for sg in(-1,1):
        h=smax(h,-O((sg*2.65,-1.02,zz+1.62),(.80,.20,.25),rot(0,0,sg*16).T),.10); h=smax(h,-O((sg*1.18,-1.72,zz+.80),(.42,.36,.30)),.10); h=smin(h,O((sg*1.16,-1.50,zz+.80),(.33,.34,.29)),.03)
        h=smin(h,vtube(v,[(sg*(1.16+.46*math.cos(a)),-1.72+.20*math.cos(a)**2*1.,zz+.82+.30*math.sin(a)) for a in np.linspace(0,2*pi,17)],np.full(17,.075)),.05)
        h=smax(h,-O((sg*.60,-2.72,zz-2.18),(.20,.42,.30),rot(0,0,sg*28).T),.10); h=smin(h,vtube(v,[(sg*(.60+.33*math.cos(a)),-2.74+.10*math.sin(a),zz-2.16+.40*math.sin(a)) for a in np.linspace(-.6,3.6,14)],np.full(14,.09)),.08)
        for j in range(3): h=smin(h,vtube(v,[(sg*(.95-.10*j+.35*math.sin(q*1.6)),-1.62-.24*j+.0*q,zz-.15-.42*j+.0-.30*q) for q in np.linspace(0,1,6)],np.full(6,.06)),.14)
    h=smax(h,-vtube(v,[(1.05*math.sin(a),-2.86+.75*abs(math.sin(a))**2.2,zz-2.95+.16*abs(math.sin(a))) for a in np.linspace(-1.45,1.45,21)],np.full(21,.075)),.06)
    for row,(zr,cnt,y0) in enumerate(((2.55,6,-1.30),(2.12,7,-1.62),(1.70,5,-1.92))):          # the curls on his brow
        for i in range(cnt):
            x=(i-(cnt-1)/2)*.42; yq=y0+.20*x*x; sg=1 if (i+row)%2 else -1; h=smin(h,ellipsoid(v,(x,yq,zz+zr),(.25,.22,.25)),.05); sp=[(x+sg*(.17*(1-q))*math.cos(q*8),yq-.20,zz+zr+.17*(1-q)*math.sin(q*8)) for q in np.linspace(0,.9,12)]; h=smin(h,vtube(v,sp,np.full(12,.045)),.03)
    h=h-.03*n1-.010*n2; h=np.maximum(h,Y-.2); v.add(h,.10)
    for sg in(-1,1):
        pts=[(1.35,-.85,zz+2.25),(2.3,-1.1,zz+2.35),(3.35,-1.42,zz+2.95),(4.05,-1.55,zz+4.05),(4.05,-1.45,zz+5.25),(3.55,-1.3,zz+6.35)] if sg>0 else [(1.35,-.85,zz+2.25),(2.3,-1.1,zz+2.35),(3.4,-1.42,zz+2.9),(4.15,-1.55,zz+3.9),(4.3,-1.45,zz+4.9)]
        sp=spline(pts,44); rr=np.interp(np.linspace(0,1,44),[0,.15,.5,.8,1],[.64,.60,.46,.27,.06] if sg>0 else [.64,.60,.48,.36,.27]); sp=sp*A_([sg,1,1]); d=vtube(v,sp,rr); L=np.linspace(0,1,44); v.add(d,.10)
        for j in (3,6,9,12,15): v.add(vtube(v,np.stack([sp[j]+(np.cross(unit(sp[j+1]-sp[j]),[0,1,0])*math.cos(a)+np.cross(np.cross(unit(sp[j+1]-sp[j]),[0,1,0]),unit(sp[j+1]-sp[j]))*math.sin(a))*(rr[j]+.01) for a in np.linspace(0,2*pi,17)]),np.full(17,.07)),.06)
    P,Q=nets(v); P,Q=drop_bits(P,Q,500); P=relax(P,Q,1,.4); P,T=reduce(P,Q,210000); k=Kit("SM_Lm_Buckle",8); hi=np.clip((-P[:,1]-1.35)/1.2,0,1)+.8*np.clip((P[:,2]-7.6)/2.5,0,1); k.add((P,T),"LmBuckle",.45+.3*pnoise(P,1.5,3)-.5*np.clip(hi,0,1),var=.5); k.gold=np.clip(hi,0,1)
    for sx in(-1,1):
        for sz in(-1,1):
            if (sx,sz)==(1,1): continue
            k.add(rivet((sx*3.72,-.34,4.5+sz*3.72),(0,-1,0),.52),"LmBuckle",.1,var=.9); [k.add(rivet((sx*3.72+.72*math.cos(a),-.42,4.5+sz*3.72+.72*math.sin(a)),(0,-1,0),.09),"LmBuckle",.1) for a in np.linspace(0,2*pi,12,endpoint=False)]
    t=np.linspace(0,2*pi,60); k.add(tube(np.stack([.92*np.sin(t),-2.95-.30*np.cos(t)*0-.12,zz-3.12+.92*np.cos(t)-.35],1)+A_([0,.0,0]),.13,14,rough=(.4,.015)),"LmCord",.35)
    k.move(rot(0,-17,0)); k.save(2.0,40)
def belt():
    """the strap, laid along his side; map metres, origin (0,0,0)"""
    tops=surface(); k=Kit("SM_Lm_Belt",9)
    def strap(path,wd,seed,holes=(),tongue=False):
        C=spline(path,150); n=150; T,_,_=frames(np.c_[C[:,:2],np.zeros(n)]); sd=np.stack([-T[:,1],T[:,0],np.zeros(n)],1); w=np.linspace(-1,1,40); taper=np.ones(n); L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(C[:,:2],axis=0),axis=1))])
        if tongue: taper=np.sqrt(np.clip(1-np.clip((L-(L[-1]-2.2))/2.2,0,1)**2.2,.001,1))
        xy=C[:,None,:2]+sd[:,None,:2]*(w[None,:,None]*wd/2*taper[:,None,None]); z=tops(xy[...,0],xy[...,1]); z=gaussian_filter(np.maximum(z,gaussian_filter(z,(6,6))),(4,3)); z=z+C[:,2:3]+.10*np.sin(L*1.1)[:,None]*w[None]+.07*np.abs(w)[None]**3
        P=np.concatenate([xy,z[...,None]],-1); N=gnorm(P); N*=np.sign(N[...,2:]); e=(1-np.abs(w))[None]*wd/2*taper[:,None]; h=.16+.10*np.clip(1-((e-.16)/.16)**2,0,1)**.5-.07*np.exp(-((e-.42)/.05)**2); st=(np.sin(L*11)[:,None]>-.2)*np.exp(-((e-.55)/.06)**2)*.07; h=h+st; q=P.reshape(-1,3); h=h+(.05*pnoise(q,.9,seed)-.05*np.clip(ridge(q,.7,seed+3)-.75,0,1)*4*.25).reshape(h.shape)
        for lh in holes: h=h-.34*np.exp(-(((L[:,None]-lh)**2+(w[None]*wd/2)**2)/.30**2)**2)+.07*np.exp(-((np.hypot(L[:,None]-lh,w[None]*wd/2)-.46)/.09)**2)
        k.add(orient(*plate(P,h,.12,N=N)),"LmLeather",.5+.3*pnoise(np.concatenate([q,q]),1.5,seed),var=.5)
    strap([(82.4,-9.5,.18),(82.2,-6.5,.16),(82.6,-3,.16),(83.4,1.0,.16),(84.2,4,.1)],4.6,3)
    strap([(83.0,-13.6,.2),(84.6,-13.2,.5),(86.4,-12.2,.35),(88.6,-11.4,.2),(91.2,-11.6,.18),(93.0,-12.6,.15)],4.0,5,holes=(3.4,5.4,7.4),tongue=True); k.save(1.6,32)
def surface():
    """height of the land or of the giant where he rises out of it"""
    import glob; ms=[floor_mesh()]
    for n in ("_trunk","_ribs","_spine","_arm","_head","_hand"):
        try: d=np.load(rf"{B}\blend\giant\{n}.npz"); ms.append((d['P'].astype(float),d['Q'].astype(np.int64)))
        except Exception as e: print("no",n)
    sc=scene(*ms); return lambda x,y: 60-sc.cast_rays(o3d.core.Tensor(np.stack([x,y,np.full_like(x,60.),0*x,0*x,-1+0*x],-1).astype(f32)))['t_hit'].numpy()
BEADS=[]
def beads():
    """three kinds of bead round their own middle, hole along x; and the cord"""
    for kind,name in enumerate(("SM_Lm_BeadA","SM_Lm_BeadB","SM_Lm_BeadC")):
        k=Kit(name,20+kind); nt=120; s=np.linspace(0,1,84); ph=pi*s; th=np.linspace(0,2*pi,nt,endpoint=False); S,Th=np.meshgrid(ph,th,indexing='ij'); r0=1.25; q=np.sin(S)
        if kind==1: q=q**.55*(1+.055*np.cos(Th*12)*np.sin(S)**.5)          # melon bead
        X_=-r0*np.cos(S)*(1.0,.92,.86)[kind]; Rr=np.maximum(r0*q,.26); X_=np.where(r0*q<.26,np.sign(X_)*(np.abs(X_)-.12*(1-r0*q/.26)),X_); P=np.stack([X_,Rr*np.cos(Th),Rr*np.sin(Th)],-1); V=P.reshape(-1,3); nn=unit(V); V=V+nn*(.050*pnoise(V,1.3,kind)+.012*pnoise(V,.35,kind+5))[:,None]; Q=gridq(84,nt,True)
        cr=np.minimum(np.abs(pnoise(V+7*kind,1.15,30+kind,2)),np.abs(pnoise(V+3,1.7,40+kind,2)+.25)); vn=np.clip(1-cr/.045,0,1); V=V-nn*(.035*vn)[:,None]; ch=[A_([.3,.9,.9]),A_([-.5,-.2,1.1])][kind%2]; dd=((V-ch*1.25/np.linalg.norm(ch))**2).sum(1); V=V-nn*(.16*np.clip(1-dd/.42**2,0,1)**.5)[:,None]; k.add(orient(V,Q),"LmBead",.45+.4*pnoise(V,.9,kind+9),var=.35+.15*kind); k.dark=vn*.9
        k.save(1.5,32)
    tops=surface(); r=np.random.default_rng(5); y=11.6; global BEADS; BEADS=[]; i=0
    while y<46.5: x=27.2+.75*math.sin(y*.32)+.35*math.sin(y*.9+1); BEADS.append([x,y,0,i%3 if i!=5 else 0]); y+=3.05+ (.5 if i in(2,7) else 0); i+=1
    k=Kit("SM_Lm_Cord",24); pts=[]
    for b in BEADS: xs,ys=np.meshgrid(np.linspace(-.5,.5,5),np.linspace(-.5,.5,5)); b[2]=float(np.median(tops(b[0]+xs,b[1]+ys)))+.95
    bz=[b[2] for b in BEADS]; print("beads",[[round(t,2) for t in b] for b in BEADS]); path=[(BEADS[0][0]+1.0,BEADS[0][1]-3.2,BEADS[0][2]-1.0),(BEADS[0][0]+.3,BEADS[0][1]-1.8,BEADS[0][2]-.5)]+[tuple(b[:3]) for b in BEADS]+[(BEADS[-1][0]-.6,BEADS[-1][1]+1.8,BEADS[-1][2]-.5),(BEADS[-1][0]-1.8,BEADS[-1][1]+3.0,BEADS[-1][2]-1.05)]; C=spline(path,620)
    for a in range(3):                                  # three strands laid together
        T,U,W_=frames(C); L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]); f=L*4.2+a*2*pi/3; k.add(tube(C+(U*np.cos(f)[:,None]+W_*np.sin(f)[:,None])*.12,.125,8),"LmCord",.35,var=.3+.2*a)
    for a,b in zip(BEADS,BEADS[1:]):                   # gold spacers between the beads
        m=(A_(a[:3])+A_(b[:3]))/2; ax=unit(A_(b[:3])-A_(a[:3])); s1=unit(np.cross(ax,[0,0,1.])); M=np.stack([s1,np.cross(ax,s1),ax],1); j=int(np.argmin(np.linalg.norm(C-m,axis=1))); prof=[(.0,-.24),(.44,-.24),(.60,-.17),(.64,0),(.60,.17),(.44,.24),(0,.24)]; k.add(lathe(prof,40,lambda t,z:1+.05*np.cos(t*14)),"LmCord",.25,M=M,at=C[j])
    k.save(1.2,32); json.dump(BEADS,open(W+r"\beads.json","w"))
def arrows():
    """arrows round their own point, straight up; feathers at the top"""
    for vi,(name,L,brk) in enumerate((("SM_Lm_ArrowA",14.2,0),("SM_Lm_ArrowB",13.0,0),("SM_Lm_ArrowC",9.4,1))):
        k=Kit(name,30+vi); r=np.random.default_rng(50+vi); z=np.linspace(0,L,60); C=np.stack([.07*np.sin(z*.35+vi),.05*np.sin(z*.28),z],1); k.add(tube(C,np.interp(z,[0,1,L*.5,L],[.17,.20,.21,.175]),20,lambda a,t:1+.03*np.sin(a*7+t*8)),"LmShaft",.4)
        if brk:
            for i in range(9): a=r.uniform(0,2*pi); st=C[-1]+A_([.13*math.cos(a),.13*math.sin(a),-.2]); k.add(tube(np.stack([st,st+A_([.03,.02,.5+r.uniform(0,.7)]),st+A_([.1*math.cos(a),.1*math.sin(a),.8+r.uniform(0,1.1)])]),[.075,.05,.01],5),"LmShaft",0,var=.95)
            st=C[-1]+A_([.12,0,.1]); d=unit(A_([.72,.15,-.68])); z2=np.linspace(0,4.7,26); C2=st+z2[:,None]*d+A_([0,0,-.02])*z2[:,None]**2; k.add(tube(C2,.175,18),"LmShaft",.4); fl=(C2,.9,3.9)
        else: fl=(C,L-4.4,L-.75)
        c,z0,z1=fl; T,U,W_=frames(c); Ls=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]); ev=lambda s,A:np.stack([np.interp(s,Ls,A[:,i]) for i in range(3)],-1)
        for f in range(3):
            a=f*2*pi/3+.4+vi; m,nw=120,16; s=np.linspace(0,1,m); w=np.linspace(0,1,nw); S,Wg=np.meshgrid(s,w,indexing='ij'); wd=1.02*np.interp(s,[0,.12,.45,.80,.93,1],[.02,.42,.86,1.0,.92,.55]); nt=np.zeros(m)
            for _ in range(6): c0=r.uniform(.12,.95); nt=np.maximum(nt,r.uniform(.25,.85)*np.clip(1-np.abs(s-c0+0)/r.uniform(.010,.030),0,1))
            zz=z0+(z1-z0)*(S+.16*Wg*wd[:,None]); wdt=wd[:,None]*(1-nt[:,None]*Wg)*(1+.03*np.sin(S*160)); dirv=ev(zz,U)*math.cos(a)+ev(zz,W_)*math.sin(a); sidev=-ev(zz,U)*math.sin(a)+ev(zz,W_)*math.cos(a); P=ev(zz,c)+dirv*(.17+wdt*Wg)[...,None]+sidev*(.10*np.sin(Wg*2.2+f)*wdt+.04*np.sin(S*13+f)*Wg)[...,None]; h=.030+.022*np.sin((S*(z1-z0)+Wg*.15)*2*pi/.16)*(Wg>.08)-.012*Wg; k.add(orient(*plate(P,h,h*.9)),"LmFeather",.3+.2*np.r_[S.ravel(),S.ravel()],var=r.random())
        for q0 in(z0-.35,z1+.05):
            t=np.linspace(0,6*2*pi,150); s_=q0+t/(2*pi)*.075; k.add(tube(ev(s_,c)+(ev(s_,U)*np.cos(t)[:,None]+ev(s_,W_)*np.sin(t)[:,None])*.205,.045,6),"LmHair",.1)
        if not brk or 1:
            e=ev(A_([Ls[-1]]),c)[0]; tt=T[-1]; k.add(tube(np.stack([e-tt*.15,e+tt*.1,e+tt*.32,e+tt*.36]),[.21,.23,.22,.12],16),"LmIvory",.4)
        k.save(1.3,32)
def die():
    """old ivory, 5 m, origin its middle"""
    a=2.5; v=Vol((-2.8,)*3,(2.8,)*3,.035); X,Y,Z=np.broadcast_arrays(v.X,v.Y,v.Z); n1=noise3(v,2.0,3,3); n2=noise3(v,.5,4,2); rr=.52; q=[np.maximum(np.abs(c)-(a-rr-.03*i),0) for i,c in enumerate((X,Y,Z))]; d=np.sqrt(q[0]**2+q[1]**2+q[2]**2)-rr; d=d+.045*n1+.012*n2; d=np.maximum(d,(np.sqrt(X*X+Y*Y+Z*Z)-3.62)*.9)
    for c,r in(((2.5,-2.4,2.3),.95),((-2.6,-2.3,-.3),.55),((2.5,2.3,-1.2),.6),((-2.3,-2.5,2.45),.45)): d=smax(d,-(np.sqrt((X-c[0])**2+(Y-c[1])**2+(Z-c[2])**2)-r+.16*n2+.10*n1),.05)
    pip=np.full(v.n,9.,f32); s=1.18; faces={(1,1):[(0,0)],(1,-1):[(-s,-s),(-s,0),(-s,s),(s,-s),(s,0),(s,s)],(0,-1):[(-s,-s),(0,0),(s,s)],(0,1):[(-s,-s),(-s,s),(s,-s),(s,s)],(2,1):[(-s,-s),(-s,s),(0,0),(s,-s),(s,s)],(2,-1):[(-s,s),(s,-s)]}
    # y axis carries 1/6, x axis 3/4, z axis 5/2
    for (ax,sg),L in faces.items():
        o=[(1,2),(0,2),(0,1)][ax]; G_=(X,Y,Z)
        for j,(p,w) in enumerate(L): r2=np.sqrt((G_[o[0]]-p)**2+(G_[o[1]]-w)**2+((G_[ax]-sg*(a+.12))*1.35)**2); pip=np.minimum(pip,r2-(.66 if len(L)==1 else .50))
    d=smax(d,-pip,.05); gr=pip-.17; d=d-0; d=np.maximum(d,-(np.maximum(np.abs(gr)-.035,0)-.0+np.where(np.abs(gr)<.035,-.03,0))*1.)
    def cut(ax,sg,pts,w): 
        G_=(X,Y,Z); o=[(1,2),(0,2),(0,1)][ax]; A0=[(v.Y[0,:,0],v.Z[0,0]),(v.X[:,0,0],v.Z[0,0]),(v.X[:,0,0],v.Y[0,:,0])][ax]; g=np.meshgrid(*A0,indexing='ij'); l=np.expand_dims(line2(*g,pts),ax); return l,np.where(sg*G_[ax]>0,1,0)
    for ax,sg,p0,p1,sd in((1,-1,(-2.4,1.6),(.8,-.3),3),(1,-1,(-.6,.5),(-.2,-1.6),5),(0,1,(-2.3,-.6),(1.0,1.9),7),(2,1,(-2.4,-1.9),(.6,.4),9),(0,-1,(2.4,1.2),(-.6,-.4),11)): l,on=cut(ax,sg,crack(p0,p1,12,.10,sd),.05); dep=np.abs((X,Y,Z)[ax]); d=np.where(on>0,np.maximum(d,-np.maximum(l-.035,(2.2-dep))),d)
    P,Q=nets(v,d.astype(f32)); P,Q=drop_bits(P,Q,500); P=relax(P,Q,1,.4); P,T=reduce(P,Q,90000); pv=map_coordinates(pip,((P-v.lo)/v.h).T,order=1); k=Kit("SM_Lm_Die",40); cen=P[T].mean(1); pc=map_coordinates(pip,((cen-v.lo)/v.h).T,order=1); bl=pc<.13; g=.35+.5*np.clip(pnoise(P,1.6,3)+.1,0,1)
    k.add((P,T[~bl]),"LmIvory",g,var=.5); k.add((P,T[bl]),"LmPip",0,var=.5); k.move(rot(28)@rot(0,-19,13)); k.save(1.8,40)
def ring():
    """a silver band round the braid: axis x, inside radius 1.9, 1.5 m wide"""
    k=Kit("SM_Lm_Ring",50); nt=460; w=np.linspace(-.78,.78,84); th=np.linspace(0,2*pi,nt,endpoint=False); Wg,Th=np.meshgrid(w,th,indexing='ij'); S=Th*2.1; aw=np.abs(Wg); oval=1+.018*np.cos(2*Th+.7); R0=2.02*oval; P=np.stack([Wg,R0*np.cos(Th),R0*np.sin(Th)],-1); N=np.stack([0*Wg,np.cos(Th),np.sin(Th)],-1)
    h=.10+.17*np.clip(1-((aw-.66)/.12)**2,0,1)**.5; n=12; per=2*pi/n                                                    # two strands plaited round it
    for a in(0,pi): c=.27*np.sin(Th*n/2+a); over=np.cos(Th*n/2+a)*.5+.5; h=np.maximum(h,.10+(.13+.12*over)*np.clip(1-((Wg-c)/.155)**2,0,1)**.55-.05*bump(np.abs(Wg-c),.03)*1)
    bd=np.hypot(((Th*2.1)%(.22))-.11,aw-.49); h=np.maximum(h,.10+.07*np.sqrt(np.clip(1-(bd/.075)**2,0,1))); q=P.reshape(-1,3); h=h+(.022*pnoise(q,.9,3)+.007*pnoise(q,.25,4)).reshape(h.shape)-dents(q,9,.35,.10,6).reshape(h.shape); VQ=reduce(*orient(*plate(P,h,.12,cu=True,N=N)),70000); k.add(VQ,"LmSilver",.35+.4*pnoise(VQ[0],.9,8),var=.5); k.save(1.0,40)
if __name__=="__main__":
    for n in (sys.argv[1:] or ["crown","laurel","buckle","belt","beads","arrows","die","ring"]): globals()[n]()
