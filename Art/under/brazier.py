"""the great fire bowl of a site: three lion legs in bronze, a ribbed bowl with a crown of blades, three gold masks. 2.6 m to the rim, stands where a totem hangs in the other game"""
import sys; sys.path[:0]=[r"C:\BattleOfGods\Art\under"]; from npz2fbx import *; from mathutils import Matrix
src=open(r"C:\BattleOfGods\Art\under\totem.py",encoding="utf8").read(); exec(src[src.index("def face("):src.index("P=[]")]); reset()
def G(o,s="UBronze",c=(.4,.24,.1)): o.data.materials.clear(); o.data.materials.append(mat(s,c)); return o
def sm(o,a=34): me=o.data; me.polygons.foreach_set("use_smooth",[True]*len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(a)); return o
def rz(o,a,t=(0,0,0)): o.data.transform(Matrix.Rotation(a,4,'Z')@Matrix.Translation(t)); return o
def bz(P,n=40):
    P=np.array(P,float); T=np.linspace(0,len(P)-1,n); Q=[]
    for t in T:
        i=min(int(t),len(P)-2); f=t-i; a,b,c,d=P[max(i-1,0)],P[i],P[i+1],P[min(i+2,len(P)-1)]; Q.append(.5*((2*b)+(c-a)*f+(2*a-5*b+4*c-d)*f*f+(3*b-a-3*c+d)*f**3))
    return np.array(Q)
def sweep(nm,P,wd,dp,k=14,sq=.6):
    """a band along a curve in the x z plane; wd across, dp in the plane"""
    n=len(P); V=[];F=[]
    for i,(x,z) in enumerate(P):
        d=P[min(i+1,n-1)]-P[max(i-1,0)]; d/=np.hypot(*d); nx,nz=-d[1],d[0]
        for j in range(k):
            b=2*math.pi*(j+.5)/k; c,s=math.cos(b),math.sin(b); c=math.copysign(abs(c)**sq,c); s=math.copysign(abs(s)**sq,s); V.append((x+nx*c*dp[i],s*wd[i],z+nz*c*dp[i]))
    F=[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for i in range(n-1) for j in range(k)]+[tuple(range(k))[::-1],tuple((n-1)*k+j for j in range(k))]; return sm(mesh_obj(nm,V,F),40)
def ball(c,r): bpy.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=12); o=bpy.context.object; o.data.transform(Matrix.Translation(c)@Matrix.Diagonal((*r,1))); return sm(o,60)
P=[]
# bowl: 36 ribs swell out of it and die away under the lip
n=216; T=np.linspace(0,2*np.pi,n,endpoint=False); pr=bz([(.16,1.50),(.62,1.56),(1.12,1.78),(1.40,2.10),(1.47,2.34)],30); Q=np.zeros((len(pr),n,3))
for i,(r,z) in enumerate(pr): t=i/(len(pr)-1); w=math.sin(math.pi*min(1,t*1.12))**.8 if t<.89 else 0; rr=r*(1+.030*w*(np.abs(np.sin(18*T))**.6)); Q[i]=np.stack([rr*np.cos(T),rr*np.sin(T),np.full(n,z)],-1)
P.append(G(sm(grid("bowl",Q,close_u=True),40)))
P.append(G(sm(lathe("lip",[(1.45,2.31),(1.52,2.325)]+arc(1.555,2.355,.035,-90,90,6)+[(1.52,2.40),(1.53,2.50),(1.60,2.515)]+arc(1.625,2.555,.045,-90,90,8)+[(1.50,2.61),(1.42,2.56),(1.30,2.38),(.9,2.22),(0,2.18)],96))))
P.append(G(sm(lathe("band",[(1.525,2.405),(1.545,2.41),(1.555,2.49),(1.525,2.497)],96)),"UGold",(.8,.5,.1)))
for i in range(48): P.append(G(rz(box("d",.05,.045,.055,(0,0,0),.012,2),i*math.pi/24,(1.56,0,2.45)),"UGold",(.8,.5,.1)))
# the crown: twelve blades leaning out, every other one longer
for i in range(12):
    L=.62 if i%2==0 else .36; w=.115 if i%2==0 else .085; pp=bz([(1.585,2.56),(1.66,2.56+L*.35),(1.70,2.56+L*.72),(1.66,2.56+L)],14); t=np.linspace(0,1,14); P.append(G(rz(sweep("bl",pp,w*(1-t**1.6)+.004,.030*(1-t)+.004,8,1.),i*math.pi/6+math.pi/12)))
