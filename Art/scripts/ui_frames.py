"""Frames, bars, panels and struck titles, two pixels per 1080p unit. -> Art/ui/f_*.png, t_*.png"""
from ui_kit import *; import sys
from ui_icons import star,R,rr,eyeshape
from concurrent.futures import ProcessPoolExecutor
def fit(p,M=6): return lambda c,q:(c.translate(M,M),p(c,q),c.translate(-M,-M))
def ring(p0,p1): return skia.Op(p0,p1,skia.PathOp.kDifference_PathOp)
def frame(A,w,h,r,t=3.2,inner=True,cr=(),stone=True,lum=1.,M=6,base=NAVY):
    o=plaque(M,M,w-2*M,h-2*M,r); i=plaque(M,M,w-2*M,h-2*M,r,t); m=A.m(F(o)); 
    if stone:
        A.stone(m,A.seed,base=base,lum=lum); [A.crack(*c) for c in cr]; A.cracks(A.m(F(i)))
    A.part(F(ring(o,i)),GOLD,t*.62,2.,rough=.6,gap=3)
    if inner: a=plaque(M,M,w-2*M,h-2*M,r,t+3.4); A.line(S(a,1.05,False),al=1,col=(.70,.43,.13))
    return o,i
def slot(A,w,h):
    o=plaque(6,6,w-12,h-12,11); A.stone(A.m(F(o)),3,lum=1.25)
def slotfr(A,w,h): frame(A,w,h,11,3.4,True,stone=False); [A.part(F(star(x,y,4,5.2,1.9)),GOLD,1.6,1.4,hat=0) for x,y in((w/2,7.6),(w/2,h-7.6))]
def ultbg(A,w,h): A.stone(A.m(F(circ(w/2,h/2,w/2-14))),5,lum=1.25)
def ultfr(A,w,h):
    c=w/2
    for i in range(24): a=i*15-90; A.part(F(poly([R(c,c,a,c-(3 if i%2==0 else 8)),R(c,c,a+4.2,c-15),R(c,c,a-4.2,c-15)])),GOLD,1.6,1.7,hat=0)
    A.part(F(ring(circ(c,c,c-12),circ(c,c,c-17))),GOLD,2.6,2); A.line(S(circ(c,c,c-20),1.05),al=1,col=(.70,.43,.13))
def bar(w,h,t,e,M=6): return poly([(M+t*.6,M+t),(w-M-e-t*.3,M+t),(w-M-t*1.7,h/2),(w-M-e-t*.3,h-M-t),(M+t*.6,h-M-t)]) if t else poly([(M,M),(w-M-e,M),(w-M,h/2),(w-M-e,h-M),(M,h-M)])
def hpfr(A,w,h):
    o=bar(w,h,0,16); i=bar(w,h,3.2,15); A.stone(A.m(F(i)),9,lum=.55); A.part(F(ring(o,i)),GOLD,2,2)
def fill(A,w,h,t=3.2,e=15):
    m=A.m(F(bar(w,h,t+3.,e))); n=nz(A.h,A.w,60*A.sc,5,31); n2=nz(A.h,int(A.w/9)+2,5*A.sc,3,32); n2=cv2.resize(n2,(A.w,A.h),interpolation=cv2.INTER_CUBIC); y=(A.yy/A.sc-6)/(h-12); v=np.where(y<.30,1.,.86)-ss(.62,.68,y)*.20+(n-.5)*.28+(n2-.5)*.22; v=v*(1-A.hatch(3.4)*ss(.60,.8,y)*.30); A.over(np.repeat(np.clip(v,.3,1)[...,None],3,2),m)
def shfr(A,w,h): o=bar(w,h,0,9); i=bar(w,h,2.6,8.4); A.stone(A.m(F(i)),9,lum=.55); A.part(F(ring(o,i)),GOLD,1.6,1.8)
def shfl(A,w,h): fill(A,w,h,1.6,8.4)
def portrait(A,w,h):
    c=w/2
    for i in range(20): a=i*18-90; A.part(F(poly([R(c,c,a,c-(3 if i%2==0 else 8)),R(c,c,a+5,c-15),R(c,c,a-5,c-15)])),GOLD,1.6,1.7,hat=0)
    A.part(F(ring(circ(c,c,c-12),circ(c,c,c-17.5))),GOLD,2.8,2.2); A.line(S(circ(c,c,c-17.8),1.6),al=1)
