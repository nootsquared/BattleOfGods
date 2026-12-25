"""five cast pictures as small lit 3D scenes. blender -b -P mock_casts.py -- name"""
import bpy,math,sys,random
from mathutils import Vector as V
n=sys.argv[-1]; O="C:/BattleOfGods/Art/mock/"
if n=="sanctuary": bpy.ops.wm.open_mainfile(filepath="C:/BattleOfGods/Art/hero/rigged.blend")
else: bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene
for o in list(S.objects):
    if o.type in("LIGHT","CAMERA"): bpy.data.objects.remove(o)
S.render.engine="CYCLES"; S.cycles.samples=96; S.cycles.use_denoising=True
try:
    P=bpy.context.preferences.addons["cycles"].preferences; P.compute_device_type="OPTIX"; P.get_devices(); [setattr(d,"use",d.type=="OPTIX") for d in P.devices]; S.cycles.device="GPU"
except Exception as e: print("cpu",e)
S.render.resolution_x=S.render.resolution_y=640; S.render.film_transparent=False; S.view_settings.view_transform="AgX"
try: S.view_settings.look="AgX - Punchy"
except TypeError: pass
def mat(name,col,rough=.4,metal=0,em=0,emc=None,trans=0,ior=1.3):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=next(x for x in m.node_tree.nodes if x.type=="BSDF_PRINCIPLED"); b.inputs["Base Color"].default_value=(*col,1); b.inputs["Roughness"].default_value=rough; b.inputs["Metallic"].default_value=metal; b.inputs["Transmission Weight"].default_value=trans; b.inputs["IOR"].default_value=ior; b.inputs["Emission Color"].default_value=(*(emc or col),1); b.inputs["Emission Strength"].default_value=em; return m
def mesh(name,v,f,m,smooth=False,bev=0):
    d=bpy.data.meshes.new(name); d.from_pydata(v,[],f); d.update(); o=bpy.data.objects.new(name,d); S.collection.objects.link(o); d.materials.append(m)
    if smooth: [setattr(p,"use_smooth",True) for p in d.polygons]
    if bev: q=o.modifiers.new("b","BEVEL"); q.width=bev; q.segments=2
    return o
def tube(pts,m,res=24):
    """pts: (x,y,z,r)"""
    c=bpy.data.curves.new("t","CURVE"); c.dimensions="3D"; c.bevel_depth=1; c.bevel_resolution=10; c.use_fill_caps=True; s=c.splines.new("NURBS"); s.points.add(len(pts)-1); s.use_endpoint_u=True; s.order_u=4; s.resolution_u=res
    for p,q in zip(s.points,pts): p.co=(*q[:3],1); p.radius=q[3]
    o=bpy.data.objects.new("t",c); S.collection.objects.link(o); c.materials.append(m); return o
def light(p,e,c,size=2,to=(0,0,0)):
    l=bpy.data.lights.new("l","AREA"); l.energy=e; l.color=c; l.size=size; o=bpy.data.objects.new("l",l); o.location=p; o.rotation_euler=(V(to)-V(p)).to_track_quat("-Z","Y").to_euler(); S.collection.objects.link(o)
def cam(p,to,lens=70,roll=0): c=bpy.data.cameras.new("c"); c.lens=lens; o=bpy.data.objects.new("c",c); o.location=p; o.rotation_euler=(V(to)-V(p)).to_track_quat("-Z","Y").to_euler(); o.rotation_euler.rotate_axis("Z",roll); S.collection.objects.link(o); S.camera=o
def back(inner,outer,y=3,z=0):
    m=bpy.data.materials.new("bg"); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); N=t.nodes.new; tc=N("ShaderNodeTexCoord"); g=N("ShaderNodeTexGradient"); g.gradient_type="SPHERICAL"; mp=N("ShaderNodeMapping"); mp.inputs["Scale"].default_value=(.32,.32,.32); r=N("ShaderNodeValToRGB"); r.color_ramp.elements[0].color=(*outer,1); r.color_ramp.elements[1].color=(*inner,1); e=N("ShaderNodeEmission"); o=N("ShaderNodeOutputMaterial"); L=t.links.new; L(tc.outputs["Object"],mp.inputs[0]); L(mp.outputs[0],g.inputs[0]); L(g.outputs[0],r.inputs[0]); L(r.outputs[0],e.inputs[0]); L(e.outputs[0],o.inputs[0])
    b=mesh("bg",[(-12,0,-12),(12,0,-12),(12,0,12),(-12,0,12)],[(0,1,2,3)],m); b.location=(0,y,z)
