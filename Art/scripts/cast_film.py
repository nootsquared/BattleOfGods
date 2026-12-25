"""Cut the filmed casts into one video, with the sounds the game asked for laid exactly where it asked for them, and a room round them."""
import re,subprocess,glob,sys,os,numpy as np,cv2,imageio_ffmpeg,soundfile as sf,scipy.signal as S
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageFont
D="C:/BattleOfGods/Saved/"; F="C:/BattleOfGods/Content/UI/Fonts/BarlowCondensed-SemiBold.ttf"; f1=ImageFont.truetype(F,46); f2=ImageFont.truetype(F,25); R=48000
C_={"c00":("Flame","Damage"),"c07":("Stone Volley","Damage"),"c06":("Chain Arc","Damage"),"c10":("Seeker Motes","Damage"),"c08":("Heaven's Eye","Damage"),"c09":("Judgment","Damage"),"c11":("Comet","Damage"),"c31":("Blade Dance","Damage"),"c32":("Sunlash","Damage"),"c33":("Spear Recall","Damage"),"c34":("Thunder Step","Damage"),"c35":("Chariot","Damage"),"c36":("Sand Serpent","Damage"),"c37":("Great Wave","Damage"),"c38":("Sun Brand","Damage"),"c39":("Stone Hands","Damage"),"c40":("Dying Star","Damage"),"c41":("Statue's Blade","Damage"),"c99":("Basic attack","Four blows, the last calls lightning"),"k99":("Basic attack","From the other side"),"c17":("Mend","Heal"),"c18":("Healing Light","Heal"),"c19":("Renew","Heal"),"c20":("Health Steal","Heal"),"c21":("Rising Wall","Shield"),"c22":("Bronze Skin","Shield"),"c23":("Mirror","Shield"),"c14":("Sanctuary","Shield"),"c24":("Footprints","Recon"),"c25":("Sky Eye","Recon"),"c26":("War Cry","Recon"),"c27":("Borrowed Eyes","Recon"),"c12":("Ash Breath","Control"),"c28":("Hold Fast","Control"),"c29":("Gravity Flip","Control"),"c30":("Held Breath","Control"),"c05":("Golden Tether","Control"),"c04":("Ice Burst","Control"),"c01":("Snap","Now 15 metres wide"),"c02":("Quake",""),"c03":("Godfist","Damage"),"k00":("On fire","New look"),"x1200":("Fire into ash",""),"x1201":("Snap against ash",""),"x2101":("Snap against a wall",""),"x1406":("Lightning against Sanctuary",""),"x2904":("Upside down",""),"duel4":("Two against two","The opponents play each other"),"duel3":("One against one","The opponents play each other"),"c16":("Divine Arrow","Ultimate")}
N=[(k,)+v for k,v in C_.items()]
W=[n for n in N if len(sys.argv)<3 or n[0] in sys.argv[2:]]; out=sys.argv[1]; tmp=D+"_film_v.mp4"
def lab(im,a,b):
    p=Image.fromarray(im[:,:,::-1]); d=ImageDraw.Draw(p); d.text((36,34),a,font=f1,fill=(255,250,240),stroke_width=4,stroke_fill=(16,12,18)); d.text((38,86),b,font=f2,fill=(255,250,240),stroke_width=3,stroke_fill=(16,12,18)); return np.array(p)[:,:,::-1]
