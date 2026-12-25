"""hero_view.py -- file.blend out.png "objs regex" cam[,cam...]  cams: f b l r tq bust face faceq faces hand"""
import bpy,sys,re,math
from mathutils import Vector,Matrix
a=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=a[0]); S=bpy.context.scene
C=dict(f=(0,0,.95,1.95),b=(180,0,.95,1.95),l=(90,0,.95,1.95),r=(-90,0,.95,1.95),tq=(35,0,.95,1.95),tqb=(145,0,.95,1.95),bust=(25,0,1.5,.75),bustf=(0,0,1.45,.8),bustb=(180,0,1.45,.8),face=(0,0,1.69,.34),faceq=(35,0,1.69,.34),faces=(90,0,1.69,.34),faceb=(180,0,1.69,.34),facet=(20,40,1.72,.36),legs=(20,0,.4,.95),legsb=(200,0,.4,.95),hip=(20,0,1.0,.7))
for o in bpy.data.objects: o.hide_render=not re.fullmatch(a[2],o.name)
for c in bpy.data.collections: c.hide_render=False
S.render.engine='BLENDER_WORKBENCH'; sh=S.display.shading; sh.light='STUDIO'; sh.show_cavity=True; sh.cavity_type='BOTH'; sh.color_type=a[4] if len(a)>4 else 'MATERIAL'; sh.show_shadows=False
S.render.resolution_x=800; S.render.resolution_y=1000; S.render.film_transparent=False
if not S.world: S.world=bpy.data.worlds.new("w")
S.world.color=(.25,.25,.27); sh.background_type='WORLD'
fs=[]
for k in a[3].split(","):
    if k in C: az,el,z,sc=C[k]; tgt=Vector((0,-.02 if "face" in k else 0,z))
    else: q=[float(t) for t in k.split("/")]; az,el,sc=q[0],q[1],q[5]; tgt=Vector(q[2:5])
    cam=bpy.data.objects.new("c",bpy.data.cameras.new("c")); S.collection.objects.link(cam); S.camera=cam; cam.data.type='ORTHO'; cam.data.ortho_scale=sc; az,el=math.radians(az),math.radians(el)
    d=Vector((math.sin(az)*math.cos(el),-math.cos(az)*math.cos(el),math.sin(el))); cam.location=tgt+d*3; cam.rotation_euler=d.to_track_quat('Z','Y').to_euler(); f=a[1][:-4]+f"_{len(fs)}.png"; S.render.filepath=f; bpy.ops.render.render(write_still=True); fs.append(f)
import subprocess; subprocess.run(["python","-c","import sys;from PIL import Image\nf=sys.argv[2:];I=[Image.open(x).convert('RGB') for x in f];g=Image.new('RGB',(sum(i.width for i in I),I[0].height));x=0\nfor i in I: g.paste(i,(x,0));x+=i.width\ng.save(sys.argv[1])\nimport os;[os.remove(q) for q in f]",a[1]]+fs)
