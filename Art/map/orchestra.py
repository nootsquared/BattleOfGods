"""A recorded orchestra (VSCO 2 CE and VCSL, both CC0) played from a score. note() picks the nearest recorded note, sets it in its chair, and holds it as long as asked."""
from sound_lib import *; import json,re,functools
DO=SRC+"map/dl/orch/"; IDX=json.load(open(DO+"index.json")); rg=np.random.default_rng(11)
KEYS={"hn":"F_Horn~sus","hs":"F_Horn~stac","tp":"Trumpet~sus","ts":"Trumpet~stac","tb":"Tenor_Trombone~sus","bs":"Tenor_Trombone~stac","tu":"Tuba~sus","us":"Tuba~stac","vc":"Cello_Section~susvib","vt":"Cello_Section~trem","vn":"Violin_Section~susVib","nt":"Violin_Section~Trem","va":"Viola_Section","cb":"Contrabass","ch":"Tubular_Bells"}
BANK={k:[i for i in IDX if v in i["f"] and "n0" in i] for k,v in KEYS.items()}
SEAT=dict(hn=-.35,hs=-.35,tp=.25,ts=.25,tb=.4,bs=.4,tu=.15,us=.15,vc=.35,vt=.35,vn=-.5,nt=-.5,va=.1,cb=.3,ch=-.6)
@functools.lru_cache(400)
def wav(f):
    x,r=sf.read(DO+f,always_2d=True); g=np.gcd(r,R); x=S.resample_poly(x,R//g,r//g,axis=0) if r!=R else x; return np.repeat(x,2,1) if x.shape[1]==1 else x[:,:2]
def true(i): d=(i.get("n",i["n0"])-i["n0"])%12; d=d-12 if d>6 else d; return i["n0"]+12+(d if abs(d)<.6 and "Tubular" not in i["f"] else 0)
def hold(x,n):      # long enough: its steady middle goes on
    while len(x)<n:
        a,b=int(len(x)*.35),int(len(x)*.8); j=min(R//3,(b-a)//2); w=np.sin(np.linspace(0,np.pi/2,j))[:,None]; x=np.concatenate([x[:b-j],x[b-j:b]*w[::-1]+x[a:a+j]*w,x[a+j:]])
    return x[:n]
def pan(x,p): a=(p+1)*np.pi/4; m=x.mean(1,keepdims=True); return .55*np.concatenate([m*np.cos(a),m*np.sin(a)],1)*1.41+.45*x*np.array([np.cos(a),np.sin(a)])*1.41
def note(m,ins,n,at,dur,db,men=1,shape=None,rel=.42,cut=None):
    """n: midi number(s); men: how many play it; shape: how loud it is along its length"""
    for q in (n if isinstance(n,(tuple,list)) else (n,)):
        B=sorted(BANK[ins],key=lambda i:(abs(true(i)-q)+.3*rg.random()))
        for k in range(men):
            i=B[k%min(len(B),3)] if abs(true(B[k%min(len(B),3)])-q)<4.5 else B[0]; x=wav(i["f"])[int(i["on"]*R):]; x=pitch(x,q-true(i)+(rg.uniform(-.07,.07) if men>1 else 0)); L=int((dur+rel)*R); x=hold(x,L) if ins not in("hs","ts","bs","us","ch") else x[:L]; x=x/(np.percentile(env(x.mean(1),.05),92)*2.2+1e-9)
            t=np.arange(len(x))/R; g=np.where(t<dur,1.,np.exp(-(t-dur)/(rel/4))); g*=np.interp(t/dur,np.linspace(0,1,len(shape)),shape) if shape else 1; x=x*g[:,None]; x=F(x,None,cut) if cut else x; put(m,pan(fade(x,.002,.02),np.clip(SEAT[ins]+rg.uniform(-.16,.16)*(men>1),-1,1)),at+(rg.uniform(0,.016) if k else 0),db-10*np.log10(men))
def hit(m,key,at,db,semi=0,lo=None,hi=None,pre=.004,d=None,ln=9,p=0.,nth=0,peak=False):    # an instrument that is struck: its blow falls at `at`
    f=[i for i in IDX if re.search(key,i["f"])]; i=f[nth%len(f)]; x=wav(i["f"]); c=int((i["top"] if peak else i["on"])*R); a=0 if peak else max(0,c-int(pre*R)); x=x[a:c+int(ln*R*2**(semi/12))]; c-=a; x=pitch(x,semi); c=int(c/2**(semi/12)); x=F(x,lo,hi)
    if d: t=(np.arange(len(x))-c)/R; x=x*np.exp(-np.maximum(t,0)/d)[:,None]
    x=fade(x,.0008,min(.3,len(x)/R*.2)); put(m,pan(x/(abs(x).max()+1e-9),p),at-c/R,db)
TIMP={}
def _timp():
    for i in IDX:
        if "Timpani" in i["f"]:
            x=wav(i["f"]).mean(1)[int(.15*R):int(1.6*R)]; s=abs(np.fft.rfft(x*np.hanning(len(x)),1<<18)); f=np.fft.rfftfreq(1<<18,1/R); w=(f>55)&(f<230); TIMP[i["f"]]=69+12*np.log2(f[w][s[w].argmax()]/440)
_timp()
def timp(m,n,at,db,roll=0,shape=None):
    B=sorted((abs(v-n),k) for k,v in TIMP.items() if ("Roll" in k)==bool(roll)); f=B[int(rg.integers(0,2)) if not roll and B[1][0]-B[0][0]<1.5 else 0][1]; i=next(j for j in IDX if j["f"]==f); x=pitch(wav(f)[int(i["on"]*R):],n-TIMP[f])
    if roll: x=hold(x,int(roll*R)); t=np.linspace(0,1,len(x)); x=x*np.interp(t,np.linspace(0,1,len(shape or (1,1))),shape or (1,1))[:,None]**1.5
    x=x[:int(4*R)] if not roll else x; put(m,pan(fade(x/abs(x).max(),.001,.05),-.15),at,db)
def drum(m,at,db,deep=1.):      # the great drum of the arena: skin, wood, air
    hit(m,"bassdrum_hit_ff",at,db,-2*deep,None,2600); hit(m,"EthnicLargeMallet_hit_ff",at,db-4,-7*deep,40,5200,nth=int(rg.integers(0,2)),p=rg.uniform(-.3,.3)); hit(m,"BDrumNew_hit_v7",at,db-5,-3,None,5000,nth=int(rg.integers(0,2)))
def tom(m,at,db,semi=-5,p=0.): hit(m,"EthnicLarge(Mallet_hit_(f|ff)|Sticks_hit_f)",at,db,semi+rg.uniform(-.4,.4),45,6000,nth=int(rg.integers(0,6)),p=p)
def choir(m,ns,at,dur,db,shape=(.6,1,.9,.7)):     # people: a real choir and a whole arena singing one vowel, set to the chord
    from sound_giant import sing
    fs=[440*2**((n-69)/12) for n in ns]; x=sing(dur+.6,fs,rg,(("church",1),("low",.6)),.02,.6,.5); h=sing(dur+.6,[f*2 for f in fs[-3:]],rg,(("high",1),("serb",.7)),.01,.5,.3); y=nrm(x)+.7*F(nrm(h),350,8000); t=np.linspace(0,1,len(y)); put(m,y*np.interp(t,np.linspace(0,1,len(shape)+1),list(shape)+[0]),at,db)
    a=stretch(raw(764330,1.2,6.5),1+dur/4,.3); 
    for k,n in enumerate(ns[-3:]): s=((n-53)+6)%12-6; b=pitch(a,s)[:int((dur+.5)*R)]; t=np.linspace(0,1,len(b)); put(m,F(nrm(b),200,7000)*np.interp(t,np.linspace(0,1,len(shape)+1),list(shape)+[0]),at,db-7)
def mix(m,where="hall",amt=.26,bright=2.): y=wet(m,where,amt); y=y+F(y,1800)*(10**(bright/20)-1); return y
