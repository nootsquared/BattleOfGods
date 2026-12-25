"""where the landmarks stand: out/lma.json. Then python pack.py"""
import numpy as np, json, math, os
Z=np.load(r"C:\BattleOfGods\Art\map\fields.npz"); FL,TP,PT=Z["floor"],Z["top"],Z["pit"]; r=np.random.default_rng(4); J=[]
def ij(x,y): return min(895,max(0,int(round((y+112)/.25)))),min(895,max(0,int(round((x+112)/.25))))
def fl(x,y): return float(FL[ij(x,y)])
def gz(x,y): f=fl(x,y); return f if f==f else float(TP[ij(x,y)])
def low(x,y,R): return min(gz(x+R*math.cos(a),y+R*math.sin(a)) for a in np.linspace(0,6.28,12))
def put(m,x,y,z,yaw=0,s=1.,far=0,shadow=True,tilt=None):
    q=dict(mesh="SM_Lm_"+m,at=[round(float(v),3) for v in(x,y,z)],yaw=round(float(yaw),2),scale=s if isinstance(s,list) else round(float(s),3),shadow=shadow,far=far)
    if tilt: q["tilt"]=[round(float(v),2) for v in tilt]
    J.append(q)
for m in("Ship","ShipSail","WheelStand","Pipes","Poles","Ribbons"): put(m,0,0,0)
for m in("WheelWater","PipeWater"): put(m,0,0,0,shadow=False)
put("Wheel",-17.05,-17.,4.3)   # the turning is in the material: axle along x, pivot written into MI_Lm_Wheel*
put("Hound",-31.2,45.4,7.75,0)
put("Raven",40.75,-31.9,11.85,180)   # on the ridge of the gate-house, looking down into Basin
put("Stag",82,-30.9,low(82,-30.9,1.2)+.25,153)
put("Harp",53.6,62.2,gz(54,63)-.35,-38)
put("TentA",30.6,76.4,7.85,0); put("TentARig",30.6,76.4,7.85,0); put("TentB",22.6,74.6,7.0,12); put("TentBRig",22.6,74.6,7.0,12); put("TentC",39.6,75.2,7.45,-62); put("TentCRig",39.6,75.2,7.45,-62)
put("Press",70.6,-73.8,low(70.6,-73.8,1.6)+.25,38)
# Landing: what the sea left, close under the palisade
for m,x,y,a,s in(("BoardsA",-12.6,-90.4,20,1),("OarsA",10.8,-90.6,-8,1),("BoardsA",13.2,-83.5,82,.9),("OarsA",-13.6,-82.6,95,1),("Coil",-8.8,-91.0,0,1),("Coil",12.6,-87.6,140,.9),("Drift",13.0,-79.9,70,.9),("Drift",-12.8,-86.6,110,1)): put(m,x,y,gz(x,y)-.02,a,s,70)
# Cleft: six bells under the beams at the walls, the seventh and biggest in its own frame by the south mouth
def side(x0a,x1a,y): return x0a+(x1a-x0a)*(y+62)/19
for i in range(6):
    y=-60.4+3*i; w=i%2; c=(side(-13,-12,y)+side(-5,-4,y))/2; x=c-1.42 if w==0 else c+1.42; f=fl(c,y); q=[.72,.60,.74,.52,.70,.66][i]; z=f+4.44; put("BellA" if i%3 else "BellB",x,y,z,90+r.uniform(-6,6),q); put("BellRope",x,y,z,180 if w==0 else 0,1.)
bx,by=-15.6,-59.2; bz=low(bx,by,1.1); put("BellFrame",bx,by,bz+.1,-12); put("BellB",bx,by,bz+.1+3.55,-12,1.75); put("BellRopeB",bx+.62,by-.30,bz+2.75,0,1.)
# Narrow: lines of lanterns down both walls, a bunch at each mouth
put("LanternLines",0,0,0)
def nline(w,y): a,b=((8,9),(14,15))[w]; x=side(a,b,y)+(.62 if w==0 else -.62); t=((y+61.6)/3)%1; return x,gz(x,y)+4.34-.34*4*t*(1-t)
def lan(k,x,y,z,s): a=r.uniform(0,360); put("Lantern"+k,x,y,z,a,s,0,False); put("LanternRim"+k,x,y,z,a,s,0)
for w in(0,1):
    for i in range(6):
        for j,t in enumerate((.20,.52,.82)): y=-61.6+3*(i+t+r.uniform(-.04,.04)); x,z=nline(w,y); lan("ABCAACB"[(i*3+j+w*2)%7],x,y,z,r.uniform(.74,.90))
