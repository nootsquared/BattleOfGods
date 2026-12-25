"""Paint the hero's gear. hero_paint.py gear|cloth|shield  -> T_Hero_<X>_{D,N,M}.png  M: R gold G steel B glow A cavity"""
import cv2, numpy as np, json, math, sys, random
sys.argv=[sys.argv[0],"tone"]+sys.argv[1:]; exec(open(r"C:\BattleOfGods\Art\scripts\paint.py").read().rsplit("globals()[",1)[0].replace('def kuwahara','def _k'))
HD=r"C:\BattleOfGods\Art\hero"+"\\"; TX=r"C:\BattleOfGods\Art\textures"+"\\"; WHAT=sys.argv[2]
def gb(x,s): return cv2.GaussianBlur(x,(0,0),s) if s>0 else x
def kuw(im,r):
    g=im[...,None] if im.ndim==2 else im; L=g.mean(2); k=r+1; best=None; out=np.zeros_like(g)
    for dy in(0,1):
        for dx in(0,1):
            an=(0 if dx else r,0 if dy else r); m=cv2.blur(g,(k,k),anchor=an).reshape(g.shape); v=cv2.blur(L*L,(k,k),anchor=an)-cv2.blur(L,(k,k),anchor=an)**2
            if best is None: best=v; out=m.copy()
            else: w=v<best; best=np.where(w,v,best); out[w]=m[w]
    return out if im.ndim==3 else out[...,0]
