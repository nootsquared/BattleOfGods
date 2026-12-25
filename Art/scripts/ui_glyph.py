"""Cast symbols, third version. One colour, one idea each, straight cuts, one gap width everywhere. No texture, no outline, no wobble. -> Art/ui/i_<name>.png"""
import skia,numpy as np,cv2,math
O="C:/BattleOfGods/Art/ui/"; Z=2048; G=5.
def pol(*p): q=skia.Path(); q.moveTo(*p[0]); [q.lineTo(*a) for a in p[1:]]; q.close(); return q
def circ(x,y,r): q=skia.Path(); q.addCircle(x,y,r); return q
def rect(x,y,w,h): return pol((x,y),(x+w,y),(x+w,y+h),(x,y+h))
def dia(x,y,w,h=None): h=h or w; return pol((x,y-h),(x+w,y),(x,y+h),(x-w,y))
def U(*a):
    r=a[0]
    for b in a[1:]: r=skia.Op(r,b,skia.PathOp.kUnion_PathOp)
    return r
def D(a,*bs):
    for b in bs: a=skia.Op(a,b,skia.PathOp.kDifference_PathOp)
    return a
def I(a,b): return skia.Op(a,b,skia.PathOp.kIntersect_PathOp)
def rot(p,a,c=(50,50)): m=skia.Matrix(); m.setRotate(a,*c); q=skia.Path(p); q.transform(m); return q
def flip(p): m=skia.Matrix(); m.setScale(-1,1,50,50); q=skia.Path(p); q.transform(m); return q
def stroke(p,w,cap=skia.Paint.kButt_Cap): a=skia.Paint(Style=skia.Paint.kStroke_Style,StrokeWidth=w,StrokeCap=cap,StrokeJoin=skia.Paint.kMiter_Join); q=skia.Path(); a.getFillPath(p,q); return q
def arc(x,y,r,a0,a1,w): q=skia.Path(); q.addArc(skia.Rect.MakeLTRB(x-r,y-r,x+r,y+r),a0,a1-a0); return stroke(q,w)
def eye(x,y,w,h): q=skia.Path(); q.moveTo(x-w,y); q.quadTo(x,y-2*h,x+w,y); q.quadTo(x,y+2*h,x-w,y); q.close(); return q
def flame(): return D(pol((55,0),(62,24),(80,40),(88,62),(82,82),(66,98),(34,98),(18,82),(12,62),(18,44),(28,30),(33,44),(41,50),(42,24)),pol((52,50),(66,68),(64,84),(50,98),(36,84),(34,72),(46,64)))
def snap(): return U(dia(50,50,15),*[rot(pol((50,0),(71,21),(63,29),(50,16),(37,29),(29,21)),a) for a in(0,90,180,270)])
def quake():
    l=pol((2,66),(30,66),(44,80),(36,98),(2,98)); return U(l,pol((98,66),(70,66),(52,82),(45,98),(98,98)),pol((50,2),(74,30),(61,30),(61,56),(39,56),(39,30),(26,30)))
def godfist():
    f=[pol((x,y+5),(x+5,y),(x+13,y),(x+18,y+5),(x+18,52),(x,52)) for x,y in((8,20),(8+18+G-1,13),(8+36+2*(G-1),13),(8+54+3*(G-1),20))]
    th=pol((8,57),(60,57),(66,63),(66,69),(60,75),(26,75),(8,66)); pl=pol((71,57),(92,57),(92,66),(78,80),(78,98),(30,98),(30,80),(63,80),(71,72)); return U(*f,th,pl)
def ice():
    a=D(pol((50,1),(65,22),(61,98),(39,98),(35,22)),pol((48,26),(52,26),(52,98),(48,98))); s=pol((9,34),(25,46),(33,98),(17,98),(5,54)); return U(a,s,flip(s))
