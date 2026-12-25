"""What Barrow sounds like when nobody fights: four beds and the things that stand in it. All loops, joined to themselves at even power."""
from sound_lib import *; from sound_giant import stone
Z={}
def snd(n,takes,lv,loop=True):
    def d(f): Z[n]=(takes,lv,f,loop); return f
    return d
def st(i,a,T,db,m,semi=0,lo=None,hi=None,sw=0,even=.5,cap=3.,tm=0.):     # a stretch of a field recording, evened out so that nothing jumps at you; cap: how far above its usual level a moment may go
    k=2**(semi/12); x=raw(i,a,a+(T+.2)*k,2); n=int(T*R)
    if len(x)/k<n: x=np.concatenate([join(x,2.)]*int(np.ceil(n*k/(len(x)-2*R)+1)))
    x=x if not semi else np.stack([np.interp(np.arange(int(len(x)/k))*k,np.arange(len(x)),x[:,c]) for c in(0,1)],1); x=F(x[:n],lo,hi); e=np.sqrt(np.maximum(S.fftconvolve((x**2).mean(1),np.hanning(int(.25*R)*2+1),"same")/(.25*R),1e-14)); md=np.median(e); g=np.where(e>cap*md,cap*md/e,1)*(md/np.maximum(e,md*.2))**even; x=x*g[:,None]; x=x[:,::-1] if sw else x; x=x/np.sqrt((x**2).mean()); put(m,x*fade(np.ones(len(x)),.001,.001)[:,None],0,db)
def far(m,x,at,pan,db,wetness=.7,hi=5000):  # something small, far off, in its own place
    x=F(x,None,hi); a=np.pi/4*(1+pan); y=np.stack([x*np.cos(a),x*np.sin(a)],1); y=wet(np.concatenate([y,new(2,2)]),"open",wetness)[:len(y)+int(1.6*R)]; put(m,y,at,db)
def gust(n,seed,lo=.6,hi=1.35,p=9.):         # slow swelling that closes on itself
    g=np.random.default_rng(seed); t=np.arange(n)/n; T=n/R; y=sum(np.sin(2*np.pi*(j*t+g.uniform()))/max(1,abs(j-T/p))**.6 for j in range(1,int(T/3))); y=(y-y.min())/(np.ptp(y)); return lo+(hi-lo)*y
def birds(i,frm,to,lo=1500,n=6,ln=1.4): # single songs cut out of a recording
    x=F(dn(raw(i,frm,to),1.2),lo,9000); e=env(x,.05); p,_=S.find_peaks(e,height=e.max()*.2,distance=int(ln*R)); return [fade(nrm(x[max(0,c-int(ln*.45*R)):c+int(ln*.55*R)]),.12,.25) for c in p[:n]]
@snd("BedGarden",1,-36)
def _(k,g):
    T=52.; m=new(T,2); st(570759,2,T,-3,m,-3,180,5200,0,.4); st(574550 if 0 else 731819,60,T,-9,m,-2,320,3200,1,.6); st(139337,20,T,-6,m,3,60,900,0,.4); st(575645,3,T,-8,m,-3,220,5000,1,.6); m*=gust(len(m),4)[:,None]; st(522298,20,T,-21,m,-2,2000,7000,0,.6)
    B=birds(565058,0,80,n=7)+birds(615672,0,58,n=6)+birds(532192,0,48,n=5)+birds(798842,0,40,n=4)
    for j in range(17): far(m,pitch(B[g.integers(len(B))],g.uniform(-3,.5)),2.5+j*2.85+g.uniform(-1,1),g.uniform(-.9,.9),-4+g.uniform(-7,1.5),g.uniform(.45,.9),g.uniform(3500,6500))
    return join(m,4.)
