"""Barrow plants: a tiny numpy mesh builder. Colours are linear albedo; stored as square roots in the vertex colour (M_Leaf squares them). A = how far the vertex sways (1 = 1.2 m reach). UV.x random per leaf, UV.y how much it melts into the ground colour."""
import numpy as np, math, os
OUT=r"C:\BattleOfGods\Art\map\blend\plants"
def nz(v): return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def lerp(a,b,t): return a+(b-a)*t
def c3(*a): return np.array(a,float)
G_DARK=c3(.030,.070,.026); G_MID=c3(.095,.175,.040); G_LIT=c3(.230,.330,.080); G_FRESH=c3(.330,.420,.110); GOLD=c3(.52,.36,.10)
BARK_D=c3(.055,.038,.030); BARK=c3(.170,.120,.085); BARK_L=c3(.320,.245,.170)
WHITE=c3(.86,.82,.72); PINK=c3(.80,.42,.45); CORAL=c3(.74,.13,.075); RED=c3(.62,.045,.030); VIOLET=c3(.26,.12,.46); BLUE=c3(.13,.17,.58); YEL=c3(.85,.52,.06)
def noise(P,s=1.,seed=0):
    r=np.random.default_rng(int(seed*101)+991); o=0
    for k in range(5): d=nz(r.normal(size=3)); f=r.uniform(.7,1.9); o=o+np.sin((P@d)*f/s*2.2+r.uniform(0,7))*np.cos((P@nz(r.normal(size=3)))*f/s*1.7+r.uniform(0,7))
    return o/2.6