def tether():
    e=skia.Path(); e.addOval(skia.Rect.MakeLTRB(16,8,88,56)); t=skia.Path(); t.moveTo(52,56); t.cubicTo(52,84,20,66,18,96); return U(D(stroke(e,10),rect(45,48,14,16)),rect(45,48,14,14),stroke(t,10))
def chain(): return U(pol((58,0),(24,52),(45,52),(34,100),(78,40),(56,40),(72,0)),dia(13,24,11),dia(89,74,11))
def volley():
    r=lambda x,y,s:pol(*[(x+a*s,y+b*s) for a,b in((-.9,-.35),(-.2,-1),(.7,-.75),(1,.15),(.35,.95),(-.65,.8))]); return U(r(50,25,25),r(24,72,23),r(77,72,23))
def heaven(): return U(*[rot(arc(50,50,34,-90+13,-13,9),a) for a in(0,90,180,270)],pol((50,0),(56,14),(53,36),(47,36),(44,14)),*[rot(rect(47.2,0,5.6,30),a) for a in(90,180,270)],dia(50,50,7))
def judgment():
    e=skia.Path(); e.addOval(skia.Rect.MakeLTRB(4,68,96,98)); return U(D(stroke(e,8),rect(22,56,56,24)),pol((40,0),(60,0),(60,72),(50,86),(40,72)),pol((23,14),(35,14),(35,64),(23,56)),pol((77,14),(65,14),(65,64),(77,56)))
def seeker():
    q=skia.Path(); q.moveTo(50,5); q.cubicTo(76,3,97,22,97,48); q.cubicTo(88,30,72,25,57,29); q.close(); o=U(circ(50,18,13),q); return U(o,rot(o,120),rot(o,240))
def comet(): t=lambda d,a,b,w:rot(pol((50+a,50+d-w),(50+b,50+d),(50+a,50+d+w)),-45); return U(circ(31,69,27),*[D(t(d,4,b,w),circ(31,69,27+G)) for d,b,w in((0,68,11),(-23,46,8),(23,46,8))])
def smoke(): return U(I(U(circ(30,46,20),circ(54,32,25),circ(76,48,18),rect(30,40,46,30)),rect(0,0,100,63)),rect(10,69,58,9),rect(74,69,16,9),rect(28,84,52,9))
def swap(): a=pol((4,46),(4,22),(60,22),(60,6),(94,32),(60,58),(60,40),(22,40),(22,46)); return U(D(a,pol((0,47),(100,47),(100,100),(0,100))),rot(D(a,pol((0,47),(100,47),(100,100),(0,100))),180))
def sanctuary(): return U(I(D(circ(50,72,48),circ(50,72,38)),rect(0,0,100,78)),circ(50,50,9),pol((35,84),(35,71),(41,64),(59,64),(65,71),(65,84)),rect(2,89,96,9))
def oracle(): return U(D(eye(50,62,49,25),eye(50,62,35,17)),D(circ(50,62,13),circ(50,62,4.5)),*[rot(pol((46,6),(54,6),(53,25),(47,25)),a,(50,72)) for a in(-34,0,34)])
def bow():
    b=skia.Path(); b.moveTo(8,30); b.cubicTo(44,4,96,56,70,92); s=lambda *p,w:stroke(pol(*p),w); q=skia.Path(); q.moveTo(8,30); q.lineTo(70,92); ar=pol((23.5,69.5),(72,21),(79,28),(30.5,76.5)); hd=pol((98,2),(92,36),(64,8)); f=pol((18,68),(32,82),(18,96),(16,84),(4,82)); return U(D(U(stroke(b,10),stroke(q,4)),stroke(pol((20,80),(85,15),(85,15.1)),17)),ar,hd,f)
