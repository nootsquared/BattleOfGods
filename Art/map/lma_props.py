"""wheel, bells, lanterns, railings, harp, ribbons, tents, press, crystals, pipes, wreckage"""
import sys; sys.path[:0]=[r"C:\BattleOfGods\Art\map"]; from lma_lib import *
from stone_parts import candle
RED,CREAM=(.44,.030,.022),(.80,.70,.50)
@piece
def Wheel():
    """axle along x, through the origin. 7.2 m across"""
    k=K(41); r=k.r; k.moss=.5; A,B,C2="WheelWood","WheelPale","WheelIron"; pol=lambda x,q,a:(x,q*math.cos(a),q*math.sin(a)); N=20
    for sx in(-.47,.47):
        for i in range(10):                                                                                   # felloes, two layers with staggered joints
            for lay,(o,q0,q1) in enumerate(((0,2.92,3.34),(.10*math.copysign(1,sx),2.98,3.27))):
                a0,a1=[(i+f+.5*lay)*2*pi/10 for f in(.006,.994)]; bm=bmesh.new(); R=[]
                for a in np.linspace(a0,a1,6): R.append([bm.verts.new(pol(sx+o+dx,q,a)) for dx,q in((-.05,q0),(.05,q0),(.05,q1),(-.05,q1))])
                for p,q in zip(R,R[1:]):
                    for j in range(4): bm.faces.new((p[j],p[(j+1)%4],q[(j+1)%4],q[j]))
                bm.faces.new(R[0]); bm.faces.new(R[-1]); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); arris(bm,.014,40); k.add(bm,A if r.random()<.85 else B,uvax=1); nails(k,[pol(sx+(.155 if sx>0 else -.155) if lay else sx,(q0+q1)/2,a) for a in(a0+.05,a1-.05)],.035,C2,(math.copysign(1,sx),0,0),.02)
        for i in range(8): a=(i+.25)*2*pi/8; x=sx*(1.12); beam(k,pol(x,.30,a),pol(x,3.18,a),.15,.20,A if i!=3 else B,up=(1,0,0),bev=.02,wear=0)
        for i in range(8): a0,a1=[(i+f+.25)*2*pi/8 for f in(0,1)]; beam(k,pol(sx*1.14,1.75,a0),pol(sx*1.14,1.75,a1),.09,.15,A,up=(1,0,0),wear=0)                                       # braces
    for i in range(N):                                                                                        # buckets: a sole board and a lifted lip
        a=i*2*pi/N+r.uniform(-.01,.01); s=B if i in(4,11,12) else A
        if i==7: continue
        beam(k,pol(-.42,3.02,a),pol(.42,3.02,a),.48,.045,s,up=pol(0,1,a+pi/2+1.0),bev=.01,wear=0,cuts=2); beam(k,pol(-.44,3.36,a+.10),pol(.44,3.36,a+.10),.50,.045,s,up=pol(0,1,a+pi/2+.18),bev=.01,wear=1,cuts=2)
        am=a+pi/N; beam(k,pol(-.42,2.93,am),pol(.42,2.93,am),.90,.04,A,up=pol(0,1,am),bev=.01,wear=0,cuts=1)
    k.lathe([(.30,-1.25),(.34,-1.2),(.34,1.45),(.30,1.5)],8,rx=0,ry=90,slot=A)
    for x in(-1.02,-.66,.66,1.02,1.38): k.lathe([(.36,-.05),(.375,-.03),(.375,.03),(.36,.05)],16,(x,0,0),ry=90,slot=C2)
    k.lathe([(.16,1.5),(.16,1.72),(.12,1.76)],12,ry=90,slot=C2)
    k.save("SM_Lm_Wheel",rays=10,dist=.8,ground=False,sharp=34)
WX,WY,WZ=-17.05,-17.,4.3
@piece
def WheelStand():
    """stands where it is: piers, trestle, flume"""
    k=K(42); r=k.r; k.moss=.55; W="WheelWoodStill"
    W="Press"
    k.ashlar(.95,1.7,WZ-.34-(gz(-18.75,WY)-1.2),(-18.75,WY,gz(-18.75,WY)-1.2),course=.42,lw=(.4,.7),slot="Old",core=True); beam(k,(-18.35,WY-.75,WZ-.17),(-18.35,WY+.75,WZ-.17),.45,.34,W); k.block(.30,.9,.26,(-18.32,WY,WZ),slot="Press",chips=0,bite=0)
    for s in(1,-1): beam(k,(-15.93,WY+s*1.25,2.0),(-15.93,WY+s*.42,WZ+.15),.26,.26,W,up=(1,0,0)); beam(k,(-15.96,WY+s*2.3,2.55),(-15.96,WY+s*.8,3.25),.18,.18,W,up=(1,0,0))
    beam(k,(-15.93,WY-1.5,2.62),(-15.93,WY+1.5,2.62),.24,.28,W,up=(1,0,0)); beam(k,(-15.93,WY-.95,WZ-.44),(-15.93,WY+.95,WZ-.44),.30,.26,W,up=(1,0,0)); nails(k,[(-15.79,WY+q,WZ-.44) for q in(-.7,.7)],.05,n=(1,0,0),h=.04)
    # flume in two runs, planks and frames
    P=[Vector((WX,-16.25,8.32)),Vector((WX,-9.4,8.55)),Vector((-22.6,-3.4,8.82))]
    for (a,b),n in(((P[0],P[1]),5),((P[1],P[2]),6)):
        d=(b-a).normalized(); x=Vector((d.y,-d.x,0)).normalized(); L=(b-a).length
        for j in range(3): t0,t1=j/3+.002,(j+1)/3-.002; pa,pb=a+d*L*t0,a+d*L*t1; beam(k,pa-Vector((0,0,.30)),pb-Vector((0,0,.30)),.86,.07,"Press",wear=0); [beam(k,pa+x*s*.43+Vector((0,0,.0)),pb+x*s*.43,.07,.62,"Press" if (j+s)%3 else "PressPale",wear=1) for s in(1,-1)]
        for j in range(n+1): c=a+d*(L*(j+.15)/(n+.3)); beam(k,c-x*.68-Vector((0,0,.42)),c+x*.68-Vector((0,0,.42)),.14,.14,W); [beam(k,c+x*s*.56-Vector((0,0,.50)),c+x*s*.56+Vector((0,0,.42)),.12,.12,W) for s in(1,-1)]; beam(k,c-x*.66+Vector((0,0,.40)),c+x*.66+Vector((0,0,.40)),.10,.08,W) if j%2==0 else None
    for (px,py) in((WX,-14.2),(WX,-11.0),(-19.2,-7.1)):
        z=8.0+(.25 if py>-12 else 0); g0=min(gz(px-.9,py),gz(px+.9,py)); 
        for s in(1,-1): x=px+s*(.95 if py<-8 else .8); beam(k,(max(x,-18.4) if s<0 else min(x,-16.15),py,gz(max(-22,min(x,-16.6)),py)-.5),(px+s*.42,py,z),.24,.24,W,up=(0,1,0))
        beam(k,(px-.75,py,z-1.4),(px+.55,py,z-2.6),.13,.13,"PressPale",up=(0,1,0)); beam(k,(px-.72,py,z),(px+.72,py,z),.26,.26,W,up=(0,1,0))
    for i in range(7): a=(i/7)*2*pi; k.block(.75,.55,.6,(-23.2+.95*math.cos(a),-2.8+.95*math.sin(a),gz(-23,-3)-.25),rz=math.degrees(a)+90,slot="Old") 
    k.save("SM_Lm_WheelStand",rays=10,dist=.8,ground=False,sharp=34)
    c=C_(7); w=.37; x=lambda d:Vector((d.y,-d.x,0)).normalized()
    for a,b in((P[0]-Vector((0,.1,0)),P[1]),(P[1],P[2]+(P[2]-P[1])*.12)): d=(b-a).normalized(); L=(b-a).length; n=max(2,int(L)); c.sheet([[a+d*L*i/n+x(d)*w*(q-1)+Vector((0,0,.10)) for q in range(3)] for i in range(n+1)],(.3,0,0),uv=lambda i,q,L=L,n=n:(q*.4,-i/n*L))
    F=[(-16.15,.10),(-16.6,.09),(-17.1,-.02),(-17.55,-.22),(-17.95,-.60),(-18.2,-1.1)]; c.sheet([[(WX+(q/6-.5)*.74,y,8.32+z+.02*math.sin(q*2.1+i)) for q in range(7)] for i,(y,z) in enumerate(F)],(.6,0,0),uv=lambda i,q:(q*.12,i*.55))
    for y0,w0,x0 in((-17.9,1.5,-15.90),(-19.4,.6,-15.93)): Q=[(-.62,2.92),(-.28,2.98),(.02,2.86),(.18,2.4),(.26,1.2),(.32,-.4),(.36,-1.97)]; c.sheet([[(x0+a+.03*math.sin(q*1.7),y0+(q/8-.5)*w0*(1-.05*i),z) for q in range(9)] for i,(a,z) in enumerate(Q)],(.5,0,0),uv=lambda i,q:(q*.15,i*.8))
    c.save("SM_Lm_WheelWater",slot="Pour")
