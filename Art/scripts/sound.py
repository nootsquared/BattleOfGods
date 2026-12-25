"""Arena sound from real recordings. python -I sound.py <recordings dir> <out dir> bed|roar|air|near"""
import soundfile as sf, numpy as np, sys, os
from scipy.signal import stft, istft, fftconvolve, butter, sosfilt, resample_poly
from scipy.ndimage import median_filter, uniform_filter1d
SR=48000; SRC,OUT,WHAT=sys.argv[1:4]; os.makedirs(OUT,exist_ok=True); rng=np.random.default_rng(11)
def load(n,a=0,b=None,stereo=True):
    x,sr=sf.read(f"{SRC}/{n}.mp3",dtype='float32',always_2d=True)
    if sr!=SR: g=np.gcd(sr,SR); x=resample_poly(x,SR//g,sr//g,axis=0)
    x=x[int(a*SR):int(b*SR) if b else None]; x=np.repeat(x,2,1) if x.shape[1]==1 else x[:,:2]
    return x if stereo else x.mean(1,keepdims=True)
def speed(x,r):                                   # slower and lower = larger bodies, further away
    n=int(len(x)/r); t=np.arange(n)*r; return np.stack([np.interp(t,np.arange(len(x)),x[:,c]) for c in range(x.shape[1])],1)
def dewhistle(x):                                 # pull whistles and PA tones down to the level of the voices around them
    o=[]
    for c in range(x.shape[1]):
        f,t,Z=stft(x[:,c],SR,nperseg=4096,noverlap=3072); A=abs(Z); M=median_filter(A,(31,1)); k=(f>900)[:,None]; G=np.where(k,np.minimum(1,2.2*M/(A+1e-9)),1); o.append(istft(Z*G,SR,nperseg=4096,noverlap=3072)[1][:len(x)])
    return np.stack(o,1).astype('float32')
def eq(x,lo=None,hi=None,o=2):
    if lo: x=sosfilt(butter(o,lo,'high',fs=SR,output='sos'),x,axis=0)
    if hi: x=sosfilt(butter(o,hi,'low',fs=SR,output='sos'),x,axis=0)
    return x
def arena(ch=2,sec=4.6):
    """the one room everything stands in: first bounces off the 40 m wall ring (r 120 m), then the seated tiers, then open sky"""
    n=int(sec*SR); h=np.zeros((n,ch))
    for c in range(ch):
        for d,g in [(44,.26),(98,.27),(158,.25),(236,.24),(245,.21),(310,.16),(392,.12),(480,.09)]:
            i=int((d*rng.uniform(.97,1.03))/343*SR); w=int(.012*SR); h[i:i+w,c]+=g*rng.normal(size=w)*np.hanning(w)*.35
        t=np.arange(n)/SR
        for lo,hi,T in [(None,300,3.6),(300,1500,2.9),(1500,4500,1.7),(4500,9000,.7)]:
            h[:,c]+=eq(rng.normal(size=n),lo,hi)*np.exp(-6.9*t/T)*np.clip((t-.14)/.5,0,1)*.03
    return h/np.sqrt((h**2).sum(0))
IR=arena()
def room(x,wet,tail=True):
    y=np.stack([fftconvolve(x[:,c],IR[:,c%2]) for c in range(x.shape[1])],1); y*=np.sqrt((x**2).mean()/((y[:len(x)]**2).mean()+1e-12)); d=np.zeros_like(y); d[:len(x)]=x
    y=d*np.sqrt(1-wet)+y*np.sqrt(wet); return y if tail else y[:len(x)]
def loop(x,f=4.):                                 # equal-power join, so the seam can't be heard
    k=int(f*SR); a=np.linspace(0,np.pi/2,k)[:,None]; y=x[:-k].copy(); y[:k]=x[:k]*np.sin(a)+x[-k:]*np.cos(a); return y
def even(x,amt=.6,w=3.):                          # ride the fader slowly
    e=np.sqrt(np.maximum(uniform_filter1d((x**2).mean(1).astype('f8'),int(w*SR)),0)+1e-9); return x*((e.mean()/e)**amt)[:,None]
def save(n,x,rms,peak=.89):
    x=x*(rms/np.sqrt((x**2).mean())); p=abs(x).max(); x=np.tanh(x/peak)*peak if p>peak else x
    sf.write(f"{OUT}/{n}.wav",x.astype('float32'),SR,subtype='PCM_16'); print(f"{n:16s} {len(x)/SR:5.1f}s ch{x.shape[1]} rms {np.sqrt((x**2).mean()):.3f} peak {abs(x).max():.2f} seam {abs(x[0]-x[-1]).max():.3f}")
def stack(parts,sec):
    y=np.zeros((int(sec*SR),2))
    for n,a,r,g,sw in parts:
        x=load(n,a,a+sec*r+.2); x=speed(even(dewhistle(x)),r)[:len(y)]; x=x[:,::-1] if sw else x; x/=np.sqrt((x**2).mean()); y[:len(x)]+=x*g
    deep=speed(eq(load(parts[0][0],parts[0][1],parts[0][1]+sec*.62+.3),110,520),.62)[:len(y)]; deep/=np.sqrt((deep**2).mean()); y[:len(deep)]+=deep*.55   # the same voices an octave of distance away: the weight of a far bank of people
    return y+1.1*eq(y,None,380)
if WHAT.startswith("bed"):
    i=int(WHAT[3:]); A='829454'
    P=[[(A,8,.94,1,0),(A,62,.88,.8,1),(A,100,1.02,.6,0)],[(A,30,.92,1,1),(A,84,.97,.8,0),(A,12,.86,.7,1)],[(A,50,.9,1,0),(A,14,1.0,.7,1),(A,92,.87,.8,0)],[(A,70,.95,1,1),(A,40,.86,.8,0),(A,20,1.03,.6,1)],[(A,90,.93,1,0),(A,24,.89,.8,1),(A,66,1.0,.6,0)]][i]
    x=eq(stack(P,42),70,9000 if i==0 else 7000); x=loop(room(x,.45,False)[int(2*SR):]); save(f"S_Crowd_{'Wide' if i==0 else i}",x if i==0 else x.mean(1,keepdims=True),.085 if i==0 else .09)
if WHAT=="roar":
    B,A='829456','829454'
    V=[[(B,0,.93,1,0),(B,40,.88,.8,1),(A,252,.95,.7,0)],[(B,25,.9,1,1),(B,2,.97,.8,0),(A,290,.9,.6,1)],[(B,42,.95,1,0),(B,26,.87,.9,1),(A,216,.92,.5,0)],[(B,110,.92,1,0),(B,3,.86,.9,1),(B,44,1.0,.6,0)],[(B,128,.95,.9,1),(B,41,.9,1,0),(B,8,.86,.8,1)]]
    for i,p in enumerate(V):
        D=[9,8,10,7,9][i]; x=eq(stack(p,D),75,10500); t=np.arange(len(x))/SR; up=[.9,1.6,.6,1.2,2.1][i]; e=np.sin(np.clip(t/up,0,1)*np.pi/2)**1.6*np.clip((D-t)/(D*.55),0,1)**1.4; x=room(x*e[:,None],.5); x*=np.clip((len(x)-np.arange(len(x)))/(.6*SR),0,1)[:,None]; save(f"S_Roar_{i+1}",x,.19,.95)
if WHAT=="air":
    for n,o,a,b,lo,hi,wet,r in [('759918','S_Wind',5,65,45,6000,.15,.05),('451958','S_Flags',2,34,110,8000,.12,.07)]:
        x=load(n,a,b); print(n,len(x)/SR); x=even(x,.35); save(o,loop(room(eq(x,lo,hi),wet,False),3) if o=='S_Wind' else loop(room(eq(x,lo,hi),wet,False),3).mean(1,keepdims=True),r)

def cut(x,a,d,fi=.004,fo=.12):
    y=x[int(a*SR):int((a+d)*SR)].copy(); n=len(y); t=np.arange(n)/SR; return y*(np.clip(t/fi,0,1)*np.clip((d-t)/fo,0,1))[:,None]
if WHAT=="near":
    x=eq(load('560950',stereo=False),70,9500)
    for i,a in enumerate((4.68,5.28,6.57,7.19,7.83,8.49,9.17,9.81,10.44,11.07)): y=cut(x,a-.05,.52); save(f"S_Step_{i+1}",speed(y,rng.uniform(.9,.98)),.05,.6)
    x=load('249809',stereo=False); n=int(24*SR); y=np.zeros((n,1))                                    # one torch, many moments of it, overlapped: a big bowl of fire
    for k in range(95):
        g=speed(cut(x,rng.uniform(.2,2.6),1.3,.35,.5),rng.uniform(.62,.95)); g/=np.sqrt((g**2).mean())+1e-6; p=rng.integers(0,n-len(g)); y[p:p+len(g)]+=g*rng.uniform(.4,1)
    save("S_Fire",loop(eq(y,60,8500)[SR:-SR],2),.08)
    x=eq(load('734608',stereo=False),110,7000)
    for i,(a,d) in enumerate([(0,2.4),(6.0,2.8),(9.9,1.9),(14.9,2.0)]): save(f"S_Chain_{i+1}",room(speed(cut(x,a,d,.01,.6),.8),.55),.05,.6)
    x=eq(load('832476',stereo=False),500,8000)
    for i,(a,d) in enumerate([(0,3.0),(3.0,3.6),(11.9,3.6)]): save(f"S_Eagle_{i+1}",room(cut(x,a,d,.05,.5),.6),.04,.5)
