"""lmb_see.py out.png "x,y,z,yaw,pitch,fov" ... : cel pictures of the landmarks in place"""
import sys; from lmb_lib import *; import lmb_place as Q
have=[r for r in Q.allrows() if os.path.exists(rf"{W}\{r[0]}.npz")]
cams=[tuple(float(t) for t in c.split(",")) for c in sys.argv[2:]]; ex=[c for c in cams]
near=[r for r in have if any(math.hypot(r[1]-c[0],r[2]-c[1])<110 for c in cams)]
view([(r[0],r[1:4],r[4],r[5] if len(r)>5 else 1,r[6] if len(r)>6 else (0,0)) for r in near],cams,sys.argv[1],w=900,h=560)
