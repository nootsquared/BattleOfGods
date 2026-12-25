"""real recorded runs (CMU) -> one clean looping stride on the game skeleton. writes Saved/runs_new.json"""
import numpy as np,json,re
src=open("bvh.py").read().replace(r"Art\mocap\{name}",r"Art\mocap_run\{name}"); exec(src)
J=json.load(open("C:/BattleOfGods/Saved/refpose.json")); BN=J["B"]; I={n:k for k,n in enumerate(BN)}; T=np.array(J["P"]); PAR=J["PAR"]
def qm(q): x,y,z,w=q; return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
def mq(m):
    K=np.array([[m[0,0]-m[1,1]-m[2,2],0,0,0],[m[0,1]+m[1,0],m[1,1]-m[0,0]-m[2,2],0,0],[m[0,2]+m[2,0],m[1,2]+m[2,1],m[2,2]-m[0,0]-m[1,1],0],[m[2,1]-m[1,2],m[0,2]-m[2,0],m[1,0]-m[0,1],m[0,0]+m[1,1]+m[2,2]]])/3; w,v=np.linalg.eigh(K,UPLO='L'); return v[:,3]
RP=T[:,:3]; RR=np.array([qm(q) for q in T[:,3:]])
def fb(a,b):
    a=a/np.linalg.norm(a); b=b/np.linalg.norm(b); v=np.cross(a,b); c=a@b; K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]); return np.eye(3)+K+K@K/(1+c)