class M:
    def __init__(s,seed=0): s.V=[];s.N=[];s.C=[];s.T=[];s.F=[];s.m=[];s.n=0;s.r=np.random.default_rng(seed);s.slots=["Leaf"]
    def add(s,V,F,N,C,A=0.,uv=None,slot="Leaf"):
        """F: (k,3) triangles"""
        V=np.asarray(V,float).reshape(-1,3); k=len(V); F=np.asarray(F,int).reshape(-1,3)
        if slot not in s.slots: s.slots.append(slot)
        C=np.broadcast_to(C,(k,3)); A=np.broadcast_to(np.asarray(A,float),(k,)); 
        if uv is None: uv=np.zeros((k,2))
        s.V.append(V);s.N.append(nz(np.broadcast_to(N,(k,3)).astype(float)));s.C.append(np.concatenate([C,A[:,None]],1));s.T.append(np.broadcast_to(uv,(k,2)).astype(float));s.F.append(F+s.n);s.m.append(np.full(len(F),s.slots.index(slot)));s.n+=k
    def save(s,name,nanite=True,noT=False):
        V=np.concatenate(s.V);N=np.concatenate(s.N);C=np.concatenate(s.C);T=np.concatenate(s.T);F=np.concatenate(s.F);m=np.concatenate(s.m)
        used=sorted(set(m.tolist())); m=np.searchsorted(used,m); C=np.clip(C,0,1); C[:,:3]=np.sqrt(C[:,:3])
        np.savez(os.path.join(OUT,name+".npz"),V=V,N=N,C=C,T=T,F=F,m=m,slots=[s.slots[i] for i in used],nanite=nanite)
        print(f"{name:22s} {len(F):7d} tris  {V.min(0).round(2)} {V.max(0).round(2)}",flush=True)
    # --- leaves from a flat template: rows (along 0..1, across -.5...5, lift), all leaves at once
    def leaves(s,T,F,P,U,W,Nrm,L,Wd,col,A,A2=None,bend=0.,tip=1.25,base=.72,N=None,slot="Leaf",gb=0.):
        """P base points, U along, W across, Nrm face normal, N shading normal (default Nrm); col per leaf; A sway at base, A2 at tip"""
        T=np.asarray(T,float); n=len(P); k=len(T)
        if n==0: return
        L=np.broadcast_to(L,(n,))[:,None,None]; Wd=np.broadcast_to(Wd,(n,))[:,None,None]; t=T[None,:,0:1]; a=T[None,:,1:2]; h=T[None,:,2:3]
        V=P[:,None]+U[:,None]*t*L+W[:,None]*a*Wd+Nrm[:,None]*(h*Wd-np.broadcast_to(bend,(n,))[:,None,None]*t*t*L)
        sn=(Nrm if N is None else N)[:,None]+W[:,None]*a*.25; sn=np.broadcast_to(sn,V.shape)
        g=lerp(base,tip,T[:,0])[None,:,None]; c=np.broadcast_to(col,(n,3))[:,None]*g
        A=np.broadcast_to(A,(n,))[:,None]; A2=A if A2 is None else np.broadcast_to(A2,(n,))[:,None]; aa=lerp(A,A2,T[None,:,0])
        ph=np.broadcast_to(s.r.random(n)[:,None],(n,k)); uv=np.stack([ph,np.broadcast_to(gb,(n,))[:,None]*np.ones((1,k))],-1)
        FF=(np.asarray(F,int)[None]+np.arange(n)[:,None,None]*k).reshape(-1,3)
        s.add(V.reshape(-1,3),FF,sn.reshape(-1,3),c.reshape(-1,3),aa.ravel(),uv.reshape(-1,2),slot)
    def blades(s,P,yaw,H,W,lean,cb,ct,seg=2,up=.85,seedhead=None,gb=1.):
        """grass: curved tapering blades"""
        n=len(P); d=np.stack([np.cos(yaw),np.sin(yaw),0*yaw],1); w=np.stack([-np.sin(yaw),np.cos(yaw),0*yaw],1); ts=np.linspace(0,1,seg+1); V=[];C=[];A=[];U=[]
        ph=s.r.random(n); K=2*seg+1; cb=np.broadcast_to(cb,(n,3)); ct=np.broadcast_to(ct,(n,3))
        for i,t in enumerate(ts):
            c=P+d*(lean*H*t**1.8)[:,None]+c3(0,0,1)*(H*(t-.28*lean*t*t))[:,None]; ww=W*(1-.12*(1-t)-.62*t**1.6)*.5; cc=lerp(cb,ct,t**1.2); a=np.minimum(1,t**1.7*H/1.2)
            for sd in ((-1,1) if i<seg else (0,)): V.append(c+w*(ww*sd)[:,None]); C.append(cc); A.append(a); U.append(np.stack([ph,np.full(n,gb*(1-t)**1.6)],1))
        F=[]
        for i in range(seg-1): a=2*i; F+= [(a,a+1,a+3),(a,a+3,a+2)]
        F.append((2*seg-2,2*seg-1,2*seg)); V=np.stack(V,1); N=np.broadcast_to((c3(0,0,up)+d*(1-up))[:,None],V.shape); FF=(np.array(F)[None]+np.arange(n)[:,None,None]*K).reshape(-1,3)
        s.add(V.reshape(-1,3),FF,N.reshape(-1,3),np.stack(C,1).reshape(-1,3),np.stack(A,1).ravel(),np.stack(U,1).reshape(-1,2))
        return V[:,-1],d
    def tube(s,P,R,seg=8,col=BARK,A=0.,slot="Bark",ridge=0.,k=5,twist=0.,cap=True,dark=.55,seed=0,wob=0.,colfn=None):
        """a limb along the points P with radii R; ridge: depth of k grooves"""
        P=np.asarray(P,float); n=len(P); R=np.broadcast_to(R,(n,)).astype(float); T=nz(np.gradient(P,axis=0)); u=c3(0,0,1) if abs(T[0,2])<.9 else c3(1,0,0); X=nz(np.cross(T[0],u)); XS=[]
        for t in T: X=nz(X-t*(X@t)); XS.append(X)
        X=np.array(XS); Y=np.cross(T,X); a=np.linspace(0,2*np.pi,seg,endpoint=False)[None]+np.arange(n)[:,None]*twist
        g=.5+.5*np.cos(k*(np.linspace(0,2*np.pi,seg,endpoint=False)[None]+seed)); r=R[:,None]*(1-ridge*g)
        D=X[:,None]*np.cos(a)[...,None]+Y[:,None]*np.sin(a)[...,None]; V=P[:,None]+D*r[...,None]
        if wob: V=V+D*(noise(V.reshape(-1,3),.5,seed).reshape(n,seg,1)*wob*R[:,None,None])
        s.sheet(V,col,A,slot,shade=(g if ridge else 0*g),dark=dark,cap=cap,colfn=colfn)
    def sheet(s,V,col,A=0.,slot="Bark",shade=None,dark=.55,cap=False,close=True,colfn=None,flip=False,gb=None):
        """(rows, cols, 3) grid, closed round in columns, smooth normals"""
        n,m=V.shape[:2]; i=np.arange(n-1)[:,None]*m; mm=m if close else m-1; j=np.arange(mm)[None]; j2=(j+1)%m; a,b,c,d=(i+j).ravel(),(i+j2).ravel(),(i+m+j2).ravel(),(i+m+j).ravel()
        F=np.concatenate([np.stack([a,b,c],1),np.stack([a,c,d],1)]); W=V.reshape(-1,3); 
        if cap:
            W=np.concatenate([W,V[0].mean(0)[None],V[-1].mean(0)[None]]); q=np.arange(m); q2=(q+1)%m; F=np.concatenate([F,np.stack([np.full(m,n*m),q2,q],1),np.stack([np.full(m,n*m+1),(n-1)*m+q,(n-1)*m+q2],1)])
        if flip: F=F[:,::-1]
        N=vnorm(W,F); k=len(W); sh=np.zeros(k); 
        if shade is not None: sh[:n*m]=np.broadcast_to(shade,(n,m)).ravel()
        C=np.broadcast_to(col,(k,3))*(1-(1-dark)*sh)[:,None]
        if colfn is not None: C=colfn(W,N,C)
        AA=np.broadcast_to(np.asarray(A,float).reshape(-1) if np.ndim(A)==0 else np.concatenate([np.repeat(np.asarray(A,float),m),np.zeros(2 if cap else 0)+np.asarray(A,float)[-1]]),(k,)); uv=np.zeros((k,2)); uv[:,0]=s.r.random()
        if gb is not None: uv[:,1]=gb(W)
        s.add(W,F,N,C,AA,uv,slot)
    def ball(s,c,r,col,seg=(6,8),A=0.,slot="Leaf",lump=0.,seed=0,colfn=None,sq=1.,gb=None):
        t=np.linspace(.06,np.pi-.06,seg[0])[:,None]; a=np.linspace(0,2*np.pi,seg[1],endpoint=False)[None]; D=np.stack([np.sin(t)*np.cos(a),np.sin(t)*np.sin(a),np.cos(t)*np.ones_like(a)],-1)[::-1]
        D=np.sign(D)*np.abs(D)**sq; V=np.asarray(c)+D*np.broadcast_to(r,(3,))
        if lump: V=V+D*(noise(V.reshape(-1,3),np.mean(r)*.9,seed).reshape(*V.shape[:2],1)*lump*np.mean(r))
        s.sheet(V,col,A,slot,cap=True,colfn=colfn,gb=gb)
    def balls(s,P,r,col,A=0.,slot="Leaf"):
        """many tiny low balls (octahedra, two rings)"""
        T=np.array([(0,0,-1)]+[(math.cos(a)*.87,math.sin(a)*.87,-.4) for a in np.arange(5)*1.2566]+[(math.cos(a+.63)*.87,math.sin(a+.63)*.87,.45) for a in np.arange(5)*1.2566]+[(0,0,1)]); F=[]
        for i in range(5): j=(i+1)%5; F+=[(0,1+j,1+i),(1+i,1+j,6+i),(1+j,6+j,6+i),(6+i,6+j,11)]
        n=len(P); V=P[:,None]+T[None]*np.broadcast_to(r,(n,))[:,None,None]; FF=(np.array(F)[None]+np.arange(n)[:,None,None]*12).reshape(-1,3); C=np.broadcast_to(col,(n,3))[:,None]*(1+.22*T[None,:,2:3]); uv=np.zeros((n*12,2)); uv[:,0]=np.repeat(s.r.random(n),12)
        s.add(V.reshape(-1,3),FF,np.broadcast_to(T[None],V.shape).reshape(-1,3),np.broadcast_to(C,V.shape).reshape(-1,3),np.repeat(np.broadcast_to(A,(n,)),12),uv,slot)
