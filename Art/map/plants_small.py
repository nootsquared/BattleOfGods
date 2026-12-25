"""grass, flowers, ground cover, creepers"""
from plants_lib import *
r0=np.random.default_rng
def disk(r,n,R,p=.6): a=r.random(n)*6.283; q=R*r.random(n)**p; return np.stack([q*np.cos(a),q*np.sin(a),0*a],1),a
def grass(name,seed,n,R,h,w,lean,cb,ct,seg=2,out=.7,pale=.12,heads=None):
    m=M(seed); r=m.r; P,a=disk(r,n,R); yaw=a+r.normal(size=n)*(1.1-out*.6); H=r.uniform(*h,n)*(1-.35*(np.linalg.norm(P,axis=1)/R)**2); ct=np.broadcast_to(ct,(n,3))*(1+r.uniform(-pale,pale,(n,1)))
    P[:,2]=-.02; T,d=m.blades(P,yaw,H,r.uniform(*w,n),r.uniform(*lean,n),cb,ct,seg)
    if heads:
        k=np.argsort(-H)[:heads[0]]; U=nz(d[k]*.75+c3(0,0,.7)); W=np.cross(U,c3(0,0,1)); W=nz(W); N=np.cross(W,U); A=np.minimum(1,H[k]/1.2)
        for j in range(heads[1]):
            for sd in (-1,1):
                b=T[k]-U*(heads[2]*j*.75); u=nz(U+W*sd*.55); m.leaves(*LANCE,b,u,nz(np.cross(N,u)),N,heads[2]*1.15,heads[2]*.5,heads[3],A,N=N*.4+c3(0,0,.7),tip=1.15,base=.85)
    m.save(name,False)
def small():
    B=c3(.075,.125,.036); T1=c3(.215,.315,.075); T2=c3(.255,.330,.085)
    grass("SM_GrassA",1,15,.30,(.13,.25),(.020,.032),(.25,.75),B,T1); grass("SM_GrassB",2,13,.27,(.16,.31),(.018,.028),(.35,.9),B,T2); grass("SM_GrassC",3,18,.34,(.08,.17),(.020,.030),(.3,.8),B,T1*.95)
    grass("SM_GrassTallA",5,16,.30,(.50,.95),(.026,.040),(.35,.85),B*.9,T1,3); grass("SM_GrassTallB",6,18,.34,(.65,1.2),(.024,.036),(.3,.8),B*.9,T2,3,heads=(5,4,.055,c3(.40,.36,.16)))
    grass("SM_GrassGoldA",7,16,.30,(.55,1.05),(.018,.028),(.25,.7),c3(.17,.155,.045),c3(.50,.375,.12),3,heads=(8,5,.060,c3(.62,.44,.15))); grass("SM_GrassGoldB",8,15,.28,(.30,.60),(.018,.028),(.3,.8),c3(.15,.15,.042),c3(.44,.35,.11),2,heads=(5,4,.045,c3(.60,.43,.15)))
def stemmed(m,P,H,col,lean=.25,w=.012):
    r=m.r; n=len(P); yaw=r.random(n)*6.283; T,d=m.blades(P,yaw,H,np.full(n,w),np.full(n,lean),col*.8,col,2); return T,d
def low_leaves(m,n,R,L,W,col,tpl=OVAL,rise=.35,A=.02,z=.015):
    r=m.r; P,a=disk(r,n,R); P[:,2]=z; d=np.stack([np.cos(a+r.normal(size=n)*.5),np.sin(a+r.normal(size=n)*.5),0*a],1); ri=r.uniform(.3,1,n)*rise; U=nz(d+c3(0,0,1)*ri[:,None]); Wd=np.stack([-d[:,1],d[:,0],0*a],1); N=np.cross(U,Wd)
    m.leaves(*tpl,P,U,Wd,N,r.uniform(*L,n),r.uniform(*W,n),np.broadcast_to(col,(n,3))*(1+r.uniform(-.15,.15,(n,1))),0,A,bend=.35,N=N*.35+c3(0,0,.8),gb=.25)
