"""what grows in one area only (PLACES.md)"""
import sys
from plants_small import *; from plants_big import *; import plants_big as PBIG
def heather(nm,sd,col,leaf=c3(.070,.095,.045)):
    m=M(sd); r=m.r; n=26; P,a=disk(r,n,.30,.6); H=r.uniform(.14,.30,n); yaw=a; T,d=m.blades(P,yaw,H,np.full(n,.012),r.uniform(.2,.7,n),leaf,leaf*1.4,2)
    for t in np.linspace(.35,1,6):
        k=n; c=P+d*(.45*H*t**1.8)[:,None]+c3(0,0,1)*(H*t*.9)[:,None]+r.normal(size=(n,3))*.008; m.balls(c,r.uniform(.013,.022,n)*(1.25-.5*t),np.broadcast_to(col,(n,3))*(.75+.4*t)*(1+r.uniform(-.15,.15,(n,1))),H*t/1.2)
    q=30; P,a=disk(r,q,.32); P[:,2]=r.uniform(.02,.10,q); N=nz(r.normal(size=(q,3))*.5+c3(0,0,1)); U,W=frame(N,r); m.leaves(*LANCE,P,U,W,N,.09,.03,leaf*1.3,.03,N=nz(N*.3+c3(0,0,.8))); m.save(nm,False)