# ---- the heals, shields, recon and control spells of the combat pass
def line(*p,w=9): q=skia.Path(); q.moveTo(*p[0]); [q.lineTo(*a) for a in p[1:]]; return stroke(q,w)
def curve(m,*c,w=9): q=skia.Path(); q.moveTo(*m); [q.cubicTo(*a) for a in c]; return stroke(q,w)
def ell(x,y,rx,ry): q=skia.Path(); q.addOval(skia.Rect.MakeLTRB(x-rx,y-ry,x+rx,y+ry)); return q
def plus(x,y,s,w): return U(rect(x-w/2,y-s,w,2*s),rect(x-s,y-w/2,2*s,w))
def ash(): return smoke()
def mend():      # a needle drawing a thread through a cut
    n=pol((96,4),(84,30),(38,76),(28,84),(24,80),(32,70),(74,20)); th=curve((30,78),(6,98,2,60,20,50),(36,42,20,22,6,26),w=7); return U(n,th,*[rot(rect(60+i*13,62+i*0,6,26),-45,(66,75)) for i in range(3)])
def light(): return U(D(circ(50,30,28),rect(0,33,100,80)),rect(8,38,84,8),*[pol((x-5,53),(x+5,53),(x+1.5,e),(x-1.5,e)) for x,e in((50,99),(33,86),(67,86),(17,70),(83,70))])
def renew(): # a kneeling ring that closes upward with a plus in it
    return U(arc(50,54,38,-60,240,10),pol((62,2),(62,34),(88,20)),plus(50,55,17,10))
def steal():     # a hand's claw pulling a drop
    d=skia.Path(); d.moveTo(50,34); d.cubicTo(66,58,72,66,72,76); d.cubicTo(72,90,62,98,50,98); d.cubicTo(38,98,28,90,28,76); d.cubicTo(28,66,34,58,50,34); d.close(); return U(D(d,pol((46,62),(54,62),(54,72),(64,72),(64,80),(54,80),(54,90),(46,90),(46,80),(36,80),(36,72),(46,72))),*[pol((50+x-5,2+abs(x)*.35),(50+x+5,2+abs(x)*.35),(50+x*.45+1,28+abs(x)*.1),(50+x*.45-1,28+abs(x)*.1)) for x in(-38,-19,0,19,38)])
def wall(): return U(*[pol((x,98),(x,t+6),(x+7,t),(x+15,t+4),(x+18,98)) for x,t in((0,52),(20.5,24),(41,4),(61.5,20),(82,46))])
def bronze():    # a round shield, struck: rim, boss, plates
    return U(D(circ(50,50,48),circ(50,50,38)),circ(50,50,13),*[rot(pol((44,15),(56,15),(54,33),(46,33)),a) for a in range(0,360,45)])
def mirror(): return U(D(pol((50,2),(80,14),(80,60),(50,98),(20,60),(20,14)),pol((50,13),(70,21),(70,56),(50,82),(30,56),(30,21))),pol((36,50),(58,24),(64,28),(42,56)),pol((46,62),(60,45),(64,49),(50,67)))
def foot(x,y,a,k=1,m=1):
    q=skia.Path(); q.moveTo(-11,-14); q.cubicTo(-12,-30,12,-32,12,-14); q.cubicTo(12,-2,7,2,7,8); q.lineTo(-6,8); q.cubicTo(-6,0,-10,-4,-11,-14); q.close(); h=ell(0.5,18,7.5,7); M=skia.Matrix(); M.setScale(m*k,k); M.postRotate(a); M.postTranslate(x,y); r=U(q,h); r.transform(M); return r
def prints(): return U(foot(26,76,14,.95),foot(56,54,14,.95,-1),foot(50,16,14,.62),foot(82,14,14,.62,-1) ) if 0 else U(foot(26,72,12,1.12),foot(70,32,12,1.12,-1))
def eye_(): return U(D(eye(50,58,49,24),eye(50,58,36,15)),circ(50,58,11.5),pol((50,2),(66,20),(56,20),(56,28),(44,28),(44,20),(34,20)))
def cry():       # a mouth wide open, the roar going out on both sides
    m=skia.Path(); m.moveTo(28,20); m.lineTo(72,20); m.cubicTo(82,50,74,84,50,84); m.cubicTo(26,84,18,50,28,20); m.close(); t=U(*[pol((x-5.4,18),(x+5.4,18),(x+4,32),(x,37),(x-4,32)) for x in(38,50,62)]); b=ell(50,82,15,13); return U(D(m,t,b),*[arc(50,50,r,a-w,a+w,8) for r,w in((40,24),(54,27)) for a in(0,180)])
