"""Barrow: walls set into the banks (each area its own way of laying stone), the Landing stair, sunk paving, standing stones, mosaics, signs, benches, the small things people left"""
import sys; sys.path[:0]=[r"C:\BattleOfGods\Art\map"]; from stone_arch import *
import stone_arch as SA; from stone_arch import _CV,_C,_RR; import stone_cover as SC; noise=SA.noise; AR.clear(); ZN=_CV["zone"]; NMS=[str(q) for q in _CV["names"]]; FL=_CV["floor"]
class Line:
    def __init__(s,e): s.p,s.n,s.h=np.array(e["p"]),np.array(e["n"]),np.array(e["h"]); s.L=(len(s.p)-1)*.25; s.t=np.arange(len(s.p))*.25; s.top=np.array(e["top"])
    def at(s,t,off=0,z=0): f=lambda a: float(np.interp(t,s.t,a)); n=np.array([f(s.n[:,0]),f(s.n[:,1])]); n/=max(1e-6,np.hypot(*n)); return (f(s.p[:,0])+n[0]*off,f(s.p[:,1])+n[1]*off,f(s.h)+z)
def lines_of(z,mn=3.): return [Line(e) for e in ED["edges"] if e["zone"]==z and len(e["p"])*.25>mn]
def hgt(t,sd,h0,gap=.32):
    """how high the wall still stands here: it swells, sinks and has fallen in places"""
    a=noise.noise(Vector((t*.16,sd,0)))*1.5; b=noise.noise(Vector((t*.55,sd,5)))*.5; return max(0,h0*(1+.45*a+.3*b)) if a>-gap else 0
def course(k,l,sd,h0,ch,lw,slot="Stone",dep=.5,face=.10,lean=.10,bev=.03,big=1.3,chips=None,cap=None,gap=.32,skip=None,row0=.35,warp=.02):
    """stones laid in rows along a bank"""
    z=-row0; row=0
    while z<h0*1.9:
        c=ch*k.u(.88,1.12); t=.05-(k.u(0,.5) if row%2 else 0)
        while t<l.L-.05:
            d=k.u(*lw); a,b=max(.02,t),min(l.L-.02,t+d); m=(a+b)/2; H=hgt(m,sd,h0,gap); t+=d
            if b-a<.14 or z+c*.6>H or (skip and skip(m)): continue
            last=z+c*1.6>H; o=face-lean*max(0,z)+k.u(-.05,.03)-.10*max(0,noise.noise(Vector((m*.3,sd,9)))); s0=k.u(.004,.02); zz=lambda q,h: l.at(q,0)[2]+h
            Q=[l.at(a+s0,o),l.at(b-s0,o),l.at(b-s0,o-dep-(.1*k.u(0,1))),l.at(a+s0,o-dep)]; j0,j1=z+s0*.5,z+c-s0*.5+(k.u(-.04,.03) if last else 0); hx(k,[(q[0],q[1],q[2]+j0) for q in Q]+[(q[0],q[1],q[2]+j1) for q in Q],(cap if last and cap else slot),bev=bev,big=big,warp=warp,step=1.2,**({} if chips is None else dict(chips=chips)))
        z+=c; row+=1
def fallen(k,l,sd,n,s=(.10,.24),slot="Stone"):
    for _ in range(n): t=k.u(.3,l.L-.3); x,y,z=l.at(t,k.u(.12,.55)); q=k.u(*s); boulder(k,q*k.u(1,1.5),q*k.u(.9,1.3),q*.8,(x,y,z+q*.16),rz=k.u(0,360),sub=2,facet=2,slot=slot)
