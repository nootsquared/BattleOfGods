import sys,time,numpy as np; from multiprocessing import Pool; from measure import *
E=1.65; top=np.where(np.isnan(H),99.,H); 
for p,h in OPEN:
    m=np.zeros((N,N),np.uint8); fill(m,p,1); m=(m>0)&np.isnan(H); top[m]=h
top=np.where((K==1)|(K==3)|(K==4),np.nan_to_num(H)+4,top); top=np.where(K==5,np.nan_to_num(H)+4 if "-shut" in sys.argv else top,top); top=np.where(K==2,np.nan_to_num(H)+1.2,top); top=top.astype(np.float32)
roof=np.zeros((N,N),np.uint8); fill(roof,box(18,-21,57,-13.5),1); fill(roof,box(92,-14,101,36),1)
low=np.full((N,N),99.,np.float32)
for n,p,h in AREAS:
    if n in ARCH: m=np.zeros((N,N),np.uint8); fill(m,p,1); m=(m>0)&~np.isnan(H); low[m]=np.nanmax(H[m])+3.4
Q=[(y,x) for y in range(2,N,5) for x in range(2,N,5) if W[y,x] and K[y,x]==0]; Q=np.array(Q); PX=Q[:,1]*C-R; PY=Q[:,0]*C-R; PZ=H[Q[:,0],Q[:,1]]+E; RF=roof[Q[:,0],Q[:,1]]
def one(i):
    dx,dy,dz=PX-PX[i],PY-PY[i],PZ-PZ[i]; d=np.hypot(dx,dy); vis=np.ones(len(Q),bool); vis[RF!=RF[i]]&=(d[RF!=RF[i]]<9); n=int(d.max()/1.)+1
    t=(np.arange(1,121)/121.)[:,None]
    for a in range(0,len(Q),1500):
        b=slice(a,a+1500); z=PZ[i]+dz[b]*t; w=np.maximum(d[b],.1); taper=np.minimum(1,np.minimum(t,1-t)*8)
        for o in (0,-.55,.55): x=PX[i]+dx[b]*t-dy[b]/w*o*taper; y=PY[i]+dy[b]*t+dx[b]/w*o*taper; iy,ix=((y+R)/C).round().astype(int),((x+R)/C).round().astype(int); vis[b]&=~((top[iy,ix]>z+.05)|(z>low[iy,ix])).any(0)        # a gap as wide as a body, not a crack
    v=vis&(d>1); D=d[v]; an=np.degrees(np.arctan2(dy[v],dx[v]))%360; far=an[D>12]; bins=np.unique((far//15).astype(int)); arcs=sum(((b+1)%24) not in bins for b in bins) if len(bins) else 0
    j=int(np.where(v,d,0).argmax()); return v.sum()*6.25, D.max() if len(D) else 0, max(arcs,1 if len(bins)==24 else arcs), j
if __name__=="__main__":
    t0=time.time()
    with Pool(12) as p: r=p.map(one,range(len(Q)),chunksize=40)
    a=np.array(r); np.savez("sight.npz",Q=Q,see=a[:,0],far=a[:,1],arcs=a[:,2],j=a[:,3].astype(int)); print("points",len(Q),"secs %.0f"%(time.time()-t0))
    nm=lambda i:AREAS[A[Q[i][0],Q[i][1]]][0] if A[Q[i][0],Q[i][1]]>=0 else "stream"
    from collections import defaultdict; Z=defaultdict(list); L=defaultdict(lambda:(0,0,0))
    for i in range(len(Q)):
        Z[nm(i)].append(i); k=tuple(sorted((nm(i),nm(int(a[i,3]))))); 
        if a[i,1]>L[k][0]: L[k]=(a[i,1],i,int(a[i,3]))
    print(f"{'':12s} floor  sees(avg,max m2)  longest  angles to watch (avg,max)")
    for z,q in sorted(Z.items(),key=lambda e:-a[e[1],0].mean()): print(f"{z:12s} {len(q)*6.25:5.0f}  {a[q,0].mean():6.0f} {a[q,0].max():6.0f}   {a[q,1].max():5.0f}   {a[q,2].mean():4.1f} {a[q,2].max():3.0f}")
    print("longest per spot: median %.0f, 90%% under %.0f, over 70 m %.0f%%, sees %.0f m2"%(np.median(a[:,1]),np.percentile(a[:,1],90),100*(a[:,1]>70).mean(),a[:,0].mean())); print("longest lines:"); 
    for k,(d,i,j) in sorted(L.items(),key=lambda e:-e[1][0])[:14]: print(f"  {d:4.0f} m  {k[0]} to {k[1]}  ({PX[i]:.0f},{PY[i]:.0f}) to ({PX[j]:.0f},{PY[j]:.0f})")
