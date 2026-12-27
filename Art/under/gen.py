"""Under the Floor: the plan becomes (1) what the game reads, Content/Under/Data/plan.bin, and (2) the big surfaces, npz/*.npz : floor, land, walls, ledges, stairs, hull. Map metres, x east, y north."""
import numpy as np,cv2,struct,os,math,plan as B
from scipy.ndimage import distance_transform_edt as edt,gaussian_filter as gf,map_coordinates
C=B.C=.25; R=B.R=122.; n=B.N=int(2*R/C); H,A,K,X,Y=B.grid(); W=~np.isnan(H); names=[a[0] for a in B.AREAS]; RIM=8.8; rng=np.random.default_rng(5)
for pts,s in B.OPEN:
    m=np.zeros((n,n),np.uint8); B.fill(m,pts,1); H[(m>0)&~W]=s
for k in B.STATUE: x,y,r=B.STATUE[k]; d=np.hypot(X-x,Y-y); H=np.where(d<3.05,H+.17,H); H=np.where(d<2.45,H+.17,H)
W=~np.isnan(H); ix=edt(~W,return_distances=False,return_indices=True); A=np.where((A<0)&W,A[tuple(edt(A<0,return_distances=False,return_indices=True))],A)
near=edt(W)*C; nz=lambda s,sd=0:(lambda q:q/q.std())(gf(np.random.default_rng(sd).normal(size=(n,n)),s/C))
STONE=("South stair","Ramp","Gallery stair","A","Gallery","Gallery end","Passage","West lift","Aqueduct","Hall stair","Gatehouse","Hall","East lift","Balcony","Balcony stair","B","B steps","Street","A steps","North stair"); SHOW=("South stair","North stair","Gallery stair","Gallery end","Hall stair","Balcony stair")
An=A[tuple(ix)]; St=gf(np.isin(An,[names.index(s) for s in STONE]).astype(float),.8/C); FLAT=np.isin(An,[names.index(s) for s in SHOW+("West lift","East lift","Aqueduct")]); FLAT|=(An==names.index("B steps"))&(Y>24.5)&(Y<37); 
for q_ in B.POOL: FLAT|=(X>q_[1]-.6)&(X<q_[2]+.6)&(Y>q_[3]-.6)&(Y<q_[4]+.6)
FL_=1-gf(FLAT.astype(float),.5/C)*1.; FL_=np.clip(FL_*1.6-.6,0,1)
# worn smooth where slopes meet, sharp where a ledge drops
Hs=np.where(W,H,0.)
for _ in range(8):
    nu=np.zeros_like(Hs); de=np.zeros_like(Hs)
    for dy,dx in ((0,1),(1,0),(0,-1),(-1,0)): q=np.roll(Hs,(dy,dx),(0,1)); ok=np.roll(W,(dy,dx),(0,1))&W&(abs(q-Hs)<.4); nu+=np.where(ok,q,0); de+=ok
    Hs=np.where(W,(Hs+nu)/(1+de),0.)
cd=np.zeros((n,n),np.uint8); [B.fill(cd,p,1) for k,p in B.COVER if k in"SL"]; cd=edt(cd==0)*C
drift=(np.clip(.20+.17*nz(4,3),.02,.62)*np.exp(-np.maximum(near-.25,0)/.9)+np.clip(.12+.1*nz(3,9),0,.3)*np.exp(-cd/.7))*(1-.45*St); ledge=np.zeros((n,n),bool)
for dy,dx in ((0,1),(1,0)): q=np.roll(Hs,(dy,dx),(0,1)); w=np.roll(W,(dy,dx),(0,1)); j=(abs(q-Hs)>.6)&w&W; ledge|=j|np.roll(j,(-dy,-dx),(0,1))
drift*=np.clip(edt(~ledge)*C/2.2-.15,0,1)*FL_; Hs=np.where(W,Hs+(drift+.05*nz(3.2,5)*(1-St))*FL_,0.); H=np.where(W,Hs,np.nan); Hn=Hs[tuple(ix)]
def samp(a,x,y,o=1): r=map_coordinates(a,[np.atleast_1d((np.asarray(y)+R)/C),np.atleast_1d((np.asarray(x)+R)/C)],order=o,mode='nearest'); return r if np.ndim(x) else float(r[0])
def save(name,V,F,mat,uv=None,col=None,smooth=True):
    F=np.asarray(F,int); u,inv=np.unique(F,return_inverse=True); F=inv.reshape(F.shape); V=np.asarray(V,'f4')[u]; np.savez(f"npz/{name}.npz",V=V,F=F.astype('i4'),mat=mat,smooth=smooth,uv=np.zeros((0,2),'f4') if uv is None else np.asarray(uv,'f4')[u],col=np.zeros((0,4),'f4') if col is None else np.asarray(col,'f4')[u]); print(name,len(V),"points",len(F),"faces")