def herbs():
    B=c3(.10,.10,.05); heather("SM_HeatherRed",201,c3(.52,.075,.10)); heather("SM_HeatherWhite",202,c3(.80,.76,.74),c3(.10,.13,.09))
    grass("SM_GrassDune",203,20,.26,(.35,.80),(.012,.020),(.35,1.0),c3(.22,.19,.11),c3(.50,.46,.27),3,pale=.18); grass("SM_GrassDuneLow",204,13,.24,(.14,.28),(.012,.018),(.5,1.1),c3(.24,.20,.12),c3(.46,.42,.25),2)
    grass("SM_GrassOrchard",225,14,.30,(.08,.18),(.022,.032),(.3,.9),c3(.10,.15,.035),c3(.26,.36,.085)); grass("SM_Fescue",205,30,.13,(.14,.28),(.010,.015),(.4,1.0),c3(.10,.15,.14),c3(.30,.42,.40),2,out=1.); grass("SM_GrassGrey",206,11,.24,(.12,.28),(.010,.016),(.3,.9),c3(.14,.12,.15),c3(.40,.38,.40),2)
    grass("SM_GrassWheat",207,16,.28,(.70,1.10),(.018,.028),(.18,.5),c3(.26,.21,.055),c3(.62,.45,.13),3,heads=(11,6,.065,c3(.72,.50,.16)))
    # carnation: ruffled red pompoms on grey-green stems
    m=M(208); r=m.r; n=6; P,a=disk(r,n,.14); H=r.uniform(.14,.27,n); T,d=stemmed(m,P,H,c3(.13,.20,.12),.25,.012); A=H/1.2; N=nz(d*.3+c3(0,0,.8)); 
    for R_,k_,cu,f in ((.052,7,.15,.85),(.044,6,.65,1.),(.030,5,1.6,1.2)): flowers(m,T+N*.004,N,R_,k_,c3(.66,.030,.040)*f,None,BLOOM,1.25,cu,A,base=.8,tip=1.2)
    low_leaves(m,16,.13,(.09,.17),(.012,.018),c3(.13,.20,.12),LANCE,1.2,.05); m.save("SM_FlwCarnation",False)
    for nm,sd,fa,st,ey in (("SM_IrisYellow",209,c3(.86,.58,.05),c3(.92,.72,.18),c3(.55,.22,.02)),("SM_IrisBlue",210,c3(.10,.16,.62),c3(.24,.36,.82),c3(.90,.75,.25))):
        m=M(sd); r=m.r; n=15; P,a=disk(r,n,.22); m.blades(P,a,r.uniform(.35,.75,n),r.uniform(.035,.05,n),r.uniform(.15,.45,n),c3(.06,.12,.045),c3(.17,.29,.10),2); n=5; P,a=disk(r,n,.17); H=r.uniform(.55,.85,n); T,d=stemmed(m,P,H,G_MID,.12,.018); A=H/1.2; U0=np.broadcast_to(c3(0,0,1),(n,3)); flowers(m,T,U0,.115,3,fa,None,PETAL,.85,-.5,A); flowers(m,T,U0,.095,3,st,ey,PETAL,.85,1.5,A,cr=.2); m.save(nm,False)
    # crocus: goblets straight from the ground
    m=M(211); r=m.r; n=8; P,a=disk(r,n,.27,.7); H=r.uniform(.07,.13,n); T,d=stemmed(m,P,H,c3(.62,.55,.68),.15,.014); N=nz(d*.2+c3(0,0,1)); flowers(m,T,N,.070,3,c3(.30,.13,.56),None,OVAL,1.25,1.9,.05,base=.7,tip=1.25); flowers(m,T,N,.066,3,c3(.40,.20,.66),c3(.90,.40,.04),OVAL,1.25,2.4,.05,cr=.20,base=.8,tip=1.2)
    k=22; Q=P[r.integers(0,n,k)]+r.normal(size=(k,3))*c3(.02,.02,0); m.blades(Q,r.random(k)*6.283,r.uniform(.07,.14,k),np.full(k,.008),r.uniform(.5,1.,k),c3(.07,.11,.06),c3(.24,.30,.20),2); m.save("SM_Crocus",False)
    # lavender: a grey dome with violet spikes
    m=M(212); r=m.r; n=34; P,a=disk(r,n,.22,.6); rad=np.linalg.norm(P,axis=1)/.22; H=r.uniform(.34,.52,n)*(1.05-.25*rad); T,d=m.blades(P,a,H,np.full(n,.009),.25+.7*rad,c3(.16,.21,.13),c3(.22,.28,.17),2)
    for j in range(5): f=j/4; c=T+nz(d*(.35+.5*rad)[:,None]+c3(0,0,1))*(.022*j); m.balls(c,.0165*(1.15-.5*f),np.broadcast_to(lerp(c3(.26,.14,.50),c3(.48,.32,.74),f),(n,3))*(1+r.uniform(-.12,.12,(n,1))),H/1.2)
    k=40; P,a=disk(r,k,.22); P[:,2]=r.uniform(.02,.12,k); dd=np.stack([np.cos(a),np.sin(a),0*a+1.1],1); U=nz(dd+r.normal(size=(k,3))*.3); W=nz(np.cross(U,r.normal(size=(k,3)))); m.leaves(*LANCE,P,U,W,np.cross(U,W),.14,.016,c3(.21,.27,.17),.04,.1,N=nz(np.cross(U,W)*.2+c3(0,0,.8))); m.save("SM_Lavender",False)
    # sunflowers, tall and dwarf
    for nm,sd,n,h,Rr in (("SM_Sunflower",213,3,(1.35,1.95),.19),("SM_SunflowerLow",214,2,(.20,.30),.095)):
        m=M(sd); r=m.r; P=np.stack([r.uniform(-.28,.28,n),r.uniform(-.2,.2,n),0*np.arange(n)-.03],1)*(1 if n==3 else .45)
        for i in range(n):
            H=r.uniform(*h); an=-math.pi/2+r.normal()*.5; f=c3(math.cos(an),math.sin(an),0); t=np.linspace(0,1,6); Q=P[i]+c3(0,0,1)*(H*t)[:,None]+f*(.10*H*t**4)[:,None]; A=np.minimum(1,t**1.7*H/1.6); m.tube(Q,.017*(H/1.6)**.6*(1.2-.4*t),6,c3(.16,.25,.07),A,slot="Leaf"); C=Q[-1][None]; N=nz(f*.9+c3(0,0,.35))[None]; R=np.array([Rr*r.uniform(.9,1.15)]); a1=A[-1]
            flowers(m,C,N,R,13,c3(.88,.50,.04),None,OVAL,.95,.10,a1,tip=1.1,base=.8); flowers(m,C+N*.012,N,R*.88,11,c3(.92,.60,.07),None,OVAL,.95,.25,a1); m.balls(C-N*R[0]*.05,R*.46,c3(.13,.060,.025),a1); m.balls(C+N*R[0]*.18,R*.27,c3(.20,.10,.035),a1)
            k=max(3,int(H*5)); s=np.linspace(.15,.86,k); an2=np.arange(k)*2.4+i; o=np.stack([np.cos(an2),np.sin(an2),0*an2+.15],1); B=np.stack([np.interp(s,t,Q[:,j]) for j in range(3)],1); W=np.stack([-np.sin(an2),np.cos(an2),0*an2],1); N2=np.cross(nz(o),W); L=(.30 if n==3 else .13)*(1.15-.6*s); m.leaves(*FOLD,B,nz(o),W,N2,L,L*.72,np.broadcast_to(c3(.10,.19,.055),(k,3))*(1+.35*s)[:,None],s**1.7*H/1.6,bend=.35,N=nz(N2*.4+c3(0,0,.7)))
        m.save(nm,False)
    # thistle
    m=M(215); r=m.r; n=4; P,a=disk(r,n,.20); H=r.uniform(.45,.85,n); T,d=stemmed(m,P,H,c3(.16,.21,.15),.15,.022); A=np.minimum(1,H/1.2); m.balls(T,.050,c3(.17,.24,.15),A); U0=nz(d*.15+c3(0,0,1)); flowers(m,T+U0*.02,U0,.095,9,c3(.50,.13,.46),None,LANCE,.75,2.2,A); flowers(m,T+U0*.02,U0,.085,7,c3(.62,.22,.58),None,LANCE,.75,4.,A)
    k=18; q=r.integers(0,n,k); s=r.uniform(.05,.75,k); B=P[q]+c3(0,0,1)*(H[q]*s)[:,None]; an=r.random(k)*6.283; o=np.stack([np.cos(an),np.sin(an),0*an+.45],1); W=np.stack([-np.sin(an),np.cos(an),0*an],1); N2=np.cross(nz(o),W); m.leaves(*IVY,B,nz(o),W,N2,.24*(1.2-.7*s),.12*(1.2-.6*s),c3(.18,.26,.17),s**1.7*H[q]/1.2,bend=.3,N=nz(N2*.4+c3(0,0,.7))); m.save("SM_Thistle",False)
    # white lilies
    m=M(216); r=m.r; n=4; P,a=disk(r,n,.17); H=r.uniform(.28,.52,n); T,d=stemmed(m,P,H,G_MID,.2,.018); A=H/1.2; N=nz(d*.8+c3(0,0,.45)); flowers(m,T,N,.115,3,c3(.90,.88,.82),None,OVAL,.95,.85,A); flowers(m,T,N,.115,6,c3(.86,.83,.74),c3(.86,.50,.08),OVAL,.75,.65,A,cr=.16); k=26; q=r.integers(0,n,k); s=r.uniform(.05,.8,k); an=np.arange(k)*2.4; o=np.stack([np.cos(an),np.sin(an),0*an+.5],1); W=np.stack([-np.sin(an),np.cos(an),0*an],1); N2=np.cross(nz(o),W); m.leaves(*LANCE,P[q]+c3(0,0,1)*(H[q]*s)[:,None],nz(o),W,N2,.17,.030,c3(.12,.23,.07),.1,bend=.4,N=nz(N2*.4+c3(0,0,.7))); m.save("SM_LilyWhite",False)
    # watercress, red moss, laurel's gold leaves, feathers, driftwood, loose oranges
    m=M(217); r=m.r; n=70; P,a=disk(r,n,.42,.55); P[:,2]=r.uniform(.02,.13,n); N=nz(c3(0,0,1)+r.normal(size=(n,3))*.25); U,W=frame(N,r); m.leaves(*PETAL,P,U,W,N,.075,.070,np.broadcast_to(c3(.10,.25,.07),(n,3))*(1+r.uniform(-.25,.35,(n,1))),.03,N=nz(N*.3+c3(0,0,.8))); m.balls(P[:9]+c3(0,0,.05),.012,c3(.85,.83,.76),.03); m.save("SM_Cress",False)
    for nm,sd,cc in (("SM_MossRedA",218,c3(.235,.040,.045)),("SM_MossRedB",219,c3(.190,.032,.050))):
        m=M(sd); r=m.r
        for i in range(6): q=r.normal(size=2)*.22; R=r.uniform(.12,.28); m.ball((q[0],q[1],-R*.12),(R,R*r.uniform(.8,1.1),R*r.uniform(.32,.5)),cc,(6,10),lump=.10,seed=i+sd,colfn=lambda W,N,C:C*lerp(.62,1.35,np.clip(N[:,2:3],0,1)),gb=lambda W:np.clip(1-W[:,2]/.07,0,1)*.5)
        m.save(nm,False)
    m=M(220); r=m.r; n=16; P,a=disk(r,n,.7,.6); P[:,2]=r.uniform(.01,.025,n); N=nz(c3(0,0,1)+r.normal(size=(n,3))*.15); U,W=frame(N,r); m.leaves(*FOLD,P,U,W,N,r.uniform(.10,.15,n),r.uniform(.04,.055,n),np.broadcast_to(c3(.72,.47,.10),(n,3))*(1+r.uniform(-.2,.2,(n,1))),0,N=np.broadcast_to(c3(0,0,1),(n,3))); m.save("SM_GoldLeaves",False)
    m=M(221); r=m.r; n=9; P,a=disk(r,n,.75,.6); P[:,2]=.012; N=nz(c3(0,0,1)+r.normal(size=(n,3))*.15); U,W=frame(N,r); m.leaves([(0,0,0),(.10,-.12,0),(.10,.12,0),(.35,-.5,.12),(.35,.5,.12),(.8,-.42,.12),(.8,.42,.12),(1,0,.05)],[(0,2,1),(1,2,4),(1,4,3),(3,4,6),(3,6,5),(5,6,7)],P,U,W,N,r.uniform(.13,.24,n),r.uniform(.04,.06,n),np.broadcast_to(c3(.84,.82,.78),(n,3)),0,bend=-.12,base=1.05,tip=.95,N=np.broadcast_to(c3(0,0,1),(n,3))); m.save("SM_Feathers",False)
    for nm,sd,L in (("SM_DriftA",222,1.9),("SM_DriftB",223,1.2)):
        m=M(sd); r=m.r; WD=c3(.46,.40,.32); t=np.linspace(0,1,11); P=np.stack([(t-.5)*L,.10*np.sin(t*4),.07+.05*np.sin(t*5)],1); m.tube(P,.085*(1.1-.85*t)*(1+.12*np.sin(t*15)),9,WD,ridge=.22,k=4,seed=sd,wob=.12,twist=.1)
        for j,(q,s) in enumerate(((3,1),(6,-1),(8,1))): u=np.linspace(0,1,6); m.tube(P[q]+np.stack([.30*u*L*.5,s*.28*u,.10*u-.05*u*u],1),.040*(1-.8*u),6,WD*1.05,ridge=.15,k=3,seed=j)
        m.save(nm)
    m=M(224); r=m.r
    for i in range(5): q=r.uniform(-.55,.55,2); R=r.uniform(.055,.068); m.ball((q[0],q[1],R*.9),R,c3(.80,.29,.025),(7,10),colfn=lambda W,N,C:C*lerp(.75,1.15,np.clip(N[:,2:3]*.5+.5,0,1))); m.leaves(*OVAL,np.array([[q[0],q[1],R*1.85]]),np.array([[.8,.4,.3]]),np.array([[-.45,.9,0]]),np.array([[-.2,-.1,.95]]),.09,.04,c3(.10,.20,.05),0)
    m.save("SM_Oranges",False)
