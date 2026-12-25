"""Soft painted preview: hero_show.py file out cams"""
import bpy,sys,math,subprocess
from mathutils import Vector
a=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=a[0]); S=bpy.context.scene
if 'rigged' in a[0]: bpy.data.objects['Armature'].scale=(.01,)*3; bpy.data.shape_keys[0].key_blocks['Blink'].value=0
for o in bpy.data.objects: o.hide_render=o.type!="MESH"
S.render.engine='BLENDER_EEVEE'; S.eevee.taa_render_samples=24; S.view_settings.view_transform='Standard'
S.world=S.world or bpy.data.worlds.new("w"); S.world.use_nodes=True; S.world.node_tree.nodes["Background"].inputs[0].default_value=(.42,.44,.55,1); S.world.node_tree.nodes["Background"].inputs[1].default_value=.75
def sun(az,el,e,c): l=bpy.data.lights.new("s","SUN"); l.energy=e; l.color=c; l.angle=.12; o=bpy.data.objects.new("s",l); S.collection.objects.link(o); d=Vector((math.sin(az)*math.cos(el),-math.cos(az)*math.cos(el),math.sin(el))); o.rotation_euler=d.to_track_quat('Z','Y').to_euler()
sun(math.radians(-38),math.radians(42),3.0,(1,.90,.74)); sun(math.radians(150),math.radians(30),1.3,(.75,.85,1))
C=dict(f=(0,0,0,0,.95,1.95),tq=(35,0,0,0,.95,1.95),tqr=(-35,0,0,0,.95,1.95),tqb=(150,8,0,0,.95,1.95),b=(180,0,0,0,.95,1.95),bust=(-28,2,0,0,1.52,.72),face=(-22,0,0,-.06,1.675,.36),facel=(28,0,0,-.06,1.675,.36),faceb=(170,8,0,-.02,1.70,.40),faces=(-75,0,0,-.05,1.675,.36),torso=(-20,5,0,0,1.25,.75),legs=(25,8,0,0,.36,.85),front=(0,-8,0,-.06,1.66,.36),hand=(-55,20,-.49,-.18,1.04,.42)); S.render.resolution_x=800; S.render.resolution_y=1000; fs=[]
for k in a[2].split(","):
    q=C[k]; c=bpy.data.objects.new("c",bpy.data.cameras.new("c")); S.collection.objects.link(c); S.camera=c; c.data.type='ORTHO'; c.data.ortho_scale=q[5]; az,el=math.radians(q[0]),math.radians(q[1]); d=Vector((math.sin(az)*math.cos(el),-math.cos(az)*math.cos(el),math.sin(el))); c.location=Vector(q[2:5])+d*3; c.rotation_euler=d.to_track_quat('Z','Y').to_euler(); f=a[1][:-4]+f"_{len(fs)}.png"; S.render.filepath=f; bpy.ops.render.render(write_still=True); fs.append(f)
subprocess.run(["python","-c","import sys,os;from PIL import Image\nf=sys.argv[2:];I=[Image.open(x).convert('RGB') for x in f];g=Image.new('RGB',(sum(i.width for i in I),I[0].height));x=0\nfor i in I: g.paste(i,(x,0));x+=i.width\ng.save(sys.argv[1]);[os.remove(q) for q in f]",a[1]]+fs)
