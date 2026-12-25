# where and when the far picture of the joining player was wrong, and what was going on
import re,math,bisect,sys
D="C:/BattleOfGods/Saved/Logs/net_%s.log"; own,far=(sys.argv[1:3] if len(sys.argv)>2 else("client","host")); A=[];B=[];ev=[]
for r,n in((own,1),(far,2)):
    for l in open(D%r,encoding="utf8",errors="ignore"):
        m=re.search(r"NETPOS (\d+) (You|Player \d+) (\d) (-?[\d.]+) (-?[\d.]+) (-?[\d.]+)",l)
        if m and ((n==1)==(m[2]=="You")): (A if n==1 else B).append((int(m[1]),*map(float,m.group(4,5,6))))
        elif "HERO" in l and not re.search("NETPOS|NETSTATE|cape|ui |bot plays",l): ev.append((r,l[42:220].strip()))
T=[a[0] for a in A]; t0=A[0][0]; last=0
for b in B:
    i=bisect.bisect(T,b[0]-110)
    if 0<i<len(A):
        a=A[i]; e=math.dist(a[1:],b[1:]); p=A[max(0,i-3)]; v=math.dist(a[1:],p[1:])/max(1,(a[0]-p[0]))*1000
        if e>60 and b[0]-last>60: print(f"{(b[0]-t0)/1000:6.2f}s off {e:5.0f} own speed {v:5.0f} own z {a[3]:.0f} far z {b[3]:.0f}"); last=b[0]
