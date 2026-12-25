"""where the landmarks stand. Writes out/lmb.json. Heights come from fields.npz (and the giant where he rises out of the land)."""
import json,math,os,sys; from lmb_lib import ground,W
g=lambda x,y,d=0: round(float(ground(x,y)[0])+d,2)
PZ=g(-27,25)-.3; SP=1.2
def rows():
    L=[("SM_Lm_Helmet",1.9,-53.2,g(1.9,-53.2,-3.2),0),("SM_Lm_Spear",-27,25,PZ,0,SP),("SM_Lm_Shackle",-60,-20,0,0),("SM_Lm_Pauldron",26.4,-17.3,4.9,104,[1,1,1.12]),("SM_Lm_Crown",-21.4,39.2,g(-21.4,39.2,-.35),0,.92),("SM_Lm_Buckle",81.8,-11.6,g(82.2,-11.6,-.35),-90),("SM_Lm_Belt",0,0,0,0),("SM_Lm_Cord",0,0,0,0),("SM_Lm_Die",-69,56.6,g(-69,56.6,1.75),0),("SM_Lm_Ring",-19.6,46,g(-19.6,46,.9),0)]
    # the pennant is tied to the leaning shaft
    if os.path.exists(W+r"\beads.json"):
        B=json.load(open(W+r"\beads.json"))
        for i,b in enumerate(B): a,c=B[max(0,i-1)],B[min(len(B)-1,i+1)]; dx,dy,dz=[c[k]-a[k] for k in range(3)]; L.append(("SM_Lm_Bead"+"ABC"[b[3]],*[round(t,3) for t in b[:3]],round(math.degrees(math.atan2(dy,dx)),1),1.0 if i%4 else .93,(round(math.degrees(math.atan2(dz,math.hypot(dx,dy))),1),(i*67)%360)))
    # the volley: nine, all from the same side of the sky
    for i,(x,y,kd,lean,az,dp) in enumerate(((41.2,43.4,0,17,38,1.2),(43.0,41.6,1,22,50,1.4),(40.9,40.2,2,14,20,.9),(42.7,38.9,0,25,44,1.6),(41.0,37.2,1,19,33,1.2),(42.6,35.9,0,15,58,1.5),(40.8,34.6,1,24,40,1.1),(43.4,43.6,2,20,30,1.0),(41.9,34.9,0,29,47,1.6))):
        L.append(("SM_Lm_Arrow"+"ABC"[kd],x,y,max(g(x,y),6.2)-dp+(2.4 if 34.2<y<41 else 0),az,[1.0,.94,1.05][i%3],(-lean,0)))
    return L
def pennant():
    from lmb_lib import rot,A_
    M=rot(0,-9,0)@rot(0,0,8); p=M@A_([0,0,15.1])*SP; return ("SM_Lm_Pennant",round(-27+p[0]*1+.35,2),round(25+p[1]+.30,2),round(PZ+p[2],2),52,1.15,(0,0))
def allrows(): return rows()+[pennant()]
if __name__=="__main__": json.dump([dict(mesh=r[0],at=[float(t) for t in r[1:4]],yaw=r[4],scale=r[5] if len(r)>5 else 1,tilt=list(r[6]) if len(r)>6 else [0,0],shadow=True,far=0) for r in allrows()],open("out/lmb.json","w"),indent=0); print(len(allrows()),"placed")
