"""the free-standing pieces of the arenas: arches, broken ribs, walls, platforms. parts_a.py -- group ..."""
import sys
s=open(r"C:\BattleOfGods\Art\under\parts.py",encoding="utf8").read(); exec(s[:s.rindex("reset()\n")]); RIM=11.2
def ribs(name,seed,spans,r=13.,w=2.4,T=2.,n=26,sq=.88):
    b=Bl(seed)
    for a,c in spans:
        i0,i1=round(a*n),round(c*n)
        for i in range(i0,i1):
            t0,t1=math.pi*i/n+.0015,math.pi*(i+1)/n-.0015; e=min(i-i0 if a>0 else 9,i1-1-i if c<1 else 9); o=b.r.uniform(-.015,.015)+(b.r.uniform(-.14,.14) if e<2 else 0)
            for part,(ra,rb,dw) in enumerate(((r,r+T,0),(r+T,r+T+.36,.18))):
                if part and e<3: continue
                P=[]
                for s_ in (-w/2-dw+o,w/2+dw+o):
                    for q,rr in ((t0,ra),(t0,rb),(t1,rb),(t1,ra)): P.append((-rr*math.cos(q),s_,-.4+rr*math.sin(q)*sq))
                b.hexa(P)
        for s_,on in ((-1,a==0),(1,c==1)):
            if on: x=s_*(r+T/2); b.box(x-1.7,-1.8,x+1.7,1.8,-1,.8); b.box(x-1.45,-1.55,x+1.45,1.55,.8,1.08)
    b.done(name,bev=.05,dist=2.6)
def g_ribs1(): ribs("SM_A_Rib",31,((0,1),))
def g_ribs2(): ribs("SM_A_RibB",32,((0,.55),(.86,1)))
def g_gate(): b=Bl(33); gate(b,0,0,9.,"y",0,5.4,dep=2.5); b.done("SM_A_Gate",m="UArch",dist=2.2)
def g_wall(): b=Bl(34); ruin(b,-5.5,-1.1,5.5,1.1,0,5.2); b.done("SM_A_Wall")
def g_wall2(): b=Bl(35); ruin(b,-4,-1.1,4,1.1,0,3.2,flat=True); b.done("SM_A_WallB")
def g_block(): b=Bl(36); ruin(b,-3.4,-3.4,3.4,3.4,0,2.4,flat=True); b.done("SM_A_Block")
reset()
for g in sys.argv[sys.argv.index("--")+1:]: globals()["g_"+g]()
