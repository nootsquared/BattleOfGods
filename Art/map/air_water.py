"""The stream, solved: how far every spot is from a bank or a stone, and where the water runs. Writes blend/air_water.npz for air_bl.py."""
import numpy as np, cv2; from scipy.ndimage import distance_transform_edt, gaussian_filter, binary_erosion, label; from scipy.sparse import coo_matrix; from scipy.sparse.linalg import spsolve
F=np.load(r"C:\BattleOfGods\Art\map\fields.npz"); fl=F["floor"]; C0,R=float(F["C"]),float(F["R"])
c=.125; x0,x1,y0,y1=-17.,58.,-30.,-3.; nx=int((x1-x0)/c)+1; ny=int((y1-y0)/c)+1; X,Y=np.meshgrid(x0+np.arange(nx)*c,y0+np.arange(ny)*c)
ix=np.clip(np.round((X+R)/C0).astype(int),0,fl.shape[1]-1); iy=np.clip(np.round((Y+R)/C0).astype(int),0,fl.shape[0]-1); H=fl[iy,ix]
under=(abs(X)<3.9)&(Y>-21)&(Y<-13.5)
W=(np.nan_to_num(H,nan=9)<-1.74)|under; W&=(Y<-10)&(X>-16.0)&(X<57.05)
W=cv2.morphologyEx(cv2.morphologyEx(W.astype('u1'),cv2.MORPH_OPEN,np.ones((5,5))),cv2.MORPH_CLOSE,np.ones((5,5)))>0
lab,n=label(W); W=lab==np.argmax(np.bincount(lab[W]))
# flat stones the water has to go round: x, y, half length, half width, angle. 26 cm of stone in 25 cm of water, so nobody trips
STONES=[(-13.2,-19.4,.62,.40,.3),(-12.1,-18.7,.34,.26,1.1),(-9.4,-14.9,.50,.36,2.6),(-6.1,-19.9,.44,.30,.8),(5.6,-15.0,.55,.34,.2),(7.3,-20.0,.66,.42,2.9),(8.2,-19.3,.30,.24,.4),(13.8,-19.6,.46,.34,1.9),(16.6,-14.7,.52,.40,.6),(24.0,-19.9,.60,.38,.1),(29.5,-14.6,.46,.34,2.2),(37.2,-20.1,.55,.36,.5),(43.4,-14.7,.50,.32,2.8),(48.3,-19.8,.62,.42,1.3),(53.9,-14.6,.42,.30,.7)]
S=np.zeros_like(W)
for sx,sy,a,b,t in STONES: u=(X-sx)*np.cos(t)+(Y-sy)*np.sin(t); v=-(X-sx)*np.sin(t)+(Y-sy)*np.cos(t); S|=(u/a)**2+(v/b)**2<1
D=W&~S
pier=(abs(abs(X)-3.55)<.2)&((abs(Y+21)<.5)|(abs(Y+13.5)<.5)|(abs(Y+17.25)<.35))&(Y>-22)
dist=distance_transform_edt(D&~pier)*c
idx=-np.ones(D.shape,int); idx[D]=np.arange(D.sum()); N=int(D.sum())
inflow=D&(X>56.8)&(Y<-15); outflow=D&(X<-15.85)&(Y<-13.6)&(Y>-20.9)
r_,c_,v_=[],[],[]; b=np.zeros(N); diag=np.zeros(N)
for dy,dx in ((0,1),(0,-1),(1,0),(-1,0)):
    nb=np.roll(idx,(-dy,-dx),(0,1)); m=D&(nb>=0); r_.append(idx[m]); c_.append(nb[m]); v_.append(-np.ones(m.sum())); np.add.at(diag,idx[m],1)
