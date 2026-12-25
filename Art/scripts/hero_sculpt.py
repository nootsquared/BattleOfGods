"""Hero step 2: sculpt the athlete and the face on both levels. body.blend -> sculpt.blend"""
import bpy, json, numpy as np
from mathutils.kdtree import KDTree
H=r"C:\BattleOfGods\Art\hero"+"\\"; bpy.ops.wm.open_mainfile(filepath=H+"body.blend"); D=bpy.data.objects
MJ={k:np.array([r[3] for r in v['m'][:3]]) for k,v in json.load(open(H+"manny_bones.json")).items()}
def get(o): v=np.empty(len(o.data.vertices)*3,'f'); o.data.vertices.foreach_get("co",v); return v.reshape(-1,3).astype('f8')
def put(o,P): o.data.vertices.foreach_set("co",P.astype('f').ravel()); o.data.update()
def G(P,c,r): q=(P-np.array(c))/np.array(r); return np.exp(-(q*q).sum(1))
def flat(P,c,r0,r1): d=np.linalg.norm(P-np.array(c),axis=1); t=np.clip((d-r0)/(r1-r0),0,1); return 1-t*t*(3-2*t)
def push(P,c,r,d,both=True):
    c=np.array(c,float); d=np.array(d,float); Q=G(P,c,r)[:,None]*d
    if both: Q=Q+G(P,c*[-1,1,1],r)[:,None]*(d*[-1,1,1])
    return Q
def tube(P,a,b,rad,k,lo=0.,hi=1.):                                                   # thicken a limb about its bone
    d=b-a; L=np.linalg.norm(d); u=d/L; t=((P-a)@u)/L; q=P-a-np.outer(t*L,u); r=np.linalg.norm(q,axis=1); w=np.exp(-((t-(lo+hi)/2)/((hi-lo)/2))**4)*np.exp(-(r/rad)**6); return q*(k*w)[:,None]
def face(P):
    mm=.001; P=P.copy()
    for s in (1,-1): c=np.array([s*.0344,-.1465,1.6821]); w=flat(P,c,.0165,.034); P+=(P-c)*np.array([.10,.10,.13])*w[:,None]                 # larger eyes, lids move with the ball
    D_=np.zeros_like(P)
    D_+=push(P,(.026,-.172,1.703),(.017,.02,.0075),(0,-2.6*mm,-3.6*mm))                 # brow ridge down and forward: the stare
    D_+=push(P,(.047,-.160,1.706),(.014,.02,.007),(1*mm,-1.8*mm,-.6*mm)); D_+=push(P,(0,-.182,1.702),(.011,.02,.010),(0,1.0*mm,-1.*mm),False)
    D_+=push(P,(.036,-.158,1.697),(.018,.012,.005),(0,1.4*mm,-1.*mm))
    D_+=push(P,(.060,-.112,1.661),(.016,.022,.010),(2.4*mm,-1.6*mm,.8*mm))              # cheekbone
    D_+=push(P,(.050,-.118,1.628),(.014,.030,.016),(-4.2*mm,2.6*mm,0))                  # hollow under it
    D_+=push(P,(.064,-.055,1.606),(.018,.026,.016),(3.0*mm,1.0*mm,-2.2*mm))             # corner of the jaw
    D_+=push(P,(.040,-.110,1.572),(.020,.030,.010),(1.2*mm,0,-1.0*mm))
    D_+=push(P,(.013,-.176,1.572),(.013,.018,.012),(2.2*mm,-3.2*mm,-1.6*mm))            # squarer chin
    D_+=push(P,(0,-.176,1.588),(.02,.015,.006),(0,1.8*mm,0),False)
    D_+=push(P,(.018,-.176,1.640),(.010,.018,.012),(-3.0*mm,0,0)); D_+=push(P,(0,-.196,1.648),(.012,.016,.010),(0,.8*mm,.8*mm),False)   # finer nose
    D_+=push(P,(.008,-.186,1.675),(.006,.014,.016),(-1.2*mm,-1.4*mm,0))
    D_+=push(P,(.030,-.166,1.6065),(.008,.012,.005),(-.5*mm,.4*mm,-1.0*mm))             # mouth set, not sulking
    D_+=push(P,(0,-.188,1.600),(.022,.010,.006),(0,-.8*mm,-.6*mm),False)
    D_+=push(P,(.090,-.03,1.665),(.018,.03,.035),(-6*mm,-1*mm,0))                       # ears closer in
    D_+=push(P,(0,-.10,1.78),(.09,.10,.04),(0,0,-2*mm),False)
    return P+D_
