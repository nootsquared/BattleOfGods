"""Retarget motion capture to the 16-bone spectator, loop it, write bone matrices to a float texture."""
import os; os.environ["OPENCV_IO_ENABLE_OPENEXR"] = "1"
import numpy as np, json
from bvh import load
BN = "pelvis spine chest head Lup Lfo Lha Rup Rfo Rha Lth Lsh Lft Rth Rsh Rft".split(); PAR = [-1, 0, 1, 2, 2, 4, 5, 2, 7, 8, 0, 10, 11, 0, 13, 14]
SRC = "Hips LowerBack Spine1 Head LeftArm LeftForeArm LeftHand RightArm RightForeArm RightHand LeftUpLeg LeftLeg LeftFoot RightUpLeg RightLeg RightFoot".split()
TIPS = dict(M=dict(head=(0, -.03, 1.68), Lha=(.44, -.13, .71), Lft=(.21, -.12, .02)), F=dict(head=(0, -.03, 1.63), Lha=(.42, -.11, .68), Lft=(.17, -.11, .02)))
J = dict(M=dict(pelvis=(0, 0, .92), spine=(0, .01, 1.05), chest=(0, .02, 1.20), head=(0, -.01, 1.45), Lup=(.185, .02, 1.345), Lfo=(.295, 0, 1.075), Lha=(.39, -.08, .845), Lth=(.10, 0, .90), Lsh=(.155, -.02, .50), Lft=(.19, .05, .08)),
         F=dict(pelvis=(0, 0, .90), spine=(0, .01, 1.02), chest=(0, .02, 1.16), head=(0, -.01, 1.405), Lup=(.165, .02, 1.305), Lfo=(.255, .01, 1.03), Lha=(.35, -.06, .80), Lth=(.095, 0, .88), Lsh=(.13, -.02, .48), Lft=(.155, .05, .08)))
def mir(p): return (-p[0], p[1], p[2])
def joints(s):
    d = dict(J[s]); [d.__setitem__("R"+k[1:], mir(v)) for k, v in list(d.items()) if k[0] == "L"]; return np.array([d[b] for b in BN], float)
def tips(s):
    d = J[s]; t = TIPS[s]; e = dict(pelvis=d['spine'], spine=d['chest'], chest=d['head'], head=t['head'], Lup=d['Lfo'], Lfo=d['Lha'], Lha=t['Lha'], Lth=d['Lsh'], Lsh=d['Lft'], Lft=t['Lft']); [e.__setitem__("R"+k[1:], mir(v)) for k, v in list(e.items()) if k[0] == "L"]; return np.array([e[b] for b in BN], float)
def align(a, b):
    a, b = a/np.linalg.norm(a), b/np.linalg.norm(b); v = np.cross(a, b); c = a @ b; K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3)+K+K @ K/(1+c)
CL = dict(E=[("13_26", 0, 48), ("13_26", 195, 248), ("13_27", 395, 445), ("13_29", 0, 70), ("22_16", 0, 73), ("56_02", 395, 478), ("14_24", 235, 300), ("13_27", 35, 85)],
          I=[("14_24", 115, 235), ("56_02", 235, 330), ("80_44", 70, 156), ("79_70", 0, 128), ("13_14", 0, 118), ("56_02", 60, 118)], S=[("13_05", 82, 198), ("13_05", 360, 474), ("14_30", 325, 429), ("13_05", 604, 734)], T=[("22_21", 0, 65)])
