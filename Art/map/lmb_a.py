"""helmet, spear, shackle, pauldron. python lmb_a.py [names]"""
from lmb_lib import *
def itp(z,*k): a=A_(k,float); return np.interp(z,a[:,0],a[:,1])
def shellnorm(f,h): gx,gy,gz=np.gradient(f,h); return f/(np.sqrt(gx*gx+gy*gy+gz*gz)+1e-3)
def helmet():
    v=Vol((-5.2,-7.3,-.2),(5.2,6.8,12.0),.05); X,Y,Z=v.X,v.Y,v.Z; ax=np.abs(X); z=v.Z
    a=itp(z,(0,3.25),(1.5,3.3),(3,3.5),(4.5,3.75),(6,4.0),(7,4.05)).astype(f32); fr=itp(z,(0,6.35),(1.5,6.05),(3,5.72),(4.5,5.45),(6,5.25),(7,5.15)).astype(f32); bk=itp(z,(0,5.9),(.8,5.2),(2,4.65),(3,4.5),(4.5,4.75),(6,5.05),(7,5.15)).astype(f32)
    e=np.where(Y<0,fr,bk); q=(ax/a)**2.15+(np.abs(Y)/e)**2.15; up=np.clip((z-7)/4.0,0,None); rho=(q**(2/2.15)+up**2)**.5; d=shellnorm((rho-1).astype(f32),v.h)
    # the face opening, seen from the front
    th=math.radians(9); u,w=(ax-1.80)*math.cos(th)+(z-6.30)*math.sin(th),-(ax-1.80)*math.sin(th)+(z-6.30)*math.cos(th); L,H=1.50,.78; r=(L*L+H*H)/(2*H); eye=np.maximum(np.hypot(u,w-(r-H)),np.hypot(u,w+(r-H)))-r
    sl=np.maximum(ax-itp(z,(-1,.78),(0,.66),(1.4,.40),(2.8,.38),(4.0,.70),(5.2,1.02),(6.3,1.0)),z-6.25); O=smin(eye,sl.astype(f32),.18); nas=np.maximum(ax-itp(z,(3.75,.02),(3.95,.34),(4.5,.50),(5.6,.36),(6.6,.46),(7.6,1.0)),3.75-z); O=np.maximum(O,-nas); O=(O+np.where(Y>-1,(Y+1)*2,0)).astype(f32)
    # hammered relief
    rel=.17*bump(O-.17,.14)-.06*bump(O-.47,.06)
    F=np.where(Y<-.6,1.,0.); xz=(ax[:,0,:],np.broadcast_to(z[:,0,:],(v.n[0],v.n[2]))); br=spline([(.0,7.0),(.45,7.25),(1.3,7.72),(2.3,7.82),(3.2,7.45),(3.72,6.75),(3.62,6.15)],50); bd=line2(*xz,br)[:,None,:]; rel=rel+F*(.24*np.clip(1-(bd/.26)**2,0,1)**.7-.05*bump(bd-.36,.06))
    zc=8.55-3.1*sst(-3.5,5.0,Y); rel=rel+.17*sst(-.07,.07,z-zc)-.05*bump(z-zc+.16,.07)
    for an in(-52,-27,0,27,52):                     # palmette over the brow
        g=math.radians(an); n=1.75 if an==0 else 1.55-abs(an)*.006; c0=A_([0,8.05]); X2,Z2=X[:,0,:]*np.ones_like(xz[1]),xz[1]; px=(X2-c0[0])*math.sin(g)+(Z2-c0[1])*math.cos(g); py=(X2-c0[0])*math.cos(g)-(Z2-c0[1])*math.sin(g); t=px/n; wd=.27*np.sqrt(np.clip(t*(1.02-t)*4,0,1))*(.6+.6*np.clip(t,0,1)); k=np.where((t>0)&(t<1),np.clip(1-(py/np.maximum(wd,.02))**2,0,1),0)[:,None,:]; rel=rel+F*.13*k**.6
    rel=rel+.24*np.clip(1-(ax/.34)**2,0,1)**.6*sst(8.0,8.5,z)*(Y>-4.6)
    ck=spline([(3.0,.9),(2.7,2.2),(2.75,3.6),(3.3,4.6)],40); cd=line2(-Y[0,:,:]*np.ones((1,v.n[2])),z[0]*np.ones((v.n[1],1)),ck); 
    sp=np.concatenate([spline([(-1.6,1.4),(-.4,2.6),(1.1,3.3),(2.5,3.5)],40),spiral((2.55,2.75),.75,.12,1.35,pi/2,50)[::1]]); sd=line2(-Y[0]*np.ones((1,v.n[2])),z[0]*np.ones((v.n[1],1)),sp)[None]; rel=rel+(ax>1.4)*(.13*np.clip(1-(sd/.17)**2,0,1)**.6)
    n1=noise3(v,2.4,3,2); n2=noise3(v,.62,5,2); rel=rel+.05*n1+.018*n2
    blow=lambda c,r,k: k*np.clip(1-((X-c[0])**2+(Y-c[1])**2+(Z-c[2])**2)/r**2,0,1)**1.3
    rel=rel-blow((2.9,-2.6,9.6),2.1,.55)-blow((-3.7,-.4,8.3),1.5,.34)-blow((-1.5,-5.3,1.9),1.0,.20)-blow((3.6,2.2,6.8),1.2,.2)
    gash=line2(xz[0]*0+X[:,0,:],xz[1],[(-3.4,10.1),(-1.6,9.35),(-.9,8.6)])[:,None,:]; rel=rel-F*.16*np.clip(1-gash/.13,0,1)
    out=d-rel.astype(f32); sh=np.maximum(out,-(d+.34)); 
    cr=crack((3.0,7.0),(3.5,9.4),9,.10,4); cw=line2(X[:,0,:]*np.ones_like(xz[1]),xz[1],cr)[:,None,:]-.075*np.clip((9.4-z)/2.4,0,1); cr2=crack((-2.6,5.6),(-3.6,3.4),8,.12,8); cw2=line2(X[:,0,:]*np.ones_like(xz[1]),xz[1],cr2)[:,None,:]-.06*np.clip((z-3.4)/2.2,0,1)
    cut=np.minimum(O,np.where(Y<-.4,np.minimum(cw,cw2),9)); bite=np.sqrt((X-.75)**2+(z-1.25)**2)-.62+.12*np.sin(z*9)+.1*np.sin(X*11); cut=np.minimum(cut,np.where(Y<-2,bite,9)); low=itp(Y,(-6.5,.1),(-5,.25),(-2.4,.9),(-.2,1.9),(1.2,2.1),(2.2,1.2),(5,.75),(6.5,.7)); cut=np.minimum(cut,z-low); sh=smax(sh,-cut.astype(f32),.05); P,Q=nets(v,sh); P,Q=drop_bits(P,Q); P=relax(P,Q,1,.4); P,T=reduce(P,Q,230000)
    k=Kit("SM_Lm_Helmet",1); g=.55+.35*np.clip((9-P[:,2])/9,0,1)+.15*pnoise(P,2.5,4); inn=map_coordinates(out,((P-v.lo)/v.h).T,order=1); k.add((P,T),"LmHelm",g,var=.5); k.dark=np.concatenate([np.clip((-inn-.17)/.08,0,1)])
    # nail heads round the opening
    sc=scene((P,T)); gx=np.arange(0,4.6,.02); gz=np.arange(0,8.4,.02); G1,G2=np.meshgrid(gx,gz); f=map_coordinates(O[:,int((-4-v.lo[1])/v.h),:],[(G1+5.2)/v.h,(G2+.2)/v.h],order=1); cs,_=cv2.findContours((f<.64).astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
    for c in cs:
        q=c[:,0]*.02; s=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))])
        for t in np.arange(.2,s[-1],.44):
            i=np.searchsorted(s,t); x,zz=q[min(i,len(q)-1)]
            if x<.05 or zz<.5 or x>3.5 or zz>7.0: continue
            for sg in(-1,1):
                if k.r.random()<.12: continue
                h=sc.cast_rays(o3d.core.Tensor([[sg*x,-9,zz,0,1,0]],dtype=o3d.core.float32)); t_=h['t_hit'].item()
                if t_<6: n=h['primitive_normals'].numpy()[0]; n=n if n[1]<0 else -n; k.add(rivet((sg*x,-9+t_,zz),n,.085),"LmHelm",.35)
    # the crest: its bronze rail, and what is left of the horsehair
    ph=np.radians(np.linspace(-66,100,64)); base=np.stack([0*ph,5.15*np.sin(ph),7+4.0*np.cos(ph)],1); base[ph>pi/2,2]=7+(pi/2-ph[ph>pi/2])*5; nr=unit(np.stack([0*ph,np.sin(ph)/5.15,np.cos(ph)/4.0],1)); tb,ub,wb=frames(base)
    sec=[(-.36,.1),(-.42,.42),(-.30,.50),(-.24,.62),(-.34,.70),(-.34,.86),(-.2,.92),(.2,.92),(.34,.86),(.34,.70),(.24,.62),(.30,.50),(.42,.42),(.36,.1)]; PP=np.stack([base+A_([1.,0,0])*s0+nr*s1 for s0,s1 in sec],1); k.add(orient(PP.reshape(-1,3),np.concatenate([gridq(64,14,True),[[0,1,2,3],[63*14+3,63*14+2,63*14+1,63*14]]])),"LmHelm",.45)
    m=74
    for row,(xo,ln) in enumerate(((-.17,.93),(0,1.05),(.17,.93))):
        for i in range(m):
            t=(i+.5+k.r.uniform(-.3,.3))/m; j=t*63; f0=int(j); b=base[f0]*(1-j+f0)+base[min(f0+1,63)]*(j-f0); n=nr[f0]; tg=tb[f0]
            L_=2.15+.35*math.sin(t*9)+.25*math.sin(t*23+1); L_*=1 if t<.40 or t>.60 else .22+.22*math.sin(t*60)**2; L_*=1-.55*bump(t-.78,.03); L_=max(.35,L_*ln*k.r.uniform(.86,1.08))
            s=np.linspace(0,1,5)[:,None]; c=b+nr[f0]*.85+A_([xo*1.0,0,0])+n*(s*L_)+tg*(s**1.7*L_*k.r.uniform(.25,.5))+A_([1,0,0])*(xo*1.2+k.r.normal()*.06)*s; wd=np.linspace(1,.22,5)**.8; k.add(tube(c,.17*wd,6,lambda a,t:1+.35*np.cos(2*a)),"LmHair",.3)
    k.move(rot(0,13,0)@rot(0,0,-10)); k.save(3.5,48)          # rolled onto one cheek, chin down
