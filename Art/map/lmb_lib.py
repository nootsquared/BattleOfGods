"""Landmark kit: plates with hammered relief, tubes, rivets, sculpted volumes. Plain Python; pieces are saved as npz and exported by lmb_fbx.py.
Vertex colour: R open to the air, G worn edge, B random per part, A ink. UV1: x how much green or lichen (0..1), y rubbed bright by hands (0..1)."""
import numpy as np, math, cv2, open3d as o3d, os, sys
from lmb_sdf import *
from lmb_sdf import tube as vtube
pi=math.pi; A_=np.array
def unit(v): v=np.asarray(v,float); return v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-12)
def bump(d,w): return np.exp(-(d/w)**2)
def rot(rz=0,rx=0,ry=0):
    a,b,c=[math.radians(t) for t in (rz,rx,ry)]; Z=A_([[math.cos(a),-math.sin(a),0],[math.sin(a),math.cos(a),0],[0,0,1]]); X=A_([[1,0,0],[0,math.cos(b),-math.sin(b)],[0,math.sin(b),math.cos(b)]]); Y=A_([[math.cos(c),0,math.sin(c)],[0,1,0],[-math.sin(c),0,math.cos(c)]]); return Z@X@Y
def gridq(R,C,cu=False,cv=False):
    i=np.arange(R*C).reshape(R,C)
    if cu: i=np.concatenate([i,i[:,:1]],1)
    if cv: i=np.concatenate([i,i[:1]],0)
    return np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4)
def gnorm(P,cu=False,cv=False):
    """normals of a sheet of points (rows, columns)"""
    du=np.roll(P,-1,1)-np.roll(P,1,1); dv=np.roll(P,-1,0)-np.roll(P,1,0)
    if not cu: du[:,0]=P[:,1]-P[:,0]; du[:,-1]=P[:,-1]-P[:,-2]
    if not cv: dv[0]=P[1]-P[0]; dv[-1]=P[-1]-P[-2]
    return unit(np.cross(du,dv))
def plate(P,ho,hi,cu=False,N=None):
    """a sheet of metal: outer face P+N*ho, inner face P-N*hi, edges closed. P rows x columns x 3"""
    if N is None: N=gnorm(P,cu)
    R,C,_=P.shape; ho=np.broadcast_to(ho,(R,C)); hi=np.broadcast_to(hi,(R,C)); a=P+N*ho[...,None]; b=P-N*hi[...,None]; V=np.concatenate([a.reshape(-1,3),b.reshape(-1,3)]); q=gridq(R,C,cu); n=R*C; Q=[q,q[:,::-1]+n]; i=np.arange(n).reshape(R,C)
    if cu: i=np.concatenate([i,i[:,:1]],1)
    def seam(e,fl): s=np.stack([e[:-1],e[:-1]+n,e[1:]+n,e[1:]],1); Q.append(s if not fl else s[:,::-1])
    seam(i[0],0); seam(i[-1],1)
    if not cu: seam(i[:,0],1); seam(i[:,-1],0)
    return V,np.concatenate(Q)
def frames(C):
    """steady frames along a line of points"""
    T=unit(np.gradient(C,axis=0)); u=np.cross(T[0],[0,0,1.]); u=u if np.linalg.norm(u)>.2 else np.cross(T[0],[0,1.,0]); u=unit(u); U=[u]
    for i in range(1,len(C)): u=u-T[i]*(u@T[i]); u=unit(u); U.append(u)
    U=A_(U); return T,U,np.cross(T,U)
def tube(C,r,seg=20,sec=None,rough=0,seed=0,caps=True):
    """round bar through points C. r number or per point; sec(angle, t)->radius factor"""
    C=np.asarray(C,float); n=len(C); T,U,W=frames(C); a=np.linspace(0,2*pi,seg,endpoint=False); r=np.broadcast_to(np.asarray(r,float),(n,)); f=np.ones((n,seg)) if sec is None else sec(a[None,:],np.linspace(0,1,n)[:,None])*np.ones((n,seg))
    P=C[:,None]+(U[:,None]*np.cos(a)[None,:,None]+W[:,None]*np.sin(a)[None,:,None])*(r[:,None]*f)[...,None]
    if rough: P=P+unit(P-C[:,None])*(pnoise(P.reshape(-1,3),rough[0],seed).reshape(n,seg)*rough[1])[...,None]
    V=P.reshape(-1,3); Q=gridq(n,seg,True)[:,::-1]
    if caps:
        m=len(V); V=np.concatenate([V,C[:1],C[-1:]]); j=np.arange(seg); k=(j+1)%seg; e=(n-1)*seg; Q=np.concatenate([Q,np.stack([j,k,np.full(seg,m),np.full(seg,m)],1),np.stack([e+k,e+j,np.full(seg,m+1),np.full(seg,m+1)],1)])
    V,Q=orient(V,Q); return V,Q