def flower(name,seed,n,R,h,rad,petals,col,cen,leafcol=G_MID,wide=.9,cup=.3,face=.75,tpl=PETAL,leaf=(12,(.09,.16),(.03,.05)),lt=OVAL,cr=.24):
    m=M(seed); r=m.r; P,a=disk(r,n,R); H=r.uniform(*h,n); T,d=stemmed(m,P,H,leafcol*1.1); N=nz(d*(1-face)+c3(0,0,face)+r.normal(size=(n,3))*.18); A=np.minimum(1,H/1.2)
    flowers(m,T,N,r.uniform(*rad,n),petals,col,cen,tpl,wide,cup,A,cr=cr)
    if leaf: low_leaves(m,leaf[0],R*.9,leaf[1],leaf[2],leafcol,lt)
    m.save(name,False)
def meadow():
    flower("SM_FlwDaisy",11,8,.26,(.12,.26),(.040,.055),8,WHITE,YEL*.95,wide=.85,cup=.12,cr=.30)
    flower("SM_FlwGold",12,8,.26,(.14,.30),(.040,.055),5,c3(.86,.56,.07),c3(.70,.30,.03),wide=1.1,cup=.45)
    flower("SM_FlwPink",13,9,.28,(.10,.24),(.038,.052),5,c3(.82,.46,.50),c3(.86,.70,.35),wide=1.05,cup=.2)
    flower("SM_FlwViolet",14,11,.27,(.08,.18),(.032,.044),5,c3(.30,.14,.52),c3(.86,.62,.14),wide=1.05,cup=.15,leaf=(14,(.07,.12),(.05,.07)))
    flower("SM_FlwPoppy",15,6,.28,(.30,.52),(.070,.090),4,c3(.70,.060,.030),c3(.035,.025,.030),wide=1.3,cup=.55,leaf=(10,(.14,.24),(.025,.04)),lt=LANCE,cr=.22)
    flower("SM_FlwCoral",16,8,.28,(.12,.26),(.042,.056),6,CORAL*1.05,c3(.85,.55,.10),wide=.95,cup=.35)
    # iris: sword leaves, three falls and three standards
    m=M(17); r=m.r; n=14; P,a=disk(r,n,.22); m.blades(P,a,r.uniform(.35,.70,n),r.uniform(.035,.05,n),r.uniform(.15,.45,n),c3(.06,.12,.045),c3(.17,.29,.10),2); n=4; P,a=disk(r,n,.16); H=r.uniform(.55,.80,n); T,d=stemmed(m,P,H,G_MID,.12,.018); A=H/1.2; U0=c3(0,0,1)
    flowers(m,T,np.broadcast_to(U0,(n,3)),.10,3,c3(.20,.14,.62),None,PETAL,.75,-.55,A); flowers(m,T,np.broadcast_to(U0,(n,3)),.085,3,c3(.34,.26,.74),c3(.85,.58,.10),PETAL,.8,1.5,A,cr=.2); m.save("SM_FlwIris",False)
    # foxglove: a spire of hanging bells
    m=M(18); r=m.r; n=3; P,a=disk(r,n,.16); H=r.uniform(.75,1.15,n); T,d=stemmed(m,P,H,G_MID,.10,.022)
    for i in range(n):
        for k in range(13):
            t=.40+.58*k/12; z=H[i]*t*.98; c=P[i]+d[i]*.10*H[i]*t**1.8+c3(0,0,z); an=k*2.4; o=c3(math.cos(an),math.sin(an),0); s=.060*(1.25-t*.85); u=nz(o-c3(0,0,.55)); w=c3(-math.sin(an),math.cos(an),0); f=np.cross(u,w); ring=np.linspace(0,6.283,6,endpoint=False)
            V=np.stack([c+u*l*s+ (w*np.cos(ring)[:,None]+f*np.sin(ring)[:,None])*q*s for l,q in((0,.18),(.8,.42),(1.35,.62))]); m.sheet(V[::-1],c3(.58,.20,.42)*(1+.25*(k%2)),t**1.7*H[i]/1.2,"Leaf",colfn=lambda W,N,C:C*1.)
    low_leaves(m,13,.10,(.22,.36),(.09,.13),G_MID*.95,OVAL,.55,.05); m.save("SM_FlwFoxglove",False)
    # clover, petals, mushrooms, moss
    m=M(19); r=m.r; n=34; P,a=disk(r,n,.34,.5); P[:,2]=r.uniform(.04,.085,n)
    for k in range(3):
        an=a+k*2.094; d=np.stack([np.cos(an),np.sin(an),0*an+.12],1); w=np.stack([-np.sin(an),np.cos(an),0*an],1); m.leaves([(0,0,0),(.55,-.5,.06),(.55,.5,.06),(1,-.28,.1),(1,.28,.1),(.9,0,0)],[(0,2,1),(1,2,5),(1,5,3),(2,4,5)],P,nz(d),w,np.broadcast_to(c3(0,0,1),(n,3)),.062,.058,np.broadcast_to(c3(.12,.23,.055),(n,3))*(1+r.uniform(-.15,.2,(n,1))),.03,N=np.broadcast_to(c3(0,0,1),(n,3)))
    P,a=disk(r,4,.28); P[:,2]=.11; m.balls(P,.022,c3(.80,.72,.66),.05); m.save("SM_Clover",False)
    for nm,sd,c in (("SM_PetalsWhite",20,c3(.86,.72,.70)),("SM_PetalsCoral",21,CORAL),("SM_PetalsGold",22,c3(.82,.54,.12))):
        m=M(sd); r=m.r; n=20; P,a=disk(r,n,.75,.62); P[:,2]=r.uniform(.008,.02,n); N=nz(c3(0,0,1)+r.normal(size=(n,3))*.12); U,W=frame(N,r); m.leaves(*PETAL,P,U,W,N,r.uniform(.045,.07,n),r.uniform(.04,.055,n),np.broadcast_to(c,(n,3))*(1+r.uniform(-.12,.1,(n,1))),0,N=np.broadcast_to(c3(0,0,1),(n,3))); m.save(nm,False)
    m=M(23); r=m.r
    for i in range(7):
        q=r.normal(size=2)*.11; h=r.uniform(.05,.17); R=r.uniform(.035,.075); le=r.normal(size=2)*.03; b=c3(q[0],q[1],0); t=c3(q[0]+le[0],q[1]+le[1],h); m.tube([b,lerp(b,t,.5)+c3(0,0,.005),t],[.014,.010,.009],6,c3(.72,.64,.52),slot="Leaf")
        an=np.linspace(0,6.283,10,endpoint=False); V=np.stack([np.stack([t[0]+np.cos(an)*q_*R,t[1]+np.sin(an)*q_*R,np.full(10,t[2]+z_*R)],1) for q_,z_ in((.25,-.05),(.95,-.18),(1,.0),(.75,.42),(.35,.62))]); m.sheet(V,c3(.74,.62,.48),0,"Leaf",cap=True,colfn=lambda W,N,C:C*lerp(.62,1.08,np.clip(N[:,2:3]*.8+.4,0,1)))
    m.save("SM_Mushrooms",False)
    for nm,sd,k in (("SM_MossA",24,5),("SM_MossB",25,7)):
        m=M(sd); r=m.r
        for i in range(k):
            q=r.normal(size=2)*(.16 if k==5 else .24); R=r.uniform(.12,.26); m.ball((q[0],q[1],-R*.12),(R,R*r.uniform(.8,1.1),R*r.uniform(.32,.5)),c3(.120,.185,.045),(6,10),lump=.10,seed=i+sd,colfn=lambda W,N,C:C*lerp(.62,1.35,np.clip(N[:,2:3],0,1)),gb=lambda W:np.clip(1-W[:,2]/.07,0,1)*.8)
        m.save(nm,False)
    # ferns: arching fronds with paired leaflets
    for nm,sd,k,L in (("SM_FernA",26,8,(.45,.70)),("SM_FernB",27,10,(.65,1.0))):
        m=M(sd); r=m.r
        for i in range(k):
            a=6.283*i/k+r.normal()*.2; l=r.uniform(*L); d=c3(math.cos(a),math.sin(a),0); w=c3(-math.sin(a),math.cos(a),0); rise=r.uniform(.75,1.15); ts=np.linspace(.14,1,11); f=lambda t:d*(l*.95*t)+c3(0,0,1)*l*(rise*t-1.05*rise*t*t*.72); col=c3(.10,.20,.055)*r.uniform(.85,1.2)
            P=np.array([f(t) for t in ts]); Tn=nz(np.gradient(P,axis=0)); Nn=nz(np.cross(Tn,np.broadcast_to(w,Tn.shape))); Nn*=np.sign(Nn[:,2:3]+1e-6); s=l*.30*np.sin(np.pi*np.clip(ts*.86+.12,0,1))**.8; A=ts**1.7*l*.45
            for sd_ in (-1,1): u=nz(w*sd_+Tn*.45); m.leaves(*LANCE,P,u,nz(np.cross(Nn,u)),Nn,s,l*.092,col*(1+.35*ts)[:,None],A,A*1.1,bend=.15,N=Nn*.4+c3(0,0,.7))
            V=np.stack([np.stack([f(t)-w*.007,f(t)+w*.007]) for t in np.linspace(0,1,6)]); m.sheet(V,col*.8,np.linspace(0,1,6)**1.7*l*.45,"Leaf",close=False)
        m.save(nm,False)
