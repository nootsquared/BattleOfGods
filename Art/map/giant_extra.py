"""What belongs to the giant but is not his body: gold ring, heart with its roots, gold tear, braid. python giant_extra.py ring heart tear braid"""
import sys; from giant_lib import *; import giant_head as GH
from giant_see import get
def put(n,P,Q,c,mats,mi=None): np.savez(W+rf"\{n}.npz",P=P.astype(f32),Q=Q.astype(np.int32),col=c.astype(f32),mat=mats,**({} if mi is None else dict(mi=mi.astype(np.int32)))); print(n,len(P),len(Q),P.min(0).round(2),P.max(0).round(2),flush=True)
def fix(Q): return Q          # quads with a doubled corner become triangles in the exporter
def ring():
    d=np.load(W+r"\ring.npz"); c,t,r=d['c'],d['t'],float(d['r']); a=np.linspace(0,2*math.pi,97)[:-1]; u=np.array([0,1.,0]); w=np.cross(t,u); w/=np.linalg.norm(w); w=w if w[0]<0 else -w          # w: the back of the finger, where the stone sits
    prof=[(-.03,-.62),(.10,-.66),(.24,-.60),(.27,-.50),(.19,-.44),(.19,-.38),(.33,-.30),(.38,0),(.33,.30),(.19,.38),(.19,.44),(.27,.50),(.24,.60),(.10,.66),(-.03,.62)]; R_=r+.10
    G=np.array([[c+(u*math.sin(q)+w*math.cos(q))*(R_+h)+t*z for q in a] for h,z in prof]); n,m=G.shape[:2]; i=np.arange(n*m).reshape(n,m); j=np.roll(i,-1,1); Q=np.stack([i[:-1],i[1:],j[1:],j[:-1]],-1).reshape(-1,4); L=[(G.reshape(-1,3),Q)]
    for k in range(48):                                      # beads along both rims
        q=2*math.pi*k/48+.03
        for z in (-.56,.56):
            o=c+(u*math.sin(q)+w*math.cos(q))*(R_+.30)+t*z; B=[(0,.11),(.06,.10),(.10,.05),(.115,0)]; e=u*math.sin(q)+w*math.cos(q); f=np.cross(e,t); b=np.linspace(0,2*math.pi,9)[:-1]; S=np.array([[o+e*h+(t*math.cos(x)+f*math.sin(x))*s for x in b] for h,s in B]); L.append((S.reshape(-1,3),np.stack([np.arange(24).reshape(3,8),np.roll(np.arange(24).reshape(3,8),-1,1),np.roll(np.arange(8,32).reshape(3,8),-1,1),np.arange(8,32).reshape(3,8)],-1).reshape(-1,4)))
    def oval(h,s,z=1.0,N=40): x=np.linspace(0,2*math.pi,N,endpoint=False); return np.array([c+w*(R_+h)+t*math.cos(q)*s*z+u*math.sin(q)*s*1.28 for q in x])
    def stack(rows,flat=False): V=np.vstack(rows); k=len(rows[0]); I=np.arange(len(V)).reshape(-1,k); J=np.roll(I,-1,1); return V,np.stack([I[:-1],J[:-1],J[1:],I[1:]],-1).reshape(-1,4)
    L.append(stack([oval(.1,1.0),oval(.42,1.10),oval(.55,1.12),oval(.62,1.04),oval(.62,.93),oval(.50,.88)]))
    for k in range(8): x=2*math.pi*(k+.5)/8; o=c+w*(R_+.5)+t*math.cos(x)*1.02+u*math.sin(x)*1.30; L.append(sweep([o,o+w*.35,o+w*.50-(t*math.cos(x)+u*math.sin(x))*.16],[.13,.12,.07],m=8))
    g=fuse(L); st=stack([oval(.40,.90,N=12),oval(.62,.90,N=12),oval(.86,.62,N=12),oval(.93,.40,N=12),oval(.935,.02,N=12)]); P,Q=fuse([g,st]); mi=np.r_[np.zeros(len(g[1])),np.ones(len(st[1]))]; col=masks(P,Q,scene((P,Q)),.8,16); put("SM_G_Ring",P,Q,col,"Gold,GRuby",mi)