def borrow():    # an eye held between two fingers' brackets
    return U(D(eye(50,50,34,18),eye(50,50,23,11)),circ(50,50,8.5),*[rot(line((4,30),(4,4),(30,4),w=10),a) for a in(0,90,180,270)])
def cage(): return U(rect(6,6,88,11),rect(6,83,88,11),*[rect(x,21,9,58) for x in(10,29.5,61.5,81)],circ(50,38,8),pol((41,50),(59,50),(56,79),(44,79)))
def flip_(): return U(rect(4,88,92,9),pol((50,2),(76,32),(59,32),(59,56),(41,56),(41,32),(24,32)),*[pol((x-6,y),(x+6,y-3),(x+7,y+10),(x-5,y+11)) for x,y in((17,56),(83,50),(30,72),(70,70))])
def still():     # an arrow stopped dead in front of an open palm's line
    return U(pol((2,45),(34,45),(34,34),(56,50),(34,66),(34,55),(2,55)),rect(64,14,10,72),rect(80,24,7,52),rect(92,34,5,32))
def broken():
    o=pol((50,2),(90,14),(88,56),(50,98),(12,56),(10,14)); cr=line((56,-4),(42,28),(60,46),(40,66),(52,104),w=11); return D(o,cr)
# ---- the damage pass
def sword_(x,y,a,k=1.):   # point up, middle at x,y
    q=U(pol((0,-46),(7.5,-34),(5.6,16),(-5.6,16),(-7.5,-34)),pol((-15,17),(15,17),(12,24),(-12,24)),rect(-3.6,24,7.2,12),circ(0,40,6)); M=skia.Matrix(); M.setScale(k,k); M.postRotate(a); M.postTranslate(x,y); r=skia.Path(q); r.transform(M); return r
def blades(): return U(*[rot2(U(pol((50,-2),(58.5,14),(55.5,52),(44.5,52),(41.5,14)),rect(46,56.5,8,9)) if k%2==0 else U(pol((50,8),(57.5,22),(55,52),(45,52),(42.5,22)),rect(46,56.5,8,9)),a,(50,98)) for k,a in enumerate((-66,-33,0,33,66))],D(circ(50,98,19),rect(0,98,100,40)))
def sunlash():   # a whip thrown over: thick at the hand, thin where it cracks
    n=60; L=[]; bz=lambda a,b,c,d,t:tuple((1-t)**3*a[q]+3*(1-t)**2*t*b[q]+3*(1-t)*t*t*c[q]+t**3*d[q] for q in(0,1))
    for i in range(n+1): t=i/n*2; L.append(bz((6,94),(72,100),(6,46),(48,46),t) if t<1 else bz((48,46),(74,46),(72,40),(74,27),t-1))
    P=[]; Q=[]
    for i,(x,y) in enumerate(L): a,b=L[max(i-1,0)],L[min(i+1,n)]; dx,dy=b[0]-a[0],b[1]-a[1]; l=math.hypot(dx,dy) or 1; w=6.6*(1-i/n)**.7+2.4; P.append((x-dy/l*w,y+dx/l*w)); Q.append((x+dy/l*w,y-dx/l*w))
    e=L[-1]; return U(pol(*P,*Q[::-1]),*[rot2(pol((e[0]-3.6,e[1]-8),(e[0]+3.6,e[1]-8),(e[0],e[1]-(26 if k%2 else 17))),k*45+10,e) for k in range(-1,5)])