def shrooms():
    CP=c3(.42,.72,.95); ST=c3(.55,.66,.72)
    def cap(m,x,y,z,R,h,lean=(0,0),sd=0,hang=False):
        r=m.r; t=np.linspace(0,1,7); s=-1 if hang else 1; b=c3(x,y,z); e=b+c3(lean[0],lean[1],s*h); P=lerp(b,e,t[:,None])+c3(1,0,0)*(np.sin(t*3+sd)*.05*h)[:,None]; m.tube(P,R*(.22-.10*np.sin(t*2.6)+.05*(1-t)**3),9,ST,slot="Glow",colfn=lambda W,N,C:C*lerp(.40,.9,np.clip((W[:,2:3]-z)*s/h,0,1))); e=P[-1]; an=np.linspace(0,6.283,18,endpoint=False); w=1+.05*np.sin(an*3+sd)+.03*np.sin(an*7)
        prof=((.16,-.16),(.60,-.20),(.94,-.24),(1.,-.16),(.96,.02),(.80,.26),(.50,.44),(.18,.52)); V=np.stack([np.stack([e[0]+np.cos(an)*R*q*w,e[1]+np.sin(an)*R*q*w,e[2]+R*zz*np.ones(18)],1) for q,zz in prof])
        def cf(W,N,C): under=(N[:,2:3]<-.25); rad=np.hypot(W[:,0:1]-e[0],W[:,1:2]-e[1])/R; sp=(noise(W,R*.30,sd)[:,None]>.55)&(N[:,2:3]>.2); c=np.where(under,CP*1.25*(.75+.35*np.cos(np.arctan2(W[:,1:2]-e[1],W[:,0:1]-e[0])*18)),CP*lerp(.62,.34,rad)); return np.where(sp,CP*1.35,c)
        m.sheet(V,CP,0,"Glow",cap=True,colfn=cf)
    for nm,sd,L in (("SM_ShroomTall",231,((0,0,.52,1.75),(.62,.18,.34,1.15),(-.45,.30,.26,.80),(.20,-.38,.20,.48),(-.30,-.25,.14,.30))),("SM_ShroomMid",232,((0,0,.30,.85),(.36,.12,.22,.55),(-.28,.16,.18,.42),(.10,-.26,.13,.26),(-.22,-.18,.09,.17),(.42,-.15,.08,.14))),("SM_ShroomLow",233,((0,0,.10,.24),(.16,.05,.08,.17),(-.13,.09,.07,.14),(.05,-.14,.06,.11),(-.16,-.09,.05,.09),(.24,-.08,.045,.08),(-.02,.2,.05,.1)))):
        m=M(sd); r=m.r
        for i,(x,y,R,h) in enumerate(L): cap(m,x,y,-.03,R,h,(r.normal()*.10*h,-.16*h if nm!="SM_ShroomLow" else 0),i+sd)
        m.save(nm)
    # shelves that grow out of a wall (y towards the people), and a cluster that hangs from the roots of the roof
    m=M(234); r=m.r
    for i in range(9):
        x=r.normal()*.55; z=-.9+1.9*r.random(); R=r.uniform(.14,.36); an=np.linspace(-.25,math.pi+.25,14); V=np.stack([np.stack([x+np.cos(an)*R*q,np.sin(an)*R*q*.9-.03,z+R*zz*np.ones(14)+R*.10*(1-np.sin(an))],1) for q,zz in ((.05,-.10),(.7,-.10),(1.,-.03),(1.,.05),(.75,.17),(.05,.25))]); m.sheet(V,CP,0,"Glow",close=False,colfn=lambda W,N,C,x=x,R=R:np.where(N[:,2:3]<-.2,C*1.2,C*lerp(.72,.38,np.clip(np.hypot(W[:,0:1]-x,W[:,1:2])/R*(.85+.15*np.sin(W[:,1:2]*60)),0,1))))
    m.save("SM_ShroomShelf")
    m=M(235); r=m.r
    for i in range(8): L=r.uniform(.20,.75); x,y=r.normal(size=2)*.38; m.tube([(x,y,.15),(x+.03,y,-L*.5),(x,y,-L)],[.018,.012,.012],5,ST*.5,slot="Glow"); R=r.uniform(.06,.15); an=np.linspace(0,6.283,12,endpoint=False); V=np.stack([np.stack([x+np.cos(an)*R*q,y+np.sin(an)*R*q,-L+R*zz*np.ones(12)],1) for q,zz in ((.35,-.42),(.82,-.62),(1.,-.55),(.92,-.15),(.6,.22),(.15,.36))]); m.sheet(V,CP,0,"Glow",cap=True,colfn=lambda W,N,C,L=L:C*lerp(1.2,.45,np.clip((W[:,2:3]+L)/R*.8+.5,0,1)))
    m.save("SM_ShroomHang")
