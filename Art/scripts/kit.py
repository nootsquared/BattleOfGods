"""Shared modelling helpers for the Colosseum kit. Units: metres. Run inside Blender."""
import bpy, bmesh, math, random, os
import numpy as np
from mathutils import Vector, noise
ART = r"C:\BattleOfGods\Art"

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)

def mesh_obj(name, verts, faces, smooth=True, uvs=None, mats=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    me.validate(); me.update()
    if uvs is not None:
        l = me.uv_layers.new(name="UVMap")
        for lp in me.loops: l.data[lp.index].uv = uvs[lp.vertex_index]
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    for p in me.polygons: p.use_smooth = smooth
    return ob

def grid(name, P, close_u=False, uv=None, flip=False):
    """P: (rows, cols, 3) array -> quad sheet."""
    R, C, _ = P.shape
    V = P.reshape(-1, 3); F = []
    for r in range(R - 1):
        for c in range(C if close_u else C - 1):
            a, b = r*C + c, r*C + (c+1) % C
            q = (a, b, b + C, a + C)
            F.append(q[::-1] if flip else q)
    return mesh_obj(name, V, F, uvs=None if uv is None else uv.reshape(-1, 2))

def join(obs, name):
    obs = [o for o in obs if o]
    with bpy.context.temp_override(active_object=obs[0], selected_editable_objects=obs, selected_objects=obs, object=obs[0]):
        bpy.ops.object.join()
    obs[0].name = name; obs[0].data.name = name
    return obs[0]

def apply_mods(ob):
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    ob.modifiers.clear(); old = ob.data; ob.data = me; bpy.data.meshes.remove(old)

def chip(ob, seed=0, amount=.03, scale=2.0, thresh=.25, zr=None):
    """Knock irregular chips out of a surface: pushes verts inward where noise peaks."""
    off = Vector((seed*13.1, seed*7.7, seed*3.3))
    me = ob.data; N = [v.normal.copy() for v in me.vertices]
    for v, n in zip(me.vertices, N):
        if zr and not (zr[0] <= v.co.z <= zr[1]): continue
        k = noise.noise(v.co*scale + off) + .45*noise.noise(v.co*scale*2.7 + off)
        if k > thresh: v.co -= n*min(1, (k - thresh)*5)*amount
    me.update()

def mat(name, col):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True; m.diffuse_color = (*col, 1)
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = .75
    return m

def lathe(name, prof, seg=96, close=True):
    """prof: list of (radius, z) bottom->top."""
    a = np.linspace(0, 2*math.pi, seg, endpoint=False)
    p = np.array(prof)
    P = np.stack([p[:, 0:1]*np.cos(a), p[:, 0:1]*np.sin(a), np.repeat(p[:, 1:2], seg, 1)], -1)
    ob = grid(name, P, close_u=True)
    if close:
        bm = bmesh.new(); bm.from_mesh(ob.data)
        bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary]); bm.to_mesh(ob.data); bm.free()
    return ob

def arc(cx, cz, r, a0, a1, n=10, rx=None):
    """profile arc in degrees; rx stretches radially."""
    rx = rx or r
    return [(cx + rx*math.cos(math.radians(t)), cz + r*math.sin(math.radians(t))) for t in np.linspace(a0, a1, n)]

def box(name, sx, sy, sz, loc=(0, 0, 0), bevel=.03, seg=3, cuts=0):
    bpy.ops.mesh.primitive_cube_add(size=1); ob = bpy.context.object; ob.name = name
    for v in ob.data.vertices: v.co = Vector((v.co.x*sx, v.co.y*sy, v.co.z*sz)) + Vector(loc)
    if cuts:
        bm = bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=cuts, use_grid_fill=True); bm.to_mesh(ob.data); bm.free()
    if bevel:
        m = ob.modifiers.new("b", "BEVEL"); m.width = bevel; m.segments = seg; m.limit_method = 'ANGLE'; m.harden_normals = False
        apply_mods(ob)
    for p in ob.data.polygons: p.use_smooth = True
    return ob

