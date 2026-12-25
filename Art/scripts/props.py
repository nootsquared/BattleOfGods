"""Cloth, chain and fire bowls. Hung items: origin at the hanging point, facing -X."""
import sys; sys.path.insert(0, r"C:\BattleOfGods\Art\scripts")
from arena import *
def bobj(bm, m, name="p", v=.5): me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); me.materials.append(M(m)); return set_var(o, v)
def turn(ob):
    for p in ob.data.vertices: p.co = Vector((-p.co.y, p.co.x, p.co.z))
def banner(name, W, H, seed):
    rnd = random.Random(seed); nu, nv = 41, 121; P = np.zeros((nv, nu, 3)); uv = np.zeros((nv, nu, 2)); ph = [rnd.uniform(0, 6) for _ in range(5)]
    for r in range(nv):
        v = r/(nv-1)
        for c in range(nu):
            u = c/(nu-1); s = 2*u-1; gather = 1-.05*math.sin(math.pi*v); depth = .035+.13*v
            y = depth*(math.sin(u*9.5+ph[0]+.8*math.sin(v*2.2+ph[1]))+.45*math.sin(u*19+ph[2]+v*1.3)) + .10*math.sin(v*5+ph[3])*v
            sag = .05*(abs(math.sin(u*math.pi*4)))*(1-v)**6                             # hangs in loops from the pole
            tail = .115*(1-abs(s))*max(0, v-.86)/.14 ; tear = (.018*max(0, noise.noise(Vector((u*14, seed, 1.7)))) + .010*rnd.random())*(v > .985)
            z = -(v-tail-tear*2)*H - sag; P[r, c] = (s*W/2*gather, y, z); uv[r, c] = (u, 1-v)
    o = orient(grid("cl", P, uv=uv), lambda c: (0, 1, 0)); o.data.materials.append(mat("Banner", (.5, .07, .06))); set_var(o, .5); parts = [o]
    bm = bmesh.new(); rod(bm, (-W/2-.28, 0, .07), (W/2+.28, 0, .07), .055, 12)
    for s in (-1, 1):                                                                       # spearhead finials
        rings = [(0, .055), (.05, .11), (.10, .06), (.17, .10), (.30, .075), (.46, .0)]
        for (d0, r0), (d1, r1) in zip(rings, rings[1:]):
            q = bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=r0, radius2=max(.004, r1), depth=d1-d0)['verts']
            for p in q: p.co = Vector((s*(W/2+.28+d0+(d1-d0)/2+p.co.z), p.co.x*.6, .07+p.co.y))
    for i in range(7):                                                                      # rings binding cloth to pole
        x = -W/2+.06+(W-.12)*i/6; T = np.linspace(0, 2*math.pi, 15)[:-1]; q = np.linspace(0, 2*math.pi, 7)[:-1]
        V = [[bm.verts.new((x+.018*math.sin(b), (.078+.018*math.cos(b))*math.cos(t), .055+(.078+.018*math.cos(b))*math.sin(t))) for b in q] for t in T]
        for a in range(14):
            for b in range(6): bm.faces.new((V[a][b], V[a][(b+1) % 6], V[(a+1) % 14][(b+1) % 6], V[(a+1) % 14][b]))
    parts.append(closed(bobj(bm, "Gold")))
    bm = bmesh.new()                                                                        # knotted fringe follows the swallowtail
    for c in range(0, nu-1):
        a = Vector(P[-1, c]).lerp(Vector(P[-1, c+1]), .5); L = rnd.uniform(.17, .25)
        for (z0, r0), (z1, r1) in (((0, .022), (-.05, .032)), ((-.05, .032), (-.08, .018)), ((-.08, .018), (-L, .03))):
            q = bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=r1, radius2=r0, depth=z0-z1)['verts']
            for p in q: p.co = a+Vector((p.co.x, p.co.y, (z0+z1)/2+p.co.z))
    parts.append(bobj(bm, "Gold")); ob = join(parts, name); turn(ob); finish(ob, 50, recalc=False); bake_masks(ob, 8, .5)
    # wind weight lives in B: 0 at the pole, 1 at the tail
    ca = ob.data.color_attributes["Mask"]; zs = [v.co.z for v in ob.data.vertices]
    for d, z in zip(ca.data, zs): d.color = (d.color[0], d.color[1], max(0, min(1, -z/H)), d.color[3])
    print(name, tris(ob))
def link(bm, c, up, side, L, W, r):
    pts = []; n = 9
    for s in (1, -1): pts += [c+up*(s*(L/2-W/2)) + (up*math.sin(t)+side*math.cos(t))*(W/2) for t in (np.linspace(0, math.pi, n) if s > 0 else np.linspace(math.pi, 2*math.pi, n)).tolist()]
    nn = up.cross(side); m = len(pts); K = []
    for i, p in enumerate(pts):
        t = (pts[(i+1) % m]-pts[i-1]).normalized(); q = t.cross(nn); K.append([bm.verts.new(p+q*r*math.cos(b)+nn*r*math.sin(b)) for b in np.linspace(0, 2*math.pi, 8, endpoint=False).tolist()])
    for i in range(m):
        for j in range(8): bm.faces.new((K[i][j], K[i][(j+1) % 8], K[(i+1) % m][(j+1) % 8], K[(i+1) % m][j]))
