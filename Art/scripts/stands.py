"""Seating tiers, podium walls, colonnade. One 7.5 degree bay each, authored in polar space (angle, radius, z)."""
import sys; sys.path.insert(0, r"C:\BattleOfGods\Art\scripts")
from arena import *
A = math.pi/BAYS                                    # half bay angle
TIERS = [dict(r=78.6, z=21.1, rows=15, tread=.95, rise=.52), dict(r=96.6, z=33.5, rows=14, tread=.95, rise=.64), dict(r=113.6, z=47.2, rows=11, tread=.95, rise=.75),
         dict(r=127.8, z=60.4, rows=16, tread=.95, rise=.86), dict(r=146.7, z=79.2, rows=16, tread=.95, rise=.96), dict(r=165.6, z=99.8, rows=14, tread=.95, rise=1.06)]
UP = 1.6                                            # colonnade enlarged to hold its own above the high tiers
AISLE = 1.5
def pol(a, r, z): return (r*math.cos(a), r*math.sin(a), z)
def slab(B, a0, a1, r0, r1, z0, z1, bev=.03, var=None):
    B.quad([pol(a, r, z) for a in (a0, a1) for r in (r0, r1) for z in (z0, z1)], var, bev)
def ring(name, prof, m, a0=-A, a1=A, n=13, var=.5, out=-1):
    """profile (r,z) swept round the bay; out=-1 faces the arena"""
    P = np.array([[pol(a, r, z) for a in np.linspace(a0, a1, n)] for r, z in prof]); o = orient(grid(name, P), lambda c: (out*c.x, out*c.y, .6*c.length)); o.data.materials.append(M(m)); return set_var(o, var)
def split(rnd, a0, a1, k):
    c = [a0+(a1-a0)*i/k for i in range(k+1)]; return [c[0]]+[x+rnd.uniform(-.18, .18)*(a1-a0)/k for x in c[1:-1]]+[c[-1]]
def tier(i, seed, vom):
    T = TIERS[i]; rnd = random.Random(seed); B = Blocks(rnd, 2, breaks=.05); r, z = T['r'], T['z']; vr0, vr1 = (3, 7) if vom else (99, 99)
    for k in range(T['rows']):
        ra, rb = r+k*T['tread'], r+(k+1)*T['tread']; za = z+k*T['rise']; zb = za+T['rise']; ais = AISLE/ra; va = 1.45/ra
        segs = [(-A+ais/2, A-ais/2)] if not vr0 <= k <= vr1 else [(-A+ais/2, -va), (va, A-ais/2)]
        for s0, s1 in segs:
            c = split(rnd, s0, s1, max(1, round((s1-s0)*ra/(2.1 if i < 3 else 3.4))))
            for p, q in zip(c, c[1:]): slab(B, p+.004/ra, q-.004/ra, ra, rb+.18, za-.12+rnd.uniform(-.01, .01), zb, .035)
        for sg in (-1, 1):                                               # aisle steps: two per row, dished by use
            e0, e1 = sorted((sg*A, sg*(A-ais/2)))
            for h in (0, 1): slab(B, e0, e1, ra+h*T['tread']/2, rb+.1, za-.1, za+T['rise']*(h+1)/2, .03, .15)
    o = [B.obj("rows", "Marble")]
    if vom:                                                              # vomitory: dark stair mouth framed in stone, gold lintel
        k = vr0; rf = r+k*T['tread']; zf = z+k*T['rise']; zt = z+(vr1+1)*T['rise']+.35; rb = r+(vr1+1)*T['tread']; B = Blocks(rnd, 2, breaks=.1); w = 1.45/rf
        for sg in (-1, 1):
            a0, a1 = sorted((sg*w, sg*(w-.32/rf))); slab(B, a0, a1, rf-.05, rb+.1, zf-.2, zt, .05)
        slab(B, -w, w, rf+1.1, rb+.1, zt-.30, zt, .05); o.append(B.obj("v", "Marble"))
        o.append(ring("vd", [(rf+2.2, zf-.4), (rf+2.2, zt)], "Dark", -w, w, 5)); o.append(ring("vg", [(rf+1.09, zt-.28), (rf+1.02, zt-.24), (rf+1.02, zt-.08), (rf+1.09, zt-.04)], "Gold", -w, w, 5))
    # aisle kerb posts with gilt caps where stairs meet the walkway
    return seal(o, f"SM_Tier{i+1}_"+("Vom" if vom else "Plain"), R=None, rays=8, dist=.8)
