"""Real 3D fire on the graphics card: buoyant, curling, burning gas. One 8x8 sheet per kind: how hot it glows, how thick it is.
fire_sim.py ball|ball2|blast|ground"""
import torch,torch.nn.functional as F,numpy as np,math,sys
from PIL import Image
kind=sys.argv[1]; torch.manual_seed({"ball":3,"ball2":8,"blast":5,"ground":2}[kind]); d="cuda"; NX,NY,NZ=(176,176,176) if kind=="blast" else (144,144,224) if kind!="ground" else (144,144,176)
gz,gy,gx=torch.meshgrid(*[torch.arange(n,device=d,dtype=torch.float32) for n in(NZ,NY,NX)],indexing="ij")
kz,ky,kx=torch.meshgrid(torch.fft.fftfreq(NZ,device=d)*2*math.pi,torch.fft.fftfreq(NY,device=d)*2*math.pi,torch.fft.rfftfreq(NX,device=d)*2*math.pi,indexing="ij"); k2=kx**2+ky**2+kz**2; k2[0,0,0]=1
def samp(q,x,y,z): return F.grid_sample(q[None],torch.stack([x/(NX-1)*2-1,y/(NY-1)*2-1,z/(NZ-1)*2-1],-1)[None],mode="bilinear",padding_mode="zeros",align_corners=True)[0]
def adv(q,v,dt):   # sharp: forward and back, correct the smear, never overshoot
    x,y,z=gx-v[0]*dt,gy-v[1]*dt,gz-v[2]*dt; a=samp(q,x,y,z); b=samp(a,gx+v[0]*dt,gy+v[1]*dt,gz+v[2]*dt); c=a+.5*(q-b); m=F.max_pool3d(q[None],3,1,1)[0]; n=-F.max_pool3d(-q[None],3,1,1)[0]; hi,lo=samp(m,x,y,z),samp(n,x,y,z); return torch.minimum(torch.maximum(c,lo),hi)
def proj(v):
    f=[torch.fft.rfftn(c) for c in v]; dv=(kx*f[0]+ky*f[1]+kz*f[2])/k2; return torch.stack([torch.fft.irfftn(c-k*dv,s=(NZ,NY,NX)) for c,k in zip(f,(kx,ky,kz))])
def noise(sc):
    o=0
    for i in range(4): s=max(3,int(sc*2**i)); o=o+F.interpolate(torch.randn(1,1,s,s,s,device=d),size=(NZ,NY,NX),mode="trilinear",align_corners=True)[0,0]*.55**i
    return o/o.std()
def curl(v): g=lambda c,a: (torch.roll(c,-1,a)-torch.roll(c,1,a))*.5; return torch.stack([g(v[2],1)-g(v[1],0),g(v[0],0)-g(v[2],2),g(v[1],2)-g(v[0],1)])
def conf(v,e):
    w=curl(v); m=w.norm(dim=0); g=torch.stack([(torch.roll(m,-1,a)-torch.roll(m,1,a))*.5 for a in(2,1,0)]); n=g/(g.norm(dim=0)+1e-4); return e*torch.linalg.cross(n,w,dim=0)
v=torch.zeros(3,NZ,NY,NX,device=d); q=torch.zeros(3,NZ,NY,NX,device=d)   # fuel, heat, smoke
C=(NX/2,NY/2); fr=[]; n1,n2=noise(4),noise(7); wall=torch.sigmoid((torch.minimum(torch.minimum(gx,NX-1-gx),torch.minimum(gy,NY-1-gy))-5)/1.5)*torch.sigmoid((NZ-6-gz)/2); 
def blob(cz,r): return torch.sqrt((gx-C[0])**2+(gy-C[1])**2+(gz-cz)**2)/r
if kind=="blast":
    r=blob(NZ/2,1.); s=torch.sigmoid((15+4.5*n1+2*n2-r)/1.2); q[0]=s*2.2; q[1]=s*2.; q[2]=s; D=torch.stack([gx-C[0],gy-C[1],gz-NZ/2])/(r+1); v=D*s*(4.2+1.6*n1)
elif kind.startswith("ball"):
    r=blob(34,1.); s=torch.sigmoid((13+5*n1+2.4*n2-r)/1.2); q[0]=s*1.6; q[1]=s*1.6; q[2]=s; D=torch.stack([gx-C[0],gy-C[1],gz-34])/(r+1); v=D*s*(1.3+.9*n1); v[2]+=s*1.6
