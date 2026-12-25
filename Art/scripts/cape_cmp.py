import numpy as np
a=np.genfromtxt("C:/BattleOfGods/Saved/tour_before.csv",delimiter=","); b=np.genfromtxt("C:/BattleOfGods/Saved/Hero/tour.csv",delimiter=","); n=min(len(a),len(b)); c=103
for nm,m in(("before",a[:n]),("after",b[:n])):
    p=m[:,c:c+3]; v=np.linalg.norm(np.diff(p,axis=0),axis=1)*60; j=np.linalg.norm(np.diff(p,2,axis=0),axis=1); print(nm,"range",np.ptp(p,axis=0).round(0),"mean speed %.1f p99 %.0f max %.0f cm/s"%(v.mean(),np.percentile(v,99),v.max()),"sharpest change %.2f cm, p99 %.2f"%(j.max(),np.percentile(j,99)))
d=np.linalg.norm(a[:n,c:c+3]-b[:n,c:c+3],axis=1); print("difference mean %.1f p95 %.1f max %.1f cm"%(d.mean(),np.percentile(d,95),d.max()))
