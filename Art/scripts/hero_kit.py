"""Shared: rays onto the body, shells with rolled edges, sweeps, weights."""
import bpy, json, math, numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
H=r"C:\BattleOfGods\Art\hero"+"\\"
def getv(o): v=np.empty(len(o.data.vertices)*3,'f'); o.data.vertices.foreach_get("co",v); return v.reshape(-1,3).astype('f8')
MJ={k:np.array([r[3] for r in v['m'][:3]]) for k,v in json.load(open(H+"manny_bones.json")).items()}
def nz(v): return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def g1(x,s,ax,wrap):
    if s<=0: return x
    n=int(s*3)+1; k=np.exp(-.5*(np.arange(-n,n+1)/s)**2); k/=k.sum(); m='wrap' if wrap else 'edge'; pad=[(0,0)]*x.ndim; pad[ax]=(n,n); 
    q=np.pad(x,pad,mode=m); return np.apply_along_axis(lambda r:np.convolve(r,k,'valid'),ax,q)
class Body:
    def __init__(s,o):
        s.P=getv(o); s.F=[p.vertices[:] for p in o.data.polygons]; d=np.load(H+"w_lo.npz"); s.names=list(d["names"]); s.W=d["W"].astype('f8'); s.full=BVHTree.FromPolygons(s.P.tolist(),s.F)
    def part(s,test):                                                               # only faces whose vertices pass
        ok=test(s.P,lambda *k:sum(s.W[:,i] for i,n in enumerate(s.names) if any(q in n for q in k))); return BVHTree.FromPolygons(s.P.tolist(),[f for f in s.F if all(ok[i] for i in f)])
def cast(T,O,D,last=False):
    sh=O.shape[:-1]; r=np.full(sh,np.nan)
    for ix in np.ndindex(*sh):
        o_,d=Vector(O[ix]),Vector(D[ix]); h=T.ray_cast(o_,d,1.0); 
        while last and h[0] is not None:
            r[ix]=(h[0]-Vector(O[ix])).length; h=T.ray_cast(h[0]+d*1e-4,d,1.0)
        if not last and h[0] is not None: r[ix]=h[3]
    return r
def fill(r,wrap):
    for i in range(r.shape[0]):
        x=r[i]; b=np.isnan(x); n=len(x)
        if b.all(): continue
        k=np.arange(n); g=k[~b]
        x[b]=np.interp(k[b],np.concatenate([g-n,g,g+n]),np.tile(x[~b],3)) if wrap else np.interp(k[b],g,x[~b])
    for j in range(r.shape[1]):
        x=r[:,j]; b=np.isnan(x)
        if b.any() and not b.all(): k=np.arange(len(x)); x[b]=np.interp(k[b],k[~b],x[~b])
    return r
PIECES=[]
def normals(P,wrap):
    du=np.roll(P,-1,1)-np.roll(P,1,1) if wrap else np.gradient(P,axis=1); dv=np.gradient(P,axis=0); return nz(np.cross(du,dv))
