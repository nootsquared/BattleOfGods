"""plan -> clean outlines and a height sheet for the model"""
from plan import *; import pickle; from scipy.ndimage import distance_transform_edt as edt, gaussian_filter as gf, zoom
H,A,K,X,Y=grid(); s=10; M=int(2*R*s); q=lambda p:np.array([[(a+R)*s,(b+R)*s] for a,b in p],np.int32)
m=np.zeros((M,M),np.uint8)
for n,p,h in AREAS: cv2.fillPoly(m,[q(p)],255)
m=cv2.dilate(m,np.ones((3,3),np.uint8)); m=(cv2.GaussianBlur(m,(0,0),6)>127).astype(np.uint8)
cs,hi=cv2.findContours(m,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE); out=[]
for c,h in zip(cs,hi[0]):
    if len(c)<60: continue
    c=cv2.approxPolyDP(c,1.2,True)[:,0]/s-R; out.append((c.tolist(),h[3]>=0))
# height sheet, 0.25 m, spread under the walls
z=2; ok=~np.isnan(H); ix=edt(~ok,return_distances=False,return_indices=True); F=H[tuple(ix)]; F=np.repeat(np.repeat(F,z,0),z,1)
for n,p,h in AREAS:                                                     # smooth slopes again after the repeat
    pass
Fl=cv2.resize(H[tuple(ix)].astype(np.float32),(F.shape[1],F.shape[0]),interpolation=cv2.INTER_LINEAR); k3=np.ones((5,5)); jump=cv2.dilate(F.astype(np.float32),k3)-cv2.erode(F.astype(np.float32),k3); F=np.where(jump<.75,Fl,F)
ai=np.repeat(np.repeat(A[tuple(ix)],z,0),z,1); st=np.isin(ai,[i for i,a in enumerate(AREAS) if "stair" in a[0] or a[0]=="Gallery end"]); F=np.where(st,np.round(F/.44)*.44,F)
near=np.repeat(np.repeat(edt(ok)*C,z,0),z,1); near=gf(near,1.2); stone=("South stair","Ramp","Gallery stair","A","Gallery","Gallery end","Passage","West lift","Aqueduct","Hall stair","Gatehouse","Hall","East lift","Balcony","Balcony stair","B","B steps","Street","A steps","North stair","Tunnel"); ids=[i for i,a in enumerate(AREAS) if a[0] in stone]
St=np.isin(A[tuple(ix)],ids).astype(float); St=gf(np.repeat(np.repeat(St,z,0),z,1),3.); far=np.repeat(np.repeat(ok|(edt(~ok)<3),z,0),z,1)
pickle.dump(dict(out=out,F=F,near=near,St=St,far=far,C=C/z,R=R,cover=COVER,statue=STATUE,areas=AREAS),open("shape.pkl","wb")); print(len(out),[len(o[0]) for o in out],F.shape)