def balustrade(r, z, name):
    rnd = random.Random(7); o = []; B = Blocks(rnd, 2, breaks=.12); n = 5; c = np.linspace(-A, A, n)
    for p, q in zip(c, c[1:]): slab(B, p+.0001, q-.0001, r, r+.42, z, z+.20, .03); slab(B, p+.0001, q-.0001, r-.05, r+.47, z+.92, z+1.12, .045)
    for a in (-A*.985, 0, A*.985): slab(B, a-.32/r, a+.32/r, r-.03, r+.45, z, z+1.0, .05)
    o.append(B.obj("b", "Marble")); prof = [(.075, 0), (.10, .03), (.10, .07), (.06, .11), (.055, .16), (.115, .30), (.125, .38), (.10, .47), (.055, .56), (.05, .60), (.085, .64), (.09, .70), (.08, .73)]
    k = 26
    for i in range(k):
        a = -A+2*A*(i+.5)/k
        if min(abs(a), abs(abs(a)-A)) < .5/r: continue
        l = lathe("bal", prof, 10, False)
        for v in l.data.vertices: v.co += Vector(pol(a, r+.21, z+.19))
        l.data.materials.append(M("Marble")); o.append(set_var(l, rnd.random()))
    return seal(o, name, R=None, rays=8, dist=.6)
def podium(i, seed):
    """wall between tiers: walkway, ashlar with a recessed arch, gilt bands, coping"""
    T = TIERS[i]; N = TIERS[i+1]; rnd = random.Random(seed); r0 = T['r']+T['rows']*T['tread']; z0 = T['z']+T['rows']*T['rise']; r = N['r']-1.1; z1 = N['z']; R = r; bw = 2*A*r
    B = Blocks(rnd, 2, breaks=.2); hole = arch_hole(1.35, 1.75); masonry(B, -bw/2, bw/2, 0, z1-z0-.75, .5, 0, (.55, .8), (1.0, 2.2), hole, .012); w = [B.obj("w", "Marble")]
    w.append(arch(rnd, 1.25, 1.75, .42, 11, "Marble", -.45, .12)); w += tunnel(1.25, 1.75, 1.6, -.4); w.append(plane_back(-bw/2, bw/2, 0, z1-z0-.5, -.3, hole=lambda z: max(0, hole(z)-.06)))   # no daylight between the stones
    h = z1-z0-.75; w.append(extrude_x("g", [(-.1, h), (.07, h+.01), (.12, h+.07), (.12, h+.15), (.06, h+.21), (-.1, h+.22)], -bw/2, bw/2, "Gold")); w.append(extrude_x("c", [(-.1, h+.2), (.10, h+.24), (.16, h+.34), (.30, h+.42), (.34, h+.48), (.34, h+.66), (.28, h+.72), (-1.3, h+.75)], -bw/2, bw/2, "Marble"))
    for s in (-1, 1):                                                    # pilaster strips flank the arch
        P = Blocks(rnd, 2); P.add((s*3.1, .1, h/2), (.42, .16, h/2), .04); P.add((s*3.1, .14, .18), (.52, .22, .18), .04); P.add((s*3.1, .14, h-.13), (.52, .22, .13), .04); w.append(P.obj("ps", "Marble"))
    ob = join(w, "x"); bend(ob, R)
    for v in ob.data.vertices: v.co.z += z0
    B = Blocks(rnd, 2); c = split(rnd, -A, A, 5)
    for p, q in zip(c, c[1:]): slab(B, p, q, r0-.05, r+.1, z0-.3, z0, .03)
    return seal([ob, B.obj("wk", "Marble")], f"SM_Podium{i+1}", R=None, rays=8, dist=1.0)
