"""Gather everything into five game meshes on shared atlases, drop what nobody can see, bake soft occlusion to vertices. -> hero.blend"""
import sys; sys.path.insert(0,r"C:\BattleOfGods\Art\scripts")
from hero_kit import *
import bmesh
bpy.ops.wm.open_mainfile(filepath=H+"dressed.blend"); D=bpy.data.objects; sc=bpy.context.scene; bpy.data.objects.remove(D["hi"]); [bpy.data.objects.remove(o) for o in list(D) if "tile" in o.keys()]
with bpy.data.libraries.load(H+"gear1.blend") as (a_,b_): b_.objects=[n for n in a_.objects if n not in("lo","hi","hair","eye_L","eye_R")]
for o in b_.objects: 
    if o is not None and "tile" in o.keys(): sc.collection.objects.link(o)
bpy.context.view_layer.update()
pcs=[o for o in D if "tile" in o.keys()]; RG=json.load(open(H+"rect_Gear.json")); RC=json.load(open(H+"rect_Cloth.json"))
for o in pcs:
    g=o["mat"]=="Gear"; r=(RG if g else RC)[o["tile"]]; m=o.data; n=len(m.loops); u=np.empty(n*2,'f'); m.uv_layers[0].data.foreach_get("uv",u); u=u.reshape(-1,2).clip(0,1); e=.0004; m.uv_layers[0].data.foreach_set("uv",(np.array(r[:2])+e+u*(np.array(r[2:])-2*e)).astype('f').ravel())
def tree(os):
    V=[];F=[];b=0
    for o in os: v=getv(o); V.append(v); F+=[[b+i for i in p.vertices] for p in o.data.polygons]; b+=len(v)
    return BVHTree.FromPolygons(np.concatenate(V).tolist(),F)
# the beads where the fade begins: short side strands go, painted stubble takes over
hr=D["hair"].data; hb=bmesh.new(); hb.from_mesh(hr); seen=set(); kill=[]; cl=hb.verts.layers.float_color["Col"]
for v0 in hb.verts:
    if v0.index in seen: continue
    st=[v0]; isl=[]; seen.add(v0.index)
    while st:
        v=st.pop(); isl.append(v)
        for e in v.link_edges:
            w_=e.other_vert(v)
            if w_.index not in seen: seen.add(w_.index); st.append(w_)
    if v0[cl][2]<.5:
        c=np.array([v.co for v in isl]); 
        pass   # the new cut is tapered already, nothing to trim
print("short strands cut",len(kill)); bmesh.ops.delete(hb,geom=kill,context='VERTS'); hb.to_mesh(hr); hb.free()
hard=[o for o in pcs if o.name.split("_")[0] in("cuirass","belt","boot","foot","gauntlet","bracer")]; T=tree(hard); lo=D["lo"]; m=lo.data; P=getv(lo); N=np.empty(len(P)*3,'f'); m.vertices.foreach_get("normal",N); N=N.reshape(-1,3).astype('f8'); d=np.load(H+"w_lo.npz"); W=d["W"]; nm=list(d["names"]); foot=W[:,[i for i,k in enumerate(nm) if "foot" in k or "ball" in k]].sum(1); hand=W[:,[i for i,k in enumerate(nm) if "hand" in k or "metacarpal" in k or "_0" in k and "spine" not in k and "neck" not in k]].sum(1)
hid=np.zeros(len(P),bool)
for i in range(len(P)):
    if hand[i]>.35: continue
    if P[i,2]<.13 and foot[i]>.1: hid[i]=True; continue
    a=T.ray_cast(Vector(P[i]+N[i]*2e-4),Vector(N[i]),.05); b=T.ray_cast(Vector(P[i]-N[i]*2e-4),Vector(-N[i]),.006 if P[i,2]<1.0 or P[i,2]>1.44 else .022); hid[i]=a[0] is not None or b[0] is not None
E=np.array([e.vertices[:] for e in m.edges])
for _ in range(2): n=hid.copy(); bad=~hid[E]; n[E[bad[:,1],0]]=False; n[E[bad[:,0],1]]=False; hid=n
b=bmesh.new(); b.from_mesh(m); b.verts.ensure_lookup_table(); lay=b.verts.layers.int.new("src")
for v in b.verts: v[lay]=v.index
fs=[f for f in b.faces if all(hid[v.index] for v in f.verts)]; print("hidden faces",len(fs),"of",len(b.faces)); bmesh.ops.delete(b,geom=fs,context='FACES'); b.to_mesh(m); b.free()
# soft occlusion per vertex against the whole outfit
def rays(n):
    i=np.arange(n)+.5; ph=np.arccos(1-i/n*.92); th=pi2*i*.618034; return np.stack([np.sin(ph)*np.cos(th),np.sin(ph)*np.sin(th),np.cos(ph)],1)
