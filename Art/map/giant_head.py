"""His head. The Zeus Ammon portrait (public domain scan) enlarged, laid down with the crown to the west, mouth opened, eyes closed, carved by the paths that run through him."""
import sys; from giant_lib import *
TH=math.radians(38); LEAN=math.radians(16); S=6.; M=np.array([-1.2,12.6,9.0]); MQ=np.array([.03,-2.2,1.25])   # tilt, lean to the sky, metres per scan unit, where the mouth goes, where it is in the scan
GAP=0.
Rz=np.array([[math.sin(TH),0,math.cos(TH)],[0,1,0],[-math.cos(TH),0,math.sin(TH)]])     # rows: scan x,y,z in map axes
Rl=np.array([[1,0,0],[0,math.cos(LEAN),-math.sin(LEAN)],[0,math.sin(LEAN),math.cos(LEAN)]])
def to_map(q): return ((q-MQ)*S)@Rz@Rl+M
def to_scan(p): return ((p-M)@Rl.T@Rz.T)/S+MQ
def warp(q):
    """jaw falls open: everything under the lip line slides down, the cheeks stretch"""
    x,y,z=q[:,0]-MQ[0],q[:,1],q[:,2]; line=MQ[2]+.02-.10*np.abs(x)**1.5; side=sst(.35,1.5,np.abs(x)); back=sst(-1.2,.6,y); L=.05+1.3*np.maximum(side,back); t=sst(0,1,(line+L*.35-z)/L); q=q.copy(); q[:,2]-=GAP*t*(1-.55*back); return q

def eyes(v,q):
    """lids drawn down over the eyes, with the lash line where they meet"""
    out=v.d
    for cx,fy in ((-.67,-2.045),(.69,-2.08)):
        s=np.abs(q[0]-cx)<.62; s&=(np.abs(q[2]-2.52)<.55)&(q[1]<-1.3); I=np.where(s); X,Y,Z=q[0][I]-cx,q[1][I]-(fy+.38),q[2][I]-2.54; r=(.43,.38,.35)
        k0=np.sqrt((X/r[0])**2+(Y/r[1])**2+(Z/r[2])**2); k1=np.sqrt((X/r[0]**2)**2+(Y/r[1]**2)**2+(Z/r[2]**2)**2)+1e-6; e=k0*(k0-1)/k1*S; d=smin(out[I],e,.22)
        zl=-.17+.13*(X/.42)**2+.02*X*np.sign(cx); front=(Y<0)&(np.abs(X)<.44); g=np.abs(Z-zl)*S; edge=sst(.46,.36,np.abs(X)); d=d+front*edge*(.26*np.exp(-(g/.15)**2)-.10*np.exp(-((Z-zl-.045)*S/.17)**2)); out[I]=d
    v.d=out
