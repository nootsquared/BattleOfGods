"""Golden dash: gone in a rush of air, spinning as it flies (0.28 s), set down softly, with a choir and struck light inside it. -> Art/ui/S_Dash_*.wav"""
import numpy as np,soundfile as sf
src=open("C:/BattleOfGods/Art/scripts/snd_shield.py").read(); exec(src[src.index("import numpy"):src.index("ar,r=sf.read")])
SH=D; D="C:/BattleOfGods/Art/sound_src/dash/"
def peak(x): e=np.convolve(x*x,np.ones(960)/960,"same"); return e.argmax()/R
def around(x,a,b): p=peak(x); return x[max(0,int((p-a)*R)):int((p+b)*R)]
def shape(x,pts): t=np.arange(len(x))/R; return x*np.interp(t,[p[0] for p in pts],[p[1] for p in pts])
def bend(x,a,b):  # pitch glides from a to b semitones: rushing up, then away
    n=len(x); r=2**(np.linspace(a,b,n)/12); p=np.cumsum(r); p=p[p<n-1]; return np.interp(p,np.arange(n),x)
def dash(k):
    rg=np.random.default_rng(90+k); m=np.zeros((int(1.25*R))); s=rg.uniform(-.9,.9); H=.285
    x=F(L("743004",semi=3+s),45,900); x=around(x,.12,.34); put(m,shape(x,[(0,0),(.05,.8),(.12,1),(.28,.5),(.46,0)]),0,-3)             # weight of the air he pushes
    x=bend(F(L("178886",semi=-2+s),220,7000),-2,5); x=around(x,.16,.30); put(m,shape(x,[(0,0),(.04,.7),(.16,1),(.30,.35),(.46,0)]),0,-6)     # the rush
    x=F(L("877983",semi=-1+s),300,8000); x=around(x,.20,.40); t=np.arange(len(x))/R; ph=2*np.pi*np.cumsum(np.interp(t,[0,.28,.6],[9,17,8]))/R; x=x*(.45+.55*np.sin(ph+k)**2); put(m,shape(x,[(0,0),(.05,1),(.30,.9),(.6,0)]),0,-7)   # the spin
    x=L("444491",.0,1.0,semi=[0,2,-1][k]); x=F(x,240,4200); put(m,shape(x,[(0,0),(.07,.8),(.28,1),(.55,.35),(1.0,0)]),.015,-11)      # voices
    x=F(L("880764",1.2,2.4,semi=[0,2,-1][k]),500,6000); put(m,shape(x,[(0,0),(.20,.8),(.35,1),(1.0,0)]),.02,-17)
    x=F(L("879797",semi=-5+[0,2,-1][k]),700,7500); x=x[int(np.argmax(abs(x)>.2)):]; put(m,env(x[:int(.85*R)],.004,.26),H-.01,-15)       # struck light where he lands
    x=sf.read(SH+"164265.mp3")[0]; x=x.mean(1) if x.ndim>1 else x; x=S.resample(x,int(len(x)*2**(10/12))); x=F(x/abs(x).max(),38,260); put(m,env(x,.002,.12),H,-6)
    x=F(L("562196",semi=-7+s),1500,8000); put(m,env(x[:int(.7*R)],.03,.16),H+.03,-24)
    m=F(m,36); eq=F(F(m,2600),5600); m=m-.35*eq; m=np.tanh(m*1.2)/1.2; m*=np.clip((len(m)/R-np.arange(len(m))/R)/.25,0,1)**1.5; return m/abs(m).max()*.82
out=[np.zeros(int(.2*R))]; import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as p; f,a=p.subplots(1,3,figsize=(15,4))
for k in range(3):
    x=dash(k); sf.write(f"{O}S_Dash_{k+1}.wav",x.astype(np.float32),R,subtype="PCM_16"); out+=[x,np.zeros(int(.35*R))]; e=np.sqrt(np.convolve(x*x,np.ones(480)/480,"same")); f0,Pw=S.welch(x,R,nperseg=8192); b=lambda u,v:10*np.log10(Pw[(f0>=u)&(f0<v)].sum()/Pw.sum())
    print("dash",k+1,"%.2fs loudest %.3f"%(len(x)/R,e.argmax()/R),"level each 50ms","".join("0123456789"[int(e[int(i*.05*R)]/e.max()*9)] for i in range(int(len(x)/R/.05))),"rms %.3f"%np.sqrt((x*x).mean()),"low<200 %.0f mid %.0f harsh2-6k %.0f air %.0f dB"%(b(20,200),b(200,2000),b(2000,6000),b(6000,20000)))
    a[k].specgram(x,1024,R,noverlap=960,vmin=-150,vmax=-50); a[k].set_ylim(0,9000)
sf.write("C:/BattleOfGods/Art/previews/dash_sounds.wav",np.concatenate(out).astype(np.float32),R,subtype="PCM_16"); p.tight_layout(); p.savefig("C:/BattleOfGods/Saved/_snd.png",dpi=60)
d,_=sf.read(O+"S_Shield_Up_1.wav"); print("shield up rms %.3f for comparison"%np.sqrt((d*d).mean()))