def heart():
    v=Vol((-4,-3.4,-3.8),(4,3.4,4.6),.07); X,Y,Z=v.X,v.Y,v.Z; e=lambda c,r: ellipsoid(v,c,r); d=e((-.45,0,-.35),(2.05,1.75,2.5)); d=smin(d,e((.95,.1,.35),(1.6,1.55,1.75)),.7); d=smin(d,e((-.1,.05,-1.9),(1.1,1.0,1.35)),.6); d=smin(d,e((1.45,-.2,1.55),(.95,1.0,.9)),.35); d=smin(d,e((-1.5,-.2,1.45),(.95,1.0,.85)),.35)
    T=lambda P,r: tube(v,spline(P,24),np.interp(np.linspace(0,1,24),np.linspace(0,1,len(r)),r),1.5); ao=[(.0,0,1.2),(.05,-.1,2.7),(.75,0,3.55),(1.75,.1,3.25),(2.1,.2,2.35)]; d=smin(d,T(ao,[.85,.75,.68,.62,.6]),.25); d=smin(d,T([(-.7,-.5,1.0),(-.95,-.45,2.4),(-1.55,-.3,3.1),(-2.2,-.1,3.25)],[.7,.62,.55,.5]),.22); d=smin(d,T([(-1.75,.3,1.2),(-1.95,.35,2.5),(-1.9,.4,3.4)],[.5,.46,.42]),.2)
    for P in ([(.45,.1,3.3),(.5,.15,4.2)],[(1.05,.1,3.4),(1.2,.15,4.25)]): d=smin(d,T(P,[.30,.27]),.12)
    for c,n in (((2.1,.2,2.35),(0,0,-1)),((-2.2,-.1,3.25),(-1,0,.1)),((-1.9,.4,3.4),(0,0,1)),((.5,.15,4.2),(0,0,1)),((1.2,.15,4.25),(0,0,1))): q=(X-c[0])*n[0]+(Y-c[1])*n[1]+(Z-c[2])*n[2]; r=np.sqrt(np.maximum((X-c[0])**2+(Y-c[1])**2+(Z-c[2])**2-q*q,0)); d=np.where(r<1.0,np.maximum(d,np.where(q>-1.2,q,-9)),d); d=np.where((r<1.),smax(d,-np.maximum(r-(.38 if abs(n[0])+abs(n[2])>0 and c[2]<3.3 else .18),-(q+.45)),.05),d)
    v.d=d.astype(f32)+.03*noise3(v,1.1,3,3)
    V=[[(-.2,-1.7,1.1),(.1,-1.8,.2),(-.05,-1.75,-.9),(-.35,-1.35,-2.1),(-.3,-.8,-3.0)],[(.1,-1.8,.2),(.9,-1.65,-.35),(1.5,-1.1,-1.1)],[(-.05,-1.75,-.8),(-.95,-1.55,-1.2),(-1.6,-.9,-1.6)],[(1.9,-.9,.9),(2.1,-.6,0),(1.9,-.6,-.9)],[(-1.9,-.9,.6),(-2.2,-.6,-.3),(-2.0,-.5,-1.2)],[(.2,1.75,1.1),(.1,1.8,-.2),(-.2,1.5,-1.6)],[(.1,1.8,-.1),(1.1,1.5,-.7)]]
    P,Q=nets(v); P,Q=drop_bits(P,Q,500); P=relax(P,Q,2,.4); sc=scene((P,Q)); L=[(P,Q)]
    for c in V:
        c=spline(c,26); k=sc.compute_closest_points(o3d.core.Tensor(c.astype(f32)))['points'].numpy().astype(float); k=relax(k,np.stack([np.arange(25),np.arange(1,26)],1),1,.5); L.append(sweep(k,np.linspace(.17,.08,26),m=10))
    P,Q=fuse(L); col=masks(P,Q,scene((P,Q)),1.6,22); mi=np.zeros(len(Q)); P1,Q1,c1=P,Q,col; put("SM_G_Heart",P1,Q1,c1,"GHeart",mi)
    # the roots it hangs from, slung between two pairs of ribs (map metres, heart at HC)
    H0=np.array(HC); L=[]; rnd=np.random.default_rng(4)
    ends=[(60.0,27.2,10.2),(59.8,25.6,11.2),(61.0,29.0,8.2),(76.9,27.2,10.4),(77.0,25.8,11.4),(76.4,29.0,8.4),(60.2,24.2,12.0),(77.1,24.4,12.1)]
    wrap=scene((P1*1.02+H0,Q1))
    for i,e in enumerate(ends):
        e=np.array(e); s=-1 if e[0]<68 else 1; a=H0+np.array([s*2.6,-.6+.5*math.sin(i*2.1),1.3-.55*(i%3)]); m=(e+a)/2+np.array([0,0,-.9-.3*(i%3)]); p=[e+(e-a)*.10*np.array([1,1,0]),e,e*.6+m*.4+(0,.2*math.sin(i),-.1),m,a]; th=np.linspace(0,1.25*math.pi+.5*(i%3),9)[1:]; z0=a[2]-H0[2]
        for t in th: p.append(H0+np.array([s*2.75*math.cos(t),(-1 if i%2 else 1)*2.4*math.sin(t),z0-(.35+.25*(i%3))*t]))
        c=spline(p,110); k=52; far=np.arange(110)>=k; cl=wrap.compute_closest_points(o3d.core.Tensor(c.astype(f32)))['points'].numpy(); w=sst(44,60,np.arange(110))[:,None]; o=(cl-H0)/np.linalg.norm(cl-H0,axis=1,keepdims=True); c=c*(1-w)+(cl+o*.10)*w; c=relax(c,np.stack([np.arange(109),np.arange(1,110)],1),4,.5); r=np.interp(np.linspace(0,1,110),[0,.3,.5,1],[.42,.27,.26,.06])*(1+.12*np.sin(np.arange(110)*.55+i))
        L.append(sweep(c,r,m=14,shape=lambda a,j: 1+.16*np.cos(3*a+j*.16)+.06*np.cos(7*a-j*.1)))
        for q in range(3):                                   # hair roots hanging
            j=int(rnd.integers(8,48)); b=c[j]; ln=rnd.uniform(.7,1.6); L.append(sweep(spline([b,b+(rnd.normal()*.12,rnd.normal()*.12,-ln*.5),b+(rnd.normal()*.3,rnd.normal()*.3,-ln)],10),np.linspace(.07,.015,10),m=6))
    P,Q=fuse(L); put("SM_G_HeartRoots",P,Q,masks(P,Q,scene((P,Q),(P1+H0,Q1)),1.5,18),"GRoot")
