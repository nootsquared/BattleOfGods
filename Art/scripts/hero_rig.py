"""Bones, skin weights, blink shape, shield on the forearm -> SK_Hero.fbx (centimetres)"""
import sys; sys.path.insert(0,r"C:\BattleOfGods\Art\scripts")
from hero_kit import *
from mathutils.kdtree import KDTree
from mathutils import Quaternion
bpy.ops.wm.open_mainfile(filepath=H+"hero.blend"); D=bpy.data.objects; sc=bpy.context.scene; BJ=json.load(open(H+"manny_bones.json"))
with bpy.data.libraries.load(H+"shield.blend") as (a_,b_): b_.objects=[n for n in a_.objects if "hield" in n]
SH=[o for o in b_.objects if o]; [sc.collection.objects.link(o) for o in SH]
# --- extra bones: name -> (parent, 3x3, head in metres)
EX={}; I3=np.eye(3)
def handframe(nm): h=MJ["hand_"+nm]; x=nz(MJ["middle_01_"+nm]-h); y=MJ["pinky_01_"+nm]-MJ["index_01_"+nm]; y=nz(y-x*np.dot(x,y)); return h,x,y,np.cross(x,y)*(1 if nm=="l" else -1)
e,h=MJ["lowerarm_l"],MJ["hand_l"]; fa=nz(h-e); _,_,_,z=handframe("l"); n=nz(z-fa*(z@fa)); u=np.cross(fa,n); org=(e+h)/2+fa*.055+n*.045; RS=np.stack([-fa,-n,u],1); print("shield frame det",np.linalg.det(RS)); EX["shield"]=("lowerarm_l",RS,org)
for s,k in(("l","eye_L"),("r","eye_R")): EX["eye_"+s]=("head",I3,np.array(D[k]["c"]))
rc=json.load(open(H+"rect_Cloth.json"))["cape"]; cp=D["cape"]; m=cp.data; P=getv(cp); L=np.empty(len(m.loops),'i'); m.loops.foreach_get("vertex_index",L); q=np.empty(len(L)*2,'f'); m.uv_layers[0].data.foreach_get("uv",q); q=q.reshape(-1,2); cu=np.zeros((len(P),2)); cu[L]=(q-np.array(rc[:2]))/np.array(rc[2:]); cu[:,1]=1-cu[:,1]; NC,NR=6,6
KJ=np.linspace(0,1,NR+1); CJ=np.zeros((NC,NR+1,3))
for i in range(NC):
    for j in range(NR+1): d=(cu[:,0]-i/(NC-1))**2*4+(cu[:,1]-KJ[j])**2; w=np.exp(-d/.0025); CJ[i,j]=(P*w[:,None]).sum(0)/w.sum()
for i in range(NC):
    for j in range(NR): EX[f"cape_{i}_{j}"]=(f"cape_{i}_{j-1}" if j else "spine_05",I3,CJ[i,j])
sp=getv(D["skirt"]); NS=12; SJ=np.zeros((NS,3,3))
for k in range(NS):
    a=k*2*math.pi/NS; dv=np.array([math.sin(a),-math.cos(a),0])
    for j,zz in enumerate((.985,.865,.748)): b=sp[(np.abs(sp[:,2]-zz)<.02)&((sp@dv)>np.linalg.norm(sp[:,:2],axis=1)*.93)]; r=(b@dv).mean() if len(b) else .17; SJ[k,j]=dv*r+np.array([0,0,zz])
    EX[f"skirt_{k}_0"]=("pelvis",I3,SJ[k,0]); EX[f"skirt_{k}_1"]=(f"skirt_{k}_0",I3,SJ[k,1])