# ---- what the game reads
A_=A.copy(); q=lambda a:np.where(np.isnan(a),-32768,np.round(np.nan_to_num(a)*100)).astype("<i2"); K2=K.copy(); K2[(np.hypot(X,Y)<3.3)&W]=6; os.makedirs(r"C:\BattleOfGods\Content\Under\Data",exist_ok=True)
rf=np.full((n,n),32767)
for cx,cy,w,al,z,sp in B.GATES:                          # the stone over each arched way stops a spell like any other
    r=w/2-.35; k=min(1,(RIM-.55-z-sp-.75)/r); u,v=(X-cx,Y-cy) if al=="y" else (Y-cy,X-cx); m=(abs(u)<w/2+.35)&(abs(v)<.9); h=np.where(abs(u)<r,z+sp+.24+np.sqrt(np.clip(r*r-u*u,0,None))*k,z+sp); rf=np.where(m,h*100,rf)
top=np.full((n,n),RIM)
for cy,z in B.STARTS:                                   # the gate houses: piers that stop everything, stone over the three ways, and way 8, shut while people wait
    r=B.WAY; sp=2.9; k=(RIM-.62-z-sp-.24)/r; m=(abs(Y-cy)<1.0)&(abs(X)<13.2)&W; u=np.min([abs(X-c) for c in B.WAYS],0); pier=m&(u>r); h=np.where(u<r,z+sp+.24+np.sqrt(np.clip(r*r-u*u,0,None))*k,z+2.); rf=np.where(m,h*100,rf); top[m]=B.HOUSE; K2[pier]=1; K2[m&~pier&(abs(Y-cy)<.4)]=8
nm="|".join(names).encode(); fl=(np.isin(An,[names.index("West lift")])*4+np.isin(An,[names.index("East lift")])*8).astype("u1")*W; O_=r"C:\BattleOfGods\Content\Under\Data\plan.bin"
open(O_,"wb").write(struct.pack("<iffi",n,C,R,len(nm))+nm+q(H).tobytes()+q(top).tobytes()+rf.astype('<i2').tobytes()+K2.astype("u1").tobytes()+np.where(A<0,255,A).astype("u1").tobytes()+fl.astype("u1").tobytes())
np.savez_compressed("fields.npz",floor=H.astype('f4'),cover=K2,zone=A,names=names,C=C,R=R,St=St.astype('f4'),near=near.astype('f4')); print("plan",n,"floor m2",W.sum()*C*C,os.path.getsize(O_))
# ---- floor as drawn: one sheet, stairs left out, a ledge gives an upper and a lower sheet
xs=np.arange(n)*C-R; ext=edt(~W)*C<.7
def quads(mask): j,i=np.where(mask[:-1,:-1]&mask[1:,:-1]&mask[:-1,1:]&mask[1:,1:]); a=j*n+i; return np.stack([a,a+1,a+n+1,a+n],1)
stairs=[]
for a in B.AREAS:
    if a[0] in SHOW: xx=[p[0] for p in a[1]]; yy=[p[1] for p in a[1]]; stairs.append((a[0],min(xx),max(xx),min(yy),max(yy),*a[2]))
stairs.append(("B steps",46,88,26,36,"y",26,36,0,2))
stairs+=B.POOL
def srect(s):
    _,x0,x1,y0,y1,ax,a,b,_,_=s; a,b=min(a,b),max(a,b); return (max(x0,a),min(x1,b),y0,y1) if ax=="x" else (x0,x1,max(y0,a),min(y1,b))
