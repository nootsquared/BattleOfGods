"""The sleeping giant, and the match around him: breath, heart, the waking of the statues and the end of a round. The voices are stone: rubble, wind, monks and a church choir driven through the pitches of standing rock."""
from sound_lib import *; from sound_ring import ring,rubble,BRONZE,STONE,WOOD
Z={}
def snd(n,takes,lv,loop=False):
    def d(f): Z[n]=(takes,lv,f,loop); return f
    return d
D=73.42
OPEN=[D*q for q in(.5,.75,1,1.5,2,3,4,4.5,6)]                 # roots and fifths and one ninth: old, wide, no sweetness
HOME=[D*q for q in(.5,1,1.5,2,2.5,3,4,5,6)]                   # the same with its third: rest
def stone(src,fs,T=2.2,k=0,mix=1.,tilt=.8):                   # any recording, heard through a standing stone that has these pitches (each doubled a hair apart, so it breathes)
    f=[a*(1+d) for a in fs for d in(-.0021-.0004*k,.0017)]; return modes(src,f,[T*(D*2/a)**.25 for a in f],[(D/a)**tilt for a in f],mix,np.random.default_rng(7+k))[:len(src)]
@functools.lru_cache(None)
def choir(kind,T): # held voices with no words left in them
    i,a,b,s,k={"monk":(816640,1.5,13,0,2.2),"church":(659759,20,34,-12,1.8),"low":(344683,8,24,-5,1.6),"serb":(869841,3,9,-12,3),"high":(659759,20,34,0,1.7),"throat":(732443,3,13,0,2.)}[kind]; x=stretch(F(raw(i,a,b),70,5200),k,.35); x=pitch(x,s); x=x/(env(x,.5)+.15*x.std()); n=int(T*R)
    while len(x)<n: x=np.concatenate([x,x])
    return x[:n]
def sing(T,fs,g,parts=(("monk",1),("church",.8),("low",.7)),rub=.5,mix=.85,tilt=.8):    # the resonance: voices and gravel through stone
    y=new(T); [put(y,nrm(stone(choir(p,T),fs,2.2,j,mix,tilt)),0,20*np.log10(w)) for j,(p,w) in enumerate(parts)]
    r=new(T); bed(r,870820,0,T,0,-4,80,3000,frm=6,a=.05,z=.05); put(y,nrm(stone(r,fs,3.,3,1,tilt)),0,20*np.log10(rub)); return nrm(y)
def swell(x,pts): t=np.arange(len(x))/R; e=np.interp(t,[p[0] for p in pts],[p[1] for p in pts]); return x*np.maximum(e,0)**1.5
def deep(m,at,T,db,shape,lo=36,hi=88,src=524307,semi=0,glide=None): bed(m,(lambda y:y/(env(y,.7)+.1*y.std()))(F(raw(src,2,15),lo,hi,4)),at,T,db,semi,lo,hi,a=.3,z=.4,shape=shape,glide=glide)
# ------------------------------------------------ breath and heart
@snd("GiantIn",1,-25)
def _(k,g):
    m=new(5.); T=3.7; up=(.05,.2,.45,.75,1,.95,.35); deep(m,0,T,1,up,glide=(-2,3)); deep(m,.1,T-.1,-3,up,40,75,244926,0,(-3,2)); bed(m,454356,0,T,-6,2,90,1500,frm=20,a=.8,z=.35,glide=(-5,3),shape=up); bed(m,486599,.2,T-.25,-12,-3,150,2200,frm=4,a=1.,z=.3,glide=(-4,4),shape=up); bed(m,"345729",.3,3.2,-9,-5,70,900,frm=.9,a=.9,z=.3,shape=up)
    y=stone(F(raw(130975,3,3+T),80,2000),[41,61.5,82,123,164],1.2); put(m,nrm(swell(y,((0,0),(1,.35),(2.9,1),(T,.0)))),0,-6)
    for j in range(7): lay(m,567249,.9+.42*j+g.uniform(-.1,.1),-19,.01,.25,-9+g.uniform(-3,3),120,2600,.06)     # grit moves in the joints as the chest lifts
    return body(wet(m,"hall",.3),.45,2.2)
