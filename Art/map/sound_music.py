"""How things end, and what a kill is worth. Scored for the recorded orchestra. python sound_music.py [names...] -> snd/*.wav
The rule for the whole game: the more it matters, the more of the orchestra plays and the deeper it goes. Winning a match is the most there is."""
from orchestra import *; import sys
from concurrent.futures import ProcessPoolExecutor
Z={}
def snd(n,lv,peak=.89):
    def d(f): Z[n]=(lv,peak,f); return f
    return d
D2,A2,D3,A3,D4,A4=38,45,50,57,62,69
def tutti(m,at,root,top,dur,db,men=2,rel=.42):   # everyone. root: midi of the bass; top: the chord above it
    note(m,"tu",(root,root+12),at,dur,db-2,1,(1,.8,.7,.75),rel=rel); note(m,"cb",(root,),at,dur,db-3,1,rel=rel); note(m,"tb",(root+12,root+19),at,dur,db-2,men,(1,.72,.7,.85),rel=rel); note(m,"bs",(root+12,root+19),at,.5,db-3,1); note(m,"vc",(root+12,root+19),at,dur,db-7,1,rel=rel)
    note(m,"hn",[n for n in top if n<74],at,dur,db-1,men,(1,.75,.75,.9),rel=rel); note(m,"tp",[n for n in top if n>=66],at,dur,db-3,1,(1,.7,.72,.9),rel=rel); note(m,"ts",[n for n in top if n>=66],at,.4,db-4,1); note(m,"nt",[n+12 for n in top[-2:]],at,dur,db-10,1,rel=rel); note(m,"vn",top[-1]+12,at,dur,db-9,1,rel=rel)
def blow(m,at,db,big=1.):
    drum(m,at,db,1); sub(m,at,db-1,120,33,.34*big); hit(m,"cymbal_crash1_ff",at,db-7,-2,250,None,nth=int(rg.integers(0,2)),p=.3); hit(m,"susCymb1_hit_fff",at,db-10,-3,300,None,ln=4*big,p=-.3)