def clock(A,w,h):
    p=lambda k:poly([(6+k*1.2,-8),(w-6-k*1.2,-8),(w-26-k*.8,h-20-k*.8),(w/2+22,h-20-k),(w/2,h-6-k*1.4),(w/2-22,h-20-k),(26+k*.8,h-20-k*.8)]); m=A.m(F(p(0))); A.stone(m,12); A.part(F(ring(p(0),p(3.4))),GOLD,2.1,2.2); A.line(S(p(7),1.05,False),al=1,col=(.70,.43,.13))
def score(A,w,h,s=1):
    q=lambda k:[(6+k*1.5,-8),(w-6-k*1.2,-8),(w-24-k*.9,h-6-k),(20+k*.6,h-6-k)]; f=(lambda P:P) if s>0 else (lambda P:[(w-x,y) for x,y in P]); m=A.m(F(poly(f(q(0))))); A.stone(m,14 if s>0 else 15,lum=1.1); A.part(F(ring(poly(f(q(0))),poly(f(q(3))))),GOLD,2,2)
def scorer(A,w,h): score(A,w,h,-1)
def pip(A,w,h): A.part(F(poly([(w/2,5),(w-5,h*.36),(w-8,h*.68),(w/2,h-4),(8,h*.68),(5,h*.36)])),dict(sh=(.46,)*3,md=(.74,)*3,li=(.94,)*3,hi=(1,)*3),3,2.4,rough=.3)
def pipout(A,w,h): p=poly([(w/2,5),(w-5,h*.36),(w-8,h*.68),(w/2,h-4),(8,h*.68),(5,h*.36)]); A.part(F(p),NAVY,2,2.2,rough=.3); A.line(S(poly([(9,h*.30),(w-9,h*.72)],False),2),al=.9,col=(.42,.36,.36)); A.line(S(poly([(w-9,h*.30),(9,h*.72)],False),2),al=.9,col=(.42,.36,.36))
def key(A,w,h): o=plaque(4,4,w-8,h-8,4.5); A.part(F(o),IVORY,3.2,2.2,rough=.45,hat=.3)
def inkstrip(A,w,h,seed=2,gold=False):
    """a dry brush pulled across: ragged tail, streaks showing through"""
    r=nz(A.h,int(A.w/26)+3,5*A.sc,3,seed); r=cv2.resize(r,(A.w,A.h),interpolation=cv2.INTER_CUBIC); x=A.xx/A.w; y=A.yy/A.h; e=nz(A.h,A.w,20*A.sc,4,seed+3); top=.10+.09*e; m=ss(top,top+.03,y)*ss(top,top+.03,1-y); tail=ss(.99,.70,x+(r-.5)*.75)*ss(.0,.04,x+(r-.5)*.08); a=m*tail; A.over(np.array((.055,.050,.085)) if not gold else np.array((1,1,1)),a*(.90 if not gold else 1))
def feed(A,w,h): inkstrip(A,w,h,5)
def swipe(A,w,h):
    inkstrip(A,w,h,11,True); y=A.yy/A.h; n=nz(A.h,int(A.w/20)+3,6*A.sc,3,77); n=cv2.resize(n,(A.w,A.h),interpolation=cv2.INTER_CUBIC); c=np.broadcast_to(np.array(GOLD["md"],np.float32),A.c.shape); c=mix(c,GOLD["li"],ss(.46,.56,n+(.5-y)*.35)); c=mix(c,GOLD["sh"],ss(.60,.72,(1-n)+(y-.5)*.5)*.75); A.c=c.astype(np.float32)
