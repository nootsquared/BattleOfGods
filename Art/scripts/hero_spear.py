"""Short stabbing spear, 1.16 m. Shaft along +Z, z=0 at the middle of the grip, blade flat faces +-Y. Same family as the shield: gold, white steel, one lit crack."""
import sys; sys.path.insert(0, r"C:\BattleOfGods\Art\scripts")
from kit import *
reset(); W=mat("Wood",(.07,.045,.04)); G=mat("Gold",(.83,.56,.17)); S=mat("Steel",(.80,.78,.74)); L=mat("Leather",(.36,.05,.045)); E=mat("Lit",(1,.72,.25))
parts=[]
def add(o,m): o.data.materials.clear(); o.data.materials.append(m); parts.append(o); return o
B0,B1=-.40,.42; r=.0135
# shaft: dark ash, very slightly fuller in the middle
add(lathe("shaft",[(r*.88,B0),(r*.98,-.2),(r,0),(r*.98,.2),(r*.84,B1)],20),W)
# grip: a leather cord wound round it
n=150; P=[]
for i in range(n+1):
    t=i/n; a=2*math.pi*11*t; z=-.105+.21*t; P.append([(math.cos(a)*(r+.0002+.0034*h),math.sin(a)*(r+.0002+.0034*h),z+w*.0092) for w,h in((-1,0),(-.72,.8),(-.2,1),(.2,1),(.72,.8),(1,0))])
o=grid("cord",np.array(P)); add(o,L)
def ring(z,R,h): add(lathe("ring",[(r*.8,z-h)]+[(R-.0022,z-h),(R,z-h+.002),(R,z+h-.002),(R-.0022,z+h)]+[(r*.8,z+h)],28),G)
for z in(-.116,.116): ring(z,.0182,.0085)
ring(-.255,.0162,.005); ring(.262,.0162,.005)
# butt spike
add(lathe("butt",[(.002,-.520),(.0075,-.485),(.0125,-.435),(.0185,-.420),(.0185,-.408),(.0145,-.402),(.0145,-.380),(.0165,-.374),(.0165,-.364),(r*.8,-.362)],4*7),G)
# socket and collar under the blade
add(lathe("socket",[(r*.8,.352),(.0175,.354),(.0175,.366),(.0150,.370),(.0142,.405),(.0165,.424),(.0225,.432),(.0225,.442),(.0165,.450),(.010,.475),(.004,.49)],28),G)
def slab(pts,th,m,edge=None,z0=0):   # closed outline in x,z, bevelled to a raised middle; th(x,z)->half thickness
    k=len(pts); c=np.mean(pts,0); V=[];F=[]
    for s in(1,-1):
        V+= [(x,s*.0009,z) for x,z in pts]; V+= [(c[0]+(x-c[0])*.60,s*th,c[1]+(z-c[1])*.80) for x,z in pts]
    for s,b in((0,0),(1,2*k)):
        for i in range(k):
            j=(i+1)%k; F.append((b+i,b+j,b+k+j,b+k+i))
        F.append(tuple(b+k+i for i in range(k)))
    for i in range(k): j=(i+1)%k; F.append((i,j,2*k+j,2*k+i))
    o=mesh_obj("slab",V,F); add(closed(o),m); return o
# side lugs: two swept wings, three feathers each, echoing the shield
for sd in(-1,1):
    for q,(ln,ri,z) in enumerate(((.062,.040,.446),(.050,.026,.438),(.036,.014,.430))):
        slab([(sd*.010,z-.010),(sd*(.010+ln*.62),z+ri*.35),(sd*(.010+ln),z+ri),(sd*(.010+ln*.55),z+ri*.78),(sd*.010,z+.008)],.0052-.0008*q,G)
