"""Hand, arm, trunk, ribs, spine, thigh: python giant_body.py <part> [voxel]"""
import sys; from giant_lib import *; import json
part=sys.argv[1]; H=float(sys.argv[2]) if len(sys.argv)>2 else .25; SKY=lambda X,Y,h: np.full(np.broadcast(X,Y).shape,60.,f32)
fl=lambda x,y: float(np.nan_to_num(FLOOR[int((y+R)/C),int((x+R)/C)]))
GX,GY=np.meshgrid((np.arange(FLOOR.shape[1])+.5)*C-R,(np.arange(FLOOR.shape[0])+.5)*C-R)
def out(v,name,least=1500,rel=2):
    P,Q=nets(v); P,Q=drop_bits(P,Q,least); P=relax(P,Q,rel,.35); np.savez(W+rf"\_{name}.npz",P=P,Q=Q); print(name,len(P),P.min(0).round(1),P.max(0).round(1),flush=True)
def finger(v,y,seed,tall=1.,snap=0.,thick=1.):
    r=np.random.default_rng(seed); j=r.normal(size=8)*.22; K=np.array([(-83.5,y,-1.5),(-83.9,y+j[0]*.4,2.2),(-85.3+j[1]*.5,y+j[1],6.5*tall),(-81.2+j[3],y+j[3],9.95*tall),(-77.9,y+j[4],9.45*tall),(-74.6+j[5],y+j[5],8.0*tall)]); g=np.r_[0,np.cumsum(np.linalg.norm(np.diff(K,axis=0),axis=1))]; uu=np.linspace(0,g[-1],64); c=np.stack([np.interp(uu,g,K[:,k]) for k in range(3)],1); c=np.stack([gaussian_filter(np.pad(c[:,k],12,mode='reflect',reflect_type='odd'),2.6)[12:-12] for k in range(3)],1); u=uu/g[-1]; u1,u2=g[2]/g[-1],g[3]/g[-1]
    if snap: m=int(64*(1-snap)); c=c[:m]; u=u[:m]
    rr=np.interp(u,[0,.16,u1-.13,u1,u1+.12,u2-.02,u2+.09,.90,.96,1],np.array([2.05,2.1,2.16,2.42,2.02,2.14,1.84,1.80,1.50,1.0])*thick); X,Y,Z=v.X,v.Y,v.Z; d=tube(v,c,rr,3.)
    T=np.gradient(c,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True); f=lambda q:int(q*63)
    for q,bump in ((u1,.40),(u2,.36)):                    # the two joints: bone under the skin on the back, folds inside
        i=f(q)
        if i>=len(c): continue
        t=T[i]; n=np.array([-t[2],0,t[0]]); n=n if n[2]-n[0]>0 else -n; o=c[i]; s=(X-o[0])*t[0]+(Y-o[1])*t[1]+(Z-o[2])*t[2]; h=((X-o[0])*n[0]+(Z-o[2])*n[2])/rr[i]; near=(np.abs(s)<2.2)
        d=d-bump*np.exp(-(s/1.15)**2)*sst(-.1,.9,h)*near
        for off,w in ((0,.20),(.48,.12),(-.48,.12)): d=d+w*np.exp(-((s-off-.12*np.sin(Y*2.1))/.12)**2)*near
    if snap:
        i=int(63*(u1+u2)/2); np.savez(W+r'\ring.npz',c=c[i],t=T[i],r=rr[i])
        o=c[-1]; t=T[-1]; d=smax(d,(X-o[0])*t[0]+(Y-o[1])*t[1]+(Z-o[2])*t[2]-.2+.55*noise3(v,1.5,seed,3),.10)
    else:                                                   # the nail, let into the back of the last joint, its root under a fold of skin
        i=f(.91); t=T[i]; n=np.array([-t[2],0,t[0]]); n=n if n[2]>0 else -n; o=c[i]; a=(X-o[0])*t[0]+(Y-o[1])*t[1]+(Z-o[2])*t[2]; w=Y-o[1]; h=(X-o[0])*n[0]+(Z-o[2])*n[2]; e=((np.abs(a)/1.55)**3+(np.abs(w)/(1.20*thick))**3)**(1/3.); on=sst(.1,.5,h); d=d+on*(.20*np.exp(-((e-1.)/.085)**2)*(e<1.6)); d=np.where((e<1)&(h>.1),d-.10*(1-e**5)*on,d)
    return d.astype(f32)