def honey():
    for nm,sd,nx_,nzz_,lo in (("SM_HoneyWallA",241,9,11,0.),("SM_HoneyWallB",242,6,8,0.),("SM_HoneyWallC",245,9,10,2.9)): comb(nm,sd,nx_,nzz_,lo)
    drips()
def comb(nm,sd,nx,nz_,lo):
    AM=c3(.86,.42,.055); WX=c3(.72,.42,.11); WD=c3(.45,.22,.045); bk=lambda z:-1.3*(np.clip(z+lo,0,6.2)/6.2)**1.35+1.3*(lo/6.2)**1.35
    AM=c3(.86,.42,.055); WX=c3(.72,.42,.11); WD=c3(.45,.22,.045)
    m=M(sd); r=m.r; a=.20; px=a*math.sqrt(3); pz=a*1.5; cx0=-(nx-1)*px/2
    for i in range(nx):
        for j in range(nz_):
            x=cx0+i*px+(j%2)*px/2; z=.05+a+j*pz; e=abs((i+.5*(j%2))/(nx-.5)*2-1)
            if e>.80-.28*(j/nz_)**2+r.normal()*.10: continue
            bulge=bk(z)+.16*math.cos(e*1.5)*(1-(2*j/nz_-1)**2*.6)+.02*r.normal(); an=np.arange(6)*math.pi/3+math.pi/6; u=r.random(); d=.17 if u<.55 else .04; hx=np.stack([np.cos(an),0*an,np.sin(an)],1); c=c3(x,bulge,z)
            rings=[c+hx*a*1.0-c3(0,.30,0),c+hx*a*.995,c+hx*a*.80+c3(0,.012,0),c+hx*a*.74-c3(0,d,0)]; V=np.stack(rings); F0=len(m.V); m.sheet(V[:, ::-1],WX*(1+r.uniform(-.12,.12)),0,"Wax",colfn=lambda W,N,C,b=bulge:C*lerp(.42,1.12,np.clip((W[:,1:2]-b+.17)/.17,0,1)))
            k=c-c3(0,d,0); P=np.concatenate([[k+c3(0,.03 if u>=.55 else 0,0)],rings[3]]); m.add(P,[(0,1+(q+1)%6,1+q) for q in range(6)],np.concatenate([[c3(0,1,.1)],hx*.35+c3(0,1,.1)]),(AM*(1.0+.25*r.random()) if u>=.55 else WD*.45),0,slot="Honey" if u>=.55 else "Wax")
    # honey running down from the full cells
    for i in range(4 if nx==9 else 3):
        x=r.uniform(-.55,.55)*nx*px*.45; z0=r.uniform(.45,.8)*nz_*pz; L=r.uniform(.5,1.3); t=np.linspace(0,1,9); m.tube(np.stack([x+.03*np.sin(t*4),.17+.03*np.sin(t*3)-.02*t+bk(z0-L*t),z0-L*t],1),.040*(1-.55*t+.65*np.exp(-((t-.93)/.07)**2)),8,AM,slot="Honey")
    m.save(nm)
def drips():
    AM=c3(.86,.42,.055)
    m=M(243); r=m.r
    for i in range(6): x,y=r.normal(size=2)*.30; L=r.uniform(.25,1.0); t=np.linspace(0,1,11); m.tube(np.stack([x+0*t,y+0*t,.10-L*t],1),.060*np.exp(-t*3.2)+.013+.035*np.exp(-((t-.95)/.05)**2),8,AM,slot="Honey")
    m.save("SM_HoneyDrip")
    m=M(244); r=m.r; an=np.linspace(0,6.283,24,endpoint=False); rr=lambda q:.55*q*(1+.18*np.sin(an*2+1)+.10*np.sin(an*5)); V=np.stack([np.stack([np.cos(an)*rr(q),np.sin(an)*rr(q)*.8,z*np.ones(24)],1) for q,z in ((1.,-.01),(.97,.018),(.85,.03),(.3,.032))]); m.sheet(V,AM,0,"Honey",cap=True); m.save("SM_HoneyPool")