def cobble(k,l,sd,h0,r0,rows=3,slot="Stone",gap=.3):
    """round field stones, the big ones at the foot"""
    z=-.12
    for row in range(rows):
        r=r0*(1-.16*row); t=.1+k.u(0,.4)
        while t<l.L-.1:
            d=r*k.u(1.0,1.5); H=hgt(t+d/2,sd,h0,gap); 
            if z+r*.5<H: x,y,zz=l.at(t+d/2,-.18-.07*row+k.u(-.04,.03)); nx,ny,_=np.array(l.at(t+d/2,1))-np.array(l.at(t+d/2,0)); boulder(k,r*1.15,d*1.12,r*k.u(.92,1.1),(x,y,zz+z+r/2),rz=math.degrees(math.atan2(ny,nx)),rx=k.u(-8,8),ry=k.u(-8,8),facet=k.r.choice([1,2,3]),slot=slot,lump=.12)
            t+=d
        z+=r*.80
@arch
def EdgeSouth(k):
    for i,l in enumerate(lines_of("Meadow")): cobble(k,l,i*7+1,1.25,.46,4); fallen(k,l,i,7)
    for i,l in enumerate(lines_of("Orchard")): course(k,l,i*7+40,.85,.30,(.45,.95),slot="Pale",cap="Pale",lean=.06,bev=.05,gap=.2); fallen(k,l,i,5,slot="Pale")
    for i,l in enumerate(lines_of("Trellis")): course(k,l,i*7+60,1.15,.17,(.28,.55),slot="Brick",dep=.4,bev=.016,lean=.05,big=.8,cap="Stone",gap=.25); fallen(k,l,i,8,(.08,.16),"Brick")
    done(k,"EdgeSouth",rays=6)
@arch
def EdgeMid(k):
    for i,l in enumerate(lines_of("Basin")): course(k,l,i*7+3,1.0,.42,(.7,1.5),lean=.06,bev=.035,cap="Old",gap=.15); fallen(k,l,i,5)
    for i,l in enumerate(lines_of("Elbow")):                              # dressed wall with a jade band over it
        course(k,l,i*7+5,1.05,.38,(.8,1.4),lean=.0,bev=.03,gap=9,dep=.55); t=.2
        while t<l.L-.3:
            if k.r.random()>.12 and noise.noise(Vector((t*.35,i,2)))>-.28:
                H=.36+1.05*.0+.72; a,b=[l.at(t+q,.125) for q in(0,.29)]; c,d=[l.at(t+q,.05) for q in(0,.29)]; hx(k,[(q[0],q[1],q[2]+H) for q in(a,b,d,c)]+[(q[0],q[1],q[2]+H+.29) for q in(a,b,d,c)],"Jade" if k.r.random()<.85 else "Pale",bev=.012,chips=0,warp=.003,step=9)
            t+=.305
    for i,l in enumerate(lines_of("Hip")):                                # stones as big as a man can roll, fitted
        course(k,l,i*7+8,1.35,.72,(.9,1.7),dep=.7,lean=.08,bev=.06,big=1.8,warp=.06,gap=.22)
    done(k,"EdgeMid",rays=6)