# ---------------------------------------------------------------- the match is won. 81.6 to the minute, so the second bar falls with the foot of his spear
@snd("MatchWon",-9.2)
def _():
    b=.735; T=2.05; m=new(20.5,2); at=lambda bar,beat=0: T+(bar*4+beat)*b
    # they land; the ground answers, and it gathers
    drum(m,.55,-5); sub(m,.55,-5,95,31,.4); hit(m,"gong_mf",.55,-13,-4,None,2500,ln=4); note(m,"tu",(26,38),.55,T-.6,-9,1,(.5,.35,.6,1.)); note(m,"cb",(26,38),.5,T-.5,-9,1,(.4,.5,1.)); note(m,"vt",(50,57),.4,T-.42,-8,1,(.1,.3,1.)); note(m,"nt",(69,74),.4,T-.42,-11,1,(.05,.25,1.)); timp(m,D2,.6,-7,T-.6,(.1,.3,1.)); hit(m,"susCymb1_cresc_2s",T-.02,-6,0,200,None,peak=True)
    for k,(n,h) in enumerate(((57,62),(57,62),(62,69))): q=T-b+k*b/3; note(m,"hs",(n,h),q,.2,-7+k,2); note(m,"ts",(h,),q,.2,-8+k,1); note(m,"bs",(n-12,),q,.2,-9+k,1); tom(m,q,-10+2*k,-4+k)
    BARS=((26,(62,66,69,74)),(22,(62,65,70,74)),(24,(64,67,72,76)),(26,(62,66,69,74)))          # D, B flat, C, D: the old way home
    for i,(r,t) in enumerate(BARS):
        L=4*b*.97 if i<3 else 2.9*b; tutti(m,at(i),r,t,L,-3 if i in(0,3) else -6.5); blow(m,at(i),0 if i in(0,3) else -3,1.4 if i in(0,3) else 1.); choir(m,(r+24,r+31,t[0],t[1],t[2]),at(i),L,-6 if i in(0,3) else -8,(.8,1,.95,1)); hit(m,"chimes_D3" if i!=2 else "chimes_C3",at(i),-10 if i in(0,3) else -14,0 if i!=1 else -4,ln=6,p=-.5)
        for q,g in((1.5,-7),(2,-4),(3,-5),(3.5,-7)): 
            if i<3 or q<2.9: drum(m,at(i,q),-1+g,.8); timp(m,(r+12 if q!=3 else r+7) if r+12<44 else r,at(i,q),-6+g)
        for q in np.arange(0,4 if i<3 else 3,.25): tom(m,at(i,q),(-13,-20,-17,-19)[int(q*4)%4]+rg.uniform(-1.5,1.),-3 if q%1 else -6,(-.6,.5,-.2,.6)[int(q*4)%4])
        timp(m,r+12 if r+12<44 else r,at(i),-3)
        hit(m,"Anvil_Hit1_v3",at(i,2),-19,-5,300,7000,d=.5,p=.6)
    # the song: trumpets with the horns an octave under
    for i,q,l,n in((0,0,1.5,74),(0,1.5,.5,76),(0,2,2,78),(1,0,1.5,74),(1,1.5,.5,77),(1,2,2,82),(2,0,1.5,84),(2,1.5,.5,82),(2,2,1,79),(2,3,1,76),(3,0,2.9,81)):
        note(m,"tp",n,at(i,q),l*b*.96,-1.5,2,(1,.8,.85) if l>1 else (1,.9)); note(m,"ts",n,at(i,q),.25,-6,1); note(m,"hn",n-12,at(i,q),l*b*.96,-1.5,3,(1,.85,.9)); note(m,"vn",n+(12 if n<76 else 0),at(i,q),l*b,-8,1); note(m,"va",n-12,at(i,q),l*b,-10,1)
    for i,q,n in((0,2.5,62),(0,3,66),(0,3.5,69),(1,2.5,65),(1,3,70),(1,3.5,74),(2,2.5,67),(2,3,72),(2,3.5,76)): note(m,"hs",(n-12,n),at(i,q),.22,-9,2); note(m,"bs",n-12,at(i,q),.2,-10,1)        # the trombones and horns answer
    # two blows, and the last
    timp(m,D2,at(3,1),-9,2*b,(.1,.4,1)); hit(m,"susCymb1_cresc_1.5s",at(3,3)-.02,-9,0,250,None,peak=True)
    for q in(3,3.5): tutti(m,at(3,q),26,(62,66,69,74),b*.34,-5,2); drum(m,at(3,q),-3); timp(m,D2,at(3,q),-6)
    e=at(4); tutti(m,e,26,(62,66,69,74),3.7,-.5,3,1.5); note(m,"tp",(81,86),e,3.6,-2,1,(1,.75,.8,.95),1.5); note(m,"vn",(86,90),e,3.7,-7,1,None,1.5); blow(m,e,3,2.2); hit(m,"gong_fff",e,-5,-3,None,5000,ln=7,p=.2); hit(m,"chimes_D3",e,-7,0,ln=8,p=-.5); hit(m,"chimes_D4",e,-10,0,ln=8,p=.5); timp(m,D2,e,-2); timp(m,D2,e+.3,-9,3.3,(.5,.4,.9)); choir(m,(50,57,62,66,69),e,3.9,-4,(.9,1,1,.95)); drum(m,e+3.75,-1); timp(m,D2,e+3.75,-3)
    return mix(m,"hall",.40,2.5)
