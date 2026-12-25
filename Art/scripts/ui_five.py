"""Bottom of the screen, look number 5: cast symbols from game-icons.net (CC BY 3.0, see CREDITS.md), block ring, cut-corner plates. -> Art/ui"""
import subprocess,numpy as np,cv2
from PIL import Image
O="C:/BattleOfGods/Art/ui/"; M="C:/BattleOfGods/Art/mock/"
N=dict(flame="lorc_small-fire",snap="lorc_spiky-explosion",quake="lorc_earth-crack",godfist="lorc_fist",ice="lorc_crystal-growth",tether="delapouite_lasso",chain="lorc_lightning-trio",volley="delapouite_stone-pile",heaven="lorc_spears",judgment="lorc_sunbeams",seeker="lorc_heavy-rain",comet="lorc_burning-meteor",smoke="lorc_cloud-ring",swap="lorc_body-swapping",sanctuary="lorc_aura",oracle="lorc_bolt-eye",bow="lorc_high-shot")
open(M+"_sheet.html","w").write('<body style="margin:0;background:#000;width:2560px;font-size:0">'+"".join(f'<img src="../icons_try/{f}.svg" width=512 height=512>' for f in N.values()))
subprocess.run(["C:/Program Files/Google/Chrome/Application/chrome.exe","--headless=new","--disable-gpu","--hide-scrollbars","--allow-file-access-from-files","--user-data-dir=C:/BattleOfGods/Saved/chrome_mock","--window-size=2560,2048",f"--screenshot={M}_sheet.png",f"file:///{M}_sheet.html"],capture_output=True,timeout=60)
s=np.array(Image.open(M+"_sheet.png").convert("L"))
def save(n,a): a=a.astype(np.uint8); w=np.full_like(a,255); cv2.imwrite(O+n+".png",np.dstack([w,w,w,a]))
for i,k in enumerate(N): save("i_"+k,cv2.resize(s[i//5*512:i//5*512+512,i%5*512:i%5*512+512],(256,256),interpolation=cv2.INTER_AREA))
Z=2048; y,x=np.mgrid[0:Z,0:Z]+.5; x-=Z/2; y-=Z/2; r=np.hypot(x,y)/(Z/2); a=np.degrees(np.arctan2(x,-y))%36
down=lambda m,z:cv2.resize(m.astype(np.float32)*255,(z,z),interpolation=cv2.INTER_AREA)
save("f_blk",down((r>.786)&(r<.929)&(a>1.5)&(a<34.5),512)); save("f_core",down(r<.732,512)); save("f_dot",down(r<.96,64)); save("f_doto",down((r<.96)&(r>.55),64))
u=x+Z/2; v=y+Z/2; k=Z*12/62
def cut(e): return (u>e)&(v>e)&(u<Z-e)&(v<Z-e)&(u+v>k+e*1.414)&((Z-u)+(Z-v)>k+e*1.414)
save("f_plate",down(cut(8),256)); save("f_platel",down(cut(8)&~cut(8+Z*1.4/62),256)); print("five ok",len(N))