def loft(S,rows): return
def spear():
    k=Kit("SM_Lm_Spear",2); n=150; s=np.linspace(0,7.2,n); r=np.random.default_rng(4)
    w=np.interp(s,[0,.6,1.6,3,4.3,5.4,6.3,6.9,7.2],[.02,.55,1.15,1.72,1.95,1.75,1.05,.52,.46]); w=gaussian_filter(w,2)
    a=np.linspace(0,2*pi,64,endpoint=False); ca,sa=np.cos(a),np.sin(a); xx=np.sign(ca)*np.abs(ca)**.8; nick=np.zeros((n,2))
    for sd in(0,1):
        for _ in range(4): c=r.uniform(2.6,6.2); nick[:,sd]+=r.uniform(.10,.34)*np.clip(1-np.abs(s-c)/r.uniform(.07,.22),0,1)
    Wd=w[:,None]*np.ones(64)-np.where(ca>0,nick[:,:1],nick[:,1:]); XX=Wd*xx; th=.30*(1-np.abs(xx))**.8*np.minimum(1,w[:,None]/.6)+.24*np.exp(-(XX/.20)**2)*np.clip(s[:,None]/1.5,.25,1)-.05*np.exp(-((np.abs(XX)-.42)/.07)**2)*(w[:,None]>.7); YY=np.sign(sa)*(np.maximum(th,0)+.035); P=np.stack([XX,YY,s[:,None]*np.ones(64)],-1); V=P.reshape(-1,3); V[:,1]+=np.sign(V[:,1])*.02*pnoise(V,.5,3); Q=gridq(n,64,True); k.add(orient(V,Q),"LmSpear",.35+.4*(V[:,2]<4.5)*1.)
    prof=[(.0,6.6),(.40,6.6),(.44,7.0),(.55,7.25),(.62,7.42),(.62,7.58),(.52,7.72),(.52,7.86),(.60,7.96),(.60,8.12),(.49,8.24),(.47,9.4),(.44,10.4),(.52,10.5),(.56,10.62),(.56,10.80),(.50,10.9),(.42,10.92),(0,10.92)]; k.add(lathe(prof,40),"LmSpear",.45)
    for i in range(6): t=i*pi/3; k.add(rivet((.55*math.cos(t),.55*math.sin(t),9.7),(math.cos(t),math.sin(t),.03),.12),"LmSpear",.3)
    m=70; zz=np.linspace(10.2,19.4,m); C=np.stack([.05*np.sin(zz*.7),.04*np.sin(zz*.5+1),zz],1); grain=lambda a,t: 1+.035*np.sin(a*9+4*np.sin(t*5))+.02*np.sin(a*23+t*9); k.add(tube(C,np.linspace(.40,.33,m),40,grain),"LmWood",.4)
    top=C[-1]
    for i in range(17):                               # where it snapped
        a_=r.uniform(0,2*pi); rr=.36*math.sqrt(r.uniform(.05,1)); L=r.uniform(.5,2.1)*(1.25 if math.cos(a_-1)>0 else .6); st=top+A_([rr*math.cos(a_),rr*math.sin(a_),-.5]); d=unit(A_([.10*math.cos(a_)+r.normal()*.05,.10*math.sin(a_)+r.normal()*.05,1])); c=np.stack([st,st+d*(L*.55+.4),st+d*(L+.5)]); k.add(tube(c,[.15,.10,.012],5),"LmWood",.0,var=.95)
    for z0,rr in((12.6,.46),(17.4,.41)): k.add(lathe([(0,z0),(rr-.04,z0),(rr+.03,z0+.06),(rr,z0+.16),(rr,z0+.44),(rr+.03,z0+.54),(rr-.04,z0+.60),(0,z0+.60)],36),"LmSpear",.4)
    def lash(z0,nn,rr):
        t=np.linspace(0,nn*2*pi,nn*20); k.add(tube(np.stack([rr*np.cos(t),rr*np.sin(t),z0+.115*t/(2*pi)],1),.062,7),"LmRope",.3)
    lash(13.5,5,.42); lash(16.7,4,.39); k.M=rot(0,-9,0)@rot(0,0,8); 
    k.move(k.M@rot(-32),(0,0,0)); k.save(2.5,40)
