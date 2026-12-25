"""Shared look for everything on screen: struck gold with three painted tones, ink edges that swell and thin, hatching in the shade, blue-black stone."""
import skia,numpy as np,cv2,math
from scipy import ndimage as nd
rng=np.random.default_rng(7)
def nz(h,w,cell,oct=4,seed=0):
    r=np.random.default_rng(seed); o=np.zeros((h,w),np.float32); a=1.;t=0
    for k in range(oct):
        c=max(cell/2**k,2); g=r.random((int(h/c)+3,int(w/c)+3)).astype(np.float32); o+=a*cv2.resize(g,None,fx=c,fy=c,interpolation=cv2.INTER_CUBIC)[:h,:w]; t+=a; a*=.55
    return np.clip(o/t,0,1)
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
mix=lambda a,b,m:a*(1-m[...,None])+np.asarray(b,np.float32)*m[...,None]
def P(d): return skia.Path() if d is None else skia.ParsePath.FromSVGString(d) if hasattr(skia,"ParsePath") else skia.Path()
def raster(draw,w,h,sc):
    """draw(canvas,paint) in design units -> coverage"""
    s=skia.Surface.MakeRaster(skia.ImageInfo.Make(w,h,skia.kRGBA_8888_ColorType,skia.kPremul_AlphaType)); c=s.getCanvas(); c.clear(0); c.scale(sc,sc); p=skia.Paint(AntiAlias=True,Color=skia.ColorWHITE); draw(c,p); return np.array(s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType),np.float32)[...,3]/255
def poly(pts,close=True):
    p=skia.Path(); p.moveTo(*pts[0]); [p.lineTo(*q) for q in pts[1:]]; close and p.close(); return p
def curve(pts,close=True,ten=.5):
    """smooth curve through points; a point with a third value 1 is a hard corner"""
    n=len(pts); q=[np.array(a[:2],float) for a in pts]; hard=[len(a)>2 and a[2] for a in pts]; p=skia.Path(); p.moveTo(*q[0])
    T=lambda i:np.zeros(2) if hard[i%n] or (not close and i in(0,n-1)) else (q[(i+1)%n]-q[(i-1)%n])*ten
    for i in range(n if close else n-1): a,b=q[i],q[(i+1)%n]; L=np.linalg.norm(b-a); f=lambda t:t*min(1,L/(np.linalg.norm(t)+1e-6)); c1=a+f(T(i))/1.8; c2=b-f(T(i+1))/1.8; p.cubicTo(*c1,*c2,*b)
    close and p.close(); return p
def taper(pts,w0,w1,n=40,mid=None):
    """a brush stroke along a smooth line, width w0 -> (mid) -> w1"""
    c=skia.PathMeasure(curve(pts,False),False); L=c.getLength(); A=[];B=[]
    for i in range(n+1):
        t=i/n; a,tg=c.getPosTan(L*t)[-2:] if isinstance(c.getPosTan(L*t),tuple) else (None,None); w=(w0+(w1-w0)*t) if mid is None else np.interp(t,[0,.5,1],[w0,mid,w1]); nx,ny=-tg.fY,tg.fX; A.append((a.fX+nx*w/2,a.fY+ny*w/2)); B.append((a.fX-nx*w/2,a.fY-ny*w/2))
    return poly(A+B[::-1])
def F(path): return lambda c,p:c.drawPath(path,p)
def S(path,w,cap=True):
    def d(c,p): p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(w); p.setStrokeCap(skia.Paint.kRound_Cap if cap else skia.Paint.kButt_Cap); p.setStrokeJoin(skia.Paint.kRound_Join if cap else skia.Paint.kMiter_Join); c.drawPath(path,p); p.setStyle(skia.Paint.kFill_Style)
    return d