json.dump(dict(cape_end=(CJ[:,-1]*100).tolist(),skirt_end=(SJ[:,2]*100).tolist()),open(H+"chains.json","w"))
# --- armature
A_=bpy.data.armatures.new("Armature"); AO=bpy.data.objects.new("Armature",A_); sc.collection.objects.link(AO); bpy.context.view_layer.objects.active=AO; bpy.ops.object.mode_set(mode='EDIT'); EB=A_.edit_bones
def mk(n,par,R,h): b=EB.new(n); b.head=(0,0,0); b.tail=(0,4,0); M=Matrix(R.tolist()).to_4x4(); M.translation=Vector(h*100); b.matrix=M; b.parent=EB[par] if par else None
mk("root",None,I3,np.zeros(3))
for k,v in BJ.items(): M=np.array(v["m"]); R=M[:3,:3]; mk(k,v["p"] or "root",R/np.linalg.norm(R,axis=0),M[:3,3])
for k,(p,R,h) in EX.items(): mk(k,p,R,h)
bpy.ops.object.mode_set(mode='OBJECT'); print("bones",len(A_.bones))
BN=["root"]+list(BJ)+list(EX); BI={b:i for i,b in enumerate(BN)}; nb=len(BN)
# --- body weights with twist bones
d=np.load(H+"w_lo.npz"); W0=d["W"].astype('f8'); nm=[str(x) for x in d["names"]]; F0=bpy.data.libraries
with bpy.data.libraries.load(H+"dressed.blend") as (a_,b_): b_.objects=["lo"]
full=b_.objects[0]; PB=getv(full); WB=np.zeros((len(PB),nb)); 
for i,k in enumerate(nm): WB[:,BI[k]]=W0[:,i]
def seg(P,a,b): d=MJ[b]-MJ[a]; return ((P-MJ[a])@d)/(d@d)
def twist(W,P):
    W=W.copy()
    for s in "lr":
        for main,end,kind in(("upperarm","lowerarm",0),("thigh","calf",0),("lowerarm","hand",1),("calf","foot",1)):
            w=W[:,BI[f"{main}_{s}"]].copy(); t=np.clip(seg(P,f"{main}_{s}",f"{end}_{s}"),0,1)*3; m0,t1,t2=(BI[f"{main}_{s}"],BI[f"{main}_twist_01_{s}"],BI[f"{main}_twist_02_{s}"])
            if kind==0: a=1-np.clip(t-1,0,1); c=np.clip(t-2,0,1); W[:,t1]+=w*a; W[:,m0]=w*c; W[:,t2]+=w*(1-a-c)
            else: a=1-np.clip(t,0,1); c=np.clip(t-1,0,1); W[:,m0]=w*a; W[:,t1]+=w*c; W[:,t2]+=w*(1-a-c)
    return W
WT=twist(WB,PB)
# the skull and jaw are one solid thing: nothing above the jaw line may follow the neck
zj=np.interp(PB[:,1],[-.15,-.10,-.05,.01,.09],[1.566,1.566,1.572,1.578,1.584]); hd=ss(zj-.024,zj+.002,PB[:,2])*(np.hypot(PB[:,0],PB[:,1]+.03)<.16); WT=WT*(1-hd[:,None]); WT[:,BI["head"]]+=hd; print("solid head verts",(hd>.99).sum())
KD=KDTree(len(PB)); [KD.insert(p,i) for i,p in enumerate(PB)]; KD.balance()
def near(P,W,k=4):
    o=np.zeros((len(P),nb))
    for i,p in enumerate(P):
        t=0
        for _,ix,ds in KD.find_n(p,k): w=1/(ds+.002)**2; o[i]+=W[ix]*w; t+=w
        o[i]/=t
    return o
def edges(m): return np.array([e.vertices[:] for e in m.edges])
def getm(m): a=np.empty(len(m.vertices)*3); m.vertices.foreach_get('co',a); return a.reshape(-1,3)
def smooth(m,W,it):
    E=edges(m); dg=np.maximum(np.bincount(E.ravel(),minlength=len(W)),1)[:,None]
    for _ in range(it): q=np.zeros_like(W); np.add.at(q,E[:,0],W[E[:,1]]); np.add.at(q,E[:,1],W[E[:,0]]); W=.4*W+.6*q/dg
    k=np.unique(np.round(getm(m)*2e4).astype(np.int64),axis=0,return_inverse=True)[1].ravel(); s=np.zeros((k.max()+1,W.shape[1])); np.add.at(s,k,W); return (s/np.bincount(k)[:,None])[k]      # points that sit on each other move as one, so a closed seam never opens
