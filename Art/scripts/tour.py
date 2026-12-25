import numpy as np
B=["foot_l","foot_r","ball_l","ball_r","hand_l","hand_r","head","shield","pelvis","spine_05","cape_2_5"]
d=np.loadtxt("C:/BattleOfGods/Saved/Hero/tour.csv",delimiter=","); t,air,v=d[:,0],d[:,1],d[:,2]; G=lambda b:d[:,3+B.index(b)*10:13+B.index(b)*10]; print("frames",len(d),"bad",np.isnan(d).sum())
for b in B:
    c=G(b)[:,3:6]; q=G(b)[:,6:]; s=np.linalg.norm(np.diff(c,axis=0),axis=1)*60; a=np.linalg.norm(np.diff(c,2,axis=0),axis=1); w=np.degrees(2*np.arccos(np.clip(np.abs((q[1:]*q[:-1]).sum(1)),0,1)))*60
    k=np.argsort(-a)[:4]; print(f"{b:9} max speed {s.max():6.0f} cm/s  biggest change per frame {a.max():5.1f} cm at t={t[k].round(2)}  spin max {w.max():5.0f} deg/s at {t[w.argmax()]:.2f}")
print("ranges",{b:round(float(np.ptp(G(b)[(t>0)&(t<.9),3:6],axis=0).max()),2) for b in B})
for lab,a,b in(("run",1.6,2.4),("strafe R",3,3.9),("strafe L",4.4,4.95),("back",6.9,7.5),("guard walk",9.4,9.95),("sprint",13.4,13.95),("crouch walk",18.1,18.8),("turn",20.2,21.3),("idle",8,8.2)):
    m=(t>=a)&(t<=b); r=[]
    for s in "lr":
        p=G("ball_"+s)[m,:3]; z=p[:,2]; f=np.linalg.norm(np.diff(p[:,:2],axis=0),axis=1)*60; lo=(z[1:]<z.min()+1.2); r.append(f"{np.median(f[lo]):.0f}")
    print(lab,"body",round(v[m].mean()),"cm/s; planted-foot slide L/R",r,"min heights",G("ball_l")[m,5].min().round(1),G("ball_r")[m,5].min().round(1))