@arch
def EdgeNorth(k):
    for i,l in enumerate(lines_of("Lee")):                                # thin slabs, and a row of stones on edge along the top
        course(k,l,i*7+13,1.0,.17,(.35,.85),dep=.45,bev=.018,lean=.07,gap=.3,chips=1,warp=.012); t=.1; fallen(k,l,i,8,(.08,.2))
        while t<l.L-.2:
            d=k.u(.13,.22); H=hgt(t+d/2,i*7+13,1.0,.3)
            if H>.45 and k.r.random()>.07: hh=k.u(.26,.42); zt=(math.floor((H+.35)/.17)-1.4)*.17; a,b=l.at(t,.06),l.at(t+d-.012,.06); c,e=l.at(t+d-.012,-.40),l.at(t,-.40); hx(k,[(q[0],q[1],q[2]+zt) for q in(a,b,c,e)]+[(q[0]*1.0,q[1],q[2]+zt+hh) for q in(a,b,c,e)],bev=.03,warp=.03,big=1.5,chips=2,step=9)
            t+=d
    for i,l in enumerate(lines_of("Nape")):                               # tall dark slabs side by side, leaning like combed hair
        t=.1
        while t<l.L-.3:
            d=k.u(.42,.8); H=hgt(t,i*7+21,1.55,.3)
            if H>.4: H*=k.u(.85,1.12); s=.16; a,b=l.at(t,.08),l.at(t+d-.015,.08); c,e=l.at(t+d-.015,-.25),l.at(t,-.25); A,B,C_,D=l.at(t+s,-.10),l.at(t+d+s-.02,-.10),l.at(t+d+s-.02,-.34),l.at(t+s,-.34); hx(k,[(q[0],q[1],q[2]-.3) for q in(a,b,c,e)]+[(q[0],q[1],q[2]+H+k.u(-.08,.08)) for q in(A,B,C_,D)],"Old" if k.r.random()<.4 else "Stone",bev=.035,warp=.02,big=1.6,chips=2,bite=1)
            t+=d
        fallen(k,l,i,4)
    for i,l in enumerate(lines_of("Cairn")): cobble(k,l,i*7+31,1.5,.52,4,gap=.22); fallen(k,l,i,8)
    r=k.r
    for j in range(9):                                                    # standing stones round the fire hill, on the land
        a=math.radians(200+j*17.5+k.u(-3,3)) if 0 else math.radians(-14+j*26+k.u(-4,4)); q=6.6+k.u(-.5,.6); x,y=0+q*math.cos(a),87.2+q*.9*math.sin(a)
        if y<84.4: y=84.6+k.u(0,.5)
        h=k.u(2.4,4.2); boulder(k,k.u(.55,.8),k.u(1.0,1.5),h+.8,(x,y,float(land(x,y))+h/2-.4),rz=math.degrees(a),rx=k.u(-7,7),ry=k.u(-5,5),sub=3,lump=.14,facet=6,slot="Stone" if j%3 else "Old")
        if j%3==1: boulder(k,.95,1.6,.6,(x,y,float(land(x,y))+h-.22),rz=math.degrees(a)+k.u(-10,10),sub=3,facet=4,lump=.1)
    for _ in range(9):                                                    # votive heaps along the edges
        ls=lines_of("Cairn"); l=r.choice(ls); x,y,z=l.at(k.u(1,l.L-1),.30); s=k.u(.16,.22)
        for u in range(4): h=s*(.62-.07*u); boulder(k,s*(1.5-.28*u),s*(1.3-.25*u),h,(x+k.u(-.02,.02),y+k.u(-.02,.02),z+h*.4+u*s*.42),rz=k.u(0,360),facet=1,lump=.08)
    done(k,"EdgeNorth",rays=6)
def cloth(k,at,w,L,rz,slot="Cloth",n=16,tail=.45,sway=1.):
    """hangs from its top edge; moss channel = how freely it swings"""
    k.push(X_(at,rz)); m=7; bm=bmesh.new(); g=[]; sd=k.u(0,99)
    for i in range(n+1):
        t=i/n; row=[]
        for j in range(m+1): u=j/m-.5; e=(.5-abs(u))*2; ln=L-tail*(1-e)*1.0+.10*noise.noise(Vector((u*9,sd,0))); row.append(bm.verts.new((u*w*(1-.10*t),.05*math.sin(u*9+t*3+sd)*t+.04*math.sin(u*17+sd),-ln*t)))
        g.append(row)
    for a,b in zip(g,g[1:]):
        for j in range(m): bm.faces.new((a[j],a[j+1],b[j+1],b[j]))
    r=bmesh.ops.solidify(bm,geom=bm.faces[:],thickness=.018) if 0 else None; bm.verts.ensure_lookup_table(); mo=np.array([min(1,-v.co.z/L)*sway for v in bm.verts]); k.add(bm,slot,moss=mo); k.pop()