def water():
    for nm,sd,n,fl in (("SM_LilyA",31,6,2),("SM_LilyB",32,8,1)):
        m=M(sd); r=m.r; pts=[]
        for i in range(n):
            for _ in range(40):
                q=r.uniform(-.75,.75,2); R=r.uniform(.15,.30)
                if all(np.hypot(*(q-p[:2]))>.95*(R+p[2]) for p in pts): break
            else: continue
            pts.append((q[0],q[1],R)); a0=r.random()*6.28; an=a0+np.linspace(.22,6.06,13); rr=R*(1+.03*np.sin(an*5)); z=.012+r.uniform(0,.012); V=np.concatenate([[(q[0],q[1],z-.004)],np.stack([q[0]+np.cos(an)*rr*.82,q[1]+np.sin(an)*rr*.82,np.full(13,z)],1),np.stack([q[0]+np.cos(an)*rr,q[1]+np.sin(an)*rr,np.full(13,z+.018)],1)])
            F=[(0,1+j,2+j) for j in range(12)]+[(1+j,14+j,15+j) for j in range(12)]+[(1+j,15+j,2+j) for j in range(12)]; c=c3(.085,.20,.075)*r.uniform(.85,1.25); C=np.concatenate([[c*1.15],np.tile(c,(13,1)),np.tile(c*1.45,(13,1))]); m.add(V,F,(0,0,1),C,0)
        for p in pts[:fl]:
            C=np.array([[p[0]+.05,p[1]+.02,.05]]); N=c3(0,0,1)[None]; flowers(m,C,N,.15,8,c3(.84,.66,.74),None,PETAL,.95,.35); flowers(m,C+c3(0,0,.01),N,.115,7,c3(.90,.80,.80),c3(.85,.55,.10),PETAL,.95,.95,cr=.25)
        m.save(nm,False)
    m=M(33); r=m.r; n=16; P,a=disk(r,n,.30); T,d=m.blades(P,a,r.uniform(.9,1.7,n),r.uniform(.022,.034,n),r.uniform(.05,.35,n),c3(.075,.12,.045),c3(.24,.31,.10),3); n=6; P,a=disk(r,n,.22); H=r.uniform(1.2,1.75,n); T,d=stemmed(m,P,H,c3(.16,.21,.07),.08,.016)
    for t,h in zip(T,H): m.tube([t-c3(0,0,.10),t+c3(0,0,.0),t+c3(0,0,.12),t+c3(0,0,.15)],[.012,.024,.022,.006],6,c3(.17,.085,.040),min(1,h/1.2),slot="Leaf")
    m.save("SM_Reeds",False)
