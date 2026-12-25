"""One puff of smoke: gas simulation, camera rides with it, rendered in soft sun. puff_sim.py -- outdir  (env: seed, look)"""
import bpy,sys,math,os,numpy as np
from mathutils import Vector
O=sys.argv[-1]; V=lambda k,d:float(os.environ.get(k,d)); N=int(V('NF',64)); step=int(V('ST',1)); sd=int(V('SEED',1)); os.makedirs(O+"/f",exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; F1=N+6; S.frame_start=1; S.frame_end=F1; S.render.fps=24
bpy.ops.mesh.primitive_cube_add(size=1,location=(0,0,1.7)); d=bpy.context.object; d.scale=(2.2,2.2,3.4); bpy.ops.object.transform_apply(location=False,scale=True)
s=d.modifiers.new("f","FLUID"); s.fluid_type='DOMAIN'; s=s.domain_settings; s.domain_type='GAS'; s.resolution_max=int(V('RES',120)); s.use_adaptive_domain=True; s.adapt_margin=6; s.adapt_threshold=.002; s.alpha=0; s.beta=V('BE',1.6); s.vorticity=V('VO',.25); s.time_scale=V('TS',1.); s.cache_directory=O+"/cache"; s.cache_type='ALL'; s.cache_frame_start=1; s.cache_frame_end=F1
rn=np.random.default_rng(sd)
for i in range(9):       # a clump of uneven blobs, each with its own kick
    p=rn.normal(0,.13,3); r=rn.uniform(.10,.20); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3,radius=r,location=(p[0],p[1],.5+p[2]*.8)); e=bpy.context.object; e.hide_render=True; q=e.modifiers.new("f","FLUID"); q.fluid_type='FLOW'; q=q.flow_settings; q.flow_type='SMOKE'; q.flow_behavior='INFLOW'; q.density=1; q.temperature=float(rn.uniform(.5,2.)); q.use_initial_velocity=True; k=rn.normal(0,V('KI',.35),3); q.velocity_coord=(p[0]*1.5+k[0],p[1]*1.5+k[1],.3+k[2]); q.velocity_normal=.25
    t=bpy.data.textures.new("n","CLOUDS"); t.noise_scale=.12; q.use_texture=True; q.noise_texture=t; q.texture_size=1; q.texture_offset=float(i*3+sd)
    q.use_inflow=True; q.keyframe_insert("use_inflow",frame=4); q.use_inflow=False; q.keyframe_insert("use_inflow",frame=5)
bpy.context.view_layer.objects.active=d; [o.select_set(o==d) for o in bpy.data.objects]; bpy.ops.wm.save_as_mainfile(filepath=O+"/p.blend"); print("BAKE",bpy.ops.fluid.bake_all())
m=bpy.data.materials.new("sm"); m.use_nodes=True; T=m.node_tree; T.nodes.clear(); out=T.nodes.new("ShaderNodeOutputMaterial"); v=T.nodes.new("ShaderNodeVolumePrincipled"); T.links.new(v.outputs[0],out.inputs["Volume"]); v.inputs["Color"].default_value=(.86,.86,.86,1); v.inputs["Anisotropy"].default_value=.2; d.data.materials.append(m)
W=bpy.data.worlds.new("w"); S.world=W; W.use_nodes=True; b=next(n for n in W.node_tree.nodes if n.type=="BACKGROUND"); b.inputs[0].default_value=(1,1,1,1); b.inputs[1].default_value=.25
l=bpy.data.lights.new("s","SUN"); l.energy=5; l.angle=.3; o=bpy.data.objects.new("s",l); S.collection.objects.link(o); o.rotation_euler=Vector((.6,-.35,.75)).to_track_quat('Z','Y').to_euler()
c=bpy.data.cameras.new("c"); c.type='ORTHO'; cam=bpy.data.objects.new("c",c); S.collection.objects.link(cam); cam.rotation_euler=(math.pi/2,0,0); S.camera=cam
S.render.engine='CYCLES'; S.cycles.samples=32; S.cycles.use_denoising=True; S.cycles.volume_bounces=3; S.render.film_transparent=True; S.render.resolution_x=S.render.resolution_y=256; S.view_settings.view_transform='Standard'; S.render.image_settings.file_format='PNG'; S.render.image_settings.color_mode='RGBA'
p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='OPTIX'; p.get_devices(); [setattr(x,'use',x.type=='OPTIX') for x in p.devices]; S.cycles.device='GPU'
def frame(f):
    S.frame_set(f); e=d.evaluated_get(bpy.context.evaluated_depsgraph_get()); g=e.modifiers[0].domain_settings; r=tuple(g.domain_resolution); a=np.empty(r[0]*r[1]*r[2],'f'); g.density_grid.foreach_get(a); a=a.reshape(r[2],r[1],r[0]); bb=np.array([e.matrix_world@Vector(q) for q in e.bound_box]); lo,hi=bb.min(0),bb.max(0); z=lo[2]+(np.arange(r[2])+.5)/r[2]*(hi[2]-lo[2]); x=lo[0]+(np.arange(r[0])+.5)/r[0]*(hi[0]-lo[0]); w=a.sum()+1e-6; pz=a.sum((1,2)); px=a.sum((0,1)); cz=(pz*z).sum()/w; cx=(px*x).sum()/w; sg=max(math.sqrt((pz*(z-cz)**2).sum()/w),math.sqrt((px*(x-cx)**2).sum()/w)); return cx,cz,sg
fr=list(range(6,6+N,1)); K=np.array([frame(f) for f in fr]); t=np.arange(len(fr)); K=np.stack([np.polyval(np.polyfit(t,K[:,i],3),t) for i in range(3)],1); print("SIZE",K[0].round(2),K[-1].round(2))
for i in range(int(V("A",0)),len(fr),step):
    cx,cz,sg=K[i]; S.frame_set(fr[i]); cam.location=(cx,-6,cz); c.ortho_scale=sg*V("FR",6.6); v.inputs["Density"].default_value=V('DEN',5)*(.35/max(sg,.05))**0*(K[i,2]/K[0,2])**V('KE',1.3); S.render.filepath=O+f"/f/{i:03d}.png"; bpy.ops.render.render(write_still=True)
print("RENDERED")