w=subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(),"-y","-loglevel","error","-f","rawvideo","-pix_fmt","bgr24","-s","1280x720","-r","60","-i","-","-c:v","libx264","-preset","medium","-b:v",sys.argv[1].endswith(".mp4") and os.environ.get("BR","2300k"),"-maxrate","6M","-bufsize","9M","-pix_fmt","yuv420p",tmp],stdin=subprocess.PIPE)
ev=[]; pos=0; P=ThreadPoolExecutor(8)
for n,a,b in W:
    fs=sorted(glob.glob(D+f"Hero/{n}_*.png"),key=lambda f:int(f[:-4].split("_")[-1])); idx={int(f[:-4].split("_")[-1]):f for f in fs}; last=max(idx); i0=14; L=open(D+f"Logs/hero_{n}.log",encoding="utf8",errors="ignore").read(); t0=float(re.search(r"HERO film from ([\d.]+)",L)[1]); miss=0; keep=None
    for g in range(i0,last+1,48):
        r=range(g,min(g+48,last+1)); ims=list(P.map(lambda i: lab(cv2.imread(idx[i]),a,b) if i in idx else None,r))
        for x in ims:
            if x is None: miss+=1; x=keep
            if x is not None: keep=x; w.stdin.write(x.tobytes())
    for m in re.finditer(r"HERO heard (\S+) ([\d.]+) vol ([\d.]+) pitch ([\d.]+) far (\d+) wait ([\d.]+)",L): t=float(m[2])-t0-i0/60+float(m[6]); ev.append((pos+t,m[1],float(m[3]),float(m[4]),float(m[5]),pos+(last+1-i0)/60))
    print(n,"frames",last+1-i0,"missing",miss,"sounds",len(re.findall("HERO heard",L)),"from",round(pos,2)); pos+=(last+1-i0)/60
w.stdin.close(); w.wait()
m=np.zeros((int((pos+2)*R),2),np.float32); rg=np.random.default_rng(3); C={}
for t,n,v,p,far,end in ev:
    n={"S_Down":"S_Down_1","S_QuakeToss":"S_QuakeToss_1"}.get(n,n)
    if n=="S_ArrowHold": end=min([end]+[e[0]+.05 for e in ev if e[1]=="S_ArrowLoose" and e[0]>t])      # it stops when he lets go
    if n not in C: q=[f for f in(f"C:/BattleOfGods/Art/casts_snd/{n}.wav",f"C:/BattleOfGods/Art/sound/{n}.wav") if os.path.exists(f)][0]; x,r_=sf.read(q,dtype="float32"); x=x.mean(1) if x.ndim>1 else x; C[n]=S.resample_poly(x,R,r_) if r_!=R else x
    x=C[n]; x=S.resample(x,int(len(x)/p)) if abs(p-1)>.004 else x; g=v*np.clip(1-(far-700)/9500,0,1)**2.2 if far>700 else v; i=int(t*R); k=int((end-t)*R)
    if k<=0 or i+len(x)<=0: continue
    x=x.copy(); 
    if i<0: x=x[-i:]; i=0; 
    if len(x)>k: x=x[:k]; q=min(len(x),2400); x[-q:]*=np.linspace(1,0,q)
    m[i:i+len(x),0]+=x*g; m[i:i+len(x),1]+=x*g
n=int(1.9*R); e=np.exp(-np.arange(n)/R/.42)[:,None]; ir=rg.normal(size=(n,2))*e; ir=S.sosfilt(S.butter(2,[180,3800],"bp",fs=R,output="sos"),ir,axis=0); ir[:int(.018*R)]=0; ir/=np.sqrt((ir**2).sum(0)); wet=np.stack([S.fftconvolve(m[:,c],ir[:,c])[:len(m)] for c in(0,1)],1); m=m+.20*wet
amb=[f for f in glob.glob("C:/BattleOfGods/Art/sound/*Crowd_Wide*.wav")+glob.glob("C:/BattleOfGods/Art/**/S_Crowd_Wide*.wav",recursive=True)]
if amb:
    x,r=sf.read(amb[0],dtype="float32"); x=x if x.ndim>1 else np.stack([x,x],1); x=S.resample_poly(x,R,r,axis=0) if r!=R else x; x=np.tile(x,(len(m)//len(x)+1,1))[:len(m)]; m+=x*(.022/np.sqrt((x*x).mean()))
m=m[:int(pos*R)]; m=np.tanh(m*1.1)/1.1; m*=.95/max(.95,abs(m).max()); sf.write(D+"_film_a.wav",m,R); print("ambience",amb[:1],"peak",abs(m).max(),"rms",np.sqrt((m*m).mean()))
subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),"-y","-loglevel","error","-i",tmp,"-i",D+"_film_a.wav","-c:v","copy","-c:a","aac","-b:a","160k","-movflags","+faststart",out],check=True); print(out,round(os.path.getsize(out)/1e6,1),"MB",round(pos,1),"s")
