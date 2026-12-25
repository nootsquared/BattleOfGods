"""A real torch plume: gas simulation, then every frame rendered in soft sunlight. smoke_sim.py -- bake | render a b"""
import bpy,sys,math,os
from mathutils import Vector
a=sys.argv[sys.argv.index("--")+1:]; O=os.environ.get("OUT","C:/BattleOfGods/Art/smoke/"); V=lambda k,d:float(os.environ.get(k,d)); F0,F1=90,250
if a[0]=="bake":
    bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; S.frame_start=1; S.frame_end=F1; S.render.fps=24
    bpy.ops.mesh.primitive_cube_add(size=1,location=(0,0,2)); d=bpy.context.object; d.name="dom"; d.scale=(2.0,1.5,4.0); bpy.ops.object.transform_apply(location=False,scale=True)
    m=d.modifiers.new("f","FLUID"); m.fluid_type='DOMAIN'; s=m.domain_settings; s.domain_type='GAS'; s.resolution_max=int(V('RES',176)); s.use_adaptive_domain=False; s.alpha=V('AL',.3); s.beta=V('BE',4); s.vorticity=V('VO',.12); s.use_dissolve_smoke=True; s.dissolve_speed=125; s.use_dissolve_smoke_log=True; s.time_scale=V('TS',1.6); s.cfl_condition=3; s.cache_directory=O+"cache"; s.cache_type='ALL'; s.cache_frame_start=1; s.cache_frame_end=F1; s.use_noise=False
    for b in("back","front","left","right","top"): setattr(s,"use_collision_border_"+b,False)
    s.use_collision_border_bottom=True
    bpy.ops.mesh.primitive_uv_sphere_add(radius=V('RA',.06),location=(-.10,0,.14)); e=bpy.context.object; e.name="em"; m=e.modifiers.new("f","FLUID"); m.fluid_type='FLOW'; q=m.flow_settings; q.flow_type='SMOKE'; q.flow_behavior='INFLOW'; q.density=1.0; q.temperature=1.5; q.use_initial_velocity=True; q.velocity_coord=(0,0,V('IV',1.2)); q.surface_distance=.6
    t=bpy.data.textures.new("n","CLOUDS"); t.noise_scale=.10; q.use_texture=True; q.noise_texture=t; q.texture_map_type='AUTO'; q.texture_size=1; q.texture_offset=0; q.keyframe_insert("texture_offset",frame=1); q.texture_offset=9; q.keyframe_insert("texture_offset",frame=F1)
    e.keyframe_insert("location",frame=1)
    for f in range(1,F1,9): e.location=(-.10+.022*math.sin(f*.37)+.015*math.sin(f*.83),.02*math.cos(f*.51),.14); e.keyframe_insert("location",frame=f)
    bpy.ops.object.effector_add(type='TURBULENCE',location=(0,0,2)); w=bpy.context.object.field; w.strength=V('TU',.4); w.size=V('SZ',.4); w.flow=0; w.noise=1.0; to=bpy.context.object
    for f,z in((1,0),(F1,V('MV',9))): to.location=(z*.21,z*.13,2+z); to.keyframe_insert("location",frame=f)
    for c_ in (to.animation_data.action.layers[0].strips[0].channelbags[0].fcurves if hasattr(to.animation_data.action,'layers') else to.animation_data.action.fcurves):
        for k_ in c_.keyframe_points: k_.interpolation='LINEAR'
    import random; rn=random.Random(4); f=1
    while f<F1:      # the flame breathes: a fuller puff, then a thin moment
        q.density=rn.uniform(.75,1.3); q.temperature=rn.uniform(1.2,2.2); q.keyframe_insert("density",frame=f); q.keyframe_insert("temperature",frame=f); f+=rn.randint(3,6); q.density=rn.uniform(.10,.45); q.temperature=rn.uniform(.5,1.0); q.keyframe_insert("density",frame=f); q.keyframe_insert("temperature",frame=f); f+=rn.randint(2,5)
    bpy.ops.object.effector_add(type='WIND',location=(-3,0,2),rotation=(0,math.radians(90),0)); bpy.context.object.field.strength=V('WI',.03)
    bpy.context.view_layer.objects.active=d; [o.select_set(o==d) for o in bpy.data.objects]; bpy.ops.wm.save_as_mainfile(filepath=O+"plume.blend"); print("BAKE",bpy.ops.fluid.bake_all()); bpy.ops.wm.save_mainfile()
else:
    bpy.ops.wm.open_mainfile(filepath=O+"plume.blend"); S=bpy.context.scene; d=bpy.data.objects["dom"]; bpy.data.objects["em"].hide_render=True
    m=bpy.data.materials.new("sm"); m.use_nodes=True; T=m.node_tree; T.nodes.clear(); out=T.nodes.new("ShaderNodeOutputMaterial"); v=T.nodes.new("ShaderNodeVolumePrincipled"); T.links.new(v.outputs[0],out.inputs["Volume"]); v.inputs["Color"].default_value=(.78,.78,.78,1); v.inputs["Density"].default_value=float(os.environ.get("DEN","9")); v.inputs["Anisotropy"].default_value=.25; d.data.materials.clear(); d.data.materials.append(m)
    W=bpy.data.worlds.new("w"); S.world=W; W.use_nodes=True; b=W.node_tree.nodes["Background"]; b.inputs[0].default_value=(1,1,1,1); b.inputs[1].default_value=.35
    l=bpy.data.lights.new("s","SUN"); l.energy=4.2; l.angle=.35; o=bpy.data.objects.new("s",l); S.collection.objects.link(o); o.rotation_euler=Vector((.55,-.35,.75)).to_track_quat('Z','Y').to_euler()
    c=bpy.data.cameras.new("c"); c.type='ORTHO'; c.ortho_scale=4.0; o=bpy.data.objects.new("c",c); S.collection.objects.link(o); o.location=(0,-8,2); o.rotation_euler=(math.pi/2,0,0); S.camera=o
    S.render.engine='CYCLES'; S.cycles.samples=24; S.cycles.use_denoising=True; S.cycles.volume_bounces=1; S.render.film_transparent=True; S.render.resolution_x=256; S.render.resolution_y=512; S.view_settings.view_transform='Standard'; S.render.image_settings.file_format='PNG'; S.render.image_settings.color_mode='RGBA'
    p=bpy.context.preferences.addons['cycles'].preferences
    try: p.compute_device_type='OPTIX'; p.get_devices(); [setattr(x,'use',x.type=='OPTIX') for x in p.devices]; S.cycles.device='GPU'
    except Exception as e: print("cpu",e)
    for f in range(int(a[1]),int(a[2]),int(a[3]) if len(a)>3 else 1): S.frame_set(f); S.render.filepath=O+f"f/{f:03d}.png"; bpy.ops.render.render(write_still=True)
    print("RENDERED")
