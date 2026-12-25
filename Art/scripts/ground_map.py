"""One unique map of the whole arena floor. Everything that ever happened on this sand, pressed into it."""
import numpy as np,cv2,math
N=8192; W=252.; px=N/W; r=np.random.default_rng(42); M=4096
def up(a,n=N): return cv2.resize(a.astype('f4'),(n,n),interpolation=cv2.INTER_CUBIC)
def fbm(cell,o,n=N,seed=0,gain=.5):
    q=np.random.default_rng(seed); out=np.zeros((n,n),'f4'); a=1.; tot=0
    for k in range(o):
        c=max(3,int(W/cell*2**k)); c=min(c,n); g=q.random((c+6,c+6),dtype='f4'); g=cv2.GaussianBlur(g,(0,0),.75); ang=q.random()*360; S=int(n*1.45); b=up(g,min(S,n) if c<n/3 else n)
        R=cv2.getRotationMatrix2D((b.shape[0]/2,)*2,ang,1.45*n/b.shape[0]*1.0); R[:,2]+=(n-b.shape[0])/2; b=cv2.warpAffine(b,R,(n,n),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT); b=(b-b.mean())/b.std(); out+=a*b; tot+=a*a; a*=gain
    return out/math.sqrt(tot)
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
ax=((np.arange(N)+.5)/N-.5).astype('f4')*W; X,Y=np.meshgrid(ax,ax); rr=np.hypot(X,Y); th=np.arctan2(Y,X)
n1=fbm(38,5,seed=1); n2=fbm(11,5,seed=2); n3=fbm(4.2,5,seed=3); n4=fbm(24,5,seed=4); n5=fbm(1.1,4,seed=5)
# old paving: two processional roads, a ring kerb, the sun disc at the centre
wob=n2*.25
road=np.maximum(ss(3.5,3.05,np.abs(Y)+wob*.0),ss(3.5,3.05,np.abs(X)))*(rr>13.4); ring=ss(1.35,1.1,np.abs(rr-60)); disc=ss(13.6,13.2,rr); pave=np.maximum.reduce([road,ring,disc])
bury=n4*.55+n2*.45+n3*.22; bury=bury-1.0*disc+.25*ring-.1                                           # >0 sand has won
walk=np.exp(-(np.abs(Y+3*np.sin(X*.05))/8)**2)+np.exp(-(np.abs(X+3*np.sin(Y*.06))/7)**2)*.85+np.exp(-((rr-31-3*np.sin(th*3))/6)**2)*.7+np.exp(-((rr-104-2*np.sin(th*5))/7)**2)*.9
packed=ss(.35,1.15,walk+n1*.38+n3*.16); clay=ss(.95,1.5,n1*.8+n2*.5+n3*.25)*(1-ss(.3,.9,walk)); edge=cv2.GaussianBlur(pave,(0,0),1.3*px)*(1-pave)*2
grav=ss(.75,1.55,n2*.8+n3*.5+edge*1.5-.25+ss(112,121,rr)*1.1); 
H=np.zeros((N,N),'f4'); trail=np.zeros((N,N),'f4')
P=lambda p:(np.asarray(p,'f8')/W+.5)*N
def stamp(cx,cy,a,L,w,d):                                                                          # a pressed print with a raised rim
    s=int(L*px*.95)+3; gx,gy=np.meshgrid(np.arange(-s,s+1),np.arange(-s,s+1)); ix,iy=int(cx),int(cy)
    if ix-s<0 or iy-s<0 or ix+s+1>N or iy+s+1>N: return
    x=((gx-(cx-ix))*math.cos(a)+(gy-(cy-iy))*math.sin(a))/px; y=(-(gx-(cx-ix))*math.sin(a)+(gy-(cy-iy))*math.cos(a))/px; ww=w*(1+.28*x/L); q=np.sqrt((x/L)**2*4+(y/ww)**2*4); H[iy-s:iy+s+1,ix-s:ix+s+1]+=(-d*ss(1.0,.62,q)+d*.42*np.exp(-((q-1.22)/.20)**2)).astype('f4')