def banner(A,w,h):
    x=A.xx/A.w; y=A.yy/A.h; r=cv2.resize(nz(A.h,int(A.w/40)+3,7*A.sc,3,21),(A.w,A.h),interpolation=cv2.INTER_CUBIC); e=nz(A.h,A.w,30*A.sc,4,23); k=np.abs(x-.5)*2; a=ss(.12+.06*e,.15+.06*e,y)*ss(.12+.06*e,.15+.06*e,1-y)*ss(1.0,.62,k+(r-.5)*.6); A.stone(a*.95,24,lum=.95)
    for yy in(h*.215,h*.785): A.part(F(taper([(w*.17,yy),(w*.5,yy),(w*.83,yy)],.2,.2,mid=3.2)),GOLD,1.2,1.6,hat=0)
    for q in(-1,1): A.part(F(star(w/2+q*w*.345,h*.215,4,6,2)),GOLD,1.6,1.5,hat=0)
def slab(A,w,h):
    r=np.random.default_rng(12); w+=52; E=[(w-150,-10)]; y=0
    while y<h: y+=r.uniform(34,96); E.append((w-150+(y/h)*110*-1+r.uniform(-9,9)+20,y))
    o=poly([(-10,-10)]+E+[(-10,h+10)]); k=6; i=poly([(-10,-10)]+[(x-k,y) for x,y in E]+[(-10,h+10)]); m=A.m(F(o)); A.stone(m,33,lum=.95); A.a*=.97
    A.crack(w-112,-4,1.75,150,3.2,5); A.crack(w-226,h+4,-2.35,250,3.6,16); A.crack(w-190,h-190,2.6,120,2.4,21); A.cracks(A.m(F(i))); A.part(F(ring(o,i)),GOLD,3.6,2.6,gap=4); A.line(S(poly([(x-13,y) for x,y in E],False),1.2,False),al=1,col=(.62,.38,.12))
def pick(A,w,h): frame(A,w,h,26,4,True,cr=((w*.60,5,2.7,150,3.,5),),lum=.92); A.a*=.985
def tip(A,w,h): frame(A,w,h,16,3,True,cr=((w-20,h-24,-2.5,120,2,3),),lum=.85)
def track(A,w,h): o=poly([(4,h/2),(12,h/2-4),(w-12,h/2-4),(w-4,h/2),(w-12,h/2+4),(12,h/2+4)]); A.part(F(o),NAVY,1.5,2); A.line(S(o,1.1,False),al=1,col=(.62,.38,.12))
def trackf(A,w,h): A.part(F(poly([(4,h/2),(12,h/2-3),(w-12,h/2-3),(w-4,h/2),(w-12,h/2+3),(12,h/2+3)])),GOLD,2,0,hat=0)
def knob(A,w,h): A.part(F(star(w/2,h/2,8,w/2-3,w/2-9,-90)),GOLD,2,2,hat=0); A.part(F(circ(w/2,h/2,w/2-9)),EMBER,4,1.6,hat=0)
def box(A,w,h): frame(A,w,h,5,2.6,False,M=4)
def tick(A,w,h): A.part(F(star(w/2,h/2,4,w/2-6,4.6)),EMBER,3,1.8,hat=0)
def arrow(A,w,h): A.part(F(poly([(w-7,h/2),(9,6),(14,h/2),(9,h-6)])),GOLD,3,2,hat=0)
def halo(A,w,h,mt=EMBER):
    cx,cy=w/2,h*.62; E=lambda a,rx,ry:(cx+math.cos(math.radians(a))*rx,cy+math.sin(math.radians(a))*ry); el=lambda rx,ry:(lambda p:(p.addOval(skia.Rect.MakeXYWH(cx-rx,cy-ry,2*rx,2*ry)),p)[1])(skia.Path())
    for i in range(19): a=-180+i*10; r=1.42 if i%2==0 else 1.26; A.part(F(poly([E(a,70*r,19*r*1.25),E(a+3,72,20),E(a-3,72,20)])),mt,1.4,1.8,hat=0)
    A.part(F(ring(el(72,20),el(60,13.5))),mt,3.4,2.6,hat=0)