w=bpy.data.worlds.new("w"); S.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(.05,.05,.07,1)
random.seed(4)
if n=="flame":
    back((.30,.035,.008),(.018,.004,.006)); 
    def fire(col1,col2,em,name):
        m=mat(name,col1,.6,0,em); t=m.node_tree; b=next(x for x in t.nodes if x.type=="BSDF_PRINCIPLED"); tc=t.nodes.new("ShaderNodeTexCoord"); sx=t.nodes.new("ShaderNodeSeparateXYZ"); r=t.nodes.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].color=(*col2,1); r.color_ramp.elements[1].color=(*col1,1); r.color_ramp.elements[0].position=.1; r.color_ramp.elements[1].position=.85; t.links.new(tc.outputs["Generated"],sx.inputs[0]); t.links.new(sx.outputs[2],r.inputs[0]); t.links.new(r.outputs[0],b.inputs["Emission Color"]); t.links.new(r.outputs[0],b.inputs["Base Color"]); return m
    A=fire((.75,.03,.004),(1,.16,.01),1.5,"a"); B=fire((1,.17,.01),(1,.42,.05),2.4,"b"); C=fire((1,.50,.08),(1,.82,.35),4,"c")
    def lick(x,h,r,sw,y,m,z0=-1.25): tube([(x*.4,y,z0,r*.55),(x*.9,y,z0+h*.16,r),(x+sw*.7,y,z0+h*.38,r*.92),(x-sw*.3,y,z0+h*.60,r*.55),(x+sw*.4,y,z0+h*.82,r*.24),(x+sw*1.5,y,z0+h,.004)],m)
    for a in((-.62,1.75,.34,-.16,.5),(.66,1.9,.34,.16,.5),(-.22,2.75,.50,.22,.45),(.28,2.35,.45,-.20,.5)): lick(*a,A)
    for a in((-.34,1.55,.29,-.10,0),(.36,1.65,.28,.12,0),(.02,2.05,.38,.16,.05)): lick(*a,B)
    for a in((-.12,1.05,.22,-.08,-.5),(.16,1.25,.24,.08,-.5)): lick(*a,C)
    for i in range(12): bpy.ops.mesh.primitive_ico_sphere_add(radius=random.uniform(.012,.035),location=(random.uniform(-1.1,1.1),-.3,random.uniform(-.3,1.4))); bpy.context.object.data.materials.append(C)
    cam((0,-7,.05),(0,0,.12),80)
if n=="ice":
    back((.03,.16,.34),(.004,.012,.04)); I=mat("ice",(.45,.80,1),.06,0,.10,(.1,.45,1),.75,1.31); 
    def cr(b,d,h,r):
        v=[];k=6; a0=random.random()
        for z,q in((0,.75),(h*.70,1),(h,0)):
            for i in range(k): a=a0+i*math.tau/k; v.append((math.cos(a)*r*q*(1+.12*math.sin(i*2.4)),math.sin(a)*r*q,z+(math.cos(a)*r*.35 if q==1 else 0)))
        f=[(i,(i+1)%k,k+(i+1)%k,k+i) for i in range(k)]+[(k+i,k+(i+1)%k,2*k) for i in range(k)]+[tuple(range(k))[::-1]]; o=mesh("c",v[:13],f,I,bev=.012); o.location=b; o.rotation_euler=V(d).to_track_quat("Z","Y").to_euler()
    for b,d,h,r in(((0,0,-1.3),(.06,-.05,1),2.75,.36),((-.35,.1,-1.3),(-.42,0,1),2.0,.27),((.38,.05,-1.3),(.45,-.05,1),2.15,.28),((-.55,-.2,-1.3),(-.85,-.1,1),1.45,.20),((.6,-.2,-1.3),(.95,-.15,1),1.45,.20),((.12,-.45,-1.3),(.20,-.5,1),1.25,.20),((-.2,-.45,-1.3),(-.25,-.55,1),1.0,.17)): cr(b,d,h,r)
    light((-3,-3,3.5),260,(.8,.93,1),1.2); light((3,.5,1.5),320,(.25,.55,1),1.5); light((0,1.6,-1),160,(.3,.8,1),2); cam((0,-7,.4),(0,0,-.02),82)
G=lambda:mat("gold",(.95,.52,.13),.24,1)
if n=="heaven":
    back((.34,.17,.04),(.022,.010,.012)); g=G(); H=mat("light",(1,.85,.5),.3,0,9); R=bpy.data.objects.new("R",None); S.collection.objects.link(R); ob=[]
    ob.append(mesh("blade",[(0,0,1.9),(-.27,0,.95),(0,-.13,.80),(.27,0,.95),(0,.13,.80),(-.10,0,.30),(.10,0,.30),(0,-.08,.30),(0,.08,.30)],[(0,1,2),(0,2,3),(0,3,4),(0,4,1),(1,5,7,2),(2,7,6,3),(3,6,8,4),(4,8,5,1)],g,bev=.012))
    ob.append(tube([(0,-.10,1.55,.004),(0,-.17,1.05,.028),(0,-.16,.75,.034),(0,-.10,.42,.004)],H)); ob.append(tube([(0,0,.42,.055),(0,0,-.6,.05),(0,0,-1.9,.05)],g))
    for s in(-1,1): ob.append(tube([(0,0,.34,.075),(s*.28,0,.28,.075),(s*.52,0,.46,.055),(s*.56,0,.82,.004)],g))
    for z in(.18,-.05,-.75): bpy.ops.mesh.primitive_torus_add(location=(0,0,z),major_radius=.062,minor_radius=.034); o=bpy.context.object; o.data.materials.append(g); ob.append(o)
    for o in ob: o.parent=R
    R.rotation_euler=(0,math.radians(43),0); R.location=(-.12,0,-.12); R.scale=(1.05,)*3
    light((-3,-4,3),420,(1,.93,.82),1.4); light((3,-.5,-1.5),380,(1,.45,.12),1.6); light((1.5,2,3),500,(1,.8,.5),1); cam((0,-7,0),(0,0,0),82)