FRAMES=64 if kind!="ground" else 128; sub=2; dt=.9
for f in range(FRAMES+(60 if kind=="ground" else 0)):
    for _ in range(sub):
        if kind=="ground":      # tongues torn off a burning floor
            t=f*.05; e=torch.exp(-((gx-C[0])**2+(gy-C[1])**2)/(2*27**2))*torch.exp(-((gz-7)/3.)**2); fl=torch.sin(gx*.21+t*3.1)+torch.sin(gy*.24-t*2.3)+torch.sin((gx+gy)*.13+t*4.7); s=(e*(1.0+.55*fl)).clamp(0); q[0]=torch.maximum(q[0],s*1.25); q[1]=torch.maximum(q[1],s*1.5)
        burn=(q[0]*.10*(q[1]>.12)).clamp(0); q[0]=q[0]-burn; q[1]=q[1]+burn*1.4; q[2]=q[2]+burn*.7
        buoy={"blast":.02,"ground":.15}.get(kind,.075); v[2]=v[2]+dt*buoy*q[1]; v=v+dt*conf(v,{"blast":.20,"ground":.16}.get(kind,.24)); v=v+curl(torch.stack([n1,n2,torch.roll(n1,31,2)]))*.03*(q[1]>.05)
        v=v*wall; v[2]=v[2]*(gz>2); v=proj(v); v=adv(v,v,dt)*.996; q=adv(q,v,dt)*wall; q[1]=(q[1]-dt*{"blast":.031,"ground":.040}.get(kind,.036)*(.35+q[1])).clamp(0); q[2]=q[2]*{"ground":.95}.get(kind,.965)
    if kind=="ground" and f<60: continue
    # look through it: glow from the front layers, thickness all the way
    T=q[1].flip(0); th=(q[2]*.10+q[1]*.13).flip(0); tr=torch.exp(-torch.cumsum(th,1)); em=(tr*th*T).sum(1); a=1-torch.exp(-(th*1.6).sum(1)); fr.append(torch.stack([em/(1e-3+(tr*th).sum(1)),a]).cpu().numpy())
fr=np.stack(fr); fr[:,1]*=1-np.exp(-(fr[:,0]*3.2))   # cold smoke is left out: only what burns is drawn
if kind=="ground":   # closes into a loop
    w=np.linspace(0,1,64)[:,None,None,None]; fr=fr[64:]*1.0; pre=None
    base=np.stack(fr); lp=base.copy()
    for i in range(20): u=i/20; lp[-20+i]=base[-20+i]
    fr=lp
print(kind,"heat max",fr[:,0].max().round(2),"p99",np.percentile(fr[:,0],99).round(2),"alpha",fr[:,1].max().round(2))
np.save(f"C:/BattleOfGods/Art/fire/{kind}.npy",fr.astype("f4"))
# square cell that follows it as it grows
o=np.zeros((2048,2048,2)); H,W=fr.shape[2:]
A=np.where(fr[:,1]>.04,1,0); yy,xx=np.mgrid[0:H,0:W]
def raw(i):
    m=A[i]>0; 
    if kind=="ground" or m.sum()<30: return None
    x,y=xx[m],yy[m]; return (np.percentile(x,.5)+np.percentile(x,99.5))/2,(np.percentile(y,.5)+np.percentile(y,99.5))/2,max(np.ptp(np.percentile(x,[.3,99.7])),np.ptp(np.percentile(y,[.3,99.7])))
R=[raw(i) for i in range(64)]; ok=[i for i in range(64) if R[i]]; fit=[np.polyfit(ok,[R[i][c] for i in ok],4) for c in range(3)] if ok else None
def box(i):
    if kind=="ground": return W/2,H-76,152
    i=min(i,ok[-1]); return np.polyval(fit[0],i),np.polyval(fit[1],i),int(max(np.polyval(fit[2],i),R[i][2])*1.10)+4
for i in range(64):
    g=np.stack([np.clip(fr[i,0]/1.6,0,1)*1.,fr[i,1]]); cx,cy,S=box(i); P=S; q=np.pad(g,((0,0),(P,P),(P,P))); x0=int(cx-S/2)+P; y0=int(cy-S/2)+P; p=q[:,y0:y0+S,x0:x0+S]
    for c in range(2): o[i//8*256:i//8*256+256,i%8*256:i%8*256+256,c]=np.asarray(Image.fromarray(p[c].astype("f4")).resize((256,256),Image.BICUBIC)).clip(0,1)
np.save(f"C:/BattleOfGods/Art/fire/{kind}_sheet.npy",o.astype("f4"))
h,a=o[...,0],o[...,1]; k=lambda e0,e1,x:np.clip((x-e0)/(e1-e0),0,1)[...,None]; v=h*(.45+.55*a); al=k(.10,.16,a*(h>.02)+a*.3); c=np.array([.30,.04,.01])*np.ones(h.shape+(3,)); 
for t,col in((.16,(.85,.16,.02)),(.36,(1,.48,.05)),(.60,(1,.80,.28)),(.80,(1,.97,.75))): c=c*(1-k(t,t+.03,v))+np.array(col)*k(t,t+.03,v)
c=c*al+np.array([.16,.13,.16])*(1-al); Image.fromarray((c.clip(0,1)*255).astype("uint8")).resize((1280,1280),Image.LANCZOS).save(f"C:/BattleOfGods/Art/fire/{kind}.png")
