import sys; from barrow import *; from PIL import Image,ImageDraw,ImageFont,ImageFilter
import numpy as np, math
H,A,K,X,Y=grid(); Zm=9.; SS=2; U=Zm*SS; HW=124.; Wd=int(HW*2*U); F="C:/BattleOfGods/Content/UI/Fonts/"
def q(p): return ((p[0]+HW)*U,(HW-p[1])*U)
def poly(d,pts,**k): d.polygon([q(p) for p in pts],**k)
def base(titan=True):
    im=Image.new("RGB",(Wd,Wd),(15,19,20)); d=ImageDraw.Draw(im); c=q((0,0)); 
    def disc(r,col,w=0,o=None): d.ellipse([c[0]-r*U,c[1]-r*U,c[0]+r*U,c[1]+r*U],fill=col,outline=o,width=w)
    disc(122.5,(58,48,40)); disc(119.6,(196,152,66)); disc(118.8,(36,33,38)); disc(115.5,(27,38,34))
    r=np.random.default_rng(4)     # what can't be reached: trees and long grass
    for _ in range(1500):
        a,b=r.uniform(0,6.283),115*math.sqrt(r.uniform()); x,y=b*math.cos(a),b*math.sin(a); s=r.uniform(1.2,3.1); 
        if b+s>114.5: continue
        g=r.uniform(.8,1.15); p=q((x,y)); d.ellipse([p[0]-s*U,p[1]-s*U,p[0]+s*U,p[1]+s*U],fill=(int(31*g),int(47*g),int(38*g)))
    if titan:
        st,ed=(148,145,134),(60,60,56)
        def cap(a,b,ra,rb,col): 
            n=60
            for i in range(n+1): t=i/n; p=q((a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t)); rr=(ra+(rb-ra)*t)*U; d.ellipse([p[0]-rr,p[1]-rr,p[0]+rr,p[1]+rr],fill=col)
        def ell(x,y,a,b,col,rot=0): poly(d,[(x+a*math.cos(t)*math.cos(rot)-b*math.sin(t)*math.sin(rot),y+a*math.cos(t)*math.sin(rot)+b*math.sin(t)*math.cos(rot)) for t in np.linspace(0,6.283,90)],fill=col)
        for g,col in ((1.0,ed),(0,st)):
            for y in (4,14,24,34): cap((-74,y),(-89,y+1.5),4.2+g,3.0+g,col)
            cap((-52,0),(-41,-15),6.5+g,3.8+g,col); ell(-62,18,24+g,26+g,col); cap((-50,18),(-14,19.5),10+g,8.6+g,col)       # hand, forearm
            ell(-1,23,23+g,15.5+g,col); ell(-6,31,19+g,11+g,col); cap((14,18),(34,14),9+g,13+g,col)                             # head, neck
            ell(37,16,17+g,25+g,col); ell(68,18,33+g,29+g,col); cap((88,14),(104,-6),21+g,13+g,col); cap((100,-6),(104,-30),12+g,9+g,col)  # shoulder, chest, hip and thigh
    if titan:
        rr=np.random.default_rng(9); a=np.array(im); m=(np.abs(a.astype(int)-np.array(st)).sum(2)<6)        # moss and cracks on his skin
        ov=im.copy(); od=ImageDraw.Draw(ov)
        for _ in range(420):
            x,y=rr.uniform(-95,112),rr.uniform(-36,50); s_=rr.uniform(.5,2.4); p=q((x,y)); od.ellipse([p[0]-s_*U,p[1]-s_*U*.8,p[0]+s_*U,p[1]+s_*U*.8],fill=(112,128,92) if rr.random()<.7 else (132,130,120))
        im.paste(ov,(0,0),Image.fromarray((m*255).astype(np.uint8))); d=ImageDraw.Draw(im)
    return im,d
def lerp(a,b,t): return tuple(int(a[i]+(b[i]-a[i])*t) for i in range(3))
def hcol(h):
    s=[(-2,(58,122,134)),(-.6,(92,140,122)),(0,(118,146,92)),(1.5,(158,172,108)),(2.2,(182,186,126)),(3.5,(216,208,158))]
    for (a,ca),(b,cb) in zip(s,s[1:]): 
        if h<=b: return lerp(ca,cb,min(1,max(0,(h-a)/(b-a))))
    return s[-1][1]
