"""where everything grows. Writes out/plants.json (trees, hedges, creepers, pots) and out/plants.npz (grass, flowers, ground cover)."""
import sys; sys.path[:0]=[r"C:\BattleOfGods\Art\map"]; import barrow as B, numpy as np, cv2, json, math, os
from scipy.ndimage import gaussian_filter,distance_transform_edt,map_coordinates
os.chdir(r"C:\BattleOfGods\Art\map"); Z=np.load("fields.npz"); H,top,K,E,A,g=(Z[k] for k in("floor","top","cover","edge","zone","giant")); names=[str(q) for q in Z["names"]]; C,R=float(Z["C"]),float(Z["R"]); n=H.shape[0]; W=~np.isnan(H); pit=Z["pit"]; rng=np.random.default_rng(77); xs=np.arange(n)*C-R; X,Y=np.meshgrid(xs,xs)
def ij(x,y): return np.clip(np.rint((np.asarray(y)+R)/C).astype(int),0,n-1),np.clip(np.rint((np.asarray(x)+R)/C).astype(int),0,n-1)
def samp(a,x,y,o=1): return map_coordinates(a,[(np.asarray(y)+R)/C,(np.asarray(x)+R)/C],order=o,mode='nearest')
nzz=lambda s,a,sd: (lambda q:q/q.std()*a)(gaussian_filter(np.random.default_rng(sd).normal(size=(n,n)),s))
_,ix=distance_transform_edt(~W,return_indices=True); Hn=np.where(W,H,0)[ix[0],ix[1]]; _,iz=distance_transform_edt(A<0,return_indices=True); ZN=A[iz[0],iz[1]]           # nearest named spot everywhere
sd=distance_transform_edt(W)*C-distance_transform_edt(~W)*C; ss=gaussian_filter(sd,1.6); gy,gx=np.gradient(ss,C)
def meshgrid_z(f):
    z=np.load(rf"blend\{f}.npz"); V=z["V"]; i,j=ij(V[:,0],V[:,1]); G=np.full((n,n),np.nan); G[i,j]=V[:,2]; m=np.isnan(G); _,k=distance_transform_edt(m,return_indices=True); return G[k[0],k[1]],~m,z,i,j
FZ,fok,fz,i,j=meshgrid_z("SM_B_Floor"); worn=np.zeros((n,n)); worn[i,j]=fz["col"][:,1]; MZ,mok,_,_,_=meshgrid_z("SM_B_Mound")
stone=(K==1)|(K==2); dc=distance_transform_edt(K==0)*C; dstone=distance_transform_edt(~stone)*C; ein=np.where(W,np.maximum(sd,0),0); near=np.minimum(ein,dc); free=W&(K==0)
water=W&(H<-1.0); wet=W&(H<-.55); dwater=distance_transform_edt(~water)*C; vein=np.isin(ZN,[i for i,q in enumerate(names) if q.startswith("Vein")]); vcov=ZN==names.index("Vein")
zi={q:i for i,q in enumerate(names)}; zone=lambda *q: np.isin(ZN,[zi[k] for k in q])
NP={}; FAR={}; SH={}; JS=[]
def put(mesh,x,y,z,yaw,s,far,shadow=False):
    x=np.atleast_1d(x); k=len(x)
    if k==0: return
    NP.setdefault(mesh,[]).append(np.stack([x,np.broadcast_to(y,k),np.broadcast_to(z,k),np.broadcast_to(yaw,k),np.broadcast_to(s,k)],1).astype('f4')); FAR[mesh]=far; SH[mesh]=shadow
def js(mesh,x,y,z,yaw=0,s=1,far=0,shadow=True,tilt=None):
    q=dict(mesh=mesh,at=[round(float(x),3),round(float(y),3),round(float(z),3)],yaw=round(float(yaw),1),scale=round(float(s),3) if np.ndim(s)==0 else [round(float(v),3) for v in s],shadow=shadow,far=far)
    if tilt is not None: q["tilt"]=[round(float(v),1) for v in tilt]
    JS.append(q)
def jitter(cell,mask):
    k=int(2*R/cell); a,b=np.meshgrid(np.arange(k),np.arange(k)); x=(a.ravel()+rng.random(k*k))*cell-R; y=(b.ravel()+rng.random(k*k))*cell-R; i,j=ij(x,y); q=mask[i,j]; return x[q],y[q],i[q],j[q]
