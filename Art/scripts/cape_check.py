# how the hem of the cape behaves in the scripted tour: speed at rest, sudden turns of the hem
import numpy as np
d=np.loadtxt("C:/BattleOfGods/Saved/Hero/tour.csv",delimiter=","); t=d[:,0]; i=3+10*10; p=d[:,i+3:i+6]; q=d[:,i+6:i+10]
for a,b in((0,.9),(15.6,15.95),(21.6,22.4)):
    m=(t>=a)&(t<=b); v=np.linalg.norm(np.diff(p[m],axis=0),axis=1)*60; print("hem",a,b,"range",np.ptp(p[m],axis=0).round(1),"speed med/max",np.median(v).round(1),v.max().round(1))
w=np.degrees(2*np.arccos(np.clip(np.abs((q[1:]*q[:-1]).sum(1)),0,1))); print("hem turn per frame p99",np.percentile(w,99).round(1),"max",w.max().round(1),"frames over 40 deg",(w>40).sum(),t[1:][w>40].round(2))
