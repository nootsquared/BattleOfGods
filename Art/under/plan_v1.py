"""The hypogeum plan: every space, height and piece of cover in metres (x east, y north, z 0 = sand in the middle, 8.8 = old arena floor)."""
import numpy as np, cv2, os, sys
C=.5; R=119.; N=int(2*R/C)+1; RIM=8.8
def box(x0,y0,x1,y1): return [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
def ring(x,y,a,b=None,n=40): return [(x+a*np.cos(t),y+(b or a)*np.sin(t)) for t in np.linspace(0,2*np.pi,n,endpoint=False)]
AREAS=[
 ("South stair",box(-12,-115,12,-81.5),("y",-104,-83,RIM,0)),("Court",box(-34,-82,34,-61.5),0),
 ("Columns",[(-34,-81),(-58,-76),(-72,-63),(-72,-45),(-44,-45),(-34,-56)],0),
 ("Ramp",box(-71,-46,-54,-3),("y",-34,-10,0,2.5)),("Gallery stair",box(-88,-40,-70,-31),("x",-72,-87,0,5.5)),
 ("A",ring(-62,20,23.5,25.5),2.5),("Gallery",[(-97,-40),(-87,-40),(-87,0),(-89,10),(-89,32),(-84,44),(-76,48),(-76,55),(-88,52),(-97,38)],5.5),("Gallery end",box(-77,46,-62,54.5),("x",-77,-65,5.5,2.3)),
 ("Passage",box(-43,-5,-18,6),("x",-41,-28,2.5,0)),("West lift",box(-20.5,5,-13.5,15),("y",6.5,14.5,0,4.5)),
 ("Aqueduct",box(-42,14.5,-13.5,23),4.5),("Hall stair",box(-21,22.5,-13.5,38),("y",24,37,4.5,2)),
 ("Left arch",box(-15,-62,-5.5,-34),0),("Right arch",box(9.5,-62,19,-34),0),
 ("Middle",ring(2,-14,24.5),0),("Cells",box(-55,-37,-19,-28.5),0),
 ("Gatehouse",[(-7,7),(5,7),(5,18),(17,18),(17,37),(8,37),(8,27),(-7,27)],("y",10,34,0,2)),("Hall",box(-21,36.5,24,54),2),
 ("East lift",box(23,-6,31,3),("x",24.5,30.5,0,4.5)),("Balcony",[(30.5,-7),(38,-7),(45.5,2),(45.5,33),(30.5,33)],4.5),("Balcony stair",box(30.5,32.5,41,54),("y",34,49,4.5,2)),
 ("Cages",[(34,-81),(58,-76),(74,-63),(74,-49),(34,-49)],0),("Wheel",[(56,-50),(73,-50),(81,-37),(81,-1),(66,-1),(66,-27),(56,-31)],0),("Cross",box(20,-41,57,-32),0),
 ("B",[(46,-1.5),(90,-1.5),(94,4),(94,33),(89,38),(46,38)],0),
 ("Tunnel",[(80,-26),(98,-26),(103.5,-8),(103.5,34),(95,44),(86,44),(86,37),(92,34),(96,29),(96,-5),(93,-18),(80,-18)],0),
 ("B steps",box(46,37.5,90,51),("y",39,46,0,2)),
 ("Street",[(-46,53.5),(52,53.5),(44,70),(-42,70)],2),("A steps",[(-66,42),(-48,40),(-44,54),(-42,69),(-58,63),(-66,54)],("y",44,54,2.5,2)),
 ("North stair",box(-12,69.5,12,101),("y",71,89,2,RIM)),
 ("Drain",box(24,-23.5,58,-15.5),-2),("Drain out",box(49.5,-16,58,-1),("y",-14.5,-3,-2,0)),
]
CUTS=[("Channel",[(-20.5,-23.5),(26,-23.5),(26,-15.5),(-20.5,-15.5)],-2),("Channel up W",box(-20.5,-23.5,-13,-15.5),("x",-20,-13,-.1,-2)),("Bridge",box(-2.5,-24,6.5,-15),0)]
STATUE={"A":(-64,20,5.),"B":(70,18,5.)}; HILLS=[]
COVER=[]
def S(*b): COVER.append(("S",box(*b)))
def L(*b): COVER.append(("L",box(*b)))
def T(*b): COVER.append(("T",box(*b)))
def P(k,p): COVER.append((k,p))
def COL(x,y,r): COVER.append(("S",ring(x,y,r,n=20)))
for k in "AB": x,y,r=STATUE[k]; S(x-2.6,y-2.6,x+2.6,y+2.6)
# A: open bowl. Colonnade on the west, three broken drums, one fallen capital
for y in (3,13.5,24,34.5): COL(-87.2 if 5<y<33 else -85,y,1.5)
COL(-53,7,2.6); COL(-52,31,2.6); COL(-64,41,2.2); COL(-74,6,2.4); P("L",[(-77,29),(-69,33),(-68,30.6),(-76,26.6)])
# Columns: four standing, one down
for x,y in ((-62,-60),(-52,-68),(-47,-54),(-59,-49)): COL(x,y,2.1)
P("L",[(-45,-71),(-37,-62),(-35.4,-63.4),(-43.4,-72.4)])
# Court
S(-10,-75,10,-72); S(-31,-72,-27,-64); S(27,-72,31,-64)
S(-60,-47,-55,-43.5); COL(-67.6,-24,2.6); COL(-61.5,-6,2.6); COL(-55,50,2.4); COL(-43,60,2.4); COL(43,61,2.4); COL(-34.5,-76,1.8); L(-60,-37,-54,-35)
S(-36,1,-31,6)
# Middle: the Pillar, two drums, two low blocks
COL(2,-7.5,3.2); COL(-12.5,-29.5,2.4); COL(13,-31,2.4); L(-17,-10,-9.5,-8); L(13,-9,20.5,-7); S(-5,4,1,7)
P("W",box(-39.5,-37,-38,-28.5)); P("D",box(40,-41,41.4,-32)); P("D",box(5,18,6.4,27))
# Hall and Street
COL(-6,43,2.4); COL(10,45,2.4); S(-9,59,11,62); COL(-27,56.8,2.6); COL(31,56.8,2.6); COL(-20,65.5,2.2); COL(23,65.5,2.2)
# Cages: three rows of bronze bars
T(39,-70,53,-68.6); T(41,-59.5,57,-58.1); T(62,-66,63.4,-54)
S(34,-66,37.5,-58)
S(60,-47,65,-41); COL(74,-28,2.4); L(70,-17,77,-15); S(70,-6,75.5,-1.5)
# B: four piers of the broken vault, one fallen arch
for x in (56,83):
    for y in (8,28): S(x-1.8,y-1.8,x+1.8,y+1.8)
P("L",[(62,30),(73,34),(73.8,31.8),(62.8,27.8)]); L(66,4,74,6)
L(44,8,45.5,17); S(33,15,37,19)
COL(62.5,43,2.4); COL(77,45,2.2); L(97,10,103.5,11.6)
ARCH=["Left arch","Right arch","Cells","Gatehouse","Cross","Passage","Hall stair"]
OPEN=[([(-89,2),(-84,2),(-84,38),(-89,38)],2.5),(box(-24,4,-13,16),0),(box(45,-2,47,34),0),(box(-43,13,-38,24),2.5)]
GAPS=[((-13.5,18.5),(-4.5,20))]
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
    mid=[n for n,_,_ in AREAS].index("Middle")
    keep=A==mid
    for n,p,h in CUTS:
        m0=H.copy(); put(-1,p,h); H[:]=np.where(keep,H,m0)
    K=np.zeros((N,N),np.uint8)
    for k,p in COVER:
        m=np.zeros((N,N),np.uint8); fill(m,p,1); K[(m>0)&~np.isnan(H)]="SLTWD".index(k)+1
    return H,A,K,X,Y