def upper():
    T = TIERS[-1]; rnd = random.Random(3); r0 = T['r']+T['rows']*T['tread']; z0 = T['z']+T['rows']*T['rise']; o = []; B = Blocks(rnd, 2, breaks=.06)
    c = split(rnd, -A, A, 6)
    for p, q in zip(c, c[1:]): slab(B, p, q, r0, r0+9.5, z0-.4, z0, .04); slab(B, p, q, r0+.9, r0+9.5, z0, z0+.35, .05)
    o.append(B.obj("fl", "Marble")); zc = z0+.35+9.0; rc = r0+3.0
    for f, y in ((-1, rc-.62), (1, rc+.62)):
        p = [(0, 0), (0, .34), (-.05, .36), (-.05, .72), (-.10, .74), (-.10, 1.06), (-.20, 1.12), (-.20, 1.22)]; o.append(ring("arc", [(y-f*q[0]*-1, zc+q[1]) for q in p], "Marble", out=f))
    o.append(ring("so", [(rc-.62, zc), (rc+.62, zc)], "Marble")); o[-1].data.flip_normals() if o[-1].data.polygons[0].normal.z > 0 else None
    o.append(ring("fz", [(rc-.60, zc+1.2), (rc-.60, zc+2.1)], "Cloth")); o.append(ring("gb", [(rc-.66, zc+1.16), (rc-.74, zc+1.2), (rc-.74, zc+1.28), (rc-.60, zc+1.32)], "Gold"))
    bm = bmesh.new()                                                     # gilt rosettes on the painted frieze
    for i in range(8):
        a = -A+2*A*(i+.5)/8; O = Vector(pol(a, rc-.61, zc+1.70)); u = Vector((-math.sin(a), math.cos(a), 0)); w = Vector((0, 0, 1)); nrm = Vector((-math.cos(a), -math.sin(a), 0))
        for k in range(8):
            t = k*math.pi/4; d = u*math.cos(t)+w*math.sin(t); s = -u*math.sin(t)+w*math.cos(t)
            for v in bmesh.ops.create_uvsphere(bm, u_segments=8, v_segments=5, radius=1)['verts']: l = v.co.copy(); v.co = O+d*(.19+l.x*.13)+s*l.y*.065+nrm*(max(0, l.z)*.06+.01)
        for v in bmesh.ops.create_uvsphere(bm, u_segments=8, v_segments=5, radius=1)['verts']: l = v.co.copy(); v.co = O+u*l.x*.08+w*l.y*.08+nrm*(.03+l.z*.06)
    me = bpy.data.meshes.new("ros"); bm.to_mesh(me); bm.free(); q = bpy.data.objects.new("ros", me); bpy.context.scene.collection.objects.link(q); me.materials.append(M("Gold")); o.append(set_var(q, .5))
    B = Blocks(rnd, 1)
    for i in range(26): a = -A+2*A*(i+.5)/26; slab(B, a-.11/rc, a+.11/rc, rc-.98, rc-.5, zc+2.12, zc+2.42, .02)
    o.append(B.obj("dn", "Marble")); o.append(ring("co", [(rc-.6, zc+2.08), (rc-.72, zc+2.10), (rc-.72, zc+2.42), (rc-1.15, zc+2.46), (rc-1.22, zc+2.60), (rc-1.42, zc+2.78), (rc-1.48, zc+2.98), (rc-1.36, zc+3.06), (rc-.9, zc+3.10), (rc+5.6, zc+3.6)], "Marble"))
    bm = bmesh.new()                                                     # palmette antefixes along the roof edge
    for i in range(5):
        a = -A+2*A*(i+.5)/5; O = Vector(pol(a, rc-1.25, zc+3.02)); u = Vector((-math.sin(a), math.cos(a), 0)); w = Vector((0, 0, 1)); nrm = Vector((-math.cos(a), -math.sin(a), 0))
        for k in range(7):
            t = math.radians(-66+22*k); d = w*math.cos(t)+u*math.sin(t); s = u*math.cos(t)-w*math.sin(t); L = .62*(1-.32*(abs(k-3)/3)**1.5)
            for v in bmesh.ops.create_uvsphere(bm, u_segments=8, v_segments=6, radius=1)['verts']: l = v.co.copy(); v.co = O+d*(L*(.55+.5*l.x))+s*l.y*.085*(1+.5*l.x)+nrm*(l.z*.055+.06*max(0, l.x))
        for v in bmesh.ops.create_cube(bm, size=1)['verts']: l = v.co.copy(); v.co = O+u*l.x*.62+w*(l.y*.16+.05)+nrm*l.z*.2
    me = bpy.data.meshes.new("ant"); bm.to_mesh(me); bm.free(); q = bpy.data.objects.new("ant", me); bpy.context.scene.collection.objects.link(q); me.materials.append(M("Gold")); o.append(set_var(q, .5))
    rb = r0+8.6; o.append(ring("bw", [(rb, z0+.3), (rb, zc+3.2)], "Cloth")); o.append(ring("ce", [(rc+.5, zc+1.2), (rb, zc+1.2)], "Marble")); o[-1].data.flip_normals() if o[-1].data.polygons[0].normal.z > 0 else None
    o.append(ring("dado", [(rb, z0+.35), (rb-.12, z0+.4), (rb-.12, z0+1.9), (rb-.22, z0+1.96), (rb-.22, z0+2.1), (rb, z0+2.2)], "Marble"))
    o.append(ring("ext", [(rb+.35, z0-1), (rb+.35, zc+3.75), (rb-.1, zc+3.75)], "Marble", out=1))                  # outer skin keeps the sun out of the portico
    print("COLR", r0+(rc-r0)*UP, "COLZ", z0+.35*UP, "TOP", z0+(zc+3.7-z0)*UP)
    for q in o:
        for v in q.data.vertices: h = math.hypot(v.co.x, v.co.y); k = (r0+(h-r0)*UP)/h; v.co = Vector((v.co.x*k, v.co.y*k, z0+(v.co.z-z0)*UP))
    return seal(o, "SM_Upper", R=None, rays=8, dist=1.2)