@arch
def Landing(k):
    """a broad worn stair the sand is taking back, between two broken pillars with banners"""
    ys=np.linspace(-90.2,-77.6,300); hs=np.array([G(0,y) for y in ys]); n=12; z0,z1=hs.min(),hs.max()
    for i in range(1,n):
        h=z1-(z1-z0)*i/n; y=float(np.interp(-h,-hs,ys)); x=-15.6+k.u(-.4,0)
        while x<15.5:
            l=k.u(.8,1.7); e=x+l; c=(x+e)/2; keep=1.15-.55*(abs(c)/15)**2+.55*noise.noise(Vector((c*.22,i*.6,0)))
            if k.r.random()<keep:
                b=.06*noise.noise(Vector((c*.4,i,3))); w=.028*math.exp(-(c/2.6)**2); g0=G(min(max(c,-14.8),14.8),y+.03+b); q=[(x+.01,y+b+.02),(e-.01,y+b+.02),(e-.01,y+b-.62),(x+.01,y+b-.62)]; hx(k,[(a,d,g0-.3) for a,d in q]+[(a,d,g0+(.115-w if s<2 else .115+.045)+k.u(-.008,.008)) for s,(a,d) in enumerate(q)],bev=.03,warp=.008,chips=1,bite=2,big=1.2,step=.9)
                if k.r.random()<.6: hx(k,[(a,d-.62,g0-.2) for a,d in q]+[(a,d-.62 if d>y-.3 else d-.40,g0+.10+(.0 if s<2 else .02)) for s,(a,d) in enumerate(q)],"Old",bev=.03,warp=.01)
            x=e
    for s,H in((-1,8.6),(1,5.4)):
        x,y=s*15.95,-79.3; zb=G(s*14.8,y)-.4; k.push(X_((x,y,zb),rz=8*s)); k.block(2.0,2.0,.75,chips=3,bite=3,bev=.05,big=1.5); k.lathe([(1.05,.75),(1.12,.86),(1.10,1.0),(.98,1.08),(1.0,1.18),(.90,1.26)],36,slot="Pale"); z=1.26; m=round(H/1.35)
        for d in range(m): h=H/m; r0,r1=.84-.10*d/m,.84-.10*(d+1)/m; k.push(X_((k.u(-.03,.03),k.u(-.03,.03),z),rz=k.u(-6,6))); k.lathe([(r0-.02,0),(r0,.03,1),(r1,h-.03,1),(r1-.02,h)],36,slot="Pale",flute=18,breaks=[((0,0,h*.62),(.5*s,.35,1))] if d==m-1 else [((r0*.86,k.u(-.3,.3),h*.8),(1,k.u(-.6,.6),.7))] if k.r.random()<.5 else ()); k.pop(); z+=h
        zc=min(H*.80+1.2,7.2); ln=3.6 if s<0 else 2.6                             # an arm of wood with the banner
        k.block(.16,2.6,.16,(-s*.95,0,zc),slot="Wood",chips=1); [k.tube([(-s*.5,q,zc+.08),(-s*.98,q,zc+.08)],.045,7,"Iron") for q in(-.9,.9)]; k.pop(); p=X_((x,y,zb),rz=8*s)@Vector((-s*.95,0,zc)); cloth(k,p,1.9,ln,90+8*s,"ClothA"); cloth(k,(p[0]-s*.03,p[1],p[2]+.03),.62,ln*.86,90+8*s,"ClothB",tail=.2)
    for x,y,rz in((-13.9,-80.9,24),(13.6,-82.2,-50)): pass
    q=X_((17.6,-82.3,0)); z=float(land(18.4,-81.8)); k.push(X_((18.4,-81.8,z+.35),rz=40)); k.lathe([(.80,-1.1,1),(.78,1.1,1)],36,slot="Pale",flute=18,rx=88,breaks=[((0,0,.8),(.4,.2,1))]); k.pop()
    done(k,"Landing")
