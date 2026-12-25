"""tour.py : cameras for the 'where am I' check -> tour.txt, one per line name|x,y,z,yaw,pitch,fov. Two views from the middle of every area: the two most open directions at least 80 degrees apart."""
from barrow import *; import math
H,A,K,X,Y=grid(); nm=[a[0] for a in AREAS]; W=[]
def reach(x,y,z,a):
    for l in np.arange(.5,70,.5):
        i,j=px((x+l*math.cos(a),y+l*math.sin(a)))
        if not(0<=i<N and 0<=j<N) or np.isnan(H[j,i]) or H[j,i]>z or K[j,i] in(1,2,3): return l
    return 70.
for k,n in enumerate(nm):
    m=(A==k)&~np.isnan(H)&(K==0)
    if not m.any(): print("none",n); continue
    d=cv2.distanceTransform(m.astype('u1'),cv2.DIST_L2,5)*C; cx,cy=X[m].mean(),Y[m].mean(); s=np.where(m,np.minimum(d,2.)*4-np.hypot(X-cx,Y-cy)*.5,-1e9); j,i=np.unravel_index(s.argmax(),s.shape); x,y,z=X[j,i],Y[j,i],H[j,i]+1.75
    an=np.radians(np.arange(0,360,10)); r=np.array([np.mean([min(45,reach(x,y,z,a+q)) for q in(-.35,-.17,0,.17,.35)]) for a in an]); a=int(r.argmax()); q=[b for b in range(36) if min(abs(a-b),36-abs(a-b))>=8]; b=q[int(np.argmax(r[q]))]
    for u,v in(("1",a),("2",b)): W.append(f"{n} {u}|{x:.1f},{y:.1f},{z:.2f},{v*10},2,90")
open("tour.txt","w").write("\n".join(W)); print(len(W),W[:4])
