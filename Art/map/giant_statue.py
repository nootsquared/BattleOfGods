"""The two sleeping gods of the sites: figures left half in the block they were cut from (after the Thetis and Neptune museum scans, public domain), on 3 m of carved plinth. python giant_statue.py A|B"""
import sys; from giant_lib import *
def rot(ax,a):
    c,s=math.cos(a),math.sin(a); return np.array(dict(x=[[1,0,0],[0,c,-s],[0,s,c]],y=[[c,0,s],[0,1,0],[-s,0,c]],z=[[c,-s,0],[s,c,0],[0,0,1]])[ax])
def bow(P,piv,R,z0,z1):
    w=sst(z0,z1,P[:,2])[:,None]; return P+((P-piv)@R.T+piv-P)*w
def fig(k):
    if k=="A":
        d=np.load(W+r'\scan_thetis.npz'); P,Q=d['v']*10,d['t']; P=P*[1,-1,-1]; P=P-(P.min(0)+P.max(0))/2; piv=np.array([.75,2.55,3.15]); P=bow(P,piv,rot('y',math.radians(27))@rot('x',math.radians(8)),2.9,3.7); P=(P-[.55,2.0,-1.75])*.575; P=P@rot('z',math.radians(-90)).T; P[:,2]+=.62
    else:
        d=np.load(W+r'\scan_neptune.npz'); P,Q=d['v']*10,d['t']; P=np.stack([P[:,0],P[:,2],-P[:,1]],1); P=P-(P.min(0)+P.max(0))/2; piv=np.array([.2,-.1,1.95]); P=bow(P,piv,rot('x',math.radians(-27))@rot('z',math.radians(6)),1.75,2.5); P=(P-[.05,.15,-1.75])*.86; P=P@rot('z',math.radians(180)).T; P[:,2]+=.35
    return P,Q
def rock(v,k):
    """the uncut block: big planes knocked off by the point chisel, higher behind him than before him"""
    r=np.random.default_rng(3 if k=="A" else 9); X,Y,Z=v.X,v.Y,v.Z; H_=dict(A=(.95,2.55),B=(1.15,2.75))[k]; d=np.full(v.n,-9.,f32)
    for i in range(13): a=2*math.pi*(i+r.uniform(-.25,.25))/13; t=r.uniform(.10,.30); n=np.array([math.cos(a),math.sin(a),t]); n/=np.linalg.norm(n); d=np.maximum(d,X*n[0]+Y*n[1]+Z*n[2]-r.uniform(1.66,1.86)*(1+.0*i))
    cr=np.sqrt(X*X+Y*Y)-1.88; d=np.maximum(d,cr)
    for i in range(6): a=math.pi/2+r.uniform(-.8,.8); b=r.uniform(.5,1.2); n=np.array([-.45*math.cos(a)*.6,-math.cos(b)*.75,math.sin(b)]); n/=np.linalg.norm(n); d=np.maximum(d,X*n[0]+(Y-1.0)*n[1]+(Z-H_[1]+r.uniform(-.1,.35))*n[2])
    front=np.maximum(d,Z*.96-Y*.10+X*(.08 if k=="A" else -.10)-H_[0]+.10*noise3(v,.9,4,2)); back=np.maximum(d,-(Y-(.55 if k=="A" else .45)-.22*noise3(v,1.1,6,2)+.10*Z)); d=smin(front,back,.18)
    lump=noise3(v,.55,8,3); st=np.sin((Z*1.0+X*.35+.30*lump)*46)*.007+np.sin((Z*.45-Y*.9+X*.4+.25*lump)*39)*.006; return (d+.035*lump+st).astype(f32)
def build(k,h=.03):
    P,Q=fig(k); v=Vol((-2.0,-2.0,-.12),(2.0,2.0,5.0),h); f=mesh_sdf(scene((P,Q)),v); X,Y,Z=v.X,v.Y,v.Z
    if k=="B":           # the trident and the raised forearm were never freed from the stone
        for lim in (np.maximum(np.maximum(.44-X,3.62-Z),-9),np.maximum(np.maximum(.70+.10*(Z-2)-X,Y+.02),.9-Z),np.maximum(np.maximum(1.02-X,2.55-Z),-9)): f=smax(f,-(np.broadcast_to(lim,v.n)+.05*noise3(v,.3,2,2)),.03)
    else:                # a fold of cloth across her breast
        s_=(Z-2.84)+.22*(X-.1); w=np.maximum(np.abs(s_)-.31,np.maximum(-.40-X,X-.95)); fold=.018*np.sin(s_*30+2.2*np.sin(X*3.1)+1.5*np.sin(X*7)); f=smin(f,smax(f-.045-fold,np.broadcast_to(w,v.n),.05),.02)
    f=smax(f,np.broadcast_to(np.sqrt(X*X+Y*Y)-1.80,v.n),.05); r=rock(v,k)
    if k=="B": r=smin(r,(np.sqrt(((X-1.10)/.64)**2+((Y-.30)/.88)**2+((Z-1.4)/1.75)**2)-1)*.6+.05*noise3(v,.5,5,3),.15)
    foot=np.maximum(np.maximum(np.sqrt(X*X+Y*Y)-1.88,Z-.16+.03*noise3(v,.6,12,2)),-Z-.05); v.d=smin(smin(f,r,.05),foot.astype(f32),.05); v.d=smax(v.d,np.broadcast_to(np.sqrt(X*X+Y*Y)-1.9,v.n),.03)
    V,F_=nets(v); V,F_=drop_bits(V,F_,400); V=relax(V,F_,1,.3); g=[(V[:,i]-v.lo[i])/h for i in range(3)]; isr=map_coordinates(r-f,g,order=1)<0; sc=scene((V,F_)); c=masks(V,F_,sc,1.1,28); c[:,2]=isr*1.; L=[(V,F_,c,0)]; pl=plinth(k); L+=pl
    P=np.vstack([a[0] for a in L]); o=np.r_[0,np.cumsum([len(a[0]) for a in L])]; Qs=np.vstack([a[1]+o[i] for i,a in enumerate(L)]); col=np.vstack([a[2] for a in L]); mi=np.concatenate([np.full(len(a[1]),a[3]) for a in L]); n=f"SM_Statue{k}"; np.savez(W+rf"\{n}.npz",P=P.astype(f32),Q=Qs.astype(np.int32),col=col.astype(f32),mat=f"Wake{k},Plinth",mi=mi.astype(np.int32)); print(n,len(tri(Qs)),"tris",P.min(0).round(2),P.max(0).round(2)); return P,Qs