def chain(a, b, L=.42, W=.24, r=.04, sag=0.):
    a, b = Vector(a), Vector(b); bm = bmesh.new(); D = (b-a).length; n = max(2, int(D/(L-2*r)))
    f = lambda t: a.lerp(b, t)-Vector((0, 0, sag*4*t*(1-t)))
    for i in range(n):
        p, q = f(i/n), f((i+1)/n); up = (q-p).normalized(); s = up.cross(Vector((0, 1, 0)) if abs(up.y) < .9 else Vector((1, 0, 0))).normalized(); s = s if i % 2 == 0 else up.cross(s); link(bm, (p+q)/2, up, s, (q-p).length+2*r, W, r)
    return closed(bobj(bm, "Iron", v=.4))
def brazier():
    rnd = random.Random(2); p = []; Z = -3.6                                               # bracket, three chains, lobed bronze bowl, coals
    prof = [(.05, -.62), (.12, -.60), (.15, -.52), (.09, -.46), (.13, -.40), (.45, -.30), (.72, -.10), (.84, .12), (.86, .22), (.98, .26), (1.01, .33), (.96, .38), (.84, .36), (.78, .20), (.60, .04), (.02, -.02)]
    b = lathe("bowl", prof, 72, False)
    for v in b.data.vertices:
        a = math.atan2(v.co.y, v.co.x); r = math.hypot(v.co.x, v.co.y); k = 1+(.045*abs(math.cos(a*9)) if -.34 < v.co.z < .18 and r > .3 else 0); v.co = Vector((v.co.x*k, v.co.y*k, v.co.z+Z))
    b.data.materials.append(M("Gold")); set_var(b, .4); p.append(orient(b, lambda c: (c.x, c.y, -.4)))
    for i in range(3):
        a = 2*math.pi*i/3+.5; e = Vector((.95*math.cos(a), .95*math.sin(a), Z+.36)); p.append(chain((0, 0, -.35), e, .30, .17, .027))
        bm = bmesh.new(); [setattr(v, 'co', v.co+e) for v in bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=7, radius=.075)['verts']]; p.append(bobj(bm, "Gold"))
    B = Blocks(rnd, 2, breaks=.5)
    for i in range(26): r = .66*math.sqrt(rnd.random()); a = rnd.uniform(0, 6.28); s = rnd.uniform(.07, .14); B.add((r*math.cos(a), r*math.sin(a), Z+.17+rnd.uniform(0, .10)), (s, s*.8, s*.7), .03, .03, .7)
    p.append(B.obj("coal", "Ember"))
    bm = bmesh.new(); rod(bm, (0, -2.0, .35), (0, .1, .35), .085, 10); rod(bm, (0, -1.9, -1.0), (0, -.35, .30), .06, 8); [setattr(v, 'co', Vector((v.co.x*.62, -2.02+v.co.y*.16, -.3+v.co.z*2.0))) for v in bmesh.ops.create_cube(bm, size=1)['verts']]; rod(bm, (0, 0, .35), (0, 0, -.35), .05, 8)
    # eagle-beak curl at the arm's end
    for i in range(12): t0, t1 = i/12*4.2, (i+1)/12*4.2; rod(bm, (0, .1+.20*math.sin(t0), .15+.20*math.cos(t0)), (0, .1+.20*math.sin(t1)*(1-.03*i), .15+.20*math.cos(t1)*(1-.03*i)), .07*(1-i/16), 8)
    p.append(bobj(bm, "Iron")); ob = join(p, "SM_Brazier"); turn(ob); finish(ob, 45, recalc=False); bake_masks(ob, 10, .7); print("SM_Brazier", tris(ob))
def wallchain():
    p = [chain((-4.0, .35, 0), (4.0, .35, 0), .78, .46, .085, sag=2.6)]; T = np.linspace(0, 2*math.pi, 33)[:-1]
    for s in (-1, 1):
        for prof, m in (([(.02, .16), (.30, .15), (.36, .10), (.40, .14), (.48, .14), (.53, .06), (.55, -.05)], "Gold"),):
            o = orient(grid("ros", np.array([[(s*4+r*math.cos(t), y, r*math.sin(t)+.1) for t in T] for r, y in prof]), close_u=True), lambda c: (0, 1, 0)); o.data.materials.append(M(m)); p.append(set_var(o, .5))
        bm = bmesh.new(); link(bm, Vector((s*4, .30, -.12)), Vector((0, .25, -1)).normalized(), Vector((1, 0, 0)), .66, .56, .075); p.append(closed(bobj(bm, "Iron")))
    ob = join(p, "SM_WallChain"); bend(ob); finish(ob, 50, recalc=False); bake_masks(ob, 8, .6); print("SM_WallChain", tris(ob))
if __name__ == "__main__":
    reset(); banner("SM_Banner_Long", 2.5, 9.0, 3); banner("SM_Banner_Small", 2.0, 6.0, 8); brazier(); wallchain(); save("props")
