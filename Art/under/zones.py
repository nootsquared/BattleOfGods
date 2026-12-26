"""which stone each area is built of and floored with -> tex/T_UnderZone.png (R wall, G floor; row 0 is south). kinds: 0 marble 1 black 2 brick 3 porphyry 4 travertine 5 green marble; floor 4 is bare ground"""
import numpy as np,cv2,os
Z=np.load("fields.npz"); names=list(Z["names"]); A=Z["zone"].copy(); W=~np.isnan(Z["floor"]); n=A.shape[0]
KIND={"South stair":(1,1),"Court":(1,1),"Columns":(4,4),"Ramp":(4,2),"Gallery stair":(3,3),"Gallery":(3,3),"Gallery end":(3,3),"A":(0,0),"Passage":(1,1),"Aqueduct":(4,0),"Hall stair":(4,0),"Left arch":(2,2),"Right arch":(1,1),"Middle":(1,1),"Cells":(2,2),"Gatehouse":(1,1),"Hall":(3,3),"West lift":(1,1),"East lift":(1,1),"Balcony":(0,0),"Balcony stair":(0,0),"Cages":(2,4),"Wheel":(4,4),"Cross":(2,2),"B":(5,5),"Tunnel":(2,2),"B steps":(5,5),"Street":(0,0),"A steps":(0,0),"North stair":(0,0),"Drain":(1,1),"Drain out":(1,1)}
if __name__=="__main__":
    from scipy.ndimage import distance_transform_edt as edt
    ok=W&(A>=0)&(A<200); ix=edt(~ok,return_distances=False,return_indices=True); An=A[tuple(ix)]; miss=[a for a in names if a not in KIND]; print("no stone for",miss)
    w=np.array([KIND.get(a,(0,0))[0] for a in names])[An]; f=np.array([KIND.get(a,(0,0))[1] for a in names])[An]; o=np.zeros((n,n,3),np.uint8); o[...,2]=w*20; o[...,1]=f*20; os.makedirs("tex",exist_ok=True); cv2.imwrite("tex/T_UnderZone.png",o); print(n,np.bincount(w.ravel()),np.bincount(f.ravel()))
