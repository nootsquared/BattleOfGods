"""Arena wall kit. Flat space: x along wall, y toward arena (+), z up; bend() wraps it to the ring."""
import sys; sys.path.insert(0, r"C:\BattleOfGods\Art\scripts")
from kit import *
RAD = 75.0; BAYS = 48; BW = 2*math.pi*RAD/BAYS; HW = 22.0
C = dict(Basalt=(.20, .185, .20), Marble=(.86, .81, .72), Gold=(.83, .56, .17), Iron=(.12, .11, .12), Cloth=(.52, .09, .08), Relief=(.66, .53, .36), Dark=(.03, .025, .03), Wood=(.30, .19, .11), Sand=(.72, .56, .38), Ember=(1, .45, .1))
def M(n): return mat(n, C[n])
def bend(ob, R=RAD):
    """arena centre at origin; wall face at radius R - y, centred on +X"""
    for v in ob.data.vertices:
        a = v.co.x/R; r = R - v.co.y; v.co = Vector((r*math.cos(a), r*math.sin(a), v.co.z))
    return ob
_T = {}
def tmpl(seg=2):
    """unit stone. returns param coords in [-1,1] (continuous over faces), bevel offsets, faces"""
    if seg not in _T:
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.bevel(bm, geom=bm.edges[:]+bm.verts[:], offset=.04, segments=1 if seg == 1 else 2, profile=.6, affect='EDGES')
        if seg >= 3:
            big = [f for f in bm.faces if f.calc_area() > .5]; es = {e for f in big for e in f.edges}; bmesh.ops.subdivide_edges(bm, edges=list(es), cuts=5, use_grid_fill=True)
        V = np.array([v.co[:] for v in bm.verts]); bm.verts.index_update(); F = [[v.index for v in f.verts] for f in bm.faces]; bm.free()
        S = np.clip(V/.46, -1, 1); _T[seg] = (S, (V-S*.46)/.04, F)
    return _T[seg]
class Blocks:
    """fast builder for many hand-cut stones. seg 3 = hero stone with hewn faces and planar breaks"""
    def __init__(s, rnd, seg=2, hew=.012, breaks=0.): s.V = []; s.F = []; s.var = []; s.n = 0; s.r = rnd; s.seg = seg; s.hew = hew; s.breaks = breaks
    def _put(s, P, F, var, c, h):
        r = s.r
        if s.seg >= 3:
            o = Vector((r.uniform(0, 99), r.uniform(0, 99), r.uniform(0, 99)))
            for i, p in enumerate(P):
                v = Vector(p); P[i] = p + np.array(noise.noise_vector(v*1.7+o))*s.hew + np.array(noise.noise_vector(v*5+o))*s.hew*.35
        while r.random() < s.breaks:                                          # planar fracture across a corner or edge
            n = np.array([r.choice([-1, 1])*r.uniform(.3, 1), r.uniform(.5, 1.1), r.choice([-1, 1])*r.uniform(.3, 1)]); n /= np.linalg.norm(n)
            d = (P-c) @ n; lim = d.max()-r.uniform(.05, .20)*min(1, h[0], h[2]*1.6); over = d > lim
            P[over] -= np.outer(d[over]-lim, n)
            if r.random() < .5: break
        s.V.append(P); s.F += [[i+s.n for i in f] for f in F]; s.n += len(P); s.var.append(np.full(len(P), r.random() if var is None else var))
    def add(s, c, h, bev=.045, jit=.012, tilt=.004, var=None):
        S, O, F = tmpl(s.seg); r = s.r; J = np.array([[r.uniform(-jit, jit) for _ in range(3)] for _ in range(8)]); h = np.array(h, float)
        idx = ((S[:, 0] > 0)*4 + (S[:, 1] > 0)*2 + (S[:, 2] > 0)).astype(int); b = min(bev*r.uniform(.7, 1.5), h.min()*.45)
        P = S*(h-b) + O*b + J[idx]*np.abs(S).min(1)[:, None]**.5
        a = r.uniform(-tilt, tilt); ca, sa = math.cos(a), math.sin(a); P = np.stack([P[:, 0]*ca-P[:, 2]*sa, P[:, 1], P[:, 0]*sa+P[:, 2]*ca], 1)
        s._put(P+np.array(c), F, var, np.array(c, float), h)
    def quad(s, pts8, var=None, bev=.04):
        """hexahedron from 8 corners ordered by (x,y,z) sign bits"""
        S, O, F = tmpl(s.seg); Q = np.array(pts8, float); c = Q.mean(0); T = (S+1)/2
        ex = np.array([np.linalg.norm(Q[4]-Q[0]), np.linalg.norm(Q[2]-Q[0]), np.linalg.norm(Q[1]-Q[0])]); T = T*(1-2*bev/ex)+bev/ex + O*bev/ex
        P = sum(Q[i][None]*(np.where(i & 4, T[:, 0], 1-T[:, 0])*np.where(i & 2, T[:, 1], 1-T[:, 1])*np.where(i & 1, T[:, 2], 1-T[:, 2]))[:, None] for i in range(8))
        s._put(P, F, var, c, ex/2)
    def obj(s, name, m):
        ob = mesh_obj(name, np.concatenate(s.V), s.F); ob.data.materials.append(M(m)); a = ob.data.attributes.new("var", 'FLOAT', 'POINT'); a.data.foreach_set("value", np.concatenate(s.var).astype(np.float32)); return closed(ob)