def nest():
    m=M(251); r=m.r; T0=c3(.36,.27,.18); n=620
    for i in range(n):
        a=r.random()*6.283; R=r.uniform(1.55,2.45); z=r.uniform(0,.85)*(1-.35*abs(R-2.)/.5); L=r.uniform(.9,2.3); tl=r.normal()*.35; d=c3(-math.sin(a+tl),math.cos(a+tl),r.normal()*.16); c=c3(R*math.cos(a),R*math.sin(a),z+.08); t=np.linspace(-.5,.5,4); P=c+d*(t*L)[:,None]-c3(math.cos(a),math.sin(a),0)*((t*L)**2/(2*R)*.9)[:,None]; m.tube(P,r.uniform(.018,.045)*np.array([.6,1,1,.4]),5,T0*r.uniform(.6,1.45),slot="Bark")
    an=np.linspace(0,6.283,28,endpoint=False); V=np.stack([np.stack([np.cos(an)*q,np.sin(an)*q,z+.03*np.sin(an*7)],1) for q,z in ((2.15,.0),(2.2,.55),(1.75,.72),(1.3,.42),(.6,.26))]); m.sheet(V,T0*.42,0,"Bark",cap=True)
    for i in range(150): a=r.random()*6.283; R=1.25*r.random()**.5; t=np.linspace(-.5,.5,3); an2=r.random()*6.283; m.tube(c3(R*math.cos(a),R*math.sin(a),.34+.18*(R/1.25)**2+r.random()*.06)+c3(math.cos(an2),math.sin(an2),.05)*(t*r.uniform(.3,.7))[:,None],.010,4,c3(.62,.50,.28)*r.uniform(.8,1.2),slot="Bark")
    for i,(x,y,ax,ti) in enumerate(((-.48,.10,.4,.9),(.42,.38,2.2,.7),(.12,-.55,4.0,1.1))):
        th=np.linspace(.04,math.pi-.04,15); an=np.linspace(0,6.283,20,endpoint=False); H=.44; Rr=.33; prof=np.sin(th)*Rr*(1-.16*np.cos(th)); V=np.stack([prof[:,None]*np.cos(an),prof[:,None]*np.sin(an),np.repeat((np.cos(th)*H)[:,None],20,1)],-1)[::-1]; k=c3(math.cos(ax),math.sin(ax),0); b=np.cross(c3(0,0,1),k); V=V@np.stack([k*math.cos(ti)-c3(0,0,1)*math.sin(ti),b,k*math.sin(ti)+c3(0,0,1)*math.cos(ti)]); V=V+c3(x,y,.36+.36)
        m.sheet(V,c3(.80,.76,.66),0,"Clay",cap=True,colfn=lambda W,N,C,i=i:np.where((noise(W,.085,i+3)[:,None]>.62)|(noise(W,.20,i+9)[:,None]>.95),c3(.30,.21,.15),C*lerp(.8,1.08,np.clip(N[:,2:3]*.5+.5,0,1))))
    k=40; P=np.stack([r.normal(size=k)*1.0,r.normal(size=k)*1.0,.50+r.random(k)*.12],1); N=nz(c3(0,0,1)+r.normal(size=(k,3))*.6); U,W=frame(N,r); m.leaves(*OVAL,P,U,W,N,.26,.07,c3(.84,.82,.77),.03,bend=-.2,slot="Leaf")
    t=math.radians(15); Rm=np.array([[math.cos(t),0,math.sin(t)],[0,1,0],[-math.sin(t),0,math.cos(t)]]); m.V=[v@Rm.T for v in m.V]; m.N=[v@Rm.T for v in m.N]; m.save("SM_Nest")   # leans towards +x so the eggs show from below
def walls():
    I=IVY; CUR=dict(dens=17)
    def cur(nm,sd,w,l,n,col,dens,L,W,tpl,**k): m=M(sd); q=m.r; X=np.linspace(-w/2,w/2,n)+q.normal(size=n)*.08; STR(m,X,q.uniform(.0,.25,n),q.uniform(*l,n)*(1-.35*abs(X/w*2)**2.5),col,dens,L,W,tpl,**k); m.save(nm)
    cur("SM_IvyHairA",261,2.4,(3.2,4.7),26,c3(.038,.105,.098),15,.15,.095,OVAL,wander=.10); cur("SM_IvyHairB",262,2.0,(2.2,3.8),22,c3(.045,.125,.108),15,.15,.095,OVAL,wander=.10); cur("SM_IvyDead",263,2.4,(1.6,4.2),14,c3(.155,.105,.062),8,.12,.10,IVY,wander=.6); cur("SM_CreeperRust",264,2.6,(1.4,4.0),16,c3(.34,.085,.028),19,.14,.13,GRAPE)
def STR(m,X,Z0,Ln,col,dens,L,W,tpl,wander=.35,out=.10):
    r=m.r
    for x,z0,l in zip(X,Z0,Ln):
        k=max(6,int(l/.12)); t=np.linspace(0,1,k); px=x+np.cumsum(r.normal(size=k))*wander*.12; pz=z0-l*t; f=np.clip(-pz,0,4.6); py=1.3*(1-(1-f/4.6)**1.35)+out*(.6+.4*np.sin(t*5+x*3)); P=np.stack([px,py,pz],1); m.tube(P[::2],np.linspace(.013,.004,len(P[::2])),4,BARK*.8,slot="Leaf"); n=max(4,int(l*dens)); s=r.random(n); Q=np.stack([np.interp(s,t,P[:,i]) for i in range(3)],1)+r.normal(size=(n,3))*c3(.09,.025,.04); N=nz(c3(0,1,.35)+r.normal(size=(n,3))*.26); U,Wd=frame(N,r,c3(0,0,-1.4)); sz=r.uniform(.75,1.2,n)*(1.05-.35*s); m.leaves(*tpl,Q,U,Wd,N,L*sz,W*sz,np.broadcast_to(col,(n,3))*(1+r.uniform(-.2,.25,(n,1)))*lerp(.8,1.5,s)[:,None],.02,.05,bend=.18,N=nz(N*.4+c3(0,.6,.45)))
