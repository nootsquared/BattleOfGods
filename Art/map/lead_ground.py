"""The soil of Barrow: floors, banks and mounds as one body, and the unseen hull people walk on."""
import sys; sys.path[:0]=[r"C:\BattleOfGods\Art\map"]; import cv2, numpy as np, math
from scipy.ndimage import gaussian_filter,distance_transform_edt,map_coordinates
Z=np.load(r"C:\BattleOfGods\Art\map\fields.npz"); H,top,K,E,A,g=(Z[k] for k in("floor","top","cover","edge","zone","giant")); names=list(Z["names"]); C,R=float(Z["C"]),float(Z["R"]); n=H.shape[0]; W=~np.isnan(H); pit=Z["pit"]
sd=distance_transform_edt(W)*C-distance_transform_edt(~W)*C; ss=gaussian_filter(sd,1.6)                      # metres inside (+) or outside (-) the walkable edge, corners worn
gy,gx=np.gradient(ss,C); rng=np.random.default_rng(2); nz=lambda s,a: (lambda q:q/q.std()*a)(gaussian_filter(rng.normal(size=(n,n)),s))
def samp(a,x,y,o=1): return map_coordinates(a,[(np.asarray(y)+R)/C,(np.asarray(x)+R)/C],order=o,mode='nearest')
Hf=np.where(W,H,0.); _,ix=distance_transform_edt(~W,return_indices=True); Hn=Hf[ix[0],ix[1]]                 # floor height carried outward under the banks
xs=np.arange(n)*C-R; X,Y=np.meshgrid(xs,xs)
def sheet(name,mask,z,push=None):
    """one quad per cell whose four corners are in the mask"""
    P=np.stack([X,Y,z],-1).reshape(-1,3) if push is None else np.stack([X+push[0],Y+push[1],z],-1).reshape(-1,3); q=mask[:-1,:-1]&mask[1:,:-1]&mask[:-1,1:]&mask[1:,1:]; j,i=np.where(q); a=j*n+i; F=np.stack([a,a+1,a+n+1,a+n],1); u,inv=np.unique(F,return_inverse=True); return P[u],inv.reshape(-1,4)
OUTS=[]
def make(name,V,F,mats,smooth=True,mi=None,col=None): np.savez(rf"C:\BattleOfGods\Art\map\blend\{name}.npz",V=np.asarray(V,'f4'),F=F.astype('i4'),mat=mats[0],smooth=smooth,col=np.zeros((0,4),'f4') if col is None else np.asarray(col,'f4')); print(name,len(V),"points",len(F),"faces"); return name
def out(n): OUTS.append(n)
# --- vertices beside the edge slide onto its smooth line, so corners read as worn earth and not as steps
t=np.clip(1-abs(ss)/.3,0,1); L=np.maximum(np.hypot(gx,gy),.3); px,py=-gx/L*ss*t,-gy/L*ss*t
step=np.zeros((n,n),bool)                                                                                    # real drops inside the floor
for dy,dx in((0,1),(1,0)): q=abs(np.roll(Hf,(-dy,-dx),(0,1))-Hf)>.45; q&=W&np.roll(W,(-dy,-dx),(0,1)); step|=q|np.roll(q,(dy,dx),(0,1))
bumps=nz(3,.012)+nz(9,.022); fz=Hn+bumps*np.clip(sd/1.,0,1)*(~step); keep=ss>-.45
def paint(V,kind):
    """r: shade in the hollows, g: how worn the grass is, b: random patches, a: 0"""
    x,y=V[:,0],V[:,1]; e=samp(sd,x,y); lane=np.clip((e-1.2)/3.,0,1); w=samp(worn,x,y); s=np.clip(.55+np.clip(abs(e)/1.4,0,1)*.45,0,1); return np.stack([s,np.clip(w*lane,0,1),samp(patch,x,y),np.zeros(len(V))],1)
