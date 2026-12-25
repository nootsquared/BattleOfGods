"""The 16 casts, the bow, and the small marks. Each drawn from scratch on a 100 unit square. -> Art/ui/i_<name>.png (256 px, clear) """
from ui_kit import *; import sys
from concurrent.futures import ProcessPoolExecutor
R=lambda x,y,a,r:(x+math.cos(math.radians(a))*r,y+math.sin(math.radians(a))*r)
def star(x,y,n,r0,r1,rot=-90,alt=None): return poly([R(x,y,rot+i*180/n,(r0 if (i//2)%2==0 or not alt else alt) if i%2==0 else r1) for i in range(2*n)])
def rr(x,y,w,h,r,rot=0):
    p=skia.Path(); p.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x,y,w,h),r,r)); m=skia.Matrix(); m.setRotate(rot,x+w/2,y+h/2); p.transform(m); return p
def xf(p,rot=0,c=(50,50),d=(0,0),s=1): m=skia.Matrix(); m.setRotate(rot,*c); m.postTranslate(*d); s!=1 and m.preScale(s,s,*c); q=skia.Path(p); q.transform(m); return q
def flame(A):
    A.part(F(curve([(50,95),(27,86),(17,64),(24,43),(33,31,1),(36,45),(43,39),(45,22),(56,4,1),(59,24),(69,36),(73,30),(74,24,1),(83,45),(83,68),(73,87)],ten=.42)),FIRE,7,3); A.part(F(curve([(50,91),(36,83),(33,69),(41,57),(48,43,1),(54,56),(60,60),(63,54,1),(68,70),(63,85)],ten=.42)),EMBER,5,1.6,hat=.2)
def snap(A):
    r=np.random.default_rng(3); A.part(F(poly([R(50,50,a,(48 if i%4==0 else 41 if i%2==0 else 29)+r.uniform(-2,2)) for i,a in enumerate(np.arange(0,360,11.25)-90)])),IVORY,5,3)
    for a0 in(-80,10,100,190): A.part(F(poly([R(50,50,a,31) for a in range(a0,a0+62,4)]+[R(50,50,a0+31+(a-a0-31)*.86,25.5) for a in range(a0+60,a0-1,-4)])),FIRE,2,1.6,hat=.2)
    A.part(F(star(50,50,4,21,8,-90)),GOLD,4,2.4)
def quake(A):
    A.part(F(poly([(3,66),(20,56),(37,60),(47,72),(42,94),(4,94)])),STONE,4,3); A.part(F(poly([(97,66),(80,56),(63,60),(54,72),(59,94),(96,94)])),STONE,4,3)
    A.part(F(poly([(49,96),(43,78),(50,68),(41,56),(52,44),(46,33),(57,40),(62,45),(53,57),(60,68),(54,78),(56,96)])),FIRE,3,2.6)
    A.part(F(poly([(20,46),(29,32),(38,42),(30,52)])),STONE,3,2.6); A.part(F(poly([(66,34),(76,22),(86,33),(78,45)])),STONE,3,2.6); A.part(F(poly([(42,22),(50,10),(58,20),(51,28)])),STONE,2.6,2.4)
def godfist(A):
    A.part(F(poly([(28,76),(74,76),(70,97),(32,97)])),NAVY,3,3); A.part(F(rr(26,73,50,8,3)),GOLD,3,2.4)
    A.part(F(curve([(20,40),(24,28),(50,24),(80,28),(85,44),(82,66),(72,76),(30,76),(19,62)],ten=.45)),GOLD,6,3)
    for i,(x,y,h) in enumerate(((18,24,33),(34.5,18,37),(51,18,37),(67.5,23,33))): A.part(F(rr(x,y,16.5,h,7)),GOLD,6,2.4)
    A.part(F(curve([(17,56),(24,49),(46,52),(57,57),(56,67),(44,69),(24,71)],ten=.45)),GOLD,6,2.6)
    for a in(-62,-90,-118): A.part(F(poly([R(50,46,a,47),R(50,46,a+3.4,37),R(50,46,a-3.4,37)])),EMBER,1.5,1.8,hat=0)
def ice(A):
    for x0,w,tip in((22,13,(6,34)),(78,13,(94,30)),(35,16,(25,13)),(66,16,(77,15)),(50,20,(51,2))):
        b=86; d=np.subtract(tip,(x0,b)); n=np.array((-d[1],d[0]))/np.linalg.norm(d)*w/2; s=np.add((x0,b),d*.68); A.part(F(poly([np.add((x0,b),n*.8),np.add(s,n*1.1),tip,np.subtract(s,n*1.1),np.subtract((x0,b),n*.8)])),ICE,1.2,2.6,rough=.4); A.line(F(poly([np.add((x0,b),n*.8),np.add(s,n*1.1),tip,np.add((x0,b),-n*.15)])),al=.42,col=(.13,.34,.55)); A.line(S(poly([np.add((x0,b),-n*.15),tip],False),.9),al=.75,col=(.95,1,1))
    A.part(F(poly([(8,88),(20,78),(33,84),(43,76),(56,83),(68,76),(80,84),(92,80),(95,92),(70,97),(30,97)])),ICE,3,2.8)
def tether(A):
    lp=skia.Path(); lp.addOval(skia.Rect.MakeXYWH(14,10,64,46)); m=skia.Matrix(); m.setRotate(-14,46,33); lp.transform(m); tl=curve([(40,57),(46,70),(64,74),(74,84),(66,96)],False)
    A.part(S(tl,8.5),GOLD,4,2.8); A.part(S(lp,8.5),GOLD,4,2.8)
    for p in(lp,tl):
        M=skia.PathMeasure(p,False); L=M.getLength(); k=0
        while k<L-4: r=M.getPosTan(k)[-2:]; q,t=r; a=math.atan2(t.fY,t.fX)+.9; A.line(S(poly([(q.fX-math.cos(a)*4.4,q.fY-math.sin(a)*4.4),(q.fX+math.cos(a)*4.4,q.fY+math.sin(a)*4.4)],False),1.1),al=.75); k+=6.4
    A.part(F(rr(32,50,17,13,4,-10)),EMBER,4,2.6)
def chain(A):
    A.part(F(poly([(12,24),(50,28),(43,41),(68,45),(60,57),(92,88),(48,68),(55,55),(28,48),(35,37)])),BOLT,4,3); A.part(F(poly([(58,46),(72,34),(66,31),(90,10),(82,33),(88,36),(68,54)])),BOLT,3,2.6)
    for x,y,r in((14,20,12),(87,14,10.5),(87,86,12)): A.part(F(circ(x,y,r)),GOLD,r*.8,2.8); A.part(F(circ(x,y,r*.48)),BOLT,2,1.2,hat=0)
def volley(A):
    for sx,sy,ex,ey,w in((8,95,24,70,5),(30,98,46,72,6),(60,97,70,66,5),(18,98,30,80,3)): A.part(F(taper([(sx,sy),((sx+ex)/2+1,(sy+ey)/2),(ex,ey)],0.4,w)),IVORY,1.4,1.6,hat=0)
    A.part(F(poly([(12,52),(18,36),(33,33),(42,45),(38,62),(24,67)])),STONE,4,3); A.line(S(poly([(18,36),(27,47),(42,45)],False),1.3),al=.6); A.line(S(poly([(27,47),(24,67)],False),1.3),al=.6)
    A.part(F(poly([(37,24),(48,6),(68,7),(75,24),(65,41),(46,40)])),STONE,5,3); A.line(S(poly([(48,6),(56,22),(75,24)],False),1.4),al=.6); A.line(S(poly([(56,22),(46,40)],False),1.4),al=.6)
    A.part(F(poly([(60,58),(70,45),(87,46),(94,60),(84,74),(67,73)])),STONE,4,3); A.line(S(poly([(70,45),(77,57),(94,60)],False),1.3),al=.6); A.line(S(poly([(77,57),(67,73)],False),1.3),al=.6)
def eyeshape(x,y,w,h,up=0): p=skia.Path(); p.moveTo(x-w,y); p.quadTo(x,y-h*2-up,x+w,y); p.quadTo(x,y+h*2,x-w,y); p.close(); return p
def heaven(A):
    t=lambda p:xf(p,-45)
    A.part(F(t(poly([(-14,50),(6,46),(30,45.5),(30,54.5),(6,54)]))),GOLD,3,2.6); A.part(F(t(poly([(62,45),(100,47.5),(116,50),(100,52.5),(62,55)]))),EMBER,3,2.6,hat=0); A.part(F(t(poly([(14,54),(26,54),(20,68),(12,68)]))),GOLD,3,2.4)
    for q in(1,-1): A.part(F(t(poly([(60,50+q*6),(74,50+q*22),(66,50+q*21),(52,50+q*13)]))),IVORY,3,2.4)
    A.part(F(circ(50,50,20)),GOLD,5,3); A.part(F(circ(50,50,13.5)),NAVY,2,1.4); A.part(F(eyeshape(50,50,12.5,6.2)),IVORY,2,1.2,hat=0); A.part(F(circ(50,50,5)),FIRE,2,1.2,hat=0); A.line(F(circ(50,50,1.9)),al=1)
def judgment(A):
    for a in(-160,-140,-40,-20): A.part(F(poly([R(50,80,a,46),R(50,80,a+4,24),R(50,80,a-4,24)])),GOLD,1.6,2)
    e=skia.Path(); e.addOval(skia.Rect.MakeXYWH(8,70,84,25)); A.part(F(e),GOLD,4,3); e=skia.Path(); e.addOval(skia.Rect.MakeXYWH(18,74.5,64,16)); A.part(F(e),NAVY,1.5,1.2)
    A.part(F(poly([(35,0),(65,0),(70,82),(50,88),(30,82)])),EMBER,4,2.8,hat=0); A.part(F(poly([(43,0),(57,0),(60,80),(50,84),(40,80)])),IVORY,3,0,hat=0)
def seeker(A):
    for (x,y,r),t in(((70,25,12),[(5,30),(26,14),(50,14),(68,24)]),((80,60,12),[(3,62),(26,72),(50,70),(78,60)]),((38,86,9.5),[(4,96),(14,97),(26,94),(38,86)])): A.part(F(taper(t,.3,r*1.5)),GOLD,3,2.4); A.part(F(circ(x,y,r)),EMBER,r*.9,2.8,hat=0); A.part(F(star(x,y,4,r*.72,r*.22)),IVORY,1,0,hat=0)
    A.part(F(circ(38,47,7.5)),EMBER,6,2.4,hat=0); A.part(F(taper([(8,46),(18,44),(28,45),(36,47)],.3,8)),GOLD,3,2)
def comet(A):
    A.part(F(curve([(98,2,1),(84,28),(80,46),(86,56,1),(72,60),(60,88),(34,96),(10,84),(6,58),(18,38),(40,28),(44,14,1),(54,22),(72,16)],ten=.42)),FIRE,8,3); A.part(F(curve([(86,14,1),(72,36),(66,56),(56,80),(34,88),(16,76),(14,56),(28,42),(50,34),(68,24)],ten=.42)),EMBER,6,1.6,hat=.2)
    A.part(F(poly([(18,62),(24,48),(40,44),(53,52),(54,68),(43,81),(27,80)])),STONE,6,2.6); [A.line(F(circ(x,y,r)),al=.55) for x,y,r in((32,58,3.4),(43,66,2.6),(31,71,2.2))]
def smoke(A):
    u=skia.Path()
    for x,y,r in((22,68,17),(41,76,17),(62,75,18),(81,67,15),(30,46,18),(52,34,21),(72,46,18),(50,58,24)): u=skia.Op(u,circ(x,y,r),skia.PathOp.kUnion_PathOp)
    A.part(F(u),FOG,15,3.2,rough=.7); c=lambda x,y,r,a0,a1,w:A.line(F(taper([R(x,y,a0+(a1-a0)*t,r*(1-.45*t)) for t in np.linspace(0,1,7)],.5,.5,mid=w)),al=.85)
    c(50,36,15,150,420,2.6); c(31,51,11,120,380,2.3); c(72,51,11,60,-200,2.3); c(43,73,11,170,-60,2.3); c(67,73,9,200,0,2.1)
def swap(A):
    for k,mt in((0,GOLD),(180,BOLT)):
        o=[R(50,50,a,42) for a in range(-172,-52,6)]; i=[R(50,50,a,27) for a in range(-58,-172,-6)]; A.part(F(xf(poly(o+[R(50,50,-54,51),R(50,50,-14,37),R(50,50,-50,17)]+i),k)),mt,4,3)
    A.part(F(star(50,50,4,13,4.5)),IVORY,2.4,2)
def sanctuary(A):
    d=skia.Path(); d.moveTo(7,78); d.cubicTo(7,0,93,0,93,78); d.close(); A.part(F(d),JADE,7,3.2,hat=.4)
    for q in(-1,1): p=skia.Path(); p.moveTo(50,20); p.cubicTo(50+q*20,28,50+q*24,58,50+q*23,78); A.line(S(p,1.6),al=.7)
    p=skia.Path(); p.moveTo(14,50); p.quadTo(50,62,86,50); A.line(S(p,1.6),al=.7)
    A.part(F(circ(50,49,8)),IVORY,6,2.2); A.part(F(curve([(35,80,1),(38,64),(50,58),(62,64),(65,80,1)],ten=.4)),IVORY,5,2.2); A.part(F(poly([(2,78),(98,78),(92,90),(8,90)])),GOLD,3.5,3); A.part(F(star(50,13,4,11,4)),GOLD,2.5,2.4)
def oracle(A):
    for i,a in enumerate((-150,-126,-108,-90,-72,-54,-30)): r=48 if i%2 else 41; A.part(F(poly([R(50,60,a,r),R(50,60,a+5,29),R(50,60,a-5,29)])),GOLD,2,2.4)
    A.part(F(eyeshape(50,62,47,25)),GOLD,5,3); A.part(F(eyeshape(50,62,37,18.5)),IVORY,4,1.6,hat=.35); A.part(F(circ(50,61,15.5)),JADE,5,2); A.part(F(circ(50,61,7)),NAVY,3,0,hat=0); A.line(F(circ(45,55.5,3)),al=1,col=(1,1,.97))
    A.part(F(taper([(34,82),(32,90),(24,95)],5,.4)),GOLD,2,2); A.part(F(taper([(62,82),(63,90),(70,97)],5,.4)),GOLD,2,2)
def bow(A):
    t=lambda p:xf(p,45); A.line(S(t(poly([(26,2),(12,50),(26,98)],False)),1.7),al=1,col=(.97,.90,.74))
    A.part(F(t(curve([(24,-2,1),(36,4),(58,22),(68,44),(68,56),(58,78),(36,96),(24,102,1),(34,88),(50,72),(57,54),(57,46),(50,28),(34,12)],ten=.4))),GOLD,4,3); A.part(F(t(rr(56,40,14,20,4))),RED,4,2.4)
    A.part(F(t(poly([(12,48.2),(86,48.2),(86,51.8),(12,51.8)]))),IVORY,1.6,2.2,hat=0); A.part(F(t(poly([(82,40),(106,50),(82,60),(87,50)]))),EMBER,3,2.6,hat=0); [A.part(F(t(poly([(6,50),(12,50+q*8),(26,50+q*8),(22,50)]))),RED,2,2) for q in(-1,1)]
def bolt(A):
    A.part(F(taper([(4,92),(24,74),(46,54),(62,38)],.5,15)),GOLD,5,3); A.part(F(star(68,32,4,31,8.5,-45)),EMBER,5,3,hat=0); A.part(F(star(68,32,4,18,6,0)),IVORY,2,0,hat=0)
def dodge(A):
    for k,(x,y,w) in enumerate(((34,58,40),(30,46,42),(28,33,46))): A.part(F(curve([(44,72-k*13,1),(x-8,y+6),(x-w*.62,y-w*.42,1),(x+6,y-14),(52,52-k*13,1)],ten=.45)),IVORY,4,2.6)
    A.part(F(curve([(42,14,1),(70,12,1),(68,40),(70,58),(84,66),(97,76),(97,88,1),(42,88,1),(44,60),(40,38)],ten=.4)),GOLD,6,3); A.part(F(poly([(40,87),(98,87),(97,95),(41,95)])),NAVY,2,2.6); A.part(F(rr(38,11,36,9,3)),FIRE,3,2.4); A.part(F(poly([(43,48),(69,42),(70,50),(43,57)])),FIRE,2,2)
def shield(A):
    q=lambda s:[(50+(x-50)*s,50+(y-50)*s) for x,y in((12,12),(35,16),(50,5),(65,16),(88,12),(90,46),(78,72),(50,97),(22,72),(10,46))]
    A.part(F(poly(q(1))),GOLD,4,3); A.part(F(poly(q(.80))),IVORY,3,1.6); A.part(F(star(50,46,4,27,8.5)),GOLD,3.5,2.2)
def chosen(A):
    for i in range(12): a=i*30-90; A.part(F(poly([R(50,50,a,49 if i%2==0 else 41),R(50,50,a+7,27),R(50,50,a-7,27)])),GOLD,2.4,2.4)
    A.part(F(circ(50,50,29)),GOLD,5,2.8); A.part(F(circ(50,50,21.5)),RED,5,1.6); 
    A.part(F(rr(39,47,22,20,6)),EMBER,3,1.6,hat=0)
    for x,y,h in((39,36,16),(44.6,31,20),(50.2,31.5,20),(55.8,35,16)): A.part(F(rr(x,y,5,h,2.5)),EMBER,2,1.1,hat=0)
    A.part(F(rr(33,46,6,14,3,-32)),EMBER,2,1.1,hat=0)
def statue(A):
    A.part(F(poly([(18,97),(22,86),(78,86),(82,97)])),STONE,3,2.8); A.part(F(curve([(28,86,1),(31,66),(24,56),(27,46),(42,41),(44,34,1),(56,34,1),(58,41),(73,46),(76,56),(69,66),(72,86,1)],ten=.4)),IVORY,6,3); A.part(F(curve([(50,8),(62,13),(63,26),(56,38),(50,41),(44,38),(37,26),(38,13)],ten=.42)),IVORY,6,2.6)
    for a in range(-160,-19,20): A.part(F(poly([R(50,22,a,32),R(50,22,a+5,20),R(50,22,a-5,20)])),GOLD,1.8,1.8)
    A.line(F(taper([(42,56),(50,63),(60,55)],.5,.5,mid=2)),al=.6); A.line(F(taper([(38,72),(50,79),(63,70)],.5,.5,mid=2)),al=.6); A.line(S(poly([(43,22),(48,23)],False),1.8),al=.8); A.line(S(poly([(52,23),(57,22)],False),1.8),al=.8)
def fallen(A):
    A.part(F(poly([(8,26),(24,10),(50,33),(76,10),(92,26),(68,50),(92,75),(76,91),(50,68),(24,91),(8,75),(32,50)])),RED,5,3)
def sun(A):
    for i in range(16): a=i*22.5-90; A.part(F(poly([R(50,50,a,48 if i%2==0 else 39),R(50,50,a+6.5,26),R(50,50,a-6.5,26)])),GOLD,2,2.4)
    A.part(F(circ(50,50,28)),GOLD,6,2.8); A.part(F(circ(50,50,15)),EMBER,8,1.6,hat=0)
ALL=dict(flame=flame,snap=snap,quake=quake,godfist=godfist,ice=ice,tether=tether,chain=chain,volley=volley,heaven=heaven,judgment=judgment,seeker=seeker,comet=comet,smoke=smoke,swap=swap,sanctuary=sanctuary,oracle=oracle,bow=bow,bolt=bolt,dodge=dodge,shield=shield,chosen=chosen,statue=statue,fallen=fallen,sun=sun)
def one(n):
    import zlib; A=Art(112,112,1024/112,zlib.crc32(n.encode())%999); f=raster
    # everything sits inside a small margin so ink never touches the edge
    import ui_kit; o=ui_kit.raster; ui_kit.raster=lambda d,w,h,sc:o(lambda c,p:(c.translate(6,6),d(c,p)),w,h,sc); ALL[n](A); ui_kit.raster=o; A.save("i_"+n,4); return n
if __name__=="__main__":
    L=[a for a in sys.argv[1:]] or list(ALL)
    with ProcessPoolExecutor(8) as ex: list(ex.map(one,L))
    N=list(ALL); o=np.zeros((4*230,6*230,3),np.float32)+(.14,.10,.085)
    for k,n in enumerate(N):
        i=cv2.imread(f"C:/BattleOfGods/Art/ui/i_{n}.png",-1).astype(np.float32)/255; i=cv2.resize(i,(210,210),interpolation=cv2.INTER_AREA); y,x=divmod(k,6); s=np.s_[y*230+10:y*230+220,x*230+10:x*230+220]; o[s]=o[s]*(1-i[...,3:])+i[...,:3]*i[...,3:]
    cv2.imwrite("C:/BattleOfGods/Art/previews/_icons.png",(o*255).astype(np.uint8)); print("icons",len(L))
