"""Sculpting tools for the giant: signed distance volumes in map metres, meshing, shade masks, and a quick picture maker. Runs in plain Python (numpy, scipy, open3d)."""
import numpy as np, math, os, cv2, open3d as o3d
from scipy.ndimage import distance_transform_edt, gaussian_filter, map_coordinates, zoom
B=r"C:\BattleOfGods\Art\map"; W=B+r"\blend\giant"
F=np.load(B+r"\fields.npz"); C,R=float(F['C']),float(F['R']); FLOOR=F['floor']; COVER=F['cover']; GIANT=F['giant']; TOP=F['top']; NAMES=list(F['names']); ZONE=F['zone']
f32=np.float32
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b+(a-b)*h-k*h*(1-h)
def smax(a,b,k): return -smin(-a,-b,k)
def sst(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
class Vol:
    """box of voxels: X,Y,Z broadcastable coordinate arrays, d the distance (negative inside)"""
    def __init__(s,lo,hi,h):
        s.lo=np.array(lo,float); s.h=h; s.n=tuple(int(round((b-a)/h))+1 for a,b in zip(lo,hi)); s.hi=s.lo+h*(np.array(s.n)-1)
        s.X=(s.lo[0]+h*np.arange(s.n[0])).astype(f32)[:,None,None]; s.Y=(s.lo[1]+h*np.arange(s.n[1])).astype(f32)[None,:,None]; s.Z=(s.lo[2]+h*np.arange(s.n[2])).astype(f32)[None,None,:]
        s.d=np.full(s.n,50.,f32)
    def add(s,d,k=.5): s.d=smin(s.d,d.astype(f32),f32(k)) if k>0 else np.minimum(s.d,d)
    def cut(s,d,k=.3): s.d=smax(s.d,-d.astype(f32),f32(k)) if k>0 else np.maximum(s.d,-d)
    def pts(s): return np.stack(np.broadcast_arrays(s.X,s.Y,s.Z),-1).reshape(-1,3).astype(f32)
def noise3(v,s,seed=0,octaves=3,gain=.5):
    """soft cloudy noise about -1..1 with features s metres across"""
    out=0; amp=1; tot=0
    for o in range(octaves):
        n=tuple(max(4,int(math.ceil(m*v.h/s))+4) for m in v.n); r=np.random.default_rng(seed*31+o).normal(size=n).astype(f32)
        co=[np.arange(m)*v.h/s+1.3 for m in v.n]; G=zoomlin(r,co); out=out+amp*G; tot+=amp; amp*=gain; s=s/2.1
    return (out/tot*1.3).astype(f32)
def zoomlin(r,co):
    for ax,c in enumerate(co):
        i=np.floor(c).astype(int); t=(c-i).astype(f32); t=t*t*(3-2*t); sh=[1,1,1]; sh[ax]=-1; t=t.reshape(sh); r=np.take(r,i,ax)*(1-t)+np.take(r,i+1,ax)*t
    return r
def pnoise(P,s,seed=0,octaves=3,gain=.5):
    """the same kind of noise at loose points"""
    out=np.zeros(len(P),f32); amp=1; tot=0; r=np.random.default_rng(seed*31+7).normal(size=(48,48,48)).astype(f32)
    for o in range(octaves): out+=amp*map_coordinates(r,(P/s+o*13.7).T%47.,order=1,mode='wrap'); tot+=amp; amp*=gain; s/=2.1
    return out/tot*1.6
def ridge(P,s,seed=0): return 1-np.abs(pnoise(P,s,seed,2))*2.2
def capsule(v,a,b,ra,rb,sq=None):
    a,b=np.array(a,f32),np.array(b,f32); q=b-a; L=float(q@q); X,Y,Z=v.X-a[0],v.Y-a[1],v.Z-a[2]; t=np.clip((X*q[0]+Y*q[1]+Z*q[2])/L,0,1); X,Y,Z=X-t*q[0],Y-t*q[1],Z-t*q[2]
    if sq is not None: Z=Z/sq
    return np.sqrt(X*X+Y*Y+Z*Z)-(ra+(rb-ra)*t)
def ellipsoid(v,c,r,rot=None):
    X,Y,Z=v.X-c[0],v.Y-c[1],v.Z-c[2]
    if rot is not None:
        M=np.asarray(rot,f32); X,Y,Z=[M[i][0]*X+M[i][1]*Y+M[i][2]*Z for i in range(3)]
    k0=np.sqrt((X/r[0])**2+(Y/r[1])**2+(Z/r[2])**2); k1=np.sqrt((X/r[0]**2)**2+(Y/r[1]**2)**2+(Z/r[2]**2)**2)+1e-6; return k0*(k0-1)/k1
def tube(v,P,r,pad=3):
    """distance to a bent tube through points P with radii r, evaluated only near it"""
    P=np.asarray(P,float); r=np.asarray(r,float); d=np.full(v.n,50.,f32)
    for a,b,ra,rb in zip(P,P[1:],r,r[1:]):
        lo=np.minimum(a,b)-max(ra,rb)-pad; hi=np.maximum(a,b)+max(ra,rb)+pad; s=tuple(slice(max(0,int((l-o)/v.h)),max(0,int((u-o)/v.h)+2)) for l,u,o in zip(lo,hi,v.lo))
        q=b-a; L=q@q+1e-9; X,Y,Z=v.X[s[0]]-a[0],v.Y[:,s[1]]-a[1],v.Z[:,:,s[2]]-a[2]; t=np.clip((X*q[0]+Y*q[1]+Z*q[2])/L,0,1); D=np.sqrt((X-t*q[0])**2+(Y-t*q[1])**2+(Z-t*q[2])**2)-(ra+(rb-ra)*t); d[s]=np.minimum(d[s],D)
    return d
def spline(P,n=60):
    """Catmull-Rom through control rows (any columns)"""
    P=np.asarray(P,float); Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]); out=[]
    m=len(P)-1
    for u in np.linspace(0,m-1e-6,n): i=int(u); t=u-i; a,b,c,d=Q[i:i+4]; out.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
    return np.array(out)
