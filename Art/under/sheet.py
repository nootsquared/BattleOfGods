"""contact sheet of props. blender -b -P sheet.py -- name ..."""
import bpy,sys,math
from mathutils import Vector
C=dict(UWood=(.22,.12,.06),UBronze=(.35,.2,.08),UIron=(.05,.05,.06),UGold=(.8,.5,.1),UMarble=(.6,.52,.42),UDark=(.05,.045,.06),UTerra=(.42,.16,.07),UCloth=(.35,.03,.03),UCream=(.6,.5,.35),UVoid=(.004,.004,.006),UTrav=(.4,.3,.2),UPool=(.05,.25,.25))
N=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; s.render.engine='BLENDER_WORKBENCH'; sh=s.display.shading; sh.light='STUDIO'; sh.color_type='MATERIAL'; sh.show_cavity=True; sh.show_shadows=True; s.render.resolution_x,s.render.resolution_y=640,560; s.view_settings.view_transform='Standard'
w=bpy.data.worlds.new("w"); s.world=w; w.color=(.3,.3,.32); cam=bpy.data.objects.new("c",bpy.data.cameras.new("c")); s.collection.objects.link(cam); s.camera=cam; cam.data.lens=45
for n in N:
    A=set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=rf"C:\BattleOfGods\Art\under\fbx\{n}.fbx"); O=[o for o in bpy.data.objects if o not in A]
    for m in bpy.data.materials: m.diffuse_color=(*C.get(m.name.split(".")[0],(.5,.5,.5)),1)
    P=[o.matrix_world@Vector(c) for o in O if o.type=='MESH' for c in o.bound_box]; lo=Vector([min(p[i] for p in P) for i in range(3)]); hi=Vector([max(p[i] for p in P) for i in range(3)]); c=(lo+hi)/2; r=(hi-lo).length/2; d=Vector((.45,.85,.28)).normalized(); cam.location=c+d*r*2.9; cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); cam.data.clip_end=500
    s.render.filepath=rf"C:\BattleOfGods\Art\map\shots\pr_{n}.png"; bpy.ops.render.render(write_still=True); [bpy.data.objects.remove(o) for o in O]