L=73.
for m,val in ((inflow,0.),(outflow,L)): diag[idx[m]]+=1e4; b[idx[m]]+=1e4*val
A=coo_matrix((np.concatenate(v_+[diag+1e-9]),(np.concatenate(r_+[np.arange(N)]),np.concatenate(c_+[np.arange(N)]))),shape=(N,N)).tocsr(); phi=np.zeros(D.shape); phi[D]=spsolve(A,b)
# across the flow: 0 on the south shore, wide on the north shore, by the same trick with fixed walls
south=np.zeros_like(D); north=np.zeros_like(D); mid=-17.25
edge=D&~binary_erosion(D|S,np.ones((3,3))); south=edge&(Y<mid)&~inflow&~outflow; north=edge&(Y>=mid)&~inflow&~outflow
b=np.zeros(N); d2=diag.copy()
for m,_ in ((inflow,0),(outflow,0)): d2[idx[m]]-=1e4
for m,val in ((south,0.),(north,7.5)): d2[idx[m]]+=1e4; b[idx[m]]+=1e4*val
A=coo_matrix((np.concatenate(v_+[d2+1e-9]),(np.concatenate(r_+[np.arange(N)]),np.concatenate(c_+[np.arange(N)]))),shape=(N,N)).tocsr(); psi=np.zeros(D.shape); psi[D]=spsolve(A,b)
def spread(a):                       # carry values a little way under the banks and stones
    k=distance_transform_edt(~D,return_distances=False,return_indices=True); return a[k[0],k[1]]
phi,psi=spread(phi),spread(psi); churn=np.clip(1-np.hypot(X-56.2,(Y+17.2)*.8)/3.2,0,1); churn=np.maximum(churn,np.clip(1-(X+16.0)/1.4,0,1)*.6*(X<-14))
big=cv2.dilate(W.astype('u1'),np.ones((5,5)))>0      # the sheet runs 25 cm into the banks so no edge ever shows
np.savez(r"C:\BattleOfGods\Art\map\blend\air_water.npz",X=X,Y=Y,big=big,dist=dist,phi=phi,psi=psi,churn=churn,stones=np.array(STONES)); print("cells",N,"dist",dist.max(),"phi",phi[D].min(),phi[D].max(),"psi",psi[D].min(),psi[D].max())
im=np.zeros(D.shape+(3,),'u1'); im[...,0]=(np.sin(phi*4)*60+90)*D; im[...,1]=(np.sin(psi*8)*60+90)*D; im[...,2]=np.clip(dist*70,0,255); cv2.imwrite(r"C:\BattleOfGods\Art\map\shots\air_flow.png",cv2.resize(im[::-1],None,fx=2.4,fy=2.4))
# how much sun each spot gets: march from the water toward the sun (east .412, north .527, up .743) over floors, banks, stones, roofs
Fz=np.where(np.isnan(fl),F["top"],fl).astype(float); cov=F["cover"]; Fz=Fz+np.where(cov==1,2.8,0)+np.where(cov==2,1.2,0)+np.where(cov==3,2.5,0); Fz=np.where((abs((np.arange(fl.shape[1])*C0-R))<4)[None,:]&(((np.arange(fl.shape[0])*C0-R)>-21.5)&((np.arange(fl.shape[0])*C0-R)<-13))[:,None],np.maximum(Fz,.0),Fz); rf=F["roof"]; Tp=F["top"]
lit=np.zeros(X.shape)
for jx,jy in ((0,0),(.12,0),(-.12,0),(0,.12),(0,-.12)):
    ok=np.ones(X.shape,bool)
    for s in np.arange(.15,16,.2):
        px,py,pz=X+(.412+jx*.35)*s,Y+(.527+jy*.35)*s,-1.74+.743*s; i=np.clip(np.round((py+R)/C0).astype(int),0,fl.shape[0]-1); j=np.clip(np.round((px+R)/C0).astype(int),0,fl.shape[1]-1); ok&=~(pz<Fz[i,j]-.05); r=rf[i,j]; ok&=~((r<90)&(pz>r)&(pz<Tp[i,j]))
    lit+=ok/5.
lit=gaussian_filter(lit,1.5); print("sunlit part",lit[D].mean()); q=dict(np.load(r"C:\BattleOfGods\Art\map\blend\air_water.npz")); q["sun"]=lit; np.savez(r"C:\BattleOfGods\Art\map\blend\air_water.npz",**q)
cv2.imwrite(r"C:\BattleOfGods\Art\map\shots\air_sun.png",cv2.resize((lit*D*255).astype('u1')[::-1],None,fx=2,fy=2))