def masonry(B, x0, x1, z0, z1, depth=.55, y=0, hr=(.95, 1.35), wr=(1.1, 2.5), hole=None, jit=.03):
    r = B.r; zs = [z0]
    while zs[-1] < z1-hr[0]*.6: zs.append(zs[-1]+r.uniform(*hr))
    k = (z1-z0)/(zs[-1]-z0); zs = [z0+(q-z0)*k for q in zs]; off = 0
    for a, b in zip(zs, zs[1:]):
        xs = [x0]; first = True
        while xs[-1] < x1-1e-6:
            w = r.uniform(*wr)*(r.uniform(.45, .7) if first and off else 1); first = False
            xs.append(x1 if x1-(xs[-1]+w) < wr[0]*.6 else xs[-1]+w)
        off ^= 1
        for p, q in zip(xs, xs[1:]):
            spans = [(p, q)]
            if hole:
                h = max(hole(a+.02), hole(b-.02))
                if h > 0:
                    spans = [t for t in ((p, min(q, -h)), (max(p, h), q)) if t[1]-t[0] > .12]
            for s, t in spans:
                g = .012; dy = r.uniform(-jit, jit) + (.07 if r.random() < .05 else 0)
                B.add(((s+t)/2, y-depth/2+dy, (a+b)/2), ((t-s)/2-g, depth/2, (b-a)/2-g), var=None)
def plane_back(x0, x1, z0, z1, y, m="Dark", hole=None):
    if hole:                                                            # two sheets hugging the opening
        zs = [z for z in np.linspace(z0, z1, 180)]; out = []
        for s_ in (-1, 1): o = orient(grid("back", np.array([[(s_*(max(.0, hole(z))+(x1-max(.0, hole(z)))*t), y, z) for t in (0, .5, 1)] for z in zs])), lambda c: (0, 1, 0)); o.data.materials.append(M(m)); out.append(set_var(o, .5))
        return join(out, "back")
    xs = np.linspace(x0, x1, 9); P = np.array([[(x, y, z) for x in xs] for z in (z0, z1)]); o = orient(grid("back", P), lambda c: (0, 1, 0)); o.data.materials.append(M(m)); set_var(o, .5); return o
def extrude_x(name, prof, x0, x1, m, n=13, var=.5):
    """moulding: profile (y,z) list run along x"""
    P = np.array([[(x, y, z) for x in np.linspace(x0, x1, n)] for y, z in prof]); o = orient(grid(name, P), lambda c: (0, 1, 0)); o.data.materials.append(M(m)); set_var(o, var); return o
