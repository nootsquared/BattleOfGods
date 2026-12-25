"""The shared picture of Barrow every tool reads: Art/map/fields.npz, 0.25 m cells, row = north, column = east.
floor: height you stand on (m, NaN where nobody walks); top: height of the ground where nobody walks (the banks and mounds); cover: 0 none 1 S 2 L 3 T 4 W 5 D; giant: his body in plan; zone: index into names; pit: drops nobody stands in (3 m deep, brambles at the bottom); sill: low open ledges; roof: height of what is overhead, 99 open sky; edge: metres to the nearest walkable cell (0 inside)."""
import sys; sys.path.insert(0,r"C:\BattleOfGods\Art\map"); import barrow as B, numpy as np, cv2, math; from scipy.ndimage import distance_transform_edt, gaussian_filter
B.C=.25; B.R=112.; B.N=n=int(2*B.R/B.C); C,R=B.C,B.R
H,A,K,X,Y=B.grid(); W=~np.isnan(H)
# slopes and joins between spots are worn smooth, real steps (over 0.6 m) stay sharp
Hs=np.where(W,H,0.)
for _ in range(10):
    num=np.zeros_like(Hs); den=np.zeros_like(Hs)
    for dy,dx in ((0,1),(1,0),(0,-1),(-1,0)): q=np.roll(Hs,(dy,dx),(0,1)); ok=np.roll(W,(dy,dx),(0,1))&W&(abs(q-Hs)<.45); num+=np.where(ok,q,0); den+=ok
    Hs=np.where(W,(Hs+num)/(1+den),0.)
H=np.where(W,Hs,np.nan)
d,ix=distance_transform_edt(~W,return_indices=True); d*=C; near=np.nan_to_num(H)[ix[0],ix[1]]; near=gaussian_filter(near,6)
r=np.random.default_rng(8); noise=sum(gaussian_filter(r.normal(size=(n,n)),s)*s*a for s,a in ((60,1.6),(24,1.),(9,.35)))
from places import BANKS
nmz=[a[0] for a in B.AREAS]; bh=np.array([BANKS.get(q,(4.6,1.4))[0] for q in nmz]+[4.6]); bw=np.array([BANKS.get(q,(4.6,1.4))[1] for q in nmz]+[1.4]); za=A[ix[0],ix[1]]; bh,bw=(gaussian_filter(q[za].astype(float),7) for q in (bh,bw))
# the land itself is one level plain, flush with the arena's own ground (PLAIN); everything people walk on is a hollow worn into it
PLAIN=8.8; roll=sum(gaussian_filter(r.normal(size=(n,n)),s_)*s_*a_ for s_,a_ in ((26,1.),(11,.35))); lip=np.minimum(near+np.maximum(bh+bw*.25*np.clip(noise,-1,1.6),3.6),PLAIN)
u_=np.clip(d/9.5,0,1); rise=u_*u_*(3-2*u_); rim=np.hypot(X,Y); top=lip+(PLAIN-lip)*rise-np.clip(.45+roll*.55,0,1.7)*np.clip(d/5,0,1)*np.clip((112-rim)/14,0,1); top=np.minimum(top,PLAIN); top=np.where(rim>112,PLAIN,top)
pit=np.zeros((n,n),bool); sill=np.zeros((n,n),bool)
stone=np.zeros((n,n),np.uint8)       # standing stone, the fingers above all, is never part of a ledge
for k_,p_ in B.COVER:
    if k_=='S': B.fill(stone,p_,1)
for pts,s in B.OPEN:
    m=np.zeros((n,n),np.uint8); B.fill(m,pts,1); m=(m>0)&~W&~sill&(stone==0)
    if s>0: H[m]=s; sill|=m                 # low ledges between the fingers and in front of the Eye: open, and you can step onto them
    else: top[m]=s; pit|=m                  # a drop with nothing in it but brambles, three metres down: only a dash gets across
