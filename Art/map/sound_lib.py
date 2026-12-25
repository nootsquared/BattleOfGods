"""Tools for Barrow's sounds: real CC0 recordings cut, bent, laid over each other and set into real-sounding rooms. Nothing here runs on import except building the rooms.
raw(id) finds a recording in Art/map/dl/sound/<id>/ or Art/sound_src/*/ ; every m is a float array at 48 kHz; times in seconds, levels in dB."""
import numpy as np,soundfile as sf,scipy.signal as S,functools,os,glob
R=48000; SRC="C:/BattleOfGods/Art/"; OUT=SRC+"map/snd/"
def new(T,ch=1): return np.zeros(int(T*R)) if ch==1 else np.zeros((int(T*R),ch))
@functools.lru_cache(48)
def _load(i):
    for p in [SRC+f"map/dl/sound/{i}/{i}.mp3"]+[SRC+f"sound_src/{d}/{i}.mp3" for d in("wrath","war","cast","shield","dash")]:
        if os.path.exists(p):
            x,r=sf.read(p,always_2d=True); g=np.gcd(r,R); x=S.resample_poly(x,R//g,r//g,axis=0) if r!=R else x; return F(x,None,7200,10) if i=='663921' else x      # that recorder whistles above 9 kHz
    raise SystemExit("no recording "+str(i))
def raw(i,a=0,b=None,ch=1):
    x=_load(str(i)); x=x[int(a*R):int(b*R) if b else None]
    if ch==1: return x.mean(1) if x.shape[1]>1 and (x[:,0]*x[:,-1]).sum()>=0 else x[:,0].copy()
    return np.repeat(x,2,1) if x.shape[1]==1 else x[:,:2].copy()
def F(x,lo=None,hi=None,o=2):
    if lo: x=S.sosfilt(S.butter(o,lo,"hp",fs=R,output="sos"),x,axis=0)
    if hi: x=S.sosfilt(S.butter(o,hi,"lp",fs=R,output="sos"),x,axis=0)
    return x
def bell(x,f,db,q=1.):      # lift or cut round one pitch
    A=10**(db/40); w=2*np.pi*f/R; a=np.sin(w)/2/q; c=np.cos(w); return S.lfilter(np.array([1+a*A,-2*c,1-a*A])/(1+a/A),[1,-2*c/(1+a/A),(1-a/A)/(1+a/A)],x,axis=0)
def nrm(x): return x/(abs(x).max()+1e-9)
def mavg(x,k): c=np.concatenate([[0.],np.cumsum(x)]); i=np.arange(len(x)); return (c[np.minimum(i+(k+1)//2,len(x))]-c[np.maximum(i-k//2,0)])/k
def env(x,w=.01): return np.sqrt(np.maximum(mavg(x*x,int(w*R)),0))
def pk(x): return int(env(x).argmax())
def fade(x,a=.005,z=.02):
    n=len(x); t=np.arange(n)/R; g=np.sin(np.pi/2*np.clip(t/a,0,1))*np.sin(np.pi/2*np.clip((n/R-t)/z,0,1)); return x*(g if x.ndim==1 else g[:,None])
def pitch(x,semi): return S.resample(x,max(8,int(len(x)/2**(semi/12))),axis=0) if semi else x
def dn(x,amt=1.,q=12,fl=.06):   # take the hiss of the recorder out: what is always there, in each band, goes
    f,t,Z=S.stft(x,R,nperseg=2048,noverlap=1536,axis=0)
    A=abs(Z); N=np.percentile(A,q,axis=-1,keepdims=True)*1.9*amt; G=np.clip(1-(N/(A+1e-12))**2,fl,1); k=np.ones(5)/5; G=np.apply_along_axis(lambda g:np.convolve(np.pad(g,2,"edge"),k,"valid"),0,G) if x.ndim==1 else G
    return S.istft(Z*G,R,nperseg=2048,noverlap=1536,freq_axis=0)[1][:len(x)] if x.ndim==1 else x
def put(m,x,t,db):
    i=int(round(t*R)); x=x[-i:] if i<0 else x; i=max(i,0); x=x[:max(0,len(m)-i)]; g=10**(db/20)
    if m.ndim==2 and x.ndim==1: x=x[:,None]
    m[i:i+len(x)]+=x*g
def glideit(x,g,c=0):       # bend the pitch over its length, keeping sample c in place
    n=len(x); r=2**(np.interp(np.linspace(0,1,n),np.linspace(0,1,len(g)),g)/12); p=np.cumsum(r); p=p-p[min(c,n-1)]+c; return np.where((p>=0)&(p<n-1),np.interp(p,np.arange(n),x),0)
def lay(m,i,at,db,pre=.02,post=1.,semi=0,lo=None,hi=None,d=None,glide=None,frm=0,to=None,clean=0,n=0):
    """the loudest moment of a recording (or array) lands at `at`; pre seconds swell into it, post seconds follow, dying with time constant d"""
    x=i if isinstance(i,np.ndarray) else raw(i,frm,to); x=dn(x,clean) if clean else x; k=2**(semi/12); c=pk(x); a=max(0,int(c-pre*R*k)); x=x[a:int(c+post*R*k)]; c=int((c-a)/k); x=pitch(x,semi)
    if glide: x=glideit(x,glide,c)
    x=F(x,lo,hi); n=len(x); t=(np.arange(n)-c)/R; g=np.where(t<0,np.clip(1+t/max(pre,1e-3),0,1)**1.6,1.); g=g*np.exp(-np.maximum(t,0)/d) if d else g; g*=np.clip((n-np.arange(n))/R/min(.05,post/3),0,1); put(m,nrm(x*g),at-c/R,db)
def rev(m,i,at,db,ln=.6,semi=0,lo=None,hi=None,frm=0,to=None,pw=1.5):    # a recording drawn backwards into the moment
    x=raw(i,frm,to); c=pk(x); x=pitch(x[c:c+int(ln*R*2**(semi/12))],semi)[::-1]; x=F(x,lo,hi)*np.linspace(0,1,len(x))**pw; put(m,nrm(x),at-len(x)/R,db)
def bed(m,i,at,T,db,semi=0,lo=None,hi=None,frm=0,a=.1,z=.3,glide=None,shape=None,clean=0):    # a stretch held for T seconds, its length joined to itself if it is too short
    x=raw(i,frm) if not isinstance(i,np.ndarray) else i; x=dn(x,clean) if clean else x; k=2**(semi/12); n=int(T*R); need=int(n*k*(2**(max(glide)/12) if glide else 1))+R//5
    while len(x)<need: j=min(len(x)//3,R//2); w=np.sin(np.linspace(0,np.pi/2,j)); y=x.copy(); x=np.concatenate([x[:-j],x[-j:]*w[::-1]+y[:j]*w,y[j:]])
    g=k*2**(np.interp(np.linspace(0,1,n),np.linspace(0,1,len(glide)),glide)/12) if glide else np.full(n,k); x=np.interp(np.cumsum(g),np.arange(len(x)),x); x=F(x,lo,hi); t=np.arange(n)/R
    e=np.sin(np.pi/2*np.clip(t/a,0,1))**2*np.sin(np.pi/2*np.clip((T-t)/z,0,1))**2
    if shape is not None: e=e*np.interp(t/T,np.linspace(0,1,len(shape)),shape)
    put(m,x/(np.percentile(abs(x),99.7)+1e-9)*e,at,db)
def sub(m,at,db,f0=95,f1=38,d=.22,a=.003):   # a drop of pressure, felt more than heard
    n=int(d*5*R); t=np.arange(n)/R; f=f1+(f0-f1)*np.exp(-t/.05); put(m,np.sin(2*np.pi*np.cumsum(f)/R)*np.clip(t/a,0,1)*np.exp(-t/d),at,db)
def modes(x,fs,T,amps=None,mix=1.,rng=None):   # what a body does when this recording strikes or rubs it: each of its own pitches rings T seconds (stone, bone, bronze, wood)
    rng=rng or np.random.default_rng(3); L=int(max(np.atleast_1d(T))*2.2*R); t=np.arange(L)/R; T=np.broadcast_to(T,len(fs)); amps=np.ones(len(fs)) if amps is None else amps
    h=sum(a*np.sin(2*np.pi*f*t+rng.uniform(0,6))*np.exp(-6.9*t/q) for f,q,a in zip(fs,T,amps)); h*=np.clip(t/.0006,0,1); y=S.fftconvolve(x,h); y=nrm(y)*mix; y[:len(x)]+=nrm(x)*(1-mix); return y
def stretch(x,k,w=.25,rng=None):     # hold a recording k times as long without changing its pitch: only its own colour stays
    rng=rng or np.random.default_rng(9); n=int(w*R)//2*2; W=np.hanning(n); o=np.zeros(int(len(x)*k)+n); h=n//4
    for j in range(0,len(o)-n,h):
        i=int(j/k); s=x[i:i+n]
        if len(s)<n: break
        A=np.fft.rfft(s*W); o[j:j+n]+=np.fft.irfft(abs(A)*np.exp(1j*rng.uniform(0,6.283,len(A))))*W
    return o[:int(len(x)*k)]
def _ir(T,lo,hi,seed,refl=(),pre=.01,ch=1,rise=.02,air=.3):
    g=np.random.default_rng(seed); n=int(T*1.3*R); t=np.arange(n)/R; o=[]
    for c in range(ch):
        w=g.standard_normal(n); h=.8*F(w,lo,hi)*np.exp(-6.9*t/T)+air*F(w,hi,min(hi*3.5,18000))*np.exp(-6.9*t/(T*.4)); h*=np.clip((t-pre)/rise,0,1)
        for a,b in refl: j=int(a*g.uniform(.97,1.03)*R); h[j:j+120]+=b*np.hanning(120)*g.choice([-1,1])*abs(h).max()*3
        o.append(h/np.sqrt((h*h).sum()))
    return o[0] if ch==1 else np.stack(o,1)
@functools.lru_cache(None)
def room(n,ch=1): return {"vault":lambda:_ir(2.6,120,2600,1,((.017,1),(.031,.8),(.052,.6)),.008,ch),"hall":lambda:_ir(4.5,60,1700,2,((.06,1),(.11,.7),(.19,.5)),.03,ch,.08),"open":lambda:_ir(2.4,90,1500,5,((.071,1.6),(.118,1.2),(.187,1),(.274,.7)),.028,ch,.05,.2),"bone":lambda:_ir(.7,150,2400,7,((.009,1),(.016,.8)),.003,ch,.004),"yard":lambda:_ir(.9,130,3000,8,((.021,1.2),(.044,.9),(.083,.6)),.01,ch,.02)}[n]()
def wet(x,where,amt,tail=True):
    h=room(where,1 if x.ndim==1 else 2); y=S.fftconvolve(x,h,axes=0); q=np.sqrt((x**2).mean()/((y[:len(x)]**2).mean()+1e-12)); y*=q*amt; y[:len(x)]+=x*(1-amt*.5); return y if tail else y[:len(x)]
# -------- how loud something is to an ear (BS.1770 weighting)
def K(x): x=S.lfilter([1.53512485958697,-2.69169618940638,1.19839281085285],[1,-1.69065929318241,.73248077421585],x,axis=0); return S.lfilter([1,-2,1],[1,-1.99004745483398,.99007225036621],x,axis=0)
def lufs(x,loop=False):
    y=K(np.concatenate([x,np.zeros((int(.4*R),)+x.shape[1:])]) if not loop else x)**2; y=y.sum(1) if y.ndim>1 else y
    if loop: return -.691+10*np.log10(y.mean()+1e-12)
    w=int(.4*R); c=np.concatenate([[0],np.cumsum(y)]); return -.691+10*np.log10((c[w:]-c[:-w]).max()/w+1e-12)
def join(x,f=2.):     # the end flows into the beginning at even power
    k=int(f*R); a=np.linspace(0,np.pi/2,k); a=a if x.ndim==1 else a[:,None]; y=x[:-k].copy(); y[:k]=x[:k]*np.sin(a)+x[-k:]*np.cos(a); return y
def soft(x,p): return np.where(abs(x)>p*.7,np.sign(x)*(p*.7+p*.3*np.tanh((abs(x)-p*.7)/(p*.3))),x)
def save(n,x,lv,loop=False,peak=.707,lo=28,tail=None):
    """lv: loudness it should have (LUFS; the loudest 0.4 s for a shot, the whole for a loop); never above -3 dBFS"""
    if not loop: x=F(x,lo); e=(abs(x) if x.ndim==1 else abs(x).max(1)); o=np.nonzero(e>e.max()*10**(-57/20))[0]; x=x[:o[-1]+1]; x=fade(x,.0015,tail or min(.3,len(x)/R*.16))
    for _ in range(4): x=soft(x*10**((lv-lufs(x,loop))/20),peak)
    os.makedirs(OUT,exist_ok=True); sf.write(OUT+n+".wav",x.astype(np.float32),R,subtype="PCM_16"); return x
def body(x,am=.5,drive=2.5,air=0,f=130):   # push the weight until it can be heard on small speakers too: the overtones a real heavy blow has; air: dB more above 1.5 kHz
    lo=F(x,None,f); p=abs(lo).max()+1e-9; h=F(np.tanh(drive*lo/p*1.4)+.35*np.abs(lo/p),f*1.1,900); h=h-h.mean(axis=0); x=x+h/(abs(h).max()+1e-9)*p*am
    return x+F(x,1500)*(10**(air/20)-1) if air else x
BANDS=(30,60,120,250,500,1000,2000,4000,8000,16000)
BOOM=(-6,-5,-8,-10,-11,-11,-12,-17,-27); CHORD=(-9,-7,-7,-8,-8,-10,-14,-20,-32); BLOW=(-9,-4,-8,-10,-10,-11,-12,-17,-27)      # how the weight (to the ear, dB per octave) sits in the approved shield, stone volley and quake; CHORD the same for something that sings
def like(x,want,amt=.75,cap=10):   # lean the balance of a sound toward one that is known to work; never more than cap dB in any octave
    f0,P=S.welch(K(x if x.ndim==1 else x.mean(1)),R,nperseg=8192); s=P.sum(); have=np.array([10*np.log10(P[(f0>=a)&(f0<b)].sum()/s+1e-9) for a,b in zip(BANDS,BANDS[1:])]); g=np.clip((np.array(want)-have)*amt,-cap,cap); g-=np.clip(g[1:4].mean(),-3,3)
    c=[np.sqrt(a*b) for a,b in zip(BANDS,BANDS[1:])]; N=16384; f=np.fft.rfftfreq(N,1/R); G=np.interp(np.log2(np.maximum(f,20)),np.log2(c),g)/20*np.log(10)
    q=np.fft.irfft(G,N); q[1:N//2]*=2; q[N//2+1:]=0; h=np.fft.irfft(np.exp(np.fft.rfft(q)),N)[:N//2]; h*=np.clip((N//2-np.arange(N//2))/2000,0,1)       # as an analogue filter would: nothing rings before the blow
    return S.oaconvolve(x,h if x.ndim==1 else h[:,None],axes=0)[:len(x)]