def meander(x0, x1, z0, h, y, n=5, d=.10):
    """raised Greek key, built as one ribbon path per unit"""
    bm = bmesh.new(); W = (x1-x0)/n; t = h/9.0; bars = []
    U = W/10
    # unit cell drawn on a 10 x 7 grid: classic running key
    segs = [((0, 0), (8, 0)), ((8, 0), (8, 6)), ((8, 6), (2, 6)), ((2, 6), (2, 2.4)), ((2, 2.4), (5.4, 2.4)), ((5.4, 2.4), (5.4, 4.2)), ((8, 0), (10, 0))]
    for i in range(n):
        for (a, b), (c, e) in segs:
            X0, X1 = sorted((a, c)); Z0, Z1 = sorted((b, e)); bars.append((x0+i*W+X0*U-(t/2 if X0 != 0 else 0), x0+i*W+X1*U+(t/2 if X1 != 10 else 0), z0+t+Z0*(h-2*t)/6-t/2, z0+t+Z1*(h-2*t)/6+t/2))
    for a, b, c, e in bars:
        r = bmesh.ops.create_cube(bm, size=1)['verts']
        for v in r: v.co = Vector(((a+b)/2+v.co.x*(b-a), y+d/2+v.co.y*d, (c+e)/2+v.co.z*(e-c)))
        for v in r:
            if v.co.y > y+d/2: v.co.x += math.copysign(.028, (a+b)/2-v.co.x); v.co.z += math.copysign(.028, (c+e)/2-v.co.z)
        es = [q for q in {q for v in r for q in v.link_edges} if q.calc_length() > .3]
        if es: bmesh.ops.subdivide_edges(bm, edges=es, cuts=4)
    for v in bm.verts:
        if v.co.y > y+d*.5: v.co += Vector(noise.noise_vector(v.co*2.1))*.005
    me = bpy.data.meshes.new("key"); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new("key", me); bpy.context.scene.collection.objects.link(o); me.materials.append(M("Gold")); set_var(o, .5); return o
def crown(rnd, parts, x0=-BW/2, x1=BW/2, z=17.0):
    """string course, gilded key frieze, dentils, cornice: same height on every bay"""
    parts.append(extrude_x("str", [(-.2, z), (.10, z), (.24, z+.10), (.28, z+.18), (.28, z+.34), (.20, z+.40), (.10, z+.42), (.10, z+.56), (-.10, z+.60)], x0, x1, "Basalt", var=.35))
    bm = bmesh.new(); nb = 30                                                       # inlaid bead-and-bar in the hollow of the moulding
    for i in range(nb):
        x = x0+(x1-x0)*(i+.5)/nb; sx = .115 if i % 3 else .045
        for v in bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=6, radius=1)['verts']: v.co = Vector((x+v.co.x*sx*rnd.uniform(.97, 1.03), .10+v.co.y*.055, z+.49+v.co.z*.055))
    me = bpy.data.meshes.new("bd"); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new("bd", me); bpy.context.scene.collection.objects.link(o); me.materials.append(M("Gold")); parts.append(set_var(o, .6))
    parts.append(extrude_x("fr", [(-.10, z+.52), (-.10, z+2.0)], x0, x1, "Basalt", var=.1))
    parts.append(meander(x0, x1, z+.66, 1.16, -.10, 5, .075))
    parts.append(extrude_x("s2", [(-.10, z+1.88), (.10, z+1.90), (.10, z+1.98), (.20, z+2.02), (.22, z+2.10), (.14, z+2.16), (-.2, z+2.16)], x0, x1, "Basalt", var=.35))
    B = Blocks(rnd, 1); n = 22; w = (x1-x0)/n
    for i in range(n): B.add((x0+(i+.5)*w, .16, z+2.42), (w*.30, .17, .19), .025, .006)
    parts.append(B.obj("dent", "Marble"))
    parts.append(extrude_x("cor", [(-.2, z+2.14), (.05, z+2.16), (.05, z+2.62), (.36, z+2.64), (.40, z+2.74), (.52, z+2.86), (.72, z+2.98), (.80, z+3.06), (.80, z+3.24), (.86, z+3.28), (.86, z+3.42), (.80, z+3.48), (-.6, z+3.52)], x0, x1, "Marble"))
    B = Blocks(rnd); xs = np.linspace(x0, x1, 5)
    for a, b in zip(xs, xs[1:]): B.add(((a+b)/2, -.02, z+3.78), ((b-a)/2-.012, .66, .28), .05, .012)       # coping stones
    parts.append(B.obj("cop", "Marble"))