# stem and foot
P.append(G(sm(lathe("stem",[(0,0),(.52,0),(.54,.05),(.50,.10),(.34,.14),(.20,.24),(.13,.42),(.12,.60)]+arc(.13,.70,.085,-90,90,8)+[(.12,.80),(.10,1.0),(.12,1.16)]+arc(.15,1.24,.06,-90,90,8)+[(.16,1.32),(.24,1.42),(.42,1.52),(.60,1.60),(0,1.62)],56),30)))
# lion legs
for i in range(3):
    a=i*2.0944+math.pi/2; p=bz([(1.20,2.02),(1.44,1.86),(1.46,1.58),(1.22,1.24),(.92,.86),(.86,.50),(1.00,.22),(1.10,.12)],46); t=np.linspace(0,1,46); wd=.115+.05*np.exp(-((t-.22)/.16)**2)-.035*np.exp(-((t-.68)/.16)**2)+.03*t**6; dp=.095+.075*np.exp(-((t-.26)/.17)**2)-.025*np.exp(-((t-.70)/.15)**2)
    P.append(G(rz(sweep("leg",p,wd,dp,16,.8),a)))
    P.append(G(rz(ball((1.12,0,.115),(.19,.165,.115)),a)))
    for j,y in enumerate((-.115,-.04,.04,.115)): P.append(G(rz(ball((1.27-.02*abs(j-1.5),y,.075),(.10,.044,.075)),a))); c=mesh_obj("cl",[(0,-.014,0),(0,.014,0),(.0,0,.03),(.085,0,-.045)],[(0,1,2),(0,3,1),(1,3,2),(2,3,0)],smooth=False); P.append(G(rz(c,a,(1.35-.02*abs(j-1.5),y,.065)),"UGold",(.8,.5,.1)))
    # a sun on every knee, and a curl that ties the leg to the stem
    d=lathe("su",[(0,.05),(.06,.045),(.085,.025),(.10,.03),(.115,.012),(.115,-.02),(0,-.02)],40); d.data.transform(Matrix.Translation((1.60,0,1.72))@Matrix.Rotation(math.pi/2,4,'Y')); P.append(G(rz(sm(d,30),a),"UGold",(.8,.5,.1)))
    q=bz([(.13,.70),(.36,.60),(.60,.66),(.84,.86)],22); P.append(G(rz(sweep("ti",q,np.full(22,.040),np.full(22,.030),10,1.),a)))
P.append(G(sm(lathe("tie",arc(.86,.66,.042,0,360,14),72),60)))
# the masks between the legs
for i in range(3):
    o,c,s,_=face("Ammon",0,.66,0,0); a=i*2.0944+math.pi/2+1.0472; P.append(G(put(o,c,s,a+math.pi/2,1.33,1.98,-math.pi/2),"UGold",(.8,.5,.1)))
o=join(P,"SM_U_Brazier"); o.name="SM_U_Brazier"; bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free(); bake_masks(o,16,.4); outu(o); print("OUT",len(o.data.polygons),[m.name for m in o.data.materials])
# what lies in it
rnd=np.random.default_rng(4); C=[]
for i in range(46):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2); q=bpy.context.object; v=np.empty(len(q.data.vertices)*3); q.data.vertices.foreach_get("co",v); v=v.reshape(-1,3); N=rnd.normal(size=(7,3)); N/=np.linalg.norm(N,axis=1)[:,None]
    for u,h in zip(N,rnd.uniform(.55,.9,7)): dd=v@u; v-=np.maximum(dd-h,0)[:,None]*u
    r=1.18*math.sqrt(rnd.random()); a=rnd.random()*6.28; s=rnd.uniform(.10,.20); v=v*s*np.array([1,rnd.uniform(.7,1.2),.75]); v=v@np.array(Matrix.Rotation(rnd.random()*6,3,'Z')).T+np.array([r*math.cos(a),r*math.sin(a),2.34+.10*r*r+rnd.uniform(-.03,.05)]); q.data.vertices.foreach_set("co",v.ravel()); C.append(G(q,"UDark",(.05,.04,.05)))
k=join(C,"SM_U_Coals"); k.name="SM_U_Coals"; bake_masks(k,8,.2); outu(k); print("OUT coals",len(k.data.polygons))
sc=bpy.context.scene; sc.render.engine='BLENDER_WORKBENCH'; sc.display.shading.light='STUDIO'; sc.display.shading.show_cavity=True; sc.display.shading.color_type='MATERIAL'; sc.render.resolution_x=1300; sc.render.resolution_y=800
for m in bpy.data.materials: m.diffuse_color=(.75,.5,.15,1) if "Gold" in m.name else (.38,.24,.12,1) if "Bronze" in m.name else (.06,.05,.06,1)
for ob in bpy.data.objects: ob.hide_render=ob not in (o,k)
r2=o.copy(); sc.collection.objects.link(r2); r2.location=(4.2,0,0); r2.rotation_euler=(0,0,1.0472)
cam=bpy.data.objects.new("c",bpy.data.cameras.new("c")); sc.collection.objects.link(cam); cam.location=(2.1,-9.5,2.6); cam.rotation_euler=(math.radians(84),0,0); cam.data.lens=40; sc.camera=cam; sc.render.filepath=r"C:\BattleOfGods\Art\map\shots\brazier.png"; bpy.ops.render.render(write_still=True)
