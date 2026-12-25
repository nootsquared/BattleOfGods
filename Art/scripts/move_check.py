"""Pace, shoulder and head movement from the tour recording"""
import numpy as np
b=np.genfromtxt("C:/BattleOfGods/Saved/Hero/tour.csv",delimiter=","); T,s=b[:,0],b[:,2]; m=(T>13)&(T<13.95)
for n,i in(("head",6),("shoulderL",11),("shoulderR",12),("handR",5),("ballL",2)):
    x=b[:,3+10*i+3:3+10*i+6][m]; print("%-9s side %.1f fwd %.1f up %.1f  mean height %.1f"%(n,*np.ptp(x,axis=0),x[:,2].mean()))
for n,t in(("start",1.0),("stop",7.6)): i=np.argmax(T>t); print(n,"speed every 17 ms",s[i:i+12].round().astype(int))
for n,i in(("ball_l",2),("ball_r",3)):   # slide while the ball of the foot is on the ground, running straight
    p=b[:,3+10*i:3+10*i+3][m]; v=np.linalg.norm(np.diff(p[:,:2],axis=0),axis=1)*60; d=p[1:,2]<p[:,2].min()+2.5; print(n,"on ground %d frames, slide median %.0f cm/s"%(d.sum(),np.median(v[d])))