face=lambda nx,ny: math.degrees(math.atan2(-ny,-nx))-90                                             # yaw that turns a creeper's +y towards the people
def inz(*q): return zone(*q)
def floor(m_,x,y): return samp(FZ,x,y)
lane=np.clip((near-1.0)/3.2,0,1); earth=np.clip((worn*lane-.18)/.22,0,1); tuft=nzz(4,1,1)+.7*nzz(9,1,2); ok=free&(ss>.05)&~wet&~vein; okf=free&(ss>.12)&~wet&~vein; gK=cv2.imread(r"tex/T_ZoneK.png")[:,:,0]/255.; rim=np.hypot(X,Y); E_=E
# ---------------------------------------------------------------- grass on the floors of the grassy places, each with its own
def lawn(mask,kinds,dens=1.,smin=.8,smax=1.22,far=62):
    """kinds: (mesh, share, extra scale)"""
    x,y,i,j=jitter(.27,ok&mask); L=lane[i,j]; d=(1.45*(1-L)+.50*L)*(1-earth[i,j]*.93)*np.clip(.70+.42*tuft[i,j],.06,1.2)*dens; q=rng.random(len(x))<d*.62; x,y,i,j,L=x[q],y[q],i[q],j[q],L[q]; z=samp(FZ,x,y); s=(smax-.40*L)*rng.uniform(.8,1.2,len(x)); p=np.array([k[1] for k in kinds],float); c=rng.choice(len(kinds),len(x),p=p/p.sum()); yaw=rng.uniform(0,360,len(x))
    for a,(m_,_,e) in enumerate(kinds): b=c==a; put(m_,x[b],y[b],z[b],yaw[b],np.minimum(s[b],1.25)*e,far)
lawn(inz("Basin"),(("SM_GrassA",4,1),("SM_GrassB",3,1),("SM_GrassC",4,1)),1.1); lawn(inz("Lee"),(("SM_GrassA",4,1.05),("SM_GrassB",4,1.05),("SM_GrassC",3,1)),1.1); lawn(inz("Nape"),(("SM_GrassB",5,1.05),("SM_GrassC",3,1)),1.1)
lawn(inz("Meadow"),(("SM_GrassGoldB",1,.58),),.95); lawn(inz("Orchard"),(("SM_GrassOrchard",1,1),),.42); lawn(inz("Landing"),(("SM_GrassDuneLow",1,1),),.20); lawn(inz("Ribs"),(("SM_GrassGrey",1,1.),),.42); lawn(inz("Blade"),(("SM_Fescue",1,1.15),),1.1); lawn(inz("Cuff"),(("SM_GrassDuneLow",1,.9),),.14)
# ---------------------------------------------------------------- the lip of the land above, and what stands on it
plain=mok&~pit&~vcov&(E>.85)&(rim<119.5)
def on_top(m_,mask,cell,p,e0,e1,s0,s1,far,sh=False,lift=-.03,noise=None):
    x,y,i,j=jitter(cell,plain&mask&(E>e0)&(E<e1)&~g); q=rng.random(len(x))<(p if noise is None else np.clip(p*(1+noise[i,j]),0,1)); x,y=x[q],y[q]; put(m_,x,y,samp(MZ,x,y)+lift,rng.uniform(0,360,len(x)),rng.uniform(s0,s1,len(x)),far,sh)
on_top("SM_GrassWheat",inz("Meadow"),.40,.62,.85,4.5,.85,1.2,120,noise=.4*tuft); on_top("SM_GrassWheat",inz("Meadow"),.75,.45,4.5,14,.85,1.2,120); on_top("SM_GrassGoldA",inz("Meadow"),.6,.35,.85,6,.8,1.1,100)
on_top("SM_GrassDune",inz("Landing"),.45,.42,.85,7,.8,1.25,110,noise=.7*tuft); on_top("SM_GrassTallA",inz("Basin"),.5,.55,.85,4,.6,.9,95); on_top("SM_GrassTallB",inz("Lee"),.5,.45,.85,5,.6,1.,95,noise=.5*tuft); on_top("SM_GrassTallA",inz("Orchard"),.6,.35,.85,4,.5,.8,90); on_top("SM_Fescue",inz("Blade"),.40,.6,.85,5,1.6,2.4,90); on_top("SM_GrassTallB",inz("Nape"),.55,.35,.85,4,.6,.9,90)
# ---------------------------------------------------------------- flowers in drifts at the foot of walls and stones, one kind to a place
def drifts(m_,mask,keep,k0,k1,s0,s1,far=60,spread=.85,maxnear=1.7,gap=(2.0,4.2),band=1.05,sel=None):
    base=okf&mask; x,y,i,j=jitter(.5,base&(near<band)&(near>.1)) if sel is None else sel; used=np.zeros((n,n),'u1'); nn=0; ng=gaussian_filter(near,2)
    for t in rng.permutation(len(x)):
        if used[i[t],j[t]] or rng.random()>keep: continue
        cv2.circle(used,(int(j[t]),int(i[t])),int(rng.uniform(*gap)/C),1,-1); cx,cy=x[t],y[t]; k=int(rng.integers(k0,k1)); q=samp(ng,[cx+.3,cx-.3,cx,cx],[cy,cy,cy+.3,cy-.3]); dx,dy=q[0]-q[1],q[2]-q[3]; l=math.hypot(dx,dy)+1e-6; tx,ty=-dy/l,dx/l
        a=rng.normal(size=k)*spread; b=rng.normal(size=k)*.26; x_=cx+tx*a+ty*b; y_=cy+ty*a-tx*b; I,J=ij(x_,y_); q=base[I,J]&(near[I,J]>.12)&(near[I,J]<maxnear); x_,y_=x_[q],y_[q]; nn+=len(x_); put(m_,x_,y_,samp(FZ,x_,y_),rng.uniform(0,360,len(x_)),rng.uniform(s0,s1,len(x_)),far)
    return nn
