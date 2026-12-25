"""sheet of the npz meshes: blender -b -P plants_look.py ; PL names, OUT png, optional HGT spacing"""
import sys,os; sys.path[:0]=[r"C:\BattleOfGods\Art\map"]
from bl_b import *
names=os.environ["PL"].split(); out_=os.environ["OUT"]; cols=int(os.environ.get("COLS","5")); gap=float(os.environ.get("GAP","1.2")); el=float(os.environ.get("EL","25")); yawd=float(os.environ.get("YAW","0")); reset(); sc=bpy.context.scene
m=bpy.data.materials.new("L"); m.use_nodes=True; nt=m.node_tree; b=next(n for n in nt.nodes if n.type=="BSDF_PRINCIPLED"); a=nt.nodes.new("ShaderNodeVertexColor"); a.layer_name="Mask"; mx=nt.nodes.new("ShaderNodeVectorMath"); mx.operation="MULTIPLY"; nt.links.new(a.outputs[0],mx.inputs[0]); nt.links.new(a.outputs[0],mx.inputs[1]); nt.links.new(mx.outputs[0],b.inputs["Base Color"]); b.inputs["Roughness"].default_value=1; b.inputs["Specular IOR Level"].default_value=0
gm=mat("G",(.13,.17,.05)); X=[]
for i,n in enumerate(names):
    z=np.load(rf"C:\BattleOfGods\Art\map\blend\plants\{n}.npz"); V,F=z["V"],z["F"]; me=bpy.data.meshes.new(n); me.from_pydata(V.tolist(),[],F.tolist()); ca=me.color_attributes.new("Mask",'FLOAT_COLOR','POINT'); ca.data.foreach_set("color",z["C"].astype('f4').ravel()); me.polygons.foreach_set("use_smooth",np.ones(len(F),bool)); me.normals_split_custom_set_from_vertices(z["N"].astype('f4')); me.materials.append(m); o=bpy.data.objects.new(n,me); sc.collection.objects.link(o)
    x,y=(i%cols)*gap,-(i//cols)*gap*float(os.environ.get("ASP","1")); o.location=(x,y,float(os.environ.get("DZ","0"))); o.rotation_euler=(0,0,math.radians(yawd)); X.append((x,y))
X=np.array(X); c=X.mean(0); span=max(np.ptp(X[:,0])+gap,1)
bpy.ops.mesh.primitive_plane_add(size=400,location=(0,0,float(os.environ.get("FLOOR","0")))); bpy.context.object.data.materials.append(gm)
s=bpy.data.lights.new("s","SUN"); s.energy=4; s.color=(1,.85,.65); s.angle=.02; so=bpy.data.objects.new("s",s); so.rotation_euler=(math.radians(55),0,math.radians(float(os.environ.get("SUN","-40")))); sc.collection.objects.link(so)
w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; bg=next(n for n in w.node_tree.nodes if n.type=="BACKGROUND"); bg.inputs[0].default_value=(.45,.5,.75,1); bg.inputs[1].default_value=.7
cam=bpy.data.cameras.new("c"); cam.lens=50; co=bpy.data.objects.new("c",cam); sc.collection.objects.link(co); sc.camera=co; D=float(os.environ.get("DIST","0")) or span*1.5; e=math.radians(el); tz=float(os.environ.get("TZ",".15")); co.location=(c[0],c[1]-D*math.cos(e),tz+D*math.sin(e)); co.rotation_euler=(math.pi/2-e,0,0)
for eng in ("BLENDER_EEVEE","BLENDER_EEVEE_NEXT"):
    try: sc.render.engine=eng; break
    except TypeError: pass
sc.render.resolution_x=int(os.environ.get("RX","1400")); sc.render.resolution_y=int(os.environ.get("RY","900")); sc.view_settings.view_transform="Standard"; sc.eevee.taa_render_samples=8; sc.render.filepath=out_; bpy.ops.render.render(write_still=True)