# leaf blade: gold edge frame outside is what catches light, pale steel inside, a lit crack down the ridge
Z0,Z1=.462,.715
def leaf(k,n=22):
    R=[]
    for i in range(n+1):
        t=i/n; w=.0125+.0225*math.sin(math.pi*min(1,t*1.28)**.9) if t<.78 else 0
        w=np.interp(t,[0,.06,.16,.30,.42,.55,.70,.85,.95,1],[.012,.013,.022,.0325,.0350,.0325,.0255,.0145,.0055,0])
        R.append((w*k,Z0+(Z1-Z0)*t))
    return R
R=leaf(1); N=len(R); rows=[]
for x,z in R:
    t=(z-Z0)/(Z1-Z0); rh=.0092*(1-t)**.55+.0012; e=.0007
    prof=[(-1,0),(-.72,.34),(-.66,.30),(-.16,.92),(0,1),(.16,.92),(.66,.30),(.72,.34),(1,0)]; up=[(x*a,e+rh*h,z) for a,h in prof]; dn=[(x*a,-e-rh*h,z) for a,h in prof[::-1]]; rows.append(up+dn)
o=grid("blade",np.array(rows),close_u=True); o=closed(o); o.data.materials.clear(); o.data.materials.append(S); o.data.materials.append(G)
for p in o.data.polygons:
    c=p.center; wz=np.interp(c.z,[z for x,z in R],[x for x,z in R])+1e-6; p.material_index=1 if abs(c.x)/wz>.70 else 0
parts.append(o)
rnd=random.Random(5); pts=[(0,Z0+.020)]
while pts[-1][1]<Z1-.07: pts.append((rnd.choice((-1,1))*rnd.uniform(.0015,.0052),pts[-1][1]+rnd.uniform(.014,.028)))
pts.append((0,Z1-.045)); V=[];F=[]
for s in(1,-1):
    b=len(V)
    for i,(x,z) in enumerate(pts):
        w=.0042*math.sin(math.pi*(i+.35)/(len(pts)-.3))+.0006; t=(z-Z0)/(Z1-Z0); y=s*(.0092*(1-t)**.55+.0012+.0007+.0010); V+= [(x-w,y,z),(x+w,y,z)]
    for i in range(len(pts)-1): q=(b+2*i,b+2*i+1,b+2*i+3,b+2*i+2); F.append(q if s<0 else q[::-1])
add(mesh_obj("lit",V,F),E)
ob=join(parts,"SM_Spear"); 
for p in ob.data.polygons: p.use_smooth=True
ob.data.set_sharp_from_angle(angle=math.radians(34)); bake_masks(ob,14,.05,2); print("tris",tris(ob),[round(x,3) for x in ob.dimensions],[m.name for m in ob.data.materials])
bpy.ops.wm.save_as_mainfile(filepath=ART+r"\blend\spear.blend")
# export
bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active=ob
bpy.ops.export_scene.fbx(filepath=ART+r"\export\SM_Spear.fbx",use_selection=True,object_types={'MESH'},mesh_smooth_type='FACE',colors_type='LINEAR',axis_forward='-Y',axis_up='Z',apply_unit_scale=True,use_tspace=False)
# quick look
import mathutils
sc=bpy.context.scene; ob.rotation_euler=(0,math.radians(90),0); cam=bpy.data.objects.new("c",bpy.data.cameras.new("c")); sc.collection.objects.link(cam); cam.location=(.10,-1.6,.25); cam.rotation_euler=(math.radians(81),0,0); cam.data.lens=46; sc.camera=cam
s=bpy.data.objects.new("s",bpy.data.lights.new("s","SUN")); s.data.energy=3; s.rotation_euler=(.7,.3,.4); sc.collection.objects.link(s); w=bpy.data.worlds.new("w"); sc.world=w; w.color=(.35,.33,.32)
sc.render.engine='BLENDER_WORKBENCH'; sc.display.shading.light='STUDIO'; sc.display.shading.color_type='MATERIAL'; sc.display.shading.show_cavity=True; sc.render.resolution_x=1500; sc.render.resolution_y=420; sc.render.filepath=r"C:\BattleOfGods\Saved\_sp.png"; bpy.ops.render.render(write_still=True)
