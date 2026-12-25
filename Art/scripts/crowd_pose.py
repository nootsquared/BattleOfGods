import sys; sys.path.insert(0, r"C:\BattleOfGods\Art\scripts")
import bpy, numpy as np, json, math
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; tab = json.load(open(r"C:\BattleOfGods\Art\mocap\clips.json")); X = {s: np.load(rf"C:\BattleOfGods\Art\mocap\anim_{s}.npy") for s in "MF"}
V = ["ManTunic", "ManToga", "Elder", "Woman", "Veiled", "Waver"]; cols = [(.72, .50, .38), (.75, .70, .60), (.55, .12, .10), (.16, .10, .07), (.80, .55, .15)]; clips = [tuple(c) for g in "EIST" for c in tab[g]]
M = [bpy.data.materials.new(str(i)) for i in range(5)]
for m, c in zip(M, cols): m.diffuse_color = (*c, 1)
for i, v in enumerate(V):
    with bpy.data.libraries.load(rf"C:\BattleOfGods\Art\blend\crowd_{v}.blend") as (a, b): b.objects = [f"SM_Crowd_{v}_L0", f"SM_Crowd_{v}_L1"]
    src = b.objects[0]; me = src.data; n = len(me.vertices); P = np.array([q.co[:]+(1,) for q in me.vertices]); u0 = np.zeros((n, 2)); u1 = np.zeros((n, 2))
    for l in me.loops: u0[l.vertex_index] = me.uv_layers["u0"].data[l.index].uv[:]; u1[l.vertex_index] = me.uv_layers["u1"].data[l.index].uv[:]
    ca = me.color_attributes["Mask"]; reg = np.zeros(n)
    for l in me.loops: reg[l.vertex_index] = ca.data[l.vertex_index if ca.domain == 'POINT' else l.index].color[1]
    for k in range(10):
        c0, cn = clips[(k*2+i) % len(clips)]; B = X["F" if v in ("Woman", "Veiled") else "M"][c0+(k*7) % cn]; a, bb = u0[:, 0].astype(int), u0[:, 1].astype(int); w = u1[:, :1]; Q = np.einsum('nij,nj->ni', B[a], P)*w+np.einsum('nij,nj->ni', B[bb], P)*(1-w); m2 = me.copy(); m2.vertices.foreach_set("co", Q.ravel()); m2.materials.clear(); [m2.materials.append(m) for m in M]
        for f in m2.polygons: f.material_index = int(round(max(reg[x] for x in f.vertices)*4))
        o = bpy.data.objects.new("p", m2); sc.collection.objects.link(o); o.location = (k*1.25, i*3.2, 0); o.rotation_euler = (0, 0, (k % 3-1)*.6)
cam = bpy.data.cameras.new("c"); cam.type = 'ORTHO'; cam.ortho_scale = 13.2; o = bpy.data.objects.new("c", cam); sc.collection.objects.link(o); o.location = (5.6, -14, 14.2); o.rotation_euler = (math.radians(55), 0, 0); sc.camera = o; sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.color_type = 'MATERIAL'; sh.show_cavity = True; sh.show_object_outline = True; sh.show_shadows = True; sc.render.resolution_x = 1800; sc.render.resolution_y = 1700; sc.render.filepath = r"C:\BattleOfGods\Art\previews\_crowd.png"; bpy.ops.render.render(write_still=True)