def strewn(m_,mask,cell,p,s0,s1,far=55,lift=0.,nz_=None): x,y,i,j=jitter(cell,okf&mask); q=rng.random(len(x))<(p if nz_ is None else np.clip(p*(1+nz_[i,j]),0,1))*(1-.7*earth[i,j]); x,y=x[q],y[q]; put(m_,x,y,samp(FZ,x,y)+lift,rng.uniform(0,360,len(x)),rng.uniform(s0,s1,len(x)),far)
fl=nzz(14,1,9); WL_,EL_=inz("Lee")&(X<-14),inz("Lee")&(X>14)
drifts("SM_FlwPoppy",inz("Meadow"),.7,8,18,.50,.66,75,1.1); strewn("SM_FlwPoppy",inz("Meadow"),.9,.20,.45,.64,65,nz_=.9*fl)
drifts("SM_Lavender",WL_,.75,5,11,.52,.64,75,1.0,gap=(1.8,3.2)); strewn("SM_Lavender",WL_&(near<3),1.4,.16,.45,.6,65); drifts("SM_SunflowerLow",EL_,.8,8,17,.9,1.1,75,1.1,gap=(1.6,3.)); strewn("SM_SunflowerLow",EL_,1.2,.16,.85,1.05,65)
drifts("SM_Crocus",inz("Ribs"),.75,9,22,.95,1.35,60,1.1,2.4,gap=(1.7,3.4)); strewn("SM_Crocus",inz("Ribs"),1.0,.24,.85,1.25,55,nz_=.9*fl); drifts("SM_IrisBlue",inz("Spine"),.85,4,8,.36,.42,75,.7,gap=(1.5,2.6)); drifts("SM_HeatherWhite",inz("Cairn"),.8,6,13,.9,1.15,70,1.); strewn("SM_HeatherWhite",inz("Cairn")&(near<4),1.4,.18,.8,1.1); drifts("SM_HeatherRed",inz("Forearm"),.75,5,11,.9,1.15,70,1.)
drifts("SM_Clover",inz("Knuckles"),.9,7,16,1.0,1.5,60,1.2,3.); strewn("SM_Clover",inz("Knuckles"),.9,.25,.9,1.4,55,nz_=.8*fl); drifts("SM_FlwDaisy",inz("Eye"),.9,7,15,.8,1.05,60,.9); drifts("SM_Thistle",inz("Hip"),.7,3,6,.38,.45,75,.6,gap=(2.,4.)); drifts("SM_LilyWhite",inz("Shrine"),.9,4,9,.60,.72,75,.8,gap=(1.4,2.6)); drifts("SM_FernA",inz("Elbow"),.95,4,8,.75,1.2,75,.8,gap=(1.1,2.)); drifts("SM_Cress",inz("Vein out"),.9,4,9,.8,1.2,60)
strewn("SM_GoldLeaves",inz("Temple"),.8,.55,.8,1.2,55,.012); strewn("SM_Feathers",inz("Cuff"),1.1,.55,.8,1.3,55,.012); strewn("SM_PetalsWhite",inz("Orchard"),1.0,.42,.8,1.3,50,.012,.6*fl); drifts("SM_Reeds",inz("Cuff"),.0,1,2,1,1)
for a,b in ((.42,"SM_MossRedA"),(.42,"SM_MossRedB")): x,y,i,j=jitter(.75,okf&inz("Jaw")&(near<1.3)); q=rng.random(len(x))<a; put(b,x[q],y[q],samp(FZ,x[q],y[q]),rng.uniform(0,360,q.sum()),rng.uniform(.6,1.2,q.sum()),60)
for b in ("SM_MossA","SM_MossB"): x,y,i,j=jitter(.8,okf&inz("Elbow","Basin")&(near<.42)); q=rng.random(len(x))<np.where(inz("Elbow")[i,j],.5,.14); put(b,x[q],y[q],samp(FZ,x[q],y[q]),rng.uniform(0,360,q.sum()),rng.uniform(.6,1.2,q.sum()),60)
x,y,i,j=jitter(2.2,okf&inz("Orchard")&(near>.3)); q=rng.random(len(x))<.30; put("SM_Oranges",x[q],y[q],samp(FZ,x[q],y[q]),rng.uniform(0,360,q.sum()),1.,60)
def wallfoot(m_,mask,step,p,s0,s1,far,off=.0,sh=False,yawj=180):
    """tall things rooted in the bank's own foot, right on the edge, so the walkable floor stays low"""
    i,j=np.where(mask&(abs(ss-off)<.20)&~pit&(dc>.4)); o=rng.permutation(len(i)); used=np.zeros((n,n),'u1'); keep=[]; rr=max(1,int(round(step/C)))
    for t in o:
        if used[i[t],j[t]]: continue
        cv2.circle(used,(int(j[t]),int(i[t])),rr,1,-1); keep.append(t)
    keep=np.array(keep,int); keep=keep[rng.random(len(keep))<p]; i,j=i[keep],j[keep]; x,y=j*C-R+rng.uniform(-.1,.1,len(i)),i*C-R+rng.uniform(-.1,.1,len(i)); put(m_,x,y,Hn[i,j]-.03,np.degrees(np.arctan2(gy[i,j],gx[i,j]))+90+rng.uniform(-yawj,yawj,len(x)),rng.uniform(s0,s1,len(x)),far,sh)
