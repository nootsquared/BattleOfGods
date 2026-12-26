import csv,glob,os,statistics as st; csv.field_size_limit(10**8)
f=max(glob.glob(os.path.expandvars(r"%LOCALAPPDATA%\UnrealEngine\5.8\Saved\Profiling\CSV\*.csv")),key=os.path.getmtime); R=list(csv.reader(open(f,errors='ignore'))); H=max((r for r in R if 'FrameTime' in r),key=len); D=[r+['0']*(len(H)-len(r)) for r in R if 'FrameTime' not in r and len(r)>20]; D=[r for r in D if r[H.index("FrameTime")].replace(".","").isdigit()]
n=len(D)
for k in H:
    if k in ('FrameTime','GPUTime','RenderThreadTime','GameThreadTime','RHIThreadTime') or k.startswith('GPU/'):
        try: v=[float(r[H.index(k)] or 0) for r in D[n//2:]]
        except: continue
        if st.median(v)>.25: print(f"{k:42s} median {st.median(v):6.2f}  p95 {sorted(v)[int(len(v)*.95)]:6.2f}")
print(n)
for k in H:
    if k.startswith('Exclusive/GameThread') or k.startswith('Hero/') or k.startswith('Ticks/'):
        try: v=[float(r[H.index(k)] or 0) for r in D[n//2:]]
        except: continue
        if st.median(v)>.15: print(f"{k:60s} median {st.median(v):6.2f}  p95 {sorted(v)[int(len(v)*.95)]:6.2f}")
