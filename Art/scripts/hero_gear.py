"""Hero step 4: everything worn. hair.blend -> gear.blend"""
import sys; sys.path.insert(0,r"C:\BattleOfGods\Art\scripts")
from hero_kit import *
import random
bpy.ops.wm.open_mainfile(filepath=H+"hair.blend"); D=bpy.data.objects; B=Body(D["lo"]); rnd=random.Random(5); pi=math.pi
Tor=B.part(lambda P,w:w("upperarm","lowerarm","hand","thumb","index","middle","ring","pinky")<.45)
def dirs(th): return np.stack([np.sin(th),-np.cos(th),0*th],-1)
def yc(z): return np.interp(z,[.6,.9,1.05,1.2,1.35,1.5],[-.005,-.004,-.01,.0,.012,.02])
def ringz(T,Z,th,sm=(2,2),clear=.004,wrap=True):
    nv,nu=Z.shape; TH=np.broadcast_to(th,(nv,nu)); O=np.stack([0*Z,yc(Z),Z],-1); Dv=dirs(TH); r=fill(cast(T,O,Dv,True),wrap); r=np.maximum(g1(g1(r,sm[0],0,False),sm[1],1,wrap),r-.004)+clear; r=g1(g1(r,1.2,0,False),1.2,1,wrap); return O,Dv,r
deg=np.degrees
def curve(th,xs,ys): a=np.abs(deg((th+pi)%(2*pi)-pi)); y=np.interp(a,xs,ys); return y
def setw(o,**k): o["w"]=json.dumps(k)
def tile(o,n): o["tile"]=n; return o
def disc(name,c,n,up,R,prof,tl,nr=22,na=56,mat="Gear",w=None):
    x,y,z=frame(n,np.cross(up,n)); c=np.asarray(c,float); V=[c+z*prof(0,0)];UV=[(.5,.5)];F=[]
    for i in range(1,nr+1):
        for j in range(na): a=2*pi*j/na; r=i/nr; rr=r*R; V.append(c+(x*math.cos(a)+y*math.sin(a))*rr+z*prof(r,a)); UV.append((.5+.5*r*math.cos(a),.5+.5*r*math.sin(a)))
    k=len(V)-na
    for j in range(na): V.append(V[k+j]-z*(R*.12)-(V[k+j]-c)*.04); UV.append(UV[k+j])
    F=[(0,1+j,1+(j+1)%na) for j in range(na)]+[(1+i*na+j,1+(i+1)*na+j,1+(i+1)*na+(j+1)%na,1+i*na+(j+1)%na) for i in range(nr) for j in range(na)]
    o=add(name,V,F,UV,(2*R,2*R),mat,w); return tile(o,tl)