hole=np.zeros((n,n),bool)
for s in stairs[:-len(B.POOL)]: x0,x1,y0,y1=srect(s); hole|=(X>x0-1)&(X<x1+1)&(Y>y0-.01)&(Y<y1+.01) if s[5]=="y" else (X>x0-.01)&(X<x1+.01)&(Y>y0-1)&(Y<y1+1)
lift=np.isin(An,[names.index("West lift"),names.index("East lift")])&(edt(W)*C>=0); F=quads(ext); c4=lambda a:a.ravel()[F]; F=F[~(c4(hole).all(1)|c4(lift).all(1))]; z4=Hn.ravel()[F]; jump=np.ptp(z4,1)>.6
gn=Hn.ravel(); V0=np.stack([X.ravel(),Y.ravel(),gn],1); st=np.clip(St*.60-.55*np.exp(-near/1.6)-.25*np.exp(-cd/1.1)*(1-FL_*0),-1,1); ao=np.clip(.50+.5*np.minimum(near/1.5,1),0,1)*np.clip(.55+.45*np.minimum(cd/1.2,1),0,1); col=np.stack([ao,(st+1)/2,np.zeros_like(st),np.zeros_like(st)],-1).reshape(-1,4)
Vj=[];Fj=[];Cj=[];o=len(V0)
for up in (0,1):
    f=F[jump]; z=z4[jump].max(1) if up else z4[jump].min(1); Vj.append(np.stack([X.ravel()[f],Y.ravel()[f],np.repeat(z[:,None],4,1)],-1).reshape(-1,3)); Fj.append(o+np.arange(len(f)*4).reshape(-1,4)); Cj.append(col[f].reshape(-1,4)); o+=len(f)*4
V=np.concatenate([V0]+Vj); save("SM_U_Floor",V,np.concatenate([F[~jump]]+Fj),"UFloor",uv=V[:,:2],col=np.concatenate([col]+Cj))
# ---- the land between: the arena's own ground
land=(~W)&(np.hypot(X,Y)<122.4)&(edt(~W)*C>.2); z=RIM+.03*nz(3,7)*np.clip(edt(~W)*C/4,0,1)*np.clip((121-np.hypot(X,Y))/3,0,1); s2=np.zeros((n,n),bool); s2[::2,::2]=land[::2,::2]; j,i=np.where(s2[:-2,:-2]&s2[2:,:-2]&s2[:-2,2:]&s2[2:,2:]); a=j*n+i; save("SM_U_Land",np.stack([X.ravel(),Y.ravel(),z.ravel()],1),np.stack([a,a+2,a+2*n+2,a+2*n],1),"UGround",uv=np.stack([X.ravel(),Y.ravel()],1))
# ---- outlines
S=4; mk=cv2.resize(W.astype(np.float32),None,fx=S,fy=S,interpolation=cv2.INTER_LINEAR); mk=(cv2.GaussianBlur(mk,(0,0),.42/C*S)>.5).astype(np.uint8); cs,_=cv2.findContours(mk,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE); loops=[]
wx=gf(W.astype(float),1.2/C); g0=gf(W.astype(float),.5/C); gy,gx=np.gradient(g0)
for c in cs:
    if len(c)<120: continue
    p=cv2.approxPolyDP(c,.075/C*S,True)[:,0].astype(float); p=np.stack([(p[:,0]-(S-1)/2)/S*C-R,(p[:,1]-(S-1)/2)/S*C-R],1); a=np.sum(p[:,0]*np.roll(p[:,1],-1)-np.roll(p[:,0],-1)*p[:,1]); m=p.mean(0); q=(p+np.roll(p,-1,0))/2; d=np.roll(p,-1,0)-p; ln=np.hypot(*d.T)+1e-9; nn=np.stack([-d[:,1],d[:,0]],1)/ln[:,None]; vote=float(np.sum(ln*(samp(g0,*(q+nn*.4).T)-samp(g0,*(q-nn*.4).T)))); print('loop',len(p),round(vote,1),end='; '); loops.append(p if vote>0 else p[::-1])       # walkable side on the left
print(len(loops),"walls",[len(l) for l in loops][:12]); np.save("npz/loops.npy",np.array(loops,dtype=object),allow_pickle=True)
def off(p,ds):
    a=p-np.roll(p,1,0); b=np.roll(p,-1,0)-p; a/=np.hypot(*a.T)[:,None]+1e-9; b/=np.hypot(*b.T)[:,None]+1e-9; t=a+b; t/=np.hypot(*t.T)[:,None]+1e-9; N=np.stack([-t[:,1],t[:,0]],1); return N/np.maximum(.55,np.sum(t*b,1))[:,None]
