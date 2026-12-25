"""The god-shield. Step 'draw' (system python): carve + paint maps. Step 'mesh' (Blender): build the shape from the carved height."""
import sys,math,numpy as np
HD=r"C:\BattleOfGods\Art\hero"+"\\"; W_,H_=.74,1.10; pi=math.pi
OUT=[(0,.500),(.050,.468),(.105,.442),(.165,.424),(.235,.412),(.318,.412),(.3215,.330),(.3215,.240),(.3185,.150),(.312,.060),(.302,-.030),(.291,-.100),(.309,-.110),(.296,-.170),(.268,-.250),(.226,-.330),(.168,-.408),(.098,-.478),(0,-.550)]
def full(P): return P+[(-x,y) for x,y in P[::-1] if x>0]
def catm(P,n=14):
    P=[np.array(p,float) for p in P]; P=[2*P[0]-P[1]]+P+[2*P[-1]-P[-2]]; o=[]
    for i in range(1,len(P)-2):
        for t in np.linspace(0,1,n,endpoint=False): a,b,c,d=P[i-1:i+3]; o.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
    return o+[P[-2]]
def ribbon(P,w0,w1): 
    Q=np.array(catm(P)); T=np.gradient(Q,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True); N=np.stack([-T[:,1],T[:,0]],1); w=np.linspace(w0,w1,len(Q))[:,None]/2; return np.concatenate([Q+N*w,(Q-N*w)[::-1]]),Q,T,N
