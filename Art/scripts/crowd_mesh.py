"""Spectators: dressed variants of two adult bodies. UV0=(bone a, bone b) UV1=(weight a, sway) colour=(ao, region, var, 1)"""
import sys; sys.path.insert(0, r"C:\BattleOfGods\Art\scripts")
from arena import *
from mathutils import Matrix
from crowd_anim import joints, tips, BN
SK, CA, CB, HA, WO = 0, 1, 2, 3, 4                                    # skin, main cloth, second cloth, hair, wood/gold trim
def body(sex):
    n = 'GEO-body_male_realistic' if sex == "M" else 'GEO-body_female_realistic'
    with bpy.data.libraries.load(ART+r"\blend\humans_src.blend") as (a, b): b.objects = [n]
    o = b.objects[0]; o.modifiers.clear(); o.parent = None; o.matrix_world = Matrix.Identity(4); bpy.context.scene.collection.objects.link(o); o.data.materials.clear(); return o
def pts(o): return np.array([v.co[:] for v in o.data.vertices])
def weights(P, sex, kind):
    """two strongest bones per vertex. kind: body | skirt | torso | bone name"""
    Jt, Tp = joints(sex), tips(sex); n = len(P)
    if kind in BN: k = BN.index(kind); return np.full(n, k), np.full(n, k), np.ones(n)
    if kind in ("torso", "skirt"):
        A = np.zeros(n, int); B = np.zeros(n, int); W = np.ones(n); z = P[:, 2]; hz = Jt[0][2]
        c0, c1, c2 = Jt[0][2], Jt[1][2]+.03, Jt[2][2]+.04
        for (lo, hi, a, b) in ((c0, c1, 0, 1), (c1, c2, 1, 2)): m = (z >= lo) & (z < hi); A[m] = a; B[m] = b; W[m] = 1-(z[m]-lo)/(hi-lo)
        m = z >= c2; A[m] = 2; B[m] = 2
        m = z < c0; t = np.clip((c0-z[m])/.22, 0, 1); s = np.clip(P[m, 0]/.13*.5+.5, 0, 1); left = s > .5; mid = t < .75
        A[m] = np.where(left, 10, 13); B[m] = np.where(mid & (np.abs(s-.5) > .22*t), 0, np.where(left, 13, 10)); W[m] = np.where(B[m] == 0, t, np.where(left, s, 1-s)); return A, B, W
    D = np.zeros((n, 16)); R = np.array([.16, .16, .19, .11, .062, .05, .05, .062, .05, .05, .10, .07, .06, .10, .07, .06])
    for k in range(16): d = Tp[k]-Jt[k]; t = np.clip(((P-Jt[k]) @ d)/(d @ d), 0, 1); D[:, k] = np.linalg.norm(P-Jt[k]-t[:, None]*d, axis=1)/R[k]
    for k, s in ((4, 1), (5, 1), (6, 1), (7, -1), (8, -1), (9, -1), (10, 1), (11, 1), (12, 1), (13, -1), (14, -1), (15, -1)): D[P[:, 0]*s < 0, k] = 99
    W = 1/(D+.03)**6; o = np.argsort(-W, 1)[:, :2]; a, b = W[np.arange(n), o[:, 0]], W[np.arange(n), o[:, 1]]; w = a/(a+b); return o[:, 0], o[:, 1], np.where(w > .93, 1, w)
def hull(P, z, A, dz=.02, c=(0, .01)):
    B = P[np.abs(P[:, 2]-z) < dz][:, :2]-np.array(c); D = np.stack([np.cos(A), np.sin(A)], 1); return (B @ D.T).max(0)
