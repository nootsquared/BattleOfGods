"""Body gets trousers and undershirt thickness, one 4k layout, hidden parts removed; bakes position / normal / occlusion maps for the painter. -> dressed.blend, bake_*.npy"""
import sys,time; sys.path.insert(0,r"C:\BattleOfGods\Art\scripts")
from hero_kit import *
from mathutils import noise
bpy.ops.wm.open_mainfile(filepath=H+"gear1.blend"); D=bpy.data.objects; sc=bpy.context.scene
def uvget(m): u=np.empty(len(m.loops)*2,'f'); m.uv_layers[0].data.foreach_get("uv",u); return u.reshape(-1,2).astype('f8')
def polys(m): L=np.empty(len(m.loops),'i'); m.loops.foreach_get("vertex_index",L); return L.reshape(-1,4)
# --- tile (u,v) -> x,y,size in quarters of an eighth (512 px units), y from the bottom
R={(0,0):(0,4,4),(0,2):(4,4,4),(2,0):(0,2,2),(2,2):(2,2,2),(3,0):(4,2,2),(3,2):(6,2,2)}
small=[(0,1),(0,3),(1,1),(1,3),(2,1),(2,3),(5,0),(5,2),(6,0),(6,2),(7,0),(7,2),(8,0),(8,2),(1,0)]
for i,k in enumerate(small): R[k]=(i%8,i//8,1)
R[(1,2)]=R[(1,0)]; R[(4,0)]=R[(4,2)]=(7,0,1)
for n in("lo","hi"):
    o=D[n]; m=o.data; F=polys(m); u=uvget(m); c=u.reshape(-1,4,2).mean(1); t=np.floor(c).astype(int); q=np.array([R[tuple(k)] for k in t],float); loc=(u.reshape(-1,4,2)-t[:,None])*q[:,None,2:]+q[:,None,:2]; m.uv_layers[0].data.foreach_set("uv",(loc/8).astype('f').ravel())
    P=getv(o); m.update(); N=np.empty(len(P)*3,'f'); m.vertices.foreach_get("normal",N); N=N.reshape(-1,3)
    d=np.load(H+f"w_{n}.npz"); W=d["W"].astype('f8'); nm=list(d["names"]); 
    arm=W[:,[i for i,k in enumerate(nm) if any(q in k for q in("upperarm","lowerarm","hand","metacarpal","_0")) and "spine" not in k and "neck" not in k]].sum(1); foot=W[:,[i for i,k in enumerate(nm) if "foot" in k or "ball" in k]].sum(1)
    z=P[:,2]; leg=(1-ss(.98,1.02,z))*(arm<.3); s=np.where(P[:,0]>0,1,-1); body=(arm<.45)*ss(.98,1.02,z)*(1-ss(1.40,1.44,z+np.abs(P[:,0])*.12))
    ls=np.clip(P[:,2],.05,1.); ang=np.arctan2(P[:,1]+.01,np.abs(P[:,0])-.11)
    fold=lambda f,a,p:np.sin(z*f+a*np.sin(ang*2+p)+1.7*np.sin(z*f*.31+p+s))
    kneeb=np.exp(-((z-.50)/.075)**2)*(P[:,1]>0); groin=np.exp(-((z-.86)/.07)**2)
    wr=.0016*np.maximum(0,fold(62,2.2,.4))**1.5*(.35+1.2*kneeb+.8*groin)+.0010*np.maximum(0,fold(128,1.3,2.))*(.2+kneeb)
    P2=P+N*(leg*(.0042+wr)*(1-foot)+body*.0022)[:,None]; m.vertices.foreach_set("co",P2.astype('f').ravel()); m.update()
# --- eyes: front halves only, planar layout
for n in("eye_L","eye_R"):
    o=D[n]; m=o.data; P=getv(o); c=(P.min(0)+P.max(0))/2; r=np.ptp(P[:,0])/2; o["c"]=c.tolist(); o["r"]=float(r); L=np.empty(len(m.loops),'i'); m.loops.foreach_get("vertex_index",L); q=np.stack([(P[L,0]-c[0])/r,(P[L,2]-c[2])/r],1); tx,ty,_=(7,1,1); m.uv_layers[0].data.foreach_set("uv",((np.array([tx,ty])+.5+q*.47)/8).astype('f').ravel()); print(n,c,r,"front y",P[:,1].min())
    import bmesh; b=bmesh.new(); b.from_mesh(m); bmesh.ops.delete(b,geom=[f for f in b.faces if f.calc_center_median().y>c[1]+.004],context='FACES'); b.to_mesh(m); b.free()
# --- bake
sc.render.engine='CYCLES'; pr=bpy.context.preferences.addons['cycles'].preferences
try: pr.compute_device_type='OPTIX'; pr.get_devices(); [setattr(d,'use',d.type=='OPTIX') for d in pr.devices]; sc.cycles.device='GPU'
except Exception as e: print("cpu",e)
sc.render.bake.margin=6; sc.render.bake.margin_type='EXTEND'; hi,lo=D["hi"],D["lo"]
for o in D: o.hide_render=o.name not in("hi","lo","hair")
def mat(o,kind,img):
    m=bpy.data.materials.new("bk"+kind); m.use_nodes=True; T=m.node_tree; T.nodes.clear(); out=T.nodes.new("ShaderNodeOutputMaterial"); em=T.nodes.new("ShaderNodeEmission"); T.links.new(em.outputs[0],out.inputs[0]); g=T.nodes.new("ShaderNodeNewGeometry")
    if kind=="pos": T.links.new(g.outputs["Position"],em.inputs[0])
    if kind=="nrm": T.links.new(g.outputs["Normal"],em.inputs[0])
    if kind=="ao": a=T.nodes.new("ShaderNodeAmbientOcclusion"); a.samples=24; a.inputs["Distance"].default_value=.035; T.links.new(a.outputs["AO"],em.inputs[0])
    if kind=="pt": T.links.new(g.outputs["Pointiness"],em.inputs[0])
    t=T.nodes.new("ShaderNodeTexImage"); t.image=img; T.nodes.active=t; o.data.materials.clear(); o.data.materials.append(m)
def img(n): i=bpy.data.images.new(n,4096,4096,alpha=True,float_buffer=True); i.colorspace_settings.name='Non-Color'; i.generated_color=(0,0,0,0); return i
def bake(o,kind,spp,**k):
    t=time.time(); i=img(kind); mat(o,kind,i); [x.select_set(x==o) for x in D]; bpy.context.view_layer.objects.active=o; sc.cycles.samples=spp; bpy.ops.object.bake(type='EMIT',use_clear=True,**k); a=np.empty(4096*4096*4,'f'); i.pixels.foreach_get(a); a=a.reshape(4096,4096,4)[::-1]; np.save(H+f"bake_{kind}.npy",a[...,:3] if kind in("pos","nrm") else a[...,0]); print(kind,round(time.time()-t,1)); bpy.data.images.remove(i)
lo.hide_render=True
import os
for k,s in(("pos",1),("nrm",1),("ao",16),("pt",4)):
    if k!="ao" or "AO" in os.environ or not os.path.exists(H+"bake_ao.npy"): bake(hi,k,s)   # occlusion is slow: set AO=1 only when the body shape changes
# tangent-space detail of the fine sculpt on the game mesh
lo.hide_render=False; D["hair"].hide_render=True; i=img("tn"); mat(lo,"x",i); [x.select_set(x in(hi,lo)) for x in D]; bpy.context.view_layer.objects.active=lo; sc.cycles.samples=4
bpy.ops.object.bake(type='NORMAL',use_selected_to_active=True,cage_extrusion=.004,max_ray_distance=.012,normal_space='TANGENT',normal_g='NEG_Y',use_clear=True); a=np.empty(4096*4096*4,'f'); i.pixels.foreach_get(a); np.save(H+"bake_tn.npy",a.reshape(4096,4096,4)[::-1][...,:3].astype('f2')); bpy.data.images.remove(i)
for o in D: o.hide_render=False
sk=bpy.data.materials.get("Skin") or bpy.data.materials.new("Skin")
for o in(hi,lo): o.data.materials.clear(); o.data.materials.append(sk)
bpy.ops.wm.save_as_mainfile(filepath=H+"dressed.blend"); print("dressed")
