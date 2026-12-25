"""How long every way takes, what every spot can see, and where people really go"""
import sys,numpy as np; sys.path.insert(0,__file__.rsplit("measure",1)[0]); from barrow import *
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import dijkstra,connected_components
H,A,K,X,Y=grid(); W=~np.isnan(H)&(K!=1)&(K!=2)&(K!=3); I=np.full((N,N),-1); I[W]=np.arange(W.sum())
def graph(roots=False,doors=True,dash=False,noise=None):
    Wk=W&((K!=4)|roots)&((K!=5)|doors); r=[];c=[];v=[]
    for dy,dx in ((0,1),(1,0),(1,1),(1,-1),(1,2),(2,1),(1,-2),(2,-1)):
        a=np.s_[0:N-dy,max(0,-dx):N-max(0,dx)]; b=np.s_[dy:N,max(0,dx):N-max(0,-dx)]; ok=Wk[a]&Wk[b]; d=np.hypot(dx,dy)*C; h=H[b]-H[a]; m=.45*max(1,np.hypot(dx,dy)*.8)
        k=np.ones(ok.shape) if noise is None else (noise[a]+noise[b])/2
        for s,(p,q) in ((1,(a,b)),(-1,(b,a))): o=ok&(s*h<=m); r.append(I[p][o]); c.append(I[q][o]); v.append((d*k)[o])
    if dash:
        for f,t in GAPS:
            i,j=I[px(f)[1],px(f)[0]],I[px(t)[1],px(t)[0]]
            if i>=0 and j>=0: r.append([i,j] if H[px(t)[1],px(t)[0]]-H[px(f)[1],px(f)[0]]>-1 else [i]); c.append([j,i] if H[px(t)[1],px(t)[0]]-H[px(f)[1],px(f)[0]]>-1 else [j]); v.append([9]*len(r[-1]))
    n=W.sum(); return coo_matrix((np.concatenate(v),(np.concatenate(r),np.concatenate(c))),shape=(n,n)).tocsr()
def at(p): 
    x,y=px(p); i=I[y,x]
    if i<0: d=(X-p[0])**2+(Y-p[1])**2; d[I<0]=9e9; i=I[np.unravel_index(d.argmin(),d.shape)]
    return i
RUN=6.; DASH=12.9
if __name__=="__main__":
    G=graph(); GD=graph(dash=True); GR=graph(roots=True,dash=True)
    B=np.bincount(connected_components(G,directed=False)[1]); print("pieces",sorted(B)[::-1][:6],"floor m2",int(W.sum()*C*C))
    SP={"Attack":(0,-80),"Defend":(0,70)}; TO={"Palm statue":(-63,12),"Wrist mouth":(-60,-6),"Elbow end":(-41,4),"Forearm end":(-41,18.5),"Knuckles":(-56,42),"Jaw south":(-3,8),"Jaw north":(-3,37),"Basin bridge":(0,-22),"Eye":(-12,20),"Collar edge":(41,17),"Ribs statue":(68,12),"Hip mouth":(71,-3),"Vein out":(53,-2),"Spine":(68,38),"Fingertips":(-89,10),"Marrow end":(90,38)}
    D={k:(dijkstra(G,indices=at(p)),dijkstra(GD,indices=at(p)),dijkstra(GR,indices=at(p))) for k,p in SP.items()}
    print(f"{'':14s} {'attack run':>10s} {'dash':>6s} {'roots cut':>9s} | {'defend run':>10s} {'dash':>6s} {'edge':>6s}")
    for n,p in TO.items(): a=[D['Attack'][i][at(p)] for i in range(3)]; d=[D['Defend'][i][at(p)] for i in range(3)]; print(f"{n:14s} {a[0]/RUN:10.1f} {a[1]/DASH:6.1f} {a[2]/RUN:9.1f} | {d[0]/RUN:10.1f} {d[1]/DASH:6.1f} {(a[2]-d[2])/RUN:6.1f}")
    s=dijkstra(GR,indices=at((-63,12))); print("Palm to Ribs run %.1f dash %.1f; back %.1f"%(s[at((68,12))]/RUN,s[at((68,12))]/DASH,dijkstra(GR,indices=at((68,12)))[at((-63,12))]/RUN))