fl=np.load(r"C:\BattleOfGods\Art\map\flow.npz"); 
sys.path.insert(0,r"C:\BattleOfGods\Art\map"); import json
worn=np.zeros((n,n),'f'); patch=np.clip(.5+nz(22,.22)+nz(6,.08),0,1)
try:
    u=np.load(r"C:\BattleOfGods\Art\map\use.npy"); u=cv2.resize(u.astype('f'),(n,n),interpolation=cv2.INTER_LINEAR); u=gaussian_filter(u,4); worn=np.clip((u/np.percentile(u[W],97))**.6,0,1)*np.clip(.75+nz(5,.3),0,1.2)
except Exception as e: print("no use map",e)
SKIN=set(sys.argv[sys.argv.index("--")+1:]) if "--" in sys.argv else set()                                     # zones another team floors
skin=np.isin(A,[names.index(s) for s in SKIN])&(sd>.5)
V,F=sheet("floor",keep&~skin,np.where(ss>-.02,fz,fz-.05),(px,py)); o=make("SM_B_Floor",V,F,["Soil"],col=paint(V,0)); out(o)
# --- mounds
mz=top+nz(5,.10)+nz(2,.03); mk=(ss<-.75)&(np.hypot(X,Y)<121.6)&~pit; V,F=sheet("mound",mk,mz); c=paint(V,1); c[:,1]=0; o=make("SM_B_Mound",V,F,["Mound"],col=c); out(o)
mk=cv2.dilate(pit.astype('u1'),np.ones((5,5)))>0; V,F=sheet("pit",mk,np.where(pit,top,-2.45)+nz(3,.15)); out(make("SM_B_Pit",V,F,["Mound"],col=np.tile([.4,0,.5,0],(len(V),1))))
# --- banks: earth and buried stone, from the floor's edge up and back
cs,_=cv2.findContours((cv2.resize(ss.astype('f'),None,fx=2,fy=2,interpolation=cv2.INTER_LINEAR)>0).astype('u1'),cv2.RETR_LIST,cv2.CHAIN_APPROX_NONE); BV=[];BF=[];BC=[];off=0; hullw=[]
lay=nz(4,1.)
for c in cs:
    c=c[:,0].astype(float); p=np.stack([(c[:,0]-.5)/2*C-R,(c[:,1]-.5)/2*C-R],1)
    if len(p)<24: continue
    k=np.exp(-.5*(np.arange(-6,7)/2.2)**2); k/=k.sum(); p=np.stack([np.convolve(np.r_[p[-6:,i],p[:,i],p[:6,i]],k,'valid') for i in(0,1)],1)
    s=np.r_[0,np.cumsum(np.hypot(*np.diff(np.r_[p,p[:1]],axis=0).T))]; m=max(8,int(s[-1]/.22)); u=np.linspace(0,s[-1],m,endpoint=False); p=np.stack([np.interp(u,s,np.r_[p[:,i],p[0,i]]) for i in(0,1)],1)
    nx,ny=-samp(gx,*p.T),-samp(gy,*p.T); l=np.maximum(np.hypot(nx,ny),1e-3); nx/=l; ny/=l; hb=samp(Hn,*p.T,0); q=p+np.stack([nx,ny],1)*1.35; ht=samp(mz,*q.T); isp=samp(pit.astype('f'),*(p+np.stack([nx,ny],1)*.6).T)>.4; ht=np.where(isp,-2.55,ht)
    hullw.append((p,hb,isp)); rows=22; tt=np.linspace(0,1,rows)
    for r_,t_ in enumerate(tt):
        z=hb-.12+(ht-hb+.12)*t_; ph=u*.9; ledge=.16*np.sin(z*2.3+samp(lay,*p.T)*1.3)+.10*np.sin(z*5.1+ph*.35+samp(lay,*q.T)*2); bulge=.20*np.sin(ph*.55+t_*2.2)+.12*np.sin(ph*1.7-t_*3.1); back=np.clip(1.30*t_**1.35+(ledge+bulge)*np.clip(t_*4,0,1)*np.clip((1-t_)*5,0,1)+.02,0.0,1.5); back=np.where(isp,.35*t_,back)
        BV.append(np.stack([p[:,0]+nx*back,p[:,1]+ny*back,z],1)); cav=np.clip(.55+ledge*2.2+.25*t_,.15,1); BC.append(np.stack([cav,np.zeros(m),np.full(m,t_),np.zeros(m)],1))
    a=off+(np.arange(rows-1)[:,None]*m+np.arange(m)[None]).ravel(); j=(np.arange(m)+1)%m; b=off+(np.arange(rows-1)[:,None]*m+j[None]).ravel(); BF.append(np.stack([a,b,b+m,a+m],1)); off+=rows*m