@snd("BedRibs",1,-35)
def _(k,g):
    T=50.; m=new(T,2); st(454356,3,T,-2,m,-2,45,700,0,.4); st(815100,20,T,-4,m,-3,60,900,1,.4); st(130975,0,T,-6,m,-5,90,1200,0,.4); a=new(T,2)
    for c,(i,f) in enumerate(((815100,60),(202519,30))): x=raw(i,f,f+T); a[:len(x),c]=nrm(stone(F(x,90,1600),[[87,130.5,196,261],[98,147,174,294]][c],.9,c,1,.5))[:len(a)]      # the wind finds the hollow of each bone
    m*=gust(len(m),8,.6,1.3,11)[:,None]; put(m,a/np.sqrt((a**2).mean())*gust(len(a),21,.05,1.5,8)[:,None]**1.4,0,-3)
    for j in range(6): x=raw(554651,14+2*j,17+2*j) if j%2 else raw(554916); far(m,fade(nrm(pitch(x,-12-g.uniform(0,4)))[:int(2.6*R)],.3,.8),4+7.4*j+g.uniform(-1,1),g.uniform(-.8,.8),-8+g.uniform(-4,0),.75,1500)
    return join(m,4.)
@snd("BedVein",1,-36)
def _(k,g):
    T=52.; m=new(T,2); st(748738,10,T,-5,m,-3,45,700,0,.5); st(454356,8,T,-10,m,-7,40,380,1,.4); st(324207,30,T,-10,m,-6,140,1700,0,.7); m[:]=wet(m,"vault",.45,False); st(443061,2,T,-7,m,-2,200,4500,1,.4); x=dn(raw(870748,0,146),.8); x=F(x,120,5200); e=env(x,.01); p,_=S.find_peaks(e,height=np.percentile(e,99.7)*.5,distance=int(.5*R)); p=p[(p>R*.05)&(p<len(x)-1.2*R)]
    for j in range(46): c=p[g.integers(len(p))]; d=fade(nrm(pitch(x[c-int(.02*R):c+int(.7*R)],g.uniform(-5,5))),.002,.35); far(m,d,.6+j*1.1+g.uniform(-.5,.5),g.uniform(-1,1),-1+g.uniform(-11,3),1.,4600); 
    return join(m,4.)
@snd("BedHigh",1,-35)
def _(k,g):
    T=54.; m=new(T,2); st(139337,95,T,-1,m,1,55,1600,0,.35); x=new(T,2); st(509560 if 0 else 202519,20,T,0,x,-2,140,2200,1,.5); st(327772,2,T,-5,x,-3,120,1500,0,.5); m*=gust(len(m),3,.6,1.4,10)[:,None]; m+=x*gust(len(x),17,.1,1.2,7)[:,None]*.5; st(570759,0,T,-13,m,-1,400,5000,1,.5); st(154794,0,T,-19,m,-7,60,900,0,.6); return join(m,4.)
# ------------------------------------------------ things that stand somewhere
def mono(T,parts): m=new(T,2); [st(*p[:3],p[3],m,*p[4:]) for p in parts]; return m.mean(1)
@snd("StreamRun",1,-30)
def _(k,g): x=mono(36,((324207,20,36,0,-2,120,5500,0,.6),(394304,1,36,-6,-3,150,5000,0,.5),(577837,60,36,-9,-1,300,5500,0,.7),(324207,90,36,-8,-12,70,700,0,.6))); return join(bell(x,300,3),3.)
@snd("FallSmall",1,-27)
def _(k,g): x=mono(34,((215712,.5,34,0,-7,60,5200,0,.3),(724843,8,34,-3,-3,150,5500,0,.5),(693483,20,34,-5,-2,200,4500,0,.5),(686637,0,34,-8,-5,120,3000,0,.5))); return join(bell(x,180,4),3.)
@snd("LeavesNear",1,-34)
def _(k,g):
    x=mono(38,((570759,0,38,0,-3,220,5000,0,.25,4.),(575645,4,38,-2,-3,200,5000,0,.35,4.),(191454,0,38,-6,-4,220,4500,0,.5))); return join(x*gust(len(x),12,.35,1.5,7),3.)
