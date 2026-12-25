"""the ship at Landing"""
import sys; sys.path[:0]=[r"C:\BattleOfGods\Art\map"]; from lma_lib import *
SHIP=X_((-1.2,-104,7.85),96,0,0)@X_((0,0,0),0,-6,3.2)   # bow +x, port +y ; rolled to starboard, nose down over the lip
X0,X1=-12.5,10.
def hull(s,t,off=0.):
    s=min(max(s,0),1); B=3.05*(1-abs(2*s-1)**2.5)**.72; S=2.6+2.9*max(0,(s-.5)*2)**2.6+3.5*max(0,(.5-s)*2)**2.4; Kz=2.2*max(0,(s-.80)/.20)**2+2.7*max(0,(.18-s)/.18)**2; a=t*pi/2; return Vector((X0+(X1-X0)*s+(1.5*max(0,(s-.8)/.2)**2*t),B*math.sin(a)**.72,Kz+(S-Kz)*(1-math.cos(a))**.88))
def hn(s,t):
    a,b=hull(s-.01,t),hull(s+.01,t); c,d=hull(s,max(.02,t-.03)),hull(s,min(1,t+.03)); n=(b-a).cross(d-c); return (n if n.y>0 else -n).normalized()
@piece
def Ship():
    k=K(3); r=k.r; k.moss=.12; k.push(SHIP); NS=11; T=[0.10+.90*(j/NS)**1.05 for j in range(NS+1)]
    for sd in(1,-1):
        for j in range(NS):
            br=sorted([r.uniform(.18,.34),r.uniform(.42,.58),r.uniform(.68,.82)]); E=[0.012]+br+[.988]
            for e0,e1 in zip(E,E[1:]):
                if (sd==1 and j in(4,5) and .55<(e0+e1)/2<.95) or (sd==-1 and j==3 and .3<(e0+e1)/2<.62): 
                    if sd==1 and j==4: e1=e0+(e1-e0)*.35
                    elif sd==-1: e0=e1-(e1-e0)*.3
                    else: continue
                n=max(4,int((e1-e0)*34)); bm=bmesh.new(); R=[]; sp=r.uniform(0,.05) if r.random()<.16 else 0; e_=r.choice([0,1])
                for i in range(n+1):
                    s=e0+(e1-e0)*(i/n)+(.0016 if i==0 else -.0016 if i==n else 0); q=[]; pr=sp*max(0,(abs(i/n-e_)*-1+.35)/.35)
                    for t,o in((T[j]+.003,.075),(T[j+1]+.002,.035),(T[j+1]+.002,-.03),(T[j]+.003,.01)): p=hull(s,t)+hn(s,min(.98,t))*(o+pr); q.append(bm.verts.new((p.x,p.y*sd,p.z)))
                    R.append(q)
                for a,b in zip(R,R[1:]):
                    for i in range(4): bm.faces.new((a[i],a[(i+1)%4],b[(i+1)%4],b[i]))
                bm.faces.new(R[0][::-1]); bm.faces.new(R[-1]); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); arris(bm,.012,40); k.add(bm,"BlueWood" if j==NS-1 else "WhiteWood" if j==NS-2 else "Hull",uvax=0,moss=.35 if j<4 else .1)
                if j<NS-2:
                    for i in range(1,n,2): s=e0+(e1-e0)*(i/n); p=hull(s,(T[j]+T[j+1])/2)+hn(s,T[j]+.03)*.062; nn=hn(s,T[j]+.03); nails(k,[(p.x,p.y*sd,p.z)],.026,"Iron",(nn.x,nn.y*sd,nn.z))
        for i in range(19):                                                                  # frames
            s=.06+.88*i/18; P=[hull(s,t)-hn(s,t)*.10 for t in np.linspace(.08,1.0,9)]; k.tube([(p.x,p.y*sd,p.z+(.10 if q==8 else 0)) for q,p in enumerate(P)],.075,4,"Spar")
        P=[hull(s,1.)+Vector((0,-.02,.05)) for s in np.linspace(.02,.985,30)]                    # rail
        for a,b in zip(P,P[1:]): beam(k,(a.x,a.y*sd,a.z),(b.x,b.y*sd,b.z),.20,.11,"Spar",bev=.02,wear=0,cuts=1,wob=0)
        for i in range(6): s=.26+.10*i; p=hull(s,.97); nn=hn(s,.9); k.push(Matrix.Translation(Vector((p.x,(p.y+.05)*sd,p.z-.28)))@Vector((nn.x,nn.y*sd,nn.z)).to_track_quat('Z','Y').to_matrix().to_4x4()); k.lathe([(.17,-.02),(.17,.05),(.11,.05),(.10,-.02)],12,slot="Iron",moss=0); k.pop()
        # the painted eye
        s,t=.905,.70; p=hull(s,t); nn=hn(s,t); nn=Vector((nn.x,nn.y*sd,nn.z)); tx_=(hull(s+.02,t)-hull(s-.02,t)); tx_=Vector((tx_.x,tx_.y*sd,tx_.z)).normalized(); ty=nn.cross(tx_).normalized(); ty=ty if ty.z>0 else -ty; F=lambda u,v,h: Vector((p.x,p.y*sd,p.z))+tx_*u+ty*v+nn*h
        def disc(poly,h0,h1,slot):
            bm=bmesh.new(); a=[bm.verts.new(F(u,v,h0)) for u,v in poly]; b=[bm.verts.new(F(u,v,h1)) for u,v in poly]; bm.faces.new(a); bm.faces.new(b)
            for i in range(len(a)): bm.faces.new((a[i],a[(i+1)%len(a)],b[(i+1)%len(a)],b[i]))
            bmesh.ops.recalc_face_normals(bm,faces=bm.faces); k.add(bm,slot,moss=0)
        alm=lambda w,h: [(w*math.cos(a)*(1+.12*math.cos(a)),h*math.copysign(abs(math.sin(a))**1.25,math.sin(a))+.05*math.cos(a)) for a in np.linspace(0,2*pi,28,endpoint=False)]; cir=lambda R,cx=0: [(cx+R*math.cos(a),R*math.sin(a)) for a in np.linspace(0,2*pi,24,endpoint=False)]
        disc(alm(1.02,.60),-.35,.135,"Dark"); disc(alm(.90,.48),-.3,.16,"EyeWhite"); disc(cir(.40,.05),-.3,.185,"BlueWood"); disc(cir(.20,.05),-.3,.21,"Dark")
        disc([(u,v+.78+.16*math.cos(u*1.3)) for u,v in [(-1.0,-.07),(1.05,-.03),(1.15,.04),(0,.10),(-1.0,.06)]],-.3,.15,"OchreWood")
    # keel, stem, stern
    beam(k,(-9.4,0,-.12),(6.2,0,-.12),.26,.42,"Hull",cuts=8,wear=0)
    ST=bez([(5.8,0,-.1),(8.2,0,.55),(10.1,0,2.4),(11.5,0,4.9),(12.3,0,6.7)],7); n=len(ST)
    for i in range(n-1): u=i/n; w=.34+.62*max(0,u-.45); beam(k,ST[i],ST[i+1]+(ST[i+1]-ST[i])*.03,w,.62+1.05*max(0,u-.45),"Hull" if i<n*.55 else "BlueWood",bev=.04,wear=0,cuts=1,wob=0,up=(0,1,0),roll=90)
    for i in(9,12,15,18,21): p=ST[min(i,n-2)]; d=(ST[min(i+1,n-1)]-ST[min(i,n-2)]).normalized(); u=i/n; beam(k,p-d*.06,p+d*.06,.46+.62*max(0,u-.45),.74+1.05*max(0,u-.45),"Gold",bev=.02,wear=0,cuts=1,wob=0,up=(0,1,0),roll=90)
    TS=bez([(-9.,0,-.1),(-11.4,0,.8),(-12.9,0,3.0),(-13.4,0,5.4),(-12.6,0,7.4),(-11.,0,8.3)],7); n2=len(TS)
    for i in range(n2-1): beam(k,TS[i],TS[i+1]+(TS[i+1]-TS[i])*.03,.30,.60-.25*i/n2,"Hull" if i<n2*.6 else "BlueWood",bev=.04,wear=0,cuts=1,wob=0,up=(0,1,0),roll=90)
    for a,L in((8,2.0),(26,2.3),(44,2.3),(64,1.9)):                                                   # the fan at the stern
        P=[Vector((-11.6-.25*q+math.cos(math.radians(a+q*26))*L*q*.62,.0,7.75+math.sin(math.radians(a+q*26))*L*q*.8)) for q in np.linspace(0,1,8)]
        for i in range(7): beam(k,P[i],P[i+1],.12,.34*(1-.45*i/7),"BlueWood" if a in(8,44) else "WhiteWood",bev=.03,wear=0,cuts=1,wob=0,up=(0,1,0),roll=90)
    # deck, benches, mast step
    for i in range(9):
        y=-2.0+i*.5
        for a,b in((-9.5,-3.2),(-3.1,2.9),(3.0,7.6)):
            lim=lambda x: hull((x-X0)/(X1-X0),.8).y-.25; aa,bb=a,b
            while abs(y)>lim(aa) and aa<bb: aa+=.3
            while abs(y)>lim(bb) and bb>aa: bb-=.3
            if bb-aa>.8 and r.random()>.06: beam(k,(aa,y,1.45),(bb,y,1.45+r.uniform(-.01,.01)),.47,.07,"Deck",bev=.012,cuts=4)
    for x in(-7,-4.6,-2.2,3.2,5.4): w=hull((x-X0)/(X1-X0),.92).y; beam(k,(x,-w,2.25),(x,w,2.25),.42,.10,"Spar")
    MB=Vector((.9,0,.4)); MT=Vector((.55,0,14.6)); beam(k,MB,MT,.46,.46,"Spar",bev=.12,taper=.52,cuts=10,wob=.02,wear=0); beam(k,(.9,-.45,1.5),(.9,.45,1.5),1.5,.45,"Hull",bev=.05)
    for z in(3.5,6.2,9.,11.6): t=(z-.4)/14.2; c=MB.lerp(MT,t); [rope(k,[(c.x+(.27-.11*t)*math.cos(a),c.y+(.27-.11*t)*math.sin(a),z+a*.008+q*.05) for a in np.linspace(0,6.6,16)],.028,strands=1) for q in range(4)]
    k.lathe([(.16,0),(.30,.05),(.33,.16),(.24,.30),(.10,.38),(.02,.62)],14,MT,slot="Gold",moss=0)
    # yard, turned to the wind
    YC=Vector((1.02,0,12.6)); yd=Vector((math.sin(math.radians(-14)),math.cos(math.radians(-14)),.05)).normalized(); YA,YB=YC-yd*6.9,YC+yd*6.9
    beam(k,YC,YA,.27,.27,"Spar",bev=.07,taper=.5,cuts=6,wear=0); beam(k,YC,YB,.27,.27,"Spar",bev=.07,taper=.5,cuts=6,wear=0); rope(k,[YC+Vector((.30*math.cos(a),.36*math.sin(a),.05*math.sin(3*a))) for a in np.linspace(0,12.6,30)],.035,strands=1)
    # rigging
    rope(k,sag(MT-Vector((0,0,.5)),ST[-4],.35),.045); rope(k,sag(MT-Vector((0,0,.5)),TS[-6],.5),.045)
    for sd in(1,-1):
        for x in(-1.6,-.4,2.3): s=(x-X0)/(X1-X0); p=hull(s,1.); e=Vector((x,(p.y+.02)*sd,p.z)); rope(k,sag(MT-Vector((0,0,1.1)),e+Vector((0,0,.9)),.08),.036); k.lathe([(.11,-.05),(.14,0),(.11,.05)],10,e+Vector((0,0,.86)),slot="Hull",moss=0,rx=90); rope(k,[e+Vector((0,0,.80)),e],.03,strands=1)
        rope(k,sag(MT-Vector((0,0,.9)),YC+yd*6.3*sd,.15),.028); rope(k,sag(YC+yd*6.7*sd,Vector((-7.5,2.0*sd,4.0)),.9),.030)
    # oars: some whole, some snapped
    for sd in(1,-1):
        for i in range(6):
            s=.26+.10*i; p=hull(s,.97); a=Vector((p.x,(p.y+.05)*sd,p.z-.28)); L=r.choice([5.6,5.4,2.4,1.6,5.5]); d=Vector((r.uniform(-.55,-.1),sd*.80,-.62 if L>3 else r.uniform(-.4,.05))).normalized(); a2=a-d*1.3; b=a+d*L
            if SHIP@b and (SHIP@b).z<gz((SHIP@b).x,(SHIP@b).y)-.2: b=a+d*max(1.4,L*((SHIP@a).z-gz((SHIP@b).x,(SHIP@b).y)+.15)/((SHIP@a).z-(SHIP@b).z))
            beam(k,a2,b,.10,.10,"PolePale",bev=.03,cuts=6,wear=0)
            if L>5: beam(k,b-d*1.2,b+d*.1,.30,.05,"PolePale",bev=.015,cuts=3,wear=2)
    beam(k,(-10.6,-1.9,5.4),(-12.6,-2.6,-.2),.13,.13,"PolePale",bev=.04,cuts=4,wear=0); beam(k,(-12.0,-2.4,1.5),(-12.9,-2.7,-1.0),.62,.07,"Hull",bev=.02,cuts=3); rope(k,[(-10.9+.17*math.cos(a),-2.0+.2*math.sin(a),4.4+a*.03) for a in np.linspace(0,18,40)],.03,strands=1)
    coil(k,(6.3,.7,1.5),.42,.04); coil(k,(-6.,-1.0,1.5),.38,.04)
    # the ram
    S_=9.6; M=X_((12.95,0,7.15),0,0,-6)@Matrix.Scale(S_,4)@R_(180)@Matrix.Translation(Vector((.37,0,-.255)))
    bm=scan("ram",cuts=[((-.33,0,.16),(.42,0,-1))]); H=[];F=[]
    for f in bm.faces: c=f.calc_center_median(); H.append(abs(c.y)>.062 and (c.x+.315)**2+(c.z-.41)**2<.092**2)
    b2=bm.copy(); bm.faces.ensure_lookup_table(); b2.faces.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[f for f,h in zip(bm.faces[:],H) if h],context='FACES'); bmesh.ops.delete(b2,geom=[f for f,h in zip(b2.faces[:],H) if not h],context='FACES')
    for b,sl in((bm,"WhiteWood"),(b2,"Gold")): bmesh.ops.transform(b,matrix=M,verts=b.verts); k.add(b,sl,uvax=2,moss=0)
    c0=M@Vector((-.315,0,.185)); dn=(M.to_3x3()@Vector((-.42,0,1))).normalized(); ax=dn.cross(Vector((0,1,0))).normalized()
    for q in range(4): c=c0+dn*(.02+.15*q); rope(k,[c+ax*(.80-.02*q)*math.cos(a)+Vector((0,(.66-.02*q)*math.sin(a),0)) for a in np.linspace(0,2*pi,34)],.085,strands=2)
    k.pop(); ob=k.save("SM_Lm_Ship",rays=10,dist=1.2,ground=False,sharp=34)
    # ---- the sail
    c=C_(4); c.M=SHIP; BL,CR=(.040,.135,.36),(.82,.75,.58); R,C=30,54; W=12.6; Hh=8.6; P=[]
    foot=[.0+.35*math.sin(q*.5)*(q%3==0)-(.9 if 38<q<44 else 0)-(1.7 if q in(40,41) else 0) for q in range(C+1)]
    for i in range(R+1):
        v=i/R; row=[]
        for j in range(C+1):
            u=j/C*2-1; b=math.sin(v*pi*.80)**.8*(1-abs(u)**2.6)*2.5; w=W/2*(1-.07*math.sin(v*pi)); h=Hh*(1-.05*(1-abs(u))) ; hang=.16*abs(math.sin(u*pi*6))*(1-v)**6; z=YC.z-.18-hang-v*(h-0)-foot[j]*-1*0+v**8*foot[j]*-1; row.append(YC+yd*(u*w)+Vector((.10+b,0,0))+Vector((0,0,z-YC.z))+Vector((.05*math.sin(u*40)*math.sin(v*pi),0,0)))
        P.append(row)
    c.sheet(P,lambda i,j:(BL if (j//6)%2==0 else CR) if not (i==R-1 and 38<=j<=44) else None,uv=lambda i,j:(j/C*4,i/R*3),sway=lambda i,j:.55*math.sin(i/R*pi*.62)*(1-abs(j/C*2-1)**3*.7))
    for z in(.36,.62):                                                                        # reef points
        for j in range(3,C,6): i=int(z*R); a=P[i][j]; c.strip(a+Vector((.05,0,0)),.65,.045,(.70,.62,.44),n=4,across=(0,1,0),sway=.3,base=.45)
    c.sheet([[P[1][30]+Vector((.03,0,0)),P[1][33]+Vector((.03,0,0))],[P[8][30]+Vector((.05,0,0)),P[8][33]+Vector((.05,0,0))]],(.66,.58,.42),sway=.12)   # an old patch
    c.strip(MT+Vector((0,0,.45)),3.6,.55,(.70,.42,.07),dirv=(.35,.8,-.12),across=(0,0,1),n=14,sway=1.2,tail=1)
    c.save("SM_Lm_ShipSail")
    shot("ship",[((0,-66,3.0),(0,-100,12),32),((-17,-84,2.2),(0,-101,12),30),((14,-80,2.5),(-1,-99,12),30),((-26,-100,16),(0,-103,12),30)])
main()