BV=np.concatenate(BV); BF=np.concatenate(BF); BC=np.concatenate(BC); print("bank faces",len(BF))
# one side only: towards the people
a,b,c_=BV[BF[:,0]],BV[BF[:,1]],BV[BF[:,3]]; nn=np.cross(b-a,c_-a); m_=(a+b)/2; w_=np.stack([samp(gx,m_[:,0],m_[:,1]),samp(gy,m_[:,0],m_[:,1])],1); fl_=(nn[:,:2]*w_).sum(1)<0; pitf=BV[BF[:,2],2]<BV[BF[:,0],2]; fl_=fl_; BF[fl_]=BF[fl_][:,::-1]
out(make("SM_B_Bank",BV,BF,["Bank"],col=BC))
# --- the hull: floors, one metre into the banks, then a wall to the sky; cover as plain boxes
hz=np.where(W,Hf,Hn); hk=(ss>-.6)
V1,F1=sheet("h",hk&~(pit&(ss<-.3)),hz,(px,py)); vs=[V1]; fs=[np.concatenate([F1[:,[0,1,2]],F1[:,[0,2,3]]])]; o_=len(V1)
for p,hb,isp in hullw:
    p=p[::2]; hb=hb[::2]; isp=isp[::2]; m=len(p); lo=np.where(isp,-2.7,hb-.5); hi=np.where(isp,hb-.02,hb+14); vs+=[np.c_[p,lo],np.c_[p,hi]]; a=np.arange(m); b=(a+1)%m; T=np.concatenate([np.stack([a,b,b+m],1),np.stack([a,b+m,a+m],1)]); fs+=[T+o_]; o_+=2*m
mk=cv2.dilate(pit.astype('u1'),np.ones((7,7)))>0; V2,F2=sheet("p",mk,np.full((n,n),-2.45)); vs.append(V2); fs.append(np.concatenate([F2[:,[0,1,2]],F2[:,[0,2,3]]])+o_); o_+=len(V2)
import barrow as B
for k,pt in B.COVER:
    if k in "WD": continue
    pt=np.array(pt); c0=samp(np.where(W,Hf,Hn),pt[:,0],pt[:,1],0); base=c0.min(); h={"S":5.,"T":5.,"L":1.2}[k]; m=len(pt); vs.append(np.concatenate([np.c_[pt,np.full(m,base-.5)],np.c_[pt,np.full(m,base+h)]])); a=np.arange(m); b=(a+1)%m; f=[np.stack([a,b,b+m],1),np.stack([a,b+m,a+m],1),np.array([[m,m+i,m+i+1] for i in range(1,m-1)])]; fs.append(np.concatenate(f)+o_); o_+=2*m
# ceilings over the Vein, so nobody jumps through it
z=(A==names.index("Vein"))&(sd>-.5); V3,F3=sheet("v",cv2.dilate(z.astype('u1'),np.ones((5,5)))>0,np.full((n,n),.8)); vs.append(V3); fs.append(np.concatenate([F3[:,[0,2,1]],F3[:,[0,3,2]]])+o_)
o=make("SM_B_Hull",np.concatenate(vs),np.concatenate(fs),["Soil"],smooth=False); print("hull",o); out(o)

import subprocess; print(subprocess.run([r"C:\Program Files\Git\bin\bash.exe","/c/BattleOfGods/Art/scripts/bl.sh",r"C:/BattleOfGods/Art/map/lead_mesh.py"],capture_output=True,text=True).stdout)
