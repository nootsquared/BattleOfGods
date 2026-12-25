"""Lobby stands: round marble plinths, gold key frieze, sun inlay, gold-filled cracks. SM_Stage (you) and SM_Stand (friends). Also the light shaft."""
import sys; sys.path.insert(0, r"C:\BattleOfGods\Art\scripts")
from kit import *
reset(); MM=mat("Marble",(.86,.81,.72)); GG=mat("Gold",(.83,.56,.17)); BB=mat("Basalt",(.05,.045,.05))
def stand(name,R,H,N,seed,steps):
    rnd=random.Random(seed); parts=[]
    def add(o,m,v=None): o.data.materials.clear(); o.data.materials.append(m); set_var(o,rnd.random() if v is None else v); parts.append(o); return o
    def ring(r,z,t,sq=1.): return lathe("r",[(r-t*.2,z-t)]+arc(r,z,t,-90,90,10,t*sq)+[(r-t*.2,z+t)],128,False)
    z=0.; r0=R*1.26 if steps>1 else R*1.17
    for s in range(steps):
        rs=r0-(r0-R*1.09)*s/max(1,steps-1) if steps>1 else r0; h=H*.17
        o=lathe("step",[(rs-.004,z)]+[(rs,z+.012),(rs,z+h-.022)]+arc(rs-.018,z+h-.018,.018,0,90,5)+[(rs*.6,z+h)],144); add(o,BB if s==0 else MM); z+=h
    add(ring(R*1.045,z+.024,.026),G:=GG); zb=z+.046; zt=H-.075
    d=lathe("drum",[(R*1.02,z),(R*1.015,zb),(R*.985,zb+.02),(R*.955,(zb+zt)/2),(R*.985,zt-.02),(R*1.01,zt)],144); add(d,MM)
    add(lathe('band',[(R*.99,zt-.050)]+arc(R*1.0,zt-.030,.022,-90,90,8,.026)+[(R*.99,zt-.006)],144,False),GG,.6)
    top=lathe("top",[(R*.98,zt+.012),(R*1.05,zt+.016)]+arc(R*1.055,zt+.043,.026,-80,90,8,.03)+[(R*.90,H-.006),(R*.885,H-.012),(R*.80,H-.012),(R*.785,H),(.05,H)],144)
    add(top,MM)
    def flat(rows,h=.007,v=.7):   # closed gold shapes on the floor
        bm=bmesh.new()
        for poly in rows:
            b=[bm.verts.new((x,y,H-.014)) for x,y in poly]; u=[bm.verts.new((x,y,H+h)) for x,y in poly]; bm.faces.new(u); [bm.faces.new((b[i],b[(i+1)%len(b)],u[(i+1)%len(u)],u[i])) for i in range(len(b))]
        me=bpy.data.meshes.new("fl"); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new("fl",me); bpy.context.scene.collection.objects.link(o); add(closed(o),GG,v)
    ann=lambda r1,r2,n=96:[[(math.cos(b)*r,math.sin(b)*r) for r,b in((r1,x),(r2,x),(r2,y),(r1,y))] for x,y in ((2*math.pi*i/n,2*math.pi*(i+1)/n) for i in range(n))]
    flat(ann(R*.80,R*.885),-.002,.5)
    n=12; ry=[]
    for i in range(n):
        a=2*math.pi*i/n; L=R*(.75 if i%2==0 else .64); w=.15 if i%2==0 else .10; p=lambda r,b:(math.cos(b)*r,math.sin(b)*r); ry.append([p(R*.46,a-w),p(L,a),p(R*.46,a+w)])
    flat(ry,.005,.8); flat(ann(R*.385,R*.425),.005,.6)
    # cracks: broken lines that run in from the rim, filled with gold
    for k in range(2):
        a=rnd.uniform(0,6.28); r=R*1.0; pts=[(math.cos(a)*r,math.sin(a)*r)]
        while r>R*rnd.uniform(.05,.4) and len(pts)<12: r-=rnd.uniform(.05,.13)*R; a+=rnd.choice((-1,1))*rnd.uniform(.03,.16); pts.append((math.cos(a)*r,math.sin(a)*r))
        q=[]
        for i,((x0,y0),(x1,y1)) in enumerate(zip(pts,pts[1:])):
            dx,dy=x1-x0,y1-y0; l=math.hypot(dx,dy); nx,ny=-dy/l,dx/l; w0=.014*(1-i/len(pts))+.002; w1=.014*(1-(i+1)/len(pts))+.002; q.append([(x0+nx*w0,y0+ny*w0),(x0-nx*w0,y0-ny*w0),(x1-nx*w1,y1-ny*w1),(x1+nx*w1,y1+ny*w1)])
        flat(q,.003,.95)
    ob=join(parts,name); finish(ob,38); bake_masks(ob,14,.25,seed); print(name,"tris",tris(ob),[round(x,2) for x in ob.dimensions]); return ob
a=stand("SM_Stage",.86,.46,22,3,2); b=stand("SM_Stand",.60,.30,16,8,1)
def shaft(name,r0,r1,h):
    n=64; m=12; P=np.zeros((m+1,n+1,3)); uv=np.zeros((m+1,n+1,2))
    for i in range(m+1):
        for j in range(n+1): t=i/m; r=r0+(r1-r0)*t; w=2*math.pi*j/n; P[i,j]=(math.cos(w)*r,math.sin(w)*r,h*t); uv[i,j]=(j/n,t)
    o=grid(name,P,uv=uv); o.data.materials.append(mat("Light",(1,.7,.3))); set_var(o,.5); return o
shaft("SM_Shaft",.50,.66,2.5)
for o in bpy.data.objects: o.location=(0,0,0)
bpy.ops.wm.save_as_mainfile(filepath=ART+r"\blend\stage.blend")