HC=(68.4,33.6,9.4)
def tear():
    P,Q=get("head"); sc=scene((P,Q)); N=normals(P,Q); T=tri(Q)
    def snap(p):
        r=sc.compute_closest_points(o3d.core.Tensor(p[None].astype(f32))); t=T[int(r['primitive_ids'].numpy()[0])]; return r['points'].numpy()[0].astype(float),N[t].mean(0)/np.linalg.norm(N[t].mean(0))
    L=[]
    for q0 in ((.62,-2.35,2.36),(-.78,-2.3,2.36)):
        p,n=snap(GH.to_map(np.array([q0]))[0]); c=[p+n*.05]
        for i in range(400):
            g=np.array([0,0,-1.]); g=g-n*(g@n); s=np.linalg.norm(g)
            if s<.12 or n[2]<-.72: break
            q,n2=snap(p+g/s*.12); 
            if np.linalg.norm(q-p)<.02: break
            p,n=q,(n*.6+n2*.4); n/=np.linalg.norm(n); c.append(p+n*.06)
            if p[2]<3.2: break
        c=np.array(c); print("tear",len(c),c[0].round(1),c[-1].round(1)); c=relax(c,np.stack([np.arange(len(c)-1),np.arange(1,len(c))],1),6,.5); u=np.linspace(0,1,len(c)); w=.20+.10*np.sin(u*19)*(u>.1)+.16*np.exp(-((u-.03)/.03)**2)
        L.append(sweep(c,w,w*.62,m=14)); e=c[-1]
        drop=spline([e,e+(0,0,-.5),e+(0,0,-1.2)],16); L.append(sweep(drop,np.interp(np.linspace(0,1,16),[0,.35,.72,.9,1],[.20,.12,.36,.34,.10]),m=14))
    P,Q=fuse(L); put("SM_G_Tear",P,Q,masks(P,Q,scene((P,Q)),.6,12),"GTear")