TOP = 28.0                                          # string course height: the inner wall towers 32 m over the sand
def wall_bay(seed, name, hole=None):
    rnd = random.Random(seed); parts = []; B = Blocks(rnd, 3, .022, .30)
    masonry(B, -BW/2, BW/2, 0, 1.7, .95, .38, (.8, .9), (1.6, 3.0), hole)
    masonry(B, -BW/2, BW/2, 1.7, TOP, .55, 0, hole=hole)
    st = B.obj("stones", "Basalt")
    parts.append(st)
    if hole: parts.append(plane_back(-BW/2, BW/2, 0, TOP, -.42, hole=lambda z: max(0, hole(z)-.25)))
    if not hole: parts.append(plane_back(-BW/2, BW/2, 0, TOP, -.16))
    parts.append(extrude_x("pl", [(.0, 1.86), (.16, 1.84), (.33, 1.74), (.39, 1.66), (.2, 1.62)][::-1], -BW/2, BW/2, "Basalt") if not hole else extrude_x("pl", [(.2, 1.62), (.39, 1.66), (.33, 1.74), (.16, 1.84), (0, 1.86)], -BW/2, -hole(1.7)-.75, "Basalt"))
    if hole: parts.append(extrude_x("pl", [(.2, 1.62), (.39, 1.66), (.33, 1.74), (.16, 1.84), (0, 1.86)], hole(1.7)+.75, BW/2, "Basalt"))
    crown(rnd, parts, z=TOP); return parts, rnd
def arch_hole(r, spring): return lambda z: r if z <= spring else (math.sqrt(max(0, r*r-(z-spring)**2)) if z < spring+r else 0)
def arch(rnd, r, spring, thick=.85, n=15, mat_="Marble", y0=-.5, y1=.22, key=True, jamb=True):
    B = Blocks(rnd, 3, .012, .25)
    for i in range(n):
        a, b = math.pi*i/n+.006, math.pi*(i+1)/n-.006; k = key and i == n//2; ro = r+thick*(1.28 if k else rnd.uniform(.97, 1.03)); yy = y1+(.14 if k else rnd.uniform(-.015, .015)); ri = r-(.06 if k else 0)
        P = [(rr*-math.cos(t), y, spring+rr*math.sin(t)) for t in (a, b) for y in (y0, yy) for rr in (ri, ro)]; B.quad(P)
    if jamb:
        for s in (-1, 1):
            z = 0
            while z < spring-.05:
                h = min(rnd.uniform(.75, 1.05), spring-z); h = spring-z if spring-z-h < .45 else h; w = thick*rnd.choice([1, 1.22]); B.add((s*(r+w/2), (y0+y1)/2+.03, z+h/2), (w/2-.008, (y1-y0)/2, h/2-.01)); z += h
    return B.obj("arch", mat_)
def spandrel(r, spring, y=-.06, top=17.0):
    """fills the wedge between curved arch and square coursing"""
    n = 25; T = np.linspace(0, math.pi, n); a = [(-r*math.cos(t), spring+r*math.sin(t)) for t in T]; R2 = r+2.6
    P = np.array([[(x, y, z) for x, z in a], [(-min(BW/2, R2)*max(-1, min(1, 1.35*math.cos(t))), y, spring+R2*min(1, 1.35*math.sin(t))) for t in T]]); o = orient(grid("sp", P), lambda c: (0, 1, 0)); o.data.materials.append(M("Basalt")); set_var(o, .35); return o
def tunnel(r, spring, depth, y=-.5):
    J = []; nt = 17; out = lambda k: [(-k, 0), (-k, spring*.5)]+[(-k*math.cos(t), spring+k*math.sin(t)) for t in np.linspace(0, math.pi, nt)]+[(k, spring*.5), (k, 0)]      # a closed sleeve round the passage: no sky between wall, arch and tunnel
    ri = out(r-.02); ro = out(r+1.5)
    for nm, A, YA, B_, YB, tgt in (("col", ri, y+.06, ro, y+.06, lambda c: (0, 1, 0)), ("jac", ro, y+.06, ro, y-depth-.4, lambda c: (c.x, 0, c.z-spring*.6)), ("inn", ri, y+.25, ri, y-.6, lambda c: (-c.x, 0, spring*.6-c.z))):
        g = orient(grid(nm, np.array([[(x, YA, z) for x, z in A], [(x, YB, z) for x, z in B_]])), tgt); g.data.materials.append(M("Basalt")); set_var(g, .3); J.append(g)
    e2 = mesh_obj("back", [(x, y-depth-.4, z) for x, z in ro], [list(range(len(ro)))]); e2.data.materials.append(M("Dark")); set_var(e2, .5); J.append(e2)
    a = [(-r, 0), (-r, spring*.5)] + [(-r*math.cos(t), spring+r*math.sin(t)) for t in np.linspace(0, math.pi, 17)] + [(r, spring*.5), (r, 0)]
    P = np.array([[(x, q, z) for x, z in a] for q in np.linspace(y, y-depth, 7)]); o = orient(grid("tun", P), lambda c: (-c.x, 0, spring*.6-c.z)); o.data.materials.append(M("Basalt")); set_var(o, .3)
    e = mesh_obj("end", [(x, y-depth, z) for x, z in a], [list(range(len(a)))]); e.data.materials.append(M("Dark")); set_var(e, .5); g = orient(grid('tf', np.array([[(x, q, .02) for q in np.linspace(.6, y-depth, 7)] for x in np.linspace(-r, r, 5)])), lambda c: (0, 0, 1)); g.data.materials.append(M('Sand')); set_var(g, .5); return [o, e, g]+J