wallfoot("SM_GrassWheat",inz("Meadow"),.34,.62,.55,.95,110,-.05); wallfoot("SM_Sunflower",EL_,.6,.62,.75,1.1,0,-.05,True,30); wallfoot("SM_Lavender",WL_,.5,.5,.8,1.1,90,-.05); wallfoot("SM_IrisBlue",inz("Spine"),.5,.5,.8,1.1,90,-.05); wallfoot("SM_Thistle",inz("Hip"),.6,.4,.8,1.15,90,-.05); wallfoot("SM_LilyWhite",inz("Shrine"),.5,.5,.9,1.2,90,-.05); wallfoot("SM_Reeds",inz("Cuff"),.5,.55,.7,1.1,0,-.05,True); wallfoot("SM_FernB",inz("Elbow"),.8,.6,.7,1.,90,-.08); wallfoot("SM_GrassDune",inz("Landing"),.5,.45,.6,1.,100,-.05)
on_top("SM_Sunflower",EL_,.75,.6,.85,3.2,.8,1.15,0,True); on_top("SM_Sunflower",EL_,1.6,.35,3.2,9,.8,1.15,0,True); on_top("SM_Lavender",WL_,.55,.55,.85,4.,1.,1.4,110); on_top("SM_Thistle",inz("Hip"),.9,.45,.85,3.5,.9,1.4,100); on_top("SM_LilyWhite",inz("Shrine"),.7,.4,.85,2.5,1.,1.4,90); on_top("SM_IrisBlue",inz("Spine"),.7,.45,.85,3,1.,1.3,100); on_top("SM_FernB",inz("Elbow"),1.1,.5,.85,3.5,.8,1.2,90); on_top("SM_FlwPoppy",inz("Meadow"),.7,.45,.85,6,.9,1.2,90); on_top("SM_Reeds",inz("Cuff"),.8,.5,.85,3.5,.8,1.2,0,True)
# red carnations in the lines of his palm
LINES=([(-47,1.5),(-54,4),(-60,9.5),(-63.5,16),(-64,23),(-62,31),(-57,38)],[(-78,6),(-72,9.5),(-65,12.5),(-57,14),(-49,19),(-44,27)],[(-79,33),(-75,27),(-73.5,20),(-75.5,12),(-79.5,7.5)],[(-52,10),(-55,20),(-60,30)],[(-68,31),(-71,24),(-70,16)],[(-46,12),(-49,16),(-54,18)],[(-66,0),(-62,5),(-61,8)],[(-77,36),(-71,34),(-67,35.5)])
from scipy.interpolate import CubicSpline
try:
    import giant_lib; spl=giant_lib.spline
except Exception as e:
    print("own spline",e); spl=lambda P,k: CubicSpline(np.linspace(0,1,len(P)),np.array(P,float))(np.linspace(0,1,k))
for w,P in enumerate(LINES):
    c=np.asarray(spl(P,120))[:,:2]; s=np.r_[0,np.cumsum(np.hypot(*np.diff(c,axis=0).T))]; a=np.arange(.2,s[-1],.21 if w<3 else .34); a=a+rng.normal(size=len(a))*.08; a=a[rng.random(len(a))<np.clip(.80+.45*np.sin(a*.55+w*2),.25,1)]; x=np.interp(a,s,c[:,0])+rng.normal(size=len(a))*.09; y=np.interp(a,s,c[:,1])+rng.normal(size=len(a))*.09; i,j=ij(x,y); q=okf[i,j]; put("SM_FlwCarnation",x[q],y[q],samp(FZ,x[q],y[q])-.05,rng.uniform(0,360,q.sum()),rng.uniform(.95,1.3,q.sum()),0 if w<3 else 90)