@arch
def Paving(k0):
    """flat stones sunk in the ground where feet have gone for a thousand years"""
    u=np.load(r"C:\BattleOfGods\Art\map\use.npy"); u=np.maximum.reduce([np.roll(np.roll(u,a,0),b,1) for a in(-2,-1,0,1,2) for b in(-2,-1,0,1,2)]); sc=u.shape[0]/FL.shape[0]; DEN=dict(Landing=.45,Meadow=.75,Basin=.95,Lee=.75,Cairn=.8,Nape=.7,Hip=.7,Elbow=.0,Trellis=.35,Orchard=.45,Collar=.0,Shrine=.0); r=random.Random(8); T=dict(South=lambda y:y<-44.5,Mid=lambda y:-44.5<=y<12,North=lambda y:y>=12); th=np.percentile(u[u>0],35); tot=0
    for nm_,ok in T.items():
        k=K(70+len(nm_)); m=0
        for j in range(int(-93/.92),int(85/.92)):
            for i in range(-100,100):
                x=(i+(j%2)*.5+r.uniform(-.16,.16))*.95; y=(j+r.uniform(-.14,.14))*.92
                if not ok(y): continue
                a,b=int(round((y+_RR)/_C)),int(round((x+_RR)/_C))
                if not(3<a<FL.shape[0]-4 and 3<b<FL.shape[0]-4): continue
                W=FL[a-3:a+4,b-3:b+4]
                if np.isnan(W).any() or np.ptp(W)>.55 or (_CV["cover"][a-3:a+4,b-3:b+4]>0).any(): continue
                z=NMS[ZN[a,b]]; d=DEN.get(z,0)
                if not d: continue
                w=u[int(a*sc),int(b*sc)]; pr=d*min(1.1,(w/th)**.6*.8) if w>0 else 0; pr*=np.clip(1.0+1.9*noise.noise(Vector((x*.13,y*.13,2)))+.5*noise.noise(Vector((x*.4,y*.4,6))),0,1.3)
                if r.random()>pr: continue
                n=r.choice([4,5,5,6]); R=r.uniform(.40,.62); a0=r.uniform(0,6.3); P=[]
                for q in range(n): t=a0+2*pi*(q+r.uniform(-.18,.18))/n; e=R*r.uniform(.86,1.1); P.append((x+e*math.cos(t)*1.12,y+e*math.sin(t)))
                bm=bmesh.new(); up=r.uniform(.012,.03); A=[bm.verts.new((*p,G(*p)+up)) for p in P]; B=[bm.verts.new((*p,G(*p)-.16)) for p in P]; bm.faces.new(A); [bm.faces.new((B[q],B[(q+1)%n],A[(q+1)%n],A[q])) for q in range(n)]; bmesh.ops.recalc_face_normals(bm,faces=bm.faces); arris(bm,.022,40); k.add(bm,"Stone" if r.random()<.7 else "Old",moss=r.uniform(.2,.6)); m+=1
        print("slabs",nm_,m); tot+=m; done(k,"Paving"+nm_,rays=1)
