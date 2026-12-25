"""finds where a single stone would break the most over-long lines, without pinching anyone's way"""
import sys; from sight import *; from scipy.ndimage import distance_transform_edt as edt
FARM=float(sys.argv[1]) if len(sys.argv)>1 else 62
def far(i):
    dx,dy,dz=PX-PX[i],PY-PY[i],PZ-PZ[i]; d=np.hypot(dx,dy); k=np.where((d>FARM)&(np.arange(len(Q))>i)&(RF==RF[i]))[0]
    if not len(k): return k
    t=(np.arange(1,161)/161.)[:,None]; h=top[((PY[i]+dy[k]*t+R)/C).round().astype(int),((PX[i]+dx[k]*t+R)/C).round().astype(int)]; return k[~(h>PZ[i]+dz[k]*t+.05).any(0)]
if __name__=="__main__":
    with Pool(12) as p: r=p.map(far,range(len(Q)),chunksize=40)
    a=np.concatenate([np.full(len(k),i) for i,k in enumerate(r)]); b=np.concatenate(r); print("lines over",FARM,":",len(a)); rng=np.random.default_rng(1)
    if len(a)>60000: s=rng.choice(len(a),60000,False); a,b=a[s],b[s]
    t=np.arange(3,158)/161.; lx=PX[a][:,None]+(PX[b]-PX[a])[:,None]*t; ly=PY[a][:,None]+(PY[b]-PY[a])[:,None]*t; ci=((ly+R)/2).astype(np.int16); cj=((lx+R)/2).astype(np.int16); M=int(2*R/2)+1
    free=W&(K==0); alive=np.ones(len(a),bool); F=free.copy(); bad=np.zeros((N,N),bool)
    for n,q in (("Landing",AREAS[0][1]),("Cairn",[z for z in AREAS if z[0]=="Crown"][0][1])): m=np.zeros((N,N),np.uint8); fill(m,q,1); bad|=m>0
    for step in range(int(sys.argv[2]) if len(sys.argv)>2 else 16):
        D=edt(F)*C; cnt=np.zeros((M,M)); f=ci[alive].astype(int)*M+cj[alive]; f=np.sort(f,axis=1); u=np.concatenate([[True]*0]) ; first=np.ones_like(f,bool); first[:,1:]=f[:,1:]!=f[:,:-1]; cnt=np.bincount(f[first],minlength=M*M).reshape(M,M).astype(float)
        cnt3=cv2.blur(cnt,(2,2)); best=None
        for v in np.argsort(-cnt3.ravel())[:900]:
            y,x=divmod(v,M); gy,gx=int(y*2/C)+2,int(x*2/C)+2
            if gy>=N or gx>=N or not F[gy,gx] or bad[gy,gx] or not (D[gy,gx]>=5.7): continue
            best=(x*2-R+1,y*2-R+1); break
        if not best: print("no free place left"); break
        X0,Y0=best; hit=(np.abs(lx-X0)<1.6)&(np.abs(ly-Y0)<1.6); hit=hit.any(1)&alive; alive&=~hit; i=px(best); F[i[1]-3:i[1]+4,i[0]-3:i[0]+4]=False
        print(f"stone at ({X0:.0f},{Y0:.0f}) in {AREAS[A[i[1],i[0]]][0] if A[i[1],i[0]]>=0 else 'stream'}: breaks {hit.sum()}, left {alive.sum()}")