W=~np.isnan(H); d=distance_transform_edt(~W)*C
roof=np.full((n,n),99.,np.float32)          # what is over your head: absolute height, 99 = open sky
for i,a_ in enumerate(B.AREAS):
    z=(A==i)
    if a_[0]=="Vein": roof[z]=.8
    elif a_[0] in ("Cleft","Narrow","Burrow","Lych","Jaw","Shrine"): roof[z]=np.nan_to_num(H)[z]+4.8
fc=(X>-17)&(X<-8)&(Y>9.5)&(Y<36)&~np.isnan(H); roof[fc]=np.minimum(roof[fc],H[fc]+4.7)      # his face hangs over the Eye and part of the Temple
yy=Y[:, :]; 
g=np.zeros((n,n),np.uint8)
def cap(a,b,ra,rb):
    for t in np.linspace(0,1,80): cv2.circle(g,B.px((a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t)),int((ra+(rb-ra)*t)/C),1,-1)
def ell(x,y,a,b): cv2.ellipse(g,B.px((x,y)),(int(a/C),int(b/C)),0,0,360,1,-1)
for y in (4,14,24,34): cap((-74,y),(-89,y+1.5),4.2,3.)
cap((-52,0),(-41,-15),6.5,3.8); ell(-62,18,24,26); cap((-50,18),(-14,19.5),10,8.6); ell(-1,23,23,15.5); ell(-6,31,19,11); cap((14,18),(34,14),9,13); ell(37,16,17,25); ell(68,18,33,29); cap((88,14),(104,-6),21,13); cap((100,-6),(104,-30),12,9)
g=(g>0)&(rim<111)
np.savez_compressed(r"C:\BattleOfGods\Art\map\fields.npz",floor=H.astype('f4'),top=top.astype('f4'),cover=K,giant=g,zone=A,edge=np.where(W,0,d).astype('f4'),pit=pit,sill=sill,roof=roof,names=[a[0] for a in B.AREAS],C=C,R=R)
# every area's own colours, looked up by the ground and wall materials
from places import PLACE
def paint():
    hx=lambda h:[int(h[i:i+2],16) for i in(1,3,5)]; q=np.where(A>=0,A,A[ix[0],ix[1]]); m=len(nmz); T=np.zeros((m+2,4,3),np.uint8)
    for i,k in enumerate(nmz+["Stream","Plain"]):
        v=PLACE.get(k) or ("","","",2,"#c8a878","#8f9a4c",0,"#a79a78",.4,""); T[i]=[hx(v[4]),hx(v[5]),hx(v[7]),[v[3]*30+15,v[6]*30+15,int(v[8]*255)]]
    q=np.where((np.nan_to_num(H)<-.8)&W&(q==nmz.index("Basin")),m,q); q=np.where(rim>106,m+1,q)
    for j,s in enumerate(("T_ZoneA","T_ZoneB","T_ZoneW","T_ZoneK")): cv2.imwrite(rf"C:\BattleOfGods\Art\map\tex\{s}.png",T[q][:,:,j,::-1])
if __name__=="__main__": paint()
if __name__=="__main__":
    print(n,"floor m2",W.sum()*C*C,"giant unwalked m2",(g&~W).sum()*C*C,"other unwalked m2",(~W&~g&(rim<119)).sum()*C*C,np.nanmin(H),np.nanmax(H),top[~W].min(),top[~W].max())

    # what the game itself reads: int16 centimetres (floor, top, roof), bytes (cover, zone, flags)
    import struct; q=lambda a,bad: np.where(np.isnan(a)|(a>90),bad,np.round(np.nan_to_num(a)*100)).astype("<i2")
    fl=(pit*1+sill*2).astype("u1"); os_=r"C:\BattleOfGods\Content\Barrow\Data"; import os; os.makedirs(os_,exist_ok=True); nm="|".join(a[0] for a in B.AREAS).encode()
    open(os_+r"\barrow.bin","wb").write(struct.pack("<iffi",n,C,R,len(nm))+nm+q(H,-32768).tobytes()+q(top,0).tobytes()+q(roof,32767).tobytes()+K.astype("u1").tobytes()+np.where(A<0,255,A).astype("u1").tobytes()+fl.tobytes()); print("bin",os.path.getsize(os_+r"\barrow.bin"))
