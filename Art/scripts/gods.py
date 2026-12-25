"""Rim colossi: gilded gods standing 13 m. Exported facing -X (arena centre), feet at z=0."""
import sys; sys.path.insert(0, r"C:\BattleOfGods\Art\scripts")
from arena import *
c, s = lambda d: math.cos(math.radians(d)), lambda d: math.sin(math.radians(d))
SPEC = dict(Neptune=("neptune", (0, -1, 0), (0, 0, 1), None), Hermanubis=("hermanubis", (0, 1, 0), (0, 0, 1), None),
            Apollo=("apollo_belvedere", (0, c(27), s(27)), (0, -s(27), c(27)), .50), Zeus=("zeus_artemision", (0, c(24), s(24)), (0, s(24), -c(24)), .50))
def drape(ob, zf, rnd):
    """a himation rolled at the hips: real cloth, dropped and simulated over the statue"""
    K = 7.0; V = np.array([v.co[:] for v in ob.data.vertices]); H = V[:, 2].max(); zb0 = H*zf; hip = V[abs(V[:, 2]-zb0) < .03*H]; ctr = np.median(hip[:, :2], 0); phi = rnd.uniform(0, 6)
    n, nz = 260, 54; A = np.linspace(0, 2*math.pi, n, endpoint=False); D = np.stack([np.cos(A), np.sin(A)], 1)
    top = zb0+.045*H+.022*H*np.cos(A-phi); hem = zb0-(.235+.045*np.cos(A-phi-2.4))*H
    def hull(z, lim):
        B = V[abs(V[:, 2]-z) < .02*H][:, :2]-ctr; B = B[np.linalg.norm(B, axis=1) < lim]; sup = (B @ D.T).max(0)
        r = np.array([min(sup[(i+j) % n]/max(.25, math.cos(j*2*math.pi/n)) for j in range(-36, 37)) for i in range(n)]); return np.array([r[np.arange(i-4, i+5) % n].mean() for i in range(n)])
    P = np.zeros((nz, n, 3)); prev = None
    for k in range(nz):
        q = k/(nz-1); z = top+(hem-top)*q; r = hull(float(z.mean()), .13*H*(1+.35*q))+.010*H; r = r if prev is None else np.maximum(r, prev); prev = r
        f = .5+.5*np.sin(A*21+1.6*np.sin(A*3+phi)); rr = r+.030*H*f*min(1, .12+q*1.6); P[k] = np.stack([ctr[0]+rr*np.cos(A), ctr[1]+rr*np.sin(A), z], 1)
    o = orient(grid("drape", P/K, close_u=True), lambda p: (p.x-ctr[0]/K, p.y-ctr[1]/K, 0)); col = ob.copy(); col.data = ob.data.copy(); bpy.context.scene.collection.objects.link(col); m = col.modifiers.new("d", "DECIMATE"); m.ratio = .12; apply_mods(col)
    for v in col.data.vertices: v.co /= K
    c_ = col.modifiers.new("c", "COLLISION"); col.collision.thickness_outer = .004; col.collision.cloth_friction = 12
    g = o.vertex_groups.new(name="pin"); g.add(list(range(0, n*2)), 1.0, 'REPLACE'); m = o.modifiers.new("cl", "CLOTH"); t = m.settings; t.quality = 7; t.mass = .35; t.tension_stiffness = t.compression_stiffness = 12; t.shear_stiffness = 4; t.bending_stiffness = .08; t.air_damping = 1.5; t.vertex_group_mass = "pin"
    m.collision_settings.distance_min = .004; m.collision_settings.collision_quality = 3; m.collision_settings.use_self_collision = False; m.point_cache.frame_end = 60; sc = bpy.context.scene; sc.frame_end = 60
    for f in range(1, 49): sc.frame_set(f)
    ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); W = np.array([v.co[:] for v in ev.data.vertices])*K; sc.frame_set(1); o.modifiers.clear(); print("cloth moved", round(float(np.abs(W/K-np.array([v.co[:] for v in o.data.vertices])).max()*K), 2))
    o.data.vertices.foreach_set("co", W.ravel()); o.data.update(); bpy.data.objects.remove(col); m = o.modifiers.new("sm", "SMOOTH"); m.factor = .4; m.iterations = 2; m = o.modifiers.new("s", "SOLIDIFY"); m.thickness = .010*H; m.offset = 1; m = o.modifiers.new("ss", "SUBSURF"); m.levels = 1; apply_mods(o); o.data.materials.clear(); o.data.materials.append(M("Gold"))
    R = P[0]; T = np.linspace(0, 2*math.pi, 19)[:-1]; Q = np.zeros((18, n, 3))                              # the roll itself: twisted, uneven, slumped over the hips
    for j, t_ in enumerate(T):
        tw = t_+A*3; rad = .021*H*(1+.22*np.sin(3*tw)+.10*np.sin(5*tw+A*7)+.18*np.sin(A*2+phi)); Q[j] = np.stack([R[:, 0]+D[:, 0]*rad*math.cos(t_), R[:, 1]+D[:, 1]*rad*math.cos(t_), R[:, 2]-.006*H+rad*1.15*math.sin(t_)], 1)
    P2 = np.concatenate([Q, Q[:1]]); g = orient(grid("roll", P2, close_u=True), lambda p: (p.x-ctr[0], p.y-ctr[1], 0)); g.data.materials.append(M("Gold")); g = closed(g); return [o, g]
