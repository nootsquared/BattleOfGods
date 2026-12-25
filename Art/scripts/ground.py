"""The arena ground as real geometry. ground.py -- earth | paving | stones"""
import sys; sys.path.insert(0, r"C:\BattleOfGods\Art\scripts")
from arena import *
Z = np.load(ART+r"\blend\ground_fields.npz"); W = float(Z["W"]); K = Z["meso"].shape[0]
def at(f, x, y):
    f = Z[f] if isinstance(f, str) else f; u = np.clip((np.asarray(x)/W+.5)*K-.5, 0, K-1.001); v = np.clip((np.asarray(y)/W+.5)*K-.5, 0, K-1.001); i, j = u.astype(int), v.astype(int); a, b = u-i, v-j
    return (f[j, i]*(1-a)+f[j, i+1]*a)*(1-b)+(f[j+1, i]*(1-a)+f[j+1, i+1]*a)*b
MESO, BURY, GRAV = Z["meso"], Z["bury"], Z["grav"]
_a = ((np.arange(K)+.5)/K-.5)*W; _x, _y = np.meshgrid(_a, _a); _r = np.hypot(_x, _y); _sd = np.minimum.reduce([np.abs(_x)-3.3, np.abs(_y)-3.3, np.abs(_r-60)-1.15, _r-13.3])
MESO = np.where(_sd < 0, np.maximum(MESO, -.007), MESO); _k = np.exp(-(np.maximum(_sd, 0)/1.1)**2); MESO = MESO*(1-_k)+np.maximum(MESO, .002+.02*np.clip(BURY, -.2, 1))*_k      # sand banked against the paving, joints packed full
def mask(ob, ao, var):
    n = len(ob.data.vertices); ca = ob.data.color_attributes.new("Mask", 'BYTE_COLOR', 'POINT'); ca.data.foreach_set("color", np.stack([np.broadcast_to(ao, n), np.zeros(n), np.broadcast_to(var, n), np.zeros(n)], 1).astype('f4').ravel()); ob.data.color_attributes.active_color = ca
def fast(name, V, F, m):
    """triangles straight into a mesh"""
    me = bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set("co", V.astype('f4').ravel()); me.loops.add(F.size); me.loops.foreach_set("vertex_index", F.astype('i4').ravel()); me.polygons.add(len(F)); me.polygons.foreach_set("loop_start", np.arange(0, F.size, F.shape[1], dtype='i4')); me.polygons.foreach_set("use_smooth", np.ones(len(F), bool)); me.update(calc_edges=True); me.uv_layers.new(name="UVMap")
    me.uv_layers[0].data.foreach_set("uv", (V[F.ravel()][:, :2]/4).astype('f4').ravel()); ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); me.materials.append(M(m)); return ob
C.setdefault("Paving", (.6, .5, .36)); C.setdefault("Pebble", (.45, .38, .3)); C.setdefault("PavingDark", (.12, .1, .11))
what = sys.argv[sys.argv.index("--")+1]; reset(); rnd = random.Random(8); rg = np.random.default_rng(8)
if what == "earth":
    s = .34; n = int(2*125.8/s); ax = np.linspace(-125.8, 125.8, n); X, Y = np.meshgrid(ax, ax); J = rg.uniform(-.09, .09, (2, n, n)); X = X+J[0]; Y = Y+J[1]; V = np.stack([X, Y, at(MESO, X, Y)], -1).reshape(-1, 3); i = np.arange(n*n).reshape(n, n); q = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4); q = q[(np.hypot(V[q][..., 0], V[q][..., 1]) < 125.6).all(1)]
    u, inv = np.unique(q, return_inverse=True); o = fast("SM_Floor", V[u], inv.reshape(-1, 4), "Sand"); mask(o, 1, .5); print("earth", len(q)*2)
