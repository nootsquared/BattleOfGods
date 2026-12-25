"""Where the living air goes: out/air.npz (swarms) and out/air.json (single pieces). Then python pack.py."""
import numpy as np, json, os
F=np.load(r"C:\BattleOfGods\Art\map\fields.npz"); fl,top,edge,zone,cov,roof=[F[k] for k in("floor","top","edge","zone","cover","roof")]; pit=F["pit"]; C,R=float(F["C"]),float(F["R"]); nm=[str(n) for n in F["names"]]; n=fl.shape[0]; r=np.random.default_rng(21); O={}
Y,X=np.mgrid[0:n,0:n]*C-R
def at(x,y,a): return a[np.clip(np.round((np.asarray(y)+R)/C).astype(int),0,n-1),np.clip(np.round((np.asarray(x)+R)/C).astype(int),0,n-1)]
def ground(x,y): h=at(x,y,fl); return np.where(np.isnan(h),at(x,y,top),h)
def pick(m,k,gap=0):
    j,i=np.nonzero(m); q=r.permutation(len(j)); out=[]
    if not gap: q=q[:k] if len(q)>=k else r.integers(0,len(j),k); return X[j[q],i[q]]+r.uniform(-.12,.12,k),Y[j[q],i[q]]+r.uniform(-.12,.12,k)
    for a in q:
        p=(X[j[a],i[a]],Y[j[a],i[a]])
        if all((p[0]-b[0])**2+(p[1]-b[1])**2>gap*gap for b in out): out.append(p)
        if len(out)==k: break
    o=np.array(out); return o[:,0],o[:,1]
Z=lambda *a: np.isin(zone,[nm.index(k) for k in a])&~np.isnan(fl); near=lambda *a,d=6: (__import__("scipy.ndimage",fromlist=["x"]).distance_transform_edt(~Z(*a))*C<d)
def put(name,x,y,dz=0,s=1.,far=0,yaw=None,zz=None):
    k=len(x); z=ground(x,y)+dz if zz is None else np.broadcast_to(zz,k); a=np.stack([x,y,z,r.uniform(0,360,k) if yaw is None else np.broadcast_to(yaw,k),np.broadcast_to(s,k)],1).astype('f4'); O[name]=np.concatenate([O[name],a]) if name in O else a; O["far_"+name]=far; O["shadow_"+name]=False