def U(*ds): return lambda c,p:[d(c,p) for d in ds]
def circ(x,y,r): p=skia.Path(); p.addCircle(x,y,r); return p
GOLD=dict(sh=(.40,.185,.055),md=(.82,.525,.165),li=(1.,.80,.36),hi=(1.,.95,.72)); IVORY=dict(sh=(.50,.41,.40),md=(.86,.79,.70),li=(.985,.945,.865),hi=(1,1,.97))
FIRE=dict(sh=(.55,.09,.04),md=(.93,.30,.06),li=(1,.56,.12),hi=(1,.84,.42)); EMBER=dict(sh=(.90,.42,.08),md=(1,.72,.20),li=(1,.90,.48),hi=(1,1,.85)); ICE=dict(sh=(.10,.30,.50),md=(.33,.64,.82),li=(.66,.90,.97),hi=(.96,1,1)); BOLT=dict(sh=(.16,.30,.62),md=(.45,.68,.95),li=(.80,.93,1),hi=(1,1,1))
STONE=dict(sh=(.25,.20,.23),md=(.52,.44,.42),li=(.74,.66,.58),hi=(.92,.86,.76)); RED=dict(sh=(.30,.025,.035),md=(.66,.075,.065),li=(.88,.19,.12),hi=(1,.52,.34)); FOG=dict(sh=(.34,.29,.33),md=(.62,.55,.54),li=(.84,.78,.72),hi=(.97,.94,.88)); NAVY=dict(sh=(.035,.04,.085),md=(.075,.085,.16),li=(.14,.16,.27),hi=(.30,.34,.50)); JADE=dict(sh=(.05,.27,.25),md=(.16,.55,.47),li=(.45,.82,.66),hi=(.85,1,.90))
INK=np.array((.040,.026,.045),np.float32)
class Art:
    def __init__(s,w,h,sc,seed=1): s.w,s.h=int(w*sc),int(h*sc); s.sc=sc; s.c=np.zeros((s.h,s.w,3),np.float32); s.a=np.zeros((s.h,s.w),np.float32); s.seed=seed; s.yy,s.xx=np.mgrid[0:s.h,0:s.w].astype(np.float32); s.wob=nz(s.h,s.w,26*sc/4,3,seed+90)
    def over(s,col,al): col=np.broadcast_to(np.asarray(col,np.float32),s.c.shape); A=al+s.a*(1-al); s.c=np.where(A[...,None]>1e-4,(col*al[...,None]+s.c*(s.a*(1-al))[...,None])/np.maximum(A,1e-4)[...,None],s.c); s.a=A
    def m(s,d): return d if isinstance(d,np.ndarray) else raster(d,s.w,s.h,s.sc)
    def hatch(s,gap,ang=.95,w=.32):
        u=(s.xx*math.cos(ang)+s.yy*math.sin(ang))/s.sc/gap+(s.wob-.5)*.9; f=np.abs(u-np.round(u)); q=1.5/(gap*s.sc); return ss(w*.5+q*.5,w*.5-q*.5,f)
    def part(s,d,mat=GOLD,bev=3.,ink=2.2,hat=.55,rough=.5,flat=0.,gap=3.4,glow=None,light=(-.55,-.80)):
        m=s.m(d); sc=s.sc
        if glow: s.over(glow[0],np.clip(cv2.GaussianBlur(cv2.dilate(m,np.ones((3,3))),(0,0),glow[1]*sc)*glow[2],0,1)*(1-m*0))
        if ink>0: o=nd.distance_transform_edt(m<.5)/sc; W=ink*(.72+.75*s.wob); s.over(INK,np.maximum(np.clip((W-o)*sc+.5,0,1),m))
        di=nd.distance_transform_edt(m>.5)/sc; t=np.clip(di/bev,0,1); H=np.sqrt(1-(1-t)**2)*bev; H=cv2.GaussianBlur(H.astype(np.float32),(0,0),.45*sc); gy,gx=np.gradient(H*sc); n=1/np.sqrt(1+gx*gx+gy*gy); lam=(-gx*light[0]-gy*light[1])*n*.85+n*.42
        brush=nz(s.h,s.w,20*sc,4,s.seed+3)-.5; fine=nz(s.h,s.w,3.2*sc,2,s.seed+5)-.5; lam=lam+brush*.55*rough+fine*.22*rough-(s.yy/s.h-.5)*.18*(1-flat)
        e=.035; c=np.broadcast_to(np.array(mat["sh"],np.float32),s.c.shape).copy(); c=mix(c,mat["md"],ss(.20-e,.20+e,lam)); c=mix(c,mat["li"],ss(.58-e,.58+e,lam)); c=mix(c,mat["hi"],ss(.93-e,.93+e,lam)); c=c*(1+(brush*.22+fine*.16)*rough)[...,None]
        if hat>0: c=mix(c,INK*.6+np.array(mat["sh"])*.4,s.hatch(gap)*ss(.30,.10,lam)*hat*.9)
        s.over(np.clip(c,0,1),m); return m
    def line(s,d,w=0,al=.9,col=INK): s.over(col,s.m(d)*al)
    def stone(s,m,seed=0,cracks=0,base=NAVY,lum=1.):
        """blue-black painted stone with soft brush marks and fine hatching at the lower right"""
        n=nz(s.h,s.w,46*s.sc,5,seed+20); f=nz(s.h,s.w,7*s.sc,3,seed+21); sh=np.clip(.55-(s.xx/s.w*.35+s.yy/s.h*.65-.5)*.75+(n-.5)*1.3+(f-.5)*.35,0,1); c=mix(np.broadcast_to(np.array(base["sh"],np.float32),s.c.shape),base["md"],ss(.30,.42,sh)*.85); c=mix(c,base["li"],ss(.72,.86,sh)*.45); c=mix(c,INK,s.hatch(4.2,.95,.26)*ss(.42,.18,sh)*.55); s.over(np.clip(c*lum,0,1),m)
    def crack(s,x,y,ang,L,w=1.5,seed=0,depth=0):
        r=np.random.default_rng(seed); p=[(x,y)]; a=ang; n=max(4,int(L/6))
        for i in range(n):
            a=ang+r.normal(0,.62); q=(p[-1][0]+math.cos(a)*L/n,p[-1][1]+math.sin(a)*L/n); p.append(q)
            if depth<2 and r.random()<.28: s.crack(*q,a+r.choice((-1,1))*r.uniform(.6,1.1),L*(1-i/n)*.45,w*.62,int(r.integers(1e6)),depth+1)
        W=[w*(1-i/n)**.8*(.6+.8*r.random()) for i in range(n+1)]; pth=skia.Path()
        for i in range(n): d=np.subtract(p[i+1],p[i]); k=np.array((-d[1],d[0]))/(np.linalg.norm(d)+1e-6)/2; pth.addPath(poly([np.add(p[i],k*W[i]),np.add(p[i+1],k*W[i+1]),np.subtract(p[i+1],k*W[i+1]),np.subtract(p[i],k*W[i])]))
        s._cr=getattr(s,"_cr",[])+[pth]
    def cracks(s,clip):
        if not getattr(s,"_cr",0): return
        m=s.m(U(*[F(q) for q in s._cr]))*clip; o=nd.distance_transform_edt(m<.5)/s.sc; s.over(INK,np.clip((.9-o)*s.sc+.5,0,1)*clip*.9); l=nz(s.h,s.w,18*s.sc,3,s.seed+44); s.over(mix(np.broadcast_to(np.array(GOLD["md"],np.float32),s.c.shape),GOLD["li"],ss(.45,.6,l)),m); s._cr=[]
    def save(s,name,down=2):
        a=cv2.resize(s.a,None,fx=1/down,fy=1/down,interpolation=cv2.INTER_AREA); c=cv2.resize(s.c*s.a[...,None],None,fx=1/down,fy=1/down,interpolation=cv2.INTER_AREA)/np.maximum(a,1e-4)[...,None]
        ko=a<.004; idx=nd.distance_transform_edt(ko,return_distances=False,return_indices=True); c=c[idx[0],idx[1]]          # colour bleeds under the clear part so edges stay clean
        cv2.imwrite(f"C:/BattleOfGods/Art/ui/{name}.png",(np.dstack([c[...,::-1],a])*255+.5).clip(0,255).astype(np.uint8)); return np.dstack([c,a])
def plaque(x,y,w,h,r,inset=0):
    """rectangle whose corners are bitten out by a quarter circle: the shape every frame shares"""
    x+=inset;y+=inset;w-=2*inset;h-=2*inset;r=max(r+inset*.0,0); p=skia.Path(); q=skia.Path.ArcSize.kSmall_ArcSize; d=skia.PathDirection.kCCW; p.moveTo(x+r,y); p.lineTo(x+w-r,y); p.arcTo(r,r,0,q,d,x+w,y+r); p.lineTo(x+w,y+h-r); p.arcTo(r,r,0,q,d,x+w-r,y+h); p.lineTo(x+r,y+h); p.arcTo(r,r,0,q,d,x,y+h-r); p.lineTo(x,y+r); p.arcTo(r,r,0,q,d,x+r,y); p.close(); return p