# ---------------------------------------------------------------- Orchard's five orange trees, the hedges, the vines, the willow
TR=[(-60,-60),(-52,-66),(-45,-57),(-39,-66),(-58,-51)]
for t,(cx,cy) in enumerate(TR): js("SM_TreeOrangeOld" if t==1 else "SM_TreeOrangeA" if t%2==0 else "SM_TreeOrangeB",cx,cy,samp(FZ,[cx],[cy])[0],(0,0,90,180,270)[t],1.)
HN=["SM_HedgePalm","SM_HedgeWrist","SM_HedgeOrchard","SM_HedgeMeadow","SM_WillowCurtain","SM_HedgeLee"]+["SM_Vine10","SM_Vine9"]*3+["SM_HedgeHip","SM_HedgeRibs"]; t=0; TB=[p for k,p in B.COVER if k=="T"]; assert len(TB)==len(HN),len(TB)
for p,m_ in zip(TB,HN): p=np.array(p); a,b=p.min(0),p.max(0); c=(a+b)/2; pz=samp(FZ,[a[0],b[0],a[0],b[0],c[0]],[a[1],a[1],b[1],b[1],c[1]]); js(m_,c[0],c[1],pz.min(),180*(t%2),1.); t+=1
# ---------------------------------------------------------------- water: yellow iris and reeds, lilies on it
WL=-1.74; basin=inz("Basin"); shore=okf&basin&(dwater<1.8)&(near<1.6); x,y,i,j=jitter(.5,shore); q=rng.random(len(x))<.42; put("SM_IrisYellow",x[q],y[q],samp(FZ,x[q],y[q]),rng.uniform(0,360,q.sum()),rng.uniform(.40,.46,q.sum()),80)
wa=water&~vein&(X>-17)&(X<20); x,y,i,j=jitter(.5,wa&(sd<1.0)&(sd>.1)); q=rng.random(len(x))<np.clip(.40+.35*tuft[i,j],.05,.9); put("SM_IrisYellow",x[q],y[q],samp(FZ,x[q],y[q]),rng.uniform(0,360,q.sum()),rng.uniform(.9,1.25,q.sum()),0,True)
x,y,i,j=jitter(1.5,wa&(H<-1.9)&(sd>.7)); q=rng.random(len(x))<np.clip(.45+.3*nzz(8,1,31)[i,j],0,.9); u=rng.random(len(x))<.5
for m_,b in (("SM_LilyA",q&u),("SM_LilyB",q&~u)): put(m_,x[b],y[b],np.full(b.sum(),WL),rng.uniform(0,360,b.sum()),rng.uniform(.75,1.1,b.sum()),80)
print("lilies",q.sum(),"water cells",wa.sum())
# ---------------------------------------------------------------- the banks: brow, curtains, ivy, each in its own colour
LIP={"Meadow":("SM_LipGold",.9),"Basin":("SM_LipA",.85),"Lee":("SM_LipB",.8),"Orchard":("SM_LipA",.55),"Nape":("SM_LipB",.5),"Elbow":("SM_LipB",.6),"Trellis":("SM_LipB",.3),"Hip":("SM_LipB",.18),"Temple":("SM_LipB",.25)}
CUR={"Nape":(("SM_IvyHairA",.6),("SM_IvyHairB",.4),.92,1.5),"Lych":(("SM_IvyDead",1),("SM_IvyDead",0),.62,2.3),"Elbow":(("SM_MossDrape",.7),("SM_IvyShort",.3),.80,1.9),"Burrow":(("SM_RootHangA",.6),("SM_RootHangB",.4),.70,1.7),"Basin":(("SM_IvyA",.5),("SM_IvyB",.5),.34,2.8),"Lee":(("SM_IvyB",.6),("SM_IvyShort",.4),.24,3.0),"Orchard":(("SM_IvyShort",.6),("SM_IvyB",.4),.18,3.),"Trellis":(("SM_IvyC",.5),("SM_IvyB",.5),.22,3.)}
bz=np.load("blend/SM_B_Bank.npz")
cs,_=cv2.findContours((cv2.resize(ss.astype('f'),None,fx=2,fy=2,interpolation=cv2.INTER_LINEAR)>0).astype('u1'),cv2.RETR_LIST,cv2.CHAIN_APPROX_NONE); lipn=nzz(12,1,42); nh=0; hp=[0,0]
for c in cs:
    c=c[:,0].astype(float); p=np.stack([(c[:,0]-.5)/2*C-R,(c[:,1]-.5)/2*C-R],1)
    if len(p)<24: continue
    k=np.exp(-.5*(np.arange(-12,13)/5.)**2); k/=k.sum(); p=np.stack([np.convolve(np.r_[p[-12:,i],p[:,i],p[:12,i]],k,'valid') for i in(0,1)],1); s=np.r_[0,np.cumsum(np.hypot(*np.diff(np.r_[p,p[:1]],axis=0).T))]
    def at_(a):
        px_=np.interp(a,s,np.r_[p[:,0],p[0,0]]); py_=np.interp(a,s,np.r_[p[:,1],p[0,1]]); nx,ny=-samp(gx,[px_],[py_])[0],-samp(gy,[px_],[py_])[0]; l=math.hypot(nx,ny)+1e-6; nx/=l; ny/=l; ii,jj=ij(px_-nx*.4,py_-ny*.4); oi,oj=ij(px_+nx*1.35,py_+ny*1.35); return px_,py_,nx,ny,names[ZN[ii,jj]],not(pit[oi,oj] or W[oi,oj] or vcov[ii,jj]),samp(MZ,[px_+nx*1.4],[py_+ny*1.4])[0],Hn[ii,jj],(ii,jj),bool(g[oi,oj])
    a=.3
    while a<s[-1]-.3:                                                                             # the brow
        px_,py_,nx,ny,nm,good,zt,zf,c0,gg=at_(a); L=LIP.get(nm)
        if L and good and not gg and zt-zf>1.5 and rng.random()<L[1]*np.clip(.9+.25*lipn[c0],.4,1.1): put(L[0],px_+nx*1.22,py_+ny*1.22,zt-.05,face(nx,ny)+rng.normal()*8,rng.uniform(.8,1.2),95)
        a+=rng.uniform(.95,1.35)
    a=rng.random()*2
    while a<s[-1]-1:                                                                              # curtains; honeycomb in the bone
        px_,py_,nx,ny,nm,good,zt,zf,c0,gg=at_(a); h=zt-zf
        if nm=="Marrow" and h>3:
            up=rng.random()<.72; m_="SM_HoneyWallA" if rng.random()<.7 else "SM_HoneyWallB"; js(m_,px_-nx*.10,py_-ny*.10,zf-.05,face(nx,ny),[rng.uniform(.95,1.05),1.,h/6.2 if h<6.2 else 1],0); hp[0]+=1
            if up and h>5: b_=1.3*(2.9/6.2)**1.35; js("SM_HoneyWallC",px_+nx*(b_-.10),py_+ny*(b_-.10),zf+2.9*min(1,h/6.2),face(nx,ny),[1.,1.,min(1,h/6.2)],0); hp[1]+=1
            if rng.random()<.4: x_,y_=px_-nx*rng.uniform(.5,1.2),py_-ny*rng.uniform(.5,1.2); put("SM_HoneyPool",x_,y_,samp(FZ,[x_],[y_])+.008,rng.uniform(0,360),rng.uniform(.6,1.2),0,False)
            a+=2.65 if m_.endswith("A") else 1.75; continue
        L=CUR.get(nm)
        if not L: a+=1.; continue
        if good and h>2.4 and rng.random()<L[2]: m_=L[0][0] if rng.random()<L[0][1] else L[1][0]; js(m_,px_+nx*1.30,py_+ny*1.30,zt+.05,face(nx,ny)+rng.normal()*4,[rng.uniform(.85,1.2),1.,rng.uniform(.85,1.05)*h/4.65],0 if nm in("Nape","Lych") else 110,True); nh+=1
        a+=L[3]*rng.uniform(.8,1.25)