if n=="bow":
    back((.30,.030,.022),(.020,.004,.008)); g=G(); H=mat("light",(1,.62,.20),.3,0,7); s=mat("str",(1,.85,.6),.4,0,2.5); r=mat("red",(.40,.012,.012),.5); R=bpy.data.objects.new("R",None); S.collection.objects.link(R); ob=[]
    for q in(1,-1): ob.append(tube([(0,0,q*.12,.075),(.06,0,q*.38,.10),(-.05,0,q*.82,.085),(-.42,0,q*1.22,.06),(-.62,0,q*1.42,.05),(-.60,0,q*1.62,.045),(-.42,0,q*1.70,.01)],g)); ob.append(tube([(-.60,0,q*1.50,.012),(-.86,0,q*.7,.012),(-1.08,0,0,.012)],s,2)); 
    ob.append(tube([(0,0,.20,.088),(0,0,0,.095),(0,0,-.20,.088)],r)); ob.append(tube([(-1.1,-.11,0,.026),(0,-.11,0,.026),(1.05,-.11,0,.026)],H)); ob.append(mesh("hd",[(1.62,-.11,0),(1.0,-.11,.20),(1.12,-.18,0),(1.0,-.11,-.20),(1.12,-.04,0)],[(0,1,2),(0,2,3),(0,3,4),(0,4,1),(1,4,2),(2,4,3)],H))
    for z in(1,-1): ob.append(mesh("f",[(-1.12,-.11,0),(-.72,-.11,0),(-.86,-.11,z*.17),(-1.26,-.11,z*.17)],[(0,1,2,3)],r))
    for o in ob: o.parent=R
    R.rotation_euler=(0,math.radians(-42),0); R.scale=(.92,)*3; R.location=(-.12,0,-.14); light((-3,-4,3),420,(1,.93,.82),1.4); light((3,-.5,-1.5),330,(1,.35,.12),1.6); light((1.5,2,3),500,(1,.8,.5),1); cam((0,-7,0),(0,0,0),82)
if n=="sanctuary":
    print([ (o.name,o.type,tuple(round(x,2) for x in o.dimensions),o.hide_render) for o in S.objects][:20]); hs=[o for o in S.objects if o.type=="MESH" and not o.hide_render]; pts=[o.matrix_world@V(c) for o in hs for c in o.bound_box]; z0=min(p.z for p in pts); z1=max(p.z for p in pts); h=z1-z0; k=1.62/h; R=bpy.data.objects.new("R",None); S.collection.objects.link(R)
    for o in S.objects:
        if o.parent is None and o is not R: o.parent=R
    R.scale=(k,)*3; R.location=(0,0,-1.05-z0*k); back((.02,.22,.19),(.003,.018,.022))
    m=bpy.data.materials.new("dome"); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); N=t.nodes.new; f=N("ShaderNodeLayerWeight"); f.inputs[0].default_value=.22; tr=N("ShaderNodeBsdfTransparent"); e=N("ShaderNodeEmission"); e.inputs[0].default_value=(.20,1,.78,1); e.inputs[1].default_value=3.2; x=N("ShaderNodeMixShader"); o=N("ShaderNodeOutputMaterial"); L=t.links.new; L(f.outputs["Facing"],x.inputs[0]); L(tr.outputs[0],x.inputs[1]); L(e.outputs[0],x.inputs[2]); L(x.outputs[0],o.inputs[0])
    bpy.ops.mesh.primitive_uv_sphere_add(segments=96,ring_count=48,radius=1.42,location=(0,0,-1.05)); d=bpy.context.object; bpy.ops.object.shade_smooth(); d.data.materials.clear(); d.data.materials.append(m); d.scale=(1,1,1.32)
    fl=mat("fl",(.05,.09,.085),.5); mesh("fl",[(-9,-9,-1.05),(9,-9,-1.05),(9,9,-1.05),(-9,9,-1.05)],[(0,1,2,3)],fl); light((-2.5,-4,3),260,(.95,1,.95),1.2); light((2.5,1,1.5),300,(.2,1,.75),1.5); light((-2.5,1.5,1),200,(.2,1,.8),1.5); cam((0,-7.4,.15),(0,0,-.12),76)
S.render.filepath=O+"r_"+n+".png"; bpy.ops.render.render(write_still=True); print("ok",n)