if "draw" in sys.argv:
    K=[a for a in sys.argv]; sys.argv=["x","none"]; exec(open(r"C:\BattleOfGods\Art\scripts\hero_paint.py").read().split("pi=math.pi\ndef gear")[0]); pi=math.pi
    ppm=4096/H_; c=C(W_,H_,ppm,5); X=c.x-W_/2; Y=c.y-H_/2; base=np.zeros_like(c.H); zone=np.zeros(c.H.shape,np.uint8)
    def poly(P,mir=True,cut=None):
        q=2; im=np.zeros((c.h*q,c.w*q),np.uint8)
        for s in((1,-1) if mir else(1,)): cv2.fillPoly(im,[np.array([[(s*x+W_/2)*ppm*q,(H_/2-y)*ppm*q] for x,y in P],np.int32)],255,cv2.LINE_AA)
        m=cv2.resize(im,(c.w,c.h),interpolation=cv2.INTER_AREA).astype(np.float32)/255; return m
    def dist(m): return cv2.distanceTransform((m>.5).astype(np.uint8),cv2.DIST_L2,5)/ppm
    def layer(m,lift,bev,hgt,zn,ink=.0016,roof=None,rep=True):
        """lay a carved part on top. bevelled edge, or a roof ridge when roof is a slope"""
        global base; d=dist(m); h=lift+(np.minimum(d*roof,hgt) if roof else hgt*np.clip(d/bev,0,1)); on=m>.5; base=np.where(on,h,base) if rep else np.where(on,np.maximum(base,h),base); zone[on]=zn; c.ink=np.where(on,0,c.ink); e=np.clip(1-(np.abs(dist(1-m)+d)-0)/ink,0,1); c.ink=np.maximum(c.ink,e*1.0)
    o=poly(full(OUT),False); O=o>.5
    zone[:]=2; base[:]=.004                                                                     # 2 marble, 1 gold, 4 bronze, 0 steel, 3 light, 5 blade light
    # lower field: bronze sheet around the sword
    fld=[(0,.17),(.10,.15),(.20,.155),(.33,.175),(.33,.030),(.255,.012),(.205,-.020),(.172,-.070),(.150,-.135),(.130,-.215),(.108,-.300),(.085,-.390),(.06,-.47),(0,-.52)]
    layer(poly(catm(fld[3:],10)+[(0,.17)]+fld[1:3]),.006,.004,.005,4)
    band=[(.325,.105),(.262,.082),(.205,.045),(.163,-.010),(.137,-.080),(.118,-.165),(.097,-.255),(.075,-.345),(.055,-.430)]; R,Q,T,N=ribbon(band,.056,.034)
    layer(poly(R),.0125,.003,.003,1,.0014); R2,_,_,_=ribbon(band,.041,.021); layer(poly(R2),.0055,.002,.0008,0,.0014)
    ed,_,_,_=ribbon([(.33,.037),(.262,.021),(.212,-.013),(.180,-.066),(.158,-.133),(.138,-.213),(.116,-.298),(.093,-.388),(.066,-.47)],.013,.010); layer(poly(ed),.011,.004,.005,1,.0014)
    # trims on the upper marble
    for P,w in(([(.170,.44),(.092,.345),(.136,.262)],.0105),([(.112,.303),(.30,.352)],.0095)):
        for a,b in zip(P[:-1],P[1:]):
            a,b=np.array(a),np.array(b); t=(b-a)/np.linalg.norm(b-a); n=np.array([-t[1],t[0]]); a=a-t*w/2; b=b+t*w/2; layer(poly([a+n*w/2,b+n*w/2,b-n*w/2,a-n*w/2]),.007,.003,.004,1,.0014)
    # wings, three rows of feathers, back row first
    def feather(r,t,w,lift): 
        r,t=np.array(r),np.array(t); d=t-r; L=np.linalg.norm(d); d/=L; n=np.array([-d[1],d[0]]); P=[r+n*w*.35,r+d*L*.45+n*w*.52+n*.004,r+d*L*.82+n*w*.42+n*.003,t+n*w*.10,r+d*L*.95-n*w*.30,r+d*L*.72-n*w*.56,r+d*L*.35-n*w*.55,r-n*w*.4]; layer(poly(catm(P+[P[0]],8)),lift,.0,.0052,1,.0015,roof=.62)
        s=np.array([r+d*L*.1,t-d*L*.10]); m=poly([s[0]+n*.0006,s[1]+n*.0003,s[1]-n*.0003,s[0]-n*.0006]); c.ink=np.maximum(c.ink,m*.55)
    rt=lambda t:(np.array([.060,.062])*(1-t)+np.array([.150,.212])*t); nf=8
    tip1=[(.106,.030),(.141,.047),(.176,.068),(.209,.094),(.239,.124),(.264,.157),(.284,.194),(.298,.236)]
    for i in range(nf): feather(rt(i/(nf-1)),tip1[i],.030,.013+.0005*i)
    for i in range(7): t=i/6; a=rt(t*.95+.03); b=np.array(tip1[0])*(1-t)+np.array(tip1[-1])*t+np.array([.020*math.sin(t*pi),-.022*math.sin(t*pi)]); feather(a,a+(b-a)*(.56+.05*t),.026,.0185+.0005*i)
    for i in range(6): t=i/5; a=rt(t*.92+.05); b=np.array(tip1[0])*(1-t)+np.array(tip1[-1])*t; feather(a,a+(b-a)*(.29+.05*t),.024,.0235+.0005*i)
    lead=catm([(.030,.088),(.062,.092),(.086,.120),(.104,.168),(.128,.212)],10)+catm([(.128,.212),(.190,.232),(.255,.250),(.302,.272)],10)[1:]+catm([(.302,.272),(.250,.231),(.190,.211),(.146,.190),(.121,.140),(.098,.094),(.070,.068),(.034,.062)],10)[1:]; layer(poly(lead),.028,.0,.0075,1,.0018,roof=.80)
    # sword of light, crown spear, gem
    layer(poly([(0,.075),(.050,.040),(.056,.006),(.040,-.040),(.031,-.130),(0,-.430)]),.016,.005,.007,1,.0020); layer(poly([(0,.05),(.034,.012),(.027,-.045),(.0195,-.130),(0,-.392)]),.018,.0,.012,5,.0014,roof=.55)
    layer(poly([(0,.352),(.014,.306),(.043,.272),(.046,.250),(.030,.258),(.026,.262),(.021,.235),(.026,.195),(.050,.160),(0,.10)]),.017,.0,.011,1,.0020,roof=.70)
    layer(poly([(0,.232),(.066,.112),(0,-.028)]),.024,.006,.009,1,.0022); layer(poly([(0,.202),(.0465,.112),(0,.008)]),.027,.0,.016,3,.0016,roof=.50)
    # frame, keystone, point, side cleats
    d=dist(o); fr=((d<.037)&O).astype(np.float32); layer(fr,.016,.0045,.0085,1,.0022); g=np.clip(1-np.abs(d-.0285)/.0009,0,1)*O; c.ink=np.maximum(c.ink,g*.75); base-=g*.0012
    for s in(1,-1):
        cl=[(.330,-.086),(.262,-.098),(.236,-.128),(.232,-.176),(.250,-.215),(.330,-.215)]
    layer(poly(cl)*o,.021,.005,.0085,1,.0022)
    layer(poly([(0,.52),(.082,.475),(.068,.398),(0,.342)])*o,.022,.005,.008,1,.0022); layer(poly([(0,.476),(.043,.446),(.036,.408),(0,.378)]),.030,.0,.016,1,.0014,roof=.75)
    layer(poly([(0,-.56),(.118,-.468),(.064,-.424),(0,-.330)])*o,.022,.005,.008,1,.0022); layer(poly([(0,-.520),(.060,-.462),(.034,-.432),(0,-.372)]),.030,.0,.020,1,.0014,roof=.80)
    for x,y in((.150,.411),(.262,.394),(.3035,.290),(.3015,.170),(.292,.040),(.266,-.156),(.246,-.262),(.196,-.348),(.140,-.408)):
        for s in(1,-1): q=np.hypot(X-s*x,Y-y); r=.0085; base+=np.sqrt(np.clip(1-(q/r)**2,0,1))*r*.55; c.ink=np.maximum(c.ink,np.clip(1-np.abs(q-r*1.08)/.0011,0,1))
    # runes: strokes cut along the band, no two alike
    ST_=[((0,-1),(0,1)),((0,1),(.8,.35)),((.8,.35),(0,-.1)),((0,.1),(.8,.9)),((0,-.1),(.8,-.9)),((-.7,.5),(.7,-.5)),((-.7,-.5),(0,0)),((.7,1),(-.5,0)),((-.5,0),(.7,-1)),((-.6,1),(.6,1)),((.7,-1),(.7,1)),((-.7,-1),(-.7,.2)),((-.7,.2),(.7,-.2))]
    GL=[(0,1,2),(0,3,4),(7,8),(0,5),(10,11,12),(0,3),(7,8,5),(0,9,4),(11,6,1),(10,5,11),(0,1,4),(9,0,6),(3,4,0,5),(7,8,9)]; ru=np.zeros_like(c.H); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]
    for s in(1,-1):
        for i in range(17):
            a=.050+i*.0335; j=np.searchsorted(L,a); 
            if j>=len(Q)-8: break
            w=(.041+(.021-.041)*j/len(Q)); hh=w*.29; ang=np.array([T[j][0],T[j][1]]); up=-ang if ang[1]<0 else ang; sd=np.array([up[1],-up[0]]); p0=Q[j]
            for k in GL[(i*5+(3 if s<0 else 0))%len(GL)]:
                A,B=[p0+sd*q[0]*hh*.75+up*q[1]*hh for q in ST_[k]]; dv=B-A; t=dv/np.linalg.norm(dv); n=np.array([-t[1],t[0]]); h=.00125; im=np.zeros((c.h,c.w),np.uint8); pts=[A-t*h+n*h,A-t*h-n*h,B+t*h*.4-n*h*.5,B+t*h*.4+n*h*.5]; cv2.fillPoly(im,[np.array([[(s*x+W_/2)*ppm*16,(H_/2-y)*ppm*16] for x,y in pts],np.int32)],255,cv2.LINE_AA,4); ru=np.maximum(ru,im.astype(np.float32)/255)
    base-=ru*.0012; mb=(zone==2).astype(np.float32); c.H[:]=0; r=c.r; ck=[]
    for s in(1,-1): ck+=[(W_/2+s*.05,H_/2+.30,1.57-s*.7,.10),(W_/2+s*.20,H_/2+.29,1.2,.09),(W_/2+s*.245,H_/2-.02,-1.5-s*.2,.11),(W_/2+s*.20,H_/2-.16,-1.2,.10),(W_/2+s*.27,H_/2+.36,3.3 if s>0 else .1,.08)]
    keep=c.ink.copy(); c.g[:]=0; c.cracks(ck,.45,.0021,.1); ckm=c.crk*mb; c.ink=np.where(mb>.5,np.maximum(keep,c.ink),keep); c.H*=mb
    zsm=lambda k:gb((zone==k).astype(np.float32),.6); c.mb=gb(mb,.6); c.g=np.clip(zsm(1)+zsm(4)+zsm(3)+zsm(5)+ckm,0,1); c.e=np.zeros_like(c.H); detail=c.H.copy(); c.H=c.H+base; brz=zsm(4)
    big=gb(np.where(O,base,.016),.0030*ppm); np.savez_compressed(HD+"shield_h.npz",h=big[::4,::4].astype('f4'))
    d_,nm,m=c.done(); d_=d_*(1-brz[...,None]*.40)*(1-brz[...,None]*np.array((.10,.05,0),np.float32))
    # light: gem star, blade, runes and the glow they throw on the metal
    gm,bl=zsm(3),zsm(5); q=np.hypot(X,(Y-.105)*.62); fac=.5+.5*np.sign(X)*np.where(Y>.112,1,-1); gx=np.clip(1.10-q/.052+.16*fac+.10*(src("Marble020_d",c.w,c.h,900,2)-.5),0,1); star=np.clip(1-np.abs(X)/.0022*(.25+np.abs(Y-.105)/.05),0,1)+np.clip(1-np.abs(Y-.105)/.0022*(.25+np.abs(X)/.03),0,1)
    LG=[(0,(.72,.36,.06)),(.35,(.97,.66,.16)),(.7,(1,.88,.46)),(1,(1,.985,.86))]; gc=ramp(np.clip(steps(gx,5,.4)*.7+.3*gx+star*.6,0,1),LG); bx=np.clip(.92+(Y)*1.75-.22*(X>0)+.12*(src("Marble020_d",c.w,c.h,700,4)-.5),0,1); bc=ramp(steps(bx,5,.4)*.6+.4*bx,LG)
    inkk=(1-np.clip(c.ink,0,1)*.9)[...,None]; d_=d_*(1-gm[...,None])+gc*inkk*gm[...,None]; d_=d_*(1-bl[...,None])+bc*inkk*bl[...,None]; rg=np.clip(gb(ru,16)*2.6,0,1)*(1-ru); d_=mix(d_,(.62,.36,.09),.75*rg*zsm(0)); d_=mix(d_,(1,.86,.42),ru); hal=np.exp(-((X/.10)**2+((Y-.10)/.15)**2)); d_=np.clip(d_+np.array((.05,.16,.24),np.float32)*(hal*(1-gm))[...,None]*.55,0,1)
    m[...,0]=np.clip(gm*(.55+.45*gx)+bl*(.25+.65*bx)+ru*.95+rg*.10*zsm(0)+ckm*.35,0,1); m[...,1]=zsm(0); m[...,2]*=1-gm-bl if False else 1
    hd=c.H-gb(np.where(O,base,.016),.0030*ppm); hd=gb(hd,.9); sx=-cv2.Sobel(hd,cv2.CV_32F,1,0,ksize=3)*ppm/8; sy=cv2.Sobel(hd,cv2.CV_32F,0,1,ksize=3)*ppm/8; l=np.sqrt(sx*sx+sy*sy+1); nm=np.dstack([1/l,-sy/l,sx/l])*.5+.5
    for A,n,v in((d_,"D",None),(nm.astype(np.float32),"N",(1,.5,.5)),(m,"M",None)): cv2.imwrite(TX+f"T_Hero_Shield_{n}.png",cv2.resize(u8(A),(2048,4096),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_PNG_COMPRESSION,2])
    print("shield painted")