def god(key):
    f, up, fr, dz = SPEC[key]; rnd = random.Random(len(key)); 
    with bpy.data.libraries.load(ART+rf"\blend\scan_{f}.blend") as (a, b): b.objects = [n for n in a.objects if n == f]
    ob = b.objects[0]; bpy.context.scene.collection.objects.link(ob); me = ob.data
    v = np.zeros(len(me.vertices)*3); me.vertices.foreach_get("co", v); v = v.reshape(-1, 3); up, fr = np.array(up), np.array(fr); x = np.cross(fr, up)
    v = np.stack([v @ x, v @ fr, v @ up], 1); v[:, 2] -= v[:, 2].min(); v *= 13/v[:, 2].max(); foot = v[v[:, 2] < 1]; v[:, :2] -= (foot[:, :2].min(0)+foot[:, :2].max(0))/2
    me.vertices.foreach_set("co", v.ravel()); me.update(); me.materials.clear(); me.materials.append(M("Gold")); m = ob.modifiers.new("d", "DECIMATE"); m.ratio = min(1, 150000/len(me.polygons)); apply_mods(ob); parts = [ob]
    if dz: parts += drape(ob, dz, rnd)
    if key == "Zeus":                                                  # restore the lost thunderbolt in the drawn-back hand
        V = np.array([q.co[:] for q in ob.data.vertices]); tip = max((V[V[:, 0].argmax()], V[V[:, 0].argmin()]), key=lambda p: p[2]); bm = bmesh.new(); h = Vector(tip); d = Vector((1 if tip[0] < 0 else -1, 0, .08)).normalized()
        for sg in (-1, 1):
            for tw in range(4):
                a = tw*math.pi/2; e = Vector((0, math.cos(a), math.sin(a))); pts = [h, h+d*sg*.9+e*.42, h+d*sg*1.7+e*.16, h+d*sg*2.5+e*.40, h+d*sg*3.6]
                for p, q, r0 in zip(pts, pts[1:], (.10, .12, .10, .07)): rod(bm, p, q, r0, 7)
        me2 = bpy.data.meshes.new("bolt"); bm.to_mesh(me2); bm.free(); o = bpy.data.objects.new("bolt", me2); bpy.context.scene.collection.objects.link(o); me2.materials.append(M("Gold")); parts.append(o)
    for p in parts: set_var(p, rnd.random())
    ob = join(parts, "SM_God_"+key)
    for p in ob.data.vertices: p.co = Vector((-p.co.y, p.co.x, p.co.z))
    finish(ob, 60, recalc=False); bake_masks(ob, 14, 1.6); print(ob.name, tris(ob), [round(q, 1) for q in ob.dimensions])
if __name__ == "__main__":
    k = sys.argv[sys.argv.index("--")+1]; reset(); god(k); save("god_"+k)
