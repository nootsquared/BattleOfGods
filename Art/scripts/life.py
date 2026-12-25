import sys; sys.path.insert(0, r"C:\BattleOfGods\Art\scripts")
from arena import *
reset()
# quad: x,y in -.5...5, used by every card effect; petal: curled leaf; bird: body, tail, two jointed wings (u = distance out along the wing)
o = grid("SM_Quad", np.array([[(x, 0, z) for x in np.linspace(-.5, .5, 3)] for z in np.linspace(-.5, .5, 9)]), uv=np.array([[(x, z) for x in np.linspace(0, 1, 3)] for z in np.linspace(0, 1, 9)])); o.data.materials.append(M("Marble"))
P = np.array([[((v-.5)*.62*math.sin(math.pi*min(1, u*.93+.07))**.7, u-.5, .22*(u-.5)**2+.35*((v-.5)**2)) for v in np.linspace(0, 1, 4)] for u in np.linspace(0, 1, 6)]); p = grid("SM_Petal", P, uv=np.array([[(v, u) for v in np.linspace(0, 1, 4)] for u in np.linspace(0, 1, 6)])); p.data.materials.append(M("Cloth"))
V = []; F = []; U = []
def add(vs, fs, us): n = len(V); V.extend(vs); U.extend(us); F.extend([[i+n for i in f] for f in fs])
rg = [(-.62, .0, .02), (-.52, .045, .0), (-.40, .062, .01), (-.15, .10, 0), (.15, .085, 0), (.38, .04, .01)]                  # beak to rump along y
vs = [(r*math.cos(a), y, z+r*.85*math.sin(a)) for y, r, z in rg for a in np.linspace(0, 2*math.pi, 7)[:-1]]; add(vs, [[i*6+j, i*6+(j+1) % 6, (i+1)*6+(j+1) % 6, (i+1)*6+j] for i in range(5) for j in range(6)], [0]*len(vs)); add([(-.04, .36, 0), (.04, .36, 0), (.15, .78, .01), (0, .72, .01), (-.15, .78, .01)], [[0, 1, 2, 3], [0, 3, 4]], [0]*5)
for s in (-1, 1):
    pr = [(.06, -.22, .20), (.35, -.30, .16), (.70, -.32, .12), (1.05, -.22, .10), (1.42, .02, .13)]; vs = [q for x, a, b in pr for q in ((s*x, a, .03), (s*x, (a+b)/2, .055), (s*x, b, .02))]; add(vs, [f if s > 0 else f[::-1] for i in range(4) for j in range(2) for f in [[i*3+j, (i+1)*3+j, (i+1)*3+j+1, i*3+j+1]]], [x for x, a, b in pr for _ in range(3)])
b = mesh_obj("SM_Bird", V, F); b.data.materials.append(M("Dark")); uv = b.data.uv_layers.new(name="u"); [setattr(uv.data[l.index], 'uv', (U[l.vertex_index]/1.5, .5)) for l in b.data.loops]
for q in (o, p, b): set_var(q, .5); bake_masks(q, 2, .1); print(q.name, tris(q))
save("life")
