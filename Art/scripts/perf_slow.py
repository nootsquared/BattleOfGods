"""perf_slow.py a.csv [first frame] : how long frames take, and what the slow ones do more of than the usual ones"""
import csv,sys; csv.field_size_limit(10**8)
R=list(csv.reader(open(sys.argv[1],errors='ignore'))); H=max((r for r in R if 'FrameTime' in r),key=len); I={k:i for i,k in reversed(list(enumerate(H)))}; D=[r+['0']*(len(H)-len(r)) for r in R if 'FrameTime' not in r and len(r)>20]; D=[r for r in D if r[I["FrameTime"]].replace(".","").isdigit()]
def f(r,k):
    try: return float(r[I[k]] or 0)
    except: return 0
n=len(D); D=D[int(sys.argv[2]) if len(sys.argv)>2 else 700:]
for k in ("FrameTime","GameThreadTime","RenderThreadTime","GPUTime"): v=sorted(f(r,k) for r in D); q=lambda p:v[int(p*(len(v)-1))]; print(f"{k:18s} p50 {q(.5):6.2f} p90 {q(.9):6.2f} p95 {q(.95):6.2f} p99 {q(.99):6.2f} max {v[-1]:6.2f}  over 16.7 ms: {100*sum(x>16.7 for x in v)/len(v):.1f}%")
print(n,"frames"); W=sorted(D,key=lambda r:-f(r,'FrameTime'))[:len(D)//20]; N=sorted(D,key=lambda r:f(r,'FrameTime'))[len(D)//4:len(D)*3//4]; m=lambda S,k:sum(f(r,k) for r in S)/len(S)
for h in ("GPU/","Hero/","Exclusive/GameThread","Exclusive/RenderThread"):
    L=sorted(((m(W,k),m(N,k),k) for k in I if k.startswith(h)),reverse=True)[:16]; print(h," | ".join(f"{k.split('/')[-1]} {b:.2f}>{a:.2f}" for a,b,k in L if a>.15))
