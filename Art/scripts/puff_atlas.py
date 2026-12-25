"""two puffs, 64 frames each, packed: R light x alpha, G alpha (first puff); B, A the second"""
from PIL import Image; import numpy as np
O="C:/BattleOfGods/Art/smoke/"; y,x=np.mgrid[0:256,0:256]; r=np.hypot(x-127.5,y-127.5)/127.5; e=np.clip((.99-r)/.22,0,1); e=e*e*(3-2*e); out=np.zeros((2048,2048,4))
for q in(0,1):
    for f in range(64):
        a=np.asarray(Image.open(f"{O}q{q+1}/f/{f:03d}.png")).astype(float)/255; al=a[...,3]*e; yy,xx=divmod(f,8); s=np.s_[yy*256:yy*256+256,xx*256:xx*256+256]; out[s][...,q*2]=a[...,:3].mean(-1)*al; out[s][...,q*2+1]=al
print("light",[(out[...,i].sum()/out[...,i+1].sum()).round(3) for i in(0,2)],"peak",out.max((0,1)).round(2))
Image.fromarray((out*255).round().astype('uint8')).save(O+"T_Puff.png")
s=Image.new("RGB",(8*200,400),(62,54,66))
for q in(0,1):
    for j in range(8):
        i=Image.open(f"{O}q{q+1}/f/{j*9:03d}.png").resize((200,200)); s.paste(i,(j*200,q*200),i)
s.save("C:/BattleOfGods/Art/previews/_s.png")