WV=[];WF=[];WU=[];WC=[];o=0; BV=[];BF=[];BU=[];bo=0; HV=[];HF=[]; ho=0
for li,p in enumerate(loops):
    k=len(p); L=np.hypot(*(np.roll(p,-1,0)-p).T); q=[];pier=[];uu=[];acc=0; rr=np.random.default_rng(li)
    for i in range(k):                                   # samples along the wall; a pier every seven metres or so on straight runs
        a,b=p[i],p[(i+1)%k]; l=L[i]; cut={0.}; hbm=samp(Hn,*((a+b)/2)); P_=[]
        if l>5.5 and hbm<5.: m=max(1,int(round(l/7.2))); P_=[(j+.5)*l/m for j in range(m)]
        for c in P_: cut|={c-.80,c-.78,c+.78,c+.80}
        ss=sorted(cut); ss2=[]
        for j,s in enumerate(ss): e=ss[j+1] if j+1<len(ss) else l; m=max(1,int(math.ceil((e-s)/1.1))); ss2+=[s+(e-s)*t/m for t in range(m)]
        for s in ss2: q.append(a+(b-a)*s/l); pier.append(any(abs(s-c)<.79 for c in P_)); uu.append(acc+s)
        acc+=l
    q=np.array(q); pier=np.array(pier); uu=np.array(uu); m=len(q); N=np.zeros((m,2)); Nk=off(p,None); jx=0
    # mitre at corners, plain normal along the runs
    seg=np.searchsorted(np.r_[0,np.cumsum(L)],uu+1e-6,side="right")-1; seg=np.clip(seg,0,k-1); d=np.roll(p,-1,0)-p; d/=L[:,None]+1e-9; N=np.stack([-d[seg,1],d[seg,0]],1); at=np.abs(uu-np.r_[0,np.cumsum(L)][seg])<1e-5; N[at]=Nk[seg[at]]
    hb=samp(Hn,*(q+N*.35).T,0); hb=np.minimum(np.minimum(hb,np.roll(hb,1)),np.roll(hb,-1))*.5+hb*.5
    br=np.interp(uu,np.arange(0,acc+3,1.7),np.clip(rr.normal(size=len(np.arange(0,acc+3,1.7)))-1.05,0,1.3))*(hb<7); r_=.0
    # how thick the stone is here: a thin wall is never carved past its own middle, or one could look through it
    ts_=np.arange(.15,2.75,.05); tk=np.full(m,2.75); W_=W.astype(float)
    for t_ in ts_[::-1]: tk=np.where(samp(W_,*(q-N*t_).T,0)>.45,t_,tk)
    for _ in range(2): tk=np.minimum(tk,np.minimum(np.roll(tk,1),np.roll(tk,-1)))
    lim=np.maximum(tk/2-.04,.02)
    row=[(0,0,'r',-1.2,0),(0,0,'r',.0,0),(0,0,'r',.50,0),(0,0,'r',.92,1),(-.06,-.03,'r',1.0,1),(-.30,-.04,'r',1.06,0),(-.35,-.05,'r',1.32,0),(-.35,-.12,'r',1.44,0)]+[(-.35,-.12,'m',t,0) for t in (.25,.5,.75)]+[(-.35,-.12,'a',6.58,0),(-.35,-.03,'a',6.66,0),(-.35,-.03,'a',6.98,1),(-.31,0,'a',7.04,0),(-.29,0,'a',7.30,0),(-.10,.02,'a',7.38,0),(-.06,.03,'a',7.60,0),(.10,.13,'a',7.88,1),(.13,.15,'a',8.52,1),(.05,.07,'a',8.60,0),(.04,.05,'a',8.88,1),(-.05,-.04,'a',8.94,1),(-1.22,-1.22,'a',8.92,1),(-1.28,-1.28,'x',8.4,0)]
    Z=[];D=[];E_=[]; zp=None
    for dw,dp,t,v,e in row:
        z=hb+v if t=='r' else np.full(m,v) if t=='a' else hb+1.44+(6.58-hb-1.44)*v if t=='m' else np.minimum(zp-.5,8.4); dd=np.where(pier,dp,dw).astype(float); 
        if t=='a' and v>7.8 and dw>-.2: dd-=.30*br; z=z-.30*br*(v>8.5)
        dd=np.maximum(dd,-(tk/2+.05) if dw<-1 else -lim)
        if t!='x' and zp is not None: z=np.maximum(z,zp)
        zp=z; Z.append(z);D.append(dd);E_.append(e)
    rows=len(row); op=samp(wx,*(q+N*.1).T); inn=np.clip((op-.5)*2.6,-1,1); V=np.concatenate([np.c_[q+N*D[r][:,None],Z[r]] for r in range(rows)]); U=np.concatenate([np.c_[uu,Z[r]] for r in range(rows)]); aoz=[]
    for r in range(rows): h=Z[r]-hb; ao_=np.clip(.42+.58*np.clip(h/1.5,0,1)**.7,0,1)*np.clip(1+.55*np.minimum(inn,0),0,1); ao_=np.where((Z[r]>6.9)&(Z[r]<7.8)&(r<18),ao_*.62,ao_); aoz.append(np.stack([ao_,np.clip(E_[r]*.75+np.maximum(inn,0)*.8,0,1),np.clip(h/4,0,1),pier.astype(float)],1))
    a=(np.arange(rows-1)[:,None]*m+np.arange(m)[None]).ravel(); j=(np.arange(m)+1)%m; b=(np.arange(rows-1)[:,None]*m+j[None]).ravel(); F_=np.stack([a,b,b+m,a+m],1); last=(a%m)==m-1
    U2=U.copy(); WV.append(V); WU.append(U2); WC.append(np.concatenate(aoz)); 
    # the seam where the loop closes gets its own points, so the courses do not run backwards
    ex=np.arange(rows)*m; WV[-1]=np.concatenate([V,V[ex]]); WU[-1]=np.concatenate([U,U[ex]+[acc,0]]); WC[-1]=np.concatenate([WC[-1],WC[-1][ex]]); f=F_.copy(); r0=a[last]//m; f[last,1]=rows*m+r0; f[last,2]=rows*m+r0+1; WF.append(f+o); o+=len(WV[-1])
    # behind the drawn wall a second skin of plain dark stone, so that no joint anywhere looks out into nothing
    d_=np.minimum(.56,lim+.02)
    e_=q-N*d_[:,None]; bv=np.concatenate([np.c_[e_,np.full(m,z_)] for z_ in (-3.3,1.,5.,8.86)]); a_=(np.arange(3)[:,None]*m+np.arange(m)[None]).ravel(); b_2=(np.arange(3)[:,None]*m+((np.arange(m)+1)%m)[None]).ravel(); BV.append(bv); BF.append(np.stack([a_,b_2,b_2+m,a_+m],1)+bo); BU.append(np.concatenate([np.c_[uu,np.full(m,z_)] for z_ in (-3.3,1.,5.,8.86)])); bo+=len(bv)
    pp=q[at|(np.arange(m)%2==0)]; hh=samp(Hn,*(pp).T,0); hh=np.minimum(hh,samp(Hn,*(pp+N[at|(np.arange(m)%2==0)]*.4).T,0)); m2=len(pp); HV+=[np.c_[pp,hh-1.],np.c_[pp,np.maximum(hh+9,RIM+7)]]; a=np.arange(m2); b=(a+1)%m2; HF+=[np.concatenate([np.stack([a,b,b+m2],1),np.stack([a,b+m2,a+m2],1)])+ho]; ho+=2*m2