def only(W,names): M=np.zeros(nb); M[[BI[x] for x in names]]=1; W=W*M; s=W.sum(1,keepdims=True); W[s[:,0]<1e-4]=0; W[s[:,0]<1e-4,BI[names[0]]]=1; return W/W.sum(1,keepdims=True)
def weigh(o):
    P=getv(o); n=len(P); m=o.data; W=np.zeros((n,nb)); nme=o.name
    if nme=="lo":
        a=m.attributes["src"]; ix=np.empty(n,'i'); a.data.foreach_get("value",ix); return WT[ix]
    if nme.startswith("eye_"): W[:,BI["eye_"+nme[-1].lower()]]=1; return W
    if nme=="hair": W[:,BI["head"]]=1; return W
    if o in SH: W[:,BI["shield"]]=1; return W
    s=json.loads(o["w"])
    if s=="cape":
        c=np.clip(cu[:,0],0,1)*(NC-1); i=np.minimum(c.astype(int),NC-2); f=c-i; f=f*f*(3-2*f); r=np.clip(cu[:,1],0,1)*NR-.5; j=np.floor(r).astype(int); g=r-j; k=np.arange(n)
        for a,wa in((i,1-f),(i+1,f)):
            for b,wb in((j,1-g),(j+1,g)):
                for v in range(n): b_=b[v]; W[v,BI["spine_05"] if b_<0 else BI[f"cape_{a[v]}_{min(b_,NR-1)}"]]+=wa[v]*wb[v]
        return W
    if s=="skirt":
        if nme=="skirt": ang=np.arctan2(P[:,0],-P[:,1])
        else: 
            ang=np.arctan2(P[:,0],-P[:,1]); 
            if nme.startswith("pt_"): c=P.mean(0); ang[:]=math.atan2(c[0],-c[1])
        q=(ang/(2*math.pi)*NS)%NS; k=q.astype(int); f=q-k; top=ss(.99,.93,P[:,2]) if False else 1-ss(.925,.995,P[:,2]); lo=1-ss(.80,.905,P[:,2]); 
        if nme.startswith("tasset"): lo=lo*.0+(1-ss(.79,.92,P[:,2]).mean())
        W[:,BI["pelvis"]]=1-top
        for a,wa in((k,1-f),(k+1,f)):
            for v in range(n): W[v,BI[f"skirt_{a[v]%NS}_0"]]+=top[v]*wa[v]*(1-lo[v]); W[v,BI[f"skirt_{a[v]%NS}_1"]]+=top[v]*wa[v]*lo[v]
        return W
    if s in("leg","foot"):
        sd="l" if P[:,0].mean()>0 else "r"; W=only(near(P,WB),[f"foot_{sd}",f"ball_{sd}"]) if s=="foot" else only(near(P,WB),[f"calf_{sd}",f"thigh_{sd}",f"foot_{sd}"])
        if s=="foot": yb=MJ["ball_"+sd]; an=MJ["foot_"+sd]; f=nz((yb-an)*[1,1,0]); t=ss(-.030,.030,(P-yb)@f); W[:]=0; W[:,BI["foot_"+sd]]=1-t; W[:,BI["ball_"+sd]]=t; return W
        return smooth(m,W,4)
    if "allow" in s: return smooth(m,only(near(P,WB),s["allow"]),s.get("smooth",3))
    tw=s.get("twist")
    for k,v in s["fix"].items():
        if tw: W[:,BI[f"lowerarm_twist_01_{tw}"]]+=v*.6; W[:,BI[f"lowerarm_twist_02_{tw}"]]+=v*.4
        elif k.startswith("upperarm"): W[:,BI[k.replace("upperarm","upperarm_twist_01")]]+=v
        elif k.startswith("thigh"): W[:,BI[k]]+=v
        else: W[:,BI[k]]+=v
    return W/np.maximum(W.sum(1,keepdims=True),1e-6)
OB=[o for o in sc.collection.all_objects if o.type=="MESH"]; RG=json.load(open(H+"rect_Gear.json"))["boot"]; MS=bpy.data.materials.new("MI_HeroShield") if "MI_HeroShield" not in bpy.data.materials else bpy.data.materials["MI_HeroShield"]
ALL=[]
for o in OB:
    W=weigh(o); m=o.data
    if o in SH:
        if o["mat"]=="ShieldBack": k=len(m.loops); q=np.empty(k*2,'f'); m.uv_layers[0].data.foreach_get("uv",q); q=q.reshape(-1,2).clip(.02,.98); m.uv_layers[0].data.foreach_set("uv",(np.array(RG[:2])+q*np.array([RG[2],RG[3]*.85])).astype('f').ravel()); mt=bpy.data.materials["MI_HeroGear"]
        else: mt=MS
        m.materials.clear(); m.materials.append(mt); P=getv(o)@RS.T+org; m.vertices.foreach_set("co",P.astype('f').ravel()); c=m.color_attributes.new("Col",'FLOAT_COLOR','POINT'); c.data.foreach_set("color",np.tile([1,0,0,1],len(P)).astype('f')) 
    for a in list(m.attributes):
        if a.name=="src": m.attributes.remove(a)
    o.vertex_groups.clear(); k=np.argsort(-W,1)[:,:6]; w=np.take_along_axis(W,k,1); w[w<.004]=0; w/=w.sum(1,keepdims=True)
    G={}
    for i in range(len(w)):
        for a,b in zip(k[i],w[i]):
            if b>0: G.setdefault(int(a),[]).append((i,float(b)))
    for bi in range(nb):
        g=o.vertex_groups.new(name=BN[bi])
        for i,b in G.get(bi,()): g.add((i,),b,'REPLACE')