def rod(bm, a, b, r, seg=8):
    a, b = Vector(a), Vector(b); d = b-a; q = d.to_track_quat('Z', 'Y'); v = bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=d.length)['verts']
    for p in v: p.co = q @ p.co + (a+b)/2
def portcullis(r, spring, y=-.95, lift=0.):
    bm = bmesh.new(); n = int(2*r/.52); hole = arch_hole(r, spring)
    for i in range(1, n):
        x = -r+2*r*i/n; top = spring+math.sqrt(max(0, r*r-x*x)); w = .055
        v = bmesh.ops.create_cube(bm, size=1)['verts']
        for p in v: p.co = Vector((x+p.co.x*w*2, y+p.co.y*w*1.5, lift+.32+(p.co.z+.5)*(top-.32)))
        v = bmesh.ops.create_cone(bm, cap_ends=True, segments=4, radius1=.01, radius2=.095, depth=.36)['verts']
        for p in v: p.co += Vector((x, y, lift+.18))
    z = .75
    while z < spring+r-.35:
        h = hole(z) if z > spring else r
        for dy in (-.07, .07):
            v = bmesh.ops.create_cube(bm, size=1)['verts']
            for p in v: p.co = Vector((p.co.x*2*h, y+dy+p.co.y*.045, lift+z+p.co.z*.15))
        for i in range(1, n):
            x = -r+2*r*i/n
            if abs(x) < h-.05:
                v = bmesh.ops.create_uvsphere(bm, u_segments=8, v_segments=5, radius=.052)['verts']
                for p in v: p.co = Vector((x+p.co.x, y+.10+p.co.y*.7, lift+z+p.co.z))
        z += .82
    me = bpy.data.meshes.new("port"); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new("port", me); bpy.context.scene.collection.objects.link(o); me.materials.append(M("Iron")); set_var(o, .5); return o
def sun_emblem(c, r, rnd):
    """relief sun, sunk in its socket: ringed dome, grooved flame rays alternating with straight ones"""
    P = []; prof = [(0, .30), (.10, .295), (.20, .27), (.29, .21), (.335, .13), (.35, .09), (.375, .125), (.40, .13), (.425, .09), (.44, .0)]
    T = np.linspace(0, 2*math.pi, 49)[:-1]; o = grid("dome", np.array([[(c[0]+r*q*math.cos(t), c[1]+r*h, c[2]+r*q*math.sin(t)) for t in T] for q, h in [(.001, .30)]+prof[1:]]), close_u=True); P.append(orient(o, lambda k: (0, 1, 0)))
    n = 16
    for i in range(n):
        a = 2*math.pi*i/n+math.pi/2; flame = i % 2; L = (.90 if not flame else .80)*rnd.uniform(.97, 1.02); m = 12; rows = []
        for j in range(m):
            t = j/(m-1); q = .46+(L-.46)*t; w = (.085 if not flame else .070)*(1-t**1.6)+.002; sw = (.10*math.sin(t*math.pi*1.7)*(1-.3*t) if flame else 0)
            d = Vector((math.cos(a), 0, math.sin(a))); x = Vector((-d.z, 0, d.x)); rows.append([tuple(Vector(c)+d*r*q+x*r*(sw+w*s)+Vector((0, r*h*(1-.45*t), 0))) for s, h in ((-1, 0), (-.8, .07), (-.12, .085), (0, .13), (.12, .085), (.8, .07), (1, 0))])
        P.append(orient(grid("ray", np.array(rows)), lambda k: (0, 1, 0)))
    ring_ = [(.955, -.02), (.955, .05), (.985, .10), (1.03, .11), (1.06, .06), (1.06, -.02)]
    P.append(orient(grid("rim", np.array([[(c[0]+r*q*math.cos(t), c[1]+r*h, c[2]+r*q*math.sin(t)) for t in T] for q, h in ring_]), close_u=True), lambda k: (0, 1, 0)))
    for o in P: o.data.materials.append(M("Gold")); set_var(o, rnd.random())
    return P