if part=="hand":
    v=Vol((-96,-25,-1),(-31,46,15),H); print(v.n)
    for (y,se,ta,sn,th) in ((4,1,.98,0,1.),(14,2,1.07,0,1.04),(24,3,1.03,.36,1.02),(34,4,.90,0,.90)): v.add(finger(v,y,se,ta,sn,th),.01); yy=y-2; v.add(coverblock(v,[(-87,yy),(-83,yy-1),(-80.5,yy+1.5),(-81.5,yy+4),(-87,yy+4)],4.4,1.0),1.5)
    
    # heel of the hand, the ball of the thumb, the thumb itself lying out to the south-east
    v.add(ellipsoid(v,(-39,31,2.6),(9,10,9.4)),1.5); v.add(ellipsoid(v,(-39,5,2),(9,7,8.6)),1.5); v.add(ellipsoid(v,(-70,45,1),(9,4,8.4)),1.); v.add(ellipsoid(v,(-73,-8.6,1),(8,4,8.2)),1.)
    A=np.array([(-52,2,-1),(-47.3,-4.4,4.6),(-44.4,-11.0,8.0),(-41.0,-17.0,9.7),(-39.6,-20.4,12.6)]); R_=[4.6,4.3,3.5,3.0,2.1]
    for a,b_,ra,rb in zip(A,A[1:],R_,R_[1:]): v.add(tube(v,[a,b_],[ra,rb],3),.7)
    v.add(ellipsoid(v,A[2]+(0,0,.4),(3.9,3.9,3.7)),.6); t=(A[3]-A[1])/np.linalg.norm(A[3]-A[1]); q=(v.X-A[2][0])*t[0]+(v.Y-A[2][1])*t[1]+(v.Z-A[2][2])*t[2]
    for o in (0,.5,-.5,.95): v.d=v.d+.17*np.exp(-((q-o)/.15)**2)*(np.abs(v.X-A[2][0])<6)*(np.abs(v.Y-A[2][1])<6)*(v.Z>4)
    v.add(coverblock(v,[(-49,-6),(-42,-6),(-42,-2),(-46,2),(-50,0)],5.2,.5),.7)
    pads=np.zeros(FLOOR.shape,np.uint8); [cv2.fillPoly(pads,[np.array([((x+R)/C-.5,(y+R)/C-.5) for x,y in ((-87,q),(-83,q-1),(-80.5,q+1.5),(-81.5,q+4),(-87,q+4))]).round().astype(np.int32)],1) for q in (2,12,22,32)]; pads=pads>0; mine=((GX<-80)&(GX>-88))|((GX>-50.6)&(GX<-41.4)&(GY<2.6)&(GY>-6.6)); v.cut(free(v,4.6,.4,cover_open=~mine,solid=pads)+.08,.25); out(v,"hand")
if part=="arm":
    v=Vol((-48,4,-1),(-14,36,16),H); print(v.n); X,Y,Z=v.X,v.Y,v.Z; x=0
    # two long muscles with the path in the valley between them, tendons running to the wrist
    v.add(capsule(v,(-47,11.6,4.9),(-31,11.0,6.3),3.6,4.9),1.2); v.add(capsule(v,(-31,11.0,6.3),(-13,12.2,5.3),4.9,4.2),1.2); v.add(capsule(v,(-47,26.2,4.3),(-30,26.6,6.5),4.0,5.2),1.2); v.add(capsule(v,(-30,26.6,6.5),(-15,28.5,6.1),5.2,4.4),1.2)
    for y0,y1,z0 in ((9.4,8.6,7.5),(12.4,13.2,9.3),(25.2,23.6,8.7),(28.0,28.4,8.3)): v.add(tube(v,spline([(-48,y0,z0-1.8),(-40,y0*.6+y1*.4,z0-.4),(-32,y1,z0+1.0),(-24,y1,z0+.4)],14),np.linspace(.75,.45,14),2),.8)
    V=[(-46,10.8,7.9),(-41,12.6,9.8),(-36,10.6,10.9),(-32,12.9,11.4),(-28,11.2,10.7)]; v.add(tube(v,spline(V,30),np.full(30,.34),2),.5); v.add(tube(v,spline([(-38,11.3,10.3),(-37,9,9.9),(-35,7.9,7.9),(-34,7.4,5.2)],16),np.full(16,.27),2),.4)
    V=[(-46,27.2,7.7),(-40,25.6,9.9),(-34,27.6,11.5),(-29,25.6,11.6),(-25,27.6,10.9)]; v.add(tube(v,spline(V,30),np.full(30,.36),2),.5)
    v.cut(free(v,60,.4,SKY,cover_open=True)+.08,.25); v.d=smax(v.d,np.broadcast_to(-(X+48)-0+.0,v.n),.1); out(v,"arm")