# unreal is left handed: mirror source x -> work in unreal axes. Source here: z up, facing -Y. Manny component space: z up, facing +Y, his left is +X
MX=np.diag([1.,-1,1])
OUT={}
def do(tag,name,scale_len=None):
    ft=float(re.search(r"Frame Time:\s*([\d.]+)",open(rf"C:\BattleOfGods\Art\mocap_run\{name}.bvh").read()).group(1)); N,par,off,G,P=load(name,1); i={n:j for j,n in enumerate(N)}
    G=G[1:]; P=P[1:]*100; n=len(P)
    # face the way he runs
    d=P[-1,0]-P[0,0]; a=np.arctan2(d[0],-d[1]); c,s=np.cos(-a),np.sin(-a); Rz=np.array([[c,-s,0],[s,c,0],[0,0,1]]); G=Rz@G; P=P@Rz.T
    rest=np.zeros((len(N),3))
    for j in range(len(N)): rest[j]=(rest[par[j]] if par[j]>=0 else 0)+off[j]*100*(par[j]>=0)
    M=lambda R: MX@R@MX; P=P@MX; rest=rest@MX; G=MX@G@MX
    # stride: the pair of frames one full cycle apart that match best
    key=[i[x] for x in("LeftFoot","RightFoot","LeftLeg","RightLeg","LeftForeArm","RightForeArm","Head","LeftHand","RightHand")]; Q=P[:,key]-P[:,:1]; Vv=np.gradient(Q,axis=0)*8; best=(1e9,)
    for a0 in range(3,n):
        for L in range(int(.56/ft),min(int(.95/ft),n-a0-4)):
            e=((Q[a0]-Q[a0+L])**2).sum()+((Vv[a0]-Vv[a0+L])**2).sum()
            if e<best[0]: best=(e,a0,L)
    e,a0,L=best; sp=np.linalg.norm((P[a0+L,0]-P[a0,0])[:2])/(L*ft)
    pairs=dict(spine_01=("Spine",),spine_02=("Spine",),spine_03=("Spine1",),spine_04=("Spine1",),spine_05=("Spine1",),neck_01=("Neck1",),neck_02=("Neck1",),head=("Head",))
    limb={}
    for S,s in(("Left","_l"),("Right","_r")): limb.update({"clavicle"+s:(S+"Shoulder",S+"Arm","upperarm"+s),"upperarm"+s:(S+"Arm",S+"ForeArm","lowerarm"+s),"lowerarm"+s:(S+"ForeArm",S+"Hand","hand"+s),"thigh"+s:(S+"UpLeg",S+"Leg","calf"+s),"calf"+s:(S+"Leg",S+"Foot","foot"+s),"foot"+s:(S+"Foot",S+"ToeBase","ball"+s)})
    leg=lambda p,a,b,c:np.linalg.norm(p[a]-p[b])+np.linalg.norm(p[b]-p[c]); k=leg(RP,I["thigh_l"],I["calf_l"],I["foot_l"])/leg(rest,i["LeftUpLeg"],i["LeftLeg"],i["LeftFoot"])
    A={}
    for b,(x,y,ch) in limb.items(): A[b]=fb(RP[I[ch]]-RP[I[b]],rest[i[y]]-rest[i[x]]) if "foot" not in b else np.eye(3)
    NF=30; rows=[]; NQ=[]
    def samp(X,t): f=min(int(t),n-2); return X[f]*(1-(t-f))+X[f+1]*(t-f)
    def orth(R): U,_,V=np.linalg.svd(R); return U@V
    dr=(P[a0+L,0]-P[a0,0]); 
    C0=np.zeros((NF+1,len(BN),3,3)); H=np.zeros((NF+1,3))
    for f in range(NF+1):
        u=f/NF; t=a0+u*L; w=0
        # blend the seam: near the end lean toward the frames just before the start
        g=samp(G,t); p=samp(P,t)-dr*u
        if u>.72 and t-L>=0: w=(u-.72)/.28; w=w*w*(3-2*w); g=g*(1-w)+samp(G,t-L)*w; p=p*(1-w)+(samp(P,t-L)-dr*(u-1))*w
        g=np.array([orth(x) for x in g]); H[f]=(p[0]-P[a0,0])*k; H[f,2]=p[0,2]*k
        for b in BN:
            j=I[b]
            if b=="root": C0[f,j]=RR[j]; continue
            if b=="pelvis": R=g[0]
            elif b in pairs: R=g[i[pairs[b][0]]]; q=dict(spine_01=.5,spine_03=.5,neck_01=.5).get(b); R=orth(R*(1-q)+g[0 if b=="spine_01" else i["Spine"] if b=="spine_03" else i["Spine1"]]*q) if q else R
            elif b in A: R=g[i[limb[b][0]]]@A[b]
            elif b.startswith("hand"): s="Left" if b.endswith("_l") else "Right"; R=g[i[s+"ForeArm"]]@A["lowerarm"+b[-2:]]
            elif b.startswith("ball"): s="Left" if b.endswith("_l") else "Right"; R=g[i[s+"ToeBase"]] if s+"ToeBase" in i else g[i[s+"Foot"]]
            else: R=np.eye(3)
            C0[f,j]=R@RR[j]
    H[:,:2]-=H[:,:2].mean(0); 
    # put the lowest foot on the ground
    pos=np.zeros((NF+1,len(BN),3)); Lp=np.array([RR[PAR[j]].T@(RP[j]-RP[PAR[j]]) if PAR[j]>=0 else RP[j] for j in range(len(BN))])
    for f in range(NF+1):
        for j in range(1,len(BN)): pos[f,j]=H[f] if BN[j]=="pelvis" else pos[f,PAR[j]]+C0[f,PAR[j]]@Lp[j]
    bl=np.minimum(pos[:,I["ball_l"],2],pos[:,I["ball_r"],2]); dz=RP[I["ball_l"],2]-np.percentile(bl,8); H[:,2]+=dz; pos[1:,:,:]=pos[1:,:,:]
    loc=[]
    for f in range(NF+1):
        r=[]
        for j in range(len(BN)):
            if PAR[j]<0: r.append(list(map(float,T[j]))); continue
            R=C0[f,PAR[j]].T@C0[f,j]; q=mq(R); t=(RR[0].T@(H[f]-RP[0]) if BN[j]=="pelvis" else Lp[j]); r.append([*map(float,t),*map(float,q)])
        loc.append(r)
    dur=L*ft*k**.5; OUT[tag]=dict(L=dur,B=BN,P=loc,stride=sp*L*ft*k); fl=pos[:-1,I["foot_l"],2]; F=np.fft.rfft(fl-fl.mean()); ph=np.angle(F[1])/(2*np.pi); OUT[tag]["phase"]=float(ph)
    print(tag,name,"seam %.0f frames %d-%d stride %.0f cm, real %.0f cm/s, cadence %.2f/s, bounce %.1f, phase %.3f, ball low %.1f, ankle hi %.0f"%(e**.5,a0,a0+L,sp*L*ft*k,sp,1/(L*ft),np.ptp(H[:,2]),ph,bl.min()+dz,fl.max()+dz))
import sys
for a in sys.argv[1:]: do(*a.split("="))
json.dump(OUT,open("C:/BattleOfGods/Saved/runs_new.json","w"))
