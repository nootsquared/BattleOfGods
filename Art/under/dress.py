"""what each area is for, told by what stands along its walls. run from place.py"""
ZN=Z["zone"]; NM=list(Z["names"]); LP=np.load(r"C:\BattleOfGods\Art\under\npz\loops.npy",allow_pickle=True); CV=Z["cover"]; SOLID=[]; LAMP=[]; used=[]
W_=lambda n:"SM_U_"+n
#          name: width, depth, height above the floor it needs, blocks the way
SZ=dict(Rack=(4.1,1.1,4.0,1),Shields=(4.8,.5,5.3,0),Cell=(4.5,.40,4.1,0),Bust1=(2.7,.80,4.5,1),Bust2=(2.7,.80,4.5,1),Bust3=(2.7,.80,4.5,1),Door=(4.6,.45,5.6,0),Shop=(4.9,.80,4.1,1),Jars=(4.3,.77,3.4,1),Hoist=(5.0,.98,5.1,1),Slabs=(4.9,1.2,3.3,1),Trident=(4.0,.4,5.4,0),Spout=(3.5,1.25,3.8,1),Trophy=(3.2,1.1,4.6,1),Herm1=(1.2,.9,3.1,1),Herm2=(1.2,.9,3.1,1),Herm3=(1.2,.9,3.1,1),Crate=(2.9,2.7,2.5,1),Banner=(3.4,.3,5.4,0),none=(0,0,0,0))
#          area: what fills the wide spaces in turn, what fills the narrow ones, a torch on every nth pier
RC={"South stair":(["Shields"],["none"],1),"Court":(["Rack","Shields"],["none"],2),"Columns":(["Slabs"],["none"],0),"Ramp":(["Jars"],["none"],1),"Gallery stair":(["none"],["Herm1"],0),"Gallery":(["Herm1","Herm2","Herm3"],["Herm1","none"],0),"Gallery end":(["Herm2"],["Herm3"],0),"A":(["Trophy"],["none"],1),"Passage":(["Banner"],["none"],1),"Aqueduct":(["Spout"],["none"],0),"Hall stair":(["Banner"],["none"],1),
"Left arch":(["Cell","none"],["none"],2),"Right arch":(["Shields","Rack"],["none"],2),"Middle":(["Banner"],["none"],1),"Cells":(["Cell"],["none"],1),"Gatehouse":(["Hoist"],["none"],1),"Hall":(["Door","Bust1","Bust2","Bust3"],["Bust2","Bust1"],0),"Balcony":(["Herm3","Herm2"],["Herm1"],0),"Balcony stair":(["none"],["none"],1),"Cages":(["Crate","Cell"],["none"],2),"Wheel":(["Hoist","Jars"],["none"],2),
"Cross":(["Hoist","Jars"],["none"],2),"B":(["Trident","Spout"],["none"],0),"Tunnel":(["Jars","none"],["none"],1),"B steps":(["Trident"],["none"],0),"Street":(["Shop","Door"],["Herm2"],0),"A steps":(["Trophy","Banner"],["none"],2),"North stair":(["Banner"],["none"],2)}
# the piers of the arched ways are in the way of everything
GY,GX=np.mgrid[0:976,0:976]; GX=GX*C-R; GY=GY*C-R; CV=CV.copy()
for cx,cy,w,al,z_,sp in D["gates"]:
    U,V=(GX-cx,GY-cy) if al=="y" else (GY-cy,GX-cx); CV[(abs(U)<w/2+.6)&(abs(U)>w/2-.6)&(abs(V)<1.25)]=9
    for s_ in (-1,1): u=s_*(w/2-.0); SOLID.append((cx+u,cy,.42,.90,0,8.8-z_,1) if al=="y" else (cx,cy+u,.90,.42,0,8.8-z_,1))