def shell(name,P,wrap=False,thick=.004,lip=.010,out=None,mat="Gear",w=None,flip=False,uvw=None,relief=None,seam=True):
    """P[v,u,3], v runs bottom to top. Rolled rim all round, tile sized in metres."""
    nv,nu=P.shape[:2]; N=normals(P,wrap)
    c=out if out is not None else P.mean((0,1)); 
    if out is None and np.einsum('ijk,ijk->',N,P-c)<0: N=-N
    if out is not None and np.einsum('ijk,k->',N,np.array(out))<0: N=-N
    if flip: N=-N
    if relief is not None: P=P+N*relief[...,None]
    lu=np.linalg.norm(np.diff(P,axis=1),axis=2).sum(1).mean(); lv=np.linalg.norm(np.diff(P,axis=0),axis=2).sum(0).mean()
    u=np.linspace(0,1,nu+(1 if wrap else 0)); v=np.linspace(0,1,nv)
    if wrap: P=np.concatenate([P,P[:,:1]],1); N=np.concatenate([N,N[:,:1]],1); nu+=1
    q_=slice(int(nv*.3),max(int(nv*.8),int(nv*.3)+1)); ku=np.r_[0,np.cumsum(np.linalg.norm(np.diff(g1(P,2,1,False),axis=1),axis=2)[q_].mean(0))]; ku/=ku[-1]; kv=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=2).mean(1))]; kv/=kv[-1]      # texture follows true length, so drawn circles stay round
    stp=[(0,0),(.0,-.35),(.0,-1.0),(lip,-1.0)] if thick>0 else [(0,0)]
    def padidx(n,L,dbl):
        a=[(0,0,0)]*0; h=L/(n-1); A=[]
        if dbl:
            for ins,dn in reversed(stp[1:]): A.append((min(ins/h,n/2-.5),dn))
        A+= [(i,0) for i in range(n)]
        if dbl:
            for ins,dn in stp[1:]: A.append((n-1-min(ins/h,n/2-.5),dn))
        return A
    Iv=padidx(nv,lv,thick>0); Iu=padidx(nu,lu,thick>0 and not wrap)
    def samp(X,a,b):
        a0=int(min(a,nv-2)); b0=int(min(b,nu-2)); fa,fb=a-a0,b-b0; return (X[a0,b0]*(1-fa)+X[a0+1,b0]*fa)*(1-fb)+(X[a0,b0+1]*(1-fa)+X[a0+1,b0+1]*fa)*fb
    V=[];UV=[]
    for a,da in Iv:
        for b,db in Iu: d=min(da,db); V.append(samp(P,a,b)+samp(N,a,b)*(d*thick)); UV.append((float(np.interp(b,np.arange(nu),ku)),float(np.interp(a,np.arange(nv),kv))))
    M=len(Iu); F=[(i*M+j,i*M+j+1,(i+1)*M+j+1,(i+1)*M+j) for i in range(len(Iv)-1) for j in range(M-1)]
    V=np.array(V); a,b,c_=V[F[len(F)//2][0]],V[F[len(F)//2][1]],V[F[len(F)//2][3]]; i=len(Iv)//2; j=M//2; q=i*M+j
    if np.dot(np.cross(V[q+1]-V[q],V[q+M]-V[q]),samp(N,Iv[i][0],Iu[j][0]))<0: F=[f[::-1] for f in F]
    return add(name,V,F,UV,(lu,lv) if uvw is None else uvw,mat,w)
def add(name,V,F,UV,size,mat="Gear",w=None):
    me=bpy.data.meshes.new(name); me.from_pydata(np.asarray(V).tolist(),[],F); uv=me.uv_layers.new(name="UVMap"); L=np.empty(len(me.loops),'i'); me.loops.foreach_get("vertex_index",L); uv.data.foreach_set("uv",np.array(UV,'f')[L].ravel()); me.polygons.foreach_set("use_smooth",[True]*len(me.polygons)); me.update()
    o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); o["size"]=[float(size[0]),float(size[1])]; o["mat"]=mat; o["w"]=json.dumps(w); PIECES.append(o); return o
def tubepath(Q,r,n=10,taper=None,prof=None):
    """sweep a round or custom section along points, returns grid [i,n,3]"""
    Q=np.asarray(Q,float); T=nz(np.gradient(Q,axis=0)); up=np.array([0,0,1.]) if abs(T[0][2])<.9 else np.array([0,1.,0]); A=[]; x=nz(np.cross(up,T[0]))
    for i in range(len(Q)):
        x=nz(x-T[i]*np.dot(x,T[i])); y=np.cross(T[i],x); a=np.linspace(0,2*math.pi,n,endpoint=False); rr=r*(taper[i] if taper is not None else 1); A.append(Q[i]+np.outer(np.cos(a)*rr,x)+np.outer(np.sin(a)*rr,y))
    return np.array(A)
def frame(ax,ref):
    z=nz(np.asarray(ax,float)); x=np.asarray(ref,float); x=nz(x-z*np.dot(x,z)); return x,np.cross(z,x),z
def limb(T,a,b,t0,t1,nv,nu,ref,ang=None,clear=.004,sm=(2,2),off=0.,last=True,bend=None,rmax=None):
    """grid of points wrapped round a limb from a to b. angle 0 faces ref"""
    a,b=np.asarray(a,float),np.asarray(b,float); x,y,z=frame(b-a,ref); wrap=ang is None; th=np.linspace(0,2*math.pi,nu,endpoint=False) if wrap else np.radians(np.linspace(ang[0],ang[1],nu)); tt=np.linspace(t0,t1,nv); O=np.zeros((nv,nu,3)); D=np.zeros((nv,nu,3))
    for i,t in enumerate(tt): O[i]=a+(b-a)*t; D[i]=np.outer(np.cos(th),x)+np.outer(np.sin(th),y)
    r=cast(T,O,D,last); r=np.where(r>rmax,np.nan,r) if rmax else r; r=fill(r,wrap); rs=g1(g1(r,sm[0],0,False),sm[1],1,wrap); r=np.maximum(rs,r+clear*.0)+clear; r=g1(g1(r,.8,0,False),.8,1,wrap); r=np.maximum(r,.0)
    if callable(off): TH,TT=np.meshgrid(th,np.linspace(0,1,nv)); r=r+off(TH,TT)
    else: r=r+off
    return O+D*r[...,None]