def bell_prof(s=1,tall=1.):
    return [(.02,-.30),(.13,-.30),(.17,-.335),(.24,-.36),(.30,-.42),(.325,-.52*tall),(.335,-.56*tall),(.355,-.565*tall),(.355,-.585*tall),(.34,-.59*tall),(.365,-.78*tall),(.41,-.98*tall),(.425,-.985*tall),(.43,-1.01*tall),(.42,-1.02*tall),(.47,-1.14*tall),(.545,-1.24*tall),(.555,-1.27*tall),(.54,-1.30*tall),(.49,-1.295*tall),(.44,-1.20*tall),(.36,-.95*tall),(.30,-.55*tall),(.05,-.42*tall)]
@piece
def Bells():
    for nm,tall,sd in(("SM_Lm_BellA",1.,1),("SM_Lm_BellB",1.16,2)):
        k=K(50+sd); r=k.r; k.moss=.7; B="BellBronze"; k.lathe(bell_prof(1,tall),40,slot=B,cap=False)
        for a in range(0,180,60): k.tube([(.10*math.cos(math.radians(a))*q,.10*math.sin(math.radians(a))*q,z) for q,z in((-1.2,-.33),(-1.5,-.22),(-1.,-.13),(0,-.11),(1.,-.13),(1.5,-.22),(1.2,-.33))],.035,7,B)
        if sd==1:
            for i in range(12): a=i/12*2*pi; k.push(X_((.372*math.cos(a),.372*math.sin(a),-.80),math.degrees(a)+90,-82)); k.lathe([(.05,0),(.045,.02),(.015,.03)],10,slot=B,moss=.2); k.pop()
        else:
            for i in range(8): a=i/8*2*pi; P=[((.352+.055*q)*math.cos(a+.12*math.sin(q*6.28)),(.352+.055*q)*math.sin(a+.12*math.sin(q*6.28)),-.72-.36*q) for q in np.linspace(0,1,9)]; k.tube(P,.016,5,B,moss=.2)
        k.block(1.25,.20,.24,(0,0,-.13),slot="BellWood",chips=1,bite=1,bev=.02); [k.plain(.05,.24,.30,(x,0,-.16),slot="Iron") for x in(-.30,.30)]; [k.tube([(x,0,.1),(x,0,-.02)],.03,6,"Iron") for x in(-.5,.5)]
        k.tube([(0,0,-.5),(.02,0,-1.18*tall)],.028,6,"Iron"); k.lathe([(.03,-.09),(.085,-.04),(.10,.02),(.07,.08),(.03,.10)],12,(.02,0,-1.24*tall),slot="Iron")
        k.save(nm,rays=10,dist=.35,ground=False,sharp=34)
    k=K(55); W_=2.28; rope(k,bez([(.30,0,-.34),(1.0,0,-.62),(1.65,0,-.90),(W_-.12,0,-1.17),(W_,0,-1.32),(W_+.01,0,-1.9),(W_,0.01,-2.6),(W_+.01,0,-3.0)],8),.024,"BellRope",strands=3); rope(k,bez([(W_+.01,0,-3.0),(W_+.06,0,-3.3),(W_,.05,-3.44),(W_-.05,0,-3.3),(W_,0,-3.08)],8),.024,"BellRope",strands=3)
    k.lathe([(.05,-.03),(.085,-.03),(.085,-.015),(.06,0),(.085,.015),(.085,.03),(.05,.03)],14,(W_-.06,0,-1.24),rx=90,slot="Iron"); k.plain(.10,.12,.10,(W_+.06,0,-1.16),slot="Iron"); k.tube([(.30,0,-.34),(.18,0,-.20),(.10,0,-.12)],.03,6,"Iron")
    for i in range(7): k.lathe([(.030,0),(.052,.03),(.052,.09),(.030,.12)],9,(W_+.008,.0,-2.82+.115*i),slot="WhiteWood" if i%2 else "BellRope",moss=0)
    k.lathe([(.05,0),(.065,.03),(.05,.06)],10,(W_,0,-3.08),slot="BellRope",moss=0); k.save("SM_Lm_BellRope",rays=8,dist=.2,ground=False,sharp=50)
    k=K(57); rope(k,bez([(0,0,0),(.02,.03,-.9),(0,0,-1.9),(.01,0,-2.6)],8),.03,"BellRope",strands=3); k.lathe([(.05,0),(.075,.04),(.05,.08)],10,(.01,0,-2.6),slot="BellRope"); k.save("SM_Lm_BellRopeB",rays=8,dist=.2,ground=False,sharp=50)
    # a timber frame for the seventh, the biggest, over the south mouth
    k=K(56); k.moss=.5
    for sx in(-1.25,1.25):
        for sy in(-1,1): beam(k,(sx+.1*math.copysign(1,sx),sy*.95,-.5),(sx,sy*.22,3.55),.24,.24,"Press",up=(1,0,0))
        beam(k,(sx,-.85,.65),(sx,.85,.65),.18,.20,"Press",up=(1,0,0)); beam(k,(sx,-.55,2.0),(sx,.55,2.0),.16,.18,"Press",up=(1,0,0)); beam(k,(sx,-.35,3.5),(sx,.35,3.5),.30,.20,"Press",up=(1,0,0))
    beam(k,(-1.75,0,3.72),(1.75,0,3.72),.32,.34,"Press"); beam(k,(-1.2,0,2.55),(-.45,0,3.55),.13,.13,"PressPale",up=(0,1,0)); beam(k,(1.2,0,2.55),(.45,0,3.55),.13,.13,"PressPale",up=(0,1,0))
    for s in(1,-1):                                                                                          # small shingled roof
        for j in range(4):
            for i in range(9): x=-1.95+.43*i+.2*(j%2); y=s*(1.08-.27*j); z=4.02+.25*j; k.hexa([(x-.2,y-s*.0,z-.10),(x+.2,y,z-.10),(x+.2,y-s*.34,z+.21),(x-.2,y-s*.34,z+.21),(x-.2,y,z-.055),(x+.2,y,z-.055),(x+.2,y-s*.34,z+.25),(x-.2,y-s*.34,z+.25)] if s>0 else [(x-.2,y-s*.34,z+.21),(x+.2,y-s*.34,z+.21),(x+.2,y,z-.10),(x-.2,y,z-.10),(x-.2,y-s*.34,z+.25),(x+.2,y-s*.34,z+.25),(x+.2,y,z-.055),(x-.2,y,z-.055)],"Slate",bev=.01,chips=k.r.choice([0,0,1]),warp=.012)
    beam(k,(-2.05,0,5.06),(2.0,0,5.06),.16,.12,"Press"); [beam(k,(x,s*1.0,3.95),(x,0,5.0),.12,.12,"Press",up=(1,0,0)) for x in(-1.7,0,1.7) for s in(1,-1)]; k.save("SM_Lm_BellFrame",rays=10,dist=.6,ground=True,sharp=34)
