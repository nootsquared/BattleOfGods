"""Colossal god faces emerging from the basalt, on gilded sun haloes. Flat wall space (x, y=toward arena, z)."""
import sys; sys.path.insert(0, r"C:\BattleOfGods\Art\scripts")
from arena import *
# scan, turn, (chin y, chin z, slope of the cut under the jaw), helmet dome (cy, cz, rx, ry, rz, z from, half width left alone) or None
SPEC = dict(Ammon=("zeus_ammon", 0, (.13, -.150, .95), None), Parthenos=("athena_parthenos", -90, (.21, -.190, .62), (0, .12, .236, .30, .305, .12, .05)),
            Hercules=("hercules_head", 0, (.20, -.385, .25), None), Hope=("athena_hope_head", 0, (.135, -.130, .80), (-.03, .07, .150, .205, .205, .20, 0)))
def circle(P):
    """smallest circle round the front view, so every head sits in the ring the same way"""
    c = P.mean(0)
    for i in range(4000): d = np.linalg.norm(P-c, axis=1); j = d.argmax(); c = c+(P[j]-c)/(i+2)
    return c, np.linalg.norm(P-c, axis=1).max()
def face(key, seed):
    f, rot, (yc, zc, sl), dome = SPEC[key]; rnd = random.Random(seed)
    with bpy.data.libraries.load(ART+rf"\blend\scan_{f}.blend") as (a, b): b.objects = [n for n in a.objects if n == f]
    ob = b.objects[0]; bpy.context.scene.collection.objects.link(ob); me = ob.data
    c = np.zeros(len(me.vertices)*3); me.vertices.foreach_get("co", c); c = c.reshape(-1, 3)
    r = math.radians(rot+180); R = np.array([[math.cos(r), -math.sin(r)], [math.sin(r), math.cos(r)]]); c[:, :2] = c[:, :2] @ R.T
    if dome:                                                          # helmet ornaments pressed back to a clean dome
        cy, cz, rx, ry, rz, z0, hw = dome; q = (c-np.array([0, cy, cz]))/np.array([rx, ry, rz]); L = np.linalg.norm(q, axis=1); w = np.clip((c[:, 2]-z0)/.05, 0, 1)*(np.abs(c[:, 0]) > hw)*(L > 1)*(q[:, 2] > 0); c = c+((q/L[:, None])*np.array([rx, ry, rz])+np.array([0, cy, cz])-c)*w[:, None]
    me.vertices.foreach_set("co", c.ravel()); me.update(); y0, y1 = c[c[:, 2] > zc][:, 1].min(), c[c[:, 2] > zc][:, 1].max(); plane = y0+(y1-y0)*.40
    bm = bmesh.new(); bm.from_mesh(me)
    for co, no in (((0, yc, zc), (0, sl, 1)), ((0, plane, 0), (0, 1, 0))): bmesh.ops.bisect_plane(bm, geom=bm.verts[:]+bm.edges[:]+bm.faces[:], plane_co=co, plane_no=no, clear_inner=True)
    seen = set(); best = []                                            # keep only the head itself, no loose scraps
    for v in bm.verts:
        if v in seen: continue
        st = [v]; seen.add(v); grp = []
        while st:
            q = st.pop(); grp.append(q)
            for e in q.link_edges:
                w = e.other_vert(q)
                if w not in seen: seen.add(w); st.append(w)
        if len(grp) > len(best): best = grp
    K = set(best); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v not in K], context='VERTS')
    P = np.array([(v.co.x, v.co.z) for v in bm.verts]); cc, rad = circle(P); s = 2.93/rad; print("HEAD", key, "scale", round(s, 2), "fits in", round(rad*s, 2))
    for v in bm.verts: v.co = Vector(((v.co.x-cc[0])*s, (v.co.y-plane)*s+.02, (v.co.z-cc[1])*s+10.9))
    bm.to_mesh(me); bm.free(); me.materials.clear(); me.materials.append(M("Relief"))
    m = ob.modifiers.new("d", "DECIMATE"); m.ratio = min(1, 70000/max(1, len(me.polygons))); apply_mods(ob); set_var(ob, rnd.random()); parts = [ob]
    bm = bmesh.new(); C0 = Vector((0, 0, 10.9)); n = 28                                # halo: long and short faceted rays
    for i in range(n):
        a = 2*math.pi*i/n+math.pi/2; L = 5.0 if i % 2 == 0 else 4.35; w = .30 if i % 2 == 0 else .20
        L *= rnd.uniform(.985, 1.01); t = Vector((math.cos(a), 0, math.sin(a))); q = Vector((-t.z, 0, t.x)); o = Vector((0, 1, 0))
        if i in (rnd.randrange(n),): L *= .82                                            # one ray snapped long ago
        p = [C0+t*3.35+q*w*.7, C0+t*3.35-q*w*.7, C0+t*3.9+q*w, C0+t*3.9-q*w, C0+t*L, C0+t*3.35+o*.18, C0+t*3.9+o*.26]
        v = [bm.verts.new(x+o*.02) for x in p]
        for fc in ((0, 5, 6, 2), (5, 1, 3, 6), (2, 6, 4), (6, 3, 4), (0, 1, 5), (0, 2, 4, 3, 1)): bm.faces.new([v[k] for k in fc])
    hm = bpy.data.meshes.new("halo"); bm.to_mesh(hm); bm.free(); h = closed(bpy.data.objects.new("halo", hm)); bpy.context.scene.collection.objects.link(h); hm.materials.append(M("Gold")); set_var(h, .5); parts.append(h)
    ring = [(3.05, .02), (3.08, .16), (3.16, .24), (3.26, .24), (3.33, .14), (3.36, .20), (3.44, .20), (3.47, .02)]; T = np.linspace(0, 2*math.pi, 97)[:-1]
    P = np.array([[(C0.x+rr*math.cos(t), y, C0.z+rr*math.sin(t)) for t in T] for rr, y in ring]); g = orient(grid("ring", P, close_u=True), lambda c: (0, 1, 0)); g.data.materials.append(M("Gold")); set_var(g, .5); parts.append(g)
    B = Blocks(rnd, 3, .02, .15); k = 14                                                  # wedge-cut disc of stone behind
    for i in range(k):
        a, b = 2*math.pi*i/k+.004, 2*math.pi*(i+1)/k-.004
        B.quad([(rr*math.cos(t), y, 10.9+rr*math.sin(t)) for t in (a, b) for y in (-.3, .05) for rr in (.4, 3.1)])
    parts.append(B.obj("disc", "Basalt")); return seal(parts, "SM_Face_"+key, dist=2.0, rays=14)
if __name__ == "__main__":
    k = sys.argv[sys.argv.index("--")+1]; reset(); face(k, len(k)); save("face_"+k)
