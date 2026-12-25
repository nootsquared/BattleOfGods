import json,numpy as np
R=json.load(open("C:/BattleOfGods/Saved/gait2.json")); DN=["Fwd","Fwd_Right","Right","Bwd_Right","Bwd","Bwd_Left","Left","Fwd_Left"]; O=[]
for st in("Unarmed","Pistol"):
    for g in("Walk","Jog"):
        for d in DN:
            r=R[f"{st}_{g}_{d}"]; P=np.array(r["P"]); n=len(P); L=r["L"]; z=P[:,4,2]; F=np.fft.rfft(z-z.mean()); c=int(np.argmax(np.abs(F[1:7]))+1); ph=np.angle(F[c])/(2*np.pi)   # z ~ cos(2pi c t + 2pi ph): peak at cycles = -ph
            sp=np.linalg.norm(P[-1,0,:3]-P[0,0,:3])/L*n/(n-1); O.append((c,ph,(sp if sp<900 else 600)*L/c)); print(st,g,d,"%d %.3f %.1f"%O[-1])
np.save("C:/BattleOfGods/Saved/gait2_tab.npy",np.array(O))
# free right hand of the forward run, seen from the chest
P=np.array(R["Unarmed_Jog_Fwd"]["P"]); h=P[:,9,:3]-P[:,2,:3]; print("right hand from chest: side %.0f..%.0f fwd %.0f..%.0f up %.0f..%.0f"%(h[:,0].min(),h[:,0].max(),h[:,1].min(),h[:,1].max(),h[:,2].min(),h[:,2].max()))