# --- blink
c0=[(np.array(D[k]["c"]),D[k]["r"],k) for k in("eye_L","eye_R")]; BL={}
Tb=BVHTree.FromPolygons(PB.tolist(),[p.vertices[:] for p in full.data.polygons])
for c,r,k in c0:
    eb=BVHTree.FromPolygons([v.co for v in D[k].data.vertices],[p.vertices[:] for p in D[k].data.polygons]); xs=np.linspace(-.0135,.0135,28); U_=[];L_=[];X_=[]
    for dx in xs:
        op=[]
        for z in np.arange(c[2]-.012,c[2]+.013,.0003):
            a=Tb.ray_cast(Vector((c[0]+dx,-.3,z)),Vector((0,1,0))); b=eb.ray_cast(Vector((c[0]+dx,-.3,z)),Vector((0,1,0))); 
            if b[0] is not None and (a[0] is None or b[0].y<a[0].y): op.append(z)
        if len(op)>2: rr=math.sqrt(max(1e-9,r*r-dx*dx)); X_.append(dx); U_.append(math.asin(min(.99,(max(op)-c[2])/rr))); L_.append(math.asin(max(-.99,(min(op)-c[2])/rr)))
    BL[k]=(c,r,np.array(X_),np.array(U_),np.array(L_)); print("lid",k,len(X_),round(max(U_),2),round(min(L_),2))
def blink(P):
    Q=P.copy()
    for c,r,X_,U_,L_ in BL.values():
        dx=P[:,0]-c[0]; ok=(np.abs(dx)<.021)&(P[:,1]<c[1]+.004)&(np.abs(P[:,2]-c[2])<.022); fu=np.interp(dx,X_,U_); fl=np.interp(dx,X_,L_); side=1-ss(.0135,.0205,np.abs(dx)); y=-(P[:,1]-c[1]); z=P[:,2]-c[2]; R_=np.hypot(y,z); ph=np.arctan2(z,y); up=ok&(ph>(fu+fl)/2+.05); f=(1-ss(.05,.80,ph-fu))*side; dl=-(fu-fl+.02)*f; p2=ph+dl; m=up; R2=np.maximum(R_,np.sqrt(np.maximum(r*r-dx*dx,0))+.0007); Q[m,1]=c[1]-np.cos(p2[m])*R2[m]; Q[m,2]=c[2]+np.sin(p2[m])*R2[m]
    return Q
import sys; sys.path.insert(0,'C:/BattleOfGods/Art/scripts'); import hero_jaw
def tough(P):   # brows down and drawn in, mouth set
    Q=P.copy(); x,y,z=P.T; sx=np.sign(x); ax=np.abs(x); fr=ss(-.115,-.135,y); g=lambda v,c,w:np.exp(-((v-c)/w)**2)
    b=fr*ss(1.689,1.698,z)*(1-ss(1.712,1.732,z)); inn=np.exp(-(ax/.026)**2); Q[:,2]-=b*(.0040*inn+.0012*g(ax,.040,.018)); Q[:,0]-=sx*b*.0014*g(ax,.016,.010); Q[:,1]-=b*.0012*inn
    m=fr*ss(.034,.022,ax); Q[:,2]+=m*.0013*ss(1.590,1.6035,z)*(z<1.6080); Q[:,2]-=m*.0006*(z>=1.6080)*(1-ss(1.612,1.622,z)); Q[:,2]-=fr*.0011*g(ax,.027,.007)*g(z,1.608,.007)
    nk=ss(1.455,1.500,z)*ss(1.625,1.570,z)*(np.hypot(x,y+.0)<.12)*ss(-.075,-.030,y); Q[:,0]+=(x)*(.115*ss(1.535,1.500,z)+.02)*nk; Q[:,1]+=(y-.012)*.09*nk   # a fighter's neck
    bk=ss(.045,.085,y)*ss(1.10,1.20,z)*ss(1.475,1.435,z)*ss(.235,.195,ax); Q[:,1]-=.024*bk   # his undershirt sits well inside the cape
    # a hard jaw: full along the bone, cut in sharply beneath it, square at the corner and the chin, lean in the cheek above
    s=z-hero_jaw.edge(y); fw=ss(-.040,-.060,y)*ss(.010,.024,ax)*ss(1.500,1.530,z); rim=np.exp(-((s-.004)/.0085)**2)*fw; cor=np.exp(-((y+.076)/.020)**2-((z-1.592)/.017)**2)*(ax>.03)
    und=ss(.0005,-.0095,s)*ss(-.075,-.030,s)*ss(-.034,-.058,y)*ss(1.505,1.535,z); Q[:,0]+=sx*(.0014*rim); Q[:,0]-=sx*und*np.minimum(ax*.20,.0095)
    low=ss(.0005,-.010,s)*ss(-.095,-.112,y)*ss(1.535,1.550,z)*ss(.050,.030,ax); Q[:,2]+=low*.0055; Q[:,1]+=low*.0030
    ho=np.exp(-((z-1.613)/.013)**2-((y+.108)/.022)**2)*(ax>.03); Q[:,0]-=sx*.0036*ho; cb=np.exp(-((z-1.648)/.010)**2-((y+.122)/.022)**2)*(ax>.03); Q[:,0]+=sx*.0016*cb
    ch=ss(-.135,-.150,y)*np.exp(-((z-1.572)/.013)**2); Q[:,1]-=ch*(.0034*ss(.034,.014,ax)+.0012*g(ax,.017,.007)); Q[:,2]-=ss(-.130,-.150,y)*ss(1.585,1.562,z)*ss(1.545,1.556,z)*ss(.040,.022,ax)*.0024
    # seen from the front the jaw runs in from its corners to a narrower chin; without this the bottom of the face is a box
    tp=ss(1.628,1.574,z)*ss(1.490,1.530,z)*ss(-.040,-.128,y); Q[:,0]*=(1-.25*tp)*(1-.115*ss(1.650,1.588,z)*ss(1.500,1.545,z)*ss(-.018,-.062,y))
    return Q