@snd("MatchLost",-13.5)
def _():
    m=new(13.5,2); b=.98; T=.12; at=lambda k: T+k*b
    drum(m,T,-2,1.4); sub(m,T,-2,90,28,.5); hit(m,"gong_f\\.",T,-8,-5,None,1600,ln=8)
    for k,r,t in((0,26,(53,57,62)),(2,22,(53,58,62)),(4,19,(55,58,62)),(6,26,(50,57,62))):
        L=2*b if k<6 else 3.2; note(m,"cb",(r if r>=24 else r+12,),at(k),L,-5,1,(.9,.8,.6)); note(m,"tu",(r if r>21 else r+12),at(k),L,-9,1,(.9,.7,.5)); note(m,"vc",(r+24,)+tuple(t[:2]),at(k),L,-5,1,(.7,1,.6)); note(m,"va",t,at(k),L,-8,1,(.6,1,.6)); choir(m,(r+24,)+t,at(k),L,-13,(.6,1,.7)); timp(m,(r+12) if r+12<46 else r,at(k),-8); drum(m,at(k),-7 if k else -20,1.4)
        if k<6: drum(m,at(k+1.5),-14,1.4)
    for q,l,n in((0,1.5,69),(1.5,.5,65),(2,1.5,65),(3.5,.5,62),(4,1.,62),(5,1.,58),(6,3.,57)): note(m,"hn",n,at(q),l*b,-3,2,(.75,1,.7),.35,2600)
    return mix(m,"hall",.42,0)
# ---------------------------------------------------------------- a round
@snd("RoundWon1",-11.5)
def _():        # called three times, then answered
    m=new(5.6,2); T=.42
    for k in range(3): q=T-.39+k*.13; note(m,"hs",(57,62),q,.12,-6+k,2); note(m,"ts",(69,),q,.12,-7+k,1); tom(m,q,-9+2*k)
    tutti(m,T,26,(62,66,69,74),1.7,-3,2,1.); note(m,"tp",(74,78),T,1.7,-4,1,(1,.7,.9),1.); blow(m,T,0,1.2); timp(m,D2,T,-4); choir(m,(50,57,62,66,69),T,1.9,-8); hit(m,"chimes_D3",T,-12,0,ln=5,p=-.5); return mix(m,"hall",.38,2.5)
@snd("RoundWon2",-11.5)
def _():        # three steps up to it
    m=new(5.6,2)
    for q,r,t,L,db in((.02,22,(62,65,70),.30,-6),(.36,24,(64,67,72),.30,-5),(.70,26,(62,66,69,74,78),1.7,-3)): tutti(m,q,r,t,L,db,2,1. if L>1 else .3); drum(m,q,db+2); timp(m,r+12 if r>21 else r,q,db-2)
    blow(m,.70,0,1.2); choir(m,(50,57,62,66,69),.70,1.9,-8); hit(m,"gong_mf",.70,-12,-2,None,4000,ln=4); return mix(m,"hall",.38,2.5)
@snd("RoundWon3",-11.5)
def _():        # the horns alone, then all
    m=new(6.,2)
    for q,l,n in((.02,.26,62),(.30,.13,62),(.45,.26,69)): note(m,"hn",(n,n-12),q,l,-3,3); note(m,"hs",(n,),q,.15,-6,2); tom(m,q,-8)
    T=.76; tutti(m,T,26,(62,66,69,74),1.8,-3,2,1.); note(m,"hn",(74,),T,1.8,-3,3,None,1.); blow(m,T,0,1.2); drum(m,T+.38,-4); drum(m,T+.57,-3); drum(m,T+.76,-1); timp(m,D2,T,-4); choir(m,(50,57,62,66,69),T,2.,-8); return mix(m,"hall",.38,2.5)
def lost(m,T,ch): 
    drum(m,T,-1,1.5); sub(m,T,-2,90,28,.42); hit(m,"gong_mf",T,-9,-6,None,1500,ln=4)
    for q,r,t,L in ch: note(m,"tb",(r+12,r+19),T+q,L,-4,2,(1,.7,.4),.3,1800); note(m,"tu",r+12 if r<24 else r,T+q,L,-5,1,(1,.7,.4)); note(m,"vc",(r+12,)+t,T+q,L,-6,1,(1,.8,.4)); note(m,"cb",r+12 if r<24 else r,T+q,L,-6,1,(1,.8,.4)); timp(m,r+12 if r+12<46 else r,T+q,-7)