def sweep(name, path, normals, width, thick, prof=None):
    """Sweep a ribbon profile along path. prof: list of (across -1..1, height 0..1). normals: outward ribbon normal per point."""
    prof = prof or [(-1, 0), (-1, .75), (-.86, 1), (-.7, .8), (-.35, .45), (0, .35), (.35, .45), (.7, .8), (.86, 1), (1, .75), (1, 0)]
    rows = []
    n = len(path)
    for i in range(n):
        p = Vector(path[i]); t = (Vector(path[min(i+1, n-1)]) - Vector(path[max(i-1, 0)])).normalized()
        nn = Vector(normals[i]).normalized(); s = t.cross(nn).normalized()
        w = width(i/(n-1)) if callable(width) else width; h = thick(i/(n-1)) if callable(thick) else thick
        rows.append([p + s*a*w + nn*b*h for a, b in prof])
    ob = grid(name, np.array([[tuple(v) for v in r] for r in rows]), close_u=True)
    bm = bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(ob.data); bm.free()
    return ob

def bake_masks(ob, rays=20, dist=None, seed=1, var=0.0):
    """Vertex colour 'Mask': R occlusion (1 open), G exposed edge wear, B per-piece variation, A crevice ink."""
    from mathutils.bvhtree import BVHTree
    me = ob.data; me.update()
    dist = dist or max(ob.dimensions)*.18 or .3
    bvh = BVHTree.FromPolygons([v.co for v in me.vertices], [p.vertices for p in me.polygons])
    n = len(me.vertices); co = np.zeros(n*3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    no = np.array([v.normal[:] for v in me.vertices])
    e = np.zeros(len(me.edges)*2, int); me.edges.foreach_get("vertices", e); e = e.reshape(-1, 2)
    d = co[e[:, 1]] - co[e[:, 0]]; L = np.linalg.norm(d, axis=1) + 1e-9; d /= L[:, None]
    cur = np.zeros(n); cnt = np.zeros(n) + 1e-9
    for a, b, s in ((e[:, 0], e[:, 1], 1), (e[:, 1], e[:, 0], -1)):
        np.add.at(cur, a, s*np.einsum('ij,ij->i', d, no[a])); np.add.at(cnt, a, 1)
    cur /= cnt                                   # + concave, - convex
    for _ in range(1):
        s = np.zeros(n); np.add.at(s, e[:, 0], cur[e[:, 1]]); np.add.at(s, e[:, 1], cur[e[:, 0]]); cur = .5*cur + .5*s/cnt
    rng = random.Random(seed)
    dirs = []
    while len(dirs) < rays:
        v = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1)))
        if v.length > .1: dirs.append(v.normalized())
    ao = np.ones(n)
    for i, v in enumerate(me.vertices):
        nn = v.normal; o = v.co + nn*.004; hit = tot = 0.
        for q in dirs:
            c = q.dot(nn)
            if c < 0: q = -q; c = -c
            tot += c; r = bvh.ray_cast(o, q, dist)
            if r[0] is not None: hit += c*(1 - r[3]/dist)
        ao[i] = 1 - hit/max(tot, 1e-6)
    ink = np.clip((cur - .10)*3.2, 0, 1); edge = np.clip((-cur - .10)*3.2, 0, 1)
    ca = me.color_attributes.new("Mask", 'BYTE_COLOR', 'POINT')
    old = me.attributes.get("var"); vv = np.full(n, var)
    if old: old.data.foreach_get("value", vv)
    buf = np.stack([ao, edge, vv, ink], 1).astype(np.float32)
    ca.data.foreach_set("color", buf.ravel()); me.color_attributes.active_color = ca
    return ob

def set_var(ob, val):
    a = ob.data.attributes.get("var") or ob.data.attributes.new("var", 'FLOAT', 'POINT')
    a.data.foreach_set("value", np.full(len(ob.data.vertices), val, np.float32)); return ob

def tris(ob): return sum(len(p.vertices)-2 for p in ob.data.polygons)

