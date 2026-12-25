"""How long every way takes, what every spot can see, and where people really go"""
import sys,numpy as np; sys.path.insert(0,__file__.rsplit("measure",1)[0]); from plan import *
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
    SP={"Attack":(0,-108),"Defend":(0,96)}; TO={"A statue":(-64,14),"Ramp top":(-62,-6),"Passage end":(-41,0),"Aqueduct end":(-40,18.5),"A steps":(-56,44),"Gallery":(-93,15),"Gatehouse S":(-3,9),"Gatehouse N":(12,36),"Middle":(2,-14),"Balcony":(41,17),"B statue":(70,12),"Wheel mouth":(71,-3),"Drain out":(54,-2),"B steps":(68,41),"Tunnel end":(90,40),"Street":(0,57)}
    D={k:(dijkstra(G,indices=at(p)),dijkstra(GD,indices=at(p)),dijkstra(GR,indices=at(p))) for k,p in SP.items()}
    print(f"{'':14s} {'attack run':>10s} {'dash':>6s} {'roots cut':>9s} | {'defend run':>10s} {'dash':>6s} {'edge':>6s}")
    for n,p in TO.items(): a=[D['Attack'][i][at(p)] for i in range(3)]; d=[D['Defend'][i][at(p)] for i in range(3)]; print(f"{n:14s} {a[0]/RUN:10.1f} {a[1]/DASH:6.1f} {a[2]/RUN:9.1f} | {d[0]/RUN:10.1f} {d[1]/DASH:6.1f} {(a[2]-d[2])/RUN:6.1f}")
    s=dijkstra(GR,indices=at((-64,14))); print("A to B run %.1f dash %.1f; back %.1f"%(s[at((70,12))]/RUN,s[at((70,12))]/DASH,dijkstra(GR,indices=at((70,12)))[at((-64,14))]/RUN))
