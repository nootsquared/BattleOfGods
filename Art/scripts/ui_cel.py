"""Menu art in the game's own look: flat colour, one hard shade, ink outline. No gradients, no texture, no soft shadow. -> Art/ui"""
import numpy as np,cv2,random,math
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
for w in ("Play","Casts","Settings","Quit","Resume","Controls","Leave match","Back","Invite","Sure?","Ready","Spells","Online","Host","Join"):
    im=Image.new("L",(int(f.getlength(w))+Z*32,96*Z)); ImageDraw.Draw(im).text((Z*16,Z*8),w,font=f,fill=255); m=np.array(im); n="w_"+w.lower().replace(" ","").replace("?","")
    for e,p in(("",IVORY),("_g",GOLD)): q=Pic(m.shape[1],m.shape[0]); q.ink(m,Z*3.0,Z*2); q.cel(m,p,Z*2.4); q.save(n+e,2)
def crack(d,rnd,x,y,a,L,w,st,dep=0,mx=2,lim=1e9,mid=None):
    l=0
    while l<L and x<lim:
        s=rnd.uniform(*st); b=a+rnd.choice((-1,1))*rnd.uniform(.12,.65)-(0 if mid is None or dep else (y-mid)/mid*.55); x1=x+math.cos(b)*s; y1=y+math.sin(b)*s; w0=w*(1-l/L); w1=w*max(.12,1-(l+s)/L); nx,ny=-math.sin(b),math.cos(b)
        d.polygon([(x+nx*w0,y+ny*w0),(x-nx*w0,y-ny*w0),(x1-nx*w1,y1-ny*w1),(x1+nx*w1,y1+ny*w1)],fill=255); d.ellipse((x1-w1,y1-w1,x1+w1,y1+w1),fill=255)
        if dep<mx and rnd.random()<.30: crack(d,rnd,x1,y1,b+rnd.choice((-1,1))*rnd.uniform(.5,1.0),L*.16,w*.6,st,dep+1,mx,lim)
        x,y=x1,y1; l+=s
W,H=1800,180; im=Image.new("L",(W,H)); crack(ImageDraw.Draw(im),random.Random(11),0,H/2,0,W-60,15,(40,130),lim=W-20,mid=H/2,mx=1); m=np.array(im); m[:,1560:]=0; tp=np.linspace(1,0,300); t2=np.zeros_like(m); ys=[int(np.mean(np.where(m[:,x]>127)[0])) if (m[:,x]>127).any() else 90 for x in range(1260,1560)]
for i,x in enumerate(range(1260,1560)): h=max(1,int(9*tp[i])); t2[ys[i]-h:ys[i]+h,x]=255
m[:,1260:1560]=np.minimum(m,cv2.GaussianBlur(t2,(0,0),1))[:,1260:1560]; q=Pic(W,H); q.ink(m,6); q.cel(m,GOLD,4); q.save("f_vein",2)
# Ready up: the framed, chipped slab. Pointed at, only the cracks light up.
W,H=1040*3,320*3; k=3
def poly(e,rnd=None,chips=0):
    x0,y0,x1,y1,c=52-e,42-e,988+e,262+e,56+e*.6; P=[(x0+c,y0),(x1,y0),(x1,y1-c),(x1-c,y1),(x0,y1),(x0,y0+c)]; Q=[]
    for i in range(6):
        a,b=P[i],P[(i+1)%6]; Q.append(a); L=math.dist(a,b)
        for t in sorted(rnd.uniform(.06,.94) for _ in range(int(L/900*chips))) if chips else ():
            ux,uy=(b[0]-a[0])/L,(b[1]-a[1])/L; w=rnd.uniform(9,26); h=rnd.uniform(5,14); cx,cy=a[0]+ux*L*t,a[1]+uy*L*t; Q+=[(cx-ux*w,cy-uy*w),(cx-ux*w*.3-uy*h,cy-uy*w*.3+ux*h),(cx+ux*w*.5-uy*h*.7,cy+uy*w*.5+ux*h*.7),(cx+ux*w,cy+uy*w)]
    im=Image.new("L",(W,H)); ImageDraw.Draw(im).polygon([(x*k,y*k) for x,y in Q],fill=255); return np.array(im)
fr=poly(16); sl=poly(-2,random.Random(3),9); T=ImageFont.truetype(F+"ProtestStrike.ttf",150*k); im=Image.new("L",(W,H)); ImageDraw.Draw(im).text((W/2,152*k),"Ready up",font=T,fill=255,anchor="mm"); tx=np.array(im)
im=Image.new("L",(W,H)); d=ImageDraw.Draw(im); r=random.Random(8)
for x,y,a,L,w in((54,120,.1,300,8),(986,150,math.pi+.1,300,8),(300,262,-1.1,150,6),(800,42,2.0,170,6),(200,42,1.2,110,5)): crack(d,r,x*k,y*k,a,L*k,w*k,(20*k,58*k),mx=1)
cr=np.minimum(np.array(im),cv2.erode(sl,el(3))); keep=255-cv2.dilate(tx,el(13*k)); cr=np.minimum(cr,keep)
for n,ck in(("b_ready",GOLD[0]),("b_ready_hot",rgb("#ff8a12"))):
    q=Pic(W,H); side=fr.copy()
    for i in range(1,15*k,3): side=np.maximum(side,sh(fr,0,i))
    q.ink(side,5*k); q.put(side,rgb("#7d430f")); q.ink(fr,2*k); q.cel(fr,GOLD,5*k); q.ink(sl,3.2*k); q.cel(sl,(rgb("#f3e4c8"),rgb("#c9ab85")),9*k); q.put(cv2.dilate(cr,el(2.6*k)),INK); q.put(cr,ck); q.put(tx,INK); q.save(n,3)
# title: the title letters, with the same ink line
k=2; im=Image.new("L",(1920*k,400*k)); d=ImageDraw.Draw(im); A=ImageFont.truetype(F+"Anton-Regular.ttf",340*k); B=ImageFont.truetype(F+"Anton-Regular.ttf",120*k)
def word(s,x,cap,f,sp):
    for ch in s: d.text((x*k,cap*k-f.getbbox("E")[1]),ch,font=f,fill=255); x+=f.getlength(ch)/k-sp
word("BATTLE",90,52,A,2); word("OF",1012,60,B,0); word("GODS",1192,52,A,2); m=np.array(im); q=Pic(*m.shape[::-1]); q.ink(m,5*k,6*k); q.cel(m,(rgb("#fff0d8"),rgb("#d9b98f")),5*k); q.save("t_title",1)
