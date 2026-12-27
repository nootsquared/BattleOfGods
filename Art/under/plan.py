"""The hypogeum plan: every space, height and piece of cover in metres (x east, y north, z 0 = sand in the middle, 8.8 = old arena floor)."""
import numpy as np, cv2, os, sys
C=.5; R=119.; N=int(2*R/C)+1; RIM=8.8
def box(x0,y0,x1,y1): return [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
def ring(x,y,a,b=None,n=40): return [(x+a*np.cos(t),y+(b or a)*np.sin(t)) for t in np.linspace(0,2*np.pi,n,endpoint=False)]
AREAS=[
 ("South stair",box(-12,-115,12,-77.5),("y",-98,-79,RIM,0)),("Court",box(-34,-78,34,-55),0),
 ("Columns",[(-34,-77),(-58,-73),(-73,-60),(-73,-42),(-44,-42),(-34,-51)],0),
 ("Ramp",box(-72,-43,-54,-14),("y",-38,-20,0,2.5)),("Gallery stair",box(-89,-51,-71.5,-42),("x",-73,-88,0,5.5)),
 ("A",ring(-62,3,23.5,25.5),2.5),("Gallery",[(-98,-51),(-88,-51),(-88,-14),(-89.5,-4),(-89.5,18),(-84.5,30),(-76,34),(-76,42.5),(-89,39),(-98,26)],5.5),("Gallery end",box(-77,33.5,-62,42),("x",-77,-65,5.5,2.4)),
 ("Passage",box(-43,-11.5,-22,-1),("x",-41,-28,2.5,0)),
 ("Aqueduct",box(-42,8.5,-19,17),4.5),("Hall stair",box(-24.5,16.5,-16.5,38),("y",19,36,4.5,2)),
 ("Left arch",box(-15,-56,-5.5,-19),0),("Right arch",box(8.5,-56,18,-19),0),
 ("Middle",ring(0,0,24.5),0),("Cells",box(-55,-41.5,-14,-33),0),
 ("Hall",box(-24.5,37.5,24,56),2),("Gatehouse",[(-6,22),(6,22),(6,26.5),(18,26.5),(18,45),(8.5,45),(8.5,35),(-6,35)],("y",35,44,0,2)),
 ("West lift",box(-22.5,2,-15.5,9),0),
 ("East lift",box(17,-9,24,-2),0),("Balcony",[(24,-9),(38,-9),(45.5,-1),(45.5,31),(29.5,31),(29.5,3),(24,-1)],4.5),("Balcony stair",box(29.5,30.5,41,57),("y",34,51,4.5,2)),
 ("Cages",[(34,-77),(58,-73),(74,-60),(74,-46),(34,-46)],0),("Wheel",[(56,-47),(73,-47),(82,-35),(82,-13),(66,-13),(66,-25),(56,-29)],0),("Cross",box(17.5,-40.5,57,-31.5),0),
 ("B",[(46,-17),(66,-17),(66,-14),(90,-14),(94,-9),(94,19),(88,24.5),(46,24.5)],0),
 ("Tunnel",[(81,-33),(98,-33),(104,-15),(104,24),(96,37),(84,37),(84,29.5),(91,26),(96,20),(96,-12),(93,-24.5),(81,-24.5)],0),
 ("B steps",[(46,24),(88,24),(88,46),(62,62),(46,62)],("y",26,36,0,2)),
 ("Street",[(-46,55.5),(52,55.5),(52,64),(44,73),(-42,73)],2),("A steps",[(-66,26),(-49,21),(-44,55),(-42,72),(-58,66),(-66,50)],("y",32,46,2.5,2)),
 ("North stair",box(-12,72.5,12,115),("y",75,93,2,RIM)),
 ("Drain",box(22,-20.5,46.5,-12.5),-2),("Drain out",box(46,-20.5,60,-12.5),("x",47,58.5,-2,0)),
]
CUTS=[("Channel",[(-24.5,-20.5),(26,-20.5),(26,-12.5),(-24.5,-12.5)],-2),("Channel up W",box(-21.5,-20.5,-13,-12.5),("x",-20.5,-13.5,-.1,-2)),("Bridge",box(-4.5,-21,4.5,-12),0),("Pool steps E",box(8.5,-15.7,11.5,-12.5),("y",-15.7,-12.5,-2,0)),("Pool steps W",box(-10.5,-15.7,-7.5,-12.5),("y",-15.7,-12.5,-2,0))]
POOL=[(c[0],min(p[0] for p in c[1]),max(p[0] for p in c[1]),-15.7,-12.5,*c[2]) for c in CUTS if c[0].startswith("Pool")]
# the arched ways: middle, width, the way people walk through, foot, height of the piers
GATES=[(-10.25,y,9.5,"y",0,3.6) for y in (-53.5,-22.5)]+[(13.25,y,9.5,"y",0,3.6) for y in (-53.5,-22.5)]+[(x,-37.25,8.5,"x",0,3.4) for x in (-52,-27.5,-17)]+[(x,-36,9,"x",0,3.5) for x in (22,40.7,54)]+[(0,25.2,12,"y",0,3.1),(7.7,30.75,8.6,"x",0,3.3),(13.2,43.6,9.6,"y",2,2.7),(-40.6,-6.25,10.5,"x",2.4,2.4),(-24.5,-6.25,10.5,"x",0,3.4),(-20.5,37,8,"y",2,2.6)]
# the two starts are shut off by a gate house on the steps: middle line, foot, three ways through
STARTS=[(-86.25,3.36),(78.6,3.36)]; WAYS=(-7.9,0.,7.9); WAY=3.15; HOUSE=13.2
STATUE={"A":(-62,3,3.),"B":(67,0,3.)}; HILLS=[]
COVER=[]
def S(*b): COVER.append(("S",box(*b)))
def L(*b): COVER.append(("L",box(*b)))
def T(*b): COVER.append(("T",box(*b)))
def P(k,p): COVER.append((k,p))
def COL(x,y,r): COVER.append(("S",ring(x,y,r,n=20)))
# A: open bowl, the totem in the middle of it. Four columns on the ledge, broken drums, one fallen capital
for x,y in ((-85,-10),(-87.6,0),(-87.6,12),(-85,22)): COL(x,y,1.5)
COL(-51.5,-8,2.6); COL(-50,18,2.6); COL(-74.5,-6,2.5); COL(-63,27,2.3); P("L",[(-77,14),(-70,19),(-69,16.6),(-76,11.6)])
# Columns: four standing, one down
for x,y in ((-63,-57),(-53,-65),(-48,-51),(-60,-46.5)): COL(x,y,2.1)
P("L",[(-45,-68),(-37,-59),(-35.4,-60.4),(-43.4,-69.4)])
S(-10,-70,10,-67); S(-31,-65,-27,-54.5); S(27,-68,31,-60)
COL(-68,-26,2.5); COL(-61,-14.5,2.5); L(-59,-33,-54,-31)
S(-35.5,-6.5,-31,-1)
# Middle: the Pillar on the exact centre, two drums, two low blocks
COL(0,0,3.2); COL(-13.5,-8,2.2); COL(12,13,2.4); L(-13,9.5,-6,11.5); L(10,-9,16,-7)
P("W",box(-38.5,-41.5,-37,-33)); P("D",box(40,-40.5,41.4,-31.5)); P("D",box(7,26.5,8.4,35))
COL(-7,45,2.4); COL(13,49,2.4); S(-9,62,11,65); COL(-31,57.8,2.5); COL(35,58.2,2.5); COL(-21,68.5,2.2); COL(24,68.5,2.2); COL(-51,49,2.4)
T(39,-67,53,-65.6); T(41,-56.5,57,-55.1); T(62,-63,63.4,-52)
S(35,-60,38.5,-52.5)
S(60,-44,65,-38.5); COL(75.5,-27,2.4); L(68,-19,74,-17.2)
# B: four piers of the broken vault, one fallen arch
for x in (56,84):
    for y in (-3,17): S(x-1.8,y-1.8,x+1.8,y+1.8)
P("L",[(62,18),(73,22),(73.8,19.8),(62.8,15.8)]); L(66,-4.5,74,-2.6)
L(44,2,45.5,12); S(33,11,37,15)
COL(60,36,2.2); COL(76,36,2.2); P("W",box(96,0,104.2,1.5)); COL(51,49,2.4)
ARCH=["Left arch","Right arch","Cells","Gatehouse","Cross","Passage","Hall stair"]
OPEN=[([(-89.6,-12),(-84,-12),(-84,24),(-89.6,24)],2.5),(box(45,-9,47,31),0),(box(-43,7,-38,18),2.5)]
GAPS=[]; FILL=[box(-43.4,17.2,-37,20.5)]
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
    for p in FILL: m=np.zeros((N,N),np.uint8); fill(m,p,1); H[m>0]=np.nan; A[m>0]=-1
    K=np.zeros((N,N),np.uint8)
    for k,p in COVER:
        m=np.zeros((N,N),np.uint8); fill(m,p,1); K[(m>0)&~np.isnan(H)]="SLTWD".index(k)+1
    return H,A,K,X,Y
