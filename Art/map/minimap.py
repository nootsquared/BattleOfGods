"""the map on screen: /Game/UI/t_barrow. Flat shapes only: pale floors a little lighter the higher they are, blue water, white stone, the two letters are drawn by the game. Square, 226 m wide, north up."""
from barrow import *
S=1024; HW=102.; H,A,K,X,Y=grid(); up=lambda a,i: cv2.resize(a,(S,S),interpolation=i)

pad=int(abs(HW-R)/C); P=lambda a,v: a[pad:-pad,pad:-pad] if R>HW else np.pad(a,pad,constant_values=v)
h=P(np.nan_to_num(H,nan=-9.),-9.); ok=(h>-8).astype('f4'); k=P(K,0); n=h.shape[0]
sm=lambda m,s=2.2: np.clip((cv2.GaussianBlur(up(m.astype('f4'),cv2.INTER_LINEAR),(0,0),s)-.5)*3.2+.5,0,1)
fl=sm(ok); hh=up(h.astype('f4'),cv2.INTER_NEAREST); hh=cv2.GaussianBlur(np.where(hh<-8,0,hh),(0,0),2)
t=np.clip((np.floor((hh+.25)/.5)*.5+.5)/4.6,0,1)[...,None]; base=(1-t)*np.array([.36,.39,.41])+t*np.array([.72,.74,.72])
wat=sm((h<-.9)&(h>-8)); base=base*(1-wat[...,None])+wat[...,None]*np.array([.30,.56,.66])
rgb=base; edge=np.clip(cv2.dilate(fl,np.ones((7,7)))-fl,0,1)
for kinds,col in (((3,),(.36,.58,.36)),((2,),(.80,.80,.78)),((1,),(.97,.97,.95))):
    m=sm(np.isin(k,kinds)&(ok>0),1.4); o=cv2.dilate(m,np.ones((5,5))); rgb=rgb*(1-.55*(o-m)[...,None]); rgb=rgb*(1-m[...,None])+m[...,None]*np.array(col)
al=np.maximum(fl*.92,edge*.95); rgb=np.where(edge[...,None]>.4,np.array([.95,.95,.93]),rgb); out=np.dstack([rgb[...,::-1],al])[::-1]
cv2.imwrite(r"C:\BattleOfGods\Art\map\tex\t_barrow.png",np.clip(out*255,0,255).astype('u1')); cv2.imwrite(r"C:\BattleOfGods\Art\map\blend\t_barrow_view.png",np.clip((out[...,:3]*out[...,3:]+np.array([.10,.13,.10])*(1-out[...,3:]))*255,0,255).astype('u1'))