@snd("RoundLost1",-14.5)
def _(): m=new(5.4,2); lost(m,.02,((0,27,(51,58),.62),(.68,26,(50,53),1.9))); return mix(m,"hall",.36,0)
@snd("RoundLost2",-14.5)
def _(): m=new(5.4,2); lost(m,.02,((0,31,(50,58),.5),(.55,29,(48,57),.5),(1.10,26,(50,53),1.8))); return mix(m,"hall",.36,0)
@snd("RoundDraw",-13)
def _():        # two equal blows, and neither gives way
    m=new(5.,2)
    for q,s in((.02,0),(.62,5)): drum(m,q,-1); sub(m,q,-3,110,32,.25); lay(m,441373,q,-3,.004,.5,-5,60,6000,.14); lay(m,733887,q,-6,.01,1.,-4,120,7000,.4); note(m,"tb",(38+s,45+s),q,.5 if not s else 1.6,-5,2,(1,.7,.5)); note(m,"hn",(50+s,57+s),q,.5 if not s else 1.6,-6,2,(1,.7,.5)); note(m,"tu",26+s,q,.5 if not s else 1.6,-6,1)
    return mix(m,"hall",.32,1)
# ---------------------------------------------------------------- a kill. The blow is the same iron every time; each one more in a round brings in more of the orchestra and climbs
def slain(k):
    m=new((2.4,2.5,2.8,3.2,6.)[k],2); r=(26,29,31,33,26)[k]; T=.012
    lay(m,441373,T,1,.004,.5,-7,40,5200,.13); lay(m,733887,T,-3,.006,.9,-5,150,9000,.30); lay(m,569510,T,-3,.003,.4,-6,120,8000,.08); lay(m,543698,T,-7,.004,.2,-3,300,6000,.05,to=2.5); drum(m,T,2,1.3); sub(m,T,4,165,30,.30+.05*k); hit(m,"cymbal_crash1_short1",T,-9,-5,300,9000)
    L=(.34,.40,.5,.7,2.2)[k]; note(m,"tu",(r,r+12),T,L,-3,1,(1,.6)); note(m,"us",(r+12,),T,.3,-4,1); note(m,"tb",(r+12,r+19),T,L,-2,2,(1,.55)); note(m,"bs",(r+12,r+19),T,.35,-3,2); timp(m,r+12 if r+12<46 else r,T,-4); note(m,"hs",(r+24,r+31),T,.35,-5,2)
    if k>=1: note(m,"hn",(r+24,r+31),T,L,-4,2,(1,.6))
    if k>=2: note(m,"ts",(r+36,r+43),T,.35,-6,1); hit(m,"susCymb1_hit_fff",T,-11,-3,300,None,ln=2.5); note(m,"tp",(r+36,),T,L,-7,1,(1,.6))
    if k>=3: choir(m,(r+24,r+31,r+36),T,L+.5,-6,(1,.9,.5)); hit(m,"chimes_D3",T,-12,7,ln=4,p=-.5); drum(m,T+.20,-3); drum(m,T+.36,-1)
    if k==4: tutti(m,T,26,(62,66,69,74),2.4,-3,2,1.3); note(m,"tp",(78,81),T,2.4,-5,1,(1,.7,.9),1.3); choir(m,(50,57,62,66,69),T,2.6,-4,(1,1,.8)); hit(m,"gong_fff",T,-7,-3,None,5000,ln=5); blow(m,T,1,1.8); timp(m,D2,T+.3,-10,2.,(.4,.4,1)); drum(m,T+2.42,0)
    return mix(m,"hall" if k==4 else "vault",.34 if k==4 else .20,2)
for _k in range(5): Z[f"Kill{_k+1}"]=((-11.5,-11.2,-10.9,-10.4,-9.4)[_k],.89,lambda k=_k: slain(k))
# ---------------------------------------------------------------- calls across the field
@snd("Fight",-13)
def _():        # a war horn, and the drums under it
    m=new(4.2,2); lay(m,539956,.30,-1,.3,2.2,-5,60,4500,1.1); note(m,"hn",(50,57),.02,1.1,-4,3,(.8,1,.7)); note(m,"tb",(38,45),.02,1.1,-5,2,(.8,1,.6)); drum(m,.02,0); drum(m,.30,-6); drum(m,.44,-4); drum(m,.58,-1); timp(m,D2,.02,-6); timp(m,D2,.58,-5); return mix(m,"hall",.28,1.5)
