"""The shield: dark star-steel bowl, gold sun, marble ring with gold-filled cracks. Modelled as one carved height field plus rim. Faces -Y, centre at origin."""
import sys; sys.path.insert(0,r"C:\BattleOfGods\Art\scripts")
from hero_kit import *
bpy.ops.wm.read_factory_settings(use_empty=True); R0=.43; pi=math.pi
def prof(r,a):
    """r in 0..1, returns (height m, zone) zones: 0 steel 1 gold 2 marble 3 gem"""
    bowl=.085*(1-r**2.2); h=0; z=0
    ray=lambda n,ph:abs(((a*n/(2*pi)+ph)%1)-.5)*2                                    # 0 at a ray's spine, 1 between
    if r>.925: t=(r-.925)/.075; h=.012*math.sin(min(1,max(0,t))*pi)**.6; z=1
    elif r>.90: h=-.002; z=0
    elif r>.70:
        h=.0015; z=0
    elif r>.665: h=.005*math.sin((r-.665)/.035*pi)**.7; z=1
    elif r>.445: h=.002; z=2
    elif r>.41: h=.006*math.sin((r-.41)/.035*pi)**.7; z=1
    if r<=.90 and r>.16:                                                                 # sixteen rays, long and short, cut like blades
        for n,ph,r1,r0,w0,ht in((8,.5,.665,.18,.33,.011),(8,0,.89,.18,.40,.016)):
            q=ray(n,ph); q=1-q; wid=(1-(r-r0)/(r1-r0))*min(1,w0/r) if r<r1 else 0
            if q<wid and wid>0: hh=ht*(1-q/wid)*(1-.62*(r-r0)/(r1-r0))+.0012; 
            else: continue
            if hh>h: h=hh; z=1
    if r<=.20: h=max(h,.018*math.sqrt(max(0,1-(r/.20)**2))**.8+.004) if r>.115 else .022+.012*math.sqrt(max(0,1-(r/.115)**2)); z=1 if r>.115 else 3
    return bowl+h,z
nr,na=140,512; V=[(0,-prof(0,0)[0],0)];UV=[(.5,.5)];F=[]
rr=np.linspace(0,1,nr+1)[1:]
for r in rr:
    for j in range(na):
        a=2*pi*j/na; h,_=prof(r,a); V.append((R0*r*math.sin(a),-h,R0*r*math.cos(a))); UV.append((.5+.5*r*math.sin(a),.5+.5*r*math.cos(a)))
F=[(0,1+(j+1)%na,1+j) for j in range(na)]
for i in range(nr-1):
    for j in range(na): F.append((1+i*na+j,1+i*na+(j+1)%na,1+(i+1)*na+(j+1)%na,1+(i+1)*na+j))
# rolled rim and the back
k=1+(nr-1)*na
def ringb(r,y,uvr): 
    b=len(V)
    for j in range(na): a=2*pi*j/na; V.append((R0*r*math.sin(a),y,R0*r*math.cos(a))); UV.append((.5+.5*uvr*math.sin(a),.5+.5*uvr*math.cos(a)))
    return b
prev=k
for r,y,u in((1.012,.004,.985),(1.008,.012,.97),(.99,.014,.95),(.93,.006,.94)): b=ringb(r,y,u); F+=[(prev+j,prev+(j+1)%na,b+(j+1)%na,b+j) for j in range(na)]; prev=b
front=add("SM_Shield",V,F,UV,(2*R0,2*R0),"Shield")
VB=[];UB=[];FB=[]
for i,r in enumerate(np.linspace(.93,0,26)):
    for j in range(na//4): a=2*pi*j/(na//4); VB.append((R0*r*math.sin(a),.006-.085*(1-r**2.2),R0*r*math.cos(a))); UB.append((.5+.5*r*math.sin(a),.5+.5*r*math.cos(a)))
m=na//4
for i in range(25):
    for j in range(m): FB.append((i*m+j,i*m+(j+1)%m,(i+1)*m+(j+1)%m,(i+1)*m+j))
back=add("shield_back",VB,FB,UB,(2*R0,2*R0),"ShieldBack")
# arm loop and hand grip on the back
def band(x0,w,hgt,ln):
    G=[]
    for t in np.linspace(0,1,24): y=-.045+hgt*math.sin(t*pi)**.75; z=(t-.5)*ln; G.append([(x0+q*w/2,y,z) for q in np.linspace(-1,1,6)])
    return np.array(G)
shell("shield_loop",band(.075,.055,.145,.17),False,.005,.006,out=(0,1,0),mat="ShieldBack"); shell("shield_grip",tubepath([(-.155,-.05+.092*math.sin(t*pi)**.5,(t-.5)*.16) for t in np.linspace(0,1,24)],.0115,12).copy(),True,0,mat="ShieldBack")
G=dict(Shield=(.13,.12,.14,1),ShieldBack=(.2,.11,.06,1))
for o in PIECES: mm=bpy.data.materials.get(o["mat"]) or bpy.data.materials.new(o["mat"]); mm.diffuse_color=G[o["mat"]]; o.data.materials.append(mm)
bpy.ops.wm.save_as_mainfile(filepath=H+"shield.blend"); print("shield tris",sum(len(p.vertices)-2 for o in PIECES for p in o.data.polygons))