for y,a_,c_ in ((21.5,0,1),(13.5,0,1),(5.5,0,.60),(-2.5,0,.26),(-2.5,.80,1),(-10,.87,1),(5.5,.93,1)):
    for s_,on in ((-1,a_==0),(1,c_==1)):
        if on: SOLID.append((70+s_*20.9,y,1.5,1.6,0,4.5,1))
SOLID.append((80.75,-19,1.05,5.3,0,9.,1))
def cell(x,y): return int(round((y+R)/C)),int(round((x+R)/C))
def open_(x,y): j,i=cell(x,y); return 0<=j<976 and 0<=i<976 and FH[j,i]==FH[j,i] and CV[j,i]==0
cnt={}; PIERS=[(cx+s_*w/2,cy) if al=="y" else (cx,cy+s_*w/2) for cx,cy,w,al,z_,sp in D["gates"] for s_ in (-1,1)]
def torch(x,y,z,o,big=False):
    if any(math.hypot(x-u,y-v)<(r_+1.2)/2 for u,v,r_ in used): print("no torch over",round(x),round(y)); return
    if any(math.hypot(x-u,y-v)<1.9 for u,v in PIERS): print('no torch in the arch at',round(x),round(y)); return
    used.append((x,y,1.2)); add(W_("Torch"),x,y,z,o-90,far=90); fx,fy=x+.50*math.cos(math.radians(o)),y+.50*math.sin(math.radians(o)); add(W_("Flame"),fx,fy,z+.10,0,far=120,sh=False); LAMP.append((fx+1.5*math.cos(math.radians(o)),fy+1.5*math.sin(math.radians(o)),z+.7,11,12))
def solid(x,y,a,w,d,h): SOLID.append((x,y,w/2,d/2,a,h))
def put(n,x,y,a,w):
    """n against the wall at x,y whose run goes at angle a (degrees), the room on its left"""
    if n=="none": return False
    sw,sd,sh,bl=SZ[n]; t=math.radians(a); tx,ty=math.cos(t),math.sin(t); nx,ny=-ty,tx
    if sw>w+.35: return False
    zs=[ht(x+tx*q+nx*.9,y+ty*q+ny*.9) for q in (-sw/2,0,sw/2)]; z=zs[1]
    k_=1. if n.startswith('Herm') else min(1.,((5.35 if n=='Banner' else 6.62)-z)/(sh-(.6 if n=='Banner' else 0))); sw*=k_; sd*=k_; sh*=k_
    if max(zs)-min(zs)>.30 or k_<(.55 if n=='Banner' else .70): return False
    if any(abs(ht(x+tx*q+nx*d,y+ty*q+ny*d)-z)>.30 for q in (-sw/2,0,sw/2) for d in (.5,sd*.6,sd+.3)): return False       # not half in a step or a ledge
    for q in np.linspace(-sw/2,sw/2,5):
        for d in np.arange(.5,sd+(2.7 if bl else 1.6),.25):
            if not open_(x+tx*q+nx*d,y+ty*q+ny*d): return False
    if any(math.hypot(x-u,y-v)<(r_+sw)/2 for u,v,r_ in used): return False
    used.append((x,y,sw)); j=ht(x+nx*.9,y+ny*.9)
    if n=="Banner": add("SM_U_Banner",x+nx*.08,y+ny*.08,6.45,a+90-180,s=(.9*k_**.5,.95*k_**.5,.80*k_),far=0)
    elif n=="Crate":
        q=1.62; jx,jy=x+nx*q,y+ny*q; k=len(used)%3; add(W_("Crate"),jx,jy,z-.03,a+(-6,4,9)[k]); solid(jx,jy,a,2.6,2.6,2.4)
        if k==0: add(W_("Crate"),jx-nx*.15,jy-ny*.15,z+2.37,a+12,s=.72)
    elif n.startswith("Herm"): add(W_(n),x+nx*.55,y+ny*.55,z-.03,a); solid(x+nx*.55,y+ny*.55,a,.9,.9,3.0)
    else:
        add(W_(n),x,y,z-.02,a,s=k_)
        if bl or n in("Shields","Cell","Door"): solid(x+nx*sd/2,y+ny*sd/2,a,sw-.3,sd,sh)
    cnt.setdefault(NM[zn(x+nx,y+ny)],[]).append(n); return True
