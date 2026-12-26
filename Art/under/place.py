"""what stands where: Content/Under/Data/things.bin and life.txt"""
import numpy as np,struct,math,pickle
PLH,PLT=.818,.26
BASES=[]      # the square stones columns stand on: as solid as they look
D=pickle.load(open(r"C:\BattleOfGods\Art\under\npz\parts.pkl","rb")); Z=np.load(r"C:\BattleOfGods\Art\under\fields.npz"); FH=Z["floor"]; C,R=float(Z["C"]),float(Z["R"]); T={}; r=np.random.default_rng(7)
def ht(x,y): v=FH[int(round((y+R)/C)),int(round((x+R)/C))]; return float(v) if v==v else 8.8
def add(m,x,y,z,yaw=0,pitch=0,roll=0,s=1,far=0,sh=True): s=[s]*3 if np.isscalar(s) else s; T.setdefault((m,float(far),bool(sh)),[]).append([x,y,z,yaw,pitch,roll,*s])
for k,p in D["cover"]:
    p=np.array(p,float); c=p.mean(0); z=ht(*c)
    if k=="S" and len(p)==20:
        rad=(np.ptp(p[:,0]))/2; tall=(-74<c[0]<-44 and -68<c[1]<-44); gal=c[0]<-83
        if np.hypot(*c)<1: continue
        if tall or gal: s=rad/.80; add("SM_Column",c[0],c[1],z-.15,r.uniform(0,360),s=(s,s,(19 if tall else 12.5)/9)); BASES.append((c[0],c[1],PLH*s,PLH*s,T[("SM_Column",0.,True)][-1][3],PLT*(19 if tall else 12.5)/9-.15))
        else: n=1+int(abs(c[0]*3+c[1]))%3; add(f"SM_U_Drum{n}",c[0],c[1],z-.12,r.uniform(0,360),s=(rad*.93,rad*.93,rad*r.uniform(.92,1.05))); q_=T[(f"SM_U_Drum{n}",0.,True)][-1]; BASES.append((c[0],c[1],1.17*q_[6],1.17*q_[7],q_[3],.27*q_[8]-.12))
    elif k=="L" and len(p)==4 and abs(p[0][1]-p[1][1])>.01:
        a,b=(p[0]+p[3])/2,(p[1]+p[2])/2; d=b-a; L=np.hypot(*d); s=np.hypot(*(p[0]-p[3]))/2/.56; add("SM_Column",a[0],a[1],z+.22,math.degrees(math.atan2(d[1],d[0])),-90,0,(s,s,L/9))
for k in D["statue"]: x,y,_=D["statue"][k]; add("SM_U_Seat",x,y,ht(x,y)-.34)
add("SM_God_Zeus",-105.5,3,8.6,180,s=1.75); add("SM_God_Neptune",101,52,8.6,63,s=1.6); add("SM_Wheel",80.75,-19.,5.3,90,s=(10,8,10))
exec(open(r"C:\BattleOfGods\Art\under\dress.py",encoding="utf8").read())
B=struct.pack("<i",len(T)); n=0
for (m,far,sh),q in sorted(T.items()): q=np.array(q,'f4'); n+=len(q); e=m.encode(); B+=struct.pack("<i",len(e))+e+struct.pack("<fii",far,int(sh),len(q))+q.astype("<f4").tobytes()
open(r"C:\BattleOfGods\Content\Under\Data\things.bin","wb").write(B); print(len(T),"kinds",n,"pieces")
