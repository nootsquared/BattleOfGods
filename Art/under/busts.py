"""three whole busts, closed all round, from the scans: Zeus, Hope's Athena, Apollo. Written to npz/bust_*.npz: standing on 0, face to +y, metres"""
import bpy,math,bmesh,numpy as np,sys; from mathutils import Vector,Matrix
def lathe(pr,n=64):
    V=[];F=[]
    for r,z in pr: V+=[(max(r,1e-4)*math.cos(k*2*math.pi/n),max(r,1e-4)*math.sin(k*2*math.pi/n),z) for k in range(n)]
    for i in range(len(pr)-1): F+=[(i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k) for k in range(n)]
    F+=[tuple(range(n))[::-1],tuple((len(pr)-1)*n+k for k in range(n))]; me=bpy.data.meshes.new("l"); me.from_pydata(V,[],F); return me
def cv(a): return sum(np.roll(a,(i,j),(0,1)) for i in (-1,0,1) for j in (-1,0,1))
def go(n,which,turn,h):
    with bpy.data.libraries.load(rf"C:\BattleOfGods\Art\blend\{n}.blend") as (a,b): b.objects=list(a.objects)
    o=next(x for x in b.objects if x and x.type=="MESH"); sc=bpy.context.scene; sc.collection.objects.link(o); bpy.context.view_layer.objects.active=o; o.select_set(True); [o.modifiers.remove(m) for m in list(o.modifiers)]; me=o.data; me.materials.clear()
    if which!="Athena":
        N=len(me.vertices); E=np.zeros(len(me.edges)*2,int); me.edges.foreach_get("vertices",E); E=E.reshape(-1,2); lab=np.arange(N)
        for _ in range(500):
            m=np.minimum(lab[E[:,0]],lab[E[:,1]]); new=lab.copy(); np.minimum.at(new,E[:,0],m); np.minimum.at(new,E[:,1],m); new=new[new]
            if (new==lab).all(): break
            lab=new
        V=np.array([v.co for v in me.vertices]); u,c=np.unique(lab,return_counts=True); info=[(int(cc),V[lab==l].min(0).round(1),V[lab==l].max(0).round(1)) for l,cc in zip(u,c)]; [print("[",which,*i,flush=True) for i in sorted(info,key=lambda i:-i[0])[:9]]
        q=V[V[:,2]>12.2]; h_=np.histogram2d(q[:,0],q[:,1],bins=24); i_=np.unravel_index(np.argmax(cv(h_[0])),h_[0].shape); r_=np.array([(h_[1][i_[0]]+h_[1][i_[0]+1])/2,(h_[2][i_[1]]+h_[2][i_[1]+1])/2]); w_=np.hypot(*(q[:,:2]-r_).T)<1.3; r_=(q[w_][:,:2].min(0)+q[w_][:,:2].max(0))/2; print("[",which,"head at",r_.round(2),flush=True)
        k=lathe([(0,9.25),(.42,9.27),(.80,9.45),(1.22,9.85),(1.52,10.35),(1.62,10.8),(1.62,11.3),(1.7,11.6),(1.7,13.4),(0,13.45)]); c=bpy.data.objects.new("cut",k); sc.collection.objects.link(c); c.scale=(.86,1.12,1) if which=="Zeus" else (1.12,.9,1); c.location=(r_[0],r_[1],0); bpy.context.view_layer.update()
        m=o.modifiers.new("b","BOOLEAN"); m.operation='INTERSECT'; m.object=c; m.solver='EXACT'; m.use_self=True; bpy.ops.object.modifier_apply(modifier="b"); bpy.data.objects.remove(c)
        bm=bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); seen=set(); P=[]
        for v in bm.verts:
            if v in seen: continue
            st=[v]; seen.add(v); G=[]
            while st:
                x=st.pop(); G.append(x)
                for e in x.link_edges:
                    y=e.other_vert(x)
                    if y not in seen: seen.add(y); st.append(y)
            P.append(G)
        P.sort(key=len,reverse=True); bmesh.ops.delete(bm,geom=[v for G in P[1:] for v in G],context='VERTS'); bm.to_mesh(o.data); bm.free(); print("[ bits",[len(p) for p in P][:6])
    m=o.modifiers.new("d","DECIMATE"); m.ratio=min(1,36000/len(o.data.polygons)); bpy.ops.object.modifier_apply(modifier="d"); V=np.array([v.co for v in o.data.vertices]); s=h/np.ptp(V[:,2]); c=[(V[:,0].min()+V[:,0].max())/2,(V[:,1].min()+V[:,1].max())/2,V[:,2].min()]
    if which!="Athena": low=V[V[:,2]<V[:,2].min()+.35]; c[0],c[1]=low[:,0].mean(),low[:,1].mean()
    V=(V-c)*s; a=math.radians(turn); V=np.stack([V[:,0]*math.cos(a)-V[:,1]*math.sin(a),V[:,0]*math.sin(a)+V[:,1]*math.cos(a),V[:,2]],1); o.data.calc_loop_triangles(); T=np.array([t.vertices[:] for t in o.data.loop_triangles]); np.savez(rf"C:\BattleOfGods\Art\under\npz\bust_{which}.npz",V=V,T=T); print("[",which,len(V),"size",np.ptp(V,0).round(2))
    bpy.data.objects.remove(o)
bpy.ops.wm.read_factory_settings(use_empty=True)
w=sys.argv[-1]; go(*dict(Zeus=("god_Zeus","Zeus",-90,1.36),Athena=("scan_athena_hope_head","Athena",180,1.62),Apollo=("god_Apollo","Apollo",180,1.36))[w])