for o in OB:   # the back corners of the shoulder plates and the collar of the cuirass stay under the cape
    if o.name.split("_")[0] in("pauldron","cuirass","lame"):
        P=getv(o); w=ss(.02,.05,P[:,1])*ss(1.22,1.28,P[:,2])*ss(1.43,1.40,P[:,2])*ss(.215,.185,np.abs(P[:,0])); print("tuck",o.name,(w>.01).sum()); P[:,1]-=.024*w; o.data.vertices.foreach_set("co",P.astype('f').ravel())
for o in OB:
    if o.name in("lo","hair"):
        P=getv(o); Q=tough(P)
        if o.name=="hair": col=np.empty(len(P)*4,'f'); o.data.color_attributes["Col"].data.foreach_get("color",col); bc=col.reshape(-1,4)[:,2]; Q=np.where((bc>.2)[:,None],Q,P)
        o.data.vertices.foreach_set("co",Q.astype('f').ravel()); print("tough",o.name,(np.abs(Q-P).max(1)>1e-5).sum())
for o in OB:
    if o.name in("lo","hair"):
        P=getv(o); Q=blink(P)
        if o.name=="hair": col=np.empty(len(P)*4,'f'); o.data.color_attributes["Col"].data.foreach_get("color",col); keep=col.reshape(-1,4)[:,2]>.75*max(1e-6,col.reshape(-1,4)[:,2].max()); Q=np.where(keep[:,None],Q,P)
        o.shape_key_add(name="Basis"); k=o.shape_key_add(name="Blink"); k.data.foreach_set("co",Q.astype('f').ravel()); print("blink moves",o.name,(np.abs(Q-P).max(1)>1e-5).sum())
# --- one mesh, centimetres
[x.select_set(x in OB) for x in sc.collection.all_objects]; bpy.context.view_layer.objects.active=D["lo"]; bpy.ops.object.join(); S=D["lo"]; S.name="SK_Hero"; S.data.name="SK_Hero"
S.data.transform(Matrix.Scale(100,4),shape_keys=True); sc.unit_settings.scale_length=.01; S.parent=AO; md=S.modifiers.new("Armature","ARMATURE"); md.object=AO
print("materials",[x.name for x in S.data.materials],"verts",len(S.data.vertices))
bpy.ops.wm.save_as_mainfile(filepath=H+"rigged.blend"); [x.select_set(x in(S,AO)) for x in sc.collection.all_objects]
bpy.ops.export_scene.fbx(filepath=H+"SK_Hero.fbx",use_selection=True,object_types={'ARMATURE','MESH'},add_leaf_bones=False,bake_anim=False,mesh_smooth_type='FACE',use_tspace=False,colors_type='LINEAR',use_armature_deform_only=False,axis_forward='-Z',axis_up='Y'); print("exported")