def band(z, hw, y1, prof, rnd, beads=True):
    """metal strap wrapping three sides of a pilaster, with rounded corners and a row of domed studs"""
    k = .09; pts = []
    for (x, y, a0, a1) in ((-hw+k, y1-k, 180, 90), (hw-k, y1-k, 90, 0)):
        pts += [(x+k*math.cos(math.radians(t)), y+k*math.sin(math.radians(t)), math.cos(math.radians(t)), math.sin(math.radians(t))) for t in np.linspace(a0, a1, 5)]
    pts = [(-hw, -.3, -1, 0), (-hw, y1*.5, -1, 0)]+pts[:5]+[(x, y1, 0, 1) for x in np.linspace(-hw+.2, hw-.2, 9)]+pts[5:]+[(hw, y1*.5, 1, 0), (hw, -.3, 1, 0)]
    J = [rnd.uniform(-.003, .003) for _ in pts]; o = orient(grid("band", np.array([[(x+nx*(d+j), y+ny*(d+j), z+h) for (x, y, nx, ny), j in zip(pts, J)] for d, h in prof])), lambda c: (c.x*.5, c.y, 0)); o.data.materials.append(M("Gold")); set_var(o, rnd.random()); P = [o]
    if beads:
        bm = bmesh.new(); zc = z+(prof[0][1]+prof[-1][1])/2; f = max(d for d, h in prof)*.62; n = 8
        S = [((-hw+.14+(2*hw-.28)*i/(n-1), y1+f, zc), (0, 1, 0)) for i in range(n)]+[((sg*(hw+f), y1*q, zc), (sg, 0, 0)) for sg in (-1, 1) for q in (.35, .62, .88)]
        for c, nn in S:
            for v in bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=6, radius=.066*rnd.uniform(.96, 1.04))['verts']: v.co += Vector(c)
        me = bpy.data.meshes.new("stud"); bm.to_mesh(me); bm.free(); q = bpy.data.objects.new("stud", me); bpy.context.scene.collection.objects.link(q); me.materials.append(M("Gold")); P.append(set_var(q, rnd.random()))
    return P