pi2=2*math.pi; RY=rays(14); skip={"hair"}; shown=[o for o in D if o.type=="MESH"]; TA=tree([o for o in shown if o.name not in("hair",)])
for o in shown:
    m=o.data; P=getv(o); n=len(P); N=np.empty(n*3,'f'); m.vertices.foreach_get("normal",N); N=N.reshape(-1,3).astype('f8'); step=1 if n<30000 else 2; ao=np.ones(n)
    far=.16; ix=np.arange(0,n,1)
    if o.name!="hair":
        for i in ix:
            z=N[i]; x=np.cross(z,(0,0,1.) if abs(z[2])<.9 else (1.,0,0)); x/=np.linalg.norm(x)+1e-9; y=np.cross(z,x); s=0; p=Vector(P[i]+z*.0015)
            for r in RY:
                h=TA.ray_cast(p,Vector(x*r[0]+y*r[1]+z*r[2]),far)
                if h[0] is not None: s+=1-(h[3]/far)**.7
            ao[i]=1-s/len(RY)
        Ed=np.array([e.vertices[:] for e in m.edges]); dg=np.maximum(np.bincount(Ed.ravel(),minlength=n),1)
        for _ in range(3): q=np.zeros(n); np.add.at(q,Ed[:,0],ao[Ed[:,1]]); np.add.at(q,Ed[:,1],ao[Ed[:,0]]); ao=.5*ao+.5*q/dg
        c=m.color_attributes.new("Col",'FLOAT_COLOR','POINT'); q=np.stack([ao,np.zeros(n),np.zeros(n),np.ones(n)],1); c.data.foreach_set("color",q.astype('f').ravel())
def mat(n,tex):
    x=bpy.data.materials.new("MI_Hero"+n); x.use_nodes=True; t=x.node_tree; t.nodes.clear(); o=t.nodes.new("ShaderNodeOutputMaterial"); s=t.nodes.new("ShaderNodeBsdfDiffuse"); e=t.nodes.new("ShaderNodeAddShader"); em=t.nodes.new("ShaderNodeEmission"); t.links.new(s.outputs[0],e.inputs[0]); t.links.new(em.outputs[0],e.inputs[1]); t.links.new(e.outputs[0],o.inputs[0]); em.inputs[1].default_value=0
    if tex:
        P_=r"C:\BattleOfGods\Art\textures\T_Hero_"+tex; i=t.nodes.new("ShaderNodeTexImage"); i.image=bpy.data.images.load(P_+"_D.png"); t.nodes.active=i; vc=t.nodes.new("ShaderNodeVertexColor"); vc.layer_name="Col"; sp=t.nodes.new("ShaderNodeSeparateColor"); t.links.new(vc.outputs[0],sp.inputs[0]); mr=t.nodes.new("ShaderNodeMapRange"); mr.inputs[3].default_value=.35; t.links.new(sp.outputs[0],mr.inputs[0]); mx=t.nodes.new("ShaderNodeMix"); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1; t.links.new(i.outputs[0],mx.inputs[6]); t.links.new(mr.outputs[0],mx.inputs[7]); t.links.new(mx.outputs[2],s.inputs[0])
        ni=t.nodes.new("ShaderNodeTexImage"); ni.image=bpy.data.images.load(P_+"_N.png"); ni.image.colorspace_settings.name='Non-Color'; q=t.nodes.new("ShaderNodeSeparateColor"); t.links.new(ni.outputs[0],q.inputs[0]); f=t.nodes.new("ShaderNodeInvert"); t.links.new(q.outputs[1],f.inputs[1]); cb=t.nodes.new("ShaderNodeCombineColor"); t.links.new(q.outputs[0],cb.inputs[0]); t.links.new(f.outputs[0],cb.inputs[1]); t.links.new(q.outputs[2],cb.inputs[2]); nn=t.nodes.new("ShaderNodeNormalMap"); t.links.new(cb.outputs[0],nn.inputs[1]); t.links.new(nn.outputs[0],s.inputs[1])
        mi=t.nodes.new("ShaderNodeTexImage"); mi.image=bpy.data.images.load(P_+"_M.png"); mi.image.colorspace_settings.name='Non-Color'; q=t.nodes.new("ShaderNodeSeparateColor"); t.links.new(mi.outputs[0],q.inputs[0]); em.inputs[0].default_value=(1,.62,.16,1); t.links.new(q.outputs[2],em.inputs[1])
    else:
        vc=t.nodes.new("ShaderNodeVertexColor"); vc.layer_name="Col"; q=t.nodes.new("ShaderNodeSeparateColor"); t.links.new(vc.outputs[0],q.inputs[0]); r=t.nodes.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].color=(.010,.0055,.0045,1); r.color_ramp.elements[1].color=(.135,.062,.030,1); a=t.nodes.new("ShaderNodeMath"); a.operation='MULTIPLY_ADD'; a.inputs[1].default_value=.55; t.links.new(q.outputs[1],a.inputs[0]); b_=t.nodes.new("ShaderNodeMath"); b_.operation='MULTIPLY'; b_.inputs[1].default_value=.45; t.links.new(q.outputs[0],b_.inputs[0]); t.links.new(b_.outputs[0],a.inputs[2]); t.links.new(a.outputs[0],r.inputs[0]); t.links.new(r.outputs[0],s.inputs[0])
    return x
MT={k:mat(k,k) for k in("Skin","Gear","Cloth","Shield")}; MT["Hair"]=mat("Hair",None)
for o in shown: k="Hair" if o.name=="hair" else "Skin" if o.name in("lo","eye_L","eye_R") else "Gear" if o["mat"]=="Gear" else "Cloth"; o.data.materials.clear(); o.data.materials.append(MT[k]); o["part"]=k
bpy.ops.wm.save_as_mainfile(filepath=H+"hero.blend"); print("tris",{k:sum(len(p.vertices)-2 for o in shown if o["part"]==k for p in o.data.polygons) for k in MT})
