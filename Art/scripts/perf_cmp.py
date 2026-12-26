# perf_cmp.py a.csv b.csv: what changed between two captures, in ms, usual and slow (95th)
import csv,sys
csv.field_size_limit(10**9)
def ld(p):
    r=list(csv.reader(open(p,encoding='utf-8',errors='replace'))); h=r[0]; o={}
    for i,n in enumerate(h):
        v=[]
        for x in r[701:]:
            if len(x)<len(h)-1: continue
            try: v.append(float(x[i]))
            except Exception: pass
        if v: o[n]=v
    return o
a,b=ld(sys.argv[1]),ld(sys.argv[2]); q=lambda v,p: sorted(v)[int(p*(len(v)-1))]; R=[]
for n in set(a)|set(b):
    if '/' not in n and n not in('FrameTime','GameThreadTime','RenderThreadTime','GPUTime','RHIThreadTime'): continue
    x,y=a.get(n,[0]),b.get(n,[0]); R.append((q(y,.5)-q(x,.5),n,q(x,.5),q(y,.5),q(x,.95),q(y,.95)))
for r in sorted(R):
    if abs(r[0])>.12 or (r[1].startswith('Exclusive/Render') and r[3]>.4) or '/' not in r[1]: print("%-56s usual %7.2f > %7.2f   slow %7.2f > %7.2f"%(r[1],*r[2:]))
