import sys; sys.path.insert(0, r"C:\BattleOfGods\Art\scripts")
from preview import *
from arena import RAD, BAYS
reset()
def load(f):
    with bpy.data.libraries.load(ART+rf"\blend\{f}.blend") as (a, b): b.objects = [n for n in a.objects if n.startswith("SM_")]
    return {o.name: o for o in b.objects}
L = {}; [L.update(load(f)) for f in ("arena_walls", "arena_gates", "arena_pil")]
def put(n, k):
    o = bpy.data.objects.new(n+str(k), L[n].data); bpy.context.scene.collection.objects.link(o); o.rotation_euler.z = k*2*math.pi/BAYS; return o
for k, n in ((-2, "A"), (-1, "Gate"), (0, "B"), (1, "Grand"), (2, "C")): put("SM_Wall_"+n, k)
for k in range(-3, 3): put("SM_Pilaster_"+"AB"[k % 2], k+.5)
for o in L.values(): outline(o, .035) if False else None
toon()
seen = set()
for o in list(bpy.context.scene.collection.objects):
    if o.data.name not in seen: seen.add(o.data.name)
    if o.type == 'MESH':
        n = len(o.data.materials); 
        if not any(m and m.name == "ink_line" for m in o.data.materials): outline(o, .03)
        else: s = o.modifiers.new("ink", "SOLIDIFY"); s.thickness = -.03; s.offset = -1; s.use_flip_normals = True; s.material_offset = n-1; s.use_rim = False
g = grid("ground", np.array([[(40, -40, 0), (40, 40, 0)], [(90, -40, 0), (90, 40, 0)]], float)); g.data.materials.append(bpy.data.materials.new("Sand")); m = g.data.materials[0]; m.use_nodes = True; m.diffuse_color = (.72, .56, .38, 1)
stage((1700, 900), (38, 0, 72)); toon()
shot(ART+r"\previews\gold_wall.png", (46, -6, 5), (75, 0, 10), 32)
shot(ART+r"\previews\gold_close.png", (66.5, -8.5, 14.6), (74.5, -4.9, 16.4), 42)
shot(ART+r"\previews\gold_crack.png", (66, -8.6, 5.5), (74.5, -4.9, 6.5), 34)