if what == "paving":
    B = Blocks(rnd, 2, breaks=.35); D = Blocks(rnd, 2, breaks=.35); cnt = 0
    def slab(p, dark=False, gap=.022):                                          # p: 4 corners, ccw from inner-right: (x-,y-) (x-,y+) (x+,y-) (x+,y+)
        global cnt
        p = np.array(p, float); c = p.mean(0); b = float(at(BURY, *c)); wear = b+.10*rnd.gauss(0, 1)
        if b > .50 or rnd.random() < .045+.10*max(0, b): return
        p = c+(p-c)*(1-gap/np.linalg.norm(p-c, axis=1)[:, None])+rg.normal(0, .010, (4, 2)); base = .004+rnd.gauss(0, .007)-max(0, b)*.012
        if rnd.random() < .10: base -= rnd.uniform(.01, .035)                    # sunk by a wheel
        tx_, ty_ = rnd.gauss(0, .006), rnd.gauss(0, .006); par = [p]
        if rnd.random() < .24:                                                  # split right across, halves slipped apart
            t = rnd.uniform(.3, .7); t2 = min(.8, max(.2, t+rnd.uniform(-.22, .22))); g = .008; a, d, e, f = p
            if rnd.random() < .5: par = [np.array([a, d, a+(e-a)*(t-g), d+(f-d)*(t2-g)]), np.array([a+(e-a)*(t+g), d+(f-d)*(t2+g), e, f])]
            else: par = [np.array([a, a+(d-a)*(t-g), e, e+(f-e)*(t2-g)]), np.array([a+(d-a)*(t+g), d, e+(f-e)*(t2+g), f])]
        gx = np.linspace(0, 1, 6); U, V_ = np.meshgrid(gx, gx); E = [(p[0]*(1-u)+p[2]*u)*(1-w)+(p[1]*(1-u)+p[3]*u)*w for u, w in zip(U.ravel(), V_.ravel())]; E = np.array(E); base = max(base, float(at(MESO, E[:, 0], E[:, 1]).max())+.011)      # a stone never lets the ground slice through it: sand on top is painted, not cut
        v = rnd.random()
        for q in par:
            dz = rnd.gauss(0, .005) if len(par) > 1 else 0; Q = []
            for w in q: top = base+dz+(w[0]-c[0])*tx_+(w[1]-c[1])*ty_; Q += [(*w, -.24), (*w, top)]
            (D if dark else B).quad(Q, v, .020); cnt += 1
    def road(sg, axis):
        t = 13.75
        while t < 122.4:
            L = rnd.uniform(.85, 1.55); e = [-3.3]+sorted(-3.3+6.6*(k+rnd.uniform(-.2, .2))/5 for k in range(1, 5))+[3.3]
            for a, b in zip(e, e[1:]):
                P = [(t, a), (t, b), (t+L, a), (t+L, b)]
                if axis: P = [(-y, x) for x, y in P]
                slab([(sg*x, sg*y) for x, y in P])
            t += L
    for sg in (1, -1): road(sg, 0); road(sg, 1)
    def rings(r0, r1, n, off=0, dark=lambda k: False):
        for k in range(n):
            a, b = 2*math.pi*(k+off)/n, 2*math.pi*(k+1+off)/n; A = lambda r, t: (r*math.cos(t), r*math.sin(t)); m = A((r0+r1)/2, (a+b)/2)
            if r0 > 20 and min(abs(m[0]), abs(m[1])) < 3.7: continue
            slab([A(r0, a), A(r0, b), A(r1, a), A(r1, b)], dark(k))
    rings(58.85, 60, 300, 0); rings(60, 61.15, 300, .5)
    for r0, r1, n, d in ((1.5, 2.7, 12, 0), (2.7, 3.9, 24, 0), (3.9, 5.1, 24, 1), (5.1, 6.3, 48, 1), (6.3, 7.5, 48, 1), (7.5, 8.7, 48, 1), (8.7, 9.9, 48, 1), (9.9, 11.1, 48, 0), (11.1, 12.2, 72, 0), (12.2, 13.3, 72, 2)):
        if d == 0: f = lambda k: False
        elif d == 2: f = lambda k: True
        elif n == 24: f = lambda k: k % 2 == 0
        else: ww = 1 if r0 > 7 else 2; f = lambda k, ww=ww, r0=r0: (k % 4) < (2 if r0 < 7.5 else 1)                          # sunburst of dark stone narrowing outward
        rings(r0, r1, n, 0, f)
    for k in range(8): a = math.pi*k/4; b = a+math.pi/4; slab([(.02*math.cos(a), .02*math.sin(a)), (.02*math.cos(b), .02*math.sin(b)), (1.5*math.cos(a), 1.5*math.sin(a)), (1.5*math.cos(b), 1.5*math.sin(b))], True, .012) if False else None
    B.add((0, 0, -.11), (1.05, 1.05, .125), .03, .02, .002)
    for q, nm in ((B.obj("SM_Paving", "Paving"), 0), (D.obj("SM_PavingDark", "PavingDark"), 0)): finish(q, recalc=False); bake_masks(q, 5, .25); print(q.name, tris(q))
    TP = []
    for o in (bpy.data.objects["SM_Paving"], bpy.data.objects["SM_PavingDark"]):
        co = np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
        for f in o.data.polygons:
            if f.normal.z > .55: q = co[list(f.vertices)][:, :2]; TP.append(np.vstack([q, np.repeat(q[-1:], 8-len(q), 0)]) if len(q) < 8 else q[:8])
    np.savez(ART+r"\blend\paving_tops.npz", P=np.array(TP), bury=BURY, W=W); print("slabs", cnt, "faces", len(TP))
