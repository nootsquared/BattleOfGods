"""Barrow, the plan: every space, height and piece of cover in metres (x east, y north). Everything else (timings, angles, drawings) reads this file."""
import numpy as np, cv2, os, sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from places import HILLS
C=.5; R=108.; N=int(2*R/C)
def box(x0,y0,x1,y1): return [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
# name, outline, height: a number, or (axis, from, to, height at from, height at to) for a slope
AREAS=[
 ("Landing",box(-15,-92,15,-78),("y",-89,-79,1.8,0)),("Meadow",box(-32,-78,32,-61),0),
 ("Orchard",[(-32,-76),(-58,-72),(-68,-62),(-68,-47),(-44,-47),(-32,-58)],0),
 ("Wrist",box(-66,-47,-53,-5),("y",-38,-10,0,1.5)),("Cuff",box(-75,-34,-65.5,-23),.8),
 ("Palm",[(-80,-5.5),(-42,-5.5),(-42,33),(-48,40),(-76,40),(-84,31),(-84,2)],1.5),
 ("Fingertips",[(-93,-33),(-82,-33),(-82,-21),(-86,-17),(-86,34),(-84,43),(-63,43),(-63,50),(-88,50),(-93,40)],1.5),
 ("Elbow",box(-42.5,-1,-15.5,9),("x",-42,-33,1.5,0)),("Steps",box(-26,8.5,-19,16),("y",9,15.5,0,3.5)),
 ("Forearm",box(-42,15.5,-11,22),3.5),("Eye",box(-17,15.5,-8,31),3.5),("Temple",box(-17,30.5,-10,42),("y",31,41,3.5,1.6)),
 ("Cleft",[(-13,-62),(-5,-62),(-4,-43),(-12,-43)],0),("Narrow",[(8,-62),(14,-62),(15,-43),(9,-43)],0),
 ("Basin",[(-13,-44),(15,-44),(19,-38),(19,4),(13,10),(-11,10),(-16,4),(-16,-40)],0),
 ("Burrow",box(-53.5,-39,-15.5,-32),0),("Jaw",[(-6,9.5),(4,9.5),(4,17.5),(16,17.5),(16,35),(7.5,35),(7.5,26.5),(-6,26.5)],("y",10,34,0,1.2)),("Nape",box(-17,34.5,20,54),("y",35,50,1.2,2)),
 ("Shoulder",box(18.5,-8,31,8),("x",19,30,0,3)),("Collar",[(30.5,-8),(38,-8),(43.5,2),(43.5,33),(30.5,33)],3),("Back steps",box(30.5,32.5,39,53),("y",33,50,3,2)),
 ("Trellis",[(32,-76),(60,-72),(74,-62),(74,-50),(32,-50)],0),("Hip",[(55,-50.5),(66,-50.5),(66,-38),(78,-34),(78,-1),(68,-1),(68,-27),(55,-30)],0),
 ("Shrine",box(77.5,-28,86.5,-17),0),("Lych",box(18.5,-38,57.5,-31.5),0),
 ("Ribs",[(44,-1.5),(88,-1.5),(92,4),(92,31),(87,36),(44,36)],0),("Marrow",[(93,-29),(99,-29),(99,-4),(100,20),(97,37),(90,43),(86,41),(86,36),(91.5,33),(94,20),(93,-4)],.5),
 ("Spine",box(46,35.5,88,49),("y",36,40,0,1)),("Blade",box(38.5,46,50,60),("x",47,41,1,2)),
 ("Lee",[(-46,53.5),(46,53.5),(40,69),(-40,69)],2),("Cairn",box(-15,68.5,15,83),("y",70,79,2,3.6)),
 ("Knuckles",[(-65,39.5),(-46,39.5),(-44,54),(-44,66),(-55,60),(-65,50)],("y",42,56,1.5,2)),
 ("Vein",box(18,-21,57,-13.5),-2),("Vein out",box(49.5,-14,57,-1),("y",-13,-2,-2,0)),
]
# the stream's bed across Basin, sunk two metres, with its bridge and its two ways out
CUTS=[("Stream",box(-16,-21,19,-13.5),-2),("Bridge",box(-3.5,-21.5,3.5,-13),0),("Out south",box(-16,-29,-10,-21),("y",-21.5,-28.5,-2,0)),("Out north",box(11,-13.5,17.5,-5),("y",-13,-5.5,-2,0)),
 ("Statue A",None,2.3),("Statue B",None,1.)]
STATUE={"A":(-63,18,5.),"B":(68,18,5.5)}
# cover. S: stone, full height, stops everything. L: stone, chest high, you can cast over it. T: living or wooden, full height, hides you but blows go through. W: a wall of roots, breaks. D: a gate that moves
COVER=[]
def S(*b): COVER.append(("S",box(*b)))
def L(*b): COVER.append(("L",box(*b)))
def T(*b): COVER.append(("T",box(*b)))
def P(k,pts): COVER.append((k,pts))
exec(open(__file__.replace("barrow.py","cover.py")).read())
# low arches and hanging roots: you walk under them, but nobody looks down through them
ARCH=["Cleft","Narrow","Burrow","Lych","Jaw","Shrine","Shoulder"]
# one dash wide, nothing under you: from, to
GAPS=[((-74,-28),(-83,-27)),((85,-23),(94,-23)),((-6,-22.5),(-6,-12)),((8,-22.5),(8,-12)),((-42,18.5),(-50,18.5))]
def px(p): return (int(round((p[0]+R)/C)),int(round((p[1]+R)/C)))
def fill(m,pts,v): cv2.fillPoly(m,[np.array([px(p) for p in pts],np.int32)],v)
def grid():
    H=np.full((N,N),np.nan); A=np.full((N,N),-1,int); ys,xs=np.mgrid[0:N,0:N]; X=xs*C-R; Y=ys*C-R
    def put(i,pts,h):
        m=np.zeros((N,N),np.uint8); fill(m,pts,1); m=m>0
        if isinstance(h,tuple): V=X if h[0]=="x" else Y; t=np.clip((V-h[1])/(h[2]-h[1]),0,1); H[m]=(h[3]+t*(h[4]-h[3]))[m]
        else: H[m]=h
        if i>=0: A[m]=i
    for i,(n,p,h) in enumerate(AREAS): put(i,p,h)
    hill=np.zeros_like(X)
    for x,y,a,b,h in HILLS: r=np.minimum(1,np.hypot((X-x)/a,(Y-y)/b)); hill+=h*np.cos(r*np.pi/2)**2
    off=np.array([n in ("Vein","Vein out","Steps","Shoulder","Jaw") for n,_,_ in AREAS]+[False]); H=np.where((A>=0)&~off[A],H+hill,H)
    for n,p,h in CUTS:
        if p: put(-1,p,h)
    for k,h in (("A",2.3),("B",1.)):
        x,y,r=STATUE[k]; d=np.hypot(X-x,Y-y); m=d<r; H[m]=np.maximum(H[m],np.minimum(h,H[m]+(r-d[m])*.6))
    K=np.zeros((N,N),np.uint8)          # 1 S 2 L 3 T 4 W 5 D
    for k,p in COVER:
        m=np.zeros((N,N),np.uint8); fill(m,p,1); K[(m>0)&~np.isnan(H)]="SLTWD".index(k)+1
    return H,A,K,X,Y
# where there is no floor but nothing stops the eye either: outline, height of the sill
OPEN=[(box(-82.5,-33,-74.5,-21),-2.45),(box(-15,9.5,-9,16),3.5),(box(-86.5,0,-83,38),1.5),(box(86,-28,93.5,-18),-2.45)]