k=0
for _ in range(620):                                                                               # people crossing
    p=np.array([r.normal(0,48),r.normal(0,48)]) if r.random()<.6 else np.array([r.uniform(-112,112),r.normal(0,5)])[::r.choice([1,-1])]; a=r.uniform(0,6.283); st=r.uniform(.62,.82); dp=r.uniform(.010,.024); sd=1
    for i in range(int(r.integers(12,70))):
        a+=r.normal(0,.07); p=p+st*np.array([math.cos(a),math.sin(a)]); sd=-sd
        if np.hypot(*p)>119: break
        q=P(p+.10*sd*np.array([-math.sin(a),math.cos(a)])+r.normal(0,.02,2)); stamp(q[0],q[1],a+sd*.12,r.uniform(.25,.30),r.uniform(.10,.125),dp*r.uniform(.6,1.2)); k+=1
for _ in range(46):                                                                                # where fights broke out: churned ground
    c=np.array([r.normal(0,42),r.normal(0,42)]); s=r.uniform(1.3,3.4)
    for i in range(int(70*s)): q=P(c+r.normal(0,s,2)); stamp(q[0],q[1],r.uniform(0,6.283),r.uniform(.24,.42),r.uniform(.10,.17),r.uniform(.012,.03)); k+=1
print("prints",k); ln=np.zeros((N,N),'f4')
def track(pts,w,v,im): cv2.polylines(im,[np.round(P(pts)*8).astype(np.int32)],False,float(v),max(1,int(w*px)),cv2.LINE_AA,3)
ruts=np.zeros((N,N),'f4')
for _ in range(15):                                                                                # chariots: long sweeping pairs of wheels
    R0=r.uniform(84,113) if r.random()<.7 else r.uniform(22,50); a0=r.uniform(0,6.283); al=r.uniform(.7,3.6); t=np.linspace(0,1,260); ph=r.uniform(0,6.28); Rr=R0+2.2*np.sin(t*al*2.3+ph)+1.2*np.sin(t*al*5+ph*2); v=r.uniform(.45,1)
    for g in(-.72,.72): im=np.zeros((N//2,N//2),'u1'); q=np.stack([(Rr+g)*np.cos(a0+al*t),(Rr+g)*np.sin(a0+al*t)],1); cv2.polylines(im,[np.round((q/W+.5)*N/2*8).astype(np.int32)],False,int(255*v),2,cv2.LINE_AA,3); ruts=np.maximum(ruts,up(im)/255)
for _ in range(190):                                                                               # blades and bodies dragged
    p=np.array([r.normal(0,46),r.normal(0,46)]); a=r.uniform(0,6.283); L=r.uniform(.5,3.2); t=np.linspace(0,1,14); b=r.normal(0,.25); pts=np.stack([p[0]+L*t*np.cos(a+b*t),p[1]+L*t*np.sin(a+b*t)],1); track(pts,r.choice([.035,.05,.07,.28],p=[.35,.3,.25,.1]),r.uniform(.4,1),ln)
rutb=cv2.GaussianBlur(ruts,(0,0),1.5); H+=(-.034*rutb+.016*np.clip(cv2.GaussianBlur(ruts,(0,0),5)*1.8-rutb,0,1))*ss(.0,.5,n5*.3+.5+n3*.25); lb=cv2.GaussianBlur(ln,(0,0),1.); H+=-.016*lb+.010*np.clip(cv2.GaussianBlur(ln,(0,0),2.8)*1.6-lb,0,1)
loose=np.clip(1-packed*.75-clay-grav*.6,0,1); warp=n2*.55+n3*.16; ph=(X*.83+Y*.56)/.27*1.0+warp*7.5; sw=.5+.5*np.sin(ph*2*np.pi/1.0*.5); rip=(sw**1.6)*ss(.35,.95,loose+n1*.22-.12)*ss(-.6,.7,n4+n3*.3)      # wind ripples, crests that split and die out
H+=rip*.0085; H+=n5*.0035*(1-clay*.6)+n3*.0040; H*=(1-.75*clay)
meso=n1*.020+n2*.016+n3*.009; meso*=1; sandh=np.clip(bury*.075,-.022,.055)                          # soft swells; paving shows where the sand has blown off
meso=meso*(1-pave*.85)+(sandh+.0)*pave; d=np.clip((rr-119.4)/4.2,0,1.4); meso+=d*d*(.34+.10*n2)-.028*packed*(1-pave)
Hf=(H*np.where((pave>.5)&(bury<0),.35,1)).astype('f4'); s=1/px
gx=cv2.Sobel(Hf,cv2.CV_32F,1,0,ksize=3)/(8*s); gy=cv2.Sobel(Hf,cv2.CV_32F,0,1,ksize=3)/(8*s); k_=1.25; nz=1/np.sqrt(1+(gx*k_)**2+(gy*k_)**2); nn=np.stack([nz,-gy*k_*nz,-gx*k_*nz],-1)*.5+.5   # BGR = z,y,x in world axes
T=r"C:\BattleOfGods\Art\textures\\"[:-1]; cv2.imwrite(T+"T_Ground_N.png",(nn*255+.5).astype('u1')); D=lambda a:cv2.resize(a.astype('f4'),(M,M),interpolation=cv2.INTER_AREA); u8=lambda a:(np.clip(a,0,1)*255+.5).astype('u1')
cv2.imwrite(T+"T_Ground_M.png",np.dstack([u8(D(clay)),u8(D(grav)),u8(D(packed))]))                  # R packed G gravel B clay
damp=ss(.9,1.9,n4*.6-n1*.5+n3*.45); st=np.zeros((M,M),'f4'); ash=np.zeros((M,M),'f4'); mx=cv2.resize(X,(M,M)); my=cv2.resize(Y,(M,M)); s3=D(n3); s5=D(n5)
for _ in range(34): c=r.normal(0,44,2); q=r.uniform(.4,1.9); dd=np.hypot(mx-c[0],my-c[1])/q; st=np.maximum(st,ss(1.05,.55,dd+s3*.28+s5*.12)*r.uniform(.45,1))
for _ in range(16): c=r.uniform(-1,1,2)*70; q=r.uniform(.9,2.6); dd=np.hypot(mx-c[0],my-c[1])/q; ash=np.maximum(ash,ss(1.25,.2,dd+s3*.30+s5*.15)*r.uniform(.5,1))
cav=D(np.clip(-H/.03,0,1)); cv2.imwrite(T+"T_Ground_S.png",np.dstack([u8(cav),u8(np.maximum(ash,0)),u8(np.maximum(st,0))])); cv2.imwrite(T+"T_Ground_W.png",u8(D(damp)))
np.savez(r"C:\BattleOfGods\Art\blend\ground_fields.npz",meso=cv2.resize(meso,(1261,1261),interpolation=cv2.INTER_AREA),bury=cv2.resize(bury,(1261,1261),interpolation=cv2.INTER_AREA),grav=cv2.resize(grav,(1261,1261),interpolation=cv2.INTER_AREA),W=W)
v=np.dstack([D(packed),D(grav),D(clay)]); g=(D(nn[...,2])-.5)*2+(D(nn[...,1])-.5)*2; pv=.55+g*.9; o=np.dstack([pv-.10*v[...,2]*0-.12*v[...,0],pv,pv+.10*v[...,1]]); o[D(np.where((pave>.5)&(bury<0),1.,0.).astype('f4'))>.5]*=np.array([1.3,1.1,.8]); cv2.imwrite(r"C:\BattleOfGods\Art\previews\_gmap.png",(np.clip(cv2.resize(o.astype('f4'),(1400,1400),interpolation=cv2.INTER_AREA),0,1)*255).astype('u1')); z=o[1500:2200,2300:3300]; cv2.imwrite(r"C:\BattleOfGods\Art\previews\_gmapz.png",(np.clip(z,0,1)*255).astype('u1')); print("cover packed %.2f gravel %.2f clay %.2f paving shown %.2f of %.2f"%(packed.mean(),grav.mean(),clay.mean(),((pave>.5)&(bury<0)).mean(),(pave>.5).mean()))
