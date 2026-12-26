"""the map on screen: t_under (corner, bold) and t_underb (held open, fine). Drawn from the plan's own outlines, flat and crisp: dark floor, lighter the higher it is, one clean line for walls. And the two markers, m_man and m_cone. North up, 244 m across."""
import numpy as np,cv2,pickle
Q=r"C:\BattleOfGods\Art\under"+"\\"; HW=122.; Z=np.load(Q+"fields.npz"); H=Z["floor"]; C,R=float(Z["C"]),float(Z["R"]); D=pickle.load(open(Q+"npz/parts.pkl","rb")); LP=np.load(Q+"npz/loops.npy",allow_pickle=True)
N=4096; k=N/(2*HW); P=lambda p:np.round(np.stack([(np.asarray(p,float)[:,0]+HW)*k,(HW-np.asarray(p,float)[:,1])*k],1)*16).astype(np.int32)
def tidy(p,e): return cv2.approxPolyDP(np.asarray(p,np.float32)[:,None],e,True)[:,0]
walls=[P(tidy(p,.28)) for p in LP if len(p)>3]
def fill(L): m=np.zeros((N,N),np.uint8); cv2.fillPoly(m,L,255,cv2.LINE_AA,4); return m.astype('f4')/255
def line(L,w,closed=True): m=np.zeros((N,N),np.uint8); cv2.polylines(m,L,closed,255,max(1,int(round(w*k))),cv2.LINE_AA,4); return m.astype('f4')/255
ys,xs=np.mgrid[0:N,0:N].astype('f4'); mx=((xs+.5)/k-HW+R)/C; my=((HW-(ys+.5)/k)+R)/C
ok=~np.isnan(H); from scipy.ndimage import distance_transform_edt as edt
ix=edt(~ok,return_distances=False,return_indices=True); hf=H[tuple(ix)].astype('f4'); h=cv2.remap(hf,mx,my,cv2.INTER_NEAREST); h=cv2.medianBlur(h,5)
LV=np.array([[0,.105,.110,.125],[2.1,.205,.210,.228],[4.5,.330,.335,.352],[8.8,.430,.434,.450]])
inside=fill(walls); base=np.stack([np.interp(h,LV[:,0],LV[:,c]) for c in (1,2,3)],-1).astype('f4')
def lay(b,m,c,a=1.): return b*(1-m[...,None]*a)+np.array(c,'f4')*m[...,None]*a
wat=fill([P([(-16,-20.5),(-4.5,-20.5),(-4.5,-12.5),(-16,-12.5)]),P([(4.5,-20.5),(46,-20.5),(46,-12.5),(4.5,-12.5)])])*(h<-.9); base=lay(base,wat,(.075,.330,.365))
# a drop from one floor to the next: one thin line
lo=cv2.erode(h,np.ones((5,5))); hi=cv2.dilate(h,np.ones((5,5))); drop=((hi-lo)>.55).astype('f4')
circ=lambda x,y,r:P([(x+r*np.cos(t),y+r*np.sin(t)) for t in np.linspace(0,2*np.pi,121)[:-1]])
def draw(S,wl,wt,fine):
    b=base.copy(); w=cv2.dilate(drop,np.ones((max(3,int(wt*k)),)*2)); b=lay(b,cv2.GaussianBlur(w,(0,0),1.5),(.62,.61,.58),.75)
    st=[]
    for s in D["stairs"]:
        x0,x1,y0,y1=[float(v) for v in s[1:5]]
        al=s[5]=='x'; L=(x1-x0) if al else (y1-y0); step=1.5 if fine else 3.
        for q in np.arange(step/2,L,step): st.append(P([(x0+q,y0),(x0+q,y1)] if al else [(x0,y0+q),(x1,y0+q)]))
    b=lay(b,line(st,.22 if fine else .5,False)*inside,(.72,.71,.68),.55 if fine else .5)
    for x,y,r in ((-62,3,8.),(67,0,8.)): b=lay(b,fill([circ(x,y,r)]),(.86,.56,.10),.20); b=lay(b,line([circ(x,y,r)],wt*.9),(.93,.62,.13),.95)
    tall=[];low=[];bars=[]
    for t,p in D["cover"]:
        p=np.array(p,float)
        if t in "WD": continue
        c=p.mean(0); g=0 if fine else .35; q=c+(p-c)*(1+g/np.maximum(np.ptp(p,axis=0).max()/2,.5)); (bars if t=="T" else low if t=="L" else tall).append(P(q))
    b=lay(b,fill(low),(.50,.495,.475)); b=lay(b,fill(bars),(.60,.44,.25)); b=lay(b,fill(tall),(.56,.55,.525) if fine else (.80,.785,.745))
    ln=line(walls,wl); b=lay(b,ln,(.93,.915,.87)); halo=cv2.GaussianBlur(line(walls,wl*2.3),(0,0),.35*k if not fine else .2*k); a=np.maximum(np.maximum(inside*.80,ln),np.clip(halo*.9,0,.55)*(1-inside)); a=np.maximum(a,np.maximum(np.maximum(fill(tall),fill(bars)),np.maximum(fill(low),line([circ(-62,3,8.),circ(67,0,8.)],wt)))*inside)
    out=lay(np.zeros_like(b)+.01,np.maximum(inside,ln),(0,0,0),1.)*0+b*np.maximum(inside,ln)[...,None]+.01*(1-np.maximum(inside,ln))[...,None]; o=np.dstack([out*a[...,None],a]); o=cv2.resize(o,(S,S),interpolation=cv2.INTER_AREA); o[...,:3]/=np.maximum(o[...,3:],1e-4); return o[...,[2,1,0,3]]