def free(v,head=4.55,below=.0,special=None,cover_open=False,solid=None):
    """signed distance to the room people need: over every open walkable cell from the floor up to `head` above it (negative inside)"""
    xs=((v.X.ravel()+R)/C-.5); ys=((v.Y.ravel()+R)/C-.5)
    H=np.nan_to_num(FLOOR,nan=-99.); ok=(~np.isnan(FLOOR))&((COVER==0)|(COVER==2)|(COVER>=3)|cover_open)
    if solid is not None: ok=ok&~solid
    ix=np.clip(np.round(xs).astype(int),0,H.shape[1]-1); iy=np.clip(np.round(ys).astype(int),0,H.shape[0]-1); h=H[np.ix_(iy,ix)].T; o=ok[np.ix_(iy,ix)].T; hd=np.full(h.shape,head,f32)
    if special is not None: hd=special(v.X[:,:,0],v.Y[:,:,0],hd)
    M=o[:,:,None]&(v.Z>=h[:,:,None]-below)&(v.Z<=h[:,:,None]+hd[:,:,None])
    pt=F['pit'][np.ix_(iy,ix)].T; M|=pt[:,:,None]&(v.Z>-2.6)
    if not M.any(): return np.full(v.n,30.,f32)
    d=distance_transform_edt(~M).astype(f32)-distance_transform_edt(M).astype(f32); d=np.where(d>0,d-.5,d+.5); return gaussian_filter(d,1.)*v.h
OPENF=(~np.isnan(FLOOR))
E2=(distance_transform_edt(~OPENF)-distance_transform_edt(OPENF)).astype(f32)*C; E2=gaussian_filter(np.where(E2>0,E2-C/2,E2+C/2),1.)      # metres outside the walkable ground, negative on it
EP=(distance_transform_edt(~F['pit'])*C).astype(f32); GI=(distance_transform_edt(GIANT)*C).astype(f32); TOPS=gaussian_filter(np.where(OPENF|F['pit'],np.nan_to_num(TOP),TOP),2.)
def samp(A,v,x=None,y=None):
    X=v.X[:,0,0] if x is None else x; Y=v.Y[0,:,0] if y is None else y; gx,gy=np.meshgrid((X+R)/C-.5,(Y+R)/C-.5,indexing='ij'); return map_coordinates(np.nan_to_num(A).astype(f32),[gy,gx],order=1,mode='nearest').astype(f32)[:,:,None]
def bank(v,extra=0.,out=.10,lift=.18):
    """the plan's own banks as a solid, a hand's breadth proud of them, only where he lies"""
    e=samp(E2,v); t=samp(TOPS,v)+lift+extra-2.2*sst(1.6,0,samp(GI,v)); return smax((v.Z-t)*.85,np.broadcast_to(-(e+out),v.n),.5)
