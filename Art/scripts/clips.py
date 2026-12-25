import numpy as np, glob, os; from bvh import load
for f in sorted(glob.glob(r"C:\BattleOfGods\Art\mocap\*.bvh")):
    k = os.path.basename(f)[:-4]; N, par, off, G, P = load(k); i = {n: j for j, n in enumerate(N)}; sh = P[:, i['Spine1'], 2]; L, R = P[:, i['LeftHand'], 2]-sh, P[:, i['RightHand'], 2]-sh; hip = P[:, 0, 2]; v = np.linalg.norm(np.gradient(P[:, i['RightHand']], axis=0), axis=1)*20+np.linalg.norm(np.gradient(P[:, i['LeftHand']], axis=0), axis=1)*20; F = -G[:, 0, :, 1]; yaw = np.degrees(np.unwrap(np.arctan2(F[:, 0], -F[:, 1])))
    print(k, "frames", len(P))
    w = 40
    for a in range(0, len(P)-w+1, w): b = a+w; print(f"   {a:4d} hip {hip[a:b].mean():.2f}±{np.ptp(hip[a:b]):.2f} handL {L[a:b].mean():+.2f} handR {R[a:b].mean():+.2f} speed {v[a:b].mean():.1f} yaw {yaw[a:b].mean():.0f}±{np.ptp(yaw[a:b]):.0f} drift {np.linalg.norm(np.ptp(P[a:b,0,:2],axis=0)):.2f}")