def zn(x,y): j,i=cell(x,y); v=int(ZN[j,i]); return v if v<len(NM) else 0
turn={}; tq={}
def nxt(z,k): L=RC[NM[z]][k] if NM[z] in RC else ["none"]; i=turn.get((z,k),0); turn[(z,k)]=i+1; return L[i%len(L)]
for p in LP:
    p=np.asarray(p,float); k=len(p); d=np.roll(p,-1,0)-p; Ln=np.hypot(*d.T)
    for i in range(k):
        l=Ln[i]
        if l<4.4: continue
        t=d[i]/l; a=math.degrees(math.atan2(t[1],t[0])); nn=np.array([-t[1],t[0]]); m=max(1,int(round(l/7.2))); step=l/m
        mid=p[i]+t*l/2+nn*.9
        if l<=5.5 or ht(*mid)>5.: spots=[(l*(q+.5)/max(1,int(l//4.5)),min(l,4.5)) for q in range(max(1,int(l//4.5)))]; pier=[]
        else: spots=[(j*step,step-1.7) for j in range(1,m)]+([(step/4-.4,step/2-.9),(l-step/4+.4,step/2-.9)]); pier=[(j+.5)*step for j in range(m)]
        for s_,w in spots:
            q=p[i]+t*s_; z=zn(*(q+nn*1.2)); n=nxt(z,0 if w>=4. else 1); put(n,*q,a,w)
        for s_ in pier:
            q=p[i]+t*s_; z=zn(*(q+nn*1.2)); e=RC.get(NM[z],(0,0,0))[2]
            if e: c_=tq.get(z,0); tq[z]=c_+1; (c_%e==0) and ht(*(q+nn))<4.6 and torch(*(q-nn*.03),ht(*(q+nn))+3.3 if ht(*(q+nn))<2.8 else 5.9,a+90)
# round walls have no piers: banners and torches by turns along them
def round_(cx,cy,items,every):
    for p in LP:
        p=np.asarray(p,float); k=len(p); d=np.roll(p,-1,0)-p; Ln=np.hypot(*d.T); acc=every*.4
        for i in range(k):
            m=(p[i]+d[i]/2); 
            if Ln[i]>5.5 or Ln[i]<.6: continue
            t=d[i]/Ln[i]; nn=np.array([-t[1],t[0]]); v=np.array([cx,cy])-m; r_=np.hypot(*v)
            if not(18<r_<27) or v@nn/r_<.8: acc=every*.4; continue
            acc+=Ln[i]
            if acc>=every:
                acc=0; j=round_.i=getattr(round_,"i",0)+1; n=items[j%len(items)]; a=math.degrees(math.atan2(t[1],t[0])); z=ht(*(m+nn*.9))
                if n=="Torch": z<4.6 and torch(*(m-nn*.03),max(z+3.2,3.3),a+90)
                elif n=="Trophy": put(n,*m,a,9)
                else: put(n,*m,a,9)
round_(-62,3,["Trophy","Torch","Banner","Torch"],5.0); round_(0,0,["Banner","Torch"],4.6); round_(67,0,["Trident","Spout"],7.)
# areas whose walls are too short for the regular rhythm: the first places it fits
def seek(area,n,num,gap=6.):
    got=[]
    for p in LP:
        p=np.asarray(p,float); k=len(p); d=np.roll(p,-1,0)-p; Ln=np.hypot(*d.T)
        for i in np.argsort(-Ln):
            if Ln[i]<SZ[n][0]*.75: break
            t=d[i]/Ln[i]; nn=np.array([-t[1],t[0]]); h=min(Ln[i]/2,SZ[n][0]*.4)
            for q in sorted(np.arange(h,Ln[i]-h+.01,.5),key=lambda v:abs(v-Ln[i]/2)):
                if len(got)>=num: return
                m=p[i]+t*q
                if NM[zn(*(m+nn*1.2))]==area and all(np.hypot(*(m-g))>gap for g in got) and put(n,*m,math.degrees(math.atan2(t[1],t[0])),99): got.append(m)
for a_ in (("A","Spout",1),("Wheel","Hoist",3),("Gatehouse","Hoist",2),("Gatehouse","Shields",2),("South stair","Shields",4),("North stair","Banner",4),("Ramp","Jars",1),("Ramp","Banner",2),("Aqueduct","Spout",1),("Passage","Banner",2),("Cages","Crate",3),("Cages","Cell",2),("Columns","Slabs",3),("Hall stair","Herm1",2),("Balcony stair","Herm2",2),("Balcony","Bust2",2),("Right arch","Rack",3),("A steps","Trophy",3)): seek(*a_)
for x,y,o_ in ((-9.5,-79.5,0),(9.5,-79.5,0),(-9.5,73.2,0),(9.5,73.2,0),(-14,22.5,0),(-70,-23,0),(-57,-23,0)):
    if open_(x,y): z=ht(x,y); add(W_("Stand"),x,y,z-.02,40); add(W_("FlameBig"),x,y,z+2.16,0,sh=False); LAMP.append((x,y,z+3.4,26,13)); solid(x,y,0,.7,.7,2.4)
    else: print("no room",x,y)
# the two long screens before the stairs, and other big blocks, are dressed like walls
for x0,x1,y,o,ns in ((-10,10,-70,-90,["Shields","Shields","Shields"]),(-10,10,-67,90,["Shields","Shields","Shields"]),(-9,11,65,90,["Ban","Ban","Ban","Ban"]),(-9,11,62,-90,["Ban","Ban","Ban","Ban"])):
    for i,n in enumerate(ns):
        x=x0+(x1-x0)*(i+.5)/len(ns); z=ht(x,y+(1.2 if o>0 else -1.2)); sg=1 if o>0 else -1
        if n=="Ban": add("SM_U_Banner",x,y+sg*.42,z+4.75,o-180,s=(.7,.85,.62))
        else: add(W_(n),x,y+sg*.02,z-.35,o-90,s=.94)
# one big thing by itself where it can be seen from afar
for x,y in ((-56,-3.4),(-56,9.4),(-68,-3.4),(-68,9.4)):
    if open_(x,y): z=ht(x,y); add(W_("Stand"),x,y,z-.02,40,s=1.0); add(W_("FlameBig"),x,y,z+2.16,0,sh=False); LAMP.append((x,y,z+3.4,26,13)); solid(x,y,0,.7,.7,2.4)
add(W_("Pit"),0,0,0,0,sh=False); add(W_("Crane"),-66.,-72.5,8.75,55)
SOLID+=BASES; FIRES=list(LAMP); LAMP=[l for l in LAMP if all(open_(l[0]+.9*math.cos(q),l[1]+.9*math.sin(q)) for q in np.linspace(0,6.28,9))]; print('lit',len(LAMP),'of',len(FIRES))
s_="\n".join(" ".join(f"{q:.3f}" for q in e) for e in SOLID); open(r"C:\BattleOfGods\Content\Under\Data\solid.txt","w").write(s_)
open(r"C:\BattleOfGods\Content\Under\Data\life.txt","w").write("\n".join([f"LAMP {x:.2f} {y:.2f} {z:.2f} 1 .46 .14 {i} {r_}" for x,y,z,i,r_ in LAMP]+[f"LOOP StreamRun {x} {y} {z} .8 16" for x,y,z in ((-11,-16,-1.8),(12,-16,-1.8),(33,-16,-1.8))]+[f"LOOP Brazier {x:.1f} {y:.1f} {z:.1f} .5 7" for x,y,z,_,_ in FIRES]))
print({a:{b:v.count(b) for b in sorted(set(v))} for a,v in cnt.items()}); print("torches",len(LAMP),"solid",len(SOLID))