def pots():
    CL=c3(.46,.20,.105)
    def pot(m,x,y,R,H,style,seed):
        pr={0:[(.62,0),(.70,.05),(.84,.45),(.95,.80),(1.12,.82),(1.14,.97),(1.02,1),(.90,.97),(.86,.86)],1:[(.45,0),(.50,.06),(.88,.40),(1.0,.62),(.80,.82),(.74,.88),(.92,.95),(.90,1),(.76,.98),(.68,.88)],2:[(.72,0),(.80,.06),(1.05,.55),(1.12,.86),(1.18,.88),(1.18,1),(1.04,1),(.98,.88)]}[style]
        a=np.linspace(0,6.283,16,endpoint=False); V=np.stack([np.stack([x+np.cos(a)*R*q,y+np.sin(a)*R*q,np.full(16,H*z)],1) for q,z in pr]); V=V+noise(V.reshape(-1,3),R,seed).reshape(*V.shape[:2],1)*c3(1,1,0)*R*.012
        def cf(W,N,C): z=W[:,2:3]/H; b=((z>.60)&(z<.72)).astype(float); return C*lerp(.72,1.12,np.clip(z*1.2,0,1))*(1+.10*noise(W,R,seed)[:,None])*(1-b)+c3(.70,.62,.48)*b*.9
        m.sheet(V,CL*(1+.12*math.sin(seed*9)),0,"Clay",colfn=cf); m.ball((x,y,H*.86),(R*.80,R*.80,H*.05),c3(.07,.05,.04),(4,10),slot="Clay")
    def fill(m,x,y,R,H,col,cen,n,h,rad,pet):
        r=m.r; P,a=disk(r,n,R*.7); P+=c3(x,y,H*.88); HH=r.uniform(*h,n); T,d=m.blades(P,a,HH,np.full(n,.012),np.full(n,.55),G_MID*.8,G_MID,2); flowers(m,T,nz(d*.45+c3(0,0,.8)),r.uniform(*rad,n),pet,col,cen,PETAL,1.,.3,HH/1.2*.6)
        k=26; P,a=disk(r,k,R*.75); P+=c3(x,y,H*.9); d=np.stack([np.cos(a),np.sin(a),0*a],1); U=nz(d+c3(0,0,1)*r.uniform(-.1,1.3,(k,1))); W=np.stack([-np.sin(a),np.cos(a),0*a],1); N=np.cross(U,W); N*=np.sign(N[:,2:3]+1e-6); m.leaves(*OVAL,P,U,W,N,r.uniform(.10,.20,k),r.uniform(.05,.075,k),np.broadcast_to(c3(.11,.21,.06),(k,3))*(1+r.uniform(-.2,.25,(k,1))),.02,.06,bend=.4,N=N*.3+c3(0,0,.7)+d*.3)
    for nm,sd,L in (("SM_PotA",41,[(0,0,.15,.20,0,CORAL,9)]),("SM_PotB",42,[(0,0,.17,.24,1,c3(.86,.56,.07),9)]),("SM_PotC",43,[(0,0,.20,.17,2,WHITE,14)]),("SM_PotD",44,[(0,0,.16,.21,0,c3(.30,.14,.52),12)]),("SM_PotGroup",45,[(0,0,.19,.26,1,CORAL,11),(.40,.10,.14,.17,0,WHITE,9),(.16,-.34,.15,.15,2,c3(.30,.14,.52),10),(-.30,.20,.12,.16,0,c3(.86,.56,.07),7)])):
        m=M(sd)
        for x,y,R,H,s,c,n in L: pot(m,x,y,R,H,s,sd+x); fill(m,x,y,R,H,c,YEL if c is not YEL else c3(.5,.2,.03),n,(.10,.24),(.034,.050),5)
        m.save(nm)