@snd("GiantOut",1,-23)
def _(k,g):
    m=new(7.); T=5.8; dn_=(.1,.85,1,.8,.55,.33,.18,.08,.02); bed(m,215712,0,T,-4,-9,110,2600,a=.25,z=1.2,glide=(2,-5),shape=dn_); bed(m,182359,.05,T,-10,-14,200,4200,frm=9,a=.35,z=1.4,glide=(1,-4),shape=dn_); bed(m,454356,0,T,-3,-2,60,900,frm=8,a=.3,z=1.4,glide=(3,-6),shape=dn_); deep(m,0,T,-1,dn_,38,95,524307,0,(2,-5)); deep(m,0,T,-4,dn_,40,80,244926)
    y=stone(F(raw(130975,12,12+T),80,2400),[46,69,92,138,184],1.2); put(m,nrm(swell(y,((0,0),(.5,1),(2.5,.5),(T,0)))),0,-7); return body(wet(m,"hall",.28),.45,2.2)
@snd("GiantStir",1,-24)
def _(k,g):
    m=new(6.5); bed(m,554651,.3,3.4,1,-17,38,1900,frm=16,a=.7,z=1.2,glide=(-3,2,-6),shape=(.3,1,.6,.9,.4)); bed(m,833925,.2,3.6,-2,-12,36,2200,a=.6,z=1.3,glide=(-2,1,-5)); bed(m,95264,.8,2.6,-8,-19,45,800,frm=4,a=.5,z=1.,glide=(2,-4)); deep(m,.1,4.,-2,(.2,.9,.6,1,.5,.2)); lay(m,737896,1.2,-9,.3,2.2,-14,40,900,.7,frm=3,to=14); rubble(m,1.9,1.8,-15,-9,60,1500); y=wet(m,"hall",.62); return like(body(F(y,None,2600),.5,2.2),(-9,-7,-6,-8,-10,-14,-22,-40,-50),.6)
@snd("Heart",1,-21.5)
def _(k,g):
    m=new(3.)
    for t,db,s in((.05,0,-2),(.47,-4.5,1)): lay(m,860298,t,db-1,.05,.5,s+4,28,220,.16,to=1.); lay(m,806645,t,db-4,.03,.4,s-3,40,420,.12,to=4); lay(m,442872,t,db-6,.01,.3,-10+s,34,300,.11); sub(m,t-.01,db+1,72+4*s,39+s,.17,.012); ring(m,442872,t,db-9,[(46,.5),(69,.4),(104,.3),(155,.2)],None,s,g,.12)
    return body(wet(m,"hall",.2),.55,2.6)
# ------------------------------------------------ the statues
@snd("WakeLoop",1,-19)
def _(k,g):
    T=8.; m=new(T+1.2); e=((0,.06),(1,.2),(3,.5),(5,.92),(8,1),(9.2,0)); v=swell(sing(T+1.2,OPEN,g,(("monk",1),("low",.9)),.8),e); put(m,v,0,-1); bed(m,844329,0,T+1,-8,-9,45,1600,frm=5.4,a=.8,z=.8,shape=(.35,.6,.8,1,1),glide=(-3,0,2,3,3)); deep(m,0,T+1,-3,(.2,.4,.65,.95,1,1),glide=(-3,2,4,4))
    a=swell(sing(T+1.2,[f*2 for f in OPEN[2:]],g,(("high",1),("church",.6),("throat",.5)),.15,.72,.3),((0,0),(1.8,.05),(5,.75),(8,1),(9.2,0))); put(m,F(a,250,5200),0,-4)      # the gold rising inside it
    t=.25; j=0
    while t<T: lay(m,[737896,489904,591152,558477,567251,364711][j%6 if j%6!=1 else 0],t,-13+5*min(1,t/5)+g.uniform(-2,1),.008,.6,-8+g.uniform(-4,4),90,5200,.09,frm=0,to=None); ring(m,558477,t,-17+5*min(1,t/5),STONE,None,g.uniform(-3,5),g); t+=g.uniform(.7,1.1)*np.interp(t,(0,5,8),(1.,.34,.28)); j+=1     # it cracks faster and faster
    return like(body(wet(m,"hall",.25),.35,2,2),CHORD,.6)[:int(8*R)]
