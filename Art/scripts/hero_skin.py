"""Paint skin, eyes, undersuit from the baked 3D position of every texel -> T_Hero_Skin_{D,N,M}.png"""
import sys; PART=sys.argv[1]; exec(open(r"C:\BattleOfGods\Art\scripts\hero_paint.py").read().split("pi=math.pi\ndef gear")[0].replace('sys.argv=[sys.argv[0],"tone"]+sys.argv[1:]','sys.argv=["x","tone","none"]')); pi=math.pi
Z=4096; load=lambda n:np.load(HD+f"bake_{n}.npy",mmap_mode="r"); Pf,Nf,AO,PT,TN=[load(k) for k in("pos","nrm","ao","pt","tn")]
MJ={k:np.array([r[3] for r in v['m'][:3]]) for k,v in json.load(open(HD+"manny_bones.json")).items()}
def scar(x,z,n):
    """centre line, half width and strength of the scar at each height; it skips the eye itself, as a blade glancing off brow and cheekbone would"""
    Z=[1.600,1.609,1.618,1.633,1.641,1.652,1.660,1.670,1.692,1.700,1.710,1.719,1.728]; X=[.0585,.0560,.0562,.0525,.0530,.0478,.0482,.0445,.0385,.0372,.0322,.0318,.0275]; W=[0,.0009,.0010,.0013,.0014,.0021,.0024,.0013,.0011,.0017,.0020,.0012,0]
    c=np.interp(z,Z,X)+(n-.5)*.0016; w=np.interp(z,Z,W)*(.80+.5*n); g=np.clip(np.maximum((z-1.6905)/.002,(1.6715-z)/.002),0,1); return c,w,g
import hero_jaw
def hairs(P,mask,ok,every=11,seed=3):
    """short single beard hairs, each drawn along the face: down and a little back, never two alike"""
    rg=np.random.default_rng(seed); h,w=mask.shape; Y,X=np.nonzero((mask>.12)&ok); im=np.zeros((h,w),np.uint8)
    if not len(Y): return im.astype(np.float32)
    n=len(Y)//every; i=rg.integers(0,len(Y),n); keep=rg.random(n)<mask[Y[i],X[i]]**1.3; i=i[keep]; yy=np.clip(Y[i],2,h-3); xx=np.clip(X[i],2,w-3)
    du=(P[yy,xx+2]-P[yy,xx-2])/4; dv=(P[yy+2,xx]-P[yy-2,xx])/4; g=np.stack([np.sign(P[yy,xx,0])*rg.normal(.05,.22,len(yy)),rg.normal(.42,.16,len(yy)),-np.ones(len(yy))],1); L=rg.uniform(.0011,.0024,len(yy)); g=g/np.linalg.norm(g,axis=1)[:,None]*L[:,None]
    a=(du*du).sum(1); b=(du*dv).sum(1); c=(dv*dv).sum(1); e=(du*g).sum(1); f=(dv*g).sum(1); dt=a*c-b*b+1e-18; U=(c*e-b*f)/dt; V=(a*f-b*e)/dt; r=np.hypot(U,V); good=(r<26)&(r>1)
    for x0,y0,u,v,q in zip(xx[good],yy[good],U[good],V[good],rg.integers(90,256,good.sum())): cv2.line(im,(int(x0*8),int(y0*8)),(int((x0+u)*8),int((y0+v)*8)),int(q),1,cv2.LINE_AA,3)
    return im.astype(np.float32)/255
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
SK=[(0,(.400,.190,.155)),(.28,(.620,.365,.280)),(.55,(.770,.525,.405)),(.80,(.865,.655,.515)),(1,(.930,.765,.635))]
CL=[(0,(.062,.050,.075)),(.4,(.112,.096,.128)),(.75,(.170,.150,.185)),(1,(.250,.222,.255))]
D_=np.zeros((Z,Z,3),np.float32); H_=np.zeros((Z,Z),np.float32); G_=np.zeros((Z,Z),np.float32); E_=np.zeros((Z,Z),np.float32); I_=np.zeros((Z,Z),np.float32); S_=np.zeros((Z,Z),np.float32)
def noise3(P,f,seed):
    """smooth value noise in space, so seams between sheets match"""
    q=P*f+seed*17.31; i=np.floor(q).astype(np.int64); t=(q-i).astype(np.float32); t=t*t*(3-2*t); o=np.zeros(P.shape[:-1],np.float32)
    for c in range(8):
        b=np.array([c&1,c>>1&1,c>>2&1]); k=i+b; h=(k[...,0]*73856093^k[...,1]*19349663^k[...,2]*83492791^seed*2654435761)&0xffffffff; h=(h*2246822519&0xffffffff); h^=h>>13; h=(h*3266489917&0xffffffff)/4294967295.; w=np.prod(np.where(b==1,t,1-t),-1); o+=w*h
    return o