def lathe(prof,seg=48,sec=None):
    """(radius, z) from bottom to top, both ends closed by radius 0"""
    p=np.asarray(prof,float); a=np.linspace(0,2*pi,seg,endpoint=False); f=1 if sec is None else sec(a[None,:],p[:,1:]); r=p[:,:1]*f*np.ones((1,seg)); P=np.stack([r*np.cos(a),r*np.sin(a),np.repeat(p[:,1:],seg,1)],-1); return orient(P.reshape(-1,3),gridq(len(p),seg,True))
def orient(V,Q):
    """faces outwards (by volume)"""
    T=tri(Q); v=np.einsum('ij,ij->i',V[T[:,0]],np.cross(V[T[:,1]],V[T[:,2]])).sum(); return V,(Q if v>0 else Q[:,::-1])
def ball(c,r,sx=1,sy=1,sz=1,n=8,R=None):
    P=[(math.sin(t)*1.,-math.cos(t)) for t in np.linspace(0,pi,n+1)]; V,Q=lathe(P,n*2); V=V*A_([sx,sy,sz])*r; V=V if R is None else V@R.T; return V+A_(c),Q
def rivet(c,n,r,h=.55):
    """a hammered dome head sitting on a face"""
    n=unit(n); u=unit(np.cross(n,[.3,.2,1.])); w=np.cross(n,u); V,Q=lathe([(1.0,-.6),(1.03,0),(.93,.28*h/.55),(.62,.47*h/.55),(.0,.55*h/.55)],10); return A_(c)+(V[:,:1]*u+V[:,1:2]*w+V[:,2:]*n)*r,Q
class Kit:
    def __init__(s,name,seed=0): s.n=name; s.p=[]; s.r=np.random.default_rng(seed)
    def add(s,VQ,slot,green=.5,var=None,M=None,at=None):
        V,Q=VQ; V=np.asarray(V,float); V=V if M is None else V@np.asarray(M).T; V=V if at is None else V+A_(at); T=tri(Q); T=T[(T[:,0]!=T[:,1])&(T[:,1]!=T[:,2])&(T[:,0]!=T[:,2])]
        s.p.append([V,T,slot,s.r.random() if var is None else var,np.broadcast_to(green,(len(V),)).astype(float)]); return s
    def move(s,M=None,at=(0,0,0)):
        for q in s.p: q[0]=(q[0] if M is None else q[0]@np.asarray(M).T)+A_(at)
    def save(s,dist=3.,rays=40,extra=(),up=None):
        """bakes shade; `extra`: other solids that also throw shade (ground)"""
        V=np.concatenate([q[0] for q in s.p]); o=np.cumsum([0]+[len(q[0]) for q in s.p]); T=np.concatenate([q[1]+a for q,a in zip(s.p,o)]); S=[q[2] for q in s.p]; names=sorted(set(S),key=S.index); sl=np.concatenate([np.full(len(q[1]),names.index(q[2])) for q in s.p]); var=np.concatenate([np.full(len(q[0]),q[3]) for q in s.p]); gr=np.concatenate([q[4] for q in s.p])
        c=masks(V,T,scene((V,T),*extra),dist,rays); c[:,2]=var
        if hasattr(s,'dark'): n=len(s.dark); c[:n,3]=np.maximum(c[:n,3],s.dark*.93)
        z=np.zeros(len(V))
        if hasattr(s,'gold'): z[:len(s.gold)]=s.gold
        np.savez(rf"{W}\{s.n}.npz",P=V.astype(f32),T=T.astype(np.int32),slot=sl.astype(np.int32),names=names,col=c.astype(f32),uv1=np.stack([gr,z],1).astype(f32)); print("made",s.n,len(T),"tris",V.min(0).round(2),V.max(0).round(2),names,flush=True)
def reduce(P,Q,n):
    """fewer triangles, same shape"""
    m=o3d.geometry.TriangleMesh(o3d.utility.Vector3dVector(P),o3d.utility.Vector3iVector(tri(Q))); m=m.simplify_quadric_decimation(int(n)); return np.asarray(m.vertices),np.asarray(m.triangles)