def halored(A,w,h): halo(A,w,h,dict(sh=(.62,.04,.04),md=(.93,.12,.08),li=(1,.34,.20),hi=(1,.72,.55)))
def lock(A,w,h):
    c=w/2
    for a in(0,90,180,270): m=skia.Matrix(); m.setRotate(a,c,c); p=poly([(c,5),(c+13,18),(c+8,21),(c,13),(c-8,21),(c-13,18)]); p.transform(m); A.part(F(p),EMBER,2,2.2,hat=0)
def vign(A,w,h): x=A.xx/A.w*2-1; y=A.yy/A.h*2-1; n=nz(A.h,A.w,70*A.sc,5,6); r=np.sqrt(np.abs(x)**2.6*.62+np.abs(y)**2.6*.62)+(n-.5)*.42; A.over((1,1,1),ss(.62,1.12,r))
def glow(A,w,h): r=np.hypot(A.xx/A.w*2-1,A.yy/A.h*2-1); A.over((1,1,1),ss(1,.0,r)**1.6)
def rule(A,w,h): A.part(F(taper([(4,h/2),(w*.4,h/2),(w-4,h/2)],2.6,.3,mid=2.6)),GOLD,1,1.4,hat=0); A.part(F(star(10,h/2,4,7,2.4)),GOLD,2,1.4,hat=0)
def title(A,w,h,txt="",size=60,x=8,mat=GOLD):
    f=skia.Font(skia.Typeface.MakeFromFile("C:/BattleOfGods/Art/fonts/ui/CantoraOne.ttf"),size); y=h/2+size*.34; A.part(lambda c,p:c.drawString(txt,x,y,f,p),mat,size*.055,size*.040+.8,rough=.34,hat=.45,gap=3.2)
def width(txt,size): return skia.Font(skia.Typeface.MakeFromFile("C:/BattleOfGods/Art/fonts/ui/CantoraOne.ttf"),size).measureText(txt)
FR=dict(f_slot=(slot,88,88),f_slotfr=(slotfr,88,88),f_ult=(ultbg,124,124),f_ultfr=(ultfr,124,124),f_hp=(hpfr,372,40),f_hpfill=(fill,372,40),f_sh=(shfr,300,28),f_shfill=(shfl,300,28),f_por=(portrait,132,132),f_clock=(clock,212,96),f_score=(score,112,70),f_scorer=(scorer,112,70),f_pip=(pip,30,34),f_pipout=(pipout,30,34),f_key=(key,34,34),f_keyw=(key,74,34),f_feed=(feed,420,44),f_swipe=(swipe,430,62),f_banner=(banner,1100,190),f_slab=(slab,860,1080),f_pick=(pick,1320,760),f_tip=(tip,400,560),f_track=(track,320,22),f_trackf=(trackf,320,22),f_knob=(knob,40,40),f_box=(box,36,36),f_tick=(tick,36,36),f_arrow=(arrow,28,34),f_halo=(halo,220,84),f_halored=(halored,220,84),f_lock=(lock,72,72),f_vign=(vign,480,270),f_glow=(glow,128,128),f_rule=(rule,420,20))
TT=dict(t_logo=("Battle of Gods",92),t_settings=("Settings",64),t_controls=("Controls",64),t_casts=("Pick your casts",56),t_won=("Round won",84),t_lost=("Round lost",84),t_chosen=("You are the Chosen",66),t_awake=("The statue is awake",66),t_match=("Match won",92),t_defeat=("Match lost",92),t_down=("You are down",66),t_score=("Scoreboard",56))
def one(n):
    if n in FR: d,w,h=FR[n]; big=w>700; sc=3 if big else 4; A=Art(w,h,sc,len(n)*7+3); d(A,w,h); A.save(n,sc/2)
    else: t,s=TT[n]; w=int(width(t,s)+18); w+=w%2; h=int(s*1.36)//2*2; A=Art(w,h,4,len(t)); title(A,w,h,t,s,9,RED if n in("t_lost","t_defeat","t_down") else GOLD); A.save(n,2)
    return n
if __name__=="__main__":
    L=sys.argv[1:] or list(FR)+list(TT)
    with ProcessPoolExecutor(8) as ex: list(ex.map(one,L))
    print("frames",len(L))
