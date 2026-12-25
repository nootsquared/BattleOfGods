"""T_BSt_M: r moss clouds, g lichen discs (value picks the colour), b streaks and grain. Tiles."""
import numpy as np, cv2
from scipy.ndimage import gaussian_filter as gf
n=1024; r=np.random.default_rng(4)
def nz(sx,sy=None): q=gf(r.normal(size=(n,n)),(sy or sx,sx),mode='wrap'); return q/q.std()
def flat(q): o=np.argsort(np.argsort(q.ravel())).reshape(n,n)/(n*n-1.); return o
a=flat(nz(38)*1+nz(15)*.6+nz(6)*.33+nz(2.2)*.16)
g=np.zeros((n,n),'f'); X,Y=np.meshgrid(np.arange(n),np.arange(n)); wob=nz(5)*.16+nz(2)*.08
for i in range(150):
    cx,cy=r.uniform(0,n,2); 
    for k in range(r.integers(1,6)):
        x,y=cx+r.normal(0,26),cy+r.normal(0,26); R=r.uniform(3,17)*(1 if k else 1.4); dx=(X-x+n/2)%n-n/2; dy=(Y-y+n/2)%n-n/2; d=np.hypot(dx,dy)/R+wob; v=r.uniform(.25,1); g=np.where((d<1)&(d>.35 if R>12 and r.random()<.4 else d<1),v*(1-.35*(d>.78)),g)
b=flat(nz(2.0,60)*1+nz(6,120)*.8+nz(1.2,14)*.35)
cv2.imwrite(r"C:\BattleOfGods\Art\map\tex\T_BSt_M.png",(np.stack([b,g,a],-1)*255).astype('u1'))
