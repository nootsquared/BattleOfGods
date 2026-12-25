"""the walkable edge as smooth lines (same smoothing as the earth banks), cut into stretches by area; and the spans under every roof -> blend/stone_edges.json"""
import numpy as np,cv2,json; from scipy.ndimage import gaussian_filter as gf,distance_transform_edt as edt,map_coordinates
Z=np.load("fields.npz"); H=Z["floor"]; W=~np.isnan(H); C,R=float(Z["C"]),float(Z["R"]); A=Z["zone"]; nm=list(map(str,Z["names"])); sd=edt(W)*C-edt(~W)*C; ss=gf(sd,1.6); pit=Z["pit"]; gy,gx=np.gradient(ss,C)
def samp(a,x,y,o=1): return map_coordinates(a,[(np.asarray(y)+R)/C,(np.asarray(x)+R)/C],order=o,mode='nearest')
ix=edt(~W,return_indices=True)[1]; near=np.nan_to_num(H)[ix[0],ix[1]]; za=A[ix[0],ix[1]]
cs,_=cv2.findContours((cv2.resize(ss.astype('f'),None,fx=2,fy=2,interpolation=cv2.INTER_LINEAR)>0).astype('u1'),cv2.RETR_LIST,cv2.CHAIN_APPROX_NONE); out=[]
for c in cs:
    c=c[:,0].astype(float); p=np.stack([(c[:,0]-.5)/2*C-R,(c[:,1]-.5)/2*C-R],1)
    if len(p)<24: continue
    k=np.exp(-.5*(np.arange(-6,7)/2.2)**2); k/=k.sum(); p=np.stack([np.convolve(np.r_[p[-6:,i],p[:,i],p[:6,i]],k,'valid') for i in(0,1)],1); s=np.r_[0,np.cumsum(np.hypot(*np.diff(np.r_[p,p[:1]],axis=0).T))]; m=int(s[-1]/.25); u=np.linspace(0,s[-1],m,endpoint=False); p=np.stack([np.interp(u,s,np.r_[p[:,i],p[0,i]]) for i in(0,1)],1)
    n=np.stack([samp(gx,*p.T),samp(gy,*p.T)],1); n/=np.maximum(np.hypot(*n.T),1e-3)[:,None]; q=p+n*.6; z=samp(za,*q.T,0).astype(int); pt=samp(pit.astype('f'),*(p-n*.7).T)>.4; h=samp(near,*(p+n*.3).T); t=samp(Z["top"],*(p-n*1.6).T)
    cut=np.flatnonzero((z!=np.roll(z,1))|(pt!=np.roll(pt,1))); cut=cut if len(cut) else np.array([0]); 
    for a,b in zip(cut,np.r_[cut[1:],cut[0]+m]):
        i=np.arange(a,b+1)%m
        if len(i)>8 and not pt[i[2]]: out.append(dict(zone=nm[z[i[2]]],p=p[i].round(3).tolist(),n=n[i].round(3).tolist(),h=h[i].round(3).tolist(),top=t[i].round(2).tolist()))
rf=Z["roof"]; spans={}
for zn,ax in(("Cleft",1),("Narrow",1),("Burrow",0),("Lych",0),("Shrine",1),("Vein",0)):
    m=(A==nm.index(zn))&W&(rf<90); L=[]; idx=np.flatnonzero(m.any(1) if ax==1 else m.any(0))
    for j in idx:
        r=np.flatnonzero(m[j] if ax==1 else m[:,j]); L.append([j*C-R,r.min()*C-R,r.max()*C-R,float(np.nanmedian(H[j][r] if ax==1 else H[r,j])),float(np.median(rf[j][r] if ax==1 else rf[r,j]))])
    spans[zn]=L; print(zn,"along",L[0][0],L[-1][0],"across",L[len(L)//2][1:3],"floor",L[len(L)//2][3:])
json.dump(dict(edges=out,spans=spans),open("blend/stone_edges.json","w")); from collections import Counter; q=Counter()
for e in out: q[e["zone"]]+=len(e["p"])*.25
print(len(out),dict(q))
rfm=(rf<90)&(A!=nm.index("Jaw")); np.savez("blend/stone_roofd.npz",rf=rfm,d=(edt(~rfm)*C).astype("f4"))
