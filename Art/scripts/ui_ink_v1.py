"""Cast symbols, second version: cut like a woodblock print. One flat bone colour, one spot colour, tapered knife cuts, no bevel, no shine. -> Art/ui/i_<name>.png"""
from ui_kit import *; import ui_kit,sys,zlib
from concurrent.futures import ProcessPoolExecutor
BONE=(.90,.80,.60); VERM=(.80,.20,.09); BLUE=(.42,.64,.74); OCHRE=(.80,.53,.17); GREEN=(.35,.58,.47)
T=lambda pts,a,m,b:F(taper(pts,a,b,48,m))
class Ink:
    def __init__(s,name): s.sz=1024; s.sc=s.sz/112; s.seed=zlib.crc32(name.encode())%999; s.c=np.zeros((s.sz,s.sz,3),np.float32); s.a=np.zeros((s.sz,s.sz),np.float32)
    def ras(s,ds): return raster(lambda c,p:(c.translate(6,6),[d(c,p) for d in ds]),s.sz,s.sz,s.sc) if ds else np.zeros((s.sz,s.sz),np.float32)
    def lay(s,add,cut=(),col=BONE,grain=.6,ang=70,gap=0):
        """add: shapes; cut: knife cuts through them; gap: clear channel cut around this layer through what is below"""
        m=np.clip(s.ras(add)-s.ras(cut),0,1); k=s.seed+len(add)*7; big=nz(s.sz,s.sz,30,3,k)-.5; sm=nz(s.sz,s.sz,9,2,k+1)-.5
        e=cv2.GaussianBlur(m,(0,0),5)+big*.42+sm*.22; m=ss(.44,.56,e)                                    # the hand never cuts a perfect edge
        if gap: s.a*=1-ss(.02,.10,cv2.GaussianBlur(cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(int(gap*s.sc*2)|1,)*2)),(0,0),2))
        M=cv2.getRotationMatrix2D((s.sz/2,s.sz/2),ang,1); g=np.random.default_rng(k).random((s.sz//5,s.sz//70)).astype(np.float32); g=cv2.warpAffine(cv2.resize(g,(s.sz,s.sz),interpolation=cv2.INTER_CUBIC),M,(s.sz,s.sz),borderMode=cv2.BORDER_REFLECT)
        m=m*(1-ss(.86,.97,g+(nz(s.sz,s.sz,160,2,k+3)-.5)*.5)*grain); tone=1+(nz(s.sz,s.sz,120,3,k+4)-.5)*.16                                    # dry ink skips along the grain
        A=m+s.a*(1-m); s.c=(np.array(col,np.float32)*tone[...,None]*m[...,None]+s.c*(s.a*(1-m))[...,None])/np.maximum(A,1e-4)[...,None]; s.a=A
    def save(s,name):
        o=nd.distance_transform_edt(s.a<.4)/s.sc; h=np.clip((1.7-o)*s.sc*.5,0,1); A=np.maximum(h,s.a); c=(s.c*s.a[...,None]+INK*(A-s.a)[...,None])/np.maximum(A,1e-4)[...,None]; idx=nd.distance_transform_edt(A<.004,return_distances=False,return_indices=True); c=c[idx[0],idx[1]]
        r=lambda x:cv2.resize(x,(256,256),interpolation=cv2.INTER_AREA); a=r(A); c=r(c*A[...,None])/np.maximum(a,1e-4)[...,None]; c=np.where(a[...,None]<.004,INK,c); cv2.imwrite(f"C:/BattleOfGods/Art/ui/i_{name}.png",(np.dstack([c[...,::-1],a])*255+.5).clip(0,255).astype(np.uint8))
def flame(A):
    A.lay([T([(46,98),(31,80),(39,55),(58,33),(48,-4)],7,29,.3),T([(38,97),(19,80),(18,58),(30,42),(22,20)],5,16,.3),T([(56,97),(80,80),(77,58),(70,44),(80,16)],6,20,.3)],
      [T([(33,88),(27,72),(33,56),(44,42)],.3,3.4,.3),T([(63,90),(66,72),(60,58),(63,42)],.3,3.6,.3),T([(76,84),(80,72),(76,62)],.2,2.2,.2),T([(20,78),(19,66),(24,56)],.2,2.,.2)])
    A.lay([T([(50,95),(41,82),(53,69),(50,53)],4,13,.3)],[],VERM,gap=2.2)
def ice(A):
    def sh(b,t,w,k):
        b,t=np.array(b,float),np.array(t,float); d=t-b; n=np.array((-d[1],d[0]))/np.linalg.norm(d)*w; s=b+d*.70
        lit=F(poly([b-n*.62,b+d*.74-n,t,b+d*.62-n*.10,b-n*.05])); dk=F(poly([b+n*.10,b+d*.60+n*.08,t-d*.05+n*.02,s+n,b+n*.6]))
        cuts=[T([b+d*(.10+.17*i)+n*1.2,b+d*(.02+.17*i)+n*.55,b+d*(-.05+.17*i)+n*.12],2.6,1.6,.2) for i in range(1,k)]; return lit,dk,cuts
    for b,t,w,k in(((30,90),(5,42),7,4),((72,90),(97,36),8,4),((60,92),(72,16),9.5,5),((42,92),(37,1),11.5,6)):
        l,d,c=sh(b,t,w,k); A.lay([l],[],BONE,gap=1.8,ang=85); A.lay([d],c,BLUE,ang=85)
    A.lay([F(poly([(10,97),(20,86),(31,90),(44,83),(55,90),(68,84),(80,90),(92,87),(96,97)]))],[T([(24,97),(34,92),(46,96)],.3,2,.3),T([(60,97),(72,92),(84,96)],.3,2,.3)],gap=1.6,ang=5)
def godfist(A):
    A.lay([F(curve([(25,60),(13,48),(14,31),(20,20),(30,17),(36,21),(40,11),(51,8),(57,14),(66,10),(74,14),(77,22),(86,22),(91,32),(89,52),(80,66),(73,74),(72,98,1),(33,99,1),(33,74)],ten=.42))],
      [T([(36,20),(35,32),(38,46)],3.4,3,.4),T([(57,14),(55,28),(56,45)],3.4,3,.4),T([(76,22),(74,34),(73,46)],3.4,2.8,.4),T([(12,50),(28,45),(46,48),(64,51)],2.,3.6,.4),T([(64,50),(68,58),(60,65),(44,66)],1.6,3.6,.4),
       T([(86,42),(79,50),(70,54)],2.6,2,.2),T([(87,50),(80,58),(71,61)],2.6,2,.2),T([(83,60),(76,66),(66,69)],2.4,2,.2),T([(73,78),(64,80),(55,79)],3,2,.2),T([(73,85),(63,87),(52,86)],3,2,.2),T([(73,92),(64,94),(56,93)],3,2,.2),T([(37,72),(40,82),(39,94)],.3,1.8,.3),T([(21,28),(24,24),(29,24)],.2,1.7,.2),T([(43,18),(47,14),(52,15)],.2,1.7,.2),T([(63,19),(67,16),(71,18)],.2,1.7,.2)])
    for p in([(8,20),(4,13),(1,4)],[(27,8),(25,3),(24,-3)],[(92,12),(96,6),(100,-1)]): A.lay([T(p,.6,4.6,.4)],[],OCHRE)
def heaven(A):
    t=lambda P:[tuple(xf2(x,y)) for x,y in P]
    def xf2(x,y): a=math.radians(-45); return 50+(x-50)*math.cos(a)-(y-50)*math.sin(a),50+(x-50)*math.sin(a)+(y-50)*math.cos(a)
    A.lay([F(poly(t([(-16,47.6),(34,46.6),(34,53.4),(-16,52)]))),F(poly(t([(-15,47),(-6,39),(12,40),(4,47)]))),F(poly(t([(-15,53),(-6,61),(12,60),(4,53)])))],[T(t([(-8,38),(-4,43),(-2,48)]),1.8,1.8,.6),T(t([(1,38),(4,43),(5,48)]),1.8,1.8,.6),T(t([(-8,62),(-4,57),(-2,52)]),1.8,1.8,.6),T(t([(1,62),(4,57),(5,52)]),1.8,1.8,.6)])
    A.lay([F(curve(t([(34,50)])+[(*t([(46,35)])[0],0),(*t([(66,29)])[0],0),(*t([(88,40)])[0],0),(*t([(117,50)])[0],1),(*t([(88,60)])[0],0),(*t([(66,71)])[0],0),(*t([(46,65)])[0],0)],ten=.45))],
      [F(curve([(*t([(43,50)])[0],1),t([(62,38.5)])[0],(*t([(88,50)])[0],1),t([(62,61.5)])[0]],ten=.6)),*[T(t([(70+i*7,66-i*2.6),(76+i*7,60-i*1.8),(80+i*7,56-i*1.2)]),2.4,1.6,.2) for i in range(4)]])
    A.lay([F(circ(*t([(63,50)])[0],8.4))],[F(circ(*t([(63,50)])[0],2.8))],VERM)
    for p in([(29,50),(31,38),(39,27)],[(29,50),(31,62),(39,73)]): A.lay([T(t(p),3.2,4.6,.4)],[],OCHRE,gap=1.4)
def sanctuary(A):
    arc=lambda r,a0,a1:[(50+math.cos(math.radians(a))*r,82+math.sin(math.radians(a))*r*1.42) for a in np.linspace(a0,a1,7)]
    A.lay([T(arc(45,-184,-62),2,8.5,1.2),T(arc(45,-54,4),1.2,8,2)],[]); A.lay([T(arc(33.5,-178,-112),.6,4.2,.6),T(arc(33.5,-102,-2),.6,4.2,.6)],[],GREEN)
    A.lay([F(curve([(50,37),(57.5,41),(57.5,51),(51,57),(44.5,52),(43.5,42)])),F(curve([(46,57,1),(56,57,1),(66,64),(69,78),(72,95,1),(28,95,1),(33,77),(36,63)],ten=.4))],[T([(44,68),(43,80),(40,93)],.3,2.4,1.4),T([(52,66),(52,80),(51,94)],.3,2.2,1.4),T([(59,70),(60,82),(61,94)],.3,2.4,1.4)])
    A.lay([T([(-2,97),(34,95.5),(70,97.5),(103,96)],1.4,7,.8)],[],gap=1.2,ang=5)
def bow(A):
    r=lambda P:[(45+((x-50)+(y-50))*.64,55+(-(x-50)+(y-50))*.64) for x,y in P]
    A.lay([T(r([(22,50),(27,24),(33,-6)]),1.5,1.5,1.5),T(r([(22,50),(27,76),(33,106)]),1.5,1.5,1.5)],[],OCHRE,grain=0)
    A.lay([T(r([(24,-9),(38,-6),(56,10),(68,30),(66,46)]),1.2,9.5,6.5),T(r([(24,109),(38,106),(56,90),(68,70),(66,54)]),1.2,9.5,6.5),F(poly(r([(62,41),(72,41),(72,59),(62,59)])))],[T(r([(60,43.5),(67,44.5),(74,43.5)]),1.6,1.6,1.6),T(r([(60,56.5),(67,55.5),(74,56.5)]),1.6,1.6,1.6),T(r([(44,3),(54,14),(61,26)]),.3,1.9,.3),T(r([(44,97),(54,86),(61,74)]),.3,1.9,.3)])
    A.lay([F(poly(r([(14,48),(88,48.2),(88,51.8),(14,52)]))),F(poly(r([(84,41),(113,50),(84,59),(90,50)]))),F(poly(r([(6,42),(20,43),(29,50),(20,57),(6,58),(13,50)])))],[T(r([(11,40),(16,45),(19,49)]),1.6,1.5,.4),T(r([(11,60),(16,55),(19,51)]),1.6,1.5,.4),T(r([(92,50),(100,50),(107,50)]),1.8,1.4,.2)],VERM,gap=1.5,ang=45)
ALL=dict(flame=flame,ice=ice,godfist=godfist,heaven=heaven,sanctuary=sanctuary,bow=bow)
def one(n): A=Ink(n); ALL[n](A); A.save(n)
if __name__=="__main__":
    L=sys.argv[1:] or list(ALL)
    with ProcessPoolExecutor(6) as ex: list(ex.map(one,L))
    N=list(ALL); o=np.zeros((420,len(N)*250,3),np.float32)+(.13,.085,.07)
    for k,n in enumerate(N):
        i=cv2.imread(f"C:/BattleOfGods/Art/ui/i_{n}.png",-1).astype(np.float32)/255
        for z,y in((236,5),(66,270),(32,370)): j=cv2.resize(i,(z,z),interpolation=cv2.INTER_AREA); s=np.s_[y:y+z,k*250+7:k*250+7+z]; o[s]=o[s]*(1-j[...,3:])+j[...,:3]*j[...,3:]
    cv2.imwrite("C:/BattleOfGods/Art/previews/_ink.png",(o*255).astype(np.uint8)); print("ok")