def ball_tree(nm,sd,R,zc,prof,dark,light,L=.26,W=.15,fruit=0,FR=.13,bloom=None,n=9,limbs=6,sat=1,ladder=False,tr={},bumps=.52,tpl=OVAL,sq=.95):
    m=M(sd); r=m.r; top=trunk(m,prof,seed=sd,**tr); pu=[((0,0,zc),np.array([R*.84,R*.84,R*.80]))]
    for i in range(n): u=1-1.55*(i+.5)/n; a=i*2.4+sd; q=math.sqrt(max(0,1-u*u)); pu.append(((R*.50*q*math.cos(a),R*.50*q*math.sin(a),zc+R*.48*u*sq),np.full(3,R*bumps)*r.uniform(.92,1.08)))
    for i in range(limbs): a=6.283*i/limbs+.3; limb(m,top*c3(1,1,.92)+c3(math.cos(a),math.sin(a),0)*prof[-1][1]*.4,c3(math.cos(a)*R*.62,math.sin(a)*R*.62,zc-R*.30),prof[-1][1]*.48,.05,.25,sd+i,A=.08)
    P,D=crown(m,pu,L,W,dark,light,A=.12,sat=sat,bloom=bloom,upn=.22,cseg=(9,14),tpl=tpl)
    if fruit:
        q=np.where((D[:,2]<.75)&(D[:,2]>-.75))[0]; q=r.choice(q,fruit*3,replace=False); keep=[]
        for k in q:
            if all(np.linalg.norm(P[k]-P[j])>FR*3.0 for j in keep): keep.append(k)
            if len(keep)>=fruit: break
        for k in keep: c=P[k]+D[k]*FR*.75-c3(0,0,.05); f=FR*r.uniform(.88,1.1); m.ball(c,f,lerp(c3(.86,.30,.02),c3(.90,.42,.04),r.random()),(7,10),A=.12,colfn=lambda W,N,C:C*lerp(.72,1.14,np.clip(N[:,2:3]*.5+.5,0,1)))
    if ladder:
        WL_=c3(.42,.30,.18); a=c3(-.30,-.98,-.03); b=c3(-.30,-.62,zc-R*.30); 
        for s in (-1,1): m.tube(np.array([lerp(a,b,t)+c3(s*(.27-.07*t),0,0) for t in np.linspace(0,1,7)]),.036,7,WL_,ridge=.05)
        for i in range(int((b[2]-a[2])/.36)): t=(i+.6)*.36/(b[2]-a[2]); c=lerp(a,b,t); w=.29-.07*t; m.tube([c-c3(w,0,0),c,c+c3(w,0,0)],.024,6,WL_*1.12)
    m.save(nm)
def trees():
    O=dict(lobes=5,tw=.8,dep=.20,flare=(6,.42,.40),sq=.86,sway=(.12,.05)); pf=[(0,.76),(.5,.68),(1.6,.62),(2.8,.58),(3.7,.44)]; D,L=c3(.030,.085,.026),c3(.17,.31,.062); w=(.045,WHITE,WHITE*.9,.085,None)
    ball_tree("SM_TreeOrangeA",271,2.35,6.55,pf,D,L,.25,.13,85,.135,w,tr=O); ball_tree("SM_TreeOrangeB",272,2.15,6.35,pf,D*1.1,L*1.05,.25,.13,70,.135,w,tr=dict(O,tw=-.7,lobes=4,sway=(-.15,.1)))
    ball_tree("SM_TreeOrangeOld",273,4.3,9.0,[(0,.82),(.6,.78),(2.,.74),(3.6,.70),(5.2,.55)],D*.95,L,.30,.16,190,.165,(.05,WHITE,WHITE*.9,.10,None),n=14,limbs=9,ladder=True,tr=dict(O,dep=.30,tw=1.1,lobes=6),sq=.80)