if what == "stones":
    shapes = {}
    for sub in (1, 2):                                                          # 24 hand-broken pebble shapes each
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1); S = np.array([v.co[:] for v in bm.verts]); bm.verts.index_update(); F = np.array([[v.index for v in f.verts] for f in bm.faces]); bm.free(); L = []
        for k in range(24):
            P = S.copy()
            for _ in range(rnd.randint(6, 10)): d = rg.normal(size=3); d /= np.linalg.norm(d); lim = rnd.uniform(.42, .80); ov = np.maximum(P@d-lim, 0); P -= ov[:, None]*d
            P *= (1, rnd.uniform(.62, .95), rnd.uniform(.42, .7)); L.append(P)
        shapes[sub] = (L, F)
    n = 260000; r = 121.9*np.sqrt(rg.random(n)); a = rg.uniform(0, 2*np.pi, n); x, y = r*np.cos(a), r*np.sin(a); g = at(GRAV, x, y); wall = np.clip((r-114)/8, 0, 1)**2; keep = rg.random(n) < .006+.20*np.clip(g, 0, 1)**1.5+.12*wall; x, y, g, r = x[keep], y[keep], g[keep], r[keep]
    cl = rg.normal(0, 1, (900, 30, 2))*rg.uniform(.25, 1.3, (900, 1, 1)); cc = rg.uniform(-118, 118, (900, 1, 2)); cl = (cl+cc)[rg.random((900, 30)) < rg.uniform(.1, 1, (900, 1))]; ok = np.hypot(*cl.T) < 120; cl = cl[ok]; x = np.r_[x, cl[:, 0]]; y = np.r_[y, cl[:, 1]]; r = np.hypot(x, y)
    m = len(x); size = np.exp(rg.normal(-3.55, .52, m)); size = np.clip(size, .012, .16); big = rg.random(m) < .006; size[big] = rg.uniform(.12, .24, big.sum()); out = {"Pebble": ([], [], [], []), "Basalt": ([], [], [], [])}; off = dict(Pebble=0, Basalt=0)
    def put(cx, cy, s, mt):
        L, F = shapes[2 if s > .07 else 1]; P = L[rnd.randrange(24)]*s; t = rnd.uniform(0, 6.283); c_, s_ = math.cos(t), math.sin(t); tl = rnd.gauss(0, .22); P = np.stack([P[:, 0], P[:, 1]*math.cos(tl)-P[:, 2]*math.sin(tl), P[:, 1]*math.sin(tl)+P[:, 2]*math.cos(tl)], 1)
        z = P[:, 2]; q = np.stack([P[:, 0]*c_-P[:, 1]*s_+cx, P[:, 0]*s_+P[:, 1]*c_+cy, z+float(at(MESO, cx, cy))+s*rnd.uniform(.02, .32)], 1); o = out[mt]; o[0].append(q); o[1].append(F+off[mt]); o[2].append(np.clip(.62+.5*z/s, .35, 1)); o[3].append(np.full(len(q), rnd.random())); off[mt] += len(q)
    for i in range(m):
        put(x[i], y[i], size[i], "Basalt" if rnd.random() < (.12+.5*max(0, r[i]-112)/10) else "Pebble")
        if size[i] > .085:                                                      # big ones shed small ones
            for _ in range(rnd.randint(3, 8)): d = size[i]*rnd.uniform(1.1, 3.2); t = rnd.uniform(0, 6.283); put(x[i]+d*math.cos(t), y[i]+d*math.sin(t), size[i]*rnd.uniform(.12, .34), "Pebble")
    for mt, nm in (("Pebble", "SM_Pebbles"), ("Basalt", "SM_PebblesDark")):
        V, F, A, R = (np.concatenate(q) for q in out[mt]); o = fast(nm, V, F, mt); o.data.set_sharp_from_angle(angle=math.radians(38)); mask(o, A, R); print(nm, len(out[mt][0]), len(F))
    B = Blocks(rnd, 2, breaks=.7)                                               # fallen chips of the wall, piled where they fell
    for k in range(900):
        c = rnd.choice([.25, .9, 1.45, 2.2, 2.75, 3.6, 4.2, 4.9, 5.7]); a = rnd.gauss(c, .10); q = 122.4-abs(rnd.gauss(0, 1.3)); s = .05+.34*rnd.random()**4; px, py = q*math.cos(a), q*math.sin(a); B.add((px, py, s*.3+float(at(MESO, px, py))), (s*rnd.uniform(.7, 1.4), s, s*.7), .03, .04, .5)
    q = B.obj("SM_Rubble", "Basalt"); finish(q, recalc=False); bake_masks(q, 5, .4)
save("ground_"+what)