def braid():
    K=[(-9,33,17),(-13.5,38.2,16.6),(-17.2,42.0,14.0),(-19.4,45.5,11.6),(-19.8,49,10.6),(-20.6,52.2,10.1),(-22.4,54.6,9.6),(-24.6,55.8,8.6)]; c=spline(K,240); n=len(c); T=np.gradient(c,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True); up=np.array([0,0,1.]); S=np.cross(T,up); S/=np.linalg.norm(S,axis=1,keepdims=True); U=np.cross(S,T); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]; u=s/s[-1]; W_=np.interp(u,[0,.15,.55,.62,.70,.88,1],[2.5,2.5,2.15,1.75,1.95,1.5,.35]); L=[]
    for k in range(3):
        ph=s*2*math.pi/6.6+2*math.pi*k/3; a=np.sin(ph)*W_*.62; b=np.sin(2*ph)*W_*.34; p=c+S*a[:,None]+U*b[:,None]; r=W_*.62*(1+.05*np.sin(ph*2)); L.append(sweep(p,r*.98,r*.86,m=84,shape=lambda a_,j: 1-.085*np.abs(np.sin(a_*5.5+j*.045+.25*np.sin(j*.11)))**.6+.02*np.sin(a_*17+j*.1)))
    for j,x in ((i,c[-14]) for i in range(5)):              # loose ends
        a=2*math.pi*j/5; e=c[-1]; q=S[-1]*math.cos(a)+U[-1]*math.sin(a); L.append(sweep(spline([c[-26]+q*.6,c[-8]+q*.5,e+T[-1]*.8+q*(.7+.2*(j%2)),e+T[-1]*(1.7+.4*(j%3))+q*.4+(0,0,-.3)],24),np.interp(np.linspace(0,1,24),[0,.4,1],[.42,.42,.06]),m=20,shape=lambda a_,i: 1-.12*np.abs(np.sin(a_*3+i*.1))))
    P,Q=fuse(L); print("ring seat",c[int(.62*n)].round(2),T[int(.62*n)].round(2),"width",W_[int(.62*n)].round(2)); hd=get("head"); put("SM_G_Braid",P,Q,masks(P,Q,scene((P,Q),hd,floor_mesh()),4,20),"GSkin")
def wallpath(a,b,step=.05):
    """the foot of the wall along the walkable edge from near a to near b, with the outward side (into the open) as normal"""
    E=cv2.resize(E2,None,fx=4,fy=4,interpolation=cv2.INTER_CUBIC); cs,_=cv2.findContours((E<0).astype(np.uint8),cv2.RETR_LIST,cv2.CHAIN_APPROX_NONE); best=None
    for c in cs:
        q=(c[:,0]+.5)/4*C-R
        if len(q)<40: continue
        i,j=[int(np.hypot(*(q-np.array(k)).T).argmin()) for k in (a,b)]; e=np.hypot(*(q[i]-a))+np.hypot(*(q[j]-b))
        if best is None or e<best[0]: best=(e,q,i,j)
    _,q,i,j=best; n=len(q); f=q[np.arange(i,i+(j-i)%n+1)%n]; g=q[np.arange(j,j+(i-j)%n+1)%n][::-1]; q=f if len(f)<len(g) else g; q=np.stack([gaussian_filter(np.pad(q[:,k],20,mode='reflect',reflect_type='odd'),5)[20:-20] for k in (0,1)],1)
    s=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]; u=np.arange(0,s[-1],step); q=np.stack([np.interp(u,s,q[:,k]) for k in (0,1)],1); t=np.gradient(q,axis=0); t/=np.linalg.norm(t,axis=1,keepdims=True); m=np.stack([-t[:,1],t[:,0]],1)
    k=len(q)//2; pr=q[k]+m[k]*.6; ij=np.round((pr+R)/C-.5).astype(int); m=m if E2[ij[1],ij[0]]<0 else -m; return q,m,u