def vnorm(V,F):
    n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); N=np.zeros_like(V)
    for i in range(3): np.add.at(N,F[:,i],n)
    return nz(N)
# leaf templates
OVAL=([(0,0,0),(.30,-.5,.10),(.30,.5,.10),(.68,-.40,.10),(.68,.40,.10),(1,0,0)],[(0,2,1),(1,2,4),(1,4,3),(3,4,5)])
LANCE=([(0,0,0),(.35,-.5,.12),(.35,.5,.12),(1,0,0)],[(0,2,1),(1,2,3)])
FOLD=([(0,0,0),(.38,-.5,.16),(.40,0,-.06),(.38,.5,.16),(1,0,0)],[(0,2,1),(0,3,2),(1,2,4),(2,3,4)])
IVY=([(0,0,0),(-.06,-.34,.05),(.30,-.62,.12),(.46,-.26,.05),(1,0,0),(.46,.26,.05),(.30,.62,.12),(-.06,.34,.05),(.36,0,-.06)],[(8,0,1)[::-1],(8,1,2)[::-1],(8,2,3)[::-1],(8,3,4)[::-1],(8,4,5)[::-1],(8,5,6)[::-1],(8,6,7)[::-1],(8,7,0)[::-1]])
GRAPE=([(0,0,0),(-.10,-.30,.08),(.16,-.60,.14),(.32,-.34,.06),(.62,-.52,.14),(.70,-.20,.05),(1,0,0),(.70,.20,.05),(.62,.52,.14),(.32,.34,.06),(.16,.60,.14),(-.10,.30,.08),(.34,0,-.07)],[(12,(i+1)%12,i) for i in range(12)])
PETAL=([(0,0,0),(.45,-.42,.05),(.45,.42,.05),(.92,-.34,.16),(1,0,.06),(.92,.34,.16)],[(0,2,1),(1,2,4),(1,4,3),(2,5,4)])
def frame(N,r,up=None):
    """for normals N: random tangent pair, or U pointing as near to `up` as it can"""
    q=r.normal(size=N.shape) if up is None else np.broadcast_to(up,N.shape)+r.normal(size=N.shape)*.45; U=nz(q-N*(q*N).sum(1,keepdims=True)); return U,np.cross(N,U)
def flowers(m,C,N,R,petals,col,center=None,tpl=PETAL,wide=.8,cup=.35,A=0.,jit=.10,cr=.24,tip=1.15,base=.85):
    """open flowers at points C facing N with radius R"""
    n=len(C); r=m.r; U,W=frame(N,r); R=np.broadcast_to(R,(n,)); a0=r.random(n)*6.283; col=np.broadcast_to(col,(n,3))*(1+r.uniform(-jit,jit,(n,1))); A=np.broadcast_to(A,(n,))
    for k in range(petals):
        a=a0+6.2832*k/petals; d=U*np.cos(a)[:,None]+W*np.sin(a)[:,None]; q=-U*np.sin(a)[:,None]+W*np.cos(a)[:,None]; u=nz(d+N*cup); f=nz(N-d*cup)
        m.leaves(*tpl,C,u,q,f,R,R*wide*(6.2832/petals)*.62,col,A,N=nz(N+d*.25),tip=tip,base=base)
    if center is not None: m.balls(C+N*(R*.10)[:,None],R*cr,center,A)