def floors(im,colour=None):
    n=N; rgb=np.zeros((n,n,3),np.uint8); al=np.zeros((n,n),np.uint8)
    lut=[hcol(h) for h in np.linspace(-2,3.6,57)]
    ok=~np.isnan(H); hi=np.clip(((np.nan_to_num(H)+2)*10).astype(int),0,56); rgb[ok]=np.array(lut,np.uint8)[hi[ok]] if colour is None else colour[ok]; al[ok]=255
    sz=int(n*C*U); up=lambda a,m: np.array(Image.fromarray(a).resize((sz,sz),m))
    big=up(rgb,0)[::-1]; ma=up(al,Image.BICUBIC)[::-1]; ma=cv2.GaussianBlur(ma,(0,0),U*.85); ma=np.where(ma>127,255,0).astype(np.uint8); full=cv2.GaussianBlur(big,(0,0),1)
    # colour the rim from inside so the edge stays clean
    k=np.ones((9,9),np.uint8); m0=up(al,0)[::-1]>0; dil=big.copy(); 
    for c in range(3): dil[...,c]=np.where(m0,big[...,c],cv2.dilate(np.where(m0,big[...,c],0).astype(np.uint8),k))
    o=int((HW-R)*U); L=Image.fromarray(dil); M=Image.fromarray(ma); sh=Image.new("L",im.size,0); sh.paste(M,(o,o)); e=Image.fromarray(cv2.dilate(np.array(sh),np.ones((13,13),np.uint8))); im.paste((12,14,14),(0,0),e); im.paste(L,(o,o),M)
def soft(pts,r):
    """corners worn round"""
    out=[]; n=len(pts)
    for i in range(n):
        p,a,b=np.array(pts[i]),np.array(pts[i-1]),np.array(pts[(i+1)%n]); u,v=a-p,b-p; ra=min(r,np.linalg.norm(u)*.45); rb=min(r,np.linalg.norm(v)*.45); u=p+u/np.linalg.norm(u)*ra; v=p+v/np.linalg.norm(v)*rb
        for k in np.linspace(0,1,7): out.append(tuple((1-k)**2*u+2*k*(1-k)*p+k*k*v))
    return out
def cover(d):
    r=np.random.default_rng(3); INK=(16,16,16); w=int(.34*U)
    for k,p in COVER:
        x0,x1=min(a[0] for a in p),max(a[0] for a in p); y0,y1=min(a[1] for a in p),max(a[1] for a in p); cx,cy=(x0+x1)/2,(y0+y1)/2; col={"S":(238,232,216),"L":(186,178,160),"T":(47,104,56),"W":(168,98,50),"D":(236,178,64)}[k]
        if any(np.hypot(cx-STATUE[z][0],cy-STATUE[z][1])<.5 for z in "AB"): continue
        if k=="S" and y1<-46 and x1<-38 and x1-x0<2:        # the orchard's trees
            c=q((cx,cy)); 
            for rr,cc in ((3.3,(31,70,40)),(2.9,(58,116,62)),(.95,INK),(.65,(214,190,150))): d.ellipse([c[0]-rr*U,c[1]-rr*U,c[0]+rr*U,c[1]+rr*U],fill=cc)
            continue
        if k in "TW":
            n=max(2,int(max(x1-x0,y1-y0)/1.05)); Q=[(x0+(x1-x0)*(i+.5)/n,cy) if x1-x0>y1-y0 else (cx,y0+(y1-y0)*(i+.5)/n) for i in range(n)]
            for g,cc in ((.28,INK),(0,col)):
                for i,(x,y) in enumerate(Q): rr=(.82+.13*((i*7)%3)+g)*U; c=q((x,y)); d.ellipse([c[0]-rr,c[1]-rr,c[0]+rr,c[1]+rr],fill=cc)
            continue
        z=soft(p,1.0 if k=="S" else .5); poly(d,z,fill=col); d.line([q(a) for a in z]+[q(z[0])],fill=INK,width=w,joint="curve")
        if k=="S": e=[(cx+(a[0]-cx)*.62-.12,cy+(a[1]-cy)*.62+.12) for a in z]; poly(d,e,fill=(252,248,236))
fonts={}
def f(n,s): return fonts.setdefault((n,s),ImageFont.truetype(F+n,int(s*SS)))
def label(d,p,t,s=20,sub=None,col=(255,255,255),font="ProtestStrike.ttf"):
    x,y=q(p); s*=1.18; d.text((x,y),t,font=f(font,s),fill=col,anchor="mm",stroke_width=int(3.2*SS),stroke_fill=(10,12,12))
    if sub: d.text((x,y+s*SS*.95),sub,font=f("BarlowCondensed-SemiBold.ttf",s*.86),fill=(236,226,190),anchor="mm",stroke_width=int(2.6*SS),stroke_fill=(10,12,12))