for x,y,sx in((6.2,-60.4,1),(16.0,-60.2,-1),(7.0,-44.6,1),(17.0,-44.8,-1)):
    g=gz(x,y)
    for d,k,s in((.75,"A",1.35),(1.30,"B",1.25),(1.78,"C",1.3)): lan(k,x+d*sx,y,g+3.74+.10*d,s)
    lan("B",x-.42*sx,y,g+3.66,1.15)
exec(open(r"C:\BattleOfGods\Art\map\lma_place2.py").read()) if os.path.exists(r"C:\BattleOfGods\Art\map\lma_place2.py") else None
# Lych: railings along both lips
for yb,yw in((-31.05,0),(-38.45,180)):
    x=19.6; i=0
    while x<57.3:
        if not(yb>-32 and 39.2<x<42.8):
            z0,z1=gz(x-1,yb+(.35 if yw==0 else -.35)),gz(x+1,yb+(.35 if yw==0 else -.35)); put("Rail"+r.choice(list("AAAABC")),x,yb+(.35 if yw==0 else -.35),(z0+z1)/2-.05,yw,1,110)
        x+=2; i+=1
for x,y,a in((24.3,-30.4,-70),(33.6,-30.6,-110),(48.2,-39.1,80),(36.1,-39.0,95),(52.4,-30.5,-95)): put("Crow",x,y,gz(x,y)+.02,a,r.uniform(.9,1.1),70)
# Shrine: candles at the altar's foot (all under 30 cm) and along the ledge by the stag
for x,y,a,k in((80.75,-24.1,90,"A"),(80.78,-22.2,90,"C"),(83.25,-23.6,90,"C"),(83.22,-21.9,90,"A"),(82.0,-21.28,0,"C"),(81.3,-24.2,0,"B"),(82.7,-24.2,0,"A")): put("Candles"+k,x,y,gz(x,y),a,.78,45,False)
for x,y,k,s in((79.2,-29.2,"C",1.3),(80.3,-29.0,"A",1.4),(84.4,-29.0,"C",1.4),(85.5,-29.3,"A",1.2),(78.9,-30.6,"A",1.2),(86.0,-30.8,"B",1.4)): put("Candles"+k,x,y,gz(x,y),r.uniform(0,40),s,60,False)
# Vein: seams of crystal down both walls, big groups at its mouths
def cr(k,x,y,z,yaw,s): put("Crystal"+k,x,y,z,yaw,s,0,False); put("CrystalRock"+k,x,y,z,yaw,s,60,False)
for y,yaw,sd in((-21.02,0,1),(-13.48,180,-1)):
    x=20.4+(sd<0)*1.1
    while x<56.5:
        if not(sd<0 and x>48.6):
            z=-.62+.62*math.sin(x*.42+sd*.9)+r.uniform(-.1,.1); sl=math.cos(x*.42+sd*.9); k="A" if sl*sd<-.25 else "B" if abs(sl)<.55 else "C"; cr(k if r.random()<.8 else "C",x,y,z,yaw,r.uniform(.85,1.25))
        x+=r.uniform(1.7,2.9)
for y in(-19.4,-16.8,-14.6): cr("ABC"[int(-y)%3],57.0,y,-.55+r.uniform(-.3,.5),90,1.1)
for x,y,s in((20.6,-22.9,.95),(20.9,-12.0,.8),(58.9,-14.6,.75),(48.1,-12.4,.55)): cr("D",x,y,low(x,y,.7)+.05,r.uniform(0,360),s)
json.dump(J,open(r"C:\BattleOfGods\Art\map\out\lma.json","w")); print(len(J),"pieces")
