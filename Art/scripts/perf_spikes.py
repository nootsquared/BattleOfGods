# perf_spikes.py a.csv [n]: the n slowest frames and what stood out in each against the usual
import csv,sys
csv.field_size_limit(10**9); r=list(csv.reader(open(sys.argv[1],encoding='utf-8',errors='replace'))); h=r[0]; R=[x for x in r[701:] if len(x)>=len(h)-1]
def f(x,i):
    try: return float(x[i])
    except Exception: return 0.
K=[i for i,n in enumerate(h) if n.startswith(('Exclusive/','GPU/','Hero/','Ticks/')) or n in('GameThreadTime','RenderThreadTime','GPUTime','RHIThreadTime')]; M={i:sorted(f(x,i) for x in R)[len(R)//2] for i in K}; t=h.index('FrameTime')
for k in sorted(range(len(R)),key=lambda k:-f(R[k],t))[:int(sys.argv[2]) if len(sys.argv)>2 else 10]:
    print(k+700,"%.1f ms"%f(R[k],t)," | ".join("%s +%.1f"%(h[i].replace('Exclusive/',''),d) for d,i in sorted(((f(R[k],i)-M[i],i) for i in K),reverse=True)[:7] if d>.6))