def pennant():
    """hangs from the hoist at x 0 and flies to +x. uv1.x = distance from the hoist, for the wind"""
    k=Kit("SM_Lm_Pennant",3); nx,nz=130,44; u=np.linspace(0,1,nx); r=np.random.default_rng(5); L=8.6; X,Zt=np.meshgrid(u,np.linspace(-1,1,nz)); half=1.62*(1-.60*X)+.05*np.sin(X*17); sw=np.where(np.abs(Zt)<.5,(1-np.abs(Zt)/.5),0); ln=L*(1-.42*sw**1.2)*(1+.05*np.sin(Zt*9)+.05*pnoise(np.stack([Zt.ravel()*3,Zt.ravel()*0,Zt.ravel()*0],1),.5,3).reshape(X.shape)); ln*=np.where(Zt>.55,.80,1.0)
    x=X*ln; z=Zt*half-.55*X**1.5+.10*np.sin(X*8+Zt); y=.32*np.sin(X*9.5+Zt*.8)*X**.7+.15*np.sin(X*19+Zt*2)*X; P=np.stack([x,y,z],-1); V,Q=P.reshape(-1,3),gridq(nz,nx)
    # holes and long tears
    c=V[Q].mean(1); un=X.ravel()[Q].mean(1); zn=Zt.ravel()[Q].mean(1); kill=np.zeros(len(Q),bool)
    for hx,hz,ha,hb in((.42,.35,.050,.16),(.66,-.55,.06,.12),(.25,-.45,.022,.07)): kill|=((un-hx)/ha)**2+((zn-hz)/hb)**2<1+.4*np.sin(np.arctan2(zn-hz,un-hx)*5)
    for tz,tx in((-.72,.70),(.18,.52),(.80,.62),(-.25,.60)): kill|=(np.abs(zn-tz-.05*np.sin(un*20))<.055*(un-tx)/(1-tx)+.0)&(un>tx)
    Q=Q[~kill]; use=np.zeros(len(V),bool); use[Q]=1; V2,Q2,_=pick(V,Q,use); ub=X.ravel()[use]; N=normals(V2,Q2); t=.022; n=len(V2); E=np.concatenate([Q2[:,[i,(i+1)%4]] for i in range(4)]); key=np.sort(E,1); _,ix,ct=np.unique(key[:,0]*n+key[:,1],return_index=True,return_counts=True); B_=E[ix[ct==1]]; VV=np.concatenate([V2+N*t,V2-N*t]); QQ=np.concatenate([Q2,Q2[:,::-1]+n,np.stack([B_[:,1],B_[:,0],B_[:,0]+n,B_[:,1]+n],1)]); k.add((VV,QQ),"LmCloth",np.concatenate([ub,ub])); k.save(1.5,24)