SRC={}
def src(n,w,h,scale,seed=0):
    """grayscale scan at a real-world scale, tiled over w x h px. scale = px per source tile"""
    k=(n,int(scale)); 
    if k not in SRC: SRC[k]=norm(cv2.resize(cv2.imread(S+n+".jpg",0),(int(scale),int(scale)),interpolation=cv2.INTER_AREA).astype(np.float32)/255)
    a=SRC[k]; r=random.Random(seed); a=np.roll(np.roll(a,r.randrange(a.shape[0]),0),r.randrange(a.shape[1]),1); return np.tile(a,(h//a.shape[0]+1,w//a.shape[1]+1))[:h,:w]
ST=[(0,(.118,.108,.132)),(.35,(.176,.165,.194)),(.68,(.248,.236,.268)),(1,(.37,.355,.385))]
AU=[(0,(.42,.235,.10)),(.33,(.615,.405,.155)),(.68,(.80,.585,.245)),(1,(.93,.79,.47))]
LE=[(0,(.185,.108,.075)),(.35,(.285,.172,.112)),(.7,(.385,.245,.158)),(1,(.51,.35,.225))]
CR=[(0,(.265,.030,.052)),(.35,(.415,.050,.068)),(.7,(.545,.085,.085)),(1,(.665,.160,.115))]
MB=[(0,(.62,.55,.53)),(.35,(.78,.71,.64)),(.62,(.88,.82,.73)),(1,(.97,.93,.85))]
class C:
    def __init__(s,wm,hm,ppm,seed=1,base="steel"):
        s.p=ppm; s.w=max(8,int(round(wm*ppm))); s.h=max(8,int(round(hm*ppm))); s.wm,s.hm=wm,hm; s.H=np.zeros((s.h,s.w),np.float32); s.g=np.zeros_like(s.H); s.e=np.zeros_like(s.H); s.mb=np.zeros_like(s.H); s.le=np.zeros_like(s.H); s.ink=np.zeros_like(s.H); s.seed=seed; s.base=base; s.r=random.Random(seed); s.x,s.y=np.meshgrid((np.arange(s.w)+.5)/ppm,(s.h-np.arange(s.h)-.5)/ppm)
    def mask(s,f,wrap=False):
        """draw anti-aliased in metres: f(canvas, to_px)"""
        q=3 if s.w*s.h<3.2e6 else 2; im=np.zeros((s.h*q,s.w*q),np.uint8); T=lambda x,y,o=0:(int(round((x+o)*s.p*q)),int(round((s.hm-y)*s.p*q)))
        for o in((-s.wm,0,s.wm) if wrap else(0,)): f(im,lambda x,y,o=o:T(x,y,o),s.p*q)
        return cv2.resize(im,(s.w,s.h),interpolation=cv2.INTER_AREA).astype(np.float32)/255
    def gold(s,m,h=.0008,bev=.0006): s.g=np.maximum(s.g*(1-m),m) if False else np.maximum(s.g,m); s.H+=gb(m,bev*s.p)*h
    def groove(s,m,d=.0006): s.H-=gb(m,.0002*s.p)*d; s.ink=np.maximum(s.ink,m)
    def edge(s,w,sides="tblr"):
        d=np.full_like(s.H,9.); 
        if "b" in sides: d=np.minimum(d,s.y)
        if "t" in sides: d=np.minimum(d,s.hm-s.y)
        if "l" in sides: d=np.minimum(d,s.x)
        if "r" in sides: d=np.minimum(d,s.wm-s.x)
        return d
    def trim(s,w,sides="tblr",key=True,cell=None):
        d=s.edge(w,sides); aa=1/s.p; m=np.clip((w-d)/aa+.5,0,1); s.gold(m,.0009); s.groove(np.clip(1-np.abs(d-w-.0006)/(.0006),0,1),.0009)
        if key:
            a,b=w*.20,w*.80; cell=cell or (b-a)*1.15; along=np.where(np.minimum(s.y,s.hm-s.y)<=np.minimum(s.x if "l" in sides else 9,s.wm-s.x if "r" in sides else 9),s.x,s.y); n=max(1,round((s.wm)/cell)); cu=s.wm/n; u=(along/cu)%1*8; v=(d-a)/(b-a)*7
            K=np.array([[1]*8,[1]+[0]*7,[1,0,1,1,1,1,1,0],[1,0,1,0,0,0,1,0],[1,0,1,1,1,0,1,0],[1,0,0,0,0,0,1,0],[1,1,1,1,1,1,1,0]],np.float32); K=np.repeat(np.repeat(K,8,0),8,1); mp=cv2.remap(K,(u*8-.5).astype(np.float32),(v*8-.5).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP); inside=((v>0)&(v<7)).astype(np.float32); cut=(1-mp)*inside; s.H-=gb(cut,.0002*s.p)*.0011; s.ink=np.maximum(s.ink,cut*.62)
    def beads(s,d0,sides,r=.0024,gap=.0085):
        d=s.edge(0,sides); al=np.where(np.minimum(s.y,s.hm-s.y)<np.minimum(s.x if "l" in sides else 9,s.wm-s.x if "r" in sides else 9),s.x,s.y); n=max(1,round(s.wm/gap)); g=s.wm/n; q=np.hypot(((al/g)%1-.5)*g,d-d0); m=np.clip((r-q)*s.p+.5,0,1); s.g=np.maximum(s.g,m); s.H+=np.sqrt(np.clip(1-(q/r)**2,0,1))*r*.6; s.ink=np.maximum(s.ink,np.clip(1-np.abs(q-r*1.12)/(.0004),0,1)*.8)
    def sun(s,cx,cy,R,n=16,r0=.50,ring=True,wrap=False):
        def f(im,T,k):
            for i in range(n):
                a=2*math.pi*i/n+math.pi/2; L=R*(1 if i%2==0 else .76); t=np.array([math.cos(a),math.sin(a)]); q=np.array([-t[1],t[0]]); w=R*(.105 if i%2==0 else .07); P=[t*R*r0-q*w,t*L,t*R*r0+q*w]; cv2.fillPoly(im,[np.array([T(cx+p[0],cy+p[1]) for p in P],np.int32)],255,cv2.LINE_AA)
        m=s.mask(f,wrap); s.gold(m,.0016,.0011)
        if ring:
            q=np.hypot(s.x-cx,s.y-cy); m2=np.clip((R*.055-np.abs(q-R*.40))*s.p+.5,0,1); s.gold(m2,.0014,.0009); m3=np.clip((R*.24-q)*s.p+.5,0,1); s.gold(m3,.0012,.0010); s.H+=np.sqrt(np.clip(1-(q/(R*.24))**2,0,1))*.0016
    def laurel(s,cx,cy,W,Ht,n=12,L=.020,both=True,wrap=False,cols=1.):
        lt=np.zeros_like(s.H)
        def spray(sg):
            for i in range(n):
                t=i/(n-1); x=cx+sg*W*(.12+.88*math.sin(t*1.75)); y=cy+Ht*t; a=math.atan2(Ht,sg*W*.88*1.75*math.cos(t*1.75)); yield t,x,y,a
        def leafs(side):
            def f(im,T,k):
                for sg in((-1,1) if both else(1,)):
                    for t,x,y,a in spray(sg):
                        b=a+side*.62; d=np.array([math.cos(b),math.sin(b)]); q=np.array([-d[1],d[0]]); l=L*(1-.35*t); c=np.array([x,y]); P=[c,c+d*l*.35+q*l*.20,c+d*l*.72+q*l*.14,c+d*l,c+d*l*.72-q*l*.14,c+d*l*.35-q*l*.20]; cv2.fillPoly(im,[np.array([T(*p) for p in P],np.int32)],255,cv2.LINE_AA)
            return f
        for sd in(-1,1): m=s.mask(leafs(sd),wrap); s.gold(m,.0011,.0008)
        def st(im,T,k):
            for sg in((-1,1) if both else(1,)): cv2.polylines(im,[np.array([T(x,y) for _,x,y,_ in spray(sg)],np.int32)],False,255,max(1,int(.0016*k)),cv2.LINE_AA)
        s.gold(s.mask(st,wrap),.0007,.0005)
    def cracks(s,starts,glow=.35,wid=.0021,L=.16,wrap=False,fill=True):
        """brittle fracture, straight snaps and hard kinks, filled with gold"""
        seg=[]
        def walk(x,y,a,w,left,dep):
            while left>0 and w>.0003:
                l=s.r.uniform(.006,.020)*(1 if dep==0 else .7); a+=s.r.choice((-1,1))*s.r.uniform(.12,.75); nx,ny=x+math.cos(a)*l,y+math.sin(a)*l; w2=max(.0003,w*s.r.uniform(.55,1.35)*(left/L)**.12 if left>.03 else w*.6); seg.append((x,y,nx,ny,w,w2)); 
                if s.r.random()<.34 and dep<3: walk(nx,ny,a+s.r.choice((-1,1))*s.r.uniform(.5,1.25),w2*.62,left*s.r.uniform(.25,.5),dep+1)
                x,y,w=nx,ny,min(w2,wid*1.3); left-=l; a+=(s_a-a)*.35
        for x,y,a,l in starts: s_a=a; walk(x,y,a,wid,l,0)
        def f(im,T,k):
            for x,y,nx,ny,w,w2 in seg:
                d=np.array([nx-x,ny-y]); q=np.array([-d[1],d[0]])/(np.hypot(*d)+1e-9); P=[(x+q[0]*w/2,y+q[1]*w/2),(nx+q[0]*w2/2,ny+q[1]*w2/2),(nx-q[0]*w2/2,ny-q[1]*w2/2),(x-q[0]*w/2,y-q[1]*w/2)]; cv2.fillPoly(im,[np.array([T(*p) for p in P],np.int32)],255,cv2.LINE_AA); cv2.line(im,T(x,y),T(nx,ny),255,1,cv2.LINE_AA)
        m=s.mask(f,wrap); rim=np.clip(gb(m,.0009*s.p)*2.4,0,1)*(1-m); s.ink=np.maximum(s.ink,rim*.85); s.H-=gb(np.maximum(m,rim*.6),.0003*s.p)*.0009; s.H+=gb(m,.0002*s.p)*.0011; s.g=np.maximum(s.g,m); s.e=np.maximum(s.e,m*glow); s.crk=m; return m
    def rivet(s,pts,r=.0042):
        for x,y in pts: q=np.hypot(s.x-x,s.y-y); m=np.clip((r-q)*s.p+.5,0,1); s.g=np.maximum(s.g,m); s.H+=np.sqrt(np.clip(1-(q/r)**2,0,1))*r*.55; s.ink=np.maximum(s.ink,np.clip(1-np.abs(q-r*1.1)/.0006,0,1)*.9)
    def stitch(s,d0,sides,L=.0065,w=.0011):
        d=s.edge(0,sides); al=np.where(np.minimum(s.y,s.hm-s.y)<np.minimum(s.x if "l" in sides else 9,s.wm-s.x if "r" in sides else 9),s.x,s.y); f=(al/L)%1; m=np.clip((w/2-np.abs(d-d0))*s.p+.5,0,1)*(f<.62); s.groove(np.clip((w*1.6-np.abs(d-d0))*s.p,0,1)*.5,.0005); s.H+=gb(m.astype(np.float32),.0002*s.p)*.0007; s.th=np.maximum(getattr(s,"th",0*s.H),m)
    def done(s):
        p=s.p; w,h=s.w,s.h; sd=s.seed; k=p/3400
        big=src("Marble020_d",w,h,2300*k,sd); med=src("Rock030_d",w,h,1500*k,sd+1); scr=src("Metal034_d",w,h,1700*k,sd+2); lin=src("rough_linen_h",w,h,900*k,sd+3); lth=src("Rock051_h",w,h,700*k,sd+4)
        def tn(x,n=4,sft=.25): x=kuw(kuw(x,max(2,int(9*k))),max(2,int(6*k))); return .72*steps(x,n,sft)+.28*x
        hh=gb(s.H,.5); cav=np.clip((gb(hh,.0016*p)-hh)/.0005,0,1); top=np.clip((hh-gb(hh,.0011*p))/.00045,0,1)
        gx=cv2.Sobel(gb(hh,.0006*p),cv2.CV_32F,1,0,ksize=3)*p/8; gy=cv2.Sobel(gb(hh,.0006*p),cv2.CV_32F,0,1,ksize=3)*p/8                                               # light painted into the carving, from above
        lit=np.clip(gy*1.5+gx*-.35,-1,1)
        if s.base=="steel": x=tn(np.clip(.44+.42*(norm(.5*med+.3*big+.2*scr)-.5),0,1),5,.4); col=ramp(np.clip(x+lit*.20,0,1),ST); sc=norm(lines(scr,9),92,99.8); col=mix(col,(.52,.50,.56),.42*sc); ww=.0
        elif s.base=="leather": x=tn(norm(.45*big+.35*lth+.2*med)*.92+.02); col=ramp(np.clip(x+lit*.22,0,1),LE); s.H+=(kuw(lth,3)-.5)*.00022
        elif s.base=="cloth": rs_=np.random.RandomState(sd); th_=gb(rs_.rand(h,w).astype(np.float32),.7); th_=cv2.blur(th_,(1,max(3,int(70*k)))); th_=norm(th_); x=tn(np.clip(.47+.30*(norm(gb(big,14*k))-.5)+.16*(med-.5)+.26*(cv2.blur(th_,(3,1))-.5),0,1),5,.5); col=ramp(np.clip(x+(lin-.5)*.16,0,1),CR); s.H+=(lin-.5)*.00022
        elif s.base=="black": x=tn(norm(.5*big+.5*med)); col=ramp(x*.5,ST)
        elif s.base=="marble": 
            a=norm(src("Marble001_d",w,h,1500*k,sd)); x=tn(norm(.6*a+.4*big)); col=ramp(x,MB); v=norm(gb(lines(src("Marble012_d",w,h,1900*k,sd),23),1.2),60,99.6); col=mix(col,(.45,.39,.46),.5*np.clip(v*1.5-.35,0,1))
        if s.le.max()>0: x=tn(norm(.5*big+.5*med)*.9); col=col*(1-s.le[...,None])+ramp(np.clip(x+lit*.2,0,1),LE)*s.le[...,None]
        if s.mb.max()>0:
            a=norm(src("Marble001_d",w,h,1300*k,sd)); x=tn(norm(.6*a+.4*big)); mc=ramp(np.clip(x+lit*.15,0,1),MB); v=norm(gb(lines(src("Marble012_d",w,h,1500*k,sd),23),1.2),60,99.6); mc=mix(mc,(.45,.39,.46),.55*np.clip(v*1.5-.35,0,1)); col=col*(1-s.mb[...,None])+mc*s.mb[...,None]
        gx_=tn(norm(.55*med+.45*big)*.55+.30,4,.18); wear=np.clip(norm(med,60,99.5)*1.6-.7,0,1)*.35; gc=ramp(np.clip(gx_+lit*.55+top*.22-cav*.22,0,1),AU); gc=mix(gc,(.33,.17,.10),wear); col=col*(1-s.g[...,None])+gc*s.g[...,None]
        if s.base!="cloth": 
            nogold=1-s.g; hl=dict(steel=(.60,.58,.64),leather=(.66,.48,.32),marble=(1,.98,.93),black=(.4,.4,.45))[s.base]; col=mix(col,hl,.62*top*nogold*np.clip(med*1.5-.1,0,1)); col=mix(col,(.055,.030,.045),np.clip(cav*.55*np.clip(med+.45,0,1),0,1))
        if hasattr(s,"th"): col=mix(col,(.70,.55,.33),s.th*.9)
        col=mix(col,(.060,.028,.042),np.clip(s.ink,0,1)*.88)
        dust=getattr(s,"dust",None)
        if dust is not None: d=np.clip(dust*(.35+1.1*med)+(big-.55)*.5*dust,0,1); d=steps(d,3,.5); col=mix(col,(.66,.50,.34),.52*d*(1-.5*s.g))
        N_=gb(s.H,.6); nx=-cv2.Sobel(N_,cv2.CV_32F,1,0,ksize=3)*p/8; ny=cv2.Sobel(N_,cv2.CV_32F,0,1,ksize=3)*p/8; nz_=np.ones_like(nx); l=np.sqrt(nx*nx+ny*ny+1); nm=np.dstack([nz_/l,-ny/l,nx/l]).astype(np.float32)*.5+.5                       # BGR, green down for Unreal
        st=np.clip(1-s.g-s.le-s.mb,0,1) if s.base=="steel" else 0*s.g; M=np.dstack([np.clip(s.e,0,1),st,s.g,np.clip(1-cav*.7-s.ink*.6,0,1)]); return np.clip(col,0,1),nm,M
def u8(x): return (x*255+.5).clip(0,255).astype(np.uint8)
def pack(tiles,size,pad=10):
    """shelves, tallest first; returns ppm, rects(px)"""
    lo,hi=400.,9000.
    def tr(p):
        X=Y=sh=pad; R={}; sh=0
        for n,(w,h) in sorted(tiles.items(),key=lambda t:-t[1][1]):
            W,H=int(round(w*p)),int(round(h*p))
            if W+2*pad>size: return None
            if X+W+pad>size: X=pad; Y+=sh+pad; sh=0
            if Y+H+pad>size: return None
            R[n]=(X,Y,W,H); X+=W+pad; sh=max(sh,H)
        return R
    for _ in range(40):
        m=(lo+hi)/2
        if tr(m): lo=m
        else: hi=m
    return lo,tr(lo)
def atlas(name,tiles,size,fn):
    ppm,R=pack(tiles,size); print(name,"px per m",round(ppm)); D_=np.zeros((size,size,3),np.uint8); N_=np.zeros((size,size,3),np.uint8); N_[:]=(255,128,128); M_=np.zeros((size,size,4),np.uint8); M_[...,3]=255; e=8
    for n,(x,y,w,h) in R.items():
        c=C(tiles[n][0],tiles[n][1],ppm,seed=abs(hash(n))%97 if False else sum(map(ord,n))); fn(n,c); d,nm,m=c.done()
        for A,a in((D_,d),(N_,nm),(M_,m)): a=cv2.resize(u8(a),(w,h),interpolation=cv2.INTER_AREA) if a.shape[:2]!=(h,w) else u8(a); q=cv2.copyMakeBorder(a,e,e,e,e,cv2.BORDER_REPLICATE); y0,x0=max(0,y-e),max(0,x-e); y1,x1=min(size,y+h+e),min(size,x+w+e); A[y0:y1,x0:x1]=q[y0-(y-e):y0-(y-e)+y1-y0,x0-(x-e):x0-(x-e)+x1-x0]
    json.dump({n:[r[0]/size,1-(r[1]+r[3])/size,r[2]/size,r[3]/size] for n,r in R.items()},open(HD+f"rect_{name}.json","w")); cv2.imwrite(TX+f"T_Hero_{name}_D.png",D_); cv2.imwrite(TX+f"T_Hero_{name}_N.png",N_); cv2.imwrite(TX+f"T_Hero_{name}_M.png",M_)
pi=math.pi
def gear(n,c):
    W,H=c.wm,c.hm
    if n=="cuirass":
        c.trim(.0165,"tb"); c.beads(.0225,"tb",.0020,.0075); f=W/2
        c.sun(f,H*.585,.062,16); c.laurel(f,H*.33,.105,.125,13,.023); 
        c.cracks([(f-.17,H*.97,-1.9,.24),(f+.215,H*.42,2.5,.15),(f+.09,H*.10,1.2,.12),(f-.23,H*.16,1.0,.12),(W*.06,H*.8,-1.2,.25),(W*.93,H*.5,-2.2,.22),(W*.16,H*.25,.9,.15)],.30,.0024)
    elif n in("pauldron","lame"):
        c.trim(.0122 if n=="pauldron" else .0122,"tblr",key=True)
        if n=="pauldron": c.sun(W/2,H*.40,.044,16); c.cracks([(W*.20,H*.85,-1.0,.10),(W*.84,H*.25,1.9,.10)],.30,.0019)
        else: c.rivet([(W*.09,H*.5),(W*.91,H*.5)],.0036); c.cracks([(W*.33,H*.8,-.6,.07),(W*.72,H*.3,.8,.06)],.30,.0015)
    elif n=="greave":
        c.trim(.0122,"tblr"); c.sun(W/2,H*.80,.030,12); c.laurel(W/2,H*.14,.050,.15,11,.018); c.cracks([(W*.18,H*.62,-1.2,.13),(W*.85,H*.36,1.8,.11)],.30,.0018)
    elif n=="knee": c.trim(.0105,"tblr",key=False); c.sun(W/2,H*.52,.040,16); c.beads(.0150,"tblr",.0017,.0065)
    elif n=="tasset": c.trim(.0112,"tblr"); c.laurel(W/2,H*.18,.070,.055,9,.017); c.cracks([(W*.12,H*.75,-.7,.07)],.3,.0015)
    elif n=="vamplate": c.trim(.0084,"tblr",key=False); c.beads(.0118,"tblr",.0014,.0054); c.sun(W/2,H*.56,.020,12); c.laurel(W/2,H*.10,.034,.050,8,.0125); c.cracks([(W*.15,H*.8,-.8,.05)],.4,.0012)
    elif n in("ptA","ptB"):
        c.base="leather"; c.stitch(.0045,"tblr"); m=np.clip((.062-c.y)*c.p+.5,0,1); c.gold(m,.0012); c.groove(np.clip(1-np.abs(c.y-.0632)/.0008,0,1),.0008)
        if n=="ptA": c.sun(W/2,.036,.017,12); c.rivet([(W/2,y) for y in np.arange(.092,H-.03,.034)],.0062)
        else: c.laurel(W/2,.012,.014,.040,6,.0105); c.rivet([(W/2+s*.010,y) for y in np.arange(.090,H-.03,.034) for s in(-1,1)],.0040)
    elif n=="belt":
        c.base="leather"; c.trim(.0050,"tb",key=False); a,b=.016,H-.016; d=np.abs(c.y-H/2); 
        nk=max(1,round(W/.034)); u=(c.x/W*nk)%1*8; v=(c.y-a)/(b-a)*7; K=np.array([[1]*8,[1]+[0]*7,[1,0,1,1,1,1,1,0],[1,0,1,0,0,0,1,0],[1,0,1,1,1,0,1,0],[1,0,0,0,0,0,1,0],[1,1,1,1,1,1,1,0]],np.float32); K=np.repeat(np.repeat(K,8,0),8,1); mp=cv2.remap(K,(u*8-.5).astype(np.float32),(v*8-.5).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)*((v>0)&(v<7)); c.gold(mp.astype(np.float32),.0011); c.stitch(.0090,"tb")
    elif n=="strap": c.base="leather"; c.stitch(.0040,"tblr"); c.rivet([(W*.12,H/2),(W*.88,H/2)],.0040)
    elif n in("boot","foot","sole"):
        c.base="leather"
        if n=="boot": c.trim(.0090,"t",key=False); c.stitch(.0140,"t"); c.stitch(.0060,"b"); c.dust=np.clip(1-c.y/.20,0,1)*.9
        elif n=="foot":
            c.base="steel"; T0=H*.70; c.le=np.clip((T0-c.y)*c.p,0,1).astype(np.float32); c.dust=np.full_like(c.H,.55); t=c.y/H; m=np.clip((.0055-np.abs(c.y-T0))*c.p+.5,0,1); c.gold(m,.0012); c.groove(np.clip(1-np.abs(np.abs(c.y-T0)-.0062)/.0006,0,1),.0008); c.cracks([(W*.30,H*.74,1.2,.08),(W*.66,H*.76,1.9,.07)],.3,.0014)
            for yy in(.36,.52): m=np.clip((.0085-np.abs(c.y-H*yy))*c.p+.5,0,1); c.H+=gb(m,.0009*c.p)*.0024; c.ink=np.maximum(c.ink,np.clip(1-np.abs(np.abs(c.y-H*yy)-.0091)/.0007,0,1)); c.rivet([(W*u,H*yy) for u in(.13,.37)],.0036)
        else: c.base="black"; c.dust=np.full_like(c.H,1.)
    elif n=="bracer":
        c.base="leather"; c.trim(.0082,"tb"); c.stitch(.0118,"tb")
        for y in(.30,.70): m=np.clip((.0075-np.abs(c.y-H*y))*c.p+.5,0,1); c.H+=gb(m,.0008*c.p)*.0018; c.ink=np.maximum(c.ink,np.clip(1-np.abs(np.abs(c.y-H*y)-.0080)/.0006,0,1)); c.rivet([(W*u,H*y) for u in(.38,.45,.55,.62)],.0028)
    elif n=="gauntlet":
        c.trim(.0095,"tb"); c.cracks([(W*u,H*.04,1.57+s*.12,H*1.05) for u,s in((.06,1),(.25,-1),(.40,1),(.62,-1),(.80,1),(.93,-1))],.95,.0022,H)
    elif n in("handplate","fingerplate"):
        c.g[:]=1; e_=.0056 if n=="handplate" else .0024; c.groove(np.clip(1-np.abs(c.edge(0,"tblr")-e_-.0007)/.0006,0,1),.0006)
        if n=="handplate": c.sun(W/2,H*.42,.0255,16,.62,False); c.cracks([(W*.5,H*.75,1.2,.04),(W*.25,H*.6,2.4,.035),(W*.75,H*.6,.7,.035)],1.,.0013,.04)
        else: c.cracks([(W*.5,H*.06,1.6,H*.9)],1.,.0008,H*.9)
    elif n=="emblem":
        q=np.hypot(c.x-W/2,c.y-H/2)/(W/2); c.g[:]=1; m=np.clip((.775-q)*c.p*W/2,0,1); c.g=np.maximum(c.g*(1-m),0*m); c.sun(W/2,H/2,W/2*.74,16); c.beads(9,"t"); a=np.arctan2(c.y-H/2,c.x-W/2); nb=36; bb=np.hypot(((a/(2*pi)*nb)%1-.5)*2*pi/nb*.885*W/2,(q-.885)*W/2); r=W*.022; c.H+=np.sqrt(np.clip(1-(bb/r)**2,0,1))*r*.6; c.ink=np.maximum(c.ink,np.clip(1-np.abs(bb-r)/.0005,0,1)*.7); c.groove(np.clip(1-np.abs(q-.79)*W/2/.0006,0,1))
    elif n=="gem":
        q=np.hypot(c.x-W/2,c.y-H/2)/(W/2); c.g[:]=1; m=np.clip((.70-q)*c.p*W/2,0,1); c.e=m; c.ink=np.maximum(c.ink,np.clip(1-np.abs(q-.73)*W/2/.0006,0,1))
def cloth(n,c):
    c.base="cloth"; W,H=c.wm,c.hm
    if n=="cape":
        c.trim(.034,"b"); c.trim(.0075,"lr",key=False); c.stitch(.0405,"b"); c.stitch(.0125,"lr"); d=np.clip(1-np.abs(c.y-.056)/.0022,0,1); c.gold(np.clip(d*2,0,1),.0004); cx,cy=W/2,H*.60; c.sun(cx,cy,.150,24,.50); c.laurel(cx,cy-.285,.185,.20,15,.040); c.dust=np.clip(1-c.y/.24,0,1)**1.4*.85
    elif n=="skirt": c.trim(.020,"b"); c.stitch(.0245,"b"); c.dust=np.clip(1-c.y/.10,0,1)*.4
    elif n=="mantle": c.trim(.0060,"b",key=False); c.stitch(.0105,"b")
    # worn gold thread
    r=norm(src("Rock030_d",c.w,c.h,1100*c.p/3400,7),70,99.5); c.g*=1-np.clip(r*1.5-.6,0,1)*.75; c.e*=0
T=json.load(open(HD+"tiles.json"))
if WHAT=="gear": atlas("Gear",{k:v[:2] for k,v in T.items() if v[2]=="Gear"},4096,gear)
if WHAT=="cloth": atlas("Cloth",{k:v[:2] for k,v in T.items() if v[2]!="Gear"},4096,cloth)
if WHAT=="shield":
    R=.43; c=C(2*R,2*R,4096/(2*R),3); q=np.hypot(c.x-R,c.y-R)/R; a=np.arctan2(c.x-R,c.y-R); g=np.zeros_like(q)
    px=lambda m:np.clip(m*R*c.p+.5,0,1); ann=lambda r0,r1:px(q-r0)*px(r1-q); mb=ann(.445,.665); c.mb=mb.copy()
    c.g=np.maximum.reduce([ann(.915,2),ann(.665,.702),ann(.410,.446),px(.206-q)*px(q-.112)])
    for n,ph,r1,r0,w0 in((8,.5,.665,.18,.33),(8,0,.89,.18,.40)):
        ray=1-np.abs(((a*n/(2*pi)+ph)%1)-.5)*2; wid=np.where(q<r1,(1-(q-r0)/(r1-r0))*np.minimum(1,w0/np.maximum(q,.01)),0); d=(wid-ray)*q*pi/n; m=px(d)*(q>r0); c.g=np.maximum(c.g,m); c.mb*=1-m; c.ink=np.maximum(c.ink,np.clip(1-np.abs(d*R+.0011)/.0011,0,1)*(q>.2)*(q<r1+.01)); c.H-=np.clip(1-ray*q*pi/n*R/.0012,0,1)*m*.0007
    for r_ in(.915,.702,.665,.446,.410,.206,.112): c.ink=np.maximum(c.ink,np.clip(1-np.abs(q-r_)*R/.0011,0,1)*(1-c.g*.0))
    # Greek key round the rim, laurel round the steel ring, script of small strokes on the marble edge
    n=64; u=(a/(2*pi)*n)%1*8; v=(q-.932)/(.985-.932)*7; K=np.array([[1]*8,[1]+[0]*7,[1,0,1,1,1,1,1,0],[1,0,1,0,0,0,1,0],[1,0,1,1,1,0,1,0],[1,0,0,0,0,0,1,0],[1,1,1,1,1,1,1,0]],np.float32); K=np.repeat(np.repeat(K,8,0),8,1); mp=cv2.remap(K,(u*8-.5).astype(np.float32),(v*8-.5).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP); ins=((v>0)&(v<7)); cut=(1-mp)*ins; c.H-=gb(cut.astype(np.float32),1)*.0012; c.ink=np.maximum(c.ink,cut*.6)
    def leaves(side):
        def f(im,T,k):
            nl=22
            for s8 in range(8):
                a0=2*pi*(s8+.5)/8
                for sg in(-1,1):
                    for i in range(7):
                        t=(i+.35)/7; an=a0+sg*(1-t)*.335; r=.80*R; p=np.array([math.sin(an),math.cos(an)])*r; tg=np.array([math.cos(an),-math.sin(an)])*-sg; b=math.atan2(tg[1],tg[0])+side*.60; d=np.array([math.cos(b),math.sin(b)]); qn=np.array([-d[1],d[0]]); l=.030*(1-.2*t); P=[p,p+d*l*.35+qn*l*.21,p+d*l*.72+qn*l*.15,p+d*l,p+d*l*.72-qn*l*.15,p+d*l*.35-qn*l*.21]; cv2.fillPoly(im,[np.array([T(R+x[0],R+x[1]) for x in P],np.int32)],255,cv2.LINE_AA)
        return f
    for s in(-1,1): m=c.mask(leaves(s))*(1-c.g)*ann(.71,.90); c.g=np.maximum(c.g,m); c.H+=gb(m,3)*.0013
    keep=c.g.copy(); c.cracks([(R+math.sin(t)*R*.46,R+math.cos(t)*R*.46,pi/2-t+o,.12) for t,o in((.25,.3),(1.15,-.5),(1.9,.6),(2.7,-.2),(3.5,.5),(4.35,-.6),(5.0,.2),(5.8,-.4))]+[(R+math.sin(t)*R*.72,R+math.cos(t)*R*.72,pi/2-t+.6,.09) for t in(.9,2.4,4.0,5.5)],.75,.0030)
    gem=px(.112-q); c.e=np.maximum(c.e*(1-keep),gem); c.g*=1-gem*0
    b=np.hypot(((a/(2*pi)*24)%1-.5)*2*pi/24*.16*R,(q-.16)*R); c.H+=np.sqrt(np.clip(1-(b/.006)**2,0,1))*.003; c.ink=np.maximum(c.ink,np.clip(1-np.abs(b-.0066)/.0008,0,1)*.8)
    d,nm,m=c.done(); cv2.imwrite(TX+"T_Hero_Shield_D.png",u8(d)); cv2.imwrite(TX+"T_Hero_Shield_N.png",u8(nm)); cv2.imwrite(TX+"T_Hero_Shield_M.png",u8(m)); print("shield ok")