def trees2():
    tb=lambda s:[(0,.40*s),(.6,.30*s),(2.2*s,.24*s),(3.4*s,.18*s)]
    # Fingertips: small pines the sea wind has combed over
    m=M(281); r=m.r; t=np.linspace(0,1,12); P=np.stack([1.9*t**1.7,.15*np.sin(t*4),3.0*t**.85-.1],1); m.tube(P,.20*(1-.6*t)*(1+.35*np.exp(-t/.06)),10,c3(.26,.16,.11),ridge=.22,k=5,seed=2,wob=.12,twist=.1); pu=[]
    for i,(q,o,s) in enumerate(((11,0,1.),(9,.7,.85),(9,-.75,.8),(7,.2,.75),(11,.9,.7))): c=P[q]+c3(.55+.25*i%.6,o,.15+.12*(i%3)); pu.append((c,(1.25*s,.95*s,.36*s))); limb(m,P[q-2],c-c3(.2,0,.1),.07,.03,.2,i)
    crown(m,pu,.26,.030,c3(.030,.070,.045),c3(.15,.25,.115),tpl=LANCE,dens=1.0,A=.10,down=-1.2,sat=0,upn=.5,flat=.7); m.save("SM_TreePine")
    # Lych: dead and black. Cuff: dead and silver, where the stork sits
    for nm,sd,cc in (("SM_TreeDead",282,c3(.045,.040,.042)),("SM_TreeDeadPale",283,c3(.46,.42,.36))):
        m=M(sd); r=m.r; top=trunk(m,[(0,.36),(.6,.26),(2.6,.20),(3.4,.16)],seed=sd,col=cc,dep=.25,sway=(.35,.1))
        def br(a,d,L,R,dep):
            k=7; t=np.linspace(0,1,k); s=nz(np.cross(d,r.normal(size=3))); P=a+d*(L*t)[:,None]+s*(np.cumsum(r.normal(size=k))*.07*L)[:,None]+c3(0,0,1)*(.12*L*t*t)[:,None]; m.tube(P,R*(1-.72*t),7 if dep<1 else 5,cc*1.1,t*.05*dep,ridge=.12,k=3,seed=int(R*9999)%97)
            if dep<3:
                for _ in range(3 if dep<2 else 2): q=r.integers(2,k); br(P[q],nz(d+r.normal(size=3)*.75+c3(0,0,.15)),L*r.uniform(.45,.7),R*(1-.72*t[q])*.75,dep+1)
        for i in range(4): a=1.57*i+r.normal()*.3; br(top*c3(1,1,.93),nz(c3(math.cos(a)*.8,math.sin(a)*.8,.9)),r.uniform(1.6,2.4),.13,0)
        m.save(nm)
    r=np.random.default_rng(290)
    tree("SM_TreeAlder",284,tb(1.),ring(r,5,1.5,5.0,(1.3,1.3,1.1))+ring(r,3,.8,6.6,(1.2,1.2,1.05))+[((0,0,7.7),(.9,.9,.9))],.27,.19,c3(.055,.135,.030),c3(.33,.52,.10),dict(sway=(.2,.1)),7,.16,.3,A=.18)
    tree("SM_TreePlum",285,tb(.95),ring(r,5,1.7,4.6,(1.4,1.4,1.05))+[((0,0,5.9),(1.6,1.6,1.15))],.26,.15,c3(.050,.020,.055),c3(.30,.090,.20),dict(sway=(-.2,.2)),6,.16,.35,A=.16)
    tree("SM_TreeCopper",286,tb(1.05),ring(r,5,1.8,5.0,(1.5,1.5,1.2))+ring(r,3,.9,6.8,(1.35,1.35,1.1)),.28,.18,c3(.19,.070,.018),c3(.72,.34,.055),dict(sway=(.2,-.2)),7,.18,.3,A=.18)
    tree("SM_TreeGinkgo",287,tb(1.1),ring(r,4,1.2,4.6,(1.2,1.2,1.2))+ring(r,4,1.1,6.6,(1.15,1.15,1.2),a0=.7)+[((0,0,8.4),(.95,.95,1.3))],.24,.21,c3(.34,.23,.030),c3(.86,.62,.10),dict(sway=(.1,.2)),8,.17,.3,A=.18)
    tree("SM_TreeLaurel",288,tb(.8),[((0,0,2.7),(1.15,1.15,1.1)),((.1,.1,4.0),(1.0,1.0,1.1)),((0,0,5.3),(.7,.7,1.1))],.21,.085,c3(.028,.080,.042),c3(.15,.29,.125),dict(sway=(.05,.05)),3,.12,.2,A=.10,down=-.9)
    # Lee west: poplars, silver-green flames
    m=M(289); trunk(m,[(0,.30),(1.6,.22)],seed=9,col=c3(.36,.33,.28)); pu=[]; H=12.5
    for i in range(9): q=i/8; pu.append(((r.normal()*.18,r.normal()*.18,2.2+q*(H-3.4)),(1.35*(1-q**1.9)**.8*(.55+.45*min(1,q*4))+.28,)*2+(1.3,)))
    crown(m,pu,.24,.18,c3(.085,.135,.070),c3(.38,.46,.24),dens=1.05,A=.16,down=-.8,sat=1,jit=.24,flat=.55); m.save("SM_TreePoplar")
    # Cairn: dark firs in tiers
    m=M(292); trunk(m,[(0,.30),(1.2,.20)],seed=5); q=m.r; H=10.5
    for i in range(13):
        f=i/12; z=1.5+f*(H-2.4); R=2.35*(1-f)**.85+.26; n=int(80*(1-f)+24); a=q.random(n)*6.283; u=q.random(n)**.5; o=np.stack([np.cos(a),np.sin(a),0*a],1); w_=np.stack([-np.sin(a),np.cos(a),0*a],1); d=nz(o-c3(0,0,.42)); L=R*q.uniform(.50,.72,n); B=o*(R*.42*u)[:,None]+c3(0,0,1)*(z+.45*(1-u)*(1-f*.5)+q.normal(size=n)*.05)[:,None]; N=np.cross(d,w_); N*=np.sign(N[:,2:3]); m.leaves(*FOLD,B,d,w_,N,L,L*.42,lerp(c3(.024,.058,.050),c3(.085,.165,.125),np.clip(.35+.4*u+q.normal(size=n)*.15,0,1)[:,None]),.06+.10*f,.12+.1*f,bend=-.10,N=nz(N*.5+o*.5+c3(0,0,.3)),tip=1.35,base=.75)
        V=np.stack([np.stack([np.cos(k_)*R*g,np.sin(k_)*R*g,z+h_+0*k_],1) for k_ in [np.linspace(0,6.283,12,endpoint=False)] for g,h_ in ((.62,-.42),(.60,-.2),(.06,1.25))]); m.sheet(V,c3(.020,.045,.038),.08,"Leaf",cap=True)
    m.save("SM_TreeFir")