print("curtains",nh,"honey",hp)
V,F=bz["V"].astype(float),bz["F"]; P=V[F].mean(1); a_=V[F[:,1]]-V[F[:,0]]; b_=V[F[:,3]]-V[F[:,0]]; N=np.cross(a_,b_); ar=np.linalg.norm(N,axis=1); N/=ar[:,None]+1e-9; t_=bz["col"][F].mean(1)[:,2]; i,j=ij(P[:,0],P[:,1]); wx,wy=samp(gx,P[:,0],P[:,1]),samp(gy,P[:,0],P[:,1]); wl=np.hypot(wx,wy)+1e-6; ex=(ar>1e-4)&(P[:,2]>Hn[i,j]+.15)&~vcov[i,j]&(wl>.2)&~pit[ij(P[:,0]-wx/wl*.7,P[:,1]-wy/wl*.7)]
def onbank(mesh,mask,dens,s0,s1,far,nz_=None,tlo=0,thi=1,yj=14,out_=.02,sh=False,json_=False):
    pr=ar*dens*mask[i,j]*ex*(t_>tlo)*(t_<thi); 
    if nz_ is not None: pr=pr*np.clip((nz_[i,j]+.55*(t_-.45))*1.6,0,1)
    k=np.where(rng.random(len(P))<pr)[0]; put(mesh,P[k,0]+wx[k]/wl[k]*out_,P[k,1]+wy[k]/wl[k]*out_,P[k,2],np.degrees(np.arctan2(wy[k],wx[k]))-90+rng.normal(size=len(k))*yj,rng.uniform(s0,s1,len(k)),far,sh); return len(k)