else:
    sys.path.insert(0,r"C:\BattleOfGods\Art\scripts"); from hero_kit import *
    bpy.ops.wm.read_factory_settings(use_empty=True); hm=np.load(HD+"shield_h.npz")["h"]; ho,wo=hm.shape
    P=np.array(full(OUT)); P=P[:-1] if np.allclose(P[0],P[-1]) else P; Q=[]
    for i in range(len(P)): a,b=P[i],P[(i+1)%len(P)]; n=max(2,int(round(np.linalg.norm(b-a)/.0062))); Q+=[a+(b-a)*t for t in np.linspace(0,1,n,endpoint=False)]
    Q=np.array(Q); m=len(Q); bow=lambda x,y:-.078*(1-(x/.32)**2)-.030*(1-(y/.55)**2)
    def hs(x,y): fx=np.clip((x+W_/2)/W_*wo-.5,0,wo-1.01); fy=np.clip((H_/2-y)/H_*ho-.5,0,ho-1.01); i,j=fy.astype(int),fx.astype(int); a,b=fy-i,fx-j; return (hm[i,j]*(1-a)+hm[i+1,j]*a)*(1-b)+(hm[i,j+1]*(1-a)+hm[i+1,j+1]*a)*b
    nr=78; V=[[0,bow(0,0)-hs(np.zeros(1),np.zeros(1))[0],0]]; UV=[(.5,.5)]; uvf=lambda q:np.stack([q[:,0]/W_+.5,q[:,1]/H_+.5],1)
    for r in np.linspace(0,1,nr+1)[1:]: q=Q*r; V+=np.stack([q[:,0],bow(q[:,0],q[:,1])-hs(q[:,0],q[:,1]),q[:,1]],1).tolist(); UV+=uvf(q*.998).tolist()
    F=[(0,1+j,1+(j+1)%m) for j in range(m)]+[(1+i*m+j,1+(i+1)*m+j,1+(i+1)*m+(j+1)%m,1+i*m+(j+1)%m) for i in range(nr-1) for j in range(m)]; pv=1+(nr-1)*m
    for off,ins in((.0,.0),(.010,.0),(.012,.030)): b=len(V); q=Q*(1-ins); V+=np.stack([q[:,0],bow(q[:,0],q[:,1])+off,q[:,1]],1).tolist(); UV+=uvf(Q*(.985-ins)).tolist(); F+=[(pv+j,b+j,b+(j+1)%m,pv+(j+1)%m) for j in range(m)]; pv=b
    vv=np.array(V); f=F[len(F)//3]; nn=np.cross(vv[f[1]]-vv[f[0]],vv[f[2]]-vv[f[0]]); F=[g[::-1] for g in F] if nn[1]>0 else F; add("SM_Shield",V,F,UV,(W_,H_),"Shield")
    VB=[[0,bow(0,0)+.006,0]]; UB=[(.5,.5)]
    q0=Q[::3]; k=len(q0)
    for r in np.linspace(0,.975,22)[1:]: q=q0*r; VB+=np.stack([q[:,0],bow(q[:,0],q[:,1])+.006,q[:,1]],1).tolist(); UB+=(q+.5).tolist()
    FB=[(0,1+j,1+(j+1)%k) for j in range(k)]+[(1+i*k+j,1+(i+1)*k+j,1+(i+1)*k+(j+1)%k,1+i*k+(j+1)%k) for i in range(20) for j in range(k)]; vv=np.array(VB); f=FB[5]; nn=np.cross(vv[f[1]]-vv[f[0]],vv[f[2]]-vv[f[0]]); FB=[g[::-1] for g in FB] if nn[1]<0 else FB; add("shield_back",VB,FB,np.clip(UB,0,1).tolist(),(1,1),"ShieldBack")
    G=[]                                                                                          # forearm runs across: loop near the elbow, grip near the hand
    for t in np.linspace(0,1,24): y=bow(.10,0)+.004+.135*math.sin(t*pi)**.75; z=(t-.5)*.16; G.append([(.105+q*.0275,y,z) for q in np.linspace(-1,1,6)])
    shell("shield_loop",np.array(G),False,.005,.006,out=(0,1,0),mat="ShieldBack"); shell("shield_grip",tubepath([(-.135,bow(.13,0)+.004+.100*math.sin(t*pi)**.5,(t-.5)*.15) for t in np.linspace(0,1,24)],.0115,12).copy(),True,0,mat="ShieldBack")
    for o in PIECES:
        mm=bpy.data.materials.get(o["mat"]) or bpy.data.materials.new(o["mat"]); mm.diffuse_color=(.5,.45,.4,1) if o["mat"]=="Shield" else (.2,.11,.06,1); o.data.materials.append(mm)
    bpy.ops.wm.save_as_mainfile(filepath=H+"shield.blend"); print("shield tris",sum(len(p.vertices)-2 for o in PIECES for p in o.data.polygons))