def willow():
    """Basin's own: a willow whose curtain is the hedge, 4 x 1.5 m; everything outside it stays above 4.6 m"""
    m=M(295); r=m.r; top=trunk(m,[(0,.42),(.6,.33),(2.6,.28),(4.6,.24)],seed=85,sway=(.25,.0),lobes=5,tw=.9,dep=.24,flare=(5,.45,.4)); pu=ring(r,6,1.9,7.2,(1.5,1.4,.95))+[((.2,0,8.3),(1.9,1.7,1.1)),((-1.4,0,6.6),(1.1,.9,.7)),((1.5,0,6.7),(1.1,.9,.7))]
    for i,(c,q) in enumerate(pu): limb(m,top*c3(1,1,.92),np.array(c)-c3(0,0,.3),.17,.05,.4,i+3,A=.1)
    WD,WL=c3(.070,.140,.036),c3(.36,.47,.11); crown(m,pu,.30,.095,WD,WL,tpl=LANCE,A=.16,down=1.2,dens=1.0,sat=1)
    def strand(x,y,z0,z1,ox,oy,sw=1.):
        l=z0-z1; k=int(l/.10); s=np.linspace(0,1,k); o=nz(c3(ox,oy,.001)); w=c3(-o[1],o[0],0); f=r.uniform(0,6); P=c3(x,y,z0)-c3(0,0,1)*(l*s)[:,None]+w*(np.sin(s*4+f)*.045)[:,None]+o*(np.sin(s*3+f)*.03)[:,None]; A=np.clip(.04+.22*sw*s**1.4,0,1); col=lerp(WD,WL,(.30+.55*r.random())*(1-.15*s)[:,None]+.15); m.tube(P[::5],.010,3,c3(.22,.20,.07),A[::5],slot="Leaf")
        for sd in (-1,1): U=nz(c3(0,0,-1)+w*sd*.55+o*r.normal(size=(k,1))*.35); Wd=nz(np.cross(np.broadcast_to(o,U.shape),U)); m.leaves(*LANCE,P,U,Wd,np.broadcast_to(o,U.shape),.21*(1-.25*s),.046,col,A,A,N=np.broadcast_to(nz(o+c3(0,0,.45)),U.shape))
    per=11.0; n=112                                                                                # the curtain: down to the floor along the rectangle
    for i in range(n):
        s=(i+r.random()*.6)/n*per; x,y,ox,oy=(s-2,-.75,0,-1) if s<4 else (2,s-4.75,1,0) if s<5.5 else (2-(s-5.5),.75,0,1) if s<9.5 else (-2,.75-(s-9.5),-1,0); ins=r.uniform(.02,.16); strand(x-ox*ins-(.08*np.sign(x) if abs(x)>1.8 else 0),y-oy*ins,6.4+r.uniform(-.4,.3),r.uniform(.05,.45),ox,oy,.28)
    for i in range(70): strand(r.uniform(-1.75,1.75),r.uniform(-.5,.5),6.3,r.uniform(.1,.6),r.normal(),r.normal(),.25)
    V=np.stack([np.stack([np.sign(np.cos(a))*abs(np.cos(a))**.3*1.62*q,np.sign(np.sin(a))*abs(np.sin(a))**.3*.42*q,0*a+z],1) for a in [np.linspace(0,2*np.pi,40,endpoint=False)] for q,z in ((.9,.25),(1,.5),(1,2.3),(.8,3.3))]); m.sheet(V,WD*.55,.04,"Leaf",cap=True)
    for i in range(46): a=6.283*i/46; R=r.uniform(2.6,3.5); strand(math.cos(a)*R,math.sin(a)*R*.9,6.9-(R-2.4)*.45,r.uniform(4.65,5.3),math.cos(a),math.sin(a),.9)
    m.save("SM_WillowCurtain")
def shrubs():
    def b(nm,sd,n,R,h,q,L,W,d,l,**k): m=M(sd); r=m.r; crown(m,ring(r,n,R,h*.42,(q,q,h*.40),a0=sd)+[((0,0,h*.60),(q*1.1,q*1.1,h*.42))],L,W,d,l,cseg=(6,9),sat=0,**k); m.save(nm)
    b("SM_BushLaurel",301,3,.45,1.5,.55,.19,.075,c3(.028,.080,.042),c3(.15,.29,.125),A=.07,down=-.8); b("SM_BushBroom",302,5,.55,1.25,.50,.15,.035,c3(.10,.15,.045),c3(.28,.34,.10),tpl=LANCE,A=.10,down=-1.6,bloom=(.80,c3(.90,.62,.05),c3(.70,.42,.03),.075,None)); b("SM_BushBasin",303,4,.55,1.05,.55,.17,.11,c3(.050,.125,.030),c3(.30,.47,.10),A=.07)
    b("SM_BushHeatherRed",304,5,.60,.62,.50,.11,.030,c3(.10,.045,.045),c3(.30,.10,.09),tpl=LANCE,A=.05,down=-1.5,bloom=(.85,c3(.58,.085,.11),c3(.36,.045,.07),.055,None)); b("SM_BushHeatherWhite",305,5,.60,.60,.50,.11,.030,c3(.09,.12,.085),c3(.24,.29,.20),tpl=LANCE,A=.05,down=-1.5,bloom=(.80,c3(.84,.80,.78),c3(.52,.50,.53),.055,None))
def hedges2():
    hedge("SM_HedgePalm",101,4.,1.5,2.5,None,c3(.075,.105,.060),c3(.30,.36,.20),.13,.06); hedge("SM_HedgeWrist",102,4.,1.5,2.6,None,c3(.150,.032,.016),c3(.50,.155,.040),.16,.12); hedge("SM_HedgeOrchard",103,6.,1.4,2.5,(.12,WHITE,YEL,.060,0,5),c3(.030,.085,.026),c3(.18,.32,.065)); hedge("SM_HedgeMeadow",104,7.,1.4,2.55,None,c3(.16,.125,.025),c3(.58,.45,.10),.17,.07)
    hedge("SM_HedgeLee",106,4.,1.4,2.45,(.075,c3(.90,.56,.05),c3(.13,.06,.025),.17,0,11),c3(.050,.115,.034),c3(.22,.35,.085),.24,.18); hedge("SM_HedgeHip",107,4.,1.5,2.5,(.10,c3(.52,.15,.48),c3(.17,.24,.15),.070,0,9),c3(.085,.125,.085),c3(.29,.36,.25),.20,.07); hedge("SM_HedgeRibs",108,5.,1.5,2.5,(.09,c3(.44,.24,.70),YEL,.055,0,5),c3(.045,.022,.055),c3(.26,.11,.24))
J2=dict(herbs=herbs,shrooms=shrooms,honey=honey,nest=nest,walls=walls,trees=trees,trees2=trees2,willow=willow,shrubs=shrubs,hedges2=hedges2)
if __name__=="__main__":
    for k in sys.argv[1:] or J2: J2[k]()