iv=.75*nzz(10,1,61)+.65*nzz(26,1,62); GV=np.where(inz("Basin","Orchard","Elbow","Trellis","Lee","Blade"),gK,0)
print("ivy",onbank("SM_IvyClumpA",GV,1.5,.75,1.3,75,iv),onbank("SM_IvyClumpB",GV,1.2,.7,1.25,75,iv)); print("rust",onbank("SM_CreeperRust",inz("Wrist")&(abs(Y+20)<7),.10,.35,.55,0,None,.55,.8)); onbank("SM_FernA",inz("Elbow"),.40,.6,1.1,80,None,.08,.9,180,-.05); onbank("SM_LeafClumpC",inz("Elbow","Basin")*1.,.10,.7,1.1,75,None,.1,.8)
onbank("SM_FlwDaisy",inz("Eye"),.35,.9,1.3,70,None,.05,.95,180); onbank("SM_HeatherRed",inz("Forearm"),.25,.9,1.4,75,None,.3,1.,180); onbank("SM_Thistle",inz("Hip"),.08,.7,1.,90,None,.1,.9,180); onbank("SM_GrassWheat",inz("Meadow"),.45,.6,.95,100,None,.08,.95,180)
# ---------------------------------------------------------------- Burrow: pale blue light on both walls and from the roots above
bu=inz("Burrow"); print("shrooms",onbank("SM_ShroomShelf",bu,.24,.7,1.35,0,None,.10,.80,8,.03,False)); wallfoot("SM_ShroomTall",bu,1.5,.62,.72,1.05,0,-.22,True,25); wallfoot("SM_ShroomMid",bu,1.0,.60,.8,1.25,0,-.12,True,30); drifts("SM_ShroomLow",bu,.95,3,7,.9,1.35,0,.7,1.1,gap=(1.2,2.2))
x,y,i,j=jitter(1.2,W&bu); q=(rng.random(len(x))<np.where(ein[i,j]<1.6,.62,.26))&(Z["roof"][i,j]<20); s=np.where(ein[i,j]<1.6,rng.uniform(.8,1.15,len(x)),rng.uniform(.35,.5,len(x))); put("SM_ShroomHang",x[q],y[q],Z["roof"][i[q],j[q]]-.10,rng.uniform(0,360,q.sum()),s[q],0)
x,y,i,j=jitter(1.9,W&inz("Marrow")&(ein<1.1)); 
# ---------------------------------------------------------------- crowns and bushes on the plain: another kind of tree over every lip
KEEP=[(0,-101,15),(1.5,-54,9),(-76,-36,4.2),(-27,25,6),(-21,37,4.2),(-18.5,-17,6),(25,-13,9),(42,44,10),(70,-73,7),(81,-12,7),(82,-31,5.5),(41,-28,6),(68,34,8),(54,63,8),(-31,46,14),(30,75,10),(0,86,9),(-69,55,6),(-18,46,8),(49,-8,4),(-20,-9,3)]
taken=[(a,b,c,) for a,b,c in KEEP]; import collections; cnt=collections.Counter()
for f in os.listdir("out"):
    if f.endswith(".json") and not f.startswith(("plants","air","pots","sounds")):
        try: Q=json.load(open("out/"+f))
        except Exception: continue
        for q in Q if isinstance(Q,list) else []:
            if "at" in q:
                ii,jj=ij(q["at"][0],q["at"][1])
                if not W[ii,jj] and (abs(q["at"][0])+abs(q["at"][1])>1): taken.append((q["at"][0],q["at"][1],2.2))
print("kept clear",len(taken))
def grove(kinds,mask,r,e0,e1,s0,s1,p=1.,lift=-.12,far=0,cell=1.1,gi_=False):
    kinds=kinds if isinstance(kinds,tuple) else (kinds,); x,y,i,j=jitter(cell,plain&mask&(E>e0)&(E<e1)&(rim<118.4)&(~g|gi_))
    for t in rng.permutation(len(x)):
        if rng.random()>p or not all((x[t]-a)**2+(y[t]-b)**2>(r+c)**2 for a,b,c in taken): continue
        m_=str(rng.choice(kinds)); taken.append((x[t],y[t],r)); js(m_,x[t],y[t],samp(MZ,[x[t]],[y[t]])[0]+lift,rng.uniform(-20,20) if "Pine" in m_ else rng.uniform(0,360),rng.uniform(s0,s1),far); cnt[m_]+=1
