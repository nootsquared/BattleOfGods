import bpy, math
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
with bpy.data.libraries.load(r"C:\BattleOfGods\Art\blend\humans_src.blend") as (a, b): b.objects = ['GEO-body_male_realistic', 'GEO-body_female_realistic']
for i, o in enumerate(b.objects):
    o.modifiers.clear(); sc.collection.objects.link(o); o.parent = None; o.location = (i*1.0, 0, 0); o.rotation_euler = (0, 0, 0); q = o.copy(); sc.collection.objects.link(q); q.location = (2+i*.6, 0, 0); q.rotation_euler = (0, 0, math.pi/2); xs = [v.co[:] for v in o.data.vertices]; print("B", o.name, [round(min(c[k] for c in xs), 3) for k in range(3)], [round(max(c[k] for c in xs), 3) for k in range(3)], o.scale[:]); h = max(xs, key=lambda c: c[0]); print("hand tip", h)
for k in range(20):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(1.2, .5, k/10)); bpy.context.object.scale = (4, .002, .002 if k % 5 else .005)
for k in range(-5, 30):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(k/10, .5, .95)); bpy.context.object.scale = (.002 if k % 5 else .005, .002, 2)
cam = bpy.data.cameras.new("c"); cam.type = 'ORTHO'; cam.ortho_scale = 3.6; o = bpy.data.objects.new("c", cam); sc.collection.objects.link(o); o.location = (1.2, -8, .93); o.rotation_euler = (math.pi/2, 0, 0); sc.camera = o; sc.render.engine = 'BLENDER_WORKBENCH'; sc.render.resolution_x = 1800; sc.render.resolution_y = 980; sc.render.filepath = r"C:\BattleOfGods\Art\previews\_body.png"; bpy.ops.render.render(write_still=True)