def rot2(q,a,c): M=skia.Matrix(); M.setRotate(a,*c); r=skia.Path(q); r.transform(M); return r
def recall():    # a spear standing in the floor, and the way back
    a=skia.Path(); a.moveTo(94,82); a.cubicTo(100,40,86,26,60,27); return U(rect(20,0,8,62),pol((24,98),(11,70),(17,60),(31,60),(37,70)),stroke(a,10),pol((36,27),(62,7),(62,47)),rect(48,89,50,8))
def thunder():   # a man-high bolt with the ground opening under it
    return U(pol((58,0),(20,48),(43,48),(30,82),(78,34),(54,34),(74,0)),rect(2,89,34,8),rect(44,89,54,8))
def chariot():
    w=U(D(circ(64,66,30),circ(64,66,21)),circ(64,66,6),*[rot2(rect(62,46,4.4,40),a,(64,66)) for a in(0,45,90,135)]); b=D(pol((38,4),(50,4),(56,34),(98,34),(98,46),(46,46)),circ(64,66,35)); return U(w,b,pol((0,62),(28,56),(28,65),(0,71)),pol((2,80),(30,78),(32,86),(2,89)))
def serpent():   # striking head, jaws open
    up=pol((98,26),(74,8),(44,4),(18,16),(4,40),(4,96),(30,96),(30,60),(44,46),(66,42),(66,56),(75,41),(88,39),(90,50)); lo=pol((40,58),(56,64),(86,72),(74,82),(46,80),(36,72)); return U(D(up,pol((40,20),(58,22),(50,30))),lo)
def wave():
    q=skia.Path(); q.moveTo(0,92); q.cubicTo(4,40,30,4,66,6); q.cubicTo(88,8,99,24,98,44); q.lineTo(90,34); q.lineTo(86,48); q.lineTo(78,34); q.lineTo(70,48); q.lineTo(66,32); q.cubicTo(50,34,44,56,56,72); q.cubicTo(66,84,84,84,100,80); q.lineTo(100,98); q.lineTo(0,98); q.close(); c=skia.Path(); c.moveTo(14,92); c.cubicTo(20,56,34,34,54,21); return D(q,stroke(c,4.5))
def brand():     # a sun burnt into something: hot middle, uneven rays, a drop
    return U(circ(50,46,15),D(circ(50,46,25),circ(50,46,20)),*[rot2(pol((44.5,16),(55.5,16),(50,-3 if k%2==0 else 6)),k*45,(50,46)) for k in range(8) if k!=4],pol((44,76),(56,76),(53,99),(47,99)))
def hands():     # two great palms closing on somebody
    h=pol((0,98),(0,30),(9,8),(17,10),(19,26),(27,16),(33,22),(30,44),(32,70),(22,98)); m=U(circ(50,42,7.5),pol((42,54),(58,54),(55,92),(45,92))); return U(h,flip(h),m)
def star():      # it eats: black middle, everything pointing in
    return U(D(circ(50,50,23),circ(50,50,13)),*[rot2(pol((41 if k%2==0 else 44,-1 if k%2==0 else 5),(59 if k%2==0 else 56,-1 if k%2==0 else 5),(50,22)),k*45,(50,50)) for k in range(8)])
def statue():    # the sword as long as the arena, coming down
    return U(rot2(pol((50,-14),(60,6),(58,78),(42,78),(40,6)),38,(50,46)),rot2(U(rect(30,81,40,8),rect(45,91,10,16)),38,(50,46)),pol((52,98),(100,98),(100,90),(62,90)),pol((78,82),(100,82),(100,75),(84,75)))