@arch
def Mosaics(k0):
    """worn rings of little stones round the two sleeping statues; A: red waves, B: black and white keys"""
    for ch,cx,cy in(("A",-63,18),("B",68,18)):
        k=K(ord(ch)); r=k.r; B={}
        R0,R1=5.0,6.35; nr=17; dr=(R1-R0)/nr
        for i in range(nr):
            rr=R0+(i+.5)*dr; m=int(2*pi*rr/.085)
            for j in range(m):
                t=(j+.5)/m; a=2*pi*t; x,y=cx+rr*math.cos(a),cy+rr*math.sin(a); q=0.62+1.5*noise.noise(Vector((x*.38,y*.38,ch=="A")))+.45*noise.noise(Vector((x*1.7,y*1.7,4)))
                if q<.30 or r.random()<.03: continue
                a_,b_=int(round((y+_RR)/_C)),int(round((x+_RR)/_C)); W=FL[a_-1:a_+2,b_-1:b_+2]
                if np.isnan(W).any() or np.ptp(W)>.30 or (_CV["cover"][a_-1:a_+2,b_-1:b_+2]>0).any(): continue
                v=(i-3)/(nr-7)
                if i in(0,nr-1): s="Old"
                elif i in(1,nr-2): s="Pale"
                elif i in(2,nr-3): s="PaintRed" if ch=="A" else "TerraDark"
                elif ch=="A":                                              # running waves
                    u=(t*26)%1; c=.18+.62*(.5-.5*math.cos(2*pi*min(1,u*1.0)))**.8; curl=math.hypot((u-.62)*1.35,v-.62); s="PaintRed" if v<c*.55 or (.13<curl<.27 and u>.35) or (v<.8 and abs(u-.5-.0)<.10+.0*v and v<.6) else ("Ochre" if curl<.10 else "Pale")
                else:                                                      # a key
                    u=(t*30)%1; g=lambda a0,a1,b0,b1: a0<=u<a1 and b0<=v<b1; s="TerraDark" if g(0,1,0,.14) or g(.08,.24,0,1) or g(.08,.88,.84,1) or g(.72,.88,.34,1) or g(.42,.88,.34,.50) else "Pale"
                    if s=="Pale" and r.random()<.05: s="Ochre"
                w=2*pi/m*.46; h=dr*.46; P=[]
                for da,dr_ in((-w,-h),(w,-h),(w,h),(-w,h)): f=rr+dr_*r.uniform(.8,1); g_=a+da*r.uniform(.8,1); P.append((cx+f*math.cos(g_),cy+f*math.sin(g_)))
                bm=B.setdefault((s,r.randrange(6)),bmesh.new()); z=G(x,y)+.028+r.uniform(-.004,.004); V=[bm.verts.new((*p,z+r.uniform(-.003,.003))) for p in P]; bm.faces.new(V)
        for i,rr in enumerate((R0-.16,R1+.17)):                             # a kerb of flat stones either side
            a=0
            while a<2*pi-.02:
                l=k.u(.5,1.0)/rr; e=min(2*pi,a+l); m=(a+e)/2; x,y=cx+rr*math.cos(m),cy+rr*math.sin(m); a_,b_=int(round((y+_RR)/_C)),int(round((x+_RR)/_C)); W=FL[a_-2:a_+3,b_-2:b_+3]
                if k.r.random()<.80 and not(np.isnan(W).any() or np.ptp(W)>.35 or (_CV["cover"][a_-2:a_+3,b_-2:b_+3]>0).any()):
                    p=[(cx+q*math.cos(t),cy+q*math.sin(t)) for q,t in((rr-.13,a+.01),(rr-.13,e-.01),(rr+.13,e-.01),(rr+.13,a+.01))]; hx(k,[(*q,G(*q)-.15) for q in p]+[(*q,G(*q)+.035) for q in p],"Stone",bev=.015,step=9,warp=.004)
                a=e
        for (s,_),bm in B.items(): k.add(bm,s,moss=.35)
        done(k,"Mosaic"+ch,rays=1)
def nearest(z,x,y):
    b=None
    for l in lines_of(z,1.):
        d=np.hypot(l.p[:,0]-x,l.p[:,1]-y); i=int(d.argmin())
        if b is None or d[i]<b[0]: b=(d[i],l,i*.25)
    return b[1],b[2]