def garment(P, tz, bz, off, fold, nf, rnd, sex, long=False, belt=True, n=64, nz=26, slack=0.):
    """tunic: hangs from the shoulders, gathered at the belt, full below"""
    T = P[(np.abs(P[:, 0]) < .19 if sex == "M" else np.abs(P[:, 0]) < .17) | (P[:, 2] < .66)]; T = T[~((np.abs(T[:, 0]) > .22) & (T[:, 2] < 1.1) & (T[:, 2] > .55))]; A = np.linspace(0, 2*math.pi, n, endpoint=False); Q = []; ph = rnd.uniform(0, 6); wz = 1.02 if sex == "M" else 1.03; prev = None
    for k in range(nz):
        q = k/(nz-1); z = tz+(bz-tz)*q; r = hull(T, z, A)+off
        if z < wz: r = np.maximum(r, prev*.998); prev = r+.0045*(1 if not long else .55)
        else: prev = r
        if belt: r = r*(1-.06*math.exp(-((z-wz)/.035)**2))+.035*math.exp(-((z-wz-.07)/.05)**2)
        f = .5+.5*np.sin(A*nf+ph+1.2*np.sin(A*2+ph)+q*1.5); amp = fold*(min(1, max(0, (wz-z)*3.2)) if z < wz else .30); r = r+amp*f+slack
        Q.append(np.stack([r*np.cos(A), .01+r*np.sin(A), np.full(n, z)-(.02*f*(k == nz-1))], 1))
    top = Q[0]; nk = .075; cap = [np.stack([np.cos(A)*(nk+(np.hypot(top[:, 0], top[:, 1])-nk)*s), np.sin(A)*(nk+(np.hypot(top[:, 0], top[:, 1])-nk)*s), np.full(n, tz+(.095)*(1-s**1.6))], 1) for s in (0, .35, .7, .9)]
    return orient(grid("g", np.array(cap+Q), close_u=True), lambda c: (c.x, c.y, .25))
def sleeve(sex, s, L=.55, r0=.085, r1=.115):
    Jt = joints(sex); a, b = Vector(Jt[4 if s > 0 else 7]), Vector(Jt[5 if s > 0 else 8]); d = (b-a).normalized(); u = d.cross(Vector((0, 1, 0))).normalized(); w = d.cross(u); T = np.linspace(0, 2*math.pi, 15)[:-1]; P = []
    for t in np.linspace(-.12, L, 6): r = r0+(r1-r0)*max(0, t)/L; P.append([(a+(b-a)*t+(u*math.cos(x)+w*math.sin(x))*(r+.009*math.sin(x*4+t*5)))[:] for x in T])
    m = (a+b)/2; return orient(grid("sl", np.array(P), close_u=True), lambda c: (c-m)[:])
def sash(P, sex, rnd):
    """toga: broad folded band from the left shoulder to the right hip, tail over the back"""
    A = np.linspace(0, 2*math.pi, 65)[:-1]; T = P[(np.abs(P[:, 0]) < .19) | (P[:, 2] < .66)]; T = T[~((np.abs(T[:, 0]) > .22) & (T[:, 2] < 1.1) & (T[:, 2] > .55))]; Q = []; H = {}; hz = 1.38 if sex == "M" else 1.34
    for z in np.arange(.4, 1.5, .02): H[round(z, 2)] = hull(T, z, A, .025)
    zs = sorted(H); HH = np.array([H[z] for z in zs]); top = 1.17+.235*np.cos(A)
    for k in range(17):
        q = k/16; z = np.minimum(hz+.05, top)-q*(.52+.13*np.sin(A*1+2)); r = np.array([np.interp(zz, zs, HH[:, i]) for i, zz in enumerate(z)]); r = np.maximum(r, .13)+.050+.014*np.sin(q*26+A*2.0)*(1-.3*q)+.05*q; Q.append(np.stack([r*np.cos(A), .01+r*np.sin(A), z], 1))
    return orient(grid("tg", np.array(Q), close_u=True), lambda c: (c.x, c.y, .1))