@snd("WakeBreak",1,-16.5)
def _(k,g):
    m=new(3.6); v=sing(2.2,OPEN,g,(("monk",1),("low",.9)),.6); v=glideit(v,(0,0,-3,-14,-22)); put(m,swell(v,((0,1),(.12,1),(.5,.35),(1.4,0))),0,-3); lay(m,737896,.06,-2,.01,1.4,-6,60,5500,.25); lay(m,569510,.055,-3,.004,.4,-6,90,6500,.08); lay(m,441373,.05,-3,.004,.4,-7,40,3200,.1); sub(m,.05,0,135,36,.2); ring(m,558477,.05,-5,STONE,None,2,g); rubble(m,.35,1.6,-8,-4); lay(m,833925,.3,-10,.2,1.4,-10,45,1200,.5); return like(body(wet(m,"hall",.3),.4,2.4,2),BLOW,.7)
@snd("Awake",1,-13.5)
def _(k,g):
    T=5.6; m=new(T+1.); sub(m,.05,-1,130,27,.5); lay(m,222521,.06,-4,.02,2.6,-3,34,4200,.7); lay(m,737896,.05,-3,.01,1.6,-5,60,6000,.3); lay(m,441373,.05,-5,.004,.5,-9,36,3000,.14); lay(m,787532,.12,-5,.05,4.6,-3,34,3500,1.9); lay(m,853156,.10,-7,.05,4.5,-9,40,2600,1.8); rubble(m,.5,2.4,-13,-6)
    put(m,swell(sing(T+1,OPEN,g,(("monk",.9),("church",1),("low",1)),.4,.8,.7),((0,.25),(.15,.55),(1.1,1),(2.4,.8),(T,.12),(T+1,0))),0,3.5); h=swell(sing(T+1,[f*2 for f in OPEN[1:]],g,(("high",1),("serb",.6),("throat",.5)),.1,.72,.3),((0,0),(.25,.3),(1.5,1),(2.8,.6),(T,.05),(T+1,0))); put(m,F(h,300,6000),0,2.5); deep(m,0,T,-5,(1,.8,.6,.4,.2,.1)); return like(body(wet(m,"hall",.4),.4,2.4,2),CHORD,.65)
@snd("LullLoop",1,-22)
def _(k,g):
    T=5.; m=new(T+1.2); put(m,swell(glideit(sing(T+1.2,HOME,g,(("low",1),("church",.8),("monk",.4)),.25,.88,1.),(1.6,.5,0,0)),((0,.15),(.6,.9),(2.5,.8),(5,.4),(6.2,0))),0,-1); dn_=(.2,1,.9,.7,.5,.3,.12); bed(m,454356,.1,T+.6,-6,-3,60,800,frm=30,a=.5,z=1.4,glide=(2,-6),shape=dn_); bed(m,215712,.1,T+.4,-13,-11,120,1800,a=.6,z=1.5,glide=(1,-5),shape=dn_); deep(m,0,T+.8,-4,dn_,glide=(2,-5))
    for j,t in enumerate((.5,1.2,2.1,3.3,4.6)): lay(m,567251,t,-17-2*j,.04,.5,-8-j,70,1700,.12); ring(m,558477,t,-19-2*j,STONE,None,-j*1.5,g)     # stones finding their place again, slower each time
    return like(body(wet(m,"hall",.38),.35,2),CHORD,.45,7)
@snd("Asleep",1,-18)
def _(k,g):
    T=5.; m=new(T+1.4); lay(m,558216,.06,-3,.04,.8,-5,34,900,.2); lay(m,441373,.08,-4,.01,.5,-9,36,1600,.14); sub(m,.07,-1,95,34,.32,.01); ring(m,558477,.07,-8,STONE,None,-4,g); put(m,swell(sing(T+1.4,HOME,g,(("church",1),("low",.9),("monk",.4)),.15,.85,.9),((0,.15),(.5,.95),(1.6,1),(3.2,.55),(T,.12),(T+1.4,0))),.02,-1.5); h=swell(sing(T+1.4,[f*2 for f in HOME[2:]],g,(("high",1),("serb",.7)),.05,.75,.45),((0,0),(.9,.8),(2,.8),(4,.2),(T,.0),(T+1,0))); put(m,F(h,250,4500),0,-6)
    bed(m,215712,.35,4.2,-15,-9,150,2600,a=.6,z=2.2,glide=(0,-6),shape=(.2,1,.7,.4,.15)); bed(m,570759,1.2,3.6,-22,-2,300,5000,frm=30,a=1.,z=1.5); lay(m,853156,.12,-12,.08,4.2,-7,50,1500,1.6); return like(body(wet(m,"hall",.4),.35,2,2),CHORD,.55)