def poly2(X,Z,pts):
    """signed distance in a plane to a closed outline (negative inside)"""
    p=np.asarray(pts,float); d=np.full(X.shape,1e9); s=np.ones_like(d)
    for i in range(len(p)):
        a,b=p[i],p[i-1]; e=b-a; wx,wy=X-a[0],Z-a[1]; t=np.clip((wx*e[0]+wy*e[1])/(e@e+1e-12),0,1); d=np.minimum(d,(wx-e[0]*t)**2+(wy-e[1]*t)**2); c1=Z>=a[1]; c2=Z<b[1]; c3=e[0]*wy>e[1]*wx; s=np.where((c1&c2&c3)|(~c1&~c2&~c3),-s,s)
    return s*np.sqrt(d)
def line2(X,Z,pts):
    """distance in a plane to an open line"""
    p=np.asarray(pts,float); d=np.full(X.shape,1e9)
    for a,b in zip(p,p[1:]): e=b-a; wx,wy=X-a[0],Z-a[1]; t=np.clip((wx*e[0]+wy*e[1])/(e@e+1e-12),0,1); d=np.minimum(d,(wx-e[0]*t)**2+(wy-e[1]*t)**2)
    return np.sqrt(d)
def spiral(c,r0,r1,turns,a0,n=60): t=np.linspace(0,1,n); a=a0+turns*2*pi*t; r=r0+(r1-r0)*t; return np.stack([c[0]+r*np.cos(a),c[1]+r*np.sin(a)],1)
def crack(a,b,n=9,j=.12,seed=0):
    """a jagged line between two points"""
    r=np.random.default_rng(seed); a,b=A_(a,float),A_(b,float); t=np.linspace(0,1,n)[:,None]; q=unit(A_([-(b-a)[1],(b-a)[0]])); return a+(b-a)*t+q*(r.normal(size=(n,1))*np.linalg.norm(b-a)*j)*np.sin(pi*np.clip(t,.05,.95))
def dents(P,n,r,depth,seed=0,lo=None,hi=None):
    """soft hammer or blow marks: how far to push in at loose points"""
    g=np.random.default_rng(seed); lo=P.min(0) if lo is None else A_(lo); hi=P.max(0) if hi is None else A_(hi); out=np.zeros(len(P)); idx=g.integers(0,len(P),n)
    for i in idx: rr=r*g.uniform(.6,1.5); q=((P-P[i])**2).sum(1)/rr**2; out+=depth*g.uniform(.4,1.2)*np.clip(1-q,0,1)**1.5
    return out
def ground(x,y):
    """height of the land or path"""
    H=np.where(np.isnan(FLOOR),TOP,FLOOR); return map_coordinates(H,[np.atleast_1d((np.asarray(y,float)+R)/C-.5),np.atleast_1d((np.asarray(x,float)+R)/C-.5)],order=1,mode='nearest')
