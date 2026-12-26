"""water, the fall, sand pouring off the rim, and the golden wall that closes: npz for npz2fbx"""
import numpy as np,math
from gen_io import save
Z=np.load("fields.npz"); H=Z["floor"]; C,R=float(Z["C"]),float(Z["R"]); hs=lambda x,y:H[int(round((y+R)/C)),int(round((x+R)/C))]
def sheet(P,uv): a,b=P.shape[:2]; i,j=np.mgrid[0:a-1,0:b-1]; k=(i*b+j).ravel(); return P.reshape(-1,3),np.stack([k,k+1,k+b+1,k+b],1),uv.reshape(-1,2)
x=np.linspace(-16,49.6,83); y=np.linspace(-20.7,-12.3,12); Y,X=np.meshgrid(y,x,indexing="ij"); V,F,U=sheet(np.stack([X,Y,np.full_like(X,-1.58)],-1),np.stack([X,Y],-1)); save("SM_U_Water",V,F,"UWater",uv=U)
# the fall comes off the wall south of the Drain
s=np.linspace(-1,1,13); t=np.linspace(0,1,24); T,S=np.meshgrid(t,s,indexing="ij"); z=8.75-T*T*10.4; yy=-20.75+.55*np.sqrt(np.clip(T*3,0,1))+.62*T; w=1.55+.25*T; V,F,U=sheet(np.stack([34+S*w,yy,np.where(T<.06,8.93-T*3,z)],-1),np.stack([(S+1)/2,T],-1)); save("SM_U_Fall",V,F,"UFall",uv=U)
# sand: thin sheets off the parapet, a small heap where each one lands
L=np.load("npz/loops.npy",allow_pickle=True); want=[(-30,-78),(20,-55),(-73,-48),(-44,-20),(-40,22),(24.5,-3),(-19,-15),(56,-47),(94,8),(70,46),(-24,40),(34,73),(-46,66),(46,-30),(-98,30),(82,-24)]; Vs=[];Fs=[];Us=[];Cs=[];o=0; Ph=[];Fh=[];oh=0; rg=np.random.default_rng(5)
for q in want:
    best=None
    for p in L:
        p=np.array(p,float); d=np.roll(p,-1,0)-p; l=np.hypot(*d.T); m=(p+np.roll(p,-1,0))/2
        for i in range(len(p)):
            if l[i]<3.4: continue
            tt=np.clip(np.dot(np.array(q)-p[i],d[i])/l[i]**2,1.4/l[i],1-1.4/l[i]); c=p[i]+d[i]*tt; e=np.hypot(*(c-q))
            if best is None or e<best[0]: best=(e,c,d[i]/l[i])
    e,c,d=best; n=np.array([-d[1],d[0]]); n=n if np.isfinite(hs(*(c+n*1.2))) else -n; h=hs(*(c+n*1.0)); 
    if not np.isfinite(h) or h>6.5: continue
    w=rg.uniform(.35,.95); a=np.linspace(-1,1,7); t=np.linspace(0,1,18); T,S=np.meshgrid(t,a,indexing="ij"); out=-.12+.40*np.sqrt(np.clip(T*2.2,0,1))+.30*T; zz=np.where(T<.05,9.0-T*2,8.9-(8.9-h-.12)*T**1.7); P=np.stack([c[0]+d[0]*S*w*(1+.35*T)+n[0]*out,c[1]+d[1]*S*w*(1+.35*T)+n[1]*out,zz],-1); v,f,u=sheet(P,np.stack([(S+1)/2+int(rg.integers(0,50)),T],-1)); Vs.append(v);Fs.append(f+o);Us.append(u);o+=len(v)
    k=22; rr=np.linspace(0,1,7); A,RR=np.meshgrid(np.linspace(0,2*np.pi,k+1),rr,indexing="ij"); wob=1+.12*np.sin(A*3+q[0])+.07*np.sin(A*5+1); cx=c+n*.55; px=cx[0]+(d[0]*np.cos(A)*(w+1.0)+n[0]*np.sin(A)*1.05)*RR*wob; py=cx[1]+(d[1]*np.cos(A)*(w+1.0)+n[1]*np.sin(A)*1.05)*RR*wob; pz=h-.05+.42*(1-RR)**1.35+.03*np.sin(A*4+RR*7)*(1-RR); v,f,u=sheet(np.stack([px,py,pz],-1),np.stack([px,py],-1)); Ph.append(v);Fh.append(f[:,::-1]+oh);oh+=len(v)
save("SM_U_SandFall",np.concatenate(Vs),np.concatenate(Fs),"USandFall",uv=np.concatenate(Us)); save("SM_U_Heaps",np.concatenate(Ph),np.concatenate(Fh),"UGround",uv=np.concatenate(Ph)[:,:2]); print(len(Vs),"sand falls")
a=np.linspace(0,2*np.pi,769); t=np.linspace(0,1,49); T,A=np.meshgrid(t,a,indexing="ij"); V,F,U=sheet(np.stack([121*np.sin(A),121*np.cos(A),62-T*66],-1),np.stack([A/(2*np.pi),T],-1)); save("SM_U_Field",V,F,"UField",uv=U)