def acanthus(name, H, W, curl=.32, bell=None, nu=21, nv=44, lobes=4, seed=0):
    """One acanthus leaf standing at y=0, face toward -Y... built in a local frame: x across, z up, y outward."""
    rnd = random.Random(seed); P = np.zeros((nv, nu, 3))
    j = [rnd.uniform(-.03, .03) for _ in range(9)]
    for r in range(nv):
        v = r/(nv-1)
        for c in range(nu):
            u = 2*c/(nu-1) - 1; a = abs(u)
            env = (.62 + .55*math.sin(math.pi*min(1, v*1.12)**.8))*(1 if v < .62 else max(.0, 1 - ((v-.62)/.38)**2.1)**.62)
            ph = v*lobes + .1 + j[int(v*lobes) % 9]; f = ph % 1
            notch = 1 - .42*math.exp(-((min(f, 1-f))/.13)**2)               # deep eyes between lobes
            fing = 1 - .13*abs(math.sin(math.pi*ph*3))**6                    # small fingers on each lobe
            x = u*W*.5*env*(1 - (1-notch*fing)*a**1.3)
            s = min(1.0, v + .15*a*(1-v))                                     # veins sweep upward
            # spine: rises, leans out, then rolls over at the tip
            t = max(0, (s-.66)/.34); ang = t*math.radians(205); R = curl*H*.5
            if t <= 0: z = s/.66*H*.80; y = .10*H*(s/.66)**2.2
            else: z = H*.80 + R*math.sin(ang)*1.0; y = .10*H + R*(1-math.cos(ang))*1.0
            rib = .055*H*math.exp(-(u/.10)**2)*(1-.6*v)
            fur = .030*H*math.sin(math.pi*2*(ph*1.0 - a*.55))*a**.8*(1-t)     # furrows radiate to lobe tips
            fold = .016*H*math.cos(math.pi*a*5)*(1-a)
            cup = -.07*H*a**2*(1-.4*t) if t <= 0 else -.05*H*a**2
            o = rib + fur + fold + cup
            ny, nz = (math.cos(ang), -math.sin(ang)) if t > 0 else (1, 0)
            if t > 0: ny, nz = math.cos(ang), -math.sin(ang)
            P[r, c] = (x, y + o*ny, z + o*nz)
    ob = grid(name, P)
    m = ob.modifiers.new("s", "SOLIDIFY"); m.thickness = .035*H; m.offset = -1; apply_mods(ob)
    for p in ob.data.polygons: p.use_smooth = True
    return ob

def nick(ob, pts, size, seed=0):
    """Fracture chips: subtract jagged low-poly stones so breaks have crisp conchoidal faces."""
    rnd = random.Random(seed); bm = bmesh.new()
    for k, p in enumerate(pts):
        s = size*rnd.uniform(.55, 1.5); sc = Vector((rnd.uniform(.7, 1.5), rnd.uniform(.7, 1.5), rnd.uniform(.6, 1.3)))
        r = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=s)
        sc.z *= rnd.choice([.6, 1, 1.9])
        for v in r['verts']: v.co = Vector((v.co.x*sc.x, v.co.y*sc.y, v.co.z*sc.z))*rnd.uniform(.78, 1.2) + Vector(p)
    me = bpy.data.meshes.new("cut"); bm.to_mesh(me); bm.free(); c = bpy.data.objects.new("cut", me); bpy.context.scene.collection.objects.link(c)
    m = ob.modifiers.new("n", "BOOLEAN"); m.object = c; m.operation = 'DIFFERENCE'; m.solver = 'EXACT'
    apply_mods(ob); bpy.data.objects.remove(c); return ob

def box_edge_points(sx, sy, sz, c, n, rnd, vertical=True):
    """random points along a box's outer edges, weighted to corners and top"""
    P = []
    for _ in range(n):
        x, y = rnd.choice([-1, 1])*sx/2, rnd.choice([-1, 1])*sy/2; k = rnd.random()
        if k < .4: p = (x*rnd.uniform(-1, 1), y, rnd.choice([1, 1, -1])*sz/2)
        elif k < .8: p = (x, y*rnd.uniform(-1, 1), rnd.choice([1, 1, -1])*sz/2)
        else: p = (x, y, rnd.uniform(-.5, .5)*sz)
        P.append((p[0]+c[0], p[1]+c[1], p[2]+c[2]))
    return P

def finish(ob, angle=40, recalc=True):
    bm = bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    if recalc: bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data); bm.free()
    for p in ob.data.polygons: p.use_smooth = True
    ob.data.set_sharp_from_angle(angle=math.radians(angle)); return ob

