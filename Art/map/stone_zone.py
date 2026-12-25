"""T_BStZ: stone colour of every area (rgb) and how mossy it is (a). T_BStG: colour of what grows on it (rgb), lichen (a). 0.25 m cells, row = north, like T_ZoneW"""
import sys; sys.path[:0]=[r"C:\BattleOfGods\Art\map"]; import numpy as np,cv2; from scipy.ndimage import distance_transform_edt as edt; from places import PLACE
Z=np.load("fields.npz"); A=Z["zone"].copy(); nm=list(Z["names"]); H=Z["floor"]; W=~np.isnan(H); ix=edt(A<0,return_indices=True)[1]; q=A[ix[0],ix[1]]
hx=lambda h: np.array([int(h[i:i+2],16) for i in(1,3,5)])
STONE=dict(Landing="#cbb793",Meadow="#c2b388",Trellis="#a8674a",Steps="#e2dccb",Burrow="#4b443d",Lych="#4c504f",Cleft="#5a6370",Vein="#5a4145",Lee="#a19d85",Cairn="#7c848a",Basin="#aab09a",Nape="#7f7d79",Hip="#8b7d6f",Jaw="#c4a593")
GREEN=dict(Wrist="#9c5232",Jaw="#7e2f33",Shoulder="#b5692a",Nape="#335a57",Temple="#4a7464",Collar="#5d9f9a",Burrow="#43533a",Lych="#5a5a34",Ribs="#6b5a86",Cairn="#7b8a78",Blade="#6b8a7c",Hip="#6f6b3c",Meadow="#83893a",Marrow="#c98a2c",Shrine="#a9ab86",Trellis="#6d7434",Steps="#5d7f4a",Knuckles="#6f8444",Spine="#8e9a78",Fingertips="#9aa37a",Landing="#93904e",Narrow="#7d5a35",Cleft="#46604f")
AM=dict(Jaw=.45,Nape=.45,Elbow=.8,Basin=.62,Lee=.62,Burrow=.45,Lych=.55,Wrist=.28,Cairn=.45,Cleft=.35,Narrow=.18,Palm=.25)
S=np.zeros((len(nm)+1,4),'u1'); G=np.zeros((len(nm)+1,4),'u1')
for i,n in enumerate(nm):
    v=PLACE.get(n); w=STONE.get(n,v[7] if v else "#a79a78"); a=AM.get(n,min(.8,v[8]*1.4+.06) if v else .4); S[i]=[*hx(w)[::-1],int(a*255)]; G[i]=[*hx(GREEN.get(n,"#6d8c38"))[::-1],int(255*(.3 if a<.2 else .75))]
S[-1]=[*hx("#b7c1ab")[::-1],150]; G[-1]=[*hx("#5c8a4c")[::-1],60]; q=np.where((np.nan_to_num(H)<-.8)&W&(q==nm.index("Basin")),len(nm),q)
cv2.imwrite("tex/T_BStZ.png",S[q]); cv2.imwrite("tex/T_BStG.png",G[q]); print("zones",len(nm))