def coverblock(v,pts,z,r=.35,grow=.0):
    """a cover piece's own outline, standing up to z with a rounded top"""
    p=np.array(pts,f32); X,Y=v.X[:,:,0],v.Y[:,:,0]; d=np.full((v.n[0],v.n[1]),1e9,f32); s=np.ones_like(d)
    for i in range(len(p)):
        a,b=p[i],p[i-1]; e=b-a; wx,wy=X-a[0],Y-a[1]; t=np.clip((wx*e[0]+wy*e[1])/(e@e),0,1); d=np.minimum(d,(wx-e[0]*t)**2+(wy-e[1]*t)**2); c1=Y>=a[1]; c2=Y<b[1]; c3=e[0]*wy>e[1]*wx; f=(c1&c2&c3)|(~c1&~c2&~c3); s=np.where(f,-s,s)
    q=(s*np.sqrt(d)-grow)[:,:,None]; w0=q+r; w1=v.Z-z+r; return (np.minimum(np.maximum(w0,w1),0)+np.sqrt(np.maximum(w0,0)**2+np.maximum(w1,0)**2)-r).astype(f32)
def nets(v,d=None,iso=0.):
    """surface nets: smooth quads from the distance volume. returns verts (m), quads"""
    d=(v.d if d is None else d)-iso; s=d<0; n=d.shape; cs=np.zeros((n[0]-1,n[1]-1,n[2]-1),np.int8)
    for a in (0,1):
        for b in (0,1):
            for c in (0,1): cs+=s[a:n[0]-1+a,b:n[1]-1+b,c:n[2]-1+c]
    act=(cs>0)&(cs<8); I=np.argwhere(act); idx=np.full(act.shape,-1,np.int64); idx[act]=np.arange(len(I)); P=np.zeros((len(I),3)); w=np.zeros(len(I)); D={(a,b,c):d[I[:,0]+a,I[:,1]+b,I[:,2]+c] for a in (0,1) for b in (0,1) for c in (0,1)}
    for a in D:
        for ax in range(3):
            if a[ax]: continue
            b=tuple(a[i]+(i==ax) for i in range(3)); da,db=D[a],D[b]; x=(da<0)!=(db<0); t=np.where(x,da/np.where(x,da-db,1),0); p=np.tile(np.array(a,float),(len(I),1)); p[:,ax]+=t; P[x]+=p[x]; w+=x
    P=(I+P/w[:,None])*v.h+v.lo; Q=[]
    for ax in range(3):
        u,q=[(1,2),(2,0),(0,1)][ax]; sa=[slice(None)]*3; sb=[slice(None)]*3; sa[ax]=slice(0,-1); sb[ax]=slice(1,None); s0,s1=s[tuple(sa)],s[tuple(sb)]
        for fl in (0,1):
            E=np.argwhere(s0&~s1 if fl==0 else ~s0&s1); ok=(E[:,u]>0)&(E[:,q]>0)&(E[:,u]<n[u]-1)&(E[:,q]<n[q]-1); E=E[ok]; c=[]
            for du,dq in ((-1,-1),(0,-1),(0,0),(-1,0)): e=E.copy(); e[:,u]+=du; e[:,q]+=dq; c.append(idx[e[:,0],e[:,1],e[:,2]])
            c=np.stack(c,1); Q.append(c if fl==0 else c[:,::-1])
    return P,np.concatenate(Q)
def tri(Q): return np.concatenate([Q[:,[0,1,2]],Q[:,[0,2,3]]]) if Q.shape[1]==4 else Q
def normals(P,Q):
    T=tri(Q); a,b,c=P[T[:,0]],P[T[:,1]],P[T[:,2]]; n=np.cross(b-a,c-a); N=np.zeros_like(P)
    for i in range(3):
        for k in range(3): N[:,k]+=np.bincount(T[:,i],n[:,k],len(P))
    return N/(np.linalg.norm(N,axis=1,keepdims=True)+1e-12)
def relax(P,Q,it=1,k=.5):
    E=np.concatenate([Q[:,[i,(i+1)%Q.shape[1]]] for i in range(Q.shape[1])]); a,b=E[:,0],E[:,1]; c=np.bincount(a,minlength=len(P))+np.bincount(b,minlength=len(P))+1e-9
    for _ in range(it):
        S=np.stack([np.bincount(a,P[b,j],len(P))+np.bincount(b,P[a,j],len(P)) for j in range(P.shape[1])],1)/c[:,None]; P=P+(S-P)*k
    return P