def acanthus(name, H, W, curl=.12, seed=0, sides=4, res=(6, 17)):
    """Carved acanthus: midrib plus overlapping toothed lobes. Local frame x across, y outward, z up."""
    rnd = random.Random(seed); S = H*1.22; R = curl*H; s0 = S*.70; parts = []
    def spine(s):
        if s <= s0: t = s/s0; return .13*H*t*t, s0*.985*t, math.atan(.26*H*t/s0)
        a0 = math.atan(.26*H/s0); th = a0 + (s-s0)/R; y0, z0 = .13*H, s0*.985
        return y0 + R*(math.cos(a0)-math.cos(th)), z0 + R*(math.sin(th)-math.sin(a0)), th
    def put(x, s, h):
        y, z, th = spine(max(0, s)); return (x, y + h*math.cos(th), z - h*math.sin(th))
    def lobe(bx, bs, ang, L, spread, fingers, lift, bend=0):
        nr, nf = res; P = np.zeros((nr, nf, 3))
        for i in range(nr):
            q = (i/(nr-1))**.85
            for k in range(nf):
                f = 2*k/(nf-1)-1; ph = (f+1)/2*fingers; tri = 1-abs(2*(ph % 1)-1)
                if k == nf-1: tri = 0
                tooth = .78+.22*math.sin(math.pi/2*tri)**.8; ln = L*(1-.20*f*f)*tooth**(q*q)
                an = ang + f*spread + bend*q; x = bx + math.sin(an)*q*ln; s = bs + math.cos(an)*q*ln
                scoop = .055*H*(q*(1-q)*-1.6 + .75*q*q)
                ridge = .030*H*(tri-.45)*math.sin(math.pi*min(1, q*1.05)*.55)
                P[i, k] = put(x, s, lift + scoop + ridge - .020*H*f*f*q)
        o = grid("lobe", P); m = o.modifiers.new("s", "SOLIDIFY"); m.thickness = .022*H; m.offset = -1; apply_mods(o); parts.append(o)
    hw = W/2
    for i in reversed(range(sides)):                                     # top lobes sit behind lower ones
        v = i/(sides-1); bs = S*(.02+.50*v); L = hw*(1.22+.10*v-.10*(i == 0))*rnd.uniform(.96, 1.04)
        for sd in (-1, 1):
            lobe(sd*.012*H, bs, sd*math.radians(50-20*v+rnd.uniform(-3, 3)), L, math.radians(29), 4, .013*H*(sides-i), sd*-.30)
    lobe(0, S*.68, 0, S*.33, math.radians(34), 5, .014*H)                 # crown lobe rolls over
    n = 26; path = []; nor = []                                          # midrib
    for i in range(n):
        s = S*.90*i/(n-1); y, z, th = spine(s); path.append(Vector(put(0, s, .028*H))); nor.append(Vector((0, math.cos(th), -math.sin(th))))
    parts.append(sweep("rib", path, nor, lambda t: .060*H*(1-.78*t), lambda t: .055*H*(1-.6*t), [(-1, 0), (-.75, .55), (-.32, .62), (0, 1), (.32, .62), (.75, .55), (1, 0)]))
    return join(parts, name)

def orient(ob, want):
    """flip an open sheet if it faces away from want(center) -> direction"""
    t = sum(p.normal.dot(Vector(want(p.center)))*p.area for p in ob.data.polygons)
    if t < 0: ob.data.flip_normals()
    ob.data.update(); return ob
def closed(ob):
    bm = bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(ob.data); bm.free(); return ob

