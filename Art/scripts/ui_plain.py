"""The quiet interface: the arena's own wall stone, one inked line, flat shapes. -> f_stone, f_lineh, f_linev, f_ring, i_bust, cursor"""
from ui_ink import *
O="C:/BattleOfGods/Art/ui/"
def stone():
    b=cv2.imread("../textures/T_Basalt_D.png").astype(np.float32)/255; b=cv2.resize(b,(1024,1024),interpolation=cv2.INTER_AREA); l=b.mean(2)**2.2; l/=l.mean(); l=np.clip(.5+(l-1)*.24,.12,.95)[...,None]*np.array((1.04,.98,1.0)); cv2.imwrite(O+"f_stone.png",(np.clip(l,0,1)**(1/2.2)*255).astype(np.uint8))
def line():
    """a long pen line in white: weight drifts, edge wavers, never breaks. 1.5 px to a unit long, 24 px across"""
    W,H,q=2048,24,4; x=np.arange(W*q)/q; r=np.random.default_rng(11)
    def n(c,s): g=np.random.default_rng(s).normal(0,1,int(W/c)+4); return np.interp(x/c,np.arange(len(g)),g)
    sm=lambda v,k:cv2.GaussianBlur(v.astype(np.float32)[None],(0,0),k*q)[0]
    top=H/2-6.2+sm(n(110,1),30)*1.7+sm(n(16,2),4)*.8; bot=H/2+6.2+sm(n(140,3),36)*1.9+sm(n(19,4),5)*.8; y=(np.arange(H*q)+.5)[:,None]/q; m=np.clip((y-top)*q+.5,0,1)*np.clip((bot-y)*q+.5,0,1); m=cv2.resize(m.astype(np.float32),(W,H),interpolation=cv2.INTER_AREA)
    a=(m*255).astype(np.uint8); w=np.full_like(a,255); im=np.dstack([w,w,w,a]); cv2.imwrite(O+"f_lineh.png",im); cv2.imwrite(O+"f_linev.png",cv2.rotate(im,cv2.ROTATE_90_CLOCKWISE))
def ring():
    w,h,sc=220,84,8; W,H=w*sc,h*sc; el=lambda rx,ry,dy=0:(lambda p:(p.addOval(skia.Rect.MakeXYWH(w/2-rx,h*.5-ry+dy,2*rx,2*ry)),p)[1])(skia.Path()); y,x=np.mgrid[0:H,0:W].astype(np.float32); f=lambda c,a,s:(nz(H,W,c*sc,3,s)-.5)*a*sc; m=raster(F(el(86,24)),W,H,sc)-raster(F(el(74,16.5,-1)),W,H,sc); m=cv2.remap(m,(x+f(30,5,1)).astype(np.float32),(y+f(22,4,2)).astype(np.float32),cv2.INTER_LINEAR)
    o=nd.distance_transform_edt(m<.5)/sc; hh=np.clip((2.6-o)*sc*.5,0,1); A=np.maximum(m,hh); c=m/np.maximum(A,1e-4); r=lambda q:cv2.resize(q,(w*2,h*2),interpolation=cv2.INTER_AREA); a=r(A); c=r(c*A)/np.maximum(a,1e-4); g=(c*255).astype(np.uint8); cv2.imwrite(O+"f_halo.png",np.dstack([g,g,g,(a*255).astype(np.uint8)]))
def bust(A):
    """a dark poster silhouette: cropped hair, strong jaw, cape over the shoulders; light only where the knife cut"""
    A.lay([cur((-14,122,1),(-9,92),(6,79),(30,72),(39,66),(37,57),(31,51),(27,42),(28,30),(24,21),(31,14),(33,7),(43,7),(50,1),(58,5),(67,4),(71,12),(78,17),(75,28),(75,42),(70,52),(63,59),(62,66),(71,72),(94,79),(109,92),(114,122,1),ten=.36)],
      [T([(33,34),(34,44),(41,53),(48,57)],.4,2.8,.4),T([(33,33),(42,29),(52,30)],.4,2.4,.4),T([(26,79),(44,90),(62,88),(77,78)],.6,3.6,.6),T([(8,88),(14,100),(14,116)],.4,3,1.5),T([(28,92),(32,103),(31,117)],.4,2.6,1.5),*hat((84,88),(93,108),4,(-9,5),2.4)],(1,1,1),grain=.25)
def cursor():
    for n,z in(("cursor",32),("cursor@1x",32),("cursor@1.5x",48),("cursor@2x",64)):
        s=16; m=raster(F(poly([(3,2),(25,14),(15.5,17),(11.5,26)])),32*s,32*s,s); o=nd.distance_transform_edt(m<.5)/s; A=np.maximum(m,np.clip((2.-o)*s*.5,0,1)); c=np.array(BONE)[None,None]*m[...,None]+INK*(A-m)[...,None]; r=lambda q:cv2.resize(q,(z,z),interpolation=cv2.INTER_AREA); a=r(A); c=r(c.astype(np.float32))/np.maximum(a,1e-4)[...,None]; cv2.imwrite(f"C:/BattleOfGods/Content/UI/{n}.png",(np.dstack([c[...,::-1],a])*255).clip(0,255).astype(np.uint8))
stone(); line(); ring(); cursor(); A=Ink("bust"); bust(A); A.save("bust"); print("plain ok")