G2={"eye":eye_,"flip":flip_}
ALL="flame snap quake godfist ice tether chain volley heaven judgment seeker comet smoke swap sanctuary oracle bow ash mend light renew steal wall bronze mirror prints eye cry borrow cage flip still broken blades sunlash recall thunder chariot serpent wave brand hands star statue".split()
def png(path,name,z=256,pad=6):
    s=skia.Surface(Z,Z); c=s.getCanvas(); c.clear(0); k=Z/(100+2*pad); c.scale(k,k); c.translate(pad,pad); c.drawPath(path,skia.Paint(AntiAlias=True,Color=skia.ColorWHITE)); a=np.array(s.makeImageSnapshot().toarray())[...,3]; a=cv2.resize(a,(z,z),interpolation=cv2.INTER_AREA); w=np.full_like(a,255); cv2.imwrite(O+name+".png",np.dstack([w,w,w,a])); return a
def ringpng(name,z,r0,r1):
    y,x=np.mgrid[0:z,0:z]+.5; r=np.hypot(x-z/2,y-z/2)/(z/2); a=np.clip((r1-r)*z/2+.5,0,1)*np.clip((r-r0)*z/2+.5,0,1) if r0>0 else np.clip((r1-r)*z/2+.5,0,1); a=(a*255).astype(np.uint8); w=np.full_like(a,255); cv2.imwrite(O+name+".png",np.dstack([w,w,w,a]))
if __name__=="__main__":
    im=[png(G2.get(n,globals()[n])(),"i_"+n) for n in ALL]; o=np.zeros((1400,9*170,3),np.uint8)+np.array((30,26,24),np.uint8)
    for k,a in enumerate(im):
        for z,yy in((150,(k//9)*170+10),(44,1040+(k//9)*48)): b=cv2.resize(a,(z,z),interpolation=cv2.INTER_AREA)[...,None]/255.; y,x=yy,(k%9)*170+10; o[y:y+z,x:x+z]=o[y:y+z,x:x+z]*(1-b)+235*b
    ringpng("f_hp1",512,.74,.86); ringpng("f_hp2",512,.90,.945); ringpng("f_disc",512,0,.98)
    s=skia.Path(); s.addOval(skia.Rect.MakeLTRB(24,18,196,66)); s=stroke(s,8); S=skia.Surface(1760,672); c=S.getCanvas(); c.clear(0); c.scale(8,8); c.drawPath(s,skia.Paint(AntiAlias=True,Color=skia.ColorWHITE)); a=cv2.resize(np.array(S.makeImageSnapshot().toarray())[...,3],(440,168),interpolation=cv2.INTER_AREA); w=np.full_like(a,255); cv2.imwrite(O+"f_halo.png",np.dstack([w,w,w,a]))
    f=cv2.imread("../backup_ui_v3/f_face.png",-1)[...,:3].astype(np.float32)/255; h,w=f.shape[:2]; m=np.full((h,w),cv2.GC_PR_FGD,np.uint8); b,gg,r=cv2.split(f); m[(b>r*1.25)&(b>.10)]=cv2.GC_BGD; m[int(h*.3):int(h*.75),int(w*.36):int(w*.64)]=cv2.GC_FGD; m[int(h*.93):,:]=cv2.GC_PR_FGD; cv2.grabCut((f*255).astype(np.uint8),m,None,np.zeros((1,65)),np.zeros((1,65)),4,cv2.GC_INIT_WITH_MASK); a=cv2.GaussianBlur(((m==1)|(m==3)).astype(np.float32),(0,0),1.2)[...,None]
    for n,c in(("f_us",(.50,.32,.13)),("f_them",(.13,.12,.50))): q=f*a+np.array(c)*(1-a); q=q if n=="f_us" else q[:,::-1]; cv2.imwrite(O+n+".png",cv2.resize((q*255).clip(0,255).astype(np.uint8),(192,192),interpolation=cv2.INTER_AREA))
    f=np.hstack([cv2.imread(O+n+".png") for n in("f_us","f_them")]); cv2.imwrite("../previews/_gl.png",o); print("glyphs",len(im),f.shape)