def link(L=3.7,wd=2.45,rb=.34,open_=0,seed=0,n=72):
    """one stadium shaped link lying along x, bar radius rb; open_ > 0 breaks and bends one side"""
    h=(L-wd)/2; R_=wd/2-rb; t=np.linspace(0,1,n,endpoint=False); per=4*h+2*pi*R_; s=t*per; P=np.zeros((n,3))
    for i,q in enumerate(s):
        if q<2*h: P[i]=(-h+q,-R_,0)
        elif q<2*h+pi*R_: a=(q-2*h)/R_-pi/2; P[i]=(h+R_*math.cos(a),R_*math.sin(a),0)
        elif q<4*h+pi*R_: P[i]=(h-(q-2*h-pi*R_),R_,0)
        else: a=(q-4*h-pi*R_)/R_+pi/2; P[i]=(-h+R_*math.cos(a),R_*math.sin(a),0)
    r=np.random.default_rng(seed)
    if not open_:
        T,U,W_=unit(np.roll(P,-1,0)-np.roll(P,1,0)),None,None; U=np.tile([0,0,1.],(n,1)); W_=np.cross(T,U); a=np.linspace(0,2*pi,22,endpoint=False); wear=1-.13*bump(np.minimum(np.abs(t-.0),1-np.abs(t)),.06)[:,None]; V=(P[:,None]+(U[:,None]*np.cos(a)[None,:,None]+W_[:,None]*np.sin(a)[None,:,None])*(rb*wear)[...,None]).reshape(-1,3); V=V+unit(V-np.repeat(P,22,0))*(.03*pnoise(V,.7,seed)+.012*pnoise(V,.2,seed+1))[:,None]; return orient(V,gridq(n,22,True,True))
    j=np.roll(P,-int(n*.10),0)[:int(n*.93)]; m=len(j); s=np.linspace(0,1,m); e=np.clip((s-.80)/.2,0,1)[:,None]**1.4; j=j+A_([-.3,-1.3,1.1])*e*open_; rr=np.full(m,rb); rr[-1]*=.45; rr[-2]*=.75; rr[0]*=.55; rr[1]*=.8; return tube(j,rr,22,rough=(.35,.06),seed=seed)