@arch
def Signs(k0):
    """boundary stones with the letter of the place and an arrow that way; one mesh each, set in the bank"""
    for ch in "AB":
        for nm_,s in(("L",-1),("R",1)):
            k=K(ord(ch)*3+s); k.block(1.5,.62,3.05,(0,.28,-.3),slot="Pale",chips=4,bite=4,big=2.1,bev=.06,rx=-3); k.block(1.8,.8,.5,(0,.25,-.3),chips=2,bev=.05); SC.letter(k,ch,.78,(0,-.01,1.72),0); k.text("ᐳ" if 0 else ("›" if s>0 else "‹"),1.5,(0,-.045,.80),depth=.05,slot="Gild",font=None)
            done(k,"Sign",f"SM_St_Sign{ch}{nm_}",here=False,rays=12,zone=None)
    S=[("A","Landing",-15,-84,None),("B","Landing",15,-84,None),("A","Orchard",-68,-52,(-59,-20)),("A","Lee",-36,67.6,(-62,45)),("B","Collar",30.4,24,(40,5)),("A","Elbow",-39,-1,(-46,5)),("B","Hip",68,-14,(73,0)),("A","Cuff",-70,-23,None),("B","Trellis",60,-73,(60,-46)),("A","Forearm",-30,22,(-46,18)),("B","Lee",38,65.5,(41,50))]
    for ch,z,x,y,to in S:
        l,t=nearest(z,x,y); t=min(max(t,1.2),l.L-1.2); p=np.array(l.at(t,-.06)); n=np.array(l.at(t,1.))[:2]-np.array(l.at(t,0))[:2]; yaw=math.degrees(math.atan2(n[1],n[0]))+90; tx=np.array([-n[1],n[0]]); 
        T=np.array(to if to else ((-63,18) if ch=="A" else (68,18)))-p[:2]; right=np.array([math.cos(math.radians(yaw)),math.sin(math.radians(yaw))]); place("Signs",f"SM_St_Sign{ch}{'R' if T@right>0 else 'L'}",*p,yaw); print("SIGN",ch,z,p.round(1),round(yaw))