A_=np.ones((n,n),bool); grove(("SM_TreeOrangeA","SM_TreeOrangeB"),inz("Orchard"),2.75,2.3,40,.78,1.05); grove("SM_TreeOakA",inz("Meadow"),4.6,4.5,40,.85,1.1,.8); grove("SM_TreePine",inz("Fingertips"),1.7,1.3,9,.75,1.1,.75); grove("SM_TreePine",inz("Fingertips"),2.6,9,40,.9,1.3,.6); grove("SM_TreeLaurel",inz("Temple"),1.35,1.6,30,.8,1.1,gi_=True); grove("SM_TreeAlder",inz("Basin"),2.9,2.4,30,.8,1.1); grove("SM_TreeOlive",inz("Trellis"),2.7,2.4,40,.85,1.15)
grove("SM_TreeCypress",inz("Shrine"),1.5,1.8,30,.8,1.1); grove("SM_TreeDead",inz("Lych"),2.6,1.8,20,.8,1.1); grove("SM_TreePlum",inz("Ribs"),3.4,3.0,30,.8,1.1,.6,gi_=True); grove("SM_TreeCopper",inz("Marrow"),2.9,3.,40,.85,1.2,.7,gi_=True); grove("SM_TreePoplar",WL_,1.95,2.2,40,.75,1.1); grove("SM_TreeGinkgo",EL_,2.6,2.6,40,.8,1.1); grove("SM_TreeFir",inz("Cairn"),2.1,2.0,40,.75,1.15); grove("SM_TreeDeadPale",inz("Cuff"),2.4,2.0,12,.8,1.1,.7)
taken=[(a,b,c if k<len(KEEP) else min(c,1.0)) for k,(a,b,c) in enumerate(taken)]
grove("SM_BushLaurel",inz("Temple"),.75,1.3,8,.8,1.2,.8,-.05); grove("SM_BushBroom",inz("Back steps"),.95,1.3,10,.9,1.4,.75,-.05); grove("SM_BushBasin",inz("Basin"),1.0,1.4,9,.8,1.3,.45,-.05); grove(("SM_BrambleA","SM_BrambleB"),inz("Orchard","Trellis"),1.1,1.5,10,.8,1.2,.22,-.05); grove("SM_BushHeatherRed",inz("Forearm"),.8,1.2,9,.8,1.4,.8,-.05); grove("SM_BushHeatherWhite",inz("Cairn"),.8,1.2,7,.8,1.4,.6,-.05); grove("SM_BushA",inz("Lee"),1.0,1.4,9,.8,1.3,.25,-.05)
def one(m_,x,y,s=1.,yaw=0,lift=-.05,far=0): js(m_,x,y,samp(MZ,[x],[y])[0]+lift,yaw,s,far)
x0,y0=-76.,-36.; js("SM_Nest",x0,y0,samp(MZ,[x0],[y0])[0]+.12,48); print("nest ground",samp(MZ,[x0,x0+2,x0-2,x0,x0],[y0,y0,y0,y0+2,y0-2]).round(2),"edge",E[ij(x0,y0)])
for b in range(26): a=rng.random()*6.283; r=rng.uniform(2.6,5.5); i,j=ij(x0+r*math.cos(a),y0+r*math.sin(a)); (plain[i,j] and put("SM_Feathers",x0+r*math.cos(a),y0+r*math.sin(a),samp(MZ,[x0+r*math.cos(a)],[y0+r*math.sin(a)])+.02,rng.uniform(0,360),1.2,60))
# heather round the wound, red on his skin
for b in range(90): a=rng.random()*6.283; r=1.2+4.5*rng.random()**1.4; x_,y_=-27+r*math.cos(a),25+r*math.sin(a); i,j=ij(x_,y_); (plain[i,j] and put("SM_HeatherRed" ,x_,y_,samp(MZ,[x_],[y_])-.02,rng.uniform(0,360),rng.uniform(1.,1.7),90))
x,y,i,j=jitter(1.25,pit&(distance_transform_edt(pit)*C>.7)); [js(str(rng.choice(["SM_BrambleA","SM_BrambleB"])),a,b,-2.5,rng.uniform(0,360),rng.uniform(1.0,1.35),0) for a,b in zip(x,y)]
# driftwood and pots
def onfloor(m_,mask,k,dist,s0,s1,lo=.25,hi=.9,far=0):
    x,y,i,j=jitter(.6,okf&mask&(near>lo)&(near<hi)); got=[]
    for t in rng.permutation(len(x)):
        if len(got)>=k: break
        if all((x[t]-a)**2+(y[t]-b)**2>dist**2 for a,b in got): got.append((x[t],y[t])); dx,dy=samp(gx,[x[t]],[y[t]])[0],samp(gy,[x[t]],[y[t]])[0]; js(m_ if isinstance(m_,str) else str(rng.choice(m_)),x[t],y[t],samp(FZ,[x[t]],[y[t]])[0],math.degrees(math.atan2(dy,dx))-90+rng.normal()*12,rng.uniform(s0,s1),far)
onfloor(["SM_DriftA","SM_DriftB"],inz("Landing"),12,3.2,.85,1.2,.45,1.1); onfloor(["SM_PotA","SM_PotC","SM_PotGroup"],inz("Trellis"),24,3.0,.85,1.05,.25,.6,90)
js_=json.dumps(JS); open("out/plants.json","w").write(js_); D={}
for m_,L in NP.items(): D[m_]=np.concatenate(L); D["far_"+m_]=np.float32(FAR[m_]); D["shadow_"+m_]=np.array(SH[m_])
np.savez_compressed("out/plants.npz",**D); from collections import Counter
print(Counter(q["mesh"] for q in JS)); print({k:len(v) for k,v in D.items() if not k.startswith(("far_","shadow_"))}); print("json MB",len(js_)/1e6,"small",sum(len(v) for k,v in D.items() if not k.startswith(("far_","shadow_"))))
