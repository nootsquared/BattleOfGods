"""walks every spot of the map with its eyes open and says where one can look past the stone. holes.py -- part parts [skip mesh ...]"""
import bpy,sys,math,numpy as np; from mathutils import Vector; from mathutils.bvhtree import BVHTree
a=sys.argv[sys.argv.index("--")+1:]; part,parts=int(a[0]),int(a[1]); skip=a[2:]; D=r"C:\BattleOfGods\Art\under"; Vs=[];Ts=[];Nm=[];o=0
bpy.ops.wm.read_factory_settings(use_empty=True)
for n in ("Wall","Floor","Land","Ledge","Back"):
    if n in skip: continue
    z=np.load(rf"{D}\npz\SM_U_{n}.npz"); V,F=z["V"],z["F"]; T=np.concatenate([F[:,[0,1,2]],F[:,[0,2,3]]]) if F.shape[1]==4 else F; Vs.append(V);Ts.append(T+o);Nm+=[n]*len(T);o+=len(V)
for n in ("Arches","Stairs","Blocks","Ribs"):
    A=set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=rf"{D}\fbx\SM_U_{n}.fbx"); 
    for q in set(bpy.data.objects)-A:
        me=q.data; me.calc_loop_triangles(); V=np.empty(len(me.vertices)*3,'f4'); me.vertices.foreach_get("co",V); V=V.reshape(-1,3); M=np.array(q.matrix_world); V=V@M[:3,:3].T+M[:3,3]; T=np.empty(len(me.loop_triangles)*3,'i4'); me.loop_triangles.foreach_get("vertices",T); Vs.append(V);Ts.append(T.reshape(-1,3)+o);Nm+=[n]*(len(T)//3);o+=len(V)
V=np.concatenate(Vs);T=np.concatenate(Ts); B=BVHTree.FromPolygons(V.tolist(),T.tolist(),all_triangles=True); Z=np.load(rf"{D}\fields.npz"); H=Z["floor"]; C,R=float(Z["C"]),float(Z["R"]); W=~np.isnan(H); CV=Z["cover"]; ZN=Z["zone"]; NM=list(Z["names"])
d=np.load(rf"{D}\npz\deep.npy"); J,I=np.where(W&(CV==0)); near=np.load(rf"{D}\npz\near.npy"); r=np.random.default_rng(3); k=np.where(near[J,I]>.6)[0]; k=r.permutation(k)[:3000][part::parts]; hit={}; jn={}; rays=0
for q in k:
    j,i=J[q],I[q]; e=Vector((i*C-R,j*C-R,float(H[j,i])+r.choice([1.7,2.6]))); a0=r.uniform(0,6.28)
    for n in range(260):
        az=a0+n*2.39996; el=(-.75,-.35,-.12,.03,.18)[n%5]+r.uniform(-.1,.1); v=Vector((math.cos(az)*math.cos(el),math.sin(az)*math.cos(el),math.sin(el))); p=e.copy(); L=0; rays+=1; nm=None
        while L<150:
            h=B.ray_cast(p,v,150-L)
            if h[0] is None: L=150; break
            L+=h[3]; p=h[0]+v*.002; L+=.002
            if h[1].dot(v)<0: nm=Nm[h[2]]; break
        if nm=='Back': u_=(e.x+v.x*L,e.y+v.y*L,e.z+v.z*L); jn.setdefault((round(u_[0]/1.2),round(u_[1]/1.2)),[0,*[round(q_,1) for q_ in u_],str(NM[ZN[j,i]]),[round(q_,1) for q_ in e]])[0]+=1
        s=np.arange(.25,L,.25); x=e.x+v.x*s; y=e.y+v.y*s; z=e.z+v.z*s; a_=np.clip(np.round((x+R)/C).astype(int),0,975); b_=np.clip(np.round((y+R)/C).astype(int),0,975); w=W[b_,a_]; b1=w&(z<np.nan_to_num(H[b_,a_])-.45); b1[:-3]&=b1[1:-2]&b1[2:-1]&b1[3:]; b1[-3:]=False; bad=(~w&(d[b_,a_]>1.1)&(z<8.3)&(np.hypot(x,y)<121))|b1
        if bad.any(): t=int(np.argmax(bad)); u=max(0,t-5); key=(round(float(x[u])/1.5),round(float(y[u])/1.5)); c=hit.setdefault(key,[0,round(float(x[u]),1),round(float(y[u]),1),round(float(z[u]),1),str(NM[ZN[j,i]]),[round(float(q_),1) for q_ in e],nm]); c[0]+=1
print("RAYS",rays,"HOLES",len(hit)); [print("HOLE",*c) for c in sorted(hit.values(),key=lambda c:-c[0])[:40]]
[print("JOINT",*c) for c in sorted(jn.values(),key=lambda c:-c[0])[:60]]
