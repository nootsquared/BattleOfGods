import json,numpy as np
R=json.load(open("C:/BattleOfGods/Saved/gait2.json"))
def rot(q,v): u=q[:,:3]; w=q[:,3:]; return v+2*np.cross(u,np.cross(u,v)+w*v)
def yaw(q,q0=None):   # twist about z relative to first set's mean facing
    return np.degrees(2*np.arctan2(q[:,2],q[:,3]))
D={}
for k,r in R.items():
    P=np.array(r["P"]); L=r["L"]; n=len(P); root=P[:,0,:3]; sp=np.linalg.norm(root[-1]-root[0])/L*n/(n-1)
    g=P[:,:,:3]-root[:,None]*[1,1,0]; f=g[:,6]; v=(np.roll(f,-1,0)-np.roll(f,1,0))/(2*L/n); low=f[:,2]<f[:,2].min()+2.2; sv=np.median(v[low][:,:2],0)
    pv=g[:,1]; hd=g[:,3]; z=np.abs(np.fft.rfft(g[:,4,2]-g[:,4,2].mean())); cyc=int(np.argmax(z[1:7])+1)
    # chest and hip facing: horizontal direction from right to left hip/shoulder is unknown, so use the bone's rotation against the forward clip
    D[k]=P; ref=np.array(R["Rifle_Jog_Fwd"]["P"]) if 0 else P
    def face(b): # yaw of the bone axis that is most horizontal and sideways
        ax=np.eye(3)[2]; d=rot(P[:,b,3:],np.repeat(ax[None],n,0)); return np.degrees(np.arctan2(d[:,1],d[:,0]))
    un=lambda a: np.degrees(np.unwrap(np.radians(a)))
    h,c=un(face(1)),un(face(2)); print("%-24s L %.2f cyc %d root %4.0f foot(%4.0f %4.0f) hip side %.1f fwd %.1f up %.1f z %.0f head side %.1f up %.1f | hipYaw %4.0f+-%2.0f chestYaw %4.0f+-%2.0f"%(k,L,cyc,sp,sv[0],sv[1],np.ptp(pv[:,0]),np.ptp(pv[:,1]),np.ptp(pv[:,2]),pv[:,2].mean(),np.ptp(hd[:,0]),np.ptp(hd[:,2]),h.mean(),np.ptp(h)/2,c.mean(),np.ptp(c)/2))