def walk():
    """paved walk between wall top and first row, with a gilt drain line"""
    rnd = random.Random(21); B = Blocks(rnd, 2, breaks=.05)
    for r0, r1, k in ((75.0, 76.35, 6), (76.35, 77.55, 5), (77.55, 78.85, 7)):
        c = split(rnd, -A, A, k); [slab(B, p, q, r0+.01, r1-.01, 20.4, 21.05+rnd.uniform(-.008, .008), .025) for p, q in zip(c, c[1:])]
    return seal([B.obj("w", "Marble")], "SM_Walk", R=None, rays=8, dist=1)
def pedestal():
    rnd = random.Random(8); o = []; B = Blocks(rnd, 3, .012, .2); zz = [(0, .7, 3.6), (.7, .5, 3.35)]
    for z, h, w in zz: B.add((0, 0, z+h/2), (w, w, h/2), .07)
    z = 1.2
    for h in (1.5, 1.4, 1.5):
        for sx in (-1, 1): j = rnd.uniform(-.4, .4); [B.add(((sx*3+j)/2*1.0, sy*1.5, z+h/2), ((3-sx*j)/2-.01, 1.49, h/2-.01), .06) for sy in (-1, 1)]
        z += h
    B.add((0, 0, z+.2), (3.3, 3.3, .2), .06); B.add((0, 0, z+.65), (3.55, 3.55, .25), .08); o.append(B.obj("p", "Marble"))
    for zz_, w in ((1.22, 3.12), (z-.12, 3.12)):
        rows = [[(sx*(w+d), sy*(w+d), zz_+h) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for d, h in ((-.1, 0), (.10, 0), (.16, .08), (.10, .17), (-.1, .19))]; o.append(set_var(orient(grid("gb", np.array(rows), close_u=True), lambda c: (c.x, c.y, 0)), .5)); o[-1].data.materials.append(M("Gold"))
    m = meander(-2.7, 2.7, 3.3, .95, 0, 4, .06)
    for v in m.data.vertices: v.co = Vector((-3.0-v.co.y, v.co.x, v.co.z))
    o.append(m); return seal(o, "SM_Pedestal", R=None, rays=10, dist=1.2)
if __name__ == "__main__":
    w = sys.argv[sys.argv.index("--")+1]; reset()
    if w == "t1": tier(0, 1, True); tier(0, 2, False)
    if w == "t2": tier(1, 3, True); tier(1, 4, False); tier(2, 5, True); tier(2, 6, False)
    if w == "t4": tier(3, 7, True); tier(3, 8, False); tier(4, 9, True); tier(4, 10, False)
    if w == "t6": tier(5, 11, True); tier(5, 12, False); podium(2, 13); podium(3, 14); podium(4, 15)
    if w == "rest": podium(0, 1); podium(1, 2); upper(); walk(); balustrade(75.35, 21.05, "SM_Balustrade"); pedestal()
    save("stands_"+w)