def drop_bits(P,Q,least=400):
    """throws away loose scraps smaller than `least` faces"""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    a=np.concatenate([Q[:,0]]*(Q.shape[1]-1)); b=np.concatenate([Q[:,i] for i in range(1,Q.shape[1])]); n,l=connected_components(coo_matrix((np.ones(len(a)),(a,b)),(len(P),)*2),directed=False); s=np.bincount(l[Q[:,0]],minlength=n); k=s[l]>=least; return pick(P,Q,k)[:2]
def pick(P,Q,k):
    m=np.cumsum(k)-1; q=k[Q].all(1); return P[k],m[Q[q]],k
def scene(*ms):
    s=o3d.t.geometry.RaycastingScene()
    for P,Q in ms: s.add_triangles(o3d.core.Tensor(P.astype(f32)),o3d.core.Tensor(tri(Q).astype(np.uint32)))
    return s
def mesh_sdf(sc,v,pad=None):
    """signed distance of a (roughly closed) mesh over a volume"""
    out=np.empty(v.n,f32)
    for i in range(0,v.n[0],16):
        p=np.stack(np.broadcast_arrays(v.X[i:i+16],v.Y,v.Z),-1).astype(f32); out[i:i+16]=sc.compute_signed_distance(o3d.core.Tensor(p),nsamples=3).numpy()
    return out
def masks(P,Q,sc,dist=4.,rays=24,seed=1,moss=None):
    """vertex colour: R open sky/cavity, G worn edges, B variation, A crevice ink"""
    N=normals(P,Q); E=np.concatenate([Q[:,[i,(i+1)%Q.shape[1]]] for i in range(Q.shape[1])]); a,b=E[:,0],E[:,1]; d=P[b]-P[a]; d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-9
    c=np.bincount(a,(d*N[a]).sum(1),len(P))+np.bincount(b,-(d*N[b]).sum(1),len(P)); c/=np.bincount(a,minlength=len(P))+np.bincount(b,minlength=len(P))+1e-9
    c=relax(c[:,None],Q,1)[:,0]; r=np.random.default_rng(seed); ao=np.zeros(len(P))
    for k in range(0,rays):
        q=r.normal(size=(len(P),3)); q/=np.linalg.norm(q,axis=1,keepdims=True); q=q+N*1.02; q/=np.linalg.norm(q,axis=1,keepdims=True); rr=np.concatenate([P+N*.04,q],1).astype(f32); h=sc.cast_rays(o3d.core.Tensor(rr))['t_hit'].numpy(); ao+=np.clip(h/dist,0,1)
    ao=relax((ao/rays)[:,None],Q,1)[:,0]; return np.clip(np.stack([ao,np.clip((-c-.06)*4,0,1),np.full(len(P),.5),np.clip((c-.07)*4,0,1)],1),0,1)
def save(name,P,Q,col=None,mat="BStone",N=None,uv=None):
    np.savez(rf"{W}\{name}.npz",P=P.astype(f32),Q=Q.astype(np.int32),col=(np.ones((len(P),4)) if col is None else col).astype(f32),mat=mat); print("saved",name,len(P),"verts",len(tri(Q)),"tris",P.min(0).round(1),P.max(0).round(1),flush=True)
def load(name): d=np.load(rf"{W}\{name}.npz"); return d['P'].astype(float),d['Q'].astype(np.int64),d['col']
def sweep(c,rx,ry=None,m=24,shape=None,ref=(0,0,1),cap=True):
    """a tube of any cross-section along path c. shape(angle, i)-> radius factor"""
    c=np.asarray(c,float); n=len(c); T=np.gradient(c,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True); U=np.zeros_like(c); u=np.cross(T[0],ref); u/=np.linalg.norm(u)+1e-9
    for i in range(n): u=u-T[i]*(u@T[i]); u/=np.linalg.norm(u)+1e-9; U[i]=u
    V=np.cross(T,U); a=np.linspace(0,2*math.pi,m,endpoint=False); ry=rx if ry is None else ry; rx,ry=[np.broadcast_to(np.asarray(q,float),(n,)) for q in (rx,ry)]; f=np.ones((n,m)) if shape is None else np.stack([shape(a,i) for i in range(n)])
    P=c[:,None]+U[:,None]*(np.cos(a)*f*rx[:,None])[...,None]+V[:,None]*(np.sin(a)*f*ry[:,None])[...,None]; P=P.reshape(-1,3); i=np.arange(n*m).reshape(n,m); j=np.roll(i,-1,1); Q=np.stack([i[:-1],j[:-1],j[1:],i[1:]],-1).reshape(-1,4)
    if cap:
        P=np.vstack([P,c[:1]-T[:1]*rx[0]*.5,c[-1:]+T[-1:]*rx[-1]*.5]); k=n*m; Q=np.vstack([Q,np.stack([i[0],np.full(m,k),j[0],j[0]],-1),np.stack([j[-1],np.full(m,k+1),i[-1],i[-1]],-1)])
    return P,Q