def fbm(P,f,n,s): a=.5; o=0; k=0
def fb(P,f,n,s):
    o=np.zeros(P.shape[:-1],np.float32); a=1; k=0
    for j in range(n): o+=a*noise3(P,f*2.03**j,s+j); k+=a; a*=.55
    return np.clip((o/k-.5)*1.7+.5,0,1)
def tile(x,y,s): return slice(Z-(y+s)*512,Z-y*512),slice(x*512,(x+s)*512)
def grow(im,ok,n=5):
    """push colour outwards past island edges"""
    k=ok.astype(np.float32)
    for r in(3,7,15):
        w=cv2.blur(k,(r,r)); f=cv2.blur(im*(k[...,None] if im.ndim==3 else k),(r,r))/np.maximum(w,1e-5)[...,None] if im.ndim==3 else cv2.blur(im*k,(r,r))/np.maximum(w,1e-5); m=(k<.5)&(w>1e-4); im=np.where(m[...,None] if im.ndim==3 else m,f,im); k=np.where(w>1e-4,1,k).astype(np.float32)
    return im
def painterly(t,r,k=.62): t=kuw(kuw(t,r),max(2,r*2//3)); return k*steps(t,5,.35 if k>.5 else .55)+(1-k)*t
def region(sl,kind,side=1,scale=1.):
    P=np.array(Pf[sl],np.float32); N=np.array(Nf[sl],np.float32); AO_=np.array(AO[sl],np.float32); PT_=np.array(PT[sl],np.float32); ok=np.abs(P).sum(2)>1e-6; ao=np.where(ok,AO_,1); pt=np.where(ok&(PT_>.01),PT_,.5); x,y,z=P[...,0],P[...,1],P[...,2]; n1=fb(P,38,4,1); n2=fb(P,150,3,5); n3=fb(P,620,2,9); H=np.zeros_like(x); G=np.zeros_like(x); E=np.zeros_like(x); I=np.zeros_like(x); head=kind=="head"
    cur=np.clip((gb(pt,2)-.5)*(9 if head else 6),-1,1); r=max(3,int(9*scale))
    if kind in("head","arm","hand"):
        aos=np.clip(ao,0,1)
        if head: occ=(ao<.52)&(z>1.655)&(((z>1.70)&(y>-.150))|(y>-.075)); nb=((np.abs(np.abs(x)-.0345)<.033)&(y<-.110)&(z<1.716)); isl=np.zeros_like(ok); isl[60:560,1490:1880]=True; occ&=~nb&~isl; w=ok.astype(np.float32); hm=gb(occ.astype(np.float32)*w,13)/np.maximum(gb(w,13),.02); lowz=np.interp(y,[-.066,-.058,-.050,-.040,-.030,.008,.020,.034,.050,.075],[1.691,1.670,1.664,1.690,1.712,1.712,1.690,1.640,1.612,1.606]); sidem=ss(-.010,.026,z-lowz+.006*(n2-.5))*ss(-.005,.004,y+.006*(n1-.5)-np.interp(z,[1.690,1.705,1.720,1.735,1.750],[-.078,-.099,-.115,-.127,-.137]))*ss(.040,.050,np.abs(x))*~isl; azd=np.degrees(np.arctan2(np.abs(x),-(y+.035))); ln=np.interp(azd,[0,20,38,48,56,66,84,104,118,140,160,180],[1.758,1.759,1.752,1.742,1.727,1.720,1.717,1.708,1.694,1.672,1.662,1.660]); dp=np.interp(azd,[0,50,62,75,100,118,140,180],[.004,.005,.010,.026,.036,.040,.036,.030]); fd=np.clip((z-ln+dp+.005*(n2-.5))/dp,0,1)**1.25*~isl; hm=np.maximum(np.minimum(hm,.25+fd)*(fd>0),np.maximum(fd*.72,sidem*.60)); aos=np.where((hm>.02)|nb,1.,aos)
        t=.53+.17*N[...,2]*(1 if not head else .75)+.30*cur-.32*(1-aos)+.085*(n1-.5)+.050*(n2-.5)
        t=painterly(np.clip(np.where(ok,t,.55),0,1).astype(np.float32),r,.34); col=ramp(np.clip(t,0,1),SK)
        def tint(c,m): 
            nonlocal col; col=mix(col,c,np.clip(m,0,1)[...,None] if False else np.clip(m,0,1))
        if head:
            ax=np.abs(x); fr=ss(-.075,-.120,y)
            ck=np.exp(-(((ax-.043)/.021)**2+((z-1.648)/.017)**2))*fr; ns=np.exp(-((ax/.016)**2+((z-1.648)/.012)**2))*ss(-.150,-.172,y); er=isl*1.; fn=.65+.7*(n2-.3)
            tint((.78,.335,.25),.22*ck*fn); tint((.76,.33,.24),.20*ns*fn); tint((.72,.30,.215),.30*er)
            tint((.90,.70,.50),.18*fr*ss(1.700,1.715,z)*(1-ss(1.75,1.77,z)))                                  # warm light on the forehead
            sj=z-hero_jaw.edge(y); tint((.300,.180,.150),.42*np.clip(ss(.0005,-.006,sj)*ss(-.040,-.010,sj)*ss(-.040,-.060,y),0,1)); tint((.80,.56,.45),.16*np.exp(-((sj-.005)/.004)**2)*ss(-.045,-.065,y))   # shade under the jaw, light along the bone
            jaw=ss(1.628,1.600,z)*ss(1.530,1.560,z)*ss(-.035,-.085,y);  jaw=jaw*(1-ss(1.6135,1.6165,z)*ss(.034,.026,ax)); tint((.36,.245,.205),.26*np.clip(jaw,0,1)*(.75+.5*n3))
            bd=ss(1.640,1.606,z+.10*np.maximum(0,ax-.03)*0)*ss(1.545,1.566,z)*ss(-.044,-.062,y)*ss(-.0075,.0005,z-hero_jaw.edge(y))*ss(.012,.030,ax+.9*np.maximum(0,1.590-z)+.0*ax)+.9*np.exp(-(((z-1.578)/.012)**2+(ax/.020)**2))*fr; bd*=1-ss(1.600,1.606,z)*ss(.040,.031,ax+.35*np.maximum(0,1.612-z)); cx,sw,sg=scar(x,z,n2); near_=(x>0)*fr; bd*=1-near_*np.clip(1.6-np.abs(x-cx)/.0026,0,1)*sg*(sw>1e-5); bd=np.clip(bd*(.55+.9*n2),0,1); hs=noise3(np.dstack([x*2100,y*2100,z*1300]),1.,71); tint((.40,.270,.225),bd*.26); tint((.120,.075,.058),hairs(P,bd,ok)*.62)   # two days of stubble
            sock=np.exp(-(((ax-.0345)/.022)**2+((z-1.6795)/.0125)**2))*fr; tint((.50,.245,.205),.26*sock)
            # mouth
            mz=1.6080-.0016*(ax/.029)**2+.0008*np.cos(ax/.029*pi*1.5); top=mz+.0098*np.clip(1-(ax/.0275)**1.9,0,1)-.0021*np.exp(-(ax/.0042)**2); bot=mz-.0112*np.clip(1-(ax/.0245)**2.4,0,1); f2=(y<-.135); aa=.00045
            up=ss(-aa,aa,top-z)*ss(-aa,aa,z-mz)*f2*(ax<.029); lo=ss(-aa,aa,mz-z)*ss(-aa,aa,z-bot)*f2*(ax<.0265); st=.5+.5*np.sin(x*2600+6*n2)
            tint((.535,.225,.190),.58*up); tint((.665,.315,.260),.46*lo); tint((.84,.52,.42),.30*lo*np.exp(-((z-(mz-.0050))/.0016)**2-(ax/.012)**2)); tint((.42,.16,.14),.05*(up+lo)*(st>.72))
            tint((.115,.035,.040),.92*np.clip(1-np.abs(z-mz)/(.00060*(1-.35*ax/.029)),0,1)**.6*ss(.0262,.0225,ax)*f2); tint((.42,.19,.15),.50*np.exp(-((z-bot+.0022)/.0013)**2)*(ax<.016)*f2)
            nost=(aos<.42)*(np.abs(z-1.634)<.012)*(ax<.020)*(y<-.13); tint((.16,.05,.045),.85*gb(nost.astype(np.float32),2))
            # lids: dark wet line where skin meets the eyeball
            for sx in(1,-1):
                c=np.array([sx*.03435,-.14613,1.68181]); d=np.linalg.norm(P-c,axis=2)-.01380; nr=(np.abs(x-c[0])<.0175)&(np.abs(z-c[2])<.013)&(y<-.135); u=(z>1.6815-.0); tint((.105,.040,.038),nr*np.clip(1-(d-.0002)/.0014,0,1)*np.where(u,.95,.45)); tint((.66,.33,.27),nr*(~u)*np.exp(-((d-.0021)/.0010)**2)*.22)
            fold=np.clip(-cur*1.7-.45,0,1)*fr; tint((.30,.115,.095),.60*fold)
            br=np.exp(-(((ax-.0355)/.0205)**4+((z-1.7005)/.0042)**2))*fr*(1-near_*np.clip(1.5-np.abs(x-cx)/.0022,0,1)); tint((.20,.10,.07),.60*br)
            q=np.abs(x-cx)/np.maximum(sw,1e-5); on=near_*(sw>1e-5)                                                                 # one old battle scar: brow, past the eye, down the cheek
            tint((.62,.27,.20),.42*on*np.clip(1.9-q,0,1)*sg); tint((.36,.135,.105),.70*on*np.exp(-((q-1.05)/.30)**2)*sg); tint((.93,.70,.60),.92*on*np.clip((.86-q)/.25,0,1)*sg)
            ks=on*np.clip(1-np.abs(((z*1000+x*300+40*n2*.05)%6.2)-3.1)/.42,0,1)*(q<.9); tint((.62,.27,.21),.60*ks*sg)                  # the pinch marks across it
            scH=on*(np.clip(1.15-q,0,1)*.00055-.00022*np.exp(-((q-1.25)/.3)**2))*sg
            # shaved sides and scalp: strokes that follow the head
            a=np.arctan2(y+.035,x); stv=fb(np.dstack([a*55,z*42+a*6,0*a]),1.,2,21); dots=(noise3(np.dstack([a*230,z*330,0*a]),1.,31)>.55).astype(np.float32); m=np.clip(hm*1.9-.02,0,1); full=ss(.45,.85,hm); tint((.165,.095,.070),np.clip(m*(.40+.60*dots),0,1)*.92); tint((.070,.040,.032),full*.93); tint((.150,.085,.055),full*(stv>.62)*.55); G_scalp=full
        if kind=="hand":
            kn=np.clip(cur*1.5-.25,0,1); tint((.76,.37,.27),.40*kn); tint((.34,.14,.11),.45*np.clip(-cur*1.8-.35,0,1))
        if kind=="arm": tint((.34,.145,.115),.40*np.clip(-cur*2-.3,0,1)); tint((.90,.70,.53),.30*np.clip(N[...,2]*1.2-.35,0,1)*(n2>.45))
        H=(n3-.5)*.00005+(scH if head else 0); S=np.ones_like(x)
    if kind in("cloth","glove"):
        h,w=x.shape; lin=src("rough_linen_h",w,h,430,3); med=src("Rock030_d",w,h,700,4); RA=CL if kind=="cloth" else [(a,(c[0]*.86,c[1]*.82,c[2]*.80)) for a,c in LE]
        fold=np.clip((gb(pt,2)-.5)*9,-1,1); t=.42+.24*N[...,2]+.34*fold-.30*(1-np.clip(ao,0,1))+.24*(n1-.5)+.14*(n2-.5); t=painterly(np.clip(np.where(ok,t,.45),0,1).astype(np.float32),max(3,r//2)); col=ramp(np.clip(t+(lin-.5)*(.16 if kind=="cloth" else .05),0,1),RA); H=(lin-.5)*(.00025 if kind=="cloth" else .00008); I=.55*np.clip(-fold*2-.7,0,1); S=np.zeros_like(x)
        if kind=="cloth": sm=np.clip(1-np.abs(y+.012-(z-.9)*.02)/.0011,0,1)*(z<1.0)*(np.abs(N[...,0])>.7); I=np.maximum(I,sm*.8); sk_=ss(1.425,1.432,z-np.abs(x)*.10)*(1-ss(.088,.092,np.hypot(x,(y-.0)*.9))); col=col*(1-sk_[...,None])+ramp(np.clip(.5+.2*N[...,2]+.2*(n1-.5),0,1),SK)*sk_[...,None]; S=sk_; b=np.clip(1-np.abs(z-np.abs(x)*.10-1.4215)/.0035,0,1); G=np.clip(b*2,0,1)*.9
    return dict(P=P,ok=ok,col=col,H=H,G=G,E=E,I=I,S=S,n1=n1,n2=n2)
def put(sl,r):
    ok=r["ok"]; g=r["G"][...,None]
    if r["G"].max()>0: gc=ramp(np.clip(.25+.6*r["n2"]+.15*r["n1"],0,1),AU); r["col"]=r["col"]*(1-g)+gc*g
    r["col"]=mix(r["col"],(.050,.022,.036),np.clip(r["I"],0,1)*.9)
    for A,k in((D_,"col"),(H_,"H"),(G_,"G"),(E_,"E"),(I_,"I"),(S_,"S")): A[sl]=grow(r[k].astype(np.float32),ok)
def armcracks(r,a,b,seed,starts,R=.05,wid=.0020,L=.2):
    """fracture lines drawn on the unrolled limb, then wrapped back on"""
    P=r["P"]; ax=b-a; ln=np.linalg.norm(ax); ax/=ln; rf=np.array([0,-1.,0]); rf-=ax*(rf@ax); rf/=np.linalg.norm(rf); o=np.cross(ax,rf); q=P-a; s=q@ax; an=np.arctan2(q@o,q@rf); W=2*pi*R; c=C(W,ln*1.5,6000,seed); c.cracks([(u*W,v,d,l) for u,v,d,l in starts],1.,wid,L,True)
    mx=((an/(2*pi)+.5)*c.w-.5).astype(np.float32); my=((ln*1.5-(s+ln*.25))*c.p-.5).astype(np.float32); f=lambda A:cv2.remap(A,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
    g=f(c.crk)*r["ok"]; r["G"]=np.maximum(r["G"],g); r["E"]=np.maximum(r["E"],g*.9); r["I"]=np.maximum(r["I"],f(c.ink)*(1-g)); r["H"]=r["H"]+f(c.H); hl=np.clip(gb(g,7)*1.5-g,0,1); r["col"]=mix(r["col"],(.86,.50,.22),.34*hl)
def keep(*T):
    np.savez(HD+f"sk_{PART}.npz",**{f"{i}_{k}":A[tile(*t)] for i,t in enumerate(T) for k,A in(("D",D_),("H",H_),("G",G_),("E",E_),("I",I_),("S",S_))}); print("part",PART)
TL=dict(hr=[(0,4,4)],hl=[(4,4,4)],arms=[(0,2,2),(2,2,2),(4,2,2),(6,2,2)],suit=[(0,0,8)])
if PART=="hr": put(tile(0,4,4),region(tile(0,4,4),"head"))
if PART=="hl": put(tile(4,4,4),region(tile(4,4,4),"head"))
if PART=="arms":
    r=region(tile(4,2,2),"arm"); a,b=MJ["lowerarm_r"],MJ["upperarm_r"]; armcracks(r,a,b,7,[(.10,.02,1.45,.36),(.32,.0,1.7,.30),(.52,.02,1.4,.40),(.74,.0,1.62,.28),(.90,.0,1.5,.20)]); put(tile(4,2,2),r); put(tile(6,2,2),region(tile(6,2,2),"arm"))
    r=region(tile(0,2,2),"glove"); h=MJ["hand_r"]; m=MJ["middle_01_r"]; armcracks(r,h,m+(m-h)*.8,11,[(u,.0,1.5+.2*(i%2),.17) for i,u in enumerate((.05,.3,.45,.6,.8))],.030,.0013,.12); put(tile(0,2,2),r); put(tile(2,2,2),region(tile(2,2,2),"hand"))
if PART=="suit":
    for i in range(14): put(tile(i%8,i//8,1),region(tile(i%8,i//8,1),"cloth",scale=.6))
    D_[tile(6,1,1)]=np.array((.12,.07,.22),np.float32)
    # --- eye, painted large then reduced
    n=2048; yy,xx=np.mgrid[0:n,0:n].astype(np.float32); u=((xx+.5)/n-.5)/.47; v=-((yy+.5)/n-.5)/.47; vi=v-.085; q=np.hypot(u,vi); a=np.arctan2(vi,u); rs=np.random.RandomState(3)
    def ang(nk,s): t=np.random.RandomState(s).rand(nk).astype(np.float32); k=(a/(2*pi)+.5)*nk; i=np.floor(k).astype(int)%nk; f=k-np.floor(k); f=f*f*(3-2*f); return t[i]*(1-f)+t[(i+1)%nk]*f
    ec=ramp(np.clip(.62+.35*v-.25*np.maximum(0,q-.55),0,1),[(0,(.52,.40,.38)),(.45,(.76,.68,.64)),(1,(.93,.89,.84))]); R=.485; ir=np.clip((R-q)*n*.47/2.5,0,1); k=q/R; s1=ang(90,1); s2=ang(38,2)
    ic=ramp(np.clip(.50-.42*v/R+.55*(s1-.5)+.20*(s2-.5),0,1),[(0,(.060,.036,.022)),(.4,(.135,.085,.042)),(.75,(.225,.155,.075)),(1,(.33,.245,.125))]); gr=np.exp(-((k-.52-.10*(s2-.5))/.13)**2); ic=mix(ic,(.42,.29,.12),.42*gr*(.6+.4*s1)); ic=mix(ic,(.055,.028,.022),np.clip((k-.84)/.13,0,1)); ic=mix(ic,(.045,.020,.018),.62*np.clip((v/R-.20)/.55,0,1)); pu=np.clip((.40-k)*n*.47*R/3,0,1); ic=mix(ic,(.015,.008,.012),pu)
    ec=ec*(1-ir[...,None])+ic*ir[...,None]; ec=mix(ec,(.20,.12,.12),.55*np.clip((v-.18)/.35,0,1)*(1-ir)); hl=np.clip((.066-np.hypot((u+.155),(v-.150)*1.15))*n*.47/3,0,1)+.65*np.clip((.040-np.hypot(u-.15,v+.17))*n*.47/3,0,1); ec=mix(ec,(1,.985,.94),np.clip(hl,0,1)); 
    sl=tile(7,1,1); D_[sl]=cv2.resize(ec,(512,512),interpolation=cv2.INTER_AREA); E_[sl]=cv2.resize((np.clip(hl,0,1)*.25).astype(np.float32),(512,512),interpolation=cv2.INTER_AREA); H_[sl]=0; S_[sl]=0
if PART!="merge":
    if PART=="suit": keep(*[(i%8,i//8,1) for i in range(16)])
    else: keep(*TL[PART])
    sys.exit()
TL["suit"]=[(i%8,i//8,1) for i in range(16)]
for k in TL:
    q=np.load(HD+f"sk_{k}.npz")
    for i,t in enumerate(TL[k]):
        for n,A in(("D",D_),("H",H_),("G",G_),("E",E_),("I",I_),("S",S_)): A[tile(*t)]=q[f"{i}_{n}"]
sl=tile(7,1,1); TN=np.array(TN,np.float32); AO=np.array(AO)
p=1/.00019; dx=-cv2.Sobel(gb(H_,.7),cv2.CV_32F,1,0,ksize=3)*p/8; dy=cv2.Sobel(gb(H_,.7),cv2.CV_32F,0,1,ksize=3)*p/8
T=TN*2-1; bad=(T[...,2]<.55)|(np.abs(TN).sum(2)<.1); T[bad]=(0,0,1); X=T[...,0]+dx; Y=T[...,1]-dy; X[sl]=0; Y[sl]=0; l=np.sqrt(X*X+Y*Y+T[...,2]**2); Nn=np.dstack([T[...,2]/l,Y/l,X/l])*.5+.5
cav=np.clip(gb(np.where(np.abs(Pf).sum(2)>1e-6,AO,1),1.5),0,1); cav[tile(0,4,8)]=np.maximum(cav[tile(0,4,8)],.8); cav=.35+.65*cav
for k,A in(("D",D_),("N",Nn),("M",np.dstack([E_,S_,G_,np.clip(cav*(1-.5*I_),0,1)]))): cv2.imwrite(TX+f"T_Hero_Skin_{k}.png",u8(A),[cv2.IMWRITE_PNG_COMPRESSION,1])
print("skin ok")