def physique(P):
    Dm=np.zeros_like(P); mm=.001; z=P[:,2]; arm=np.abs(P[:,0])>.30-(1.43-z)*.02
    tor=np.clip((.235-np.abs(P[:,0]))/.04,0,1)*np.clip((z-.90)/.08,0,1)*np.clip((1.56-z)/.05,0,1)
    k=np.interp(z,[.92,1.04,1.10,1.18,1.30,1.42,1.50],[-.03,-.06,-.06,-.03,.02,.025,0]); Dm[:,0]+=P[:,0]*k*tor; ky=np.interp(z,[.95,1.05,1.12,1.25,1.36,1.46],[0,-.05,-.05,0,.02,0]); Dm[:,1]+=(P[:,1]+.01)*ky*tor
    Dm+=push(P,(.225,.02,1.425),(.055,.07,.055),(6*mm,-1*mm,3*mm)); Dm+=push(P,(.10,.035,1.50),(.05,.05,.04),(2*mm,1*mm,4*mm)); Dm+=push(P,(.175,.05,1.27),(.04,.06,.07),(4*mm,1*mm,0)); Dm+=push(P,(.085,-.125,1.36),(.065,.05,.05),(1*mm,-3*mm,1*mm))
    for s,sg in(("l",1),("r",-1)):
        a,b,c=MJ["upperarm_"+s],MJ["lowerarm_"+s],MJ["hand_"+s]; m=P[:,0]*sg>.12; q=np.zeros_like(P); q+=tube(P,a,b,.085,.052,.12,1.0)+tube(P,b,c,.075,.045,-.05,.72); Dm+=q*m[:,None]
        t,k_=MJ["thigh_"+s],MJ["calf_"+s]; f=MJ["foot_"+s]; m=P[:,0]*sg>0; Dm+=(tube(P,t,k_,.14,-.02,.2,.95)+tube(P,k_,f,.09,.02,.0,.6))*m[:,None]
    return P+Dm
lo,hi=D["lo"],D["hi"]; P=get(lo); e=np.array([x.vertices[:] for x in lo.data.edges]); deg=np.bincount(e.ravel(),minlength=len(P))[:,None]
S=P.copy()
for _ in range(26): A=np.zeros_like(S); np.add.at(A,e[:,0],S[e[:,1]]); np.add.at(A,e[:,1],S[e[:,0]]); S=.5*S+.5*A/deg
d=P-S; z=P[:,2]; W=np.load(H+"w_lo.npz"); nm=list(W["names"]); w=W["W"].astype('f8'); hand=sum(w[:,i] for i,n in enumerate(nm) if any(k in n for k in("hand","thumb","index","middle","ring","pinky","foot","ball","head","neck_02"))); g=np.clip(1-hand,0,1)**2*np.clip((1.53-z)/.05,0,1)
seam=np.exp(-((z-.84)/.05)**2)*np.exp(-(P[:,0]/.05)**2); disp=d*(.6*g*(1-seam))[:,None]                 # deeper cut between the muscles
kd=KDTree(len(P)); [kd.insert(p,i) for i,p in enumerate(P)]; kd.balance(); Ph=get(hi); dh=np.zeros_like(Ph); mask=Ph[:,2]<1.58
for i in np.nonzero(mask)[0]:
    a=kd.find_n(Ph[i],4); ww=np.array([1/(q[2]+1e-4)**2 for q in a]); dh[i]=(disp[[q[1] for q in a]]*ww[:,None]).sum(0)/ww.sum()
put(lo,face(physique(P+disp))); put(hi,face(physique(Ph+dh)))
for s in "LR": o=D["eye_"+s]; put(o,face(get(o)))
bpy.ops.wm.save_as_mainfile(filepath=H+"sculpt.blend"); print("sculpted")
