"""Hero step 1: fit the athletic base sculpt onto the game skeleton. Writes Art/hero/body.blend (lo = subdiv 1, hi = subdiv 3), weights included."""
import bpy, json, math, numpy as np
from mathutils import Vector, Matrix
H=r"C:\BattleOfGods\Art\hero"+"\\"
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
with bpy.data.libraries.load(r"C:\BattleOfGods\Art\blend\humans_src.blend") as (a,b): b.objects=['GEO-body_male_realistic','GEO-body_male_realistic.eye.L','GEO-body_male_realistic.eye.R']
o=b.objects[0]
for x in b.objects: sc.collection.objects.link(x)
bpy.context.view_layer.update(); off=o.matrix_world.translation.copy(); print('OFF',off)
for x in b.objects: mw=x.matrix_world.copy(); x.parent=None; x.matrix_world=Matrix.Translation(-off)@mw
o.name="hero"; bpy.context.view_layer.update()
M=json.load(open(H+"manny_bones.json")); MJ={k:np.array([r[3] for r in v['m'][:3]]) for k,v in M.items()}
dg=bpy.context.evaluated_depsgraph_get()
# finger joints read off the ortho photo of the hand, depth = middle of the flesh
Cm=np.array([[0.1119099110364914,-0.4532070457935333,0.8843526244163513,1.291978359222412],[0.9930967092514038,0.08248121291399002,-0.08340145647525787,-0.19441060721874237],[-0.03514435514807701,0.8875811100006104,0.4593088626861572,1.2416419982910156]])
def px(x,y):
    p=Cm[:,3]+Cm[:,0]*(x/1000-.5)*.26+Cm[:,1]*(.5-y/1000)*.26; d=-Cm[:,2]; hits=[]; s=p+d*.9
    s=p+d*.75
    for _ in range(4):
        ok,loc,n,i=o.ray_cast(Vector(s),Vector(d))
        if not ok: break
        hits.append(np.array(loc)); s=hits[-1]+d*1e-4
    return (hits[0]+hits[1])/2
F=dict(hand=(650,118),thumb_01=(520,185),thumb_02=(390,235),thumb_03=(300,308),thumb_t=(238,362),index_metacarpal=(560,190),index_01=(430,420),index_02=(352,535),index_03=(318,610),index_t=(298,665),
 middle_metacarpal=(600,185),middle_01=(505,440),middle_02=(445,590),middle_03=(415,680),middle_t=(395,765),ring_metacarpal=(640,190),ring_01=(590,450),ring_02=(565,600),ring_03=(535,690),ring_t=(512,765),
 pinky_metacarpal=(680,190),pinky_01=(665,460),pinky_02=(690,580),pinky_03=(697,650),pinky_t=(698,718))
J={k+"_l":px(*v) for k,v in F.items()}; print("wrist",J["hand_l"])
def zmap(z): return float(np.interp(z,[0,.935,.959,1.411,1.528,1.626],[0,.90,.92,1.325,1.435,1.52]))
for k in ("pelvis","spine_01","spine_02","spine_03","spine_04","spine_05","neck_01","neck_02","head"): J[k]=np.array([0,MJ[k][1]*.95+.018,zmap(MJ[k][2])])
J["head_t"]=np.array([0,-.02,1.70]); J["clavicle_l"]=np.array([.014,.018,1.372]); J["upperarm_l"]=np.array([.183,.022,1.347]); J["lowerarm_l"]=np.array([.296,.012,1.085]); J["thigh_l"]=np.array([.098,.002,.90]); J["calf_l"]=np.array([.150,-.012,.485]); J["foot_l"]=np.array([.186,.045,.085]); J["ball_l"]=np.array([.212,-.075,.018]); J["ball_t_l"]=np.array([.222,-.155,.015])
for k in list(J):
    if k.endswith("_l"): J[k[:-1]+"r"]=J[k]*np.array([-1,1,1])