save("SM_U_Wall",np.concatenate(WV),np.concatenate(WF)[:,::-1],"UWall",uv=np.concatenate(WU),col=np.concatenate(WC))
gx_=np.linspace(-122,122,41); a_,b_2=np.meshgrid(gx_,gx_); fl_=np.c_[a_.ravel(),b_2.ravel(),np.full(a_.size,-3.25)]; i_,j_=np.mgrid[0:40,0:40]; k_=(i_*41+j_).ravel(); BV.append(fl_); BF.append(np.stack([k_,k_+41,k_+42,k_+1],1)+bo); BU.append(fl_[:,:2])
bv=np.concatenate(BV); save('SM_U_Back',bv,np.concatenate(BF)[:,::-1],'UDark',uv=np.concatenate(BU),col=np.tile([.55,0,.5,0],(len(bv),1)))
# ---- ledges: a coped face wherever one walkable level drops to another
LV=[];LF=[];LU=[];LC=[];o=0; seen=set(); segs=[]
for nme,pts,h in list(B.AREAS)+list(B.CUTS)+[("open",p,s) for p,s in B.OPEN]:
    p=np.array(pts,float); k=len(p); ar=np.sum(p[:,0]*np.roll(p[:,1],-1)-np.roll(p[:,0],-1)*p[:,1]); p=p if ar>0 else p[::-1]
    for i in range(k):
        a,b=p[i],p[(i+1)%k]; l=np.hypot(*(b-a)); 
        if l<.2: continue
        d=(b-a)/l; nn=np.array([d[1],-d[0]]); m=max(1,int(round(l/.25))); t=(np.arange(m)+.5)/m*l; c=a+d*t[:,None]; zi=samp(np.where(W,Hs,99),*(c-nn*.3).T,0); zo=samp(np.where(W,Hs,99),*(c+nn*.3).T,0); ok=(zi<50)&(zo<50)&(abs(zi-zo)>.10); run=None
        for f0,f1,*_ in segs:                       # only what already stands on this very line is left out
            fl=np.hypot(*(f1-f0)); fd=(f1-f0)/fl; al=(c-f0)@fd; ds=abs((c-f0)@np.array([-fd[1],fd[0]])); ok&=~((al>0)&(al<fl)&(ds<.07)&(abs(fd@d)>.97))
        j=0
        while j<m:                                  # only where it is a real drop somewhere along the run
            if not ok[j]: j+=1; continue
            e_=j
            while e_<m and ok[e_]: e_+=1
            if not (abs(zi-zo)[j:e_]>.5).any(): ok[j:e_]=False
            j=e_
        for j in range(m+1):
            g=j<m and ok[j]
            if g and run is None: run=j
            if (not g or (j and run is not None and g and np.sign(zi[j]-zo[j])!=np.sign(zi[run]-zo[run]))) and run is not None:
                s0,s1=run*l/m,j*l/m; e0,e1=a+d*s0,a+d*s1; hi=np.maximum(zi[run:j],zo[run:j]); lo=np.minimum(zi[run:j],zo[run:j]); segs.append((e0,e1,nn if zi[run]>zo[run] else -nn,hi,lo)); run=j if g else None