def creepers():
    """walls: x along, y towards the people, hanging from z 0 down; the bank leans back 14 degrees, so y runs out as it falls"""
    lean=.25
    def strands(m,X,Z0,Ln,col,dens,L,W,tpl,fl=None,wander=.35,out=.10,leanv=lean):
        r=m.r
        for x,z0,l in zip(X,Z0,Ln):
            k=max(6,int(l/.12)); t=np.linspace(0,1,k); px=x+np.cumsum(r.normal(size=k))*wander*.12+math.sin(x*7)*.05; pz=z0-l*t; fall=np.clip(z0-pz-z0,0,4.6); py=(1.3*(1-(1-fall/4.6)**1.35) if leanv>.1 else fall*leanv)+out*(.5+.5*np.sin(t*5+x*3)); P=np.stack([px,py,pz],1); m.tube(P[::2] if k>8 else P,np.linspace(.014,.005,len(P[::2] if k>8 else P)),4,BARK,slot="Leaf")
            n=max(4,int(l*dens)); s=r.random(n)**.85; Q=np.stack([np.interp(s,t,P[:,i]) for i in range(3)],1)+r.normal(size=(n,3))*c3(.13,.025,.05); N=nz(c3(0,1,.35)+r.normal(size=(n,3))*.28); U,Wd=frame(N,r,c3(0,0,-1.)); sz=r.uniform(.7,1.25,n)*(1-.35*s); g=np.broadcast_to(col,(n,3))*(1+r.uniform(-.22,.25,(n,1)))*lerp(.85,1.2,s)[:,None]
            m.leaves(*tpl,Q,U,Wd,N,L*sz,W*sz,g,.02,.05,bend=.18,N=nz(N*.45+c3(0,.6,.45)))
            if fl: q=r.choice(n,max(1,int(n*fl[0]))); flowers(m,Q[q]+N[q]*.05,N[q],fl[2]*r.uniform(.8,1.2,len(q)),fl[3],fl[1],fl[4],PETAL,1.15,.45,.05,cr=.3)
    I=c3(.070,.150,.045); r=r0(5)
    def cur(nm,sd,w,l,n,col=I,dens=17,L=.135,W=.125,tpl=IVY,**k): m=M(sd); q=m.r; X=np.linspace(-w/2,w/2,n)+q.normal(size=n)*.08; strands(m,X,q.uniform(.0,.25,n),q.uniform(*l,n)*(1-.5*abs(X/w*2)**2.5),col,dens,L,W,tpl,**k); m.save(nm)
    cur("SM_IvyA",51,2.2,(1.6,4.2),13); cur("SM_IvyB",52,3.2,(1.0,2.8),18); cur("SM_IvyC",53,1.4,(2.5,4.9),9); cur("SM_IvyShort",54,2.6,(.35,.95),17,leanv=.05)
    cur("SM_RoseClimb",55,2.6,(2.2,4.4),13,c3(.085,.165,.045),27,.13,.08,OVAL,fl=(.11,CORAL,.060,7,CORAL*.6)); cur("SM_GoldClimb",56,2.4,(1.6,3.8),12,c3(.12,.21,.05),27,.13,.075,OVAL,fl=(.12,c3(.86,.56,.07),.048,5,c3(.7,.3,.03))); cur("SM_WistClimb",57,2.4,(1.2,3.0),12,c3(.12,.21,.06),24,.15,.07,LANCE)
    # wisteria-like violet clusters added on their own mesh so Basin can hang them
    m=M(58); r=m.r
    for i in range(9):
        x=r.uniform(-1.1,1.1); z0=r.uniform(-.9,0); l=r.uniform(.35,.65); n=int(l*85); t=r.random(n); q=(1-t)**.7*.085+.012; a=r.random(n)*6.283; P=np.stack([x+np.cos(a)*q,.16+np.sin(a)*q-z0*lean,z0-l*t],1); N=nz(np.stack([np.cos(a),np.sin(a)+.5,0*a+.3],1)); U,W=frame(N,r); m.leaves(*PETAL,P,U,W,N,.050,.052,lerp(c3(.50,.36,.72),c3(.24,.12,.50),t[:,None]),.05,.05+.1*t,tip=1.1,base=.9)
    n=70; P=np.stack([r.uniform(-1.2,1.2,n),r.uniform(.03,.14,n),r.uniform(-.9,.12,n)],1); P[:,1]-=P[:,2]*lean; N=nz(c3(0,1,.4)+r.normal(size=(n,3))*.3); U,W=frame(N,r,c3(0,0,-1.)); m.leaves(*LANCE,P,U,W,N,.17,.06,np.broadcast_to(c3(.12,.21,.06),(n,3))*(1+r.uniform(-.2,.3,(n,1))),.02,.06,N=nz(N*.5+c3(0,.6,.4))); m.save("SM_Wisteria")
    # hanging roots and moss drapes for lips and arches
    for nm,sd,n,l,R in (("SM_RootHangA",61,9,(.6,2.0),.045),("SM_RootHangB",62,13,(.3,.95),.032)):
        m=M(sd); r=m.r
        for i in range(n):
            x=r.uniform(-1,1); L=r.uniform(*l); k=9; t=np.linspace(0,1,k); P=np.stack([x+np.cumsum(r.normal(size=k))*.035*L**.5,.06+.10*np.sin(t*4+i)*t+L*t*.10,.15-L*t],1); m.tube(P,R*(1-t*.86)*r.uniform(.5,1.2),6,BARK*r.uniform(.8,1.2),np.clip(t,0,1)**2*L*.05,ridge=.12,k=3,seed=i)
            for j in range(r.integers(1,4)): q=r.integers(3,k-1); s=np.linspace(0,1,4); d=c3(r.normal()*.12,.05,-.22*L); m.tube(P[q]+d*s[:,None]+c3(1,0,0)*(np.sin(s*3)*.03)[:,None],R*.35*(1-s*.8),4,BARK*.95,.02,seed=j)
        m.save(nm)
    m=M(63); r=m.r
    for i in range(11):
        x=-1.2+2.4*i/10+r.normal()*.05; l=r.uniform(.35,1.1); w=r.uniform(.12,.2); t=np.linspace(0,1,7); s=np.linspace(-1,1,5); V=np.stack([np.stack([x+s*w*(1-q**2.2)*(1+.15*np.sin(q*9+s*3)),.05+.05*(1-s*s)+0*s+q*l*.16,.08-q*l+.03*np.cos(s*5+i)],1) for q in t]); m.sheet(V,c3(.150,.210,.065)*r.uniform(.85,1.15),np.linspace(0,1,7)**1.6*l*.10,"Leaf",close=False,flip=True,colfn=lambda W,N,C:C*lerp(1.25,.75,np.clip(-W[:,2:3]/1.,0,1)))
    m.N=[nz(q*.5+c3(0,.6,.5)) for q in m.N]; m.save("SM_MossDrape")