LAB=[("LANDING",(0,-87),24,"attackers start"),("MEADOW",(-9,-68.5) ,19,None),("ORCHARD",(-52,-60),20,None),("WRIST",(-59.5,-41),20,"0 to 1.5"),("CUFF",(-69.8,-32.2),16,None),("PALM",(-63,27.6),34,"+1.5"),("FINGERTIPS",(-84,46.5),16,None),("ELBOW",(-23,5.6),17,None),("FOREARM",(-28,18.7),17,"+3.5"),("EYE",(-12.5,22),17,"+3.5"),("TEMPLE",(-13.5,35.5),14,None),
 ("CLEFT",(-9,-52),16,None),("NARROW",(12,-52),16,None),("BASIN",(1,-9.5),26,None),("STREAM",(-9.5,-17),14,"-2"),("BURROW",(-42,-35.5),16,None),("JAW",(-1,18),20,None),("NAPE",(-9,50),18,None),("SHOULDER",(29.5,-1),15,"0 to 3"),("COLLAR",(37,24.5),18,"+3"),
 ("TRELLIS",(50,-53),19,None),("HIP",(73,-24),19,None),("SHRINE",(82.2,-19),14,None),("LYCH",(40.5,-29.5),16,None),("RIBS",(68.5,25.6),34,None),("MARROW",(98,9),16,None),("SPINE",(66,47),18,"+1"),("BLADE",(44.5,52.5),15,None),("LEE",(-2,57.5),22,"+2"),("CAIRN",(0,77),24,"defenders start"),("KNUCKLES",(-54,55),17,None),("VEIN",(40,-17.2),18,"-2, covered")]
def face(d):
    pass
def ribs(d):
    for x,b in ((52,-2.5),(61.5,-1),(76,1),(85,2.5)):
        pts=[q((x+b*math.sin(t*math.pi),5+25*t)) for t in np.linspace(0,1,30)]; d.line(pts,fill=(16,16,16),width=int(1.5*U)); d.line(pts,fill=(214,208,190),width=int(.95*U))
def statue(d):
    for k in "AB":
        x,y,r=STATUE[k]; p=q((x,y)); 
        for rr,col in ((3.6,(16,14,10)),(3.2,(232,176,60)),(2.2,(120,80,20))): d.regular_polygon((p[0],p[1],rr*U),8,fill=col)
        d.text(p,k,font=f("ProtestStrike.ttf",24),fill=(255,244,214),anchor="mm")
def gaps(d):
    for a,b in GAPS:
        n=7
        for i in range(n):
            if i%2==0: t0,t1=i/n,(i+1)/n; d.line([q((a[0]+(b[0]-a[0])*t0,a[1]+(b[1]-a[1])*t0)),q((a[0]+(b[0]-a[0])*t1,a[1]+(b[1]-a[1])*t1))],fill=(255,206,84),width=int(.7*U))
def sheet(im,title,sub,rows,out,giant=False):
    """the picture with its words beside it"""
    a,b=q((-101,92)),q((114,-98)); im=im.crop((int(a[0]),int(a[1]),int(b[0]),int(b[1]))); im=im.resize((int(im.size[0]*2100/im.size[1]),2100),Image.LANCZOS); h=im.size[1]; pw=900; S_=Image.new("RGB",(im.size[0]+pw,h),(15,19,20)); S_.paste(im,(pw,0)); d=ImageDraw.Draw(S_); g=lambda n,s: ImageFont.truetype(F+n,s); y=90
    d.text((80,y),title,font=g("ProtestStrike.ttf",150),fill=(250,240,214)); y+=182
    for l in sub: d.text((84,y),l,font=g("BarlowCondensed-Medium.ttf",42),fill=(186,190,178)); y+=52
    y+=44
    for r in rows:
        k=r[0]
        if k=="h": y+=26; d.text((84,y),r[1],font=g("ProtestStrike.ttf",46),fill=(236,178,64)); y+=70; continue
        if k=="row": d.text((84,y),r[1],font=g("BarlowCondensed-Medium.ttf",40),fill=(236,234,224)); d.text((800,y),r[2],font=g("BarlowCondensed-SemiBold.ttf",40),fill=(250,240,214),anchor="ra"); y+=54; continue
        if k=="p": d.text((84,y),r[1],font=g("BarlowCondensed-Medium.ttf",38),fill=(200,202,190)); y+=48; continue
        if k=="ramp":
            for i in range(300): d.line([(84+i,y+4),(84+i,y+38)],fill=r[1][min(len(r[1])-1,int(i/300*len(r[1])))])
            d.text((410,y),r[2],font=g("BarlowCondensed-Medium.ttf",38),fill=(236,234,224)); y+=60; continue
        c={"S":(238,232,216),"L":(186,178,160),"T":(47,104,56),"W":(168,98,50),"D":(236,178,64),"G":(255,206,84),"B":(148,145,134),"H":(88,166,232),"R":(232,96,82)}[k]
        if k=="G": [d.rectangle([84+j*24,y+19,84+j*24+14,y+27],fill=c) for j in range(3)]
        else: d.rounded_rectangle([88,y+6,140,y+40],10,fill=c,outline=(8,8,8),width=3)
        d.text((170,y),r[1],font=g("BarlowCondensed-Medium.ttf",40),fill=(236,234,224)); y+=56
    if giant:
        g_,_=base(); d2=ImageDraw.Draw(g_); 
        for k in ("A","B"): statue(d2)
        for x,b in ((52,-2.5),(61.5,-1),(76,1),(85,2.5)): d2.line([q((x+b*math.sin(t*math.pi),-3+42*t)) for t in np.linspace(0,1,30)],fill=(84,82,74),width=int(1.3*U))
        d2.line([q((-17,14)),q((-13,12.6)),q((-9,14))],fill=(40,38,34),width=int(1.1*U)); d2.line([q((-4,8.6)),q((0,10.6)),q((5,9))],fill=(40,38,34),width=int(1.3*U))        # a shut eye and a mouth
        a,b=q((-98,54)),q((117,-46)); g_=g_.crop((int(a[0]),int(a[1]),int(b[0]),int(b[1]))).resize((740,int(740*100/215)),Image.LANCZOS); S_.paste(g_,(80,h-g_.size[1]-60))
    S_.save(out); print(out,S_.size)