def pilaster(seed):
    rnd = random.Random(seed); parts = []; B = Blocks(rnd, 3, .018, .38)
    B.add((0, .45, .45), (1.28, .95, .45), .07); B.add((0, .42, 1.15), (1.16, .84, .24), .06); z = 1.4; k = 0; fy = lambda z: 1.5*.74*(1-.16*(z/26)); fw = lambda z: .98*(1-.16*(z/26))
    while z < 25.6:
        h = rnd.uniform(1.05, 1.5); h = 25.6-z if 25.6-z-h < .7 else h; w = fw(z); d = .74*(1-.16*(z/26))
        if k % 3 == 1: j = rnd.uniform(-.25, .25); B.add((-w/2+j/2, d*.75-.18, z+h/2), (w/2+j/2-.008, d*.75+.18, h/2-.012), .05); B.add((w/2+j/2, d*.75-.18, z+h/2), (w/2-j/2-.008, d*.75+.18, h/2-.012), .05)
        else: B.add((0, d*.75-.18, z+h/2), (w, d*.75+.18, h/2-.012), .055)
        z += h; k += 1
    st = B.obj("p", "Basalt")
    def surf(u, z):                                                       # unwrap front and flanks so cracks turn the corner
        w, y = fw(z), fy(z)
        if abs(u) <= w: return (u, y, z), (0, 1, 0)
        s = 1 if u > 0 else -1; return (s*w, y-(abs(u)-w), z), (s, 0, 0)
    cr = crack_set(rnd, rnd.uniform(-.35, .35), rnd.uniform(1.5, 2.2), rnd.uniform(20.5, 24.5), branches=10, bias=rnd.uniform(-.03, .03)) + crack_set(rnd, rnd.choice([-1, 1])*rnd.uniform(.6, 1.15), rnd.uniform(6, 10), rnd.uniform(15, 20), branches=3)
    for path in cr: carve(st, crack_mesh("cut", [path], surf, .062, .10, .16, None, CUT))
    parts.append(st); g = crack_mesh("seam", cr, surf, .062, -.014, .14, rnd, GOLDSEAM); g.data.materials.append(M("Gold")); parts.append(set_var(g, .85))
    cap = Blocks(rnd, 3, .008, .06); cap.add((0, .36, 25.74), (1.10, .94, .14), .05)                       # lower stone lip, so the strap sits in a groove
    cap.add((0, .36, 26.22), (.93, .80, .34), .02, var=.3); cap.add((0, .36, 26.70), (1.10, .94, .14), .05)
    neck = Blocks(rnd, 3, .006, 0); neck.add((0, .30, 27.33), (1.0, .86, .50), .05, tilt=0); nk = neck.obj("neck", "Basalt")
    bpy.ops.mesh.primitive_cylinder_add(vertices=56, radius=.435, depth=.34, location=(0, 1.16, 27.33), rotation=(math.pi/2, 0, 0)); cy = bpy.context.object; bpy.ops.object.transform_apply(); carve(nk, cy); nk.data.materials.clear(); nk.data.materials.append(M("Basalt")); nk.data.polygons.foreach_set('material_index', [0]*len(nk.data.polygons)); parts.append(nk)
    parts += sun_emblem((0, .995, 27.33), .405, rnd)
    cap.add((0, .40, 27.95), (1.20, 1.02, .16), .06); parts.append(cap.obj("cap", "Basalt"))
    parts += band(25.90, .95, 1.17, [(-.03, 0), (.045, .015), (.07, .05), (.07, .09), (.035, .125), (.03, .16), (.055, .20), (.06, .32), (.055, .44), (.03, .48), (.035, .515), (.07, .55), (.07, .59), (.045, .625), (-.03, .64)], rnd)
    return parts
def set_like(ob, rnd):
    """after booleans, give each loose stone one flat variation value"""
    me = ob.data; par = list(range(len(me.vertices)))
    def f(a):
        while par[a] != a: par[a] = par[par[a]]; a = par[a]
        return a
    for e in me.edges:
        a, b = f(e.vertices[0]), f(e.vertices[1]); par[a] = b
    ids = {}; vals = np.array([ids.setdefault(f(i), rnd.random()) for i in range(len(par))], np.float32)
    a = me.attributes.get("var") or me.attributes.new("var", 'FLOAT', 'POINT'); a.data.foreach_set("value", vals)
def seal(parts, name, R=RAD, rays=12, dist=1.6, doubles=True):
    ob = join(parts, name)
    if R: bend(ob, R)
    finish(ob, recalc=False); bake_masks(ob, rays, dist); print(name, tris(ob), flush=True); return ob
def save(name):
    bpy.ops.wm.save_as_mainfile(filepath=ART+rf"\blend\{name}.blend")
if __name__ == "__main__":
    what = sys.argv[sys.argv.index("--")+1]; reset()
    if what == "walls":
        for i, s in enumerate((11, 23, 37)): seal(wall_bay(s, "w")[0], "SM_Wall_"+"ABC"[i])
    if what == "gates":                                                    # a person is under a fifth of the gate's height
        p, rnd = wall_bay(51, "g", arch_hole(3.6, 7.6)); p.append(arch(rnd, 3.2, 7.6, .95, 17)); p.append(spandrel(3.35, 7.6)); p += tunnel(3.2, 7.6, 9); p.append(portcullis(3.2, 7.6)); seal(p, "SM_Wall_Gate")
        p, rnd = wall_bay(67, "g", arch_hole(4.05, 11.6)); p.append(arch(rnd, 3.6, 11.6, 1.05, 21, y1=.42)); p.append(spandrel(3.8, 11.6)); p += tunnel(3.6, 11.6, 14); p.append(portcullis(3.6, 11.6, lift=11.3)); seal(p, "SM_Wall_Grand")
    if what == "pil":
        for i, s in enumerate((5, 9)): seal(pilaster(s), "SM_Pilaster_"+"AB"[i])
    save("arena_"+what)