def sheet(q,m,H_,z0,dz,base=.14,lean=0.,lip=False):
    """a wall of relief: H_[column,row] metres of height above the wall"""
    n,k=H_.shape; z=np.arange(k)*dz; ij=np.round((q+m*.5+R)/C-.5).astype(int); fl_=np.nan_to_num(FLOOR[ij[:,1],ij[:,0]]); fl_=gaussian_filter(fl_,8); O=base+H_-lean*z[None]; ZZ=fl_[:,None]+z0+z[None]; ii=np.round((q-m*1.2+R)/C-.5).astype(int); tp=gaussian_filter(np.maximum(TOP[ii[:,1],ii[:,0]],fl_+3.5).astype(float),6)[:,None]+(.12 if lip else 99); ov=np.maximum(ZZ-tp,0); ZZ=np.minimum(ZZ,tp)+.10*np.sin(np.minimum(ov,1.2)*1.3); O=O-ov; P=np.stack([q[:,None,0]+m[:,None,0]*O,q[:,None,1]+m[:,None,1]*O,ZZ],-1); i=np.arange(n*k).reshape(n,k); Q=np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4); P=P.reshape(-1,3); N=normals(P,Q); mm=np.repeat(m,k,0); 
    if (N[:,:2]*mm).sum()<0: Q=Q[:,::-1]
    return P,Q
def strokes(shape,px,paths):
    """locks of hair as raised strokes: (points (u,z), widths, height). Returns height map with strands combed along each lock"""
    H_=np.zeros(shape,f32); I,J=np.meshgrid(np.arange(shape[0])*px,np.arange(shape[1])*px,indexing='ij')
    for pts,wd,hh in paths:
        c=spline(pts,70); w=np.interp(np.linspace(0,1,70),np.linspace(0,1,len(wd)),wd); best=np.full(shape,9.,f32); side=np.zeros(shape,f32); W2=np.ones(shape,f32); al=np.zeros(shape,f32); L=0
        for k in range(69):
            a,b=c[k],c[k+1]; r=w[k]*1.1; e=b-a; ln=np.hypot(*e)+1e-9; i0,i1=[int(np.clip(x/px,0,shape[0])) for x in (min(a[0],b[0])-r,max(a[0],b[0])+r+px)]; j0,j1=[int(np.clip(x/px,0,shape[1])) for x in (min(a[1],b[1])-r,max(a[1],b[1])+r+px)]
            if i1<=i0 or j1<=j0: L+=ln; continue
            s=(slice(i0,i1),slice(j0,j1)); X,Y=I[s]-a[0],J[s]-a[1]; t=np.clip((X*e[0]+Y*e[1])/ln**2,0,1); dx,dy=X-t*e[0],Y-t*e[1]; d=np.hypot(dx,dy)/w[k]; sg=(dx*e[1]-dy*e[0])/ln/w[k]; o=d<best[s]; best[s]=np.where(o,d,best[s]); side[s]=np.where(o,sg,side[s]); al[s]=np.where(o,L+t*ln,al[s]); L+=ln
        prof=np.sqrt(np.clip(1-best**2,0,1)); comb=1-.30*np.abs(np.sin((side*2.6+.12*np.sin(al*2.2))*math.pi/1.05))**.7; h=np.where(best<1,hh*(.25+.75*prof*comb),0); H_=np.maximum(H_,h)
    return H_