# ------------------------------------------------ the end of a round: forty seconds of a god getting up
@snd("RiseLoop",1,-16)
def _(k,g):
    T=40.; m=new(T+.6); t=np.arange(len(m))/R; up=(.10,.13,.17,.22,.28,.35,.43,.53,.65,.8,1.)
    deep(m,0,T,-1,up,34,90,glide=(-6,-3,0,3,6)); bed(m,244926,0,T,-5,0,36,110,shape=up,glide=(-4,5)); bed(m,870820,0,T,-8,-9,60,2600,frm=5,shape=(.05,.1,.12,.2,.25,.35,.45,.6,.75,.9,1.),glide=(-4,3)); bed(m,833925,0,T,-7,-13,38,1200,shape=up,glide=(-3,4)); bed(m,454356,0,T,-9,0,80,1600,shape=up,glide=(-4,6)); bed(m,234000,10,T-10,-15,-3,200,2400,frm=20,a=6,shape=(.1,.3,.5,.7,1),glide=(-6,4))
    for a,b,s,db in((0,16,0,-5),(12,28,2,-3.5),(24,40.6,5,-1.5)):          # the stone's song climbs: D, then E, then G, each laid over the last
        L_=b-a; fs=[f*2**(s/12) for f in OPEN]; v=sing(L_,fs,g,(("monk",1),("low",.9),("church",.35+.3*s/5)),.6); put(m,swell(v,((0,0),(4,.6),(L_-4,1),(L_,0 if b<40 else 1.1))),a,db)
    h=sing(18,[f*2*2**(5/12) for f in OPEN[1:]],g,(("high",1),("serb",.6),("throat",.6)),.1,.75,.3); put(m,F(swell(h,((0,0),(8,.3),(17.9,1))),300,5600),22.4,-3)
    q=0.; n=0
    while q<T-.3:                                                       # his heart under it, from very slow to a gallop; stones letting go of him
        u=q/T; lay(m,442872,q+.05,-15+12*u,.01,.4,-9+3*u,34,420,.13); sub(m,q+.05,-10+9*u,80+20*u,36,.16); ring(m,441373,q+.05,-20+11*u,STONE,None,-3+5*u,g)
        if n%2: lay(m,[737896,567251,811116,222521][(n//2)%4],q+.2,-20+12*u,.05,1.6,-7+g.uniform(-3,2),50,4200,.35)
        q+=np.interp(u,(0,.3,.6,.85,1),(2.5,1.9,1.25,.72,.4)); n+=1
    m=m*np.interp(t,(0,1.5,40,40.6),(0,1,1.12,0)); y=wet(m,"hall",.24,False); return like(body(y[:int(T*R)],.3,2,1.5),CHORD,.65)
@snd("RisenA",1,-12.3)
def _(k,g):
    H=.62; T=6.6; m=new(T+.8); rev(m,787532,H,-5,.6,0,60,4500); rev(m,436790,H,-6,.55,-2,70,3500); sub(m,H,3,150,24,.75); sub(m,H+.33,-3,90,28,.4); lay(m,482993,H,-1,.01,3.4,-3,32,4500,.8); lay(m,222521,H+.02,-2,.01,4,-4,34,5000,1.1); lay(m,744722,H+.05,-4,.04,4,-3,40,5000,1.3); lay(m,436790,H,-4,.005,2.6,-2,60,7500,.45); lay(m,569510,H,-5,.004,.5,-8,70,7000,.14); lay(m,441373,H,-1,.004,.6,-10,34,3800,.16); lay(m,737896,H+.45,-6,.05,2.4,-7,50,5500,.6); rubble(m,H+.7,3.4,-7,-6)
    ring(m,569510,H,-6,BRONZE,None,-5,g,.2); lay(m,853156,H+.02,-6,.03,5.6,-9,38,2600,2.2); lay(m,787532,H+.03,-6,.03,5.6,-4,36,4000,2.2); put(m,swell(sing(T,OPEN,g,(("monk",1),("church",1),("low",1)),.5,.8,.6),((0,.2),(.1,.7),(.9,1),(2.6,.8),(4.6,.3),(T-.4,.03),(T,0))),H,1.5); h=swell(sing(T,[f*2 for f in OPEN[1:]],g,(("high",1),("serb",.6),("throat",.6)),.1,.72,.25),((0,.1),(.8,1),(2.4,.7),(4.5,.15),(T,0))); put(m,F(h,300,6500),H,1.); return like(body(wet(m,"open",.3),.45,2.6,2.5),BOOM,.7)
