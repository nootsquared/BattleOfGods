"""lets a thousand people a side find their own way to somewhere they'd want to be, each with his own taste for risk, and counts where they pass and where the two sides meet"""
import sys; from measure import *; from multiprocessing import Pool; from scipy.ndimage import gaussian_filter
AT=[((-63,12),.36,"Palm"),((68,12),.36,"Ribs"),((3,14),.14,"Jaw"),((41,17),.07,"Collar"),((-13,20),.07,"Eye")]; DE=[((-60,-4),.2,"Wrist"),((72,-4),.2,"Hip"),((-3,8),.18,"Jaw"),((-41,4),.11,"Elbow"),((53,-4),.11,"Vein"),((41,14),.1,"Collar"),((-13,20),.1,"Ear")]
def run(seed):
    r=np.random.default_rng(seed); n=np.exp(gaussian_filter(r.normal(size=(N,N)),14)*22); G=graph(roots=r.random()<.6,doors=r.random()<.75,dash=r.random()<.5,noise=n); o=[]
    for (sp,goals) in (((r.uniform(-12,12),-85),AT),((r.uniform(-12,12),75),DE)):
        s=at(sp); d,pr=dijkstra(G,indices=s,return_predecessors=True); c=np.zeros(W.sum(),np.float32); via=[]
        for g,w,nm in goals:
            i=at(g); 
            if not np.isfinite(d[i]): continue
            path=[]
            while i!=s and i>=0: path.append(i); i=pr[i]
            c[path]+=w; ys,xs=IY[path],IX[path]; z=set(A[ys,xs]); via.append((nm,w,[AREAS[q][0] for q in z if q>=0]))
        o.append((c,via,d))
    return o
IY,IX=np.where(W)
if __name__=="__main__":
    M=240
    with Pool(12) as p: res=p.map(run,range(M),chunksize=5)
    a=sum(r[0][0] for r in res)/M; b=sum(r[1][0] for r in res)/M; np.savez("flow.npz",a=a,b=b)
    from collections import Counter
    for k,nm,gs in ((0,"attack",("Palm","Ribs")),(1,"defend",("Jaw","Wrist","Hip"))):
        for g in gs:
            c=Counter(); w=0
            for r in res:
                for n,q,z in r[k][1]:
                    if n==g: w+=1; c.update(z)
            print(nm,"to",g,{z:f"{100*v/w:.0f}%" for z,v in c.most_common(22) if 3<100*v/w<99})
    used=(a+b)>1e-4; from scipy.ndimage import distance_transform_edt; U=np.zeros((N,N),bool); U[IY,IX]=used; far=distance_transform_edt(~U)*C; fl=W&(A>=0)
    for i,(n,_,_) in enumerate(AREAS): m=fl&(A==i); print(n,"%.0f%% within 3 m of a route"%(100*(far[m]<3).mean()),end="; ")
