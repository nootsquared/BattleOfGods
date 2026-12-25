import sys; sys.path.insert(0, r"C:\BattleOfGods\Art\scripts")
from kit import *
def place(ob, ang, rad, bell):
    """wrap a flat leaf (x across, y out, z up) round the bell so its foot follows the curve"""
    for v in ob.data.vertices:
        r = rad + bell(v.co.z) + v.co.y; a = ang + v.co.x/max(rad + bell(v.co.z), .2)
        v.co = Vector((r*math.cos(a), r*math.sin(a), v.co.z))
    ob.data.flip_normals() if False else None
    return ob

def build(H=9.0, R=.56, seed=1, name="SM_Column", damage=1.0):
    rnd = random.Random(seed); M = mat("Marble", (.86, .81, .72)); G = mat("Gold", (.83, .56, .17)); parts = []
    def add(o, m, var=None):
        o.data.materials.clear(); o.data.materials.append(m); set_var(o, rnd.random() if var is None else var); parts.append(o); return o
    # --- Attic base
    pw = 2.92*R; pl = box("plinth", pw, pw, .26, (0, 0, .13), .022, 2)
    if damage: nick(pl, box_edge_points(pw, pw, .26, (0, 0, .13), int(5*damage), rnd), .085, seed)
    add(pl, M)
    z = .26
    prof = [(R*1.02, z)] + arc(R*1.28, z+.105, .105, -90, 90, 12, .115) + [(R*1.27, z+.215), (R*1.27, z+.24)]
    prof += arc(R*1.27+.005, z+.315, .072, 270, 90, 10, .085)               # scotia (hollow)
    prof += [(R*1.2, z+.39), (R*1.2, z+.41)]
    b = lathe("base", prof, 112); 
    if damage: nick(b, [(math.cos(a)*(R*1.28+.15), math.sin(a)*(R*1.28+.15), z+.105+rnd.uniform(-.05, .07)) for a in [rnd.uniform(0, 6.28) for _ in range(int(3*damage))]], .075, seed+1)
    add(b, M)
    t2 = lathe("torus2", [(R, z+.408)] + arc(R*1.12, z+.475, .068, -90, 90, 10, .085) + [(R*1.05, z+.545), (R*1.05, z+.575), (R, z+.60)], 112); add(t2, G)
    z0 = z+.575; z1 = H - 1.62
    # --- fluted shaft, three drums
    N = 24; sub = [-.5, -.445, -.425, -.39, -.33, -.22, 0, .22, .33, .39, .425, .445]; w = .43
    th = np.array([(k+.5+s)/N*2*math.pi for k in range(N) for s in sub]); tt = np.tile(np.array(sub), N)
    zs = [z0]
    end = [0, .03, .06, .075, .085, .10, .125, .16, .2]
    lo, hi = z0+.10, z1-.10; cab = z0 + (z1-z0)*.27
    joints = [z0+(z1-z0)*f for f in (.355, .69)]
    zz = set([z0, z1] + [lo+e for e in end] + [hi-e for e in end] + [cab+e for e in (-.12, -.08, -.05, -.02, 0, .02, .05)] + list(np.linspace(z0, z1, 46)))
    for jz in joints: zz |= {jz-.03, jz-.012, jz, jz+.012, jz+.03}
    zs = sorted(zz); P = np.zeros((len(zs), len(th), 3))
    for i, zc in enumerate(zs):
        f = (zc-z0)/(z1-z0); rad = R*(1 - .155*f**1.7) + R*.012*math.sin(math.pi*f)      # entasis
        flare = .05*max(0, 1-(zc-z0)/.10)**2 + .05*max(0, 1-(z1-zc)/.10)**2
        wm = w/N*2*math.pi*rad; s = min(zc-lo, hi-zc)
        e = 1 if s >= wm else (0 if s <= 0 else 1-((wm-s)/wm)**2)
        d = .078*np.sqrt(np.clip(e - (tt/w)**2, 0, 1))
        if zc < cab:                                                       # cabled lower third
            k = min(1, (cab-zc)/.10)**.5; rod = .062*k*np.sqrt(np.clip(1-(tt/.335)**2, 0, 1)); d = np.where(np.abs(tt) < .335, np.maximum(d-rod, .012), d)
        jd = sum(.014*math.exp(-((zc-j)/.008)**2) for j in joints)
        rr = rad + flare - d - jd
        P[i] = np.stack([rr*np.cos(th), rr*np.sin(th), np.full_like(th, zc)], -1)
    sh = grid("shaft", P, close_u=True)
    
    bm = bmesh.new(); bm.from_mesh(sh.data); bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary]); bm.to_mesh(sh.data); bm.free()
    if damage:
        pts = []
        for _ in range(int(8*damage)):
            a = rnd.randrange(N)/N*2*math.pi; zc = rnd.choice(joints)+rnd.uniform(-.06, .06) if rnd.random() < .5 else z0+(z1-z0)*rnd.random()**1.8
            f = (zc-z0)/(z1-z0); rr = R*(1-.155*f**1.7)+.012; pts.append((rr*math.cos(a), rr*math.sin(a), zc))
        nick(sh, pts, .062, seed+2)
    def surf(u, z):
        f = min(1, max(0, (z-z0)/(z1-z0))); r = R*(1-.155*f**1.7)-.012; a = u/R; return (r*math.cos(a), r*math.sin(a), z), (math.cos(a), math.sin(a), 0)
    cr = []; bm = bmesh.new(); bm.from_mesh(sh.data); bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(sh.data); bm.free()
    for q in range(2 if damage else 0): cr += crack_set(rnd, R*(seed*1.3+q*2.6+rnd.uniform(-.4, .4)), z0+rnd.uniform(.3, 1.6), z0+rnd.uniform(3.8, 5.9), branches=8, wander=.22)
    sh.data.materials.clear(); sh.data.materials.append(M)
    for path in cr: carve(sh, crack_mesh("cut", [path], surf, .040, .10, .13, None, CUT))
    if cr: add(crack_mesh("seam", cr, surf, .040, -.008, .10, rnd, GOLDSEAM), G, .85)
    add(sh, M)
    v = sh.data.attributes["var"].data; dv = [rnd.random() for _ in range(3)]
    for i, p in enumerate(sh.data.vertices): v[i].value = dv[sum(p.co.z > j for j in joints)]
    # --- necking: bead and reel, gilded
    Rt = R*(1-.155); add(lathe("neck", [(Rt*.9, z1-.01), (Rt+.045, z1)] + arc(Rt+.035, z1+.032, .03, -90, 90, 8, .035) + [(Rt*.9, z1+.066)], 96), G)
    zb = z1+.098
    bm = bmesh.new(); n = 26
    for k in range(n):
        a = 2*math.pi*k/n
        for da, sx, sz in ((0, .046, .033), (math.pi/n*.86, .012, .036), (math.pi/n*1.14, .012, .036)):
            r = bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=7, radius=1)
            for q in r['verts']:
                l = q.co.copy(); t = Vector((-math.sin(a+da), math.cos(a+da), 0)); o = Vector((math.cos(a+da), math.sin(a+da), 0))
                q.co = o*(Rt+.012+l.x*.033) + t*l.y*sx + Vector((0, 0, zb+l.z*sz))
    me = bpy.data.meshes.new("beads"); bm.to_mesh(me); bm.free(); bo = bpy.data.objects.new("beads", me); bpy.context.scene.collection.objects.link(bo)
    for p in me.polygons: p.use_smooth = True
    add(bo, G)
    # --- capital
    zc = zb+.035; hc = H-.20-zc
    bell = lambda q: .05 + .20*max(0, q/hc)**2.6
    add(lathe("bell", [(Rt*.86+bell(q)*.8, zc+q) for q in np.linspace(-.03, hc, 14)], 64), M)
    for ring, (n, hh, ww, off, ro) in enumerate(((8, hc*.58, .46, 0, .055), (8, hc*.88, .56, math.pi/8, .0))):
        for k in range(n):
            lf = acanthus("leaf", hh*rnd.uniform(.96, 1.03), ww, .125 if ring == 0 else .115, seed=k+ring*20+seed)
            place(lf, off+2*math.pi*k/n+rnd.uniform(-.012, .012), Rt*.86+ro, lambda q: bell(q)*.80)
            for q in lf.data.vertices: q.co.z += zc
            add(lf, M)
    # corner volutes and inner helices
    def spiral(turns, r0, n):
        return [(r0*math.exp(-1.55*t/(2*math.pi)*.92)*1.0, t) for t in np.linspace(0, turns*2*math.pi, n).tolist()]
    def volute(ang, r_in, r_out, zlo, zhi, r0, wid, spin=1, plane=None):
        o = Vector((math.cos(ang), math.sin(ang), 0)) if plane is None else plane[1]; org = Vector((0, 0, zc)) if plane is None else plane[0]
        c = Vector((r_out, zhi-r0)); pts = []; nor = []
        for t in np.linspace(0, 1, 16).tolist()[:-1]:                                    # stem sweeping up into the scroll
            q = (1-t)**2*Vector((r_in, zlo)) + 2*t*(1-t)*Vector((r_in+.02, zhi-.02)) + t*t*Vector((c.x, c.y+r0)); pts.append(q)
        for rr, t in spiral(2.1, r0, 44): pts.append(c + Vector((math.sin(t), math.cos(t)))*rr)
        P3 = [org + o*p.x + Vector((0, 0, p.y)) for p in pts]
        for i, p in enumerate(pts):
            t = (pts[min(i+1, len(pts)-1)] - pts[max(i-1, 0)]).normalized(); q = Vector((-t.y, t.x)); nor.append(o*q.x + Vector((0, 0, q.y)))
        rb = sweep("vol", P3, nor, lambda t: wid*(.75+.4*math.sin(math.pi*min(1, t*1.3)) if t < .5 else .95+.25*(t-.5)), lambda t: .05*(1-.55*t))
        eye = P3[-1]*0 + org + o*c.x + Vector((0, 0, c.y)); s = o.cross(Vector((0, 0, 1)))
        bm = bmesh.new(); r = bmesh.ops.create_uvsphere(bm, u_segments=14, v_segments=9, radius=1)
        for q in r['verts']: l = q.co.copy(); q.co = eye + s*l.z*wid*1.25 + o*l.x*.036 + Vector((0, 0, l.y*.036))
        me = bpy.data.meshes.new("eye"); bm.to_mesh(me); bm.free(); eo = bpy.data.objects.new("eye", me); bpy.context.scene.collection.objects.link(eo)
        for p in me.polygons: p.use_smooth = True
        return rb, eo
    for k in range(4):
        a = math.pi/4 + k*math.pi/2
        for o in volute(a, Rt*1.05, R*1.72, hc*.80, hc+.012, .165, .075): add(o, G)
        f = k*math.pi/2; out = Vector((math.cos(f), math.sin(f), 0)); tan = Vector((-math.sin(f), math.cos(f), 0))
        for s in (-1, 1):
            org = out*(R*1.16) + Vector((0, 0, zc)); d = -tan*s
            for o in volute(0, -.30, -.085, hc*.84, hc-.005, .088, .036, plane=(org, d)): add(o, G)
        # fleuron on each face of the abacus
        ctr = out*(R*1.255) + Vector((0, 0, H-.105)); bm = bmesh.new()
        for i in range(6):
            pa = i*math.pi/3+.2
            r = bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=8, radius=1)
            for q in r['verts']:
                l = q.co.copy(); rad = .062+l.x*.055; y = l.y*.036*(1.15-.35*l.x); dep = l.z*.02+.028*(l.x+1)**1.3*.5 - .012*(1-abs(l.y))*(l.z > 0)
                q.co = ctr + (tan*math.cos(pa)+Vector((0, 0, 1))*math.sin(pa))*rad + (tan*-math.sin(pa)+Vector((0, 0, 1))*math.cos(pa))*y + out*dep
        r = bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=.034)
        for q in r['verts']: q.co += ctr+out*.03
        me = bpy.data.meshes.new("fl"); bm.to_mesh(me); bm.free(); fo = bpy.data.objects.new("fl", me); bpy.context.scene.collection.objects.link(fo)
        for p in me.polygons: p.use_smooth = True
        add(fo, G)
    # abacus: concave sides, clipped corners, moulded edge
    def outline(sc, n=22):
        A = R*1.66*sc; cc = R*.22; pts = []
        for k in range(4):
            a = k*math.pi/2; o = Vector((math.cos(a), math.sin(a))); t = Vector((-o.y, o.x))
            for i in range(n):
                s = -1+2*i/(n-1); pts.append(o*(A*.985 - R*.33*(1-s*s)) + t*s*(A-cc))
        return pts
    zt = H-.20; rows = [[(p.x*1, p.y*1, zt+h) for p in outline(s)] for s, h in ((.60, 0), (.90, 0), (.915, .012), (.915, .035), (.93, .055), (.965, .085), (.985, .098), (.985, .112), (1.0, .118), (1.01, .14), (1.01, .165), (.995, .185), (.975, .197), (.93, .20), (.5, .20))]
    ab = grid("abacus", np.array(rows), close_u=True)
    bm = bmesh.new(); bm.from_mesh(ab.data); bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary]); bm.to_mesh(ab.data); bm.free()
    
    if damage: nick(ab, [(sx*R*1.5, sy*R*1.62, H-.05) for sx, sy in rnd.sample([(1, 1), (1, -1), (-1, 1), (-1, -1)], max(1, int(2*damage)))], .07, seed+5)
    add(ab, M)
    ob = join(parts, name)
    finish(ob)
    return ob
if __name__ == "__main__":
    import time; t = time.time(); reset()
    ob = build(); print("TRIS", tris(ob), "dims", tuple(round(x, 2) for x in ob.dimensions)); bake_masks(ob, 16, .5)
    bpy.ops.wm.save_as_mainfile(filepath=ART+r"\blend\column.blend"); print("sec", round(time.time()-t, 1))
