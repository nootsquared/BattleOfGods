"""Menu art in the game's own look: flat colour, one hard shade, ink outline. No gradients, no texture, no soft shadow. -> Art/ui"""
import numpy as np,cv2,random,math,sys
from PIL import Image,ImageDraw,ImageFont
O="C:/BattleOfGods/Art/ui/"; F="C:/BattleOfGods/Art/fonts_try/"; Z=4
def rgb(h): return np.array([int(h[i:i+2],16) for i in(1,3,5)],np.float32)
INK=rgb("#170b10"); IVORY=(rgb("#fbeed3"),rgb("#cfae86")); GOLD=(rgb("#ffc64a"),rgb("#c9791c")); LIT=(rgb("#fff0b0"),rgb("#ffc64a"))
def el(r): r=max(1,int(round(r))); return cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1))
def sh(m,x,y): return cv2.warpAffine(m,np.float32([[1,0,x],[0,1,y]]),(m.shape[1],m.shape[0]))
class Pic:
    def __init__(s,W,H): s.c=np.zeros((H,W,3),np.float32)+INK; s.a=np.zeros((H,W),np.float32)
    def put(s,m,col): k=(m.astype(np.float32)/255)[...,None]; s.c=s.c*(1-k)+col*k; s.a=np.maximum(s.a,m/255.)
    def ink(s,m,w,drop=0):
        o=cv2.dilate(m,el(w)); 
        for i in range(1,int(drop)+1,2): o=np.maximum(o,sh(cv2.dilate(m,el(w)),i*.35,i))
        s.put(o,INK)
    def cel(s,m,pal,d): s.put(m,pal[1]); s.put(np.minimum(m,sh(m,-d*.6,-d)),pal[0])
    def save(s,n,f):
        p=np.dstack([s.c*s.a[...,None],s.a*255]); h,w=s.a.shape; p=cv2.resize(p,(w//f,h//f),interpolation=cv2.INTER_AREA); al=np.maximum(p[...,3:]/255,1e-4); cv2.imwrite(O+n+".png",np.dstack([(p[...,:3]/al)[...,::-1].clip(0,255),p[...,3]]).astype(np.uint8))
f=ImageFont.truetype(F+"ProtestStrike.ttf",64*Z)
for w in sys.argv[1:]:
    im=Image.new("L",(int(f.getlength(w))+Z*32,96*Z)); ImageDraw.Draw(im).text((Z*16,Z*8),w,font=f,fill=255); m=np.array(im); n="w_"+w.lower().replace(" ","").replace("?","")
    for e,p in(("",IVORY),("_g",GOLD)): q=Pic(m.shape[1],m.shape[0]); q.ink(m,Z*3.0,Z*2); q.cel(m,p,Z*2.4); q.save(n+e,2)
