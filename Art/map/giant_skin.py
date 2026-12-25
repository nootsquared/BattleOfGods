"""The ground that is his skin: Palm, Forearm, Eye, Jaw, Collar. Follows the plan's floor within 3 cm but for the creases."""
from giant_lib import *
ZN=["Palm","Forearm","Eye","Jaw","Collar"]; ids=[NAMES.index(z) for z in ZN]
def seg(X,Y,P,w,dep):
    c=spline(P,80); d=np.full(X.shape,9.,f32); 
    for (a,b),(e,f) in zip(c[:-1,:2],c[1:,:2]): q=np.array([e-a,f-b]); t=np.clip(((X-a)*q[0]+(Y-b)*q[1])/(q@q+1e-9),0,1); d=np.minimum(d,np.hypot(X-a-q[0]*t,Y-b-q[1]*t))
    return -dep*np.exp(-(d/w)**2)+dep*.35*np.exp(-((d-w*2.4)/(w*1.1))**2)
def build(h=.2):
    ok=np.isin(ZONE,ids)&OPENF|(F['sill']&np.isin(ZONE,[-1]+ids)&(FLOOR>3)); inf=distance_transform_edt(~ok,return_indices=True); near=np.nan_to_num(FLOOR)[inf[1][0],inf[1][1]]; dd=inf[0]*C; parts=[]
    other=OPENF&~ok
    for z,(x0,y0,x1,y1) in dict(Palm=(-88,-7,-41,41),Jaw=(-7,8.5,17,36)).items():
        xs=np.arange(x0,x1+h/2,h); ys=np.arange(y0,y1+h/2,h); X,Y=np.meshgrid(xs,ys,indexing='ij'); g=[(Y+R)/C-.5,(X+R)/C-.5]; Hh=map_coordinates(near,g,order=1); D=map_coordinates(dd,g,order=1); O=map_coordinates(distance_transform_edt(~other)*C,g,order=1); Zi=np.round(np.array(g)).astype(int); zid=ZONE[Zi[0].clip(0,895),Zi[1].clip(0,895)]
        want={"Palm":["Palm"],"Arm":["Forearm","Eye"],"Jaw":["Jaw"],"Collar":["Collar"]}[z]; mine=ok&np.isin(ZONE,[NAMES.index(q) for q in want]+([-1] if z=="Arm" else [])); dm=distance_transform_edt(~mine)*C; DM=map_coordinates(dm,g,order=1); n=np.zeros(X.shape)
        P2=np.stack([X,Y,X*0+3.3],-1).reshape(-1,3); n=.012*pnoise(P2,2.2,3,3).reshape(X.shape)+.010*pnoise(P2,.7,5,2).reshape(X.shape)
        if z=="Palm":
            for L,w,d in (([(-47,1.5),(-54,4),(-60,9.5),(-63.5,16),(-64,23),(-62,31),(-57,38)],.26,.085),([(-78,6),(-72,9.5),(-65,12.5),(-57,14),(-49,19),(-44,27)],.24,.08),([(-79,33),(-75,27),(-73.5,20),(-75.5,12),(-79.5,7.5)],.24,.08),([(-52,10),(-55,20),(-60,30)],.16,.05),([(-68,31),(-71,24),(-70,16)],.14,.045),([(-46,12),(-49,16),(-54,18)],.12,.04),([(-66,0),(-62,5),(-61,8)],.12,.04),([(-77,36),(-71,34),(-67,35.5)],.13,.04)): n+=seg(X,Y,L,w,d)
            for y in (4,14,24,34):
                for o in (0,.75): n+=seg(X,Y,[(-79.3+o,y-2.6),(-78.9+o,y),(-79.3+o,y+2.6)],.13,.05)
            # swelling of the flesh, far too gentle to feel
        elif z=="Arm":
            for x in (-39.5,-38.7,-33,-24.5,-23.6): n+=seg(X,Y,[(x-.4,15),(x+.3,18.5),(x-.3,22.6)],.14,.05)
            n+=seg(X,Y,[(-16,17),(-12.4,18.8),(-9.4,18.0)],.18,.07)+seg(X,Y,[(-16.4,25),(-13,22.8),(-9.2,23.6)],.16,.06)
        elif z=="Jaw": n+=.035*np.sin(Y*2.1+.5*np.sin(X*1.3))*np.exp(-((X+1)/3.2)**2)*(Y<27)+seg(X,Y,[(-1,10),(-1.2,18),(-.6,26),(3,29),(10,30),(12,35)],.35,.06)
        elif z=="Collar":
            for y in (-3,4.5,12,19.5,27): n+=seg(X,Y,[(30.4,y),(36,y+1.2),(43.6,y+.2)],.16,.05)
        Z=Hh+n*sst(0,.5,1.2-D)+.012; k=(DM<.55)&(O>.05); I=np.full(X.shape,-1,int); a=k[:-1,:-1]&k[1:,:-1]&k[1:,1:]&k[:-1,1:]; use=np.zeros(X.shape,bool)
        for s in ((slice(None,-1),slice(None,-1)),(slice(1,None),slice(None,-1)),(slice(1,None),slice(1,None)),(slice(None,-1),slice(1,None))): use[s]|=a
        I[use]=np.arange(use.sum()); Q=np.stack([I[:-1,:-1][a],I[1:,:-1][a],I[1:,1:][a],I[:-1,1:][a]],1); P=np.stack([X[use],Y[use],Z[use]],1); np.savez(W+rf"\_skin{z}.npz",P=P,Q=Q); print("skin",z,len(P),"off by",np.abs(n[use]).max().round(3),"mean",np.abs(n[use]).mean().round(3))
if __name__=="__main__": build()