CH={"pelvis":"spine_01","spine_01":"spine_02","spine_02":"spine_03","spine_03":"spine_04","spine_04":"spine_05","spine_05":"neck_01","neck_01":"neck_02","neck_02":"head","head":"head_t"}
for s in "lr":
    CH.update({f"clavicle_{s}":f"upperarm_{s}",f"upperarm_{s}":f"lowerarm_{s}",f"lowerarm_{s}":f"hand_{s}",f"hand_{s}":f"middle_01_{s}",f"thigh_{s}":f"calf_{s}",f"calf_{s}":f"foot_{s}",f"foot_{s}":f"ball_{s}",f"ball_{s}":f"ball_t_{s}"})
    for f in ("index","middle","ring","pinky"): CH.update({f"{f}_metacarpal_{s}":f"{f}_01_{s}",f"{f}_01_{s}":f"{f}_02_{s}",f"{f}_02_{s}":f"{f}_03_{s}",f"{f}_03_{s}":f"{f}_t_{s}"})
    CH.update({f"thumb_01_{s}":f"thumb_02_{s}",f"thumb_02_{s}":f"thumb_03_{s}",f"thumb_03_{s}":f"thumb_t_{s}"})
# --- weights from heat, on a plain fitted armature
arm=bpy.data.armatures.new("fit"); A=bpy.data.objects.new("fit",arm); sc.collection.objects.link(A); bpy.context.view_layer.objects.active=A; bpy.ops.object.mode_set(mode='EDIT')
par={k:M[k]['p'] for k in CH}; par["pelvis"]=None
for k,c in CH.items(): e=arm.edit_bones.new(k); e.head=J[k]; e.tail=J[c]
for k in CH: 
    if par[k]: arm.edit_bones[k].parent=arm.edit_bones[par[k]]
bpy.ops.object.mode_set(mode='OBJECT'); mr=o.modifiers[0]; mr.levels=0; mr.show_viewport=False
for x in bpy.data.objects: x.select_set(x in (o,A))
bpy.context.view_layer.objects.active=A; bpy.ops.object.parent_set(type='ARMATURE_AUTO'); [o.modifiers.remove(m) for m in list(o.modifiers) if m.type=='ARMATURE']; o.parent=None
nv=len(o.data.vertices); un=sum(1 for v in o.data.vertices if not v.groups); print("unweighted",un)
# --- bone transforms body -> game pose
def rot(a,b):
    a,b=a/np.linalg.norm(a),b/np.linalg.norm(b); v=np.cross(a,b); c=a@b; K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]); return np.eye(3)+K+K@K/(1+c)
G=1.07; T={}
def frame(d,u): x=d/np.linalg.norm(d); z=np.cross(x,u); z/=np.linalg.norm(z); return np.stack([x,np.cross(z,x),z],1)
for k,c in CH.items():
    d0=J[c]-J[k]; tgt=MJ.get(c); d1=(tgt-MJ[k]) if tgt is not None else None
    s=k[-1] if k[-2:] in("_l","_r") else ""
    if k=="head": R=np.eye(3); S=np.eye(3)*1.045
    elif d1 is None:                                            # finger and toe ends follow their parent bone
        R=T[par[k]][0]; S=np.eye(3)*G
    elif k.startswith("hand"):
        u0=J[f"index_01_{s}"]-J[f"pinky_01_{s}"]; u1=MJ[f"index_01_{s}"]-MJ[f"pinky_01_{s}"]; R=frame(d1,u1)@frame(d0,u0).T; S=np.eye(3)*G
    elif k.startswith("foot") or k.startswith("ball"): R=rot(d0*np.array([1,1,0]),d1*np.array([1,1,0])) if k.startswith("foot") else T[f"foot_{s}"][0]; S=np.eye(3)*G
    else:
        base=T[par[k]][0] if any(f in k for f in("thumb","index","middle","ring","pinky")) else np.eye(3); R=rot(base@d0,d1)@base; u=d0/np.linalg.norm(d0); L=np.linalg.norm(d1)/np.linalg.norm(d0); g=G if "calf" not in k and "thigh" not in k else 1.05; S=g*np.eye(3)+(L-g)*np.outer(u,u)
    T[k]=(R,S,J[k],MJ[k])