@piece
def Lanterns():
    """hang from the origin"""
    HOT,LOW,DK=(.95,.13,.035),(.62,.05,.02),(.10,.02,.015)
    for nm,Rr,H,nr,pw in(("A",.34,.52,9,2.4),("B",.23,.74,12,3.2),("C",.46,.44,8,2.2)):
        c=C_(60); k=K(61); z0=-.30; prof=lambda t: (.36+.64*(1-abs(2*t-1)**pw)**(1/pw)) ; n=20; P=[]
        for i in range(nr*2+1): t=i/(nr*2); q=Rr*prof(t)*(1.0 if i%2==0 else .965); P.append([(q*math.cos(a),q*math.sin(a),z0-H*t) for a in np.linspace(0,2*pi,n,endpoint=False)])
        c.sheet(P,lambda i,j: LOW if i in(0,1) else HOT if (i//2)%7!=6 else LOW,uv=lambda i,j:(j/n*3,i*.1),sway=lambda i,j:.10*(.4+i/(nr*2)),ph=.3,close=True,flip=True,shade=lambda i,j:.5 if i%2 else 1)
        for q in(0,nr*2): k.lathe([(Rr*prof(0)*.98,-.035),(Rr*prof(0)*1.05,-.03),(Rr*prof(0)*1.05,.03),(Rr*prof(0)*.98,.035)],n,(0,0,z0-H*q/(nr*2)),slot="LanternWood",moss=0)
        k.tube([(0,0,.02),(0,0,z0+.05)],.012,5,"LanternWood",moss=0); [k.tube([(0,0,z0+.10),(s*Rr*.34,0,z0)],.012,5,"LanternWood",moss=0) for s in(1,-1)]
        for j in range(8): a=j/8*6.28; c.strip((.035*math.cos(a),.035*math.sin(a),z0-H-.09),.26+.03*(j%3),.03,(.55,.10,.02),across=(-math.sin(a),math.cos(a),0),n=3,sway=.12,base=.12,curl=.1,ph=.3)
        k.lathe([(.02,-.10),(.05,-.07),(.05,-.03),(.02,0)],8,(0,0,z0-H-.0),slot="Gold",moss=0)
        c.save("SM_Lm_Lantern"+nm,slot="Lantern"); k.save("SM_Lm_LanternRim"+nm,rays=6,dist=.15,ground=False,sharp=50)
NH=[-61.6+3*i for i in range(7)]
def nline(w,y):
    """the lantern cord down wall w of Narrow: x, z at y"""
    a,b=((8,9),(14,15))[w]; x=a+(b-a)*(y+62)/19+(.62 if w==0 else -.62); t=((y-NH[0])/3)%1; f=gz(x,y); return x,f+4.34-.34*4*t*(1-t)
@piece
def LanternLines():
    k=K(62); k.moss=0
    for w in(0,1):
        P=[]
        for y in np.arange(NH[0],NH[-1]+.01,.25): x,z=nline(w,y); P.append((x,y,z))
        k.tube(P,.016,5,"Rope")
        for y in NH: x,z=nline(w,y); k.tube([(x,y,z-.03),(x,y,z+.12),(x+(.25 if w else -.25),y,z+.16)],.018,5,"Iron")
    for nm,x,y,sx in PL_:                                                                                # a post at each corner of the mouths with an arm reaching out
        g=gz(x,y); sy=-1 if y<-50 else 1; beam(k,(x,y,g-.7),(x+.05*sx,y,g+4.1),.20,.20,"Press",bev=.05,cuts=6,wear=0); beam(k,(x-.5*sx,y,g+3.72),(x+1.9*sx,y,g+3.95),.15,.17,"Press",up=(0,0,1),bev=.03); beam(k,(x,y,g+2.7),(x+1.0*sx,y,g+3.78),.10,.12,"PressPale",up=(0,1,0)); k.lathe([(.10,0),(.17,.05),(.10,.16),(.02,.22)],10,(x+.05*sx,y,g+4.08),slot="Gold",moss=0)
    k.save("SM_Lm_LanternLines",rays=8,dist=.4,ground=False,sharp=40)
PL_=[("a",6.2,-60.4,1),("b",16.0,-60.2,-1),("c",7.0,-44.6,1),("d",17.0,-44.8,-1)]
@piece
def Rails():
    """2 m of iron fence along x, posts at both ends share the joint"""
    def fin(k,x,z,s=1): k.lathe([(.018*s,0),(.034*s,.02),(.02*s,.045),(.042*s,.085),(.03*s,.13),(.003,.20*s)],4,(x,0,z),slot="Iron",rz=45)
    def pan(k,miss=(),bend=None):
        for z,h in((.22,.045),(1.12,.05)): beam(k,(-1,0,z),(1,0,z),.03,h,"Iron",bev=.006,wear=0,cuts=6,wob=.006)
        for i in range(9):
            x=-.8+.2*i
            if i in miss: continue
            b=(bend or {}).get(i,(0,0)); P=[(x,0,-.3),(x,0,.22),(x+b[0]*.6,b[1]*.6,.7),(x+b[0]*.2,b[1]*.2,1.12),(x,0,1.34)]; k.tube(P,.013,5,"Iron",moss=.6); fin(k,x,1.33,.85)
    def post(k,x,rz=0): k.plain(.09,.09,1.62,(x,0,-.3),slot="Iron",moss=.8); k.plain(.15,.15,.05,(x,0,1.32),slot="Iron"); k.lathe([(.03,0),(.07,.03),(.085,.08),(.06,.13),(.02,.15),(.028,.17),(.004,.26)],9,(x,0,1.36),slot="Iron"); k.block(.34,.34,.34,(x,0,-.28),slot="Slate",moss=.6)
    for n,ms,bd in(("A",(),None),("B",(3,),{2:(.05,.10),4:(-.12,-.05)}),("C",(5,6),{4:(.16,.08),7:(.02,-.12)})):
        k=K(70+ord(n)); k.moss=.7; pan(k,ms,bd); post(k,-1); 
        for s in(-1,1): k.tube([( s*.34+.17*math.cos(a)*(1-a/9),0,.78+.17*math.sin(a)*(1-a/9)) for a in np.linspace(0,7,16)],.010,4,"Iron",moss=.4)
        k.save("SM_Lm_Rail"+n,rays=8,dist=.3,ground=False,sharp=40)
@piece
def Harp():
    """a shoulder blade ten metres high. stands in the x,z plane, faces -y"""
    c=Clay((-5.,-1.5,-1.6),(6.6,1.5,11.6),.062); f=((0,1,0),.62)
    c.line([(-2.0,0,-1.4),(-2.9,0,1.2),(-3.30,0,4.0),(-2.9,0,7.0),(-1.7,0,9.3)],[.90,.62,.47,.46,.68],.4)                                            # the thick border: the pillar
    c.ell((-1.55,0,9.75),(1.05,.72,.80),(0,-28,0),.45); c.ell((-1.95,-.0,10.45),(.62,.55,.40),(0,-28,0),.25,op="cut")                                         # socket at the top
    c.line([(-1.3,0,9.35),(.3,.0,8.25),(1.9,0,7.95),(3.4,0,8.7),(4.5,0,9.9)],[.60,.42,.40,.42,.30],.4,flat=((0,1,0),.8)); c.ell((4.6,0,10.1),(.55,.30,.62),(0,30,0),.4)          # the neck, ending in the hook
    c.line([(3.9,0,8.9),(3.2,0,6.2),(1.6,0,3.4),(-.4,0,1.0),(-1.8,0,-.9)],[.42,.46,.50,.60,.9],.45,flat=((0,1,0),.75))                                       # the board the strings stand on
    c.line([(4.35,0,9.0),(4.25,0,7.2),(3.5,0,5.0),(2.1,0,2.7),(.3,0,.6),(-1.0,0,-1.0)],[.5,.80,.95,1.0,.95,.7],.5,flat=((0,1,0),.17))                                    # the thin blade
    c.line([(4.6,0,9.9),(5.15,0,8.2),(5.0,0,6.4),(4.2,0,4.2),(2.75,0,1.8),(.9,0,-.6),(.2,0,-1.5)],[.26,.27,.27,.30,.33,.36,.36],.30,flat=((0,1,0),.85))                          # its rolled rim
    c.line([(4.4,-.12,7.9),(3.75,-.14,5.7),(2.5,-.14,3.4),(.9,-.1,1.3)],[.06,.15,.16,.06],.35)
    for x,z,q,w in((4.25,6.9,.30,.55),(3.35,4.55,.26,.42),(1.9,2.35,.17,.28)): c.ell((x,0,z),(q,1.2,w),(0,30,0),.10,op="cut")
    c.cap((5.6,0,3.9),(4.35,0,4.35),.40,.03,.08,op="cut"); c.cap((2.6,0,-.3),(1.75,0,.75),.30,.02,.06,op="cut"); c.rough(.04,1.1,4,2); bm=c.out(1,150000)
    k=K(80); k.moss=.35; k.add(bm,"LBone",var=.5,uvax=2); NK=bez([(-1.3,0,9.35),(.3,.0,8.25),(1.9,0,7.95),(3.4,0,8.7),(4.5,0,9.9)],20); BD=bez([(3.9,0,8.9),(3.2,0,6.2),(1.6,0,3.4),(-.4,0,1.0),(-1.8,0,-.9)],20); iz=lambda P,x: min(P,key=lambda p:abs(p.x-x)).z
    for i in range(14):
        x=-1.75+.355*i; zt=iz(NK,x) if x>-1.25 else 9.0; zb=iz(BD,x); y=-.42
        if i==9: k.tube(bez([(x,y,zt),(x+.05,y-.1,zt-1.2),(x+.35,y-.25,zt-1.9),(x+.2,y-.35,zt-2.4)],6),.026,5,"Gold",moss=0); 
        else: k.tube([(x,y,zt-.0),(x,y,zb+.05)],.052-.0018*i,6,"Gold",moss=0)
        k.lathe([(.055,0),(.075,.03),(.075,.30),(.05,.34)],8,(x,-.16,zt+.02),rx=90,slot="Bronze",moss=.4); k.plain(.10,.16,.10,(x,.0-.56,zt+.0),slot="Bronze",moss=.3); k.lathe([(.085,-.04),(.10,0),(.085,.04)],9,(x,-.40,zb+.04),slot="Bronze",moss=.4)
    k.save("SM_Lm_Harp",rays=12,dist=1.2,ground=False,sharp=50); shot("harp",[((-6,-24,1.7),(.8,0,5),32),((12,-14,2),(.8,0,5),32)])
CORAL,WHITE,PINK=(.80,.20,.12),(.86,.82,.74),(.84,.42,.32)
@piece
def Ribbons():
    k=K(90); k.moss=.1; c=C_(91); r=k.r; Y=[-31.5]
    while Y[-1]<45: Y.append(Y[-1]+r.uniform(4.4,6.2))
    PT=[]
    for i,y in enumerate(Y):
        x=-94.1+r.uniform(-.5,.35)-(1.6 if y>40 else 0); z=gz(x,y); h=r.uniform(5.4,7.4)*(1 if i%4 else 1.18); lx,ly=r.uniform(-.7,.5),r.uniform(-.55,.55); a=Vector((x,y,z-.6)); b=Vector((x+lx,y+ly,z+h)); m=a.lerp(b,.5)+Vector((r.uniform(-.12,.12),r.uniform(-.12,.12),0)); P=bez([a,m,b],5); k.tube(P,lambda t:.105*(1-t*.55),7,"PolePale"); PT.append((a,b,P))
        q=P[7]; k.tube([q,q+Vector((r.uniform(.2,.4),r.uniform(-.4,.4),.55))],lambda t:.045*(1-t*.6),5,"PolePale")
        for j in range(5): p=a.lerp(b,.965)+Vector((0,0,-.05*j)); k.tube([p+Vector((.075*math.cos(u),.075*math.sin(u),.004*u)) for u in np.linspace(0,6.4,9)],.018,4,"Rope",moss=0)
        for j in range(r.randint(5,9)): t=r.uniform(.42,.98); p=a.lerp(b,t); an=r.uniform(0,6.28); c.strip(p,r.uniform(.9,2.6),r.uniform(.07,.13),r.choice([CORAL,CORAL,WHITE,PINK]),dirv=(.18+.1*math.cos(an),.28+.1*math.sin(an),-1),across=(math.cos(an),math.sin(an),0),n=10,tail=r.random()<.5)
        for d in(1,-1): g=Vector((x+r.uniform(-1.5,-.8),y+d*1.4,0)); g.z=gz(g.x,g.y); rope(k,sag(a.lerp(b,.8),g,.1,6),.015,strands=1); beam(k,g-Vector((0,0,.3)),g+Vector((-.05,0,.22)),.06,.06,"PolePale",wear=0) if i%3==0 else None
    for i in range(len(PT)-1):
        for lv,(ta,tb,s) in enumerate(((.965,.965,.45),(.74,.70,.62))):
            if lv and i%3==1: continue
            A,B=PT[i][0].lerp(PT[i][1],ta),PT[i+1][0].lerp(PT[i+1][1],tb); S=sag(A,B,s,24); k.tube(S,.014,4,"Rope",moss=0); L=(B-A).length; n=int(L/.21)
            for j in range(1,n):
                if r.random()<.10: continue
                t=j/n+r.uniform(-.01,.01); p=A.lerp(B,t)-Vector((0,0,4*s*t*(1-t))); long=r.random()<.22; col=r.choice([CORAL,CORAL,WHITE,WHITE,PINK]) if (i//2)%2 else r.choice([CORAL,WHITE,WHITE,WHITE,PINK]); u=(B-A).normalized(); c.strip(p+Vector((0,0,.02)),r.uniform(1.4,2.5) if long else r.uniform(.6,1.25),r.uniform(.06,.115),col,dirv=(.10,.16,-1),across=u,n=8 if long else 6,tail=r.random()<.4,curl=.35)
    k.save("SM_Lm_Poles",rays=6,dist=.4,ground=False,sharp=50); c.save("SM_Lm_Ribbons",slot="Ribbon"); print("poles",len(PT),"ribbons",len(c.F)//16)
def pole_(k,x,y,z0,z1,R=.09): k.tube([(x,y,z0),(x,y,z1)],lambda t:R*(1-.25*t),9,"Spar",moss=.1); k.lathe([(.05,0),(.13,.05),(.17,.15),(.13,.26),(.05,.31),(.07,.36),(.0,.58)],14,(x,y,z1-.02),slot="Gold",moss=0)
def round_tent(nm,R,wall,top,n,seed,door=-90,pen=RED):
    k=K(seed); c=C_(seed); r=k.r; k.moss=.1; m=n*6; an=lambda j: 2*pi*j/m; RC=lambda j:RED if (j//6)%2==0 else CREAM; rows=14; P=[]
    seam=lambda j: abs(((j%6)/6)-0)  # 0 on a seam
    for i in range(rows+1):
        t=i/rows; row=[]
        for j in range(m):
            s=math.sin((j%6)/6*pi); q=R*1.06*((1-t)*.62+.38*(1-t)**2.2)+.09; z=wall+(top-wall)*(t*.94+.06*t*t)-(.055*s*R*(1-t)*min(1,t*4+.25)); row.append((q*(1-.03*s*(1-t))*math.cos(an(j)),q*(1-.03*s*(1-t))*math.sin(an(j)),z))
        P.append(row)
    c.sheet(P,lambda i,j:RC(j),uv=lambda i,j:(j/m*2*pi*R*.5,i*.3),sway=lambda i,j:.35*math.sin((j%6)/6*pi)*(1-i/rows),close=True,ph=.2)
    val=[]                                                                                             # scalloped edge
    for i in range(4): t=i/3; val.append([((R*1.075+.02+.05*t)*math.cos(an(j)),(R*1.075+.02+.05*t)*math.sin(an(j)),wall+.02-t*(.20+.34*math.sin((j%6)/6*pi)**.8)) for j in range(m)])
    c.sheet(val,lambda i,j:CREAM if (j//6)%2==0 else RED,uv=lambda i,j:(j*.1,i*.1),sway=lambda i,j:.30*i/3,close=True,ph=.7); D=math.radians(door)
    wl=[]                                                                                              # walls: heavy folds, one bay thrown open
    for i in range(8):
        t=i/7; row=[]
        for j in range(m):
            a=an(j); da=(a-D+pi)%(2*pi)-pi; op=max(0,1-abs(da)/(2*pi/n*1.05)); sh=math.copysign(1,da)*op*(2*pi/n)*.98*(.15+.85*t)**.8 if op>0 else 0; q=R*(1+.035*math.sin(j*pi/3*1.0+1)*t+.05*t+.06*op); row.append((q*math.cos(a+sh),q*math.sin(a+sh),wall*(1-t)+.02-.25*(t==1)))
        wl.append(row)
    dj=int(round((D%(2*pi))/(2*pi)*m))%m
    c.sheet(wl,lambda i,j:None if (j==(dj-1)%m) else RC(j),uv=lambda i,j:(j*.1,i*.2),sway=lambda i,j:.16*math.sin(pi*i/7),close=True,ph=.4)
    ins=[[(R*.90*math.cos(a),R*.90*math.sin(a),z) for a in np.linspace(0,2*pi,24)] for z in(-.3,wall+.25)]; c.sheet(ins,(.05,.012,.010),sway=0); c.sheet([[(x*R*.9,y*R*.9,.03) for x in(-1,1)] for y in(-1,1)],(.09,.03,.02),sway=0)
    pole_(k,0,0,top-.4,top+.55); c.strip((.0,0,top+.98),2.4,.62,pen,dirv=(.57,.80,-.10),across=(0,0,1),n=12,sway=.9,tail=1,curl=.05)
    for i in range(n):
        a=2*pi*i/n
        if abs((a-D+pi)%(2*pi)-pi)<.2: continue
        e=Vector((R*1.075*math.cos(a),R*1.075*math.sin(a),wall)); g=Vector(((R+1.7)*math.cos(a),(R+1.7)*math.sin(a),-.05)); rope(k,sag(e,g,.06,6),.022,strands=1); beam(k,g+Vector((.12*math.cos(a),.12*math.sin(a),-.3)),g+Vector((-.08*math.cos(a),-.08*math.sin(a),.28)),.08,.08,"Spar",wear=1); k.lathe([(.05,-.04),(.075,0),(.05,.04)],8,e.lerp(g,.45),slot="Spar",moss=0)
    for i in range(n): a=2*pi*(i)/n; e=Vector((R*1.03*math.cos(a),R*1.03*math.sin(a),0)); k.tube([e-Vector((0,0,.2)),e+Vector((0,0,wall))],.055,6,"Spar",moss=.1)
    c.save(nm,slot="Tent"); k.save(nm+"Rig",rays=8,dist=.4,ground=True,sharp=45)
@piece
def Tents():
    round_tent("SM_Lm_TentA",3.1,2.35,6.3,12,101); round_tent("SM_Lm_TentB",2.4,2.0,4.9,10,102,door=-70,pen=(.80,.55,.12))
    # the third: a long ridge tent, stripes running down it
    c=C_(103); k=K(103); k.moss=.1; L,Wd,wall,top=3.0,2.0,1.35,3.9; m=48; P=[]; RC=lambda j:RED if (j//6)%2==0 else CREAM
    for s in(1,-1):
        P=[[(-L+2*L*j/m,s*(.02+Wd*1.12*t),top-(top-wall)*(t*1.08)-.16*math.sin(pi*t)-.13*math.sin(pi*(j/m))*(1-t*.5)) for j in range(m+1)] for t in np.linspace(0,1,9)]; c.sheet(P,lambda i,j:RC(j),uv=lambda i,j:(j*.12,i*.3),sway=lambda i,j:.30*math.sin(pi*i/8),flip=s>0)
        E=P[-1]; c.sheet([[Vector(E[j])+Vector((0,s*.03*i,-i/3*(.12+.24*math.sin((j%6)/6*pi)))) for j in range(m+1)] for i in range(4)],lambda i,j:CREAM if RC(j)==RED else RED,sway=lambda i,j:.25*i/3)
        c.sheet([[(-L+.06+(2*L-.12)*j/m,s*(Wd+.05*math.sin(j*1.1)*t),wall*(1-t)-.2*(t==1)) for j in range(m+1)] for t in np.linspace(0,1,5)],lambda i,j:RC(j),sway=lambda i,j:.12)
        for e in(-1,1):
            n_=14; Q=[]
            for i in range(9):
                t=i/8; h=top*(1-t)-.05; w=(top-h)/(top-wall)*Wd if h>wall else Wd; op=.62*max(0,1-h/2.4) if e<0 else 0; Q.append([(e*L*(1.0)+e*.10*math.sin(q*1.3)*t,s*(op*Wd+(w-op*Wd)*q/n_),h) for q in range(n_+1)])
            c.sheet(Q,lambda i,q:CREAM if (q//4)%2 else RED,sway=lambda i,q:.15*i/8)
    c.sheet([[(x,y,z) for y in(-Wd*.9,Wd*.9)] for x,z in((-L*.75,-.1),(-L*.75,wall+1.2))],(.05,.012,.01)); c.sheet([[(x,-Wd*.9,.02),(x,Wd*.9,.02)] for x in(-L,L)],(.09,.03,.02))
    for e in(-1,1): pole_(k,e*(L+.02),0,-.3,top+.25,.075); rope(k,sag((e*L,0,top),(e*(L+2.2),0,0),.08,6),.022,strands=1); beam(k,(e*(L+2.3),0,-.3),(e*(L+2.1),0,.3),.08,.08,"Spar")
    for s in(1,-1):
        for j in range(5): x=-L+.1+(2*L-.2)*j/4; e=Vector((x,s*Wd*1.12,wall-.19)); g=Vector((x+.1,s*(Wd+1.5),-.05)); rope(k,[e,g],.02,strands=1); beam(k,g+Vector((0,s*.1,-.3)),g+Vector((0,-s*.06,.26)),.08,.08,"Spar")
    c.save("SM_Lm_TentC",slot="Tent"); k.save("SM_Lm_TentCRig",rays=8,dist=.4,ground=True,sharp=45)
    shot("tents",[((3,-14,1),(0,0,2.5),32),((-9,-9,3),(0,0,2.),32)])
@piece
def Press():
    """seven metres tall, feet at z 0. the spout faces -y"""
    k=K(110); r=k.r; k.moss=.35; A,B="Press","PressPale"
    for i in range(3): k.block(1.38,2.9,.52,(-1.38+1.38*i,0,-.12),slot="Old",bev=.03,bite=2)
    k.lathe([(1.42,.40),(1.46,.46),(1.46,.56),(1.34,.56),(1.32,.47),(.2,.45)],36,slot="Pale",moss=.3); k.lathe([(1.31,.475),(.1,.476)],30,slot="Stain",moss=0,cap=False)
    k.prism([(-.20,.0),(.20,0),(.16,.16),(.09,.16),(.09,.07),(-.09,.07),(-.09,.16),(-.16,.16)],.85,(0,-1.72,.40),slot="Pale",moss=.2)
    for s in(1,-1):
        beam(k,(s*1.95,0,-.7),(s*1.95,0,6.35),.52,.56,A,bev=.05,wear=2,cuts=9); beam(k,(s*1.95,-1.5,.12),(s*1.95,1.5,.12),.44,.34,A,bev=.04); [beam(k,(s*1.95,q*1.3,.25),(s*1.95,q*.2,2.3),.22,.24,A,up=(1,0,0)) for q in(1,-1)]
        for z in(.75,4.55,5.95): k.plain(.60,.64,.10,(s*1.95,0,z),slot="Iron",moss=.5); nails(k,[(s*1.95+q*.2,-.33,z+.05) for q in(-1,1)],.035,n=(0,-1,0),h=.03)
        beam(k,(s*1.75,.0,4.55),(s*.95,0,5.35),.20,.24,B,up=(0,1,0))
    beam(k,(-2.75,0,5.72),(2.75,0,5.72),.72,.78,A,bev=.06,wear=3,cuts=6); beam(k,(-2.35,0,6.30),(2.35,0,6.30),.50,.34,B,bev=.04,wear=2); k.lathe([(.46,5.26),(.50,5.30),(.50,5.36),(.42,5.38)],18,slot="Iron")
    # the screw: a square thread wound round a tapering post
    k.lathe([(.225,2.75),(.225,7.05),(.26,7.08),(.26,7.22),(.15,7.35)],20,slot=B); bm=bmesh.new(); R=[]; n=22*20
    for i in range(n+1): a=i/20*2*pi; z=2.95+4.0*i/n; R.append([bm.verts.new((q*math.cos(a),q*math.sin(a),z+dz)) for q,dz in((.21,-.075),(.325,-.045),(.325,.03),(.21,.055))])
    for a,b in zip(R,R[1:]):
        for j in range(3): bm.faces.new((a[j],a[j+1],b[j+1],b[j]))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); k.add(bm,B,moss=0)
    k.lathe([(.30,2.28),(.42,2.32),(.44,2.5),(.44,2.78),(.36,2.86)],8,slot=A); k.lathe([(.455,2.36),(.47,2.38),(.47,2.44),(.455,2.46)],16,slot="Iron")
    for rz,L in((22,2.6),(112,2.3)): c,s=math.cos(math.radians(rz)),math.sin(math.radians(rz)); beam(k,(-c*L*.85,-s*L*.85,2.62),(c*L,s*L,2.64),.13,.13,B,bev=.045,cuts=5)
    for i in range(6): x=-.80+.32*i; w=math.sqrt(1.0-x*x); beam(k,(x,-w,1.98),(x,w,1.98),.31,.14,B,wear=1)                                      # plate
    for y in(-.42,.42): beam(k,(-.88,y,2.14),(.88,y,2.14),.24,.20,A)
    for i in range(30):
        a=i/30*2*pi; c,s=math.cos(a),math.sin(a)
        if i==19: continue
        beam(k,(1.08*c,1.08*s,.50),(1.10*c+r.uniform(-.01,.01),1.10*s,1.78+r.uniform(-.03,.05)),.165,.055,"PressPale" if i%7 else A,up=(c,s,0),wear=1,cuts=2)
    for z in(.72,1.16,1.60): k.lathe([(1.125,-.045),(1.15,-.045),(1.15,.045),(1.125,.045)],36,(0,0,z),slot="Iron",cap=False)
    c=Clay((-1.1,-1.1,1.2),(1.1,1.1,1.95),.05); c.ell((0,0,1.45),(1.0,1.0,.38),(0,0,0),.05); [c.ell((q*math.cos(a),q*math.sin(a),1.72+.06*r.random()),(.10,.10,.09),(0,0,0),.03) for q,a in[(r.uniform(0,.9),r.uniform(0,6.28)) for _ in range(70)]]; k.add(c.out(0,9000),"Stain",moss=0)
    # tub under the spout, two jars waiting, a ladder
    for i in range(18): a=i/18*2*pi; beam(k,(.52*math.cos(a),-2.5+.52*math.sin(a),-.1),(.62*math.cos(a),-2.5+.62*math.sin(a),.66),.19,.05,A if i%5 else B,up=(math.cos(a),math.sin(a),0),wear=0,cuts=2)
    for z,q in((.12,.575),(.48,.625)): k.lathe([(q,-.03),(q+.02,-.03),(q+.025,.03),(q+.005,.03)],24,(0,-2.5,z),slot="Iron",cap=False)
    k.lathe([(.57,.48),(.3,.485),(.05,.49)],24,(0,-2.5,0),slot="Stain",moss=0); k.lathe([(.035,.0),(.05,-.25)],7,(0,-2.16,.52),slot="Stain",moss=0)
    for x,y,s in((1.15,-2.35,1.),(1.75,-2.0,.82)): k.lathe([(.12*s,-.05),(.16*s,0),(.30*s,.28*s),(.34*s,.55*s),(.26*s,.80*s),(.13*s,.92*s),(.12*s,1.02*s),(.17*s,1.08*s),(.13*s,1.09*s),(.08*s,.95*s)],20,(x,y,0),slot="Terra")
    for s in(1,-1): beam(k,(-2.9+s*.05,-1.0+s*.24,-.2),(-2.05,-.1+s*.20,5.4),.07,.09,"PolePale",cuts=5)
    for i in range(12): t=(i+.7)/12.5; p=Vector((-2.9,-1.0,-.2)).lerp(Vector((-2.05,-.1,5.4)),t); k.tube([p+Vector((0,-.24,0)),p+Vector((0,.24,0))],.025,6,"PolePale")
    k.save("SM_Lm_Press",rays=10,dist=.7,ground=True,sharp=34); shot("press",[((-6,-12,1.6),(0,0,3.6),32),((8,-7,4),(0,0,3.3),32)])
def crystal(c,p,d,L,R,r,seed):
    """a six-sided spar with a slanting point. squares in the colour undo the cloth packing"""
    p=Vector(p); d=Vector(d).normalized(); x=d.orthogonal().normalized(); x=Matrix.Rotation(r.uniform(0,1),3,d)@x; y=d.cross(x); rad=[r.uniform(.72,1.15) for _ in range(6)]; tip=d*L+x*r.uniform(-.25,.25)*R+y*r.uniform(-.25,.25)*R; b=r.random(); lv=[(-.12,.85),(.18,1.),(.42,.98),(.64,.92),(.80,.84)]; P=[]
    for t,w in lv: P.append([p+d*L*(t+(.05*math.sin(j*2+seed) if t>.7 else 0))+(x*math.cos(j*pi/3)+y*math.sin(j*pi/3))*R*w*rad[j] for j in range(6)])
    P.append([p+tip*1.0+(x*math.cos(j*pi/3)+y*math.sin(j*pi/3))*R*.06 for j in range(6)]); T=[max(0,t) for t,_ in lv]+[1.]
    c.sheet(P,lambda i,j:(((T[i]+T[i+1])/2)**2,0,b*b),close=True,shade=lambda i,j:0); c.sheet([P[-1][:],[P[-1][0]]*6],(1,0,b*b),shade=lambda i,j:0)
@piece
def Crystals():
    """they stand out of a wall whose face is y=0, towards +y. ABC small and flat to the wall, D a big standing group for the lips"""
    for nm,sd in(("A",1),("B",2),("C",3),("D",4)):
        c=C_(120+sd); r=c.r; k=K(120+sd); big=nm=="D"; n={"A":13,"B":17,"C":9,"D":15}[nm]; kr=k.r
        if not big:
            u0={"A":(1,.35),"B":(1,-.12),"C":(.25,1)}[nm]; Lx={"A":1.5,"B":2.2,"C":.9}[nm]
            for i in range(n):
                t=(i+r.uniform(-.3,.3))/(n-1)*2-1; w=1-.50*abs(t); q=Vector((u0[0]*Lx*t+r.uniform(-.16,.16),-.10,u0[1]*Lx*t+r.uniform(-.18,.18))); a=r.uniform(-1.3,1.3); L=r.uniform(.45,1.0)*w*(1.35 if i%4==0 else .85); d=Vector((a+u0[0]*.6*(1 if t>0 else -1),r.uniform(.22,.42),r.uniform(-.7,1.1))); d=d.normalized()
                if d.y*L>.42: d.y=.42/L
                crystal(c,q,d,L,L*r.uniform(.13,.19)+.02,r,i); k.block(.42*w+.1,.34,.30*w+.08,(q.x+kr.uniform(-.1,.1),-.16,q.z+kr.uniform(-.08,.08)),rz=kr.uniform(-25,25),ry=kr.uniform(0,180),rx=kr.uniform(-20,20),slot="Rock",base=False,bev=.03,chips=3,bite=0,warp=.07)
        else:
            for i in range(n): a=i/n*2*pi*1.0+r.uniform(-.2,.2); q=.15+.55*r.random(); tilt=.25+.55*q; L=r.uniform(1.0,1.7)*(1.65-1.0*q) if i else 2.9; crystal(c,(q*math.cos(a),q*math.sin(a),-.15),(tilt*math.cos(a),tilt*math.sin(a),1),L if i else 2.9,L*r.uniform(.11,.15) if i else .36,r,i)
            for i in range(11): a=i/11*2*pi; s=kr.uniform(.45,.8); k.block(s*1.2,s,s*.8,(.95*math.cos(a),.95*math.sin(a),-.02),rz=math.degrees(a)+90,rx=kr.uniform(-25,25),slot="Rock",base=False,bev=.04,chips=3,bite=0,warp=.08)
        c.save("SM_Lm_Crystal"+nm,slot="Crystal",sharp=1); k.save("SM_Lm_CrystalRock"+nm,rays=8,dist=.4,ground=False,sharp=26)
@piece
def Pipes():
    """where they are: three broken pipes in the wall at x 49.5"""
    k=K(130); r=k.r; k.moss=.6; c=C_(131); X=49.5
    for y,z,R,out_,br in((-9.7,1.05,.42,.50,(.4,.5)),(-7.9,1.75,.60,.62,(-.5,.35)),(-5.9,1.25,.46,.40,(.2,-.6))):
        s=K(int(-y*10)); 
        k.lathe([(R*.80,-1.6),(R,-1.6),(R,out_-.42),(R*1.13,out_-.38),(R*1.15,out_-.20),(R*1.02,out_-.16),(R,out_+.18),(R*.80,out_+.18),(R*.78,-1.55)],26,(X,y,z),ry=90,slot="Clay",cap=False,breaks=[((0,0,out_+.02),(br[0],br[1],.95)),((R*.5,-R*.5*math.copysign(1,br[1]),out_+.10),(.9,-.9*math.copysign(1,br[1]),1.1))],moss=.7)
        k.lathe([(R*.79,-.3),(.02,-.3)],20,(X,y,z),ry=90,slot="Dark",cap=False,moss=0)
        for j in range(9):                                                                                   # stones packed round it
            a=(j+.5)/9*2*pi; k.block(.50,.42,.36,(X-.08,y+(R+.30)*math.cos(a),z+(R+.30)*math.sin(a)),rx=math.degrees(a)+90,rz=0,slot="Old",base=False,moss=.7,chips=2)
        h=z-gz(X+.7,y)-.05; w=R*.62; zb=z-R*.62; Q=[]; n=12
        for i in range(n+1): t=i/n; T=math.sqrt(2*max(.01,h)/9.8)*t*1.0; x=X+out_-.45+(0 if i==0 else 0)+(.45+1.05*T); zz=zb+.05-4.9*max(0,T-.02)**2; Q.append([(x+.10*math.cos(q/10*pi)*.0-(.10*(2*q/10-1)**2),y+(q/10*2-1)*w*(1-.22*t)+.02*math.sin(q*3+i),zz+(.16*R*(2*q/10-1)**2*(1-t)) ) for q in range(11)])
        c.sheet(Q,lambda i,q:(.2+.8*i/n,0,0),uv=lambda i,q:(q*.12,i/n*h*.8)); c.sheet([[ (p[0]-.10,p[1],p[2]-.06) for p in row] for row in Q],lambda i,q:(.2+.6*i/n,0,0),uv=lambda i,q:(q*.12+.5,i/n*h*.8))
        g=gz(X+.7,y); ex_=Q[-1][5][0]
        for q in range(2): c.sheet([[(ex_+(.16+.34*v+.12*q)*math.cos(a)*1.15,y+(.20+.42*v+.12*q)*math.sin(a),g+.06+.10*math.sin(v*pi)*(1-q*.5)) for a in np.linspace(0,2*pi,18)] for v in(0,.5,1)],(1,0,0),uv=lambda i,j:(j*.2,i*.4+q))
    k.save("SM_Lm_Pipes",rays=8,dist=.5,ground=False,sharp=34); c.save("SM_Lm_PipeWater",slot="Pour")
@piece
def Wreck():
    """boards and broken oars washed up; flat things, under 30 cm"""
    k=K(140); r=k.r; k.moss=.1
    for i in range(6): a=r.uniform(-25,25); p=Vector((r.uniform(-.8,.8),r.uniform(-.6,.6),.05+.045*i)); d=R_(a)@Vector((r.uniform(.6,1.3),0,0)); beam(k,p-d,p+d+Vector((0,0,r.uniform(-.02,.05))),r.uniform(.2,.3),.045,r.choice(["Hull","PolePale","Hull","BlueWood"]),wear=3)
    k.save("SM_Lm_BoardsA",rays=8,dist=.3)
    k=K(141); r=k.r; k.moss=.1; beam(k,(-1.9,0,.06),(.9,.12,.09),.10,.10,"PolePale",bev=.03,wear=0,cuts=5); beam(k,(-2.5,-.02,.06),(-1.4,.0,.06),.32,.05,"PolePale",wear=2); beam(k,(1.1,.5,.06),(2.2,.05,.06),.10,.10,"PolePale",bev=.03,wear=3); beam(k,(-.8,.55,.04),(.5,.75,.05),.28,.05,"Hull",wear=3); k.save("SM_Lm_OarsA",rays=8,dist=.3)
    k=K(142); coil(k,(0,0,0),.42,.045,5); rope(k,bez([(.40,.1,.05),(.8,.5,.04),(1.3,.2,.04),(1.7,.6,.04)],8),.045,strands=1); k.save("SM_Lm_Coil",rays=8,dist=.3)
    k=K(143); r=k.r; k.moss=.0; c=Clay((-2.2,-1.1,-.25),(2.4,1.3,.6),.03); c.line([(-2,0,.02),(-.9,.12,.12),(.3,-.05,.10),(1.6,.25,.05),(2.2,.6,.06)],[.10,.17,.20,.13,.03],.05); c.line([(.1,0,.1),(.6,-.45,.16),(1.0,-.85,.22)],[.12,.07,.02],.08); c.line([(-1.2,.1,.1),(-1.5,.6,.14),(-1.35,1.0,.12)],[.10,.06,.02],.08); c.line([(1.0,.12,.1),(1.2,-.1,.26)],[.08,.03],.06); c.rough(.012,.3,3); k.add(c.out(1,12000),"PolePale",uvax=0); k.save("SM_Lm_Drift",rays=8,dist=.3,sharp=50)
main()