@snd("Overtime",-11.5)
def _():        # low, slow, and it does not stop
    m=new(6.,2); hit(m,"gong_f\\.",.02,-3,-5,None,3000,ln=6)
    for q,n in((.02,26),(.95,27),(1.88,26)): L=.86 if q<1.8 else 2.; drum(m,q,1,1.4); sub(m,q,0,105,29,.4); note(m,"tu",(n,n+12),q,L,-2,1,(.8,1,.7)); note(m,"tb",(n+12,n+19),q,L,-3,3,(.75,1,.7)); note(m,"hn",(n+24,),q,L,-5,3,(.6,1,.7)); note(m,"cb",n,q,L,-5,1); note(m,"vt",(n+24,n+31),q,L,-10,1); timp(m,n+12,q,-4)
    lay(m,539956,2.3,-6,.4,2.2,-9,50,3000,1.2); return mix(m,"hall",.34,1)
@snd("Danger",-13.5)
def _():        # something great is coming at you: two drums close together and the low strings on edge
    m=new(1.9,2); note(m,"vt",(50,51),.0,.7,-5,1,(.5,1,.6),.12); note(m,"bs",(39,38),.01,.3,-5,1); note(m,"bs",(39,38),.20,.4,-3,2); drum(m,.01,-3); drum(m,.20,0); sub(m,.20,-3,110,34,.18); lay(m,569510,.20,-12,.003,.3,-3,300,6000,.06); return mix(m,"vault",.14,1.5)
@snd("GodReady",-15)
def _():        # the great spell has filled: a breath of the choir up into one deep stroke of bronze
    m=new(3.6,2); T=.62; choir(m,(50,57,62,69),.0,1.7,-3,(.1,.7,1,.6,.3)); hit(m,"susCymb1_cresc_1.5s",T,-14,-4,300,6000,peak=True); drum(m,T,-3,1.3); sub(m,T,-4,100,32,.3); hit(m,"gong_mf",T,-7,-2,None,2600,ln=2.6); note(m,"hn",(50,57),T,.9,-8,2,(.8,1,.4)); lay(m,744722,T,-13,.05,1.6,-4,40,1800,.6); return mix(m,"hall",.3,1)
@snd("TotemOurs",-15.5)
def _(): m=new(2.6,2); note(m,"hn",(50,57),.01,.26,-3,3); note(m,"hn",(57,62),.30,.8,-1,3,(1,.8,.6)); note(m,"tb",(38,45),.30,.8,-6,2,(1,.7,.5)); drum(m,.30,-3); drum(m,.01,-9); timp(m,D2,.30,-7); return mix(m,"hall",.26,1.5)
@snd("TotemTheirs",-15.5)
def _(): m=new(2.6,2); note(m,"tb",(39,46),.01,.30,-3,2,None,.15,1700); note(m,"tb",(38,44),.34,.8,-1,3,(1,.8,.5),.2,1700); note(m,"tu",(27,),.01,.30,-4,1); note(m,"tu",(26,),.34,.8,-3,1); drum(m,.34,-3,1.5); note(m,"vt",(50,51),.3,.8,-9,1); return mix(m,"hall",.26,0)
def make(n):
    global rg; import orchestra; orchestra.rg=np.random.default_rng(sum(map(ord,n))); lv,pk_,f=Z[n]; x=f(); x=np.stack([body(x[:,c],.35,2.2) for c in(0,1)],1); x=save(n,x,lv,False,pk_,24,.5 if n.startswith(("Match","Round")) else None); m=x.mean(1); P=abs(np.fft.rfft(m))**2; q=np.fft.rfftfreq(len(m),1/R); s=P.sum(); return f"{n:12s} {len(x)/R:5.2f}s loud {lufs(x):6.1f} peak {abs(x).max():.2f} under120 {P[q<120].sum()/s:.2f} 120-500 {P[(q>=120)&(q<500)].sum()/s:.2f} 500-2k {P[(q>=500)&(q<2000)].sum()/s:.2f} over2k {P[q>=2000].sum()/s:.3f}"
if __name__=="__main__":
    N=sys.argv[1:] or list(Z)
    with ProcessPoolExecutor(7) as P:
        for r in P.map(make,N): print(r)