Wf=W.astype(float); Hf=np.where(W,Hs,0.)/1.
def into(e,d,nn):      # a ledge does not stop short of the wall it comes to: it goes on for as long as there is still a drop, or stone on either hand, and then into the stone
    side=0.
    for q in np.arange(0,1.25,.05):
        c=e+d*q; w0,wa,wb=(samp(Wf,*(c+nn*o),0)<.5 for o in(0,.14,-.14))
        if w0 and (wa or wb): return q+.4
        if wa or wb or w0: side+=.05
        elif abs(samp(Hf,*(c+nn*.14),0)-samp(Hf,*(c-nn*.14),0))<.10: return max(.1,q)
        if side>.7: return max(.1,q-.6)
    return max(.1,q)
PIER=((-16.3,18.45,-.2,4.95),(24.65,.25,-.2,4.95),(-37.75,8.3,2.3,4.95))      # where a ledge meets the round end of a wall, a pier takes the corner
for px,py,pl,ph in PIER:
    for k in range(4): n_=np.array([(1,0),(0,1),(-1,0),(0,-1)][k],float); t_=np.array([-n_[1],n_[0]]); c_=np.array([px,py])+n_*.42; segs.append((c_-t_*.42,c_+t_*.42,n_,np.full(3,ph),np.full(3,pl)))