@snd("Bees",1,-37)
def _(k,g):
    T=32.; x=mono(T,((353199,1,T,-3,-1,110,3500,0,.5),(817927,0,T,-5,0,120,4000,0,.6))); y=new(T); s=raw(588533); e=env(s,.3); 
    for j in range(15): a=int(g.uniform(0,58)*R); L_=int(g.uniform(1.4,2.8)*R); z=s[a:a+L_]; put(y,fade(nrm(pitch(z,g.uniform(-2,3))),.6,.7)*g.uniform(.4,1),1+j*2+g.uniform(-.6,.6),0)      # one bee after another comes past
    x=x/x.std(); y=F(y,120,4500); y=y/y.std(); return join(x*.55+y,2.)
@snd("Chimes",1,-34)
def _(k,g):
    T=46.; m=new(T); N=[]
    for i,(a,b),lo,s in((378431,(0,75),180,-7),(67046,(0,50),400,-9),(412416,(0,33),150,-3)):
        x=F(dn(raw(i,a,b),1.),lo,6500); e=env(x,.01); p,_=S.find_peaks(e,height=e.max()*.25,distance=int(.35*R)); N+=[(fade(nrm(pitch(x[max(0,c-300):c+int(2.6*R)],s)),.001,1.4)) for c in p[:12]]
    t=1.
    while t<T-4: q=g.integers(1,4); [put(m,N[g.integers(len(N))],t+.21*j*g.uniform(.6,1.6),-3-3*j+g.uniform(-6,0)) for j in range(q)]; t+=g.uniform(2.2,6.)       # a breath of wind, one to three notes, then quiet
    b=mono(T,((570759,10,T,0,-3,250,3500,0,.4),)); m=wet(m,"yard",.35,False); return join(m+b/b.std()*m.std()*.10,4.)
@snd("Crickets",1,-39)
def _(k,g): return join(mono(32,((522298,60,32,0,-5,1200,7000,0,.4),(751466,30,32,-4,-4,900,4500,0,.5),(826093 if 0 else 530299,2,32,-9,-7,1500,7000,0,.6))),3.)
@snd("BannerFlap",1,-29)
def _(k,g):
    T=34.; x=mono(T,((154794,10,T,0,-5,50,4200,0,.15,6.),(57280,0,T,-5,-3,60,3000,0,.2,6.))); x=x*gust(len(x),6,.35,1.4,6)
    for j in range(9): lay(x,[711122,57280,870601][j%3],2+3.4*j+g.uniform(-1,1),13+g.uniform(-4,1),.1,.6,-3+g.uniform(-2,2),45,3000,.14,frm=[4*j%30,3*j%30,0][j%3],to=[4*j%30+6,3*j%30+6,None][j%3])  # the wind snaps the heavy cloth taut
    return join(bell(x,150,3),3.)
@snd("BirdsPerch",1,-33)
def _(k,g):
    T=40.; m=new(T); B=birds(543827,0,37,1200,9,.9)+birds(670176,0,12,1200,5,.8)+birds(628954,0,17,1200,6,1.); W=birds(872635,0,1.4,200,1,.8)+[fade(nrm(F(raw(689998,1.4,2.2),200,5000)),.02,.3)]
    t=.6
    while t<T-2: [put(m,pitch(B[g.integers(len(B))],g.uniform(-4,-1)),t+g.uniform(0,.9),-3+g.uniform(-9,0)) for _ in range(g.integers(1,4))]; t+=g.uniform(.7,3.4)
    for j in range(5): put(m,W[j%len(W)],5+7*j+g.uniform(-1,1),-10)
    b=mono(T,((570759,5,T,0,-3,250,4500,0,.5),)); m=F(wet(m,"yard",.25,False),None,6500); return join(m+b/b.std()*m.std()*.16,3.)