if __name__=="__main__":
    im,d=base(); floors(im); d=ImageDraw.Draw(im); gaps(d); face(d); cover(d); ribs(d); statue(d)
    for t,p,s,sub in LAB: label(d,p,t,s,sub)
    sheet(im,"BARROW",["A giant lay down here and never got up.","The garden grew over him."],[("h","Heights in metres"),("ramp",[hcol(h) for h in np.linspace(-2,3.5,120)],"-2 to +3.5"),("h","What you can hide behind"),("S","Stone. Stops everything"),("L","Low stone. Cast over it"),("T","Hedge. Hides you, spells go through"),("h","What moves or breaks"),("W","Wall of roots. Cut or burn it"),("D","Gate. Hit the chain to shut it"),("G","Gap. Only a dash gets you across"),("h","How far apart"),("row","Attackers to Palm","21 s run, 10 dashing"),("row","Attackers to Ribs","22 s run, 10 dashing"),("row","Defenders to Palm","16 s run, 7 dashing"),("row","Defenders to Ribs","16 s run, 7 dashing"),("row","Palm to Ribs","23 s run, 11 dashing"),("h","How he lies"),("p","On his side, facing the attackers.")],"C:/BattleOfGods/Art/previews/barrow_plan.png",True)

    # ---- the test: where people went, and how much every spot can see
    z=np.load("flow.npz"); from measure import W; IY,IX=np.where(W)
    def spread(v): m=np.zeros((N,N),np.float32); m[IY,IX]=v; m=cv2.GaussianBlur(m,(0,0),2.2); return np.clip(m/np.percentile(m[W],98.5),0,1)**.55
    a,b=spread(z["a"]),spread(z["b"]); g=np.array((40,48,46),float); col=g+a[...,None]*(np.array((236,84,66))-g)*.95+b[...,None]*(np.array((70,150,236))-g)*.95; col=np.clip(col,0,255).astype(np.uint8)
    im,d=base(False); floors(im,col); d=ImageDraw.Draw(im); gaps(d); cover(d); statue(d)
    for t_,p,s_,sub in LAB: label(d,p,t_,s_)
    sheet(im,"WHO GOES",["2,880 routes, each with its own taste","for risk, before anything is built."],[("R","Attackers"),("H","Defenders"),("p","Purple is where they meet."),("h","Into Palm"),("row","Wrist","65%"),("row","Elbow, from the middle","35%"),("h","Into Ribs"),("row","Vein, under the ground","39%"),("row","Hip, the front door","38%"),("row","Shoulder and Collar","23%"),("h","The quiet ways"),("p","Fingertips and Marrow: under 3%, so"),("p","somebody there is always a surprise."),("h","What a spot can see"),("row","Longest line, typical spot","48 m"),("row","Longest line on the map","84 m"),("row","Same, before I bent the Jaw","168 m"),("row","Angles to watch at a site","3")],"C:/BattleOfGods/Art/previews/barrow_flow.png")
