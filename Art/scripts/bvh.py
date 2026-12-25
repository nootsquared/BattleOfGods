"""Read CMU motion capture (BVH) into global joint rotations and positions, z-up metres, facing -Y."""
import numpy as np, re
C = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float); S = .056444
def load(name, step=6):
    L = open(rf"C:\BattleOfGods\Art\mocap\{name}.bvh").read().split('MOTION'); par, off, names, ch = [], [], [], []; st = []; end = False
    for l in L[0].splitlines():
        w = l.split()
        if not w: continue
        if w[0] in ('ROOT', 'JOINT'): par.append(st[-1] if st else -1); names.append(w[1]); off.append(None); ch.append([]); cur = len(names)-1
        elif w[0] == 'End': end = True
        elif w[0] == '{': st.append(-9 if end else cur)
        elif w[0] == '}': 
            if st.pop() == -9: end = False
        elif w[0] == 'OFFSET' and not end: off[cur] = [float(x) for x in w[1:4]]
        elif w[0] == 'CHANNELS': ch[cur] = w[2:]
    M = L[1].strip().splitlines(); D = np.array([[float(x) for x in r.split()] for r in M[2:][::step]]); n = len(D); G = np.zeros((n, len(names), 3, 3)); P = np.zeros((n, len(names), 3)); c = 0
    def rot(ax, a):
        a = np.radians(a); k, s = np.cos(a), np.sin(a); R = np.zeros((n, 3, 3)); i, j, l = dict(X=(0, 1, 2), Y=(1, 2, 0), Z=(2, 0, 1))[ax]; R[:, i, i] = 1; R[:, j, j] = k; R[:, l, l] = k; R[:, j, l] = -s; R[:, l, j] = s; return R
    for j in range(len(names)):
        R = np.tile(np.eye(3), (n, 1, 1)); t = np.tile(np.array(off[j]), (n, 1))
        for q in ch[j]:
            v = D[:, c]; c += 1
            if q.endswith('position'): t[:, 'XYZ'.index(q[0])] = v+(off[j]['XYZ'.index(q[0])] if par[j] < 0 else 0)
            else: R = R @ rot(q[0], v)
        if par[j] < 0: G[:, j] = R; P[:, j] = t
        else: G[:, j] = G[:, par[j]] @ R; P[:, j] = P[:, par[j]]+np.einsum('nij,nj->ni', G[:, par[j]], t)
    G = C @ G @ C.T; P = P @ C.T*S; return names, par, np.array(off, float) @ C.T*S, G, P
