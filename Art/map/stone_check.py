import re,glob
for f in glob.glob("blend/stone_cover.*.log"):
    for l in open(f,errors="ignore"):
        m=re.search(r'CHECK (\S+) (\S) out by (\S+) half (\S+) (\S+) reach \[(.*?)\] top (\S+) tris (\d+)',l)
        if not m: continue
        n,k,o,w,d,r,t,tr=m.groups(); r=[float(x) for x in r.split(',')]; o=float(o); short=max(float(w)-r[0],float(w)-r[1],float(d)-r[2],float(d)-r[3]); q=[]
        if o>.1: q.append('OUT')
        if short>.1: q.append('SHORT %.2f'%short)
        if k=='L' and float(t)>1.24: q.append('TOP')
        if q or int(tr)>90000: print(n,k,o,t,tr,*q)
