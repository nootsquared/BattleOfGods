"""water, the fall, sand pouring off the rim, and the golden wall that closes: npz for npz2fbx"""
import numpy as np,math
from gen_io import save
Z=np.load("fields.npz"); H=Z["floor"]; C,R=float(Z["C"]),float(Z["R"]); hs=lambda x,y:H[int(round((y+R)/C)),int(round((x+R)/C))]
def sheet(P,uv): a,b=P.shape[:2]; i,j=np.mgrid[0:a-1,0:b-1]; k=(i*b+j).ravel(); return P.reshape(-1,3),np.stack([k,k+1,k+b+1,k+b],1),uv.reshape(-1,2)
WZ=-1.32; FX,FY=34.,-17.62                                  # how high the water stands, and where the fall comes down
x=np.linspace(-17,51.2,341); y=np.linspace(-20.8,-12.2,44); Y,X=np.meshgrid(y,x,indexing="ij"); V,F,U=sheet(np.stack([X,Y,np.full_like(X,WZ)],-1),np.stack([X,Y],-1)); save("SM_U_Water",V,F,"UWater",uv=U)
# the fall: a body of water with a front and a back that leaves the lip at walking pace and then only falls, with two torn skins in front of it.
# uv: where across (-1..1) and the second it has been falling for; colour: front or back, which skin
Vs=[];Fs=[];Us=[];Cs=[];o=0; T1=math.sqrt((6.76-WZ+.25)/4.905); tau=np.concatenate([np.linspace(-.9,0,10)[:-1],np.linspace(0,1,64)**.75*T1]); tp=np.maximum(tau,0)
cy=-19.3+1.3*tau; cz=6.76-4.905*tp**2; ty=np.full_like(tau,1.3); tz=-9.81*tp; l=np.hypot(ty,tz); ny,nz=-tz/l,ty/l; hw=np.interp(tp,(0,.45,.9,T1),(1.50,1.28,1.30,1.55)); hd=np.interp(tp,(0,.4,.9,T1),(.13,.12,.18,.30))
for L,(a0,a1,k,od,ow) in enumerate(((0,2*np.pi,49,0,1.),(-.35,np.pi+.35,31,.11,1.05),(-.2,np.pi+.2,31,.25,1.13))):
    A,T=np.meshgrid(np.linspace(a0,a1,k),np.arange(len(tau))); g=lambda q:q[T]; ca,sa=np.cos(A),np.sin(A); ca=np.sign(ca)*abs(ca)**.7; d=(g(hd)+od*np.clip(g(tp)*3,0,1))*sa
    P=np.stack([FX+ca*g(hw)*(1+(ow-1)*np.clip(g(tp)*2,0,1)),g(cy)+g(ny)*d,g(cz)+g(nz)*d],-1); v,f,u=sheet(P,np.stack([ca,g(tau)],-1)); Vs.append(v);Fs.append(f+o);Us.append(u);Cs.append(np.c_[(sa.ravel()+1)/2,np.full(len(v),L/2.),np.zeros(len(v)),np.ones(len(v))]);o+=len(v)
save("SM_U_Fall",np.concatenate(Vs),np.concatenate(Fs),"UFall",uv=np.concatenate(Us),col=np.concatenate(Cs))
# what it throws up: tiny squares the material turns to the eye and sets moving. mist first, drops after
rg=np.random.default_rng(8)
def specks(name,mat,n,place):
    c=place(n); q=np.array([(-1,-1),(1,-1),(1,1),(-1,1)]); v=(c[:,None]+np.concatenate([q*.012,np.zeros((4,1))],1)[None]).reshape(-1,3); u=np.tile((q+1)/2,(n,1)); save(name,v,np.arange(n*4).reshape(n,4),mat,uv=u,col=np.repeat(rg.random((n,4)),4,0))
def base(n): a=rg.uniform(0,2*np.pi,n); r=np.sqrt(rg.random(n)); return np.c_[FX+np.cos(a)*r*1.9,FY+np.sin(a)*r*.75,np.full(n,WZ+.05)]
specks("SM_U_Mist","UMist",34,base); specks("SM_U_Drops","UDrops",420,base)
a=np.linspace(0,2*np.pi,769); t=np.linspace(0,1,49); T,A=np.meshgrid(t,a,indexing="ij"); V,F,U=sheet(np.stack([121*np.sin(A),121*np.cos(A),62-T*66],-1),np.stack([A/(2*np.pi),T],-1)); save("SM_U_Field",V,F,"UField",uv=U)