def pick(o, test, off, noise_=0., name="h"):
    """lift part of the body surface off as hair or beard"""
    c = o.copy(); c.data = o.data.copy(); bpy.context.scene.collection.objects.link(c); bm = bmesh.new(); bm.from_mesh(c.data); bm.normal_update(); bmesh.ops.delete(bm, geom=[f for f in bm.faces if not all(test(v.co) for v in f.verts)], context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.normal_update()
    for v in bm.verts: edge = any(e.is_boundary for e in v.link_edges); v.co += v.normal*((.002 if edge else off)+noise_*(.5+.5*math.sin(v.co.x*170+math.sin(v.co.z*60)*2)*math.cos(v.co.y*150))*(not edge))
    bm.to_mesh(c.data); bm.free(); return c
def ball(c, r, seg=(10, 7)): bm = bmesh.new(); [setattr(v, 'co', Vector((v.co.x*r[0]+c[0], v.co.y*r[1]+c[1], v.co.z*r[2]+c[2]))) for v in bmesh.ops.create_uvsphere(bm, u_segments=seg[0], v_segments=seg[1], radius=1)['verts']]; me = bpy.data.meshes.new("b"); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new("b", me); bpy.context.scene.collection.objects.link(o); return o
def veil(P, sex):
    A = np.linspace(0, 2*math.pi, 41)[:-1]; hz = 1.64 if sex == "F" else 1.69; Q = []; H = P[P[:, 2] > hz-.24]; T = P[np.abs(P[:, 0]) < .2]
    for k in range(18):
        q = k/17; z = hz+.028-q*.62; op = np.exp(-(np.angle(np.exp(1j*(A+math.pi/2)))/.62)**2)                                  # opening for the face, toward -Y
        r = hull(P[np.abs(P[:, 0]) < .20], max(z, .9), A, .025, (0, -.02 if q < .4 else .01)) if z < hz-.01 else np.full(40, .05); r = np.where(np.isfinite(r), r, .05)+.028+.010*np.sin(A*9)*q; y = np.where(op > .25, -1, 1)
        zz = z+0*A; Q.append(np.stack([r*np.cos(A), (-.02 if q < .4 else .01)+r*np.sin(A)*(1-op*(.62 if .09 < q < .5 else 0)), zz], 1))
    return orient(grid("vl", np.array(Q), close_u=True), lambda c: (c.x, c.y+.02, .2))
def pennant(sex, rnd):
    Jt, Tp = joints(sex), tips(sex); g = Vector(Jt[9]).lerp(Vector(Tp[9]), .45); up = Vector((0, -1, .15)).normalized(); bm = bmesh.new(); rod(bm, g-up*.18, g+up*1.05, .013, 6); me = bpy.data.meshes.new("p"); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new("p", me); bpy.context.scene.collection.objects.link(o)
    P = np.zeros((7, 15, 3)); sd = Vector((-.25, 0, -1)).normalized()
    for i in range(7):
        for j in range(15): u, v = j/14, i/6; hgt = .40*(1-u*.72); p = g+up*(1.02-.20-(v-.5)*hgt)+sd*(u*.85); P[i, j] = (p+Vector((.05*math.sin(u*7+v), 0, 0)))[:]
    return o, grid("fl", P)
VAR = dict(ManTunic=("M", dict(tz=1.345, bz=.52, off=.014, fold=.030, nf=11), []), ManToga=("M", dict(tz=1.345, bz=.36, off=.014, fold=.026, nf=9, long=True), ["sash"]), Elder=("M", dict(tz=1.345, bz=.16, off=.016, fold=.026, nf=10, long=True), ["beard", "sash"]),
           Woman=("F", dict(tz=1.30, bz=.14, off=.012, fold=.026, nf=12, long=True), ["bun"]), Veiled=("F", dict(tz=1.30, bz=.16, off=.014, fold=.024, nf=11, long=True), ["veil"]), Waver=("M", dict(tz=1.345, bz=.52, off=.014, fold=.030, nf=12), ["pennant", "beard"]))
LOD = (1.0, .34, .13, .05)
def make(name):
    sex, g, ex = VAR[name]; rnd = random.Random(name); b = body(sex); P = pts(b); hz = P[:, 2].max(); Jt = joints(sex); parts = []
    hl = lambda c: c.z > hz-.235 and abs(c.x) < .11
    if "veil" not in ex: parts.append((pick(b, lambda c: hl(c) and (c.z > hz-.062-.035*max(0, min(1, (-c.y-.03)/.08))*-1 or (c.y > -.035+.02*math.sin(c.z*40) and c.z > hz-.20)) and not (c.y < -.085 and c.z < hz-.045), .013, .012), HA, "head", 260))
    if "beard" in ex: parts.append((pick(b, lambda c: hl(c) and c.y < -.045 and hz-.225 < c.z < hz-.155+.02*abs(c.x)*20*.4, .020, .012), HA, "head", 120))
    if "bun" in ex: parts.append((ball((0, .085, hz-.055), (.052, .050, .045)), HA, "head", 90)); parts.append((ball((0, -.005, hz-.05), (.093, .108, .020), (16, 4)), WO, "head", 60))
    if "veil" in ex: parts.append((veil(P, sex), CB, "veil", 420))
    G = garment(P, rnd=rnd, sex=sex, **g); parts.append((G, CA, "skirt", 900)); [parts.append((sleeve(sex, s), CA, "Lup" if s > 0 else "Rup", 90)) for s in (-1, 1)]
    if "sash" in ex: parts.append((sash(P, sex, rnd), CB, "torso", 700))
    if "pennant" in ex: a, f = pennant(sex, rnd); parts.append((a, WO, "Rha", 24)); parts.append((f, CB, "Rha*", 90))
    bz = g['bz']; bm = bmesh.new(); bm.from_mesh(b.data); lim = .205 if sex == "M" else .185
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(bz+.10 < v.co.z < g['tz']-.02 and abs(v.co.x) < (lim if v.co.z > .95 else .25) and not (v.co.z < 1.12 and abs(v.co.x) > .20+(1.12-v.co.z)*.12) for v in f.verts)], context='FACES'); bm.to_mesh(b.data); bm.free(); parts.append((b, SK, "body", 1300 if bz > .4 else 1000))
    for L, k in enumerate(LOD):
        out = []
        for o, reg, wk, budget in parts:
            c = o.copy(); c.data = o.data.copy(); bpy.context.scene.collection.objects.link(c); m = c.modifiers.new("t", "TRIANGULATE"); apply_mods(c); m = c.modifiers.new("d", "DECIMATE"); m.ratio = min(1, budget*k/max(1, len(c.data.polygons))); m.use_symmetry = False; apply_mods(c); q = pts(c)
            if wk == "veil": A_, B_, W_ = weights(q, sex, "torso"); hd = q[:, 2] > Jt[3][2]-.02; A_[hd] = 3; B_[hd] = 3; W_[hd] = 1
            else: A_, B_, W_ = weights(q, sex, wk.strip("*"))
            sway = np.zeros(len(q))
            if wk == "Rha*": g0 = q[:, 2].max(); sway = np.clip((g0-q[:, 2])/.8, 0, 1)
            if wk == "skirt": sway = np.clip((.95-q[:, 2])/1.0, 0, 1)*.25
            me = c.data; me.materials.clear(); [me.uv_layers.remove(x) for x in list(me.uv_layers)]; li = np.array([l.vertex_index for l in me.loops]); u0 = me.uv_layers.new(name="u0"); u1 = me.uv_layers.new(name="u1"); u0.data.foreach_set("uv", np.stack([A_[li], B_[li]], 1).astype(np.float32).ravel()); u1.data.foreach_set("uv", np.stack([W_[li], sway[li]], 1).astype(np.float32).ravel())
            set_var(c, .5); a = me.attributes.new("reg", 'FLOAT', 'POINT'); a.data.foreach_set("value", np.full(len(q), reg/4, np.float32)); out.append(c)
        ob = join(out, f"SM_Crowd_{name}_L{L}"); ob.data.materials.clear(); ob.data.materials.append(mat("Crowd", (.6, .5, .4))); finish(ob, 60, recalc=False); reg = np.zeros(len(ob.data.vertices), np.float32); ob.data.attributes["reg"].data.foreach_get("value", reg); bake_masks(ob, 10, .22); ca = ob.data.color_attributes["Mask"]; col = np.zeros(len(ca.data)*4, np.float32); ca.data.foreach_get("color", col); col = col.reshape(-1, 4); vi = np.arange(len(reg)) if ca.domain == 'POINT' else np.array([l.vertex_index for l in ob.data.loops]); col[:, 1] = reg[vi]; col[:, 3] = 1; ca.data.foreach_set("color", col.ravel()); print(ob.name, tris(ob), len(ob.data.vertices), flush=True)
    for o, *_ in parts: bpy.data.objects.remove(o)
if __name__ == "__main__":
    n = sys.argv[sys.argv.index("--")+1]; reset(); make(n); save("crowd_"+n)