def smooth(x, k): p = np.pad(x, (k, k), mode='edge'); return np.convolve(p, np.ones(2*k+1)/(2*k+1), 'valid')
def clip(f, a, b, sex, m=9):
    N, par, off, G, P = CACHE.setdefault(f, load(f)); ix = [N.index(s) for s in SRC]; Jt, Tp = joints(sex), tips(sex); R = G[a:b][:, ix].copy(); rootp = P[a:b, 0].copy(); n = b-a
    F = -G[a:b, 0, :, 1]; yaw = np.unwrap(np.arctan2(F[:, 0], -F[:, 1])); low = smooth(yaw, 12); keep = np.clip(low-low.mean(), -.45, .45)*.8; th = -(low-keep)                # face the arena, keep the natural sway
    c, s = np.cos(th), np.sin(th); Z = np.zeros((n, 3, 3)); Z[:, 0, 0] = c; Z[:, 0, 1] = -s; Z[:, 1, 0] = s; Z[:, 1, 1] = c; Z[:, 2, 2] = 1; R = np.einsum('nij,nbjk->nbik', Z, R)
    for k, bn in enumerate(BN):
        j = ix[k]; ch = [q for q in range(len(N)) if par[q] == j and np.linalg.norm(off[q]) > 1e-4]
        if bn in ("pelvis", "spine", "chest", "head"): continue
        d = off[ch[0]] if ch else off[j]; R[:, k] = R[:, k] @ align(Tp[k]-Jt[k], d)
    leg = lambda S_: S_; hc = np.percentile(rootp[:, 2], 80) if sex and f not in ("13_05", "14_30", "22_21") else 1.0; root = np.zeros((n, 3)); root[:, 2] = rootp[:, 2]-hc
    hx = np.stack([rootp[:, 0]-smooth(rootp[:, 0], 14), rootp[:, 1]-smooth(rootp[:, 1], 14)], 1); root[:, :2] = np.einsum('nij,nj->ni', Z[:, :2, :2], hx)*.9
    Q = np.zeros((n, 16, 3)); Q[:, 0] = Jt[0]+root
    for k in range(1, 16): Q[:, k] = Q[:, PAR[k]]+np.einsum('nij,j->ni', R[:, PAR[k]], Jt[k]-Jt[PAR[k]])
    foot = np.minimum(Q[:, 12, 2], Q[:, 15, 2])-.08; sit = f in ("13_05", "14_30", "22_21")
    Q[:, :, 2] -= (np.median(foot) if sit else np.percentile(foot, 25))                                      # feet meet the stone
    T = Q-np.einsum('nbij,bj->nbi', R, Jt); X = np.concatenate([R, T[..., None]], -1); L = n-m; Y = X[:L].copy()
    for i in range(m): w = (i+.5)/m; w = w*w*(3-2*w); Y[i] = X[L+i]*(1-w)+X[i]*w
    U, _, V = np.linalg.svd(Y[..., :3]); return np.concatenate([U @ V, Y[..., 3:]], -1)
CACHE = {}
def build(sex):
    rows, tab = [], {}; c = 0
    for g, L in CL.items():
        tab[g] = []
        for q in L: Y = clip(*q, sex); rows.append(Y); tab[g].append((c, len(Y))); c += len(Y)
    return np.concatenate(rows), tab
def exr(path, im):
    """minimal uncompressed 32-bit float RGBA OpenEXR writer"""
    import struct
    h, w, _ = im.shape; at = lambda n, t, d: n.encode()+b"\0"+t.encode()+b"\0"+struct.pack("<i", len(d))+d; ch = b"".join(c.encode()+b"\0"+struct.pack("<iBBBBii", 2, 0, 0, 0, 0, 1, 1) for c in "ABGR")+b"\0"; box = struct.pack("<4i", 0, 0, w-1, h-1)
    hd = struct.pack("<ii", 20000630, 2)+at("channels", "chlist", ch)+at("compression", "compression", b"\0")+at("dataWindow", "box2i", box)+at("displayWindow", "box2i", box)+at("lineOrder", "lineOrder", b"\0")+at("pixelAspectRatio", "float", struct.pack("<f", 1))+at("screenWindowCenter", "v2f", struct.pack("<ff", 0, 0))+at("screenWindowWidth", "float", struct.pack("<f", 1))+b"\0"
    ln = w*16; st = len(hd)+8*h; f = open(path, "wb"); f.write(hd); f.write(struct.pack(f"<{h}Q", *[st+y*(ln+8) for y in range(h)]))
    for y in range(h): f.write(struct.pack("<ii", y, ln)); f.write(im[y][:, [3, 2, 1, 0]].T.astype("<f4").tobytes())
    f.close()
if __name__ == "__main__":
    import struct
    for s in "MF":
        X, tab = build(s); F = np.diag([1., -1, 1]); Y = np.zeros_like(X); Y[..., :3] = F @ X[..., :3] @ F; Y[..., 3] = X[..., 3] @ F*100; im = Y.reshape(len(Y), 48, 4).astype(np.float32); np.save(rf"C:\BattleOfGods\Art\mocap\anim_{s}.npy", X); json.dump(tab, open(rf"C:\BattleOfGods\Art\mocap\clips.json", "w"))
        exr(rf"C:\BattleOfGods\Art\textures\T_Crowd_{s}.exr", im); print(s, im.shape, float(np.abs(im[..., 3]).max()), tab if s == "M" else "")
