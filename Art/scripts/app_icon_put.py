from PIL import Image, ImageFilter, ImageDraw
import numpy as np
T=np.load("C:/BattleOfGods/Saved/_icon.npy"); X=Image.open("C:/BattleOfGods/Art/textures/T_Hero_Shield_D.png").convert("RGB"); M=Image.open("C:/BattleOfGods/Art/textures/T_Hero_Shield_M.png").convert("RGB"); tx=np.asarray(X,float)/255; mk=np.asarray(M,float)/255; n,nw=tx.shape[:2]; mk=np.asarray(M.resize((nw,n)),float)/255; Q=2000; k=Q*.97/(T[:,:,2].max()-T[:,:,2].min()); z0=T[:,:,2].min(); s=Image.new("RGBA",(Q,Q),(0,0,0,0)); dr=ImageDraw.Draw(s)
nr=np.cross(T[:,1,:3]-T[:,0,:3],T[:,2,:3]-T[:,0,:3]); nr/=np.linalg.norm(nr,axis=1)[:,None]+1e-12; L=np.array([.45,-.72,.55]); L/=np.linalg.norm(L)
for i in np.argsort(-T[:,:,1].mean(1)):
    if nr[i,1]>-.02: continue
    u,v=T[i,:,3:].mean(0); a,b=int((1-v)*n)%n,int(u*nw)%nw; c=tx[a,b]*(1.32 if nr[i]@L>.80 else 1.0 if nr[i]@L>.45 else .62); g=mk[a,b,2]; c=np.clip(c*(1-g)+np.array([1,.95,.74])*g,0,1); dr.polygon([(Q/2+p[0]*k,Q*.985-(p[2]-z0)*k) for p in T[i]],fill=tuple(int(q*255) for q in c)+(255,),outline=tuple(int(q*255) for q in c)+(255,))
b=s.getchannel("A").getbbox(); s=s.crop(b); print(b)
def icon(n):
    q=1024; im=Image.new("RGBA",(q,q),(0,0,0,0)); d=ImageDraw.Draw(im); c=150; pts=[(c,0),(q,0),(q,q-c),(q-c,q),(0,q),(0,c)]; d.polygon(pts,fill=(122,24,22,255))
    h=880 if n>32 else 960; w=int(s.width*h/s.height); g=s.resize((w,h),Image.LANCZOS); a=Image.new("L",(q,q),0); a.paste(g.getchannel("A"),((q-w)//2,(q-h)//2)); ink=a.filter(ImageFilter.MaxFilter(2*(9 if n>32 else 21)+1)); im.paste((18,12,16,255),(0,0),ink); im.alpha_composite(g,((q-w)//2,(q-h)//2)); return im.resize((n,n),Image.LANCZOS)
L=[icon(n) for n in (256,128,64,48,32,24,16)]; L[0].save("C:/BattleOfGods/Build/Windows/Application.ico",sizes=[(i.width,i.width) for i in L],append_images=L[1:]); icon(1024).save("C:/BattleOfGods/Art/ui/app_icon.png")
sh=Image.new("RGB",(600,260),(60,60,64)); x=0
for i in L[:5]: sh.paste(i,(x,0),i); x+=i.width+8
sh.save("C:/BattleOfGods/Saved/_m.jpg",quality=92)
