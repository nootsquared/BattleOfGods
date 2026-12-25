import sys; sys.path.insert(0, r"C:\BattleOfGods\Art\scripts")
from arena import *
reset(); rnd = random.Random(5); nr, na = 150, 512; rr = np.concatenate([np.linspace(.5, 106, 150), np.linspace(106, 125.2, 60)[1:]]); aa = np.linspace(0, 2*math.pi, na, endpoint=False); P = np.zeros((len(rr), na, 3))
for i, r in enumerate(rr):
    for j, a in enumerate(aa):
        x, y = r*math.cos(a), r*math.sin(a); v = Vector((x, y, 0)); h = .05*noise.noise(v*.09)+.025*noise.noise(v*.35); d = max(0, (r-120.25)/4.25); h += d*d*(.40+.40*noise.noise(v*.22+Vector((9, 0, 0))))      # sand drifts up against the wall
        P[i, j] = (x, y, h)
o = orient(grid("SM_Floor", P, close_u=True), lambda c: (0, 0, 1)); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary and e.verts[0].co.length < 2]); bm.to_mesh(o.data); bm.free(); o.data.materials.append(M("Sand")); set_var(o, .5); bake_masks(o, 4, 1.5)
B = Blocks(rnd, 2, breaks=.7)                                                     # fallen chips of the wall, piled where they fell
for k in range(720):
    c = rnd.choice([.25, .9, 1.45, 2.2, 2.75, 3.6, 4.2, 4.9, 5.7]); a = rnd.gauss(c, .10); r = 123.2-abs(rnd.gauss(0, 1.0)); s = .05+.30*rnd.random()**4; B.add((r*math.cos(a), r*math.sin(a), s*.35+max(0, (r-120.25)/4.25)**2*.3), (s*rnd.uniform(.7, 1.4), s, s*.7), .03, .04, .5)
q = B.obj("SM_Rubble", "Basalt"); finish(q, recalc=False); bake_masks(q, 6, .4); save("floor"); print("SM_Floor", tris(o), tris(q))
