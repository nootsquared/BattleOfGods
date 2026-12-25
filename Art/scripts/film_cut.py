"""cut the filmed runs into one video"""
import subprocess,glob,sys,os,numpy as np,cv2,imageio_ffmpeg
from PIL import Image,ImageDraw,ImageFont
D="C:/BattleOfGods/Saved/Hero/"; F="C:/BattleOfGods/Content/UI/Fonts/BarlowCondensed-SemiBold.ttf"; f1=ImageFont.truetype(F,54); f2=ImageFont.truetype(F,28)
N=[("1  Easy jog","relaxed, arms and chest swing free"),("2  Spear run","fast and low, leaning in"),("3  Runner","a real recorded runner, long strides"),("4  Heavy jog","slower, full weight in each step")]
def label(im,a,b,x,y,s=1.):
    p=Image.fromarray(im[:,:,::-1]); d=ImageDraw.Draw(p); g1=ImageFont.truetype(F,int(54*s)); g2=ImageFont.truetype(F,int(28*s))
    d.text((x,y),a,font=g1,fill=(255,250,240),stroke_width=int(4*s),stroke_fill=(16,12,18))
    if b: d.text((x+2,y+int(60*s)),b,font=g2,fill=(255,250,240),stroke_width=int(3*s),stroke_fill=(16,12,18))
    return np.array(p)[:,:,::-1]
out=sys.argv[1]; w=subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(),"-y","-loglevel","error","-f","rawvideo","-pix_fmt","bgr24","-s","1280x720","-r","60","-i","-","-c:v","libx264","-preset","medium","-crf","21","-pix_fmt","yuv420p","-movflags","+faststart",out],stdin=subprocess.PIPE)
rd=lambda n,i: cv2.imread(D+"%s_%02d.png"%(n,i))
last=None
for i in range(6,214):     # all four from the side
    t=[rd("films%d"%s,i) for s in(1,2,3,4)]
    if any(x is None for x in t): continue
    t=[label(cv2.resize(x[60:660,107:1173],(640,360),interpolation=cv2.INTER_AREA),N[k][0],None,18,8,.62) for k,x in enumerate(t)]; w.stdin.write(np.vstack([np.hstack(t[:2]),np.hstack(t[2:])]).tobytes())
for s in(1,2,3,4):
    m=0
    for i in range(6,815):
        x=rd("film%d"%s,i)
        if x is None: m+=1; x=last
        last=x; w.stdin.write((label(x,*N[s-1],34,80) if 1 else x).tobytes())
    print("run",s,"missing frames",m)
w.stdin.close(); w.wait(); print(out,os.path.getsize(out)//10**6,"MB")