def save(n,o): cv2.imwrite(rf"C:\BattleOfGods\Art\map\tex\{n}.png",np.clip(o*255+.5,0,255).astype('u1'))
a=draw(1024,1.5,.8,False); b=draw(2048,.62,.34,True); save("t_under",a); save("t_underb",b)
# markers, pointing up: a drop with a dark rim; a soft cone of sight
n=1024; y,x=np.mgrid[0:n,0:n].astype('f4'); x=(x+.5)/n*2-1; y=1-(y+.5)/n*2
def drop_(r,tip):
    d=np.hypot(x,y+.12)-r; T=tip; # the hull of a circle and a point above it
    s=r/(T+.12); c=np.sqrt(1-s*s); e=np.abs(x)*c+(y-T)*s; m=(y+.12)>r*s; return np.where(m&(e<=0)&(np.abs(x)*s-(y-T)*c>=0),np.maximum(d*0+e,-1),d)
aa=lambda d:np.clip(.5-d*n/2/6,0,1); d=drop_(.50,.80); rim=aa(d-.12); body=aa(d); man=np.dstack([body]*3+[np.maximum(rim*.92,body)]); save("m_man",cv2.resize(man,(128,128),interpolation=cv2.INTER_AREA))
an=np.degrees(np.arctan2(np.abs(x),y)); r=np.hypot(x,y); cone=np.clip((42-an)*r*2.2+.5,0,1)*np.clip(1-r,0,1)**.8*(y>0); save("m_cone",cv2.resize(np.dstack([np.ones_like(cone)]*3+[cone]),(256,256),interpolation=cv2.INTER_AREA))
bg=cv2.resize(cv2.imread(r"C:\BattleOfGods\Art\map\shots\p1_06.png"),(1400,1050)).astype('f4')/255; V=bg.copy()
def on(o,x,y,s): q=cv2.resize(o.astype('f4'),(s,s),interpolation=cv2.INTER_AREA); V[y:y+s,x:x+s]=V[y:y+s,x:x+s]*(1-q[...,3:])+q[...,:3]*q[...,3:]
on(a,10,10,330); on(b,370,15,1020); cv2.imwrite(r"C:\BattleOfGods\Art\map\shots\t_under_view.png",np.clip(V*255,0,255).astype('u1'))