def shackle():
    """stands over the path at y -20; origin (-60,-20,0)"""
    k=Kit("SM_Lm_Shackle",4); C0=A_([0,0,2.6]); Ra=10.0; nu,nv=420,72; r=np.random.default_rng(9)
    def half(t0,t1,seed):
        t=np.radians(np.linspace(t0,t1,nu)); v=np.linspace(-1.25,1.25,nv); T,Vv=np.meshgrid(t,v); S=T*Ra; sag=.10*pnoise(np.stack([S.ravel(),Vv.ravel()*0,Vv.ravel()*0+seed],1),4.,seed).reshape(T.shape); Rr=Ra+sag
        P=np.stack([Rr*np.cos(T),Vv+.05*np.sin(S*.6),2.6+Rr*np.sin(T)],-1); N=np.stack([np.cos(T),0*T,np.sin(T)],-1); av=np.abs(Vv)
        h=.24+.20*sst(.92,.98,av)*(1-.55*sst(1.12,1.25,av))-.07*bump(av-.84,.05)+.10*np.clip(1-((av-.66)/.10)**2,0,1)**.5*(.55+.45*np.cos(S*5.2+Vv*9)); lz=np.clip(1-(av/(.40*(1-((S/2.6)%1*2-1)**2*.92)+.02))**2,0,1); h+=.17*lz**.6; q=np.stack([S.ravel(),Vv.ravel()*1.,Vv.ravel()*0+3.7*seed],1); h+=(.035*pnoise(q,1.1,seed+2)+.018*pnoise(q,.33,seed+3)).reshape(h.shape)-dents(q,16,.55,.13,seed).reshape(h.shape)
        VQ=reduce(*orient(*plate(P,h,.12,N=N)),62000); g=.35+.55*np.clip(pnoise(VQ[0],1.7,seed)*.8+.35,0,1); k.add(orient(*VQ),"LmShackle",g,var=.5)
        for s_ in np.arange(t[0]*Ra+.6,t[-1]*Ra-.3,1.3):
            for vv in(-1.08,1.08):
                if r.random()<.1: continue
                n=A_([math.cos(s_/Ra),0,math.sin(s_/Ra)]); k.add(rivet(C0+n*(Ra+.36)+A_([0,vv,0]),n,.13),"LmShackle",.2)
    half(-4,112.6,1); half(117.4,184,2)
    # the hinge near the top, west side
    a=math.radians(115); n=A_([math.cos(a),0,math.sin(a)]); tt=A_([-math.sin(a),0,math.cos(a)]); c=C0+n*(Ra+.20)
    for i in range(5): y0=-1.35+i*.55; k.add(tube(np.stack([c+A_([0,y0+t_,0]) for t_ in(0,.04,.46,.50)]),[.50,.56,.56,.50],28,rough=(.4,.03),seed=i),"LmShackle",.4)
    for sg in(-1,1): k.add(tube(np.stack([c+A_([0,sg*q,0]) for q in(1.3,1.5,1.56,1.74,1.80)]),[.26,.26,.42,.42,.30],18),"LmShackle",.3)
    # the eye on the east shoulder and the three broken links
    a=math.radians(33); n=A_([math.cos(a),0,math.sin(a)]); t=A_([-math.sin(a),0,math.cos(a)]); p=C0+n*(Ra+.3)
    k.add(orient(*plate(np.stack([np.stack([p+t*x+A_([0,y,0])-n*.05 for x in np.linspace(-1.1,1.1,24)]) for y in np.linspace(-.85,.85,20)]),.26,.1,N=np.tile(n,(20,24,1)))),"LmShackle",.4)
    for x in(-.85,.85):
        for y in(-.6,.6): k.add(rivet(p+t*x+A_([0,y,0])+n*.2,n,.17),"LmShackle",.2)
    b=np.linspace(0,pi,22); k.add(tube(np.stack([p+n*(.1+1.15*math.sin(q))+A_([0,0,0])+t*(.62*math.cos(q)) for q in b]),.27,18,rough=(.4,.03),seed=3),"LmShackle",.4)
    gz=lambda x,y: float(ground(x-60,y-20)[0]); top=p+n*1.05
    e1=A_([top[0]+1.3,-2.8,gz(top[0]+1.3,-2.8)+.75]); ax=unit(e1-top); mid=top+ax*1.52; side=unit(np.cross(ax,[0,.25,1.])); up=np.cross(side,ax); k.add(link(3.7,2.3,.34,seed=1),"LmShackle",.45,M=np.stack([ax,side,up],1),at=mid)
    c2=mid+ax*1.45; X2,Y2=c2[0]-.1,c2[1]-1.35; k.add(link(3.9,2.5,.36,seed=2),"LmShackle",.6,M=rot(-84)@rot(0,24,0),at=(X2,Y2,gz(X2,Y2)+.62)); X3,Y3=X2+.35,Y2-3.3; k.add(link(4.2,2.7,.38,1,seed=3),"LmShackle",.6,M=rot(-60)@rot(0,74,0)@rot(0,0,-20),at=(X3,Y3,gz(X3,Y3)+1.15)); k.save(2.5,40)