for e0,e1,nn,hi,lo in segs:
    l=np.hypot(*(e1-e0)); d=(e1-e0)/l; m=len(hi); s=np.linspace(0,l,m+1); zt=np.r_[hi[0],(hi[1:]+hi[:-1])/2,hi[-1]]; zb=np.r_[lo[0],(lo[1:]+lo[:-1])/2,lo[-1]]; b_=e0+d*s[:,None]; b_[0]-=d*(into(e0,-d,nn) if m>3 or hi[0]<4.9 else .1); b_[-1]+=d*(into(e1,d,nn) if m>3 or hi[0]<4.9 else .1); pr=[(-.5,'t',.035,0),(.10,'t',.035,1),(.13,'t',.0,1),(.13,'t',-.24,1),(.05,'t',-.30,0),(.0,'t',-.36,0),(0,'b',.7,0),(0,'b',-.4,0)]; V=[]
    for dd,w,v,_ in pr: z_=zt+v if w=='t' else np.minimum(zb+v,zt-.37); V.append(np.c_[b_+nn*dd,z_])
    V=np.concatenate(V); r=len(pr); M=m+1; a=(np.arange(r-1)[:,None]*M+np.arange(m)[None]).ravel(); f=np.stack([a,a+1,a+M+1,a+M],1); v3=np.cross(V[f[:,1]]-V[f[:,0]],V[f[:,3]]-V[f[:,0]]); 
    if v3[:,2].sum()<0: f=f[:,::-1]
    cp=np.array([[c_+m_ for c_ in q_] for m_,at_ in ((0,e0),(m,e1)) if sum(min(np.hypot(*(at_-g[0])),np.hypot(*(at_-g[1])))<.3 for g in segs)<2 for q_ in ((0,M,2*M,3*M),(0,3*M,4*M,5*M),(0,5*M,6*M,7*M))]); f=np.concatenate([f,cp,cp[:,::-1]]) if len(cp) else f
    LV.append(V); LF.append(f+o); LU.append(np.c_[np.tile(s,r),V[:,2]]); LC.append(np.concatenate([np.tile([[1. if w=='t' and v>-.3 else .62 if w=='t' else .9 if v>0 else .42,e*.8,.3,0]],(M,1)) for _,w,v,e in pr])); o+=len(V)
save("SM_U_Ledge",np.concatenate(LV),np.concatenate(LF),"ULedge",uv=np.concatenate(LU),col=np.concatenate(LC)); print("ledges",len(segs),round(sum(np.hypot(*(s[1]-s[0])) for s in segs)),"m")
# ---- hull, the body people meet
hk=edt(~W)*C<.8; f=quads(hk); HV.append(np.stack([X.ravel(),Y.ravel(),gn],1)); HF.append(np.concatenate([f[:,[0,1,2]],f[:,[0,2,3]]])[~np.isin(np.concatenate([f,f])[:,0],np.where(lift.ravel()&W.ravel())[0])]+ho); ho+=n*n
for px,py,pl,ph in PIER: q=.55; pt=np.array([(px-q,py-q),(px+q,py-q),(px+q,py+q),(px-q,py+q)]); HV.append(np.concatenate([np.c_[pt,np.full(4,pl-.6)],np.c_[pt,np.full(4,ph)]])); a=np.arange(4); b=(a+1)%4; HF.append(np.concatenate([np.stack([a,b,b+4],1),np.stack([a,b+4,a+4],1),np.array([[4,5,6],[4,6,7]])])+ho); ho+=8
for k,pt in B.COVER:
    if k in"WD": continue
    pt=np.array(pt,float)
    if np.hypot(*pt.mean(0))<1: continue
    ar=np.sum(pt[:,0]*np.roll(pt[:,1],-1)-np.roll(pt[:,0],-1)*pt[:,1]); pt=pt if ar>0 else pt[::-1]; base=samp(Hn,*pt.T,0).min(); h={"S":5.4,"T":4.6,"L":1.25}[k]; m=len(pt); HV.append(np.concatenate([np.c_[pt,np.full(m,base-.8)],np.c_[pt,np.full(m,base+h)]])); a=np.arange(m); b=(a+1)%m; HF.append(np.concatenate([np.stack([a,b,b+m],1),np.stack([a,b+m,a+m],1),np.array([[m,m+i,m+i+1] for i in range(1,m-1)])])+ho); ho+=2*m
save("SM_U_Hull",np.concatenate(HV),np.concatenate(HF),"UWall",smooth=False)
import pickle; pickle.dump(dict(stairs=[(s[0],*srect(s),*s[5:]) for s in stairs],cover=B.COVER,statue=B.STATUE,segs=segs,gates=B.GATES),open("npz/parts.pkl","wb"))