if part=="trunk":
    v=Vol((15,-37,-2),(112,44,16),H); print(v.n); X,Y,Z=v.X,v.Y,v.Z; 
    v.add(capsule(v,(16,22,3.6),(36,19,4.6),9.3,10.5,.84),2.); v.add(ellipsoid(v,(36,15,-.5),(17,25,13.4)),2.); v.add(ellipsoid(v,(68,17.5,-1.5),(33,30,14.6)),2.5); v.add(capsule(v,(86,12,0),(103,-6,1.4),15,13.2,.82),3.); v.add(capsule(v,(101,-6,1.4),(103,-31,1.0),12.2,10.2,.92),2.)
    v.add(ellipsoid(v,(104,2,7.5),(6.5,9,5.4)),2.)                                                         # the point of the hip
    for i,(x0,w) in enumerate(((50,1),(57.5,1),(65,1),(72.5,1),(80,1),(87,1))):          # the lower ribs showing through the skin of his flanks
        for s,yy in ((-1,-8.2),(1,41.5)): v.add(tube(v,spline([(x0-1.5,17.5+s*(26.5-abs(x0-68)*.16),1.),(x0-.2,17.5+s*(23.6-abs(x0-68)*.13),7.6),(x0+1.2,17.5+s*18.5,11.0)],12),np.full(12,1.15),2.5),1.1)
    for a,b_ in (((25,33,8.8),(20,20,10.6)),((27,2,8.0),(18,14,10.2))): v.add(capsule(v,a,b_,1.9,1.5),1.2)      # neck cords
    v.add(tube(v,spline([(30,30,10.4),(28.4,22,12.3),(28.8,14,12.0),(29.6,8.0,9.2)],20),np.full(20,1.5),3),1.2)     # collarbone along the west of Collar
    v.add(ellipsoid(v,(41.5,37,5),(5.5,6,7.4)),1.4)                                                         # corner of the shoulder blade
    # the marrow bone: a hollow shaft through the thigh, old breaks in its roof let the light in
    M=spline([(96,-32,3.4),(96,-16,3.4),(96.0,-2,3.4),(96.6,10,3.4),(96.9,20,3.4),(95.8,29,3.4),(93.2,36.5,3.4)],40); v.add(tube(v,M,np.full(40,5.2),3),1.)
    pit=samp(EP,v); v.cut(np.broadcast_to(np.maximum(pit-.6,-(v.Z+2.6)),v.n).astype(f32),.4)
    def sky(XX,YY,h):
        m=(XX>92.2)&(XX<101)&(YY<33.5)&(YY>-31); cx=np.interp(YY,M[:,1],M[:,0]); t=np.clip(np.abs(XX-cx)/3.6,0,1); return np.where(m,4.6+1.5*np.sqrt(1-t*t),60.).astype(f32)
    fr=free(v,60,.4,sky,cover_open=True); v.cut(fr+.08,.25); lump=noise3(v,2.2,9,3)
    for yc,L_,sk in ((-24.5,2.6,.4),(-15,2.0,-.5),(-6.5,3.0,.3),(3,1.7,.6),(12.5,3.2,-.3),(22.5,2.4,.4)):
        cx=np.interp(yc,M[:,1],M[:,0]); a=np.sqrt(((X-cx-(Y-yc)*sk)/(1.55+.10*np.maximum(Z-6,0)))**2+((Y-yc)/(L_+.16*np.maximum(Z-6,0)))**2)-1; v.cut(np.maximum(np.broadcast_to(a,v.n)*1.5+lump*.35,4.5-Z).astype(f32),.35)
    out(v,"trunk")
