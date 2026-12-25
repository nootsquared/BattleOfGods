"""Shield raise and lower: real recordings layered so the lock lands with the arm (0.16 s up, 0.24 s down). -> Art/ui/S_Shield_*.wav"""
import numpy as np,soundfile as sf,scipy.signal as S
R=48000; D="C:/BattleOfGods/Art/sound_src/shield/"; O="C:/BattleOfGods/Art/ui/"
def L(n,a=0,b=99,semi=0):
    d,r=sf.read(f"{D}{n}.mp3"); d=d.mean(1) if d.ndim>1 else d; d=d[int(a*r):int(b*r)]; d=S.resample(d,int(len(d)*R/r/2**(semi/12))); return d/(abs(d).max()+1e-9)
def F(x,lo=None,hi=None,o=2):
    if lo: x=S.sosfilt(S.butter(o,lo,"hp",fs=R,output="sos"),x)
    if hi: x=S.sosfilt(S.butter(o,hi,"lp",fs=R,output="sos"),x)
    return x
def env(x,a,d): n=len(x); t=np.arange(n)/R; return x*np.clip(t/max(a,1e-4),0,1)*np.exp(-np.maximum(t-a,0)/d)*np.clip((n/R-t)/.012,0,1)
def fit(x,at):  # move so the loudest moment lands at `at`
    e=np.convolve(x*x,np.ones(480)/480,"same"); return at-e.argmax()/R
def put(m,x,t,db):
    i=int(t*R); 
    if i<0: x=x[-i:]; i=0
    x=x[:len(m)-i]; m[i:i+len(x)]+=x*10**(db/20)
ar,r=sf.read(D+"887408.mp3"); ar=ar.mean(1) if ar.ndim>1 else ar; e=np.sqrt(np.convolve(ar*ar,np.ones(2000)/2000,"same")); pk,_=S.find_peaks(e,height=e.max()*.35,distance=int(.5*r)); pk=pk/r; print("armor moves",len(pk))
def finish(m,peak):
    m=F(m,38); eq=F(F(m,2600),5200); m=m-.30*eq; m=np.tanh(m*1.15)/1.15; m*=np.clip((len(m)/R-np.arange(len(m))/R)/.06,0,1); return m/abs(m).max()*peak
def up(k):
    rg=np.random.default_rng(k); m=np.zeros(int(.80*R)); s=rg.uniform(-.8,.8); H=.160
    x=F(L(475135,semi=-2+s),70,2400); x=env(x,.09,.12); put(m,x,max(fit(x,H-.05),0),-9)
    x=F(L(417035,semi=-4+s),900,6500); i=int(np.argmax(abs(x)>.25)); x=env(x[i:i+int(.15*R)],.05,.09); put(m,x,.015,-19)
    p=pk[k*2+1]; x=F(L(887408,p-.16,p+.20,semi=-1.5+s),180,7500); put(m,env(x,.05,.16),fit(x,H-.02),-10)
    x=F(L(370203,semi=-5+s),55,4200); put(m,env(x,.001,.13),H,-3)
    x=F(L(164265,semi=-7+s),42,420); put(m,env(x,.001,.11),H,-2)
    x=F(L(789214,1.55,2.6,semi=-5+s),500,5200); put(m,env(x,.004,.20),H+.004,-24)
    x=F(L(501015,.60+.08*k,.60+.08*k+.28,semi=-2+s),160,3800); put(m,env(x,.03,.14),H+.07,-17)
    return finish(m,.86)
def down(k):
    rg=np.random.default_rng(50+k); m=np.zeros(int(.72*R)); s=rg.uniform(-.8,.8); H=.240
    x=F(L(501015,.95,1.20,semi=-3+s),150,3400); put(m,env(x,.01,.09),.0,-15)
    x=F(L(396429,.78,1.22,semi=-3+s),90,2600); put(m,env(x,.10,.14),.02,-11)
    x=F(L(475135,semi=-5+s),60,1500); x=env(x,.10,.12); put(m,x,max(fit(x,H-.09),0),-13)
    p=pk[k*2+8]; x=F(L(887408,p-.14,p+.24,semi=-3+s),160,5200); put(m,env(x,.05,.15),fit(x,H+.01),-9)
    x=F(L(164265,semi=-9+s),40,340); put(m,env(x,.002,.09),H,-6)
    x=F(L(370203,semi=-9+s),60,1700); put(m,env(x,.003,.07),H,-11)
    return finish(m,.55)
demo=[np.zeros(int(.3*R))]
for k in range(3):
    for n,f in(("Up",up),("Down",down)):
        x=f(k); sf.write(f"{O}S_Shield_{n}_{k+1}.wav",x.astype(np.float32),R,subtype="PCM_16"); demo+=[x,np.zeros(int(.35*R))]; e=np.sqrt(np.convolve(x*x,np.ones(480)/480,"same")); f0,P=S.welch(x,R,nperseg=8192); b=lambda a,c:10*np.log10(P[(f0>=a)&(f0<c)].sum()/P.sum()); t=np.where(e>e.max()*.1)[0]
        print(n,k+1,"loudest %.3fs"%(e.argmax()/R),"start %.3f end %.3f"%(t[0]/R,t[-1]/R),"rms %.3f"%np.sqrt((x*x).mean()),"low<200 %.0f mid %.0f harsh2-6k %.0f air %.0f dB"%(b(20,200),b(200,2000),b(2000,6000),b(6000,20000)))
sf.write("C:/BattleOfGods/Art/previews/shield_sounds.wav",np.concatenate(demo).astype(np.float32),R,subtype="PCM_16")
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as p; f,a=p.subplots(1,2,figsize=(14,4))
for x,n in zip(a,("Up","Down")): d,_=sf.read(f"{O}S_Shield_{n}_1.wav"); x.specgram(d,1024,R,noverlap=960,vmin=-150,vmax=-50); x.set_ylim(0,9000); x.plot(np.arange(len(d))/R,4500+4000*d,"w",lw=.5); x.set_title(n)
p.tight_layout(); p.savefig("C:/BattleOfGods/Art/mock/_snd.png",dpi=70)