def crack_path(rnd, u0, z0, z1, wander=.32, step=.09, bias=0.):
    """brittle fracture: long straight snaps, hard kinks, width jumping between hairline and open shard"""
    P = [(u0, z0)]; sg = rnd.choice([-1, 1]); W = [rnd.uniform(.2, .5)]
    while P[-1][1] < z1:
        L = rnd.uniform(.16, .75)*min(1, wander*3); a = sg*rnd.uniform(.12, .78); off = P[-1][0]-u0-bias*(P[-1][1]-z0)
        if abs(off) > wander: a = -math.copysign(rnd.uniform(.3, .8), off)
        w1 = rnd.choice([.16, .25, .45, .8, 1.25]); n = max(2, int(L/step)); w0 = W[-1]
        for i in range(1, n+1):
            t = i/n; P.append((P[-1][0]+math.sin(a)*L/n+rnd.uniform(-.006, .006), P[-1][1]+math.cos(a)*L/n)); W.append(w0+(w1-w0)*t)
        sg = -sg if rnd.random() < .8 else sg
    n = len(P); return [(u, z, w*min(1, i/(n-1)*6+.03, (1-i/(n-1))*6+.03)) for i, ((u, z), w) in enumerate(zip(P, W))]
def crack_set(rnd, u0, z0, z1, branches=5, **k):
    main = crack_path(rnd, u0, z0, z1, **k); R = [(main, 1.0)]
    for _ in range(branches):
        u, z, w = main[rnd.randrange(len(main)//8, len(main)*7//8)]; L = rnd.uniform(.5, 1.9); sg = rnd.choice([-1, 1]); up = rnd.choice([1, 1, -1]); b = crack_path(rnd, 0, 0, L, wander=.12)
        R.append(([(u+sg*q*.75+p, z+up*q*.80, h*max(0, 1-q/L)**.8+.02) for p, q, h in b], .5))
    return R
def crack_mesh(name, sets, surf, half, lift, depth, rnd=None, prof=None):
    """surf(u, z) -> (point, outward normal, across). Closed ribbon following the fracture."""
    V = []; F = []
    for path, k in sets:
        base = len(V); m = len(prof); n = len(path)
        for i, (u, z, w) in enumerate(path):
            a, b = path[max(0, i-1)], path[min(n-1, i+1)]; d = Vector((b[0]-a[0], b[1]-a[1])).normalized(); q = Vector((d.y, -d.x)); hw = half*k*w+.004
            for s, h in prof:
                jx = rnd.uniform(-.16, .16)*hw if rnd else 0; jh = rnd.uniform(.5, 1.5) if rnd and h > 0 else 1
                p, nn = surf(u+q.x*(s*hw+jx), z+q.y*(s*hw+jx)); V.append(Vector(p)+Vector(nn)*(lift*h*jh if h >= 0 else depth*h))
        for i in range(n-1):
            for j in range(m): F.append((base+i*m+j, base+i*m+(j+1) % m, base+(i+1)*m+(j+1) % m, base+(i+1)*m+j))
        F.append(tuple(base+j for j in range(m))); F.append(tuple(base+(n-1)*m+j for j in reversed(range(m))))
    return closed(mesh_obj(name, V, F))
def volume(ob):
    bm = bmesh.new(); bm.from_mesh(ob.data); v = bm.calc_volume(); bm.free(); return v
def carve(ob, cutter):
    """fast manifold cut; refuses a result that ate more than the cutter could remove"""
    v0, vc = volume(ob), abs(volume(cutter)); keep = ob.data.copy()
    if ob.data.materials: cutter.data.materials.clear(); cutter.data.materials.append(ob.data.materials[0])
    m = ob.modifiers.new("c", "BOOLEAN"); m.object = cutter; m.operation = 'DIFFERENCE'; m.solver = 'MANIFOLD'; apply_mods(ob); v1 = volume(ob)
    if len(ob.data.polygons) == 0 or v0-v1 > vc*1.15+.002 or v0-v1 < vc*.02: print("CUT REJECTED", round(v0, 3), round(v1, 3), round(vc, 4)); ob.data = keep; ok = False
    else: ok = True
    if ob.data.materials and len(ob.data.materials) > 1: ob.data.polygons.foreach_set('material_index', [0]*len(ob.data.polygons)); [ob.data.materials.pop() for _ in range(len(ob.data.materials)-1)]
    bpy.data.objects.remove(cutter); return ok
GOLDSEAM = [(-1.1, -1), (-1.1, 1.5), (-.45, .7), (.1, .35), (.5, .9), (1.1, 1.4), (1.1, -1)]
CUT = [(-1, -1), (-1.35, 1), (1.35, 1), (1, -1)]