def beard():
    """his beard runs down over the wall of Basin in long carved locks that end in curls"""
    L=[]; px=.05; r=np.random.default_rng(6)
    for a,b,flow,top in (((3.95,16.5),(18.6,4.6),1.,6.4),((-15.4,4.7),(-6.05,13.0),-.35,5.6)):
        q,m,u=wallpath(np.array(a),np.array(b)); n=len(q); k=int(top/px); paths=[]
        for layer,(cnt,hh,zt) in enumerate(((int(u[-1]/1.15),.17,1.12),(int(u[-1]/1.30),.32,.74))):
            for i in range(cnt+4):
                x=(i-1.5+r.uniform(-.2,.2))*u[-1]/cnt; zt_=top*zt+r.uniform(-.3,.4)+(.5 if layer==0 else 0); ln=r.uniform(2.1,3.0); ze=max(.55+r.uniform(0,.5),zt_-ln) if layer else .5; f=flow*.42; sw=r.uniform(.14,.26)*(1 if i%2 else -1); pts=[(x-f*1.1,zt_),(x-f*.5+sw,zt_*.7+ze*.3),(x-sw*.7,zt_*.35+ze*.65),(x+f*.3,ze)]; R0=r.uniform(.46,.62); s=1 if (r.random()<.78)==(flow>0) else -1; e=pts[-1]
                pts+=[(e[0]+s*R0*(1-math.cos(t))*(1-.09*t),e[1]-R0*math.sin(t)*(1-.09*t)) for t in (.9,1.8,2.7,3.6,4.6,5.6)]; w=r.uniform(.60,.74); paths.append((np.array(pts),[w*.7,w,w*.95,w*.8,w*.62,w*.5,w*.42,w*.34,w*.2],hh+r.uniform(0,.05)))
        H_=strokes((n,k),px,paths); H_=gaussian_filter(H_,.8); P,Q=sheet(q,m,H_,-.12,px,lip=True); c=np.ones((len(P),4),f32); g=(H_/(gaussian_filter(H_,7)+.05)); c[:,3]=0; L.append((P,Q)); L[-1]=(P,Q,np.clip((.95-g)*1.6,0,1).ravel())
    P,Q=fuse([(a,b) for a,b,_ in L]); c=masks(P,Q,scene((P,Q),get("head"),floor_mesh()),1.2,20); c[:,3]=np.maximum(c[:,3],np.concatenate([a for *_,a in L])*.8); c[:,2]=0; put("SM_G_Beard",P,Q,c,"GSkin")
def teeth():
    """the walls of the way through his mouth: teeth as big as doors in dark gums"""
    L=[]; MI=[]; px=.05
    for a,b,sd in (((-5.95,13.2),(-5.95,26.2),1),((3.95,17.4),(3.95,10.4),4),((5.0,17.45),(15.9,17.6),7),((15.95,18.2),(15.95,34.2),9)):
        q,m,u=wallpath(np.array(a),np.array(b)); n=len(q); r=np.random.default_rng(sd); k=int(4.6/px); U=u[:,None]; Z=np.arange(k)[None]*px; H_=.10+.05*np.sin(U*1.3+Z*.9)*0+np.zeros((n,k)); T=np.zeros((n,k),bool); x=.25
        while x<u[-1]-.8:
            w=min(r.uniform(1.25,1.75),u[-1]-x-.1); h=r.uniform(2.25,2.75); c=x+w/2; e=((np.abs(U-c)/(w*.49))**3.2+(np.abs(Z-h*.43)/(h*.57))**3.2)**(1/3.2); crown=np.where(e<1,.06+.44*np.sqrt(np.clip(1-e**2.4,0,1))-.035*np.exp(-((U-c-.08*np.sin(Z*2))/.07)**2)*(Z>.5)*(Z<1.5)-.03*np.exp(-((U-c+w*.24)/.05)**2)-.03*np.exp(-((U-c-w*.24)/.05)**2),0)
            gum=h*.80+.34*np.cos((U-c)/w*2*math.pi)*1.; inn=(np.abs(U-c)<=w/2+.02); g=.20+.16*np.exp(-((Z-gum-.22)/.25)**2); H_=np.where(inn&(Z>gum),g,H_); t_=inn&(Z<=gum)&(e<1); H_=np.where(t_,crown,H_); T|=t_
            if r.random()<.18: d_=(U-c-w*.18)*.8+(Z-1.6)*-.6+.12*np.sin(U*9)+.08*np.sin(Z*13); H_=np.where(t_&(d_>0),np.minimum(H_,.12+.03*np.sin(U*21)*np.sin(Z*17)),H_)           # one broken corner
            x+=w+.05
        H_=gaussian_filter(H_.astype(f32),.7); H_=H_*sst(4.6,3.6,Z)*sst(0,.35,U)*sst(0,.35,u[-1]-U); P,Q=sheet(q,m,H_,-.1,px,.12); mi=(~T[:-1,:-1]).ravel().astype(int); L.append((P,Q)); MI.append(mi)
    P,Q=fuse(L); c=masks(P,Q,scene((P,Q),get("head"),floor_mesh()),1.4,20); c[:,2]=0; put("SM_G_Teeth",P,Q,c,"GBone,GTongue",np.concatenate(MI))
if __name__=="__main__": [globals()[k]() for k in (sys.argv[1:] or ["ring","heart","tear","braid"])]
