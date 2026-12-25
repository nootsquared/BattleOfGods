"""How far each part swings while he runs straight, from the tour recording (cm)"""
import numpy as np,sys
b=np.genfromtxt("C:/BattleOfGods/Saved/Hero/tour.csv",delimiter=","); s=b[:,2]; T=b[:,0]; g=b[:,1]==0
for nm,m in(("run",(T>13.0)&(T<13.95)&g),("run2",(T>1.6)&(T<2.45)&g)):
    print(nm,m.sum(),"frames, speed %.0f"%s[m].mean())
    for n,i in(("head",6),("pelvis",8),("chest",9),("handR",5),("handL",4),("ballL",2)):
        x=b[:,3+10*i+3:3+10*i+6][m]; print("  %-7s side %.1f  fwd %.1f  up %.1f"%(n,*np.ptp(x,axis=0)))