DY=.75
def lock(v,A,r,k=0,n=5):
    """one carved lock of hair: strands wound round each other along a path"""
    A=[(a[0],a[1]-DY,a[2]) for a in A]; c=spline(A,30); m=len(c); r=np.interp(np.linspace(0,1,m),np.linspace(0,1,len(r)),r); T=np.gradient(c,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-9; ref=np.array([.2,-1,.1]); U=np.cross(T,ref); U/=np.linalg.norm(U,axis=1,keepdims=True)+1e-9; V=np.cross(T,U); d=np.full(v.n,50.,f32)
    for j in range(n):
        a=2*math.pi*j/n+k*1.3+np.linspace(0,2.6+.4*math.sin(k),m); P=c+(U*np.cos(a)[:,None]+V*np.sin(a)[:,None])*(r*.52)[:,None]; d=np.minimum(d,tube(v,P,r*.50,1.2))
    return d
def head():
    d=np.load(W+r"\scan_zeus_ammon.npz"); P,Q=d['v']*10,d['t']; P=to_map(warp(P)); v=Vol((-29,4,-3),(24,47,29),H); v.d=mesh_sdf(scene((P,Q)),v); print("sdf",v.n,flush=True)
    p=v.pts(); q=to_scan(p).astype(f32); q=[q[:,i].reshape(v.n) for i in range(3)]; eyes(v,q)
    cut=smax(-(q[2]+2.6)*S, np.broadcast_to(v.X-23,v.n),1.); v.d=smax(v.d,cut.astype(f32),.8)
    # locks of hair falling from the temple onto the arm he sleeps on, and the beard parting like a curtain at the way in
    L=np.full(v.n,50.,f32); rnd=np.random.default_rng(11)
    for i in range(12):
        t=i/11; x0=-20.8+t*4.9; A=[(x0-1.2,15.5+2*np.sin(i*2.1),14-t*3),(x0-.4+.5*np.sin(i*1.7),12.4+.7*np.cos(i*1.3),9.5),(x0+.5*np.cos(i*2.3),11.5+.5*np.cos(i*2.9),6),(x0+.4*np.sin(i),11.1+.5*np.cos(i*1.9),2.8),(x0+.9*np.sin(i*1.1),10.8+.4*np.cos(i),.2),(x0+.3,11.4,-1.5)]
        L=np.minimum(L,lock(v,A,[1.0,1.0,.9,.75,.5],i))
    for i in range(7):       # west jamb: from the cheek down
        t=i/6; x0=-9.2+t*3.1; A=[(x0+.5,14.2,7.3+.25*i),(x0+.1+.3*np.sin(i*2),12.4+.3*np.cos(i*3),6.3),(x0+.25*np.cos(i*2.2),11.3+.35*np.cos(i*1.9),4.2),(x0-.2+.35*np.sin(i*2.9),10.9+.35*np.sin(i*1.4),1.8),(x0-.1,11.2,-.8)]
        L=np.minimum(L,lock(v,A,[.55,.8,.75,.6,.4],i+20))
    for i in range(11):      # fringe over the arch, and the east jamb running on into the beard
        t=i/10; x0=-5.4+t*11.5; top=7.0-1.2*t+.3*np.sin(i*2.3); low=5.1+.9*np.sin(math.pi*np.clip((x0+6)/10,0,1)) if x0<3.6 else .3-.6*(x0-4)
        A=[(x0-1.0,12.9,top+.9),(x0-.5,11.7,top),(x0+.1,11.2+.2*np.cos(i*2),(top+low)/2),(x0+.7+.3*np.sin(i*1.7),11.0+.3*np.sin(i*2.7),low)]; c=[tuple(z) for z in A]; e=c[-1]; r=.62
        c+=[(e[0]+r*(1-math.cos(q_))+.05*q_,e[1]-.12*q_,e[2]-r*math.sin(q_)*.8) for q_ in (1.2,2.4,3.6)] if x0<3.6 else []
        L=np.minimum(L,lock(v,c,[.5,.75,.75,.6,.35],i+40))
    for i in range(16):      # the ends of the beard, curling where it meets the ground of Basin
        t=i/15; x0=5.2+t*12.5; y0=11.1-.5*np.clip((x0-13)/6,0,1)*8; z0=4.4-3.2*t+.6*np.sin(i*2.4); A=[(x0-2.4,y0+1.3,z0+3.0),(x0-1.2,y0+.5,z0+1.4),(x0,y0+.15,z0)]
        r=.75+.15*np.sin(i*3.1); s_=1 if i%3 else -1; A+=[(x0+s_*r*(math.sin(q_)) ,y0-.10,z0-r*(1-math.cos(q_))) for q_ in (1.1,2.2,3.4,4.5)]; L=np.minimum(L,lock(v,A,[.7,.8,.7,.5,.25],i+60))
    v.d=smin(v.d,L,.25); 
    def roof(X,Y,h):
        jaw=(X>-6.5)&(X<4.5)&(Y>8)&(Y<27.5); t=np.clip((X+1)/5.4,-1,1); a=4.9+3.0*np.sqrt(np.clip(1-t*t,0,1))*sst(14.5,18,Y); a=a+.22*np.sin(Y*2.4+1.5*np.abs(t)*2)*sst(13,16,Y); h=np.where(jaw,a,h); eye=(X<-7.5)&(Y>15)&(Y<43); h=np.where(eye,4.7,h); back=(X>3.9)&(X<16.6)&(Y>17)&(Y<35.4); u=np.clip((X-10)/6.4,-1,1); return np.where(back,4.9+2.6*np.sqrt(np.clip(1-u*u,0,1)),h).astype(f32)
    fr=free(v,4.55,.4,roof,cover_open=True); np.save(W+r'\_fr.npy',fr); lump=noise3(v,2.6,4,3); fr=fr-np.clip(lump,0,1)*.3*(v.Z>4)*(v.Y>13); v.cut(fr+.13*(v.Z<8),.25)
    win=np.maximum(np.maximum(np.abs(v.X+12)-2.9,np.abs(v.Y-12.5)-4.5),np.abs(v.Z-4.9)-1.5)-.5; v.cut(np.broadcast_to(win,v.n)-.35*lump,.6)
    return v
def finish(v,name):
    P,Q=nets(v); P,Q=drop_bits(P,Q,3000); P=relax(P,Q,2,.35); return P,Q
H=float(os.environ.get("HV",".2"))
if __name__=="__main__":
    v=head(); P,Q=finish(v,"head"); np.savez(W+r"\_head.npz",P=P,Q=Q); print(len(P),P.min(0),P.max(0))
    shoot([(P,Q)],[(0,-10,1.7,90,12),(12,-6,1.7,110,14),(-1,4,1.7,90,8),(-14,24,5.5,-70,2),(-1,24,2.2,-90,8),(0,20,58,90,-89,60)],sys.argv[1]+"/h.png")