def lips():
    """grass that hangs over the brow of a bank (origin on the brow, y towards the people), and ivy clumps that sit on a wall"""
    for nm,sd,cb,ct,hd in (("SM_LipA",64,c3(.060,.100,.034),c3(.200,.280,.075),None),("SM_LipB",65,c3(.052,.092,.032),c3(.170,.255,.070),None),("SM_LipGold",66,c3(.12,.12,.040),c3(.46,.35,.12),1)):
        m=M(sd); r=m.r; n=84; x=r.uniform(-.85,.85,n); back=r.random(n); P=np.stack([x,.10-.75*back,.02+.05*back+0*x],1); L=r.uniform(.45,1.05,n)*(1-.35*back); w=r.uniform(.030,.046,n); hd_=r.normal(size=n)*.35; d=np.stack([np.sin(hd_),np.cos(hd_),0*x],1); q=np.stack([np.cos(hd_),-np.sin(hd_),0*x],1); K=4; up=r.uniform(.35,.75,n)*(1+.5*back); V=[];C=[];A=[];U=[];ph=r.random(n)
        for i,t in enumerate(np.linspace(0,1,K+1)):
            c=P+d*(L*(.62*t-.16*t*t))[:,None]+c3(0,0,1)*(L*(up*t*1.15-(1.15+.55*(1-back))*t*t))[:,None]; ww=w*(1-.75*t**1.7)*.5
            for sx in ((-1,1) if i<K else (0,)): V.append(c+q*(ww*sx)[:,None]); C.append(np.broadcast_to(lerp(cb,ct,t**.9),(n,3))*(1+.12*np.sin(ph*50))[:,None]); A.append(t**1.6*L*.8); U.append(np.stack([ph,np.full(n,(1-t)**2)],1))
        F=[]
        for i in range(K-1): a=2*i; F+=[(a,a+1,a+3),(a,a+3,a+2)]
        F.append((2*K-2,2*K-1,2*K)); V=np.stack(V,1); N=np.broadcast_to((d*.35+c3(0,0,.8))[:,None],V.shape); m.add(V.reshape(-1,3),(np.array(F)[None]+np.arange(n)[:,None,None]*(2*K+1)).reshape(-1,3),N.reshape(-1,3),np.stack(C,1).reshape(-1,3),np.stack(A,1).ravel(),np.stack(U,1).reshape(-1,2))
        m.save(nm,False)
    for nm,sd,tpl,L,W,ca,cb,fl in (("SM_IvyClumpA",67,IVY,.150,.140,c3(.055,.125,.036),c3(.160,.270,.070),None),("SM_IvyClumpB",68,IVY,.125,.115,c3(.070,.140,.036),c3(.210,.310,.080),None),("SM_LeafClumpC",69,OVAL,.140,.085,c3(.085,.150,.036),c3(.270,.350,.090),None)):
        m=M(sd); r=m.r; n=95; a=r.random(n)*6.283; q=.62*r.random(n)**.6*(1+.22*np.sin(a*3+sd)); P=np.stack([q*np.cos(a)*1.15,r.uniform(.02,.17,n)*(1.2-q/.8),q*np.sin(a)-.05],1); N=nz(c3(0,1,.4)+np.stack([np.cos(a)*q*.8,0*a,np.sin(a)*q*.8],1)+r.normal(size=(n,3))*.24); U,Wd=frame(N,r,c3(0,0,-1.)); s=r.uniform(.7,1.3,n)*(1.15-.5*q); g=lerp(ca,cb,np.clip(.45+P[:,2:3]*.5+r.normal(size=(n,1))*.22,0,1)); m.leaves(*tpl,P,U,Wd,N,L*s,W*s,g,.02,.045,bend=.2,N=nz(N*.45+c3(0,.55,.5)))
        for i in range(3): x=r.uniform(-.35,.35); l=r.uniform(.5,.9); t=np.linspace(0,1,7); m.tube(np.stack([x+.08*np.sin(t*5+i),.03+0*t,.2-l*t],1),.010*(1-.6*t),4,BARK,slot="Leaf"); k=9; u=r.random(k); Q=np.stack([x+.08*np.sin(u*5+i)+r.normal(size=k)*.05,.06+0*u,.2-l*u],1); NN=nz(c3(0,1,.35)+r.normal(size=(k,3))*.25); U,Wd=frame(NN,r,c3(0,0,-1.)); m.leaves(*tpl,Q,U,Wd,NN,L*.8,W*.8,cb*.9,.02,.05,N=nz(NN*.4+c3(0,.6,.5)))
        m.save(nm,False)
if __name__=="__main__":
    import sys
    for f in (small,meadow,water,pots,creepers,lips):
        if len(sys.argv)<2 or f.__name__ in sys.argv: f()