@arch
def Life(k0):
    """benches let into the banks, tools and baskets where someone was working, tablets with names, coins in the water"""
    k=K(5); k.block(1.9,.5,.12,(0,.27,.40),slot="Stone",chips=2,bite=2,bev=.03); [k.block(.26,.44,.75,(s*.68,.27,-.35),chips=1,bev=.04) for s in(-1,1)]; k.block(2.0,.22,1.0,(0,.60,.0),rx=-6,slot="Old",chips=3,bite=2,bev=.04); [SC.K.lathe(k,[(.10,0),(.10,.05)],16,(s*.68,.02,.30),rx=90,slot="Pale") for s in(-1,1)]; done(k,"Bench","SM_St_Bench",here=False,rays=12)
    k=K(6); [tool(k,a,(x,-.10,0),rz=q,lean=10) for a,x,q in(("rake",-.3,4),("spade",.05,-6),("hoe",.36,9))]; basket(k,(.75,-.22,0),.20,.18); done(k,"Tools","SM_St_ToolsA",here=False)
    k=K(7); tool(k,"scythe",(-.2,-.10,0),rz=5,lean=9); [k.lathe([(.28,-.5),(.33,-.2),(.33,.2),(.28,.5)],14,(.5+q*.1,-.0,.30+.0*q),rx=90,rz=90+q*8,slot="Straw") for q in(0,)]; k.tube([(.5,-.33,.30),(.5,-.0,.64),(.5,.33,.30)],.02,5,"Rope"); done(k,"Tools","SM_St_ToolsB",here=False)
    k=K(8); basket(k,(0,0,0),.27,.22,("Ochre","Red","Ochre")); basket(k,(.5,.12,0),.2,.17,("Must","Red","Leaf")); fruit(k,(.2,-.3,0),.05,"Red"); fruit(k,(-.25,-.28,0),.05,"Ochre"); done(k,"Tools","SM_St_Baskets",here=False)
    k=K(9); k.block(.62,.10,.86,(0,.02,0),slot="Pale",chips=2,bev=.03,rx=-4); k.prism([(-.34,0),(.34,0),(0,.20)],.13,(0,-.03,.85),slot="Pale",bev=.02); [k.plain(k.u(.30,.44),.012,.035,(0,-.052-.0,.66-.10*i),slot="Red") for i in range(5)]; done(k,"Tools","SM_St_Tablet",here=False,rays=12)
    k=K(10); k.block(.72,.72,.12,(0,0,-.03),chips=2); k.lathe([(.22,.08),(.17,.14),(.13,.3),(.13,.62),(.20,.72),(.46,.80),(.52,.92),(.50,.94),(.44,.86),(.1,.83)],24,slot="Pale"); k.lathe([(.44,.88),(.2,.881),(.004,.881)],20,slot="Water",cap=False,moss=0); done(k,"Tools","SM_St_BirdBath",here=False)
    r=random.Random(12); used=[tuple(q["at"][:2]) for f in(r"\stone_put_Pots.json",r"\stone_put_Signs.json") for q in (json.load(open(BL+f)) if __import__("os").path.exists(BL+f) else [])]; cnt={}
    def put(mesh,z,n,off,sp=3.5,far=80,j=8):
        c=[]
        for l in lines_of(z): c+=[(l,t) for t in np.arange(1.3,l.L-1.2,.5)]
        r.shuffle(c); m=0
        for l,t in c:
            x,y,h=l.at(t,off)
            if m>=n: break
            if any(math.hypot(x-a,y-b)<sp for a,b in used) or not clear(*l.at(t,.8)[:2],1.4): continue
            q=np.array(l.at(t,1))-np.array(l.at(t,0)); used.append((x,y)); place("Life",mesh,x,y,h-.02,math.degrees(math.atan2(q[1],q[0]))+90+r.uniform(-j,j),far=far); m+=1
        cnt[mesh,z]=m
    for z,n in(("Basin",5),("Lee",4),("Hip",2),("Orchard",2),("Cairn",2),("Nape",1),("Meadow",1)): put("SM_St_Bench",z,n,-.14,5,0,2)
    for z,n in(("Orchard",3),("Trellis",4),("Lee",2),("Basin",1)): put("SM_St_ToolsA",z,n,.42)
    for z,n in(("Meadow",2),("Trellis",1),("Orchard",1),("Lee",1)): put("SM_St_ToolsB",z,n,.42)
    for z,n in(("Orchard",3),("Trellis",3),("Landing",1),("Basin",1)): put("SM_St_Baskets",z,n,.45)
    for z,n in(("Lych",7),("Hip",2),("Lee",3),("Nape",3),("Cairn",3),("Elbow",2),("Back steps",1)): put("SM_St_Tablet",z,n,.07,2.2,60,6)
    k=K(11)                                                               # coins thrown from the bridge, and gifts by the altar
    for _ in range(5): coinpile(k,(k.u(-7,7) if _ else 5.4,k.u(-20,-14.5),-1.985),r.randint(7,16),.55)
    l=[q for q in lines_of("Shrine",1.)]
    for q in l:
        for _ in range(int(q.L/.9)): x,y,z=q.at(k.u(.3,q.L-.3),.28); SC.SH[0]=True; SC.offering(k,(x,y,z),k.r.choice(["candle","candle","bowl","coins"])); SC.SH[0]=False
    done(k,"Gifts",rays=4); PUT["Life"]=PUT.get("Life",[]); print("LIFE",cnt)
c=lambda x,y,z,X,Y,Z,l=22: ((x,y,z),(X,Y,Z),l)
CTX.update({n:1 for n in("EdgeSouth","EdgeMid","EdgeNorth","Landing","PavingNorth","Mosaics")})
SEE.update(EdgeSouth=[c(-18,-70,2.4,-27,-60.5,.8),c(-56,-55,2.4,-66,-60,.8),c(55,-56,2.4,66,-65,.8)],EdgeMid=[c(-7,2,2.4,-14,9.5,.8),c(-27,3,2.4,-33,-1.2,1.2),c(72,-9,2.4,68,-20,1)],EdgeNorth=[c(-22,63,4,-30,69,3),c(-9,44,3.6,-17,48,2.5),c(6,76,6,-3,88,8)],Landing=[c(0,-70,3,0,-88,1.5),c(6,-74,2.2,16,-80,3)],Paving=[c(0,65,5,0,80,3.6)],Mosaics=[c(60,10,6,68,18,.5),c(63,14,2.6,67,22,1)])
if __name__=="__main__": main()