def fuse(L):
    P=[];Q=[];o=0
    for p,q in L: P.append(p); Q.append(q+o); o+=len(p)
    return np.vstack(P),np.vstack(Q)
def floor_mesh():
    """the plan's floor and banks, for pictures only"""
    H=np.where(np.isnan(FLOOR),TOP,FLOOR)[::2,::2].astype(float); n=H.shape[0]; c=(np.arange(n)*2+.5)*C-R; X,Y=np.meshgrid(c,c); P=np.stack([X,Y,H-.03],-1).reshape(-1,3); i=np.arange(n*n).reshape(n,n); return P,np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4)
def shoot(ms,cams,path,w=960,h=540,ground=True,fov=80,sun=(-.45,-.72,.52),cols=2):
    """quick cel picture. cams: (x,y,z,yaw,pitch[,fov])"""
    ms=list(ms); 
    if ground: ms=ms+[floor_mesh()]
    sc=scene(*ms); Ns=[]
    for P,Q in ms: T=tri(Q); n=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]); Ns.append(n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-9))
    VN=[normals(P,Q) for P,Q in ms]; L=np.array(sun)/np.linalg.norm(sun); I=[]
    for c in cams:
        x,y,z,yw,pt=c[:5]; fv=c[5] if len(c)>5 else fov; yw,pt=math.radians(yw),math.radians(pt); f=np.array([math.cos(yw)*math.cos(pt),math.sin(yw)*math.cos(pt),math.sin(pt)]); r=np.array([math.sin(yw),-math.cos(yw),0.]); u=np.cross(r,f); t=math.tan(math.radians(fv/2))
        a,b=np.meshgrid((np.arange(w)+.5)/w*2-1,1-(np.arange(h)+.5)/h*2); d=f+a[...,None]*t*r+b[...,None]*t*h/w*u; d/=np.linalg.norm(d,axis=-1,keepdims=True); o=np.broadcast_to(np.array([x,y,z]),d.shape)
        q=sc.cast_rays(o3d.core.Tensor(np.concatenate([o,d],-1).astype(f32))); th=q['t_hit'].numpy(); g=q['geometry_ids'].numpy(); pr=q['primitive_ids'].numpy(); uv=q['primitive_uvs'].numpy(); hit=np.isfinite(th); n=np.zeros(d.shape)
        for i,(P,Q) in enumerate(ms):
            m=hit&(g==i)
            if m.any(): T=tri(Q)[pr[m]]; k=uv[m]; n[m]=VN[i][T[:,0]]*(1-k.sum(1))[:,None]+VN[i][T[:,1]]*k[:,:1]+VN[i][T[:,2]]*k[:,1:]
        n/=np.linalg.norm(n,axis=-1,keepdims=True)+1e-9; pos=o+d*np.where(hit,th,0)[...,None]; s=sc.cast_rays(o3d.core.Tensor(np.concatenate([pos+n*.05,np.broadcast_to(L,d.shape)],-1).astype(f32)))['t_hit'].numpy(); nl=(n@L)*np.isinf(s)
        lit=.34+.16*np.clip(n[...,2]*.5+.5,0,1)+.5*sst(.02,.16,nl)*(.75+.25*sst(.45,.6,nl)); base=np.where((g==len(ms)-1)[...,None]&ground,np.array([.42,.62,.45]),np.array([.70,.80,.86])); im=base*lit[...,None]; im=np.where(hit[...,None],im,np.array([.95,.85,.72])); fog=1-np.exp(-np.where(hit,th,0)/260); im=im*(1-fog[...,None])+fog[...,None]*np.array([.95,.85,.72]); I.append((np.clip(im,0,1)**.8*255).astype(np.uint8))
    while len(I)%cols: I.append(np.zeros_like(I[0]))
    cv2.imwrite(path,np.vstack([np.hstack(I[i:i+cols]) for i in range(0,len(I),cols)]))
