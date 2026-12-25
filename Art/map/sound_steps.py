"""Footsteps, landings and splashes: heel, toe, the harness that settles a moment later, and under it all a man's weight."""
from sound_lib import *
Z={}
def snd(n,takes,lv):
    def d(f): Z[n]=(takes,lv,f); return f
    return d
@functools.lru_cache(32)
def hits(i,n=8,frm=0,to=None,clean=.8,gap=.22,ln=.5,lo=60,skip=()):   # the n cleanest single events in a recording, best first
    x=dn(raw(i,frm,to),clean) if clean else raw(i,frm,to); x=F(x,lo); e=env(x,.008); p,_=S.find_peaks(e,height=e.max()*.12,distance=int(gap*R)); o=[]
    for c in p:
        a=max(0,c-int(.035*R)); b=min(len(x),c+int(ln*R)); before=e[max(0,c-int(.12*R)):max(1,c-int(.04*R))].mean() if c>R*.05 else 1; o.append((e[c]/(before+e.max()*.02)*e[c]**.5,x[a:b]))
    o=[y for _,y in sorted(o,key=lambda q:-q[0])]; o=[y for k,y in enumerate(o) if k not in skip]; return [fade(nrm(o[k%len(o)]),.004,.08) for k in range(n)]
ARM=lambda k:hits(887408,10,gap=.3,ln=.32,clean=0)[k%10]
def weight(m,at,db,k,g,semi=0): # heel of an armoured man: soft skin of the boot, then the body's mass
    lay(m,442872,at,db,.006,.25,semi-3+g.uniform(-1.4,1.4),45,330,.055); lay(m,441373,at+.004,db-5,.004,.2,semi-5+g.uniform(-1,1),50,700,.04); sub(m,at,db-3,118+g.uniform(-8,8),58,.038)
def harness(m,at,db,k,g): lay(m,ARM(k),at+.035+g.uniform(0,.02),db,.03,.24,-3+g.uniform(-1,1),260,4200,.09)
def step(m,src,k,g,db,toe=-7,semi=0,lo=120,hi=7000,d=.12,w=-4,gapt=.085,arm=-19):
    weight(m,.022,w,k,g); lay(m,src[k%len(src)],.022,db,.02,.4,semi+g.uniform(-1,1),lo,hi,d); lay(m,src[(k*3+1)%len(src)],.022+gapt+g.uniform(-.012,.015),db+toe,.03,.35,semi+1.5+g.uniform(-1,1),lo*1.6,hi,d*.8); harness(m,.02,arm,k,g)
@snd("StepGrass",5,-29.5)
def _(k,g):
    m=new(.62); step(m,hits(685286,9)+hits(343696,4),k,g,0,-3,-4,150,5600,.15,-5); lay(m,hits(364712,6,ln=.4)[k],.05,-8,.05,.35,-2,300,5000,.12); return bell(m,320,3)
@snd("StepStone",5,-28.5)
def _(k,g):
    m=new(.6); step(m,hits(558477,6)+hits(521590,6),k,g,-2,-8,-2,90,6000,.07,-2,.075,-15); lay(m,hits(770072,8,frm=8)[k],.03,-12,.01,.25,-3,500,6500,.06); lay(m,hits(354094,8,ln=.3)[k],.055,-20,.03,.2,-2,400,5000,.06); return wet(m,"yard",.10)
@snd("StepWater",5,-28)
def _(k,g):
    m=new(.85); a=hits(861369,6,ln=.7,gap=.35)+hits(342932,5,ln=.7,gap=.4); weight(m,.022,-5,k,g); lay(m,a[k],.03,-1,.03,.7,-3+g.uniform(-1,1),110,5200,.2); lay(m,a[(k+4)%11],.13+g.uniform(0,.03),-7,.07,.6,-1+g.uniform(-1,1),180,6000,.2); lay(m,a[(k+7)%11],.05,-8,.03,.5,-9,60,800,.14); harness(m,.03,-20,k,g); return m
BONE=[(214,.62),(431,.52),(655,.44),(978,.34),(1420,.24),(2150,.15)]; PLANK=[(88,.26),(171,.22),(262,.18),(397,.13),(610,.09)]
@snd("StepBone",5,-28)
def _(k,g):
    m=new(1.2); step(m,hits(521590,6)+hits(558477,6),k,g,-4,-8,1,160,5000,.05,-6,.08,-18); s=2**(g.uniform(-1.3,1.3)/12); r=modes(F(hits(521590,6)[k][:int(.12*R)],150,5000),[f*s*g.uniform(.985,1.015) for f,_ in BONE],[t for _,t in BONE],[.30,.6,1,1,.9,.7],1,g)
    put(m,nrm(r)*np.exp(-np.arange(len(r))/R/.26),.0,-3); lay(m,hits(554916,6,gap=.15,ln=.3)[k],.022,-9,.005,.3,-4+g.uniform(-1,1),160,3200,.07); return wet(m,"bone",.45)
@snd("StepWood",5,-28.5)
def _(k,g):
    m=new(.7); a=hits(451142,8)+hits(459970,8); step(m,a,k,g,-1,-6,-3,70,4000,.10,-8,.10,-19); from sound_ring import ring; ring(m,452554,.02,-3,PLANK,None,g.uniform(-1.5,1.5),g,.08); ring(m,452554,.02+.10+g.uniform(-.01,.01),-9,PLANK,None,3+g.uniform(-1.5,1.5),g,.06); lay(m,hits(420467,3,gap=.3,ln=.4)[k%3],.09,-13,.06,.4,-4+k*.7,250,2800,.14); return m
@snd("Splash",3,-20)
def _(k,g):
    m=new(2.1); a=[676380,637823,845003][k]; b=[442773,469608,316744][k]; lay(m,a,.09,-1,.08,1.6,-4+g.uniform(-1,1),70,6500,.38); lay(m,b,.07,-4,.05,1.4,-7,45,2600,.3); lay(m,442872,.05,-4,.01,.3,-5,40,260,.08); sub(m,.05,-3,120,44,.09); lay(m,hits(861369,6,ln=.7,gap=.35)[k],.62+.08*k,-15,.1,.6,1,400,7000,.2); lay(m,hits(342932,5,ln=.7,gap=.4)[k],.95,-19,.1,.6,-1,300,7000,.2); return m
@snd("LandGrass",1,-22)
def _(k,g):
    m=new(1.1); weight(m,.02,-4,k,g,-3); weight(m,.075,-9,k,g,-1); sub(m,.02,-4,130,42,.09); a=hits(685286,9); [lay(m,a[j],.03+.05*j,2-2*j,.02,.5,-5+j,120,6000,.2) for j in range(4)]; lay(m,hits(364712,6,ln=.4)[0],.12,-3,.1,.6,-3,250,5500,.24); harness(m,.03,-9,1,g); harness(m,.12,-13,4,g); return bell(m,260,2)
@snd("LandStone",1,-20.5)
def _(k,g):
    m=new(1.4); weight(m,.02,-2,k,g,-4); weight(m,.07,-4,k,g,-1); sub(m,.02,0,140,42,.10); a=hits(558477,6); lay(m,a[0],.02,-3,.01,.4,-5,70,5500,.09); lay(m,a[2],.072,-6,.01,.4,-4,90,6000,.08); lay(m,569510,.02,-5,.005,.4,-7,90,5000,.09); harness(m,.02,-6,2,g); harness(m,.13,-11,5,g); lay(m,567251,.16,-9,.05,.8,-1,250,6000,.25); lay(m,354094,.2,-13,.1,.4,-3,300,5000,.15); return wet(m,"yard",.18)
