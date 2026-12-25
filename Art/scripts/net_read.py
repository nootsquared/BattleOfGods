# compares what every machine saw of every player with what that player's own machine says: place, health, downs. "You" is matched to "Player N" by who the track fits.
import re,bisect,math,glob,os,sys
D="C:/BattleOfGods/Saved/Logs/net"+(sys.argv[1] if len(sys.argv)>1 else "")+"_%s.log"; R=[r for r in("host","client","client2","client3") if os.path.exists(D%r) and os.path.getmtime(D%r)>os.path.getmtime(D%"host")-60]; pos={}; st={}
for r in R:
    for l in open(D%r,encoding="utf8",errors="ignore"):
        m=re.search(r"NETPOS (\d+) (You|Player \d+) (\d) (-?[\d.]+) (-?[\d.]+) (-?[\d.]+)",l)
        if m: pos.setdefault(r,{}).setdefault(m[2],[]).append((int(m[1]),*map(float,m.group(4,5,6))))
        m=re.search(r"NETSTATE (\d+) (You|Player \d+) side (\d) health ([\d.-]+) shield ([\d.-]+) .*? down (\d) .*?downs (\d+) outs (\d+) delay (\d+)",l)
        if m: st.setdefault(r,{}).setdefault(m[2],[]).append((int(m[1]),*map(float,m.groups()[3:])))
def at(L,T,t):
    i=bisect.bisect(T,t)
    if i==0 or i==len(L): return None
    a,b=L[i-1],L[i]
    if b[0]-a[0]>400: return None
    u=(t-a[0])/(b[0]-a[0]); return [a[k]+(b[k]-a[k])*u for k in(1,2,3)]
def fit(A,B):
    best=None; T=[p[0] for p in A]
    for lag in range(0,500,10):
        e=sorted(math.dist(q,p[1:4]) for p in B if (q:=at(A,T,p[0]-lag)))
        if len(e)>20 and (best is None or e[len(e)//2]<best[1]): best=(lag,e[len(e)//2],e[int(len(e)*.95)],e[-1],len(e))
    return best
for own in R:
    A=pos.get(own,{}).get("You",[])
    for far in R:
        if far==own: continue
        c=[(f,n) for n,B in pos.get(far,{}).items() if n!="You" and (f:=fit(A,B))]
        if not c: print(own,"never seen on",far); continue
        f,n=min(c,key=lambda x:x[0][1]); a=st[own]["You"]; b=st[far].get(n,[]); d=[]; last=(a[0],a[0])
        for x in a[:-6]:
            y=min(b,key=lambda y:abs(y[0]-x[0]),default=None)
            if y and abs(y[0]-x[0])<300: d.append(abs(x[1]-y[1])); last=(x,y)
        d.sort(); print(f"{own:8s} seen on {far:8s} as {n}: {f[0]:3d} ms late, off {f[1]:.1f} cm typically, {f[2]:.0f} at 95%, max {f[3]:.0f} | health off {d[len(d)//2] if d else -1:.0f} typically, same {sum(q<1 for q in d)}/{len(d)} | downs/outs {last[0][4]:.0f}/{last[0][5]:.0f} vs {last[1][4]:.0f}/{last[1][5]:.0f}")