def pauldron():
    """a ridged dome with a sun boss, three overlapping lames on the arm side (+x), a neck guard behind (-x). Origin: middle of the dome's foot"""
    k=Kit("SM_Lm_Pauldron",5); r=np.random.default_rng(3); RX,RY,HH=6.7,6.3,5.6; nt=512
    th=np.linspace(0,2*pi,nt,endpoint=False); s=np.linspace(.02,1,190); S,Th=np.meshgrid(s,th,indexing='ij'); ph=np.radians(93)*S
    def dome(S,Th,gr=0,dz=0): ph=np.radians(93)*S; q=np.sin(ph)**.92; return np.stack([(RX+gr)*q*np.cos(Th),(RY+gr)*q*np.sin(Th),HH*np.sign(np.cos(ph))*np.abs(np.cos(ph))**.9+dz],-1)
    P=dome(S,Th); N=gnorm(P,True); N*=np.sign((N*P).sum(-1).mean()); ar=S*8.6                    # ar: metres from the crown
    X_,Y_=P[...,0],P[...,1]; edges=(.55,2.75,4.75); h=np.full(X_.shape,.08); bow=X_-.055*Y_**2*-1*-1               # plates laid over each other towards the arm, their edges bowed
    for n_,e_ in enumerate(edges):
        a0=edges[n_-1] if n_ else -9.; on=(bow<=e_)&(bow>a0); d=e_-bow; h=np.where(on,.10+.34*np.clip(1-d/2.0,0,1)**1.2+.20*np.clip(1-((d-.24)/.23)**2,0,1)**.6-.06*bump(d-.62,.07)+.09*np.clip(1-((d-.86)/.11)**2,0,1)**.5,h)
    dl=np.hypot(X_+2.7,Y_*1.0); thb=np.arctan2(Y_,X_+2.7); h=np.where(bow<edges[0]-1.0,.10+.02*0,h); q_=dl/2.35; pet=np.abs(np.cos(thb*6))**.7
    h=h+(bow<edges[0]-.95)*(.24*np.clip(1-((q_-1.0)/.07)**2,0,1)**.6+.34*pet*sst(.40,.47,q_)*sst(.93,.70+.18*pet,q_)+.60*np.clip(1-(q_/.33)**2,0,1)**.5)
    kd=np.abs(Y_); h=h+.26*np.clip(1-(kd/.20)**2,0,1)**.6*sst(-.1,.3,bow)
    h=np.maximum(h,.10+.40*np.clip(1-((ar-8.24)/.35)**2,0,1)**.6); h+=.13*np.clip(1-((ar-7.62)/.14)**2,0,1)**.5
    q=P.reshape(-1,3); h=h+(.045*pnoise(q,1.6,1)+.016*pnoise(q,.35,2)).reshape(h.shape)-dents(q,16,.8,.22,7).reshape(h.shape); h-=.75*np.clip(1-(((P-A_([1.8,3.9,3.6]))**2).sum(-1))/1.9**2,0,1)**1.3
    V,Q=reduce(*orient(*plate(P,h,.14,cu=True,N=N)),130000); g=.3+.3*np.clip(pnoise(V,2.,5),-.6,1); k.add(orient(V,Q),"LmPauld",g,var=.55)
    for e_ in edges:
        for yy in np.arange(-5.6,5.7,.8):
            c=(bow-(e_-1.12))**2+(Y_-yy)**2; jj=np.unravel_index(np.argmin(c+(P[...,2]<.6)*9),c.shape)
            if c[jj]<.02 and r.random()>.07: k.add(rivet(P[jj]+N[jj]*(h[jj]-.02),N[jj],.17),"LmPauld",.1)
    for a in np.arange(0,2*pi,2*pi/36):
        if r.random()<.08: continue
        s_=7.95/8.6; p=dome(A_(s_),A_(a)); i=int(a/(2*pi)*nt)%nt; j=int((s_-.02)/.98*189); k.add(rivet(p+N[j,i]*.12,N[j,i],.15),"LmPauld",.1)
    for i in range(2):                                  # the lames: each comes out from under the one above it
        t2=np.radians(np.linspace(-72+7*i,72-7*i,260)); u=np.linspace(0,1,44); U,T2=np.meshgrid(u,t2,indexing='ij'); ends=np.clip((np.radians(72-7*i)-np.abs(T2))*7,0,None); out=.30+.62*i; z1=.55-1.45*i; P2=np.stack([(RX+out+.75*U-.25*U**2)*np.cos(T2),(RY+out+.75*U-.25*U**2)*np.sin(T2),z1+.5-1.9*U*np.sqrt(np.clip(ends/3.2,.12,1))],-1); N2=gnorm(P2); N2*=np.sign((N2*np.stack([np.cos(T2),np.sin(T2),0*T2],-1)).sum(-1).mean()); d=(1-U)*1.9; h=.08+.24*np.clip(1-((d-.25)/.25)**2,0,1)**.6+.10*np.clip(1-((d-.75)/.10)**2,0,1)**.5+.20*np.clip(1-((ends-.25)/.24)**2,0,1)**.6; q=P2.reshape(-1,3); h=h+(.05*pnoise(q,1.1,20+i)).reshape(h.shape)-dents(q,9,.6,.2,30+i).reshape(h.shape); k.add(reduce(*orient(*plate(P2,h,.10,N=N2)),22000),"LmPauld",.35,var=.25+.3*(i%2))
        for a in np.linspace(-1,1,11): a_=a*np.radians(64-7*i); jj=int((a_-t2[0])/(t2[-1]-t2[0])*259); r.random()>.1 and k.add(rivet(P2[24,jj]+N2[24,jj]*.1,N2[24,jj],.18),"LmPauld",.1)
    t2=np.radians(np.linspace(-58,58,200)); u=np.linspace(0,1,46); U,T2=np.meshgrid(u,t2,indexing='ij'); H=2.6*np.clip(np.cos(T2*1.5),0.02,1)**.6; b0=dome(np.full_like(U,.70),T2+pi); P3=b0+np.stack([-np.cos(T2)*(.25+1.0*U**2)*H*.42,-np.sin(T2)*(.25+1.0*U**2)*H*.42,U*H-.1],-1); N3=gnorm(P3); N3*=np.sign(-N3[...,0].mean()); d=(1-U)*H; h=.10+.26*np.clip(1-((d-.24)/.24)**2,0,1)**.6+.09*np.clip(1-((d-.7)/.10)**2,0,1)**.5; q=P3.reshape(-1,3); h=h+(.04*pnoise(q,.9,41)).reshape(h.shape)-dents(q,7,.6,.24,42).reshape(h.shape); k.add(reduce(*orient(*plate(P3,h,h*.7,N=N3)),18000),"LmPauld",.35,var=.7)
    k.move(rot(0,0,13)); print('low',min(q[0][:,2].min() for q in k.p)); k.save(2.5,40)
if __name__=="__main__":
    for n in (sys.argv[1:] or ["helmet","spear","pennant","shackle","pauldron"]): globals()[n]()