# ---- pictures
LOOK=dict()          # slot -> (metal, green A, green B) for the pictures; the engine has its own copy in ue_lmb.py
import json
LOOK=json.load(open(B+r"\lmb_look.json")) if os.path.exists(B+r"\lmb_look.json") else {}
def view(items,cams,path,w=960,h=600,ground_=True,cols=2,sun=(-.45,-.72,.52),fov=80,bg=(.80,.83,.80)):
    """items: (name, at, yaw, scale, tilt). quick cel picture with the real colours"""
    from PIL import Image
    ms=[]; cs=[]
    for it in items:
        n,at,yaw=it[0],A_(it[1],float),it[2] if len(it)>2 else 0; s=it[3] if len(it)>3 else 1; tl=it[4] if len(it)>4 else (0,0); d=np.load(rf"{W}\{n}.npz",allow_pickle=True); P=d['P'].astype(float); T=d['T'].astype(np.int64); c=d['col']; u=d['uv1']; nm=[str(x) for x in d['names']]
        N=normals(P,T); g=np.clip(pnoise(P,1.3,3)*.5+.5,0,1); g2=pnoise(P,.6,9)*.5+.5; M=turn(yaw,*tl); P2=(P*s)@M.T+at; ms.append((P2,T)); K=np.zeros((len(P),3)); slotv=np.zeros(len(P),int); slotv[T.reshape(-1)]=np.repeat(d['slot'],3)
        for i,k in enumerate(nm):
            L=LOOK.get(k,dict(Tint=[.5,.5,.5],PatA=[.4,.5,.4],PatB=[.5,.6,.5],Pat=0)); m=slotv==i; t=A_(L["Tint"])*(.84+.3*c[m,2:3]); pat=u[m,0]*L.get("Pat",1)*(.55+.5*np.clip(1-c[m,0],0,1)+.35*np.clip(N[m,2],0,1)); k_=pat>g[m]*1.0; pc=np.where((g2[m]>.5)[:,None],A_(L["PatA"]),A_(L["PatB"])); q=np.where(k_[:,None],pc,t); rb=np.clip(u[m,1:2]*1.6-.25-.5*g2[m][:,None]*(u[m,1:2]<.95),0,1); q=q*(1-rb)+A_(L.get('Rub',[.5,.3,.12]))*rb; q=q*(1+.5*c[m,1:2]*(~k_)[:,None]); q=q*(.35+.65*sst(.1,.75,c[m,0]))[:,None]; q=q*(1-.8*c[m,3:4]); K[m]=q
        cs.append(np.clip(K,0,1)**(1/2.2))
    if ground_:
        P,Q=floor_mesh(); ms.append((P,Q)); cs.append(np.broadcast_to(A_([.56,.62,.30]),P.shape))
        for n in ("_trunk","_ribs","_spine","_arm","_head","_hand"):
            try: d=np.load(rf"{B}\blend\giant\{n}.npz"); ms.append((d['P'].astype(float),d['Q'].astype(np.int64))); cs.append(np.broadcast_to(A_([.66,.63,.55]),d['P'].shape))
            except Exception: pass
    sc=scene(*ms); VN=[normals(P,Q) for P,Q in ms]; TT=[tri(Q) for _,Q in ms]; L=unit(A_(sun)); I=[]
    for c in cams:
        x,y,z,yw,pt=c[:5]; fv=c[5] if len(c)>5 else fov; yw,pt=math.radians(yw),math.radians(pt); f=A_([math.cos(yw)*math.cos(pt),math.sin(yw)*math.cos(pt),math.sin(pt)]); r=A_([math.sin(yw),-math.cos(yw),0.]); up=np.cross(r,f); t=math.tan(math.radians(fv/2))
        a,b=np.meshgrid((np.arange(w)+.5)/w*2-1,1-(np.arange(h)+.5)/h*2); d=unit(f+a[...,None]*t*r+b[...,None]*t*h/w*up); o=np.broadcast_to(A_([x,y,z],float),d.shape); q=sc.cast_rays(o3d.core.Tensor(np.concatenate([o,d],-1).astype(f32))); th=q['t_hit'].numpy(); g=q['geometry_ids'].numpy(); pr=q['primitive_ids'].numpy(); uv=q['primitive_uvs'].numpy(); hit=np.isfinite(th); n=np.zeros(d.shape); col=np.zeros(d.shape)
        for i in range(len(ms)):
            m=hit&(g==i)
            if m.any(): T=TT[i][pr[m]]; k=uv[m]; w3=np.stack([1-k.sum(1),k[:,0],k[:,1]],1)[...,None]; n[m]=(VN[i][T]*w3).sum(1); col[m]=(cs[i][T]*w3).sum(1)
        n=unit(n); n=np.where(((n*d).sum(-1)>0)[...,None],-n,n); pos=o+d*np.where(hit,th,0)[...,None]; s=sc.cast_rays(o3d.core.Tensor(np.concatenate([pos+n*.04,np.broadcast_to(L,d.shape)],-1).astype(f32)))['t_hit'].numpy(); nl=(n@L)*np.isinf(s)
        lit=.42+.12*np.clip(n[...,2]*.5+.5,0,1)+.52*sst(.02,.12,nl)*(.78+.22*sst(.45,.55,nl)); im=col*(lit[...,None]**A_([.8,.95,.8])); im=np.where(hit[...,None],im,A_(bg)); dp=np.where(hit,th,400.); e=np.zeros_like(dp)
        for ax in (0,1): e=np.maximum(e,np.abs(np.roll(dp,1,ax)+np.roll(dp,-1,ax)-2*dp)/np.minimum(np.roll(dp,1,ax),np.roll(dp,-1,ax)))
        im=im*(1-.85*(e>.035))[...,None]; I.append((np.clip(im,0,1)*255).astype(np.uint8))
    while len(I)%cols: I.append(np.zeros_like(I[0]))
    Image.fromarray(np.vstack([np.hstack(I[i:i+cols]) for i in range(0,len(I),cols)])).save(path); print("picture",path,flush=True)
def turn(yaw=0,pitch=0,roll=0):
    """the same order the engine uses: roll about x, then pitch (nose up) about y, then yaw, all counter-clockwise seen from above"""
    a,b,c=[math.radians(t) for t in (yaw,pitch,roll)]; Z=A_([[math.cos(a),-math.sin(a),0],[math.sin(a),math.cos(a),0],[0,0,1]]); Y=A_([[math.cos(b),0,-math.sin(b)],[0,1,0],[math.sin(b),0,math.cos(b)]]); X=A_([[1,0,0],[0,math.cos(c),math.sin(c)],[0,-math.sin(c),math.cos(c)]]); return Z@Y@X