free=np.isfinite(fl)&(cov==0); from scipy.ndimage import distance_transform_edt as dt, gaussian_filter
hist=lambda m:X[m].size
# each area its own small life. blossom: Orchard only
tr=[(-60,-60),(-52,-66),(-45,-57),(-39,-66),(-58,-51)]
for tx,ty in tr: k=160; a=r.uniform(0,6.283,k); d=4.6*np.sqrt(r.uniform(.03,1,k)); put("SM_AirPetal",tx+np.cos(a)*d,ty+np.sin(a)*d,0,r.uniform(.8,1.25,k),70)
put("SM_AirPetal",*pick(Z("Orchard"),190),0,1.,60)
put("SM_AirDot",*pick(near("Meadow",d=3),520),r.uniform(.3,4.2,520),1.,50); put("SM_AirButterfly",*pick(Z("Meadow")&free,20,5),0,1.8,65)          # gold pollen, gold butterflies: Meadow
put("SM_AirLeaf",*pick(Z("Trellis"),110),0,r.uniform(.8,1.2,110),55); put("SM_AirBee",*pick(Z("Trellis"),26),1.3,r.uniform(.8,1.2,26),35)
put("SM_AirBee",*pick(Z("Marrow"),44),1.5,r.uniform(.8,1.2,44),35)
put("SM_AirSeed",*pick(near("Hip",d=3),120),r.uniform(.5,3.8,120),1.,45)                                                                         # thistledown: Hip
put("SM_AirRust",*pick(Z("Wrist"),90),0,r.uniform(.8,1.2,90),50); put("SM_AirLaurel",*pick(near("Temple",d=3.5),70),0,r.uniform(.8,1.2,70),50)
put("SM_AirFeather",*pick(near("Cuff",d=2.5),44),0,r.uniform(.7,1.2,44),45)
put("SM_AirSpore",*pick(Z("Burrow"),260),.05,1.,40); put("SM_AirAsh",*pick(Z("Ribs"),420),.0,1.,45); put("SM_AirRuby",*pick(Z("Vein"),120),r.uniform(.4,2.4,120),1.,45); put("SM_AirFirefly",*pick(near("Vein out",d=2),30),r.uniform(.4,2.2,30),1.,50)
put("SM_AirDrip",*pick(Z("Cleft"),34),.01,1.,30); put("SM_AirDust",*pick(Z("Jaw","Lych","Collar"),180),r.uniform(.3,2.8,180),1.,28)
k=70; a=r.uniform(0,6.283,k); d=1.6*np.sqrt(r.random(k)); put("SM_AirEmber",0+np.cos(a)*d,86+np.sin(a)*d,0,1.,0,zz=float(at(0,86,top))+10.5)       # sparks off the fire on the cairn
fx_=r.uniform(-92.5,-87,15); fy_=r.uniform(-30,46,15); put("SM_AirWind",fx_,fy_,r.uniform(.8,3.6,15),1.,0,yaw=r.uniform(-104,-76,15))                      # the wind you can see: Fingertips
put("SM_AirButterflyLee",*pick(Z("Lee")&free&((X<-14)|(X>14)),24,5),0,1.8,65); put("SM_AirMothTiny",*pick(Z("Knuckles")&free,18,3),0,1.,45); put("SM_AirMoth",-7+r.uniform(-3.5,3.5,16),42.7+r.uniform(-3.5,3.5,16),r.uniform(.6,2.4,16),1.25,50); put("SM_AirMoth",*pick(Z("Nape")&free,14,4),.6,1.25,50)
put("SM_AirDragonfly",np.array([-13,-9.,-6.5,6,10,15,17.5,-14,12.5]),np.array([-16.,-19.5,-15,-16.5,-19,-15,-19.5,-14.4,-12.6]),0,1.8,45)
kx=np.array([-12.,-9.5,-7.5,7.,9.5,12,15.5,16.8,24,31,38,45,50.5,-10.5,13.5]); ky=np.array([-16.2,-18.2,-16.,-17.6,-16.4,-18.3,-16.6,-18.2,-17.4,-16.8,-17.9,-16.9,-17.6,-17.2,-17.]); put("SM_AirKoi",kx,ky,0,r.uniform(.42,.68,15),40,yaw=r.choice([0,180],15)+r.uniform(-7,7,15),zz=-1.985)
# birds: on the lips of the hollows, where nobody walks
lip=lambda *z: near(*z,d=2.2)&~np.isfinite(fl)&(edge>.5)&(edge<1.6)&~pit
def perch(name,z,k,s,gap,m=True): x,y=pick(lip(*z)&m,k,gap); put(name,x,y,0,r.uniform(.9,1.1,len(x))*s,170,zz=at(x,y,top)-.02)
perch("SM_AirDove",("Palm",),16,1.25,2.2); perch("SM_AirCrow",("Lych",),13,1.2,1.8); put("SM_AirCrow",np.array([39.2,42.6,41.]),np.array([-28.6,-28.2,-29.4]),0,1.2,170,zz=float(at(41,-29.5,top))+.0)
perch("SM_AirGull",("Landing",),9,1.2,3.); perch("SM_AirFinch",("Orchard",),12,1.3,3.); 
put("SM_AirEagle",np.array([-27.,-30.]),np.array([25.,22.]),0,1.25,0,zz=np.array([25.,30.]))
# mist: banks of it low over the water, along Lee, round the giant's flanks
sx=np.concatenate([np.linspace(-14.5,-5,5),np.linspace(5,17.5,6)]); put("SM_AirPuff",sx,r.uniform(-20.6,-14,11),0,r.uniform(.75,1.1,11),0,zz=-1.8)
sx=np.linspace(21,54,13); put("SM_AirMistVein",sx,-17.2+r.uniform(-2.8,2.8,13),0,r.uniform(.8,1.15,13),0,zz=-1.8)
q=near("Lee","Back steps",d=1.5)&(Y>52)&~Z("Lee"); put("SM_AirPuff",*pick(q|(Z("Lee")&(dt(np.isfinite(fl))*C<2.5)),12,7),-.1,r.uniform(.8,1.25,12),0)
g=F["giant"]; from scipy.ndimage import distance_transform_edt as dt; rim=(dt(~g)*C<2.5)&~g&free; put("SM_AirPuff",*pick(rim,16,8),-.1,r.uniform(.8,1.3,16),0); put("SM_AirPuff",*pick(pit,7,5),-.1,1.1,0)
# the breath
k=46; put("SM_AirBreath",np.full(k,-1.),np.full(k,10.5),0,r.uniform(.85,1.15,k),0,zz=.0)
# shafts of light: between the ribs, through the bite of the Jaw, at both mouths of the Vein
for x,y,s in ((56.5,20,1.),(58.2,13,.8),(68.5,22,1.1),(67,11,.85),(80.6,15,1.),(81.5,27,.8),(72,29,.7),(-1.5,20,.7),(9,24,.8)): put("SM_AirShaft",np.array([x]),np.array([y]),0,s,0)
np.savez(r"C:\BattleOfGods\Art\map\out\air.npz",**O)
J=[dict(mesh=m,at=[0,0,0],yaw=0,scale=1,shadow=s,far=0) for m,s in (("SM_StreamStones",True),("SM_FallVein",False),("SM_FallLip",True),("SM_Drain",True),("SM_Field",False),("SM_VeinLight",False),("SM_AirTint",False),("SM_WaterStream",False),("SM_WaterVein",False))]+[dict(mesh="SM_AirHeron",at=[-15.1,-14.3,-2.0],yaw=-50,scale=1.,shadow=False,far=0)]
json.dump(J,open(r"C:\BattleOfGods\Art\map\out\air.json","w")); 
# ---- what is not a mesh: lights. Their own colour is mostly lost in the drawn look, SM_AirTint carries it; they make the lit pools
L=[]
def lt(x,y,h,c,cd,rad=8.): L.append(dict(at=[float(x),float(y),round(float(ground(x,y))+h,2)],color=list(c),candela=cd,radius_m=rad))
for x in (-50,-43,-31,-22): lt(x,-35.4,2.2,(.45,.75,1.),12)
for i,y in enumerate((-58,-53,-48.5,-44.5)): lt(11+(i%2)*1.2,y,3.3,(1.,.42,.22),16,7.)
for y in (-59,-52,-46): lt(-8.6,y,3.6,(.70,.80,1.),9)
for x,y in ((96,-24),(96,-13),(96.4,-1),(97,10),(97,22),(94.5,33)): lt(x,y,2.4,(1.,.68,.24),13)
for x in (22,30,38,46,54): lt(x,-17.2,1.5,(1.,.22,.16),11)
lt(53,-9,2.2,(.8,.95,.8),7); lt(82,-23.5,2.2,(1.,.78,.38),16); lt(79.5,-20,2.4,(1.,.78,.38),9)
for x,y in ((52,18),(62,12),(80,22),(86,10)): lt(x,y,3.0,(.60,.42,1.),8,8.9)
L.append(dict(at=[68.,31.5,5.6],color=[1.,.20,.16],candela=34,radius_m=8.9))
for x,y in ((-1,13),(0,22),(11,23)): lt(x,y,3.0,(1.,.62,.48),9)
lt(36,-34.8,3.2,(.75,.85,.80),8); lt(46,-34.8,3.2,(.75,.85,.80),8); L.append(dict(at=[0.,83.5,float(at(0,84,top))+4.],color=[1.,.55,.2],candela=30,radius_m=8.9))
json.dump(dict(lights=L,fog={},post=dict(note="nothing needed: SM_AirTint colours the hollows, and fog would break the drawn light (PP_Ink reads brightness as sun)")),open(r"C:\BattleOfGods\Art\map\out\air_lights.json","w"),indent=0); print("lights",len(L))
# ---- the colour of the air, area by area: 1 is untouched
import cv2
T=dict(Landing=(1.06,1.03,.94),Meadow=(1.09,1.04,.84),Orchard=(1.05,1.0,.97),Wrist=(1.03,.97,.94),Cuff=(.98,1.01,1.05),Palm=(1.08,1.0,.90),Fingertips=(.95,1.01,1.08),Elbow=(.88,1.05,.99),Steps=(.88,.97,1.13),Forearm=(1.06,.97,.91),Eye=(1.06,1.04,.97),Temple=(.92,1.06,.96),Cleft=(.80,.89,1.04),Narrow=(1.34,.86,.64),Basin=(1.,1.03,.97),Burrow=(.66,.92,1.28),Jaw=(1.14,.90,.84),Nape=(.88,1.03,1.05),Shoulder=(1.14,1.0,.80),Collar=(.90,1.05,1.05),Trellis=(1.09,.95,.90),Hip=(1.01,.97,.93),Shrine=(1.14,1.03,.80),Lych=(.86,.93,.92),Ribs=(.96,.86,1.16),Marrow=(1.40,1.0,.52),Spine=(1.02,1.02,1.05),Blade=(.92,1.03,1.06),Vein=(1.30,.76,.72),Lee=(1.,1.04,.96),Cairn=(.96,1.,1.07),Knuckles=(1.08,.98,.92)); T["Back steps"]=(1.08,1.05,.84); T["Vein out"]=(1.05,1.0,.93)
_,ix=dt(zone<0,return_indices=True); q=zone[ix[0],ix[1]]; M=np.ones((n,n,3))
for i,k in enumerate(nm): M[q==i]=T.get(k,(1,1,1))
far=np.clip(edge/7-.4,0,1)[...,None]; M=M*(1-far)+far; M=np.stack([gaussian_filter(M[...,c],5) for c in range(3)],-1); im=np.clip(M/1.6*255+.5,0,255).astype('u1')[::-1,:,::-1]; cv2.imwrite(r"C:\BattleOfGods\Art\map\tex\T_AirTint.png",cv2.resize(im,(448,448),interpolation=cv2.INTER_AREA))
print({k:len(v) for k,v in O.items() if np.ndim(v)==2})