# ---------- cuirass ----------
nu=228; th=np.linspace(0,2*pi,nu,endpoint=False); v=np.linspace(0,1,74)[:,None]
zt=g1(curve(th,[0,14,27,38,48,58,70,90,108,122,135,150,180],[1.398,1.410,1.446,1.462,1.446,1.392,1.325,1.296,1.318,1.352,1.405,1.462,1.478]),2.0,0,True)
zb=g1(curve(th,[0,20,45,80,110,150,180],[1.000,1.018,1.040,1.046,1.040,1.022,1.012]),3,0,True)
O,Dv,r=ringz(Tor,zb+(zt-zb)*v,th,(2.2,3.0),.0085); fl=.013*(1-ss(0,.10,np.broadcast_to(v,r.shape))); r=r+fl; P=O+Dv*r[...,None]
edge=lambda V_,lo,hi:np.maximum(1-ss(lo,hi,V_),0)
Vd=np.minimum(v*(zt-zb),(1-v)*(zt-zb)); rel=.0026*(1-ss(.017,.020,Vd))                                    # raised trim follows every edge
rel=rel+.0040*np.exp(-(deg((th+pi)%(2*pi)-pi)/2.2)**2)*ss(.05,.2,v)*(1-ss(.80,.97,v))                     # keel down the breastbone
P=np.roll(P,nu//2,1); rel=np.roll(np.broadcast_to(rel,P.shape[:2]),nu//2,1); cu=shell("cuirass",P,True,.005,.014,relief=rel,w=dict(allow=["spine_02","spine_03","spine_04","spine_05"],smooth=6))
_m=cu.data; _n=len(_m.loops); _u=np.empty(_n*2,'f'); _m.uv_layers[0].data.foreach_get("uv",_u); _u=_u.reshape(-1,2); _L=np.empty(_n,'i'); _m.loops.foreach_get("vertex_index",_L); _z=getv(cu)[_L,2]; _w=ss(.10,.30,np.minimum(_u[:,1],1-_u[:,1])); _u[:,1]=_u[:,1]*(1-_w)+_w*np.clip((_z-1.005)/(1.462-1.005),.06,.94); _m.uv_layers[0].data.foreach_set("uv",_u.ravel())
bmC=BVHTree.FromPolygons([x.co for x in cu.data.vertices],[p.vertices[:] for p in cu.data.polygons])
# ---------- belt ----------
v=np.linspace(0,1,12)[:,None]; zb=.978+0*th; zt=1.040+0*th; O,Dv,r=ringz(Tor,zb+(zt-zb)*v,th,(4,5),.016); r=np.maximum(r.max(0,keepdims=True)*.6+r*.4,r); P=O+Dv*r[...,None]; belt=shell("belt",np.roll(P,nu//2,1),True,.006,.008,w=dict(fix={"pelvis":.6,"spine_01":.4})); rb=r.mean(0)
fr=P[6,0]; disc("buckle",fr+[0,-.004,0],(0,-1,.05),(0,0,1),.050,lambda r_,a:.009+.006*(1-r_**2)+.0035*(ss(.80,.84,r_)-ss(.97,1.0,r_)),"emblem",w=dict(fix={"pelvis":.6,"spine_01":.4}))
# ---------- skirt cloth, leather straps, hip plates ----------
Zs=np.linspace(1.0,.60,34)
hull=[]; Pb=B.P[(B.W[:,[i for i,n in enumerate(B.names) if any(k in n for k in("arm","hand","thumb","index","middle","ring","pinky"))]].sum(1)<.3)]
for z in Zs: b=Pb[np.abs(Pb[:,2]-z)<.012]-[0,yc(z),0]; hull.append((b[:,:2]@dirs(th)[:,:2].T).max(0))
hull=np.maximum.accumulate(np.array(hull),0); hull=g1(hull,3,0,False)
def hang(off,flare): t=(1.0-Zs)/(1.0-.60); return hull+off+flare*t[:,None]**1.1
nS=th.size; t_=((1.0-Zs)/.40)[:,None]; fold=(.5+.5*np.sin(th*17+1.1*np.sin(th*3)+.8*t_)); fold=fold**.8; R_=hang(.009,.006)+.011*t_**.8*fold; Zc=(1.0-(1.0-Zs)*.66)[:,None]-.018*np.sin(th*2+1)*t_-.012*fold*t_
P=np.stack([np.sin(th)*R_,yc(Zs)[:,None]-np.cos(th)*R_,Zc*np.ones_like(R_)],-1)[::-1]; shell("skirt",np.roll(P,nS//2,1),True,.003,.004,mat="Cloth",w="skirt")
def strap(name,a,w_,z0,z1,off,flare,tl,mat="Gear",n=20,m=7,bow=.004):
    zz=np.linspace(z1,z0,n); tt=(1.0-zz)/.40; G=[]
    rr=np.array([np.interp(1.0-z,1.0-Zs,(hull+off+flare*((1.0-Zs)/.4)[:,None]**1.1)[:,int(round(a/(2*pi)*nS))%nS]) for z in zz])
    d=dirs(np.array(a)); sd=np.array([math.cos(a),math.sin(a),0])
    for i,z in enumerate(zz):
        k=i/(n-1); ww=w_*(1-.0*k)
        if tl!="tasset": tip=np.sqrt(np.clip(1-((.12-k)/.12)**2,0,1)) if k<.12 else 1
        else: tip=1
        G.append([np.array([0,yc(z),z])+d*(rr[i]+bow*(1-q*q))+sd*(q*ww/2*(.25+.75*tip if k<.12 else 1)) for q in np.linspace(-1,1,m)])
    return tile(shell(name,np.array(G),False,.0045 if tl!="tasset" else .005,.006,w="skirt"),tl)
for i in range(18): a=2*pi*(i+.5)/18; strap(f"pt_{i}",a,.052,1.0,.790+.010*math.sin(i*2.3),.018,.016,"ptA" if i%2 else "ptB")
for s,nm in((1,"l"),(-1,"r")):
    nT=22; aa=np.radians(np.linspace(48,118,30))*s; kk=np.linspace(0,1,26); 
    for lay,(z0,z1,of) in enumerate(((1.0,.890,.029),(.920,.820,.026))):
        G=[]
        for k in kk:
            row=[]
            for a in aa:
                u=(abs(a)-math.radians(48))/math.radians(70); zlo=z1-.030*(1-(2*u-1)**2)+.014*(2*u-1)**4*0; z=zlo+(z0-zlo)*k; t=(1.0-z)/.40; j=(a/(2*pi)*nS)%nS; j0=int(j); hh=hull[:,j0]*(1-(j-j0))+hull[:,(j0+1)%nS]*(j-j0); rr=np.interp(1.0-z,1.0-Zs,hh)+of+.016*max(t,0)**1.1+.005*(1-(2*u-1)**2); row.append(np.array([0,yc(z),z])+dirs(np.array(a))*rr)
            G.append(row)
        G=np.array(G); lu=np.linalg.norm(np.diff(G,axis=1),axis=2).sum(1).mean(); lv=np.linalg.norm(np.diff(G,axis=0),axis=2).sum(0).mean(); uu=np.linspace(0,1,30); Dd=np.minimum(np.minimum(uu,1-uu)[None]*lu,np.minimum(kk,1-kk)[:,None]*lv); tile(shell(f"tasset_{nm}{lay}",G,False,.005,.010,relief=.0024*(1-ss(.011,.013,Dd)),out=dirs(np.array(math.radians(83)*s)),w="skirt"),"tasset")
# ---------- mantle gathered round the neck ----------
Fu=B.full; na=132; A_=np.linspace(0,2*pi,na,endpoint=False); rows=34; G=np.zeros((rows,na,3)); dn=dirs(A_)
p=np.array([[0,.004,1.548]]*na)+dn*[.064,.070,0]; p[:,2]+=.012*np.cos(A_+pi)*1.0-.014*np.cos(A_)*1.0; 
Lout=np.interp(np.abs(deg((A_+pi)%(2*pi)-pi)),[0,30,60,90,120,150,180],[.215,.200,.165,.135,.140,.165,.180]); Lout=g1(Lout,3,0,True)
def proj(q,h):
    c,n,i,d=Fu.find_nearest(Vector(q)); n=np.array(n); c=np.array(c); return c+n*h,n
for i in range(rows):
    t=i/(rows-1)
    if i:
        st=Lout/(rows-1); 
        for j in range(na):
            d=nz(dn[j]*(1.0)+np.array([0,0,-.62])); q=p[j]+d*st[j]; qq,n=proj(q,.012); p[j]=qq
        p=g1(p,1.0,0,True)
    G[i]=p
Nn=normals(G,True); Nn=Nn*np.sign((Nn*(G-np.array([0,.01,1.40]))).sum(-1,keepdims=True)); T_=np.linspace(0,1,rows)[:,None]
f1=np.abs(np.sin(T_*pi*3.4+.55*np.sin(A_*2+.7)+.35*np.sin(A_*5+T_*3)))**.75; f2=.5+.5*np.sin(A_*11+T_*7+1.4*np.sin(A_*3)); Hh=.013+.021*f1*(1-.30*T_)+.006*f2*T_; Hh*=(.35+.65*ss(0,.12,T_)); Hh+=.014*ss(.35,.8,T_)                      # rides over the armour
G2=G+Nn*Hh[...,None]; G2=g1(g1(G2,.6,0,False),.8,1,True); shell("mantle",np.roll(G2,na//2,1)[::-1],True,.004,.006,mat="Cloth",w=dict(allow=["spine_05","spine_04","clavicle_l","clavicle_r","neck_01"],smooth=10))
for s,nm in((1,"l"),(-1,"r")):
    j=int(round((math.radians(47)*s%(2*pi))/(2*pi)*na))%na; c=G2[27,j]; n=nz(Nn[27,j]+np.array([0,-.8,.1])); disc(f"clasp_{nm}",c+n*.004,n,(0,0,1),.031,lambda r_,a:.007+.006*(1-r_**2)+.0025*(ss(.78,.83,r_)-ss(.97,1,r_)),"emblem",w=dict(fix={"spine_05":.7,"clavicle_"+nm:.3}),nr=16,na=40)
j=na//2; c=G2[31,j]; n=nz(Nn[31,j]+np.array([0,.9,.1])); disc("clasp_b",c+n*.004,n,(0,0,1),.027,lambda r_,a:.006+.005*(1-r_**2)+.0022*(ss(.78,.83,r_)-ss(.97,1,r_)),"emblem",w=dict(fix={"spine_05":1.}),nr=16,na=40)      # a third sun pins mantle to cape between the shoulders
# ---------- cape ----------
nu_,nv_=74,80; U=np.linspace(-1,1,nu_); K=np.linspace(0,1,nv_)[:,None]; half=.240+.135*K**.9; ang=U*1.15; xx=np.sin(ang)/math.sin(1.15)*half; yy=.128+.060*K**.8+.125*K**1.6-(1-np.cos(ang))*(.150-.05*K); zz=1.462-.030*np.abs(U)**2*(1-K)-1.135*K
ph=U*7.2*pi/2+1.5*np.sin(U*3.1+.6)+.7*np.sin(U*7.3+2); pl=np.sin(ph*1.45+.9*np.sin(K*2.6+U*2.2))*.78+.30*np.sin(ph*3.1+2*K+1)*(K**.5); amp=.007+.036*K**.85; yy=yy+amp*np.sign(pl)*np.abs(pl)**.8*(1-.25*np.abs(U)); xx=xx+.5*amp*np.cos(ph*1.55); zz=zz-.022*K*np.sin(U*3.3+.8)-.014*K*(pl*.5+.5)+.030*K*np.abs(U)**3
bk=[b_ for b_ in (bmC,Tor)]                                                                  # never let the back plate or shoulder blades through
need=np.full(xx.shape,-9.)
for ix in np.ndindex(*xx.shape):
    if zz[ix]<.62: continue
    for b_ in bk:
        h=b_.ray_cast(Vector((np.clip(xx[ix],-.235,.235),.6,zz[ix])),Vector((0,-1,0)))
        if h[0] is not None: need[ix]=max(need[ix],h[0].y+.017)
need=g1(g1(need,2,0,False),2.5,1,False); need=np.where(need<-1,-9,need); yy=np.where(need>-1,np.logaddexp(yy*160,need*160)/160,yy)
P=np.stack([xx,yy,zz],-1); shell("cape",P[::-1],False,.0035,.005,out=(0,1,0),mat="Cape",w="cape")

# ---------- shoulder plates ----------
up=np.array([0,0,1.])
def Dedge(G): 
    lu=np.linalg.norm(np.diff(G,axis=1),axis=2).sum(1).mean(); lv=np.linalg.norm(np.diff(G,axis=0),axis=2).sum(0).mean(); n,m=G.shape[:2]; uu,kk=np.linspace(0,1,m),np.linspace(0,1,n); return np.minimum(np.minimum(uu,1-uu)[None]*lu,np.minimum(kk,1-kk)[:,None]*lv)
for s,nm in((1,"l"),(-1,"r")):
    a,b=MJ["upperarm_"+nm],MJ["lowerarm_"+nm]; ax=nz(b-a); ref=nz(up-ax*np.dot(up,ax)+np.array([s*.12,-.10,0])); L=nm=="l"
    LM=[(-.36,.17,.038,104,.5),(.09,.34,.030,99,.3),(.25,.50,.022,92,.1)] if L else [(-.30,.15,.029,98,.5),(.07,.31,.022,90,.25)]
    for k,(t0,t1,of,an,cl) in enumerate(LM):
        f=lambda TH,TT,of=of,an=an,k=k:of+.010*TT**2+.006*(1-TT)*(k>0)+(.016 if L else .008)*np.exp(-(np.degrees(TH)/13)**2)*(.35+.65*TT)-.010*(np.abs(np.degrees(TH))/an)**4
        G=limb(B.full,a,b,t0,t1,20,48,ref,(-an,an),.0,(4,5),f,False)
        if k==0: c0=a+np.array([-s*.02,0,-.02]); G=c0+(G-c0)*1.0
        tile(shell(f"pauldron_{nm}{k}",G,False,.0045,.010,relief=.0026*(1-ss(.0125,.0145,Dedge(G))),out=ref+ax*.3,w=dict(fix={"clavicle_"+nm:cl,"upperarm_"+nm:1-cl})),"pauldron" if k==0 else "lame")
# ---------- boots and greaves ----------
for s,nm in((1,"l"),(-1,"r")):
    kn,an_,bl=MJ["calf_"+nm],MJ["foot_"+nm],MJ["ball_"+nm]; Leg=B.part(lambda P,w:P[:,0]*s>.0); fwd=nz((bl-an_)*[1,1,0]); 
    fo=lambda TH,TT:.010+.010*ss(.80,1,1-TT)+.0036*np.sin(TT*40+1.3*np.sin(TH*2))*ss(.50,.80,TT)*(1-ss(.93,1,TT))+.006*ss(.90,1,TT)
    G=limb(Leg,kn,an_,.17,.955,44,48,fwd,None,.003,(2,2),fo); tile(shell(f"boot_{nm}",G[::-1],True,.004,.010,mat="Gear",out=None,w="leg"),"boot")
    # foot: sections from heel to toe
    Q=B.P[(B.P[:,0]*s>0)&(B.P[:,2]<.125)]+[0,0,.014]; sd=np.cross(fwd,up); xs=(Q-an_)@fwd; ys=(Q-an_)@sd; zs=Q[:,2]; x0,x1=xs.min()-.010,xs.max()+.014; n=46; m=36; al=np.linspace(0,2*pi,m,endpoint=False); q=(1-np.cos(np.linspace(0,pi,n)))/2; X=x0+(x1-x0)*q; R=np.zeros((n,m)); CY=np.zeros(n)
    hw=np.zeros(n); lowp=zs<.075
    for i,x in enumerate(X): xc=np.clip(x,x0+.026,x1-.040); b=(np.abs(xs-xc)<.012)&lowp; lo_,hi_=np.percentile(ys[b],(1,99)); CY[i]=(lo_+hi_)/2; hw[i]=(hi_-lo_)/2
    CY=g1(CY,4,0,False); hw=g1(hw,4,0,False)+.0085; ZT=g1(np.interp(X,[-.08,-.045,-.01,.035,.065,.10,.14,.18,.215],[.104,.120,.126,.118,.101,.083,.068,.057,.050]),2.5,0,False); G=np.zeros((n,m,3)); cs,sn=np.cos(al),np.sin(al)
    for i,x in enumerate(X):
        ch=math.sqrt(max(0,1-max(0,(x0+.034-x)/.034)**2)); ct=math.sqrt(max(0,1-max(0,(x-(x1-.055))/.055)**2)); z0=.030; top=z0+(ZT[i]-z0)*(ch**.35)*(ct**.7); y=hw[i]*np.sign(cs)*np.abs(cs)**.78*(ch**.9)*(ct**.95); up_=sn>0
        z=np.where(up_,z0+(top-z0)*np.abs(sn)**.85,z0-.019*np.abs(sn)**.45); y=np.where(up_,y*(1-.26*np.clip((z-z0)/.09,0,1)),y); G[i]=an_*[1,1,0]+fwd*x+sd*(CY[i]+y)[:,None]+up*z[:,None]
    G=G[1:-1]; tile(shell(f"foot_{nm}",G,True,0,.0,out=None,w="foot"),"foot")
    for e in (0,-1):                                                                 # close heel and toe
        c=G[e].mean(0); V=np.concatenate([[c],G[e]]); tile(add(f"footcap_{nm}{e}",V,[(0,1+j,1+(j+1)%m) if e else (0,1+(j+1)%m,1+j) for j in range(m)],[(.5,.5)]*(m+1),(.02,.02),"Gear","foot"),"foot")
    # sole: welt all round the outline
    ol=[]; 
    for i in range(1,n-1): yy=(G[i-1]-an_)@sd; ol.append((X[i],yy.max(),yy.min()))
    ol=np.array(ol); lft=[an_*[1,1,0]+fwd*x+sd*c for x,c,_ in ol]; rgt=[an_*[1,1,0]+fwd*x+sd*c for x,_,c in ol]; tipf=an_*[1,1,0]+fwd*(x1-.001)+sd*ol[-1][1:].mean(); tipb=an_*[1,1,0]+fwd*(x0+.001)+sd*ol[0][1:].mean(); loop=np.array(lft+[tipf]+rgt[::-1]+[tipb]); loop=g1(loop,2.2,0,True); cc=loop.mean(0); on=nz(np.cross(np.roll(loop,-1,0)-np.roll(loop,1,0),up)); on*=np.sign((on*(loop-cc)).sum(1)).mean()
    heel=1-ss(-.045,-.030,(loop-an_)@fwd); rows=[(.0215,-.0010),(.0212,.0024),(.0170,.0036),(.0105,.0030),(.003,.0036),(.0,.0022),(.0,-.020)]; G2=np.array([loop+on*o_+up*z for z,o_ in reversed(rows)]); 
    arch=np.exp(-(((loop-an_)@fwd-.015)/.030)**2); G2[:4,:,2]+=.0*arch; tile(shell(f"sole_{nm}",G2,True,0,0,w="foot"),"sole")
    bt=G2[0]; c=bt.mean(0); tile(add(f"soleb_{nm}",np.concatenate([[c],bt]),[(0,1+(j+1)%len(bt),1+j) for j in range(len(bt))],[(.5,.5)]*(len(bt)+1),(.05,.05),"Gear","foot"),"sole")
    # greave with a sharp shin line, knee cop above it
    g_=lambda TH,TT:.021+.013*np.exp(-(np.degrees(TH)/11)**2)+.010*ss(.75,1,1-TT)-.007*(np.abs(np.degrees(TH))/84)**3+.007*ss(.86,1,TT)
    G=limb(Leg,kn,an_,.115,.84,40,42,fwd,(-84,84),.002,(3,4),g_); u=np.linspace(-1,1,42); ax=nz(an_-kn); G=G-ax*(.030*np.cos(u*pi/2)**2)[None,:,None]*np.linspace(1,0,40)[:,None,None]**4+ax*(.020*np.cos(u*pi/2)**2)[None,:,None]*np.linspace(0,1,40)[:,None,None]**4
    tile(shell(f"greave_{nm}",G[::-1],False,.0045,.012,relief=.0026*(1-ss(.0125,.0145,Dedge(G)))[::-1],out=fwd,w=dict(fix={"calf_"+nm:1})),"greave")
    th_=MJ["thigh_"+nm]; k_=lambda TH,TT:.026+.020*np.exp(-(np.degrees(TH)/30)**2)*np.sin(TT*pi)**.7-.008*(np.abs(np.degrees(TH))/74)**3
    kt=kn+ax*-.066; kb=kn+ax*.062; G=limb(Leg,kt,kb,0,1,24,34,fwd,(-74,74),.002,(4,4),k_); G=G+nz(kn-kt)[None,None]*(.016*np.cos(np.linspace(-1,1,34)*pi/2))[None,:,None]*(np.linspace(-1,1,24)**3)[:,None,None]
    tile(shell(f"knee_{nm}",G[::-1],False,.0045,.010,relief=.0024*(1-ss(.0105,.0125,Dedge(G)))[::-1],out=fwd,w=dict(fix={"calf_"+nm:.55,"thigh_"+nm:.45})),"knee")
    for q_,t in enumerate((.30,.62)): G=limb(Leg,kn,an_,t-.026,t+.026,6,48,fwd,None,.002,(1,2),.0165); G=limb(Leg,kn,an_,t-.026,t+.026,6,48,fwd,(95,265),.002,(1,2),.0170); tile(shell(f"bstrap_{nm}{q_}",G[::-1],False,.004,.006,out=-fwd,w=dict(fix={"calf_"+nm:1})),"strap")
# ---------- arms ----------
def handframe(nm): 
    h=MJ["hand_"+nm]; x=nz(MJ["middle_01_"+nm]-h); y=MJ["pinky_01_"+nm]-MJ["index_01_"+nm]; y=nz(y-x*np.dot(x,y)); z=np.cross(x,y)*(1 if nm=="l" else -1); return h,x,y,z                                       # z = back of the hand
for nm in "lr":
    h,x,y,z=handframe(nm); e=MJ["lowerarm_"+nm]; Arm=B.part(lambda P,w:w("lowerarm_"+nm,"hand_"+nm,"upperarm_"+nm,"metacarpal_"+nm)>.5); print("back of hand",nm,z)
    if nm=="l":
        G=limb(Arm,e,h,.16,.93,34,48,z,None,.002,(2,2),lambda TH,TT:.0075+.006*(1-ss(0,.10,TT))+.004*ss(.9,1,TT)); tile(shell("bracer",G,True,.004,.010,w=dict(fix={"lowerarm_l":1},twist="l")),"bracer")
        G=limb(Arm,e,h,.20,.86,26,30,z,(-62,62),.002,(3,4),lambda TH,TT:.016+.004*np.exp(-(np.degrees(TH)/12)**2)); tile(shell("bracerplate",G,False,.004,.008,relief=.0022*(1-ss(.0085,.0105,Dedge(G))),out=z,w=dict(fix={"lowerarm_l":1},twist="l")),"vamplate")
    else:
        G=limb(Arm,e,h,.10,.96,40,52,z,None,.002,(2,2),lambda TH,TT:.0085+.016*(1-ss(0,.16,TT))*(.55+.45*np.cos(TH))+.005*ss(.90,1,TT)); tile(shell("gauntlet",G,True,.004,.010,w=dict(fix={"lowerarm_r":1},twist="r")),"gauntlet")
        for k,(t0,t1,of,an) in enumerate(((-.02,.40,.030,66),(.30,.68,.023,60),(.58,.98,.016,58))):
            G=limb(Arm,e,h,t0,t1,24,34,z,(-an,an),.002,(3,4),lambda TH,TT,of=of,k=k:of+.010*np.exp(-(np.degrees(TH)/10)**2)*(1-.5*TT)+(.010*(1-TT)**3 if k==0 else -.006*(1-TT)**2)); u=np.linspace(-1,1,34); ax=nz(h-e); G=G-ax*(.040*np.exp(-(u/.35)**2))[None,:,None]*np.linspace(1,0,24)[:,None,None]**3
            tile(shell(f"gplate{k}",G,False,.004,.008,relief=.0024*(1-ss(.0085,.0105,Dedge(G))),out=z,w=dict(fix={"lowerarm_r":1},twist="r")),"vamplate")
        # plate on the back of the hand
        HB=B.part(lambda P,w:(P[:,0]<-.3)); L_=np.linalg.norm(MJ["middle_01_r"]-h); G=[]
        for t in np.linspace(.10,1.02,22):
            row=[]; c=h+x*(L_*t); wd=.030+.012*t-.010*ss(.85,1.02,t)*0
            for q in np.linspace(-1,1,24): p=c+y*(q*wd-.002)+x*(-.010*q*q*ss(.6,1,t)); hh=HB.ray_cast(Vector(p+z*.10),Vector(-z),.2); row.append(p+z*((.10-hh[3]) if hh[0] else np.nan))
            G.append(row)
        G=np.array(G); hz=np.einsum('ijk,k->ij',G-h,z); hz=fill(hz.copy(),False); hz=np.maximum(g1(g1(hz,2,0,False),2,1,False),hz)+.0060+.004*np.exp(-(np.linspace(-1,1,24)/.25)**2)[None]; base=np.array([[h+x*(L_*t)+y*(q*(.030+.012*t)-.002)+x*(-.010*q*q*ss(.6,1,t)) for q in np.linspace(-1,1,24)] for t in np.linspace(.10,1.02,22)]); G=base+z*hz[...,None]
        tile(shell("handplate",G,False,.0030,.005,relief=.0016*(1-ss(.0055,.007,Dedge(G))),out=z,w=dict(fix={"hand_r":1})),"handplate"); c=G[9,12]; disc("gem",c+z*.001,z,x,.0145,lambda r_,a:.003+.0055*math.sqrt(max(0,1-(r_/.72)**2)) if r_<.72 else .003+.0025*math.sin((r_-.72)/.28*pi),"gem",w=dict(fix={"hand_r":1}),nr=12,na=32)
        # articulated finger plates
        for f in ("index","middle","ring","pinky","thumb"):
            Fg=B.part(lambda P,w,f=f:w(f+"_0",f+"_metacarpal")>.55); js=[MJ[f"{f}_0{i}_r"] for i in(1,2,3)]; js.append(js[2]+nz(js[2]-js[1])*np.linalg.norm(js[2]-js[1])*1.02)
            bz=z if f!="thumb" else nz(z*.55-y*.8)
            for i in range(3):
                if f=="thumb" and i==0: continue
                a,b=js[i],js[i+1]; t1=.93 if i<2 else 1.06; rf=bz
                try: G=limb(Fg,a,b,-.10 if i else .02,t1,14,18,rf,(-84,84),.0008,(1.5,2),lambda TH,TT,i=i:.0024+.0014*np.exp(-(np.degrees(TH)/16)**2)+.0016*(1-TT)**2,False,None,.017)
                except Exception as ex_: print("finger",f,i,ex_); continue
                if i==2: k=np.linspace(0,1,14)[:,None,None]; mid=G[:,9:10]; G=mid+(G-mid)*(1-.55*ss(.55,1,k))                                                # tips close to a point
                tile(shell(f"plate_{f}{i}",G,False,.0016,.003,relief=.0009*(1-ss(.0022,.0030,Dedge(G))),out=rf,w=dict(fix={f"{f}_0{i+1}_r":1})),"fingerplate")
bpy.ops.wm.save_as_mainfile(filepath=H+"gear1.blend"); print("pieces",len(PIECES),sum(len(o.data.polygons) for o in PIECES)*2)
GOLD=("emblem","fingerplate","handplate","gem"); COL=dict(Leather=(.16,.09,.05,1),Gear=(.13,.12,.14,1),Cloth=(.45,.04,.05,1),Cape=(.45,.04,.05,1))
T={}
for o in PIECES:
    k=o.get("tile") or o.name; o["tile"]=k; w,h=o["size"]; q=T.setdefault(k,[0,0,o["mat"]]); q[0]=max(q[0],w); q[1]=max(q[1],h)
json.dump(T,open(H+"tiles.json","w"))
for o in PIECES:
    m=bpy.data.materials.get("p_"+o["mat"]) or bpy.data.materials.new("p_"+o["mat"]); m.diffuse_color=COL[o["mat"]]
    if o.get("tile") in GOLD: m=bpy.data.materials.get("p_gold") or bpy.data.materials.new("p_gold"); m.diffuse_color=(.8,.5,.1,1)
    o.data.materials.append(m)
bpy.ops.wm.save_as_mainfile(filepath=H+"gear1.blend")