for k in ("foot_l","foot_r"): R,S,a,bb=T[k]; T[k]=(R,S,a,bb)
json.dump({k:[T[k][0].tolist(),T[k][1].tolist(),T[k][2].tolist(),T[k][3].tolist()] for k in T},open(H+"fit.json","w"))
names=[g.name for g in o.vertex_groups]
def deform(P,W):
    Q=np.zeros_like(P)
    for i,n in enumerate(names):
        if n not in T: continue
        R,S,a,bb=T[n]; w=W[:,i:i+1]; m=w[:,0]>0; Q[m]+=w[m]*(((P[m]-a)@S.T)@R.T+bb)
    return Q/np.maximum(W.sum(1,keepdims=True),1e-6)
def wm(ob):
    W=np.zeros((len(ob.data.vertices),len(names)),np.float32)
    for v in ob.data.vertices:
        for g in v.groups: W[v.index,g.group]=g.weight
    return W
bpy.context.view_layer.objects.active=o; [x.select_set(x==o) for x in bpy.data.objects]
def level(n,l):
    q=o.copy(); q.data=o.data.copy(); q.name=n; sc.collection.objects.link(q); mm=q.modifiers[0]; mm.show_viewport=True; mm.levels=l; mm.sculpt_levels=l; mm.render_levels=l; [x.select_set(x==q) for x in bpy.data.objects]; bpy.context.view_layer.objects.active=q
    bpy.context.view_layer.update(); e=q.evaluated_get(bpy.context.evaluated_depsgraph_get()); me=bpy.data.meshes.new_from_object(e,preserve_all_data_layers=True,depsgraph=bpy.context.evaluated_depsgraph_get()); q.modifiers.clear(); q.data=me; print(n,len(me.vertices)); return q
lo=level("lo",1); hi=level("hi",3)
W=wm(lo); P=np.array([v.co for v in lo.data.vertices]); W/=np.maximum(W.sum(1,keepdims=True),1e-6)
def smooth_w(ob,W,it):
    e=np.array([x.vertices[:] for x in ob.data.edges]); n=len(W); deg=np.bincount(e.ravel(),minlength=n)[:,None]
    for _ in range(it): A_=np.zeros_like(W); np.add.at(A_,e[:,0],W[e[:,1]]); np.add.at(A_,e[:,1],W[e[:,0]]); W=.5*W+.5*A_/deg
    return W
for q,it in ((lo,3),(hi,0)):
    W=wm(q); W/=np.maximum(W.sum(1,keepdims=True),1e-6); 
    if it: W=smooth_w(q,W,it)
    P=np.array([v.co for v in q.data.vertices]); Q=deform(P,W); fz=Q[:,2].min(); print(q.name,"box",Q.min(0),Q.max(0)); q.data.vertices.foreach_set("co",Q.astype('f').ravel()); q.data.update(); q.data.polygons.foreach_set("use_smooth",[True]*len(q.data.polygons))
    np.savez_compressed(H+f"w_{q.name}.npz",W=W.astype('f2'),names=np.array(names),P0=P.astype('f4'))
R,S,a,bb=T["head"]
for s in "LR":
    e=bpy.data.objects[f"GEO-body_male_realistic.eye.{s}"]; me=e.data; me.transform(e.matrix_world); e.matrix_world=Matrix.Identity(4); v=np.array([x.co for x in me.vertices]); v=(v-a)@S.T+bb; me.vertices.foreach_set("co",v.astype('f').ravel()); me.update(); e.name="eye_"+s; print(e.name,v.mean(0),np.ptp(v,0))
bpy.data.objects.remove(o); bpy.data.objects.remove(A)
bpy.ops.wm.save_as_mainfile(filepath=H+"body.blend"); print("saved")