if part=="ribs":
    v=Vol((44,1,-1),(92,36,16.5),H); print(v.n); X,Y,Z=v.X,v.Y,v.Z; lump=noise3(v,1.6,5,3)
    # x, bow, top, west/east lean, how far each side still reaches (0 foot .. 1 crown)
    for i,(x,bow,top,ls,ln) in enumerate(((52,-1.6,12.2,1,1),(61.5,-2.0,13.4,1,.80),(76,1.3,13.5,.66,1),(85,2.1,12.2,1,1))):
        for s,reach in ((-1,ls),(1,ln)):
            y=lambda q: 17.65+s*q
            c=spline([(x,y(12.25),-1.2),(x,y(12.35),2.0),(x+bow*.25,y(12.3),5.4),(x+bow*.6,y(11.0),8.8),(x+bow*.9,y(7.6),top-1.7),(x+bow,y(3.6),top-.25),(x+bow,y(-.3),top)],44); m=max(8,int(44*reach)); c=c[:m]; r=np.interp(np.linspace(0,reach,m),[0,.25,.45,.8,1],[1.35,1.22,1.05,.95,1.12]); 
            d=np.full(v.n,50.,f32); T=np.gradient(c,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True); 
            for o,k in ((-.52,.86),(0,1.),(.52,.86)): cc=c.copy(); cc[:,0]+=o*r; d=smin(d,tube(v,cc,r*.78*k,2),.3)                      # broad flat bone, not a pipe
            g=c.copy(); g[:,1]-=s*r*1.0*np.abs(T[:,2]); g[:,2]-=r*1.0*np.abs(T[:,1]); d=smax(d,-tube(v,g[4:-3],np.full(len(g)-7,.24),2),.25)     # the groove under every rib
            if reach<1: e=c[-1]; t=T[-1]; d=smax(d,(X-e[0])*t[0]+(Y-e[1])*t[1]+(Z-e[2])*t[2]-.3+.9*noise3(v,1.1,i+3,2),.1)
            v.add(d,.5)
            yy=(4,6.8) if s<0 else (28.5,31.3); v.add(coverblock(v,[(x-1.3,yy[0]),(x+1.3,yy[0]),(x+1.3,yy[1]),(x-1.3,yy[1])],fl(x,sum(yy)/2)+2.95+.25*math.sin(i*2+s),.32,.02),.35)
    # what is left of the breastbone, bridging the crowns
    for a,b_,w in (((49.6,17.6,12.2),(56.2,17.3,13.2),1.25),((71.8,17.9,14.0),(88.0,17.5,12.3),1.2)):
        c=spline([a,tuple((np.array(a)+b_)/2+(0,.3,.55)),b_],20)
        for o in (-1.0,0,1.0): cc=c.copy(); cc[:,1]+=o*w*(1+.25*np.sin(np.arange(20)*.9)); v.add(tube(v,cc,np.full(20,.62),2),.5)
    v.d=v.d+np.maximum(lump-.55,0)*.35*(Z>3.2); v.cut(free(v,4.55,.4)+.02,.2); out(v,"ribs",900)
if part=="spine":
    v=Vol((49,38,-.6),(84,47.5,10),min(H,.16)); print(v.n); X,Y,Z=v.X,v.Y,v.Z
    for i,x in enumerate((53,62,71,80)):
        d=np.full(v.n,50.,f32); tilt=.12*math.sin(i*2.2); b0=fl(x,42.5); top=b0+2.95+.3*math.sin(i*1.7+1)
        d=coverblock(v,[(x-1.6,41),(x+1.6,41),(x+1.6,44),(x-1.6,44)],top,.42,.03); z=(Z-b0)/(top-b0); d=d+.34*np.exp(-((z-.5)/.30)**2)*(Z<top+.5)            # a drum with a waist and lipped rims
        d=smin(d,ellipsoid(v,(x,42.5,top+.05),(1.5,1.35,.38)),.25)
        s=1 if i%2 else -1; d=smin(d,tube(v,spline([(x,42.6,top-.2),(x+.3*s,43.2,top+1.5),(x+.2*s,44.4,top+3.1+.5*s)],12),np.linspace(1.0,.42,12),2),.5)                                  # the thorn of the back
        for q in (-1,1): d=smin(d,tube(v,spline([(x+q*.9,42.6,top-.5),(x+q*1.9,42.9,top+1.25),(x+q*3.0,43.2,top+1.95)],10),np.linspace(.72,.36,10),2),.4)          # side wings, over head height
        v.add(d,.05)
    v.d=v.d+np.maximum(noise3(v,1.1,3,3)-.5,0)*.3; v.cut(free(v,4.6,.4)+.02,.12); out(v,"spine",300)