def plinth(k):
    """three metres of carved block under the ground: base, a band of running key, panels with laurel (A) or thunder (B), a worn top"""
    v=Vol((-2.0,-2.0,-3.15),(2.0,2.0,.10),.028); X,Y,Z=v.X,v.Y,v.Z; ax,ay=np.abs(X),np.abs(Y); r=lambda w,b: np.sqrt(np.maximum(ax-w+b,0)**2+np.maximum(ay-w+b,0)**2)+np.minimum(np.maximum(ax-w+b,ay-w+b),0)-b
    lv=lambda z: np.interp(z,[-3.2,-2.70,-2.66,-2.52,-2.44,-.62,-.55,-.42,-.36,-.20,-.12,.0],[1.86,1.86,1.82,1.80,1.70,1.70,1.74,1.78,1.84,1.86,1.86,1.78]); w=lv(Z.ravel()).astype(f32)[None,None,:]; q=np.maximum(ax-w+.10,0)**2+np.maximum(ay-w+.10,0)**2; d=np.sqrt(q)+np.minimum(np.maximum(ax-w+.10,ay-w+.10),0)-.10; d=np.maximum(d,Z-.02)
    side=ax>ay; t=np.where(side,Y*np.sign(X),-X*np.sign(Y)); dep=np.zeros(v.n,f32)
    zz=(Z+2.05)/1.25; u=t/1.25; box_=np.maximum(np.abs(t)-1.28,np.abs(Z+1.32)-.60); dep=np.maximum(dep,.055*(box_<0)); fr=np.abs(box_+.07)<.022; dep=np.where(fr,.02,dep)                                    # sunk panel with a fillet
    cell=.34; a=(t/cell)%1.; b=(Z+2.42)/.26; key=((b>0)&(b<1))&(((np.abs(b-.10)<.09)|(np.abs(a-.10)<.10)|((np.abs(b-.90)<.09)&(a>.10)&(a<.72))|((np.abs(a-.66)<.09)&(b>.35))|((np.abs(b-.42)<.09)&(a>.34)&(a<.72)))); dep=np.where((b>-.12)&(b<1.12)&~key,np.maximum(dep,.045),dep)
    if k=="A":
        for s in (-1,1):
            for i in range(9): c0=s*(.12+i*.115),-1.62+.55*math.sin(i/8*1.5); th=s*(1.1-.09*i); 
            for i in range(9):
                cx,cz=s*(.10+i*.118),-1.70+.78*math.sin(i/8*1.45)
                for o in (-1,1): th=math.atan2(.78*math.cos(i/8*1.45),s*1.)+o*.62; dx,dz=t-cx-math.cos(th)*.12,Z-cz-math.sin(th)*.12; p,q_=dx*math.cos(th)+dz*math.sin(th),-dx*math.sin(th)+dz*math.cos(th); e=np.sqrt((p/.135)**2+(q_/(.05*(1-.35*p/.135)))**2); dep=np.where(e<1,.055*e**2-.01,dep)
    else:
        for i in range(5):
            th=math.pi/2+(i-2)*.30
            for s in (-1,1): p,q_=t*math.cos(th)*s+(Z+1.32)*math.sin(th)*s,-t*math.sin(th)*s+(Z+1.32)*math.cos(th)*s; wv=.045*np.sin(p*19)*(p>.12); e=np.abs(q_-wv)-(.050*(1-p/.60)+.012); dep=np.where((p>0)&(p<.56)&(e<0),.0,dep)
        dep=np.where(np.sqrt(t*t+(Z+1.32)**2)<.15,-.01,dep)
    v.d=(d+dep+.02*np.maximum(noise3(v,.5,7,3),0)).astype(f32); v.d=np.maximum(v.d,-Z-3.0); V,F_=nets(v); V,F_=drop_bits(V,F_,300); V=relax(V,F_,1,.3); V[:,2]-=.02; c=masks(V,F_,scene((V,F_)),.6,20); c[:,2]=0; return [(V,F_,c,1)]
if __name__=="__main__":
    S=sys.argv[2] if len(sys.argv)>2 else None
    M_=build(sys.argv[1]); 
    if S: shoot([M_],[(6.5*math.sin(a),-6.5*math.cos(a),1.7,90+math.degrees(a),6,50) for a in (0,.9,3.14,-.9)],S+f"/st{sys.argv[1]}.png",560,680,ground=False,cols=4)
