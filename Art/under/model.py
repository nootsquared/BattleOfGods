import OpenImageIO as OI
import bpy,math,random,pickle,sys,os,numpy as np
from mathutils import Vector,Matrix,geometry,noise
D=pickle.load(open("C:/BattleOfGods/Art/under/shape.pkl","rb")); RIM=8.8; bpy.ops.wm.read_factory_settings(use_empty=True); SC=bpy.context.scene; COL=SC.collection
E="C:/BattleOfGods/Art/export/"; lin=lambda h:tuple((int(h[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1,)
# ---- materials: flat tones only
def mat(n,a,b=None,sc=.12,thr=.5,brick=None,gold=0,sand=0):
    m=bpy.data.materials.new(n); m.use_nodes=True; T=m.node_tree; N=T.nodes; L=T.links; N.clear(); o=N.new("ShaderNodeOutputMaterial"); d=N.new("ShaderNodeBsdfDiffuse"); L.new(d.outputs[0],o.inputs[0]); g=N.new("ShaderNodeNewGeometry"); pos=g.outputs["Position"]
    def noi(s,det=4,vec=None): x=N.new("ShaderNodeTexNoise"); x.inputs["Scale"].default_value=s; x.inputs["Detail"].default_value=det; L.new(vec or pos,x.inputs["Vector"]); return x.outputs[0]
    def step(v,t,w=.02): x=N.new("ShaderNodeMapRange"); x.inputs[1].default_value=t-w; x.inputs[2].default_value=t+w; L.new(v,x.inputs[0]); return x.outputs[0]
    def mix(f,c1,c2):
        x=N.new("ShaderNodeMix"); x.data_type="RGBA"; L.new(f,x.inputs[0])
        for c,i in ((c1,6),(c2,7)):
            if isinstance(c,tuple): x.inputs[i].default_value=c
            else: L.new(c,x.inputs[i])
        return x.outputs[2]
    def math_(op,a_,b_):
        x=N.new("ShaderNodeMath"); x.operation=op
        for i,v in enumerate((a_,b_)):
            if isinstance(v,(int,float)): x.inputs[i].default_value=v
            else: L.new(v,x.inputs[i])
        return x.outputs[0]
    c=lin(a)
    if b: c=mix(step(noi(sc),thr),lin(a),lin(b))
    if brick:                                              # courses of big blocks, thin seams
        s=N.new("ShaderNodeSeparateXYZ"); L.new(pos,s.inputs[0]); nn=N.new("ShaderNodeSeparateXYZ"); L.new(g.outputs["Normal"],nn.inputs[0])
        side=math_("GREATER_THAN",math_("ABSOLUTE",nn.outputs[0],0),.7); u=N.new("ShaderNodeMix"); L.new(side,u.inputs[0]); L.new(s.outputs[0],u.inputs[2]); L.new(s.outputs[1],u.inputs[3]); cb=N.new("ShaderNodeCombineXYZ"); L.new(u.outputs[0],cb.inputs[0]); L.new(s.outputs[2] if brick[2]=="v" else s.outputs[1],cb.inputs[1])
        if brick[2]=="h": L.new(s.outputs[0],cb.inputs[0])
        k=N.new("ShaderNodeTexBrick"); L.new(cb.outputs[0],k.inputs["Vector"]); k.inputs["Scale"].default_value=1; k.inputs["Brick Width"].default_value=brick[0]; k.inputs["Row Height"].default_value=brick[1]; k.inputs["Mortar Size"].default_value=.022; k.inputs["Mortar Smooth"].default_value=0; k.inputs["Color1"].default_value=(1,1,1,1); k.inputs["Color2"].default_value=(.86,.85,.84,1); k.inputs["Mortar"].default_value=(.5,.44,.38,1)
        x=N.new("ShaderNodeMix"); x.data_type="RGBA"; x.blend_type="MULTIPLY"; x.inputs[0].default_value=1; L.new(k.outputs[0],x.inputs[7]); (L.new(c,x.inputs[6]) if not isinstance(c,tuple) else setattr(x.inputs[6],"default_value",c)); c=x.outputs[2]
    if gold:                                               # few long cracks filled with gold
        w=N.new("ShaderNodeTexNoise"); w.inputs["Scale"].default_value=.5; L.new(pos,w.inputs["Vector"]); ad=N.new("ShaderNodeVectorMath"); ad.operation="MULTIPLY_ADD"; L.new(w.outputs[1],ad.inputs[0]); ad.inputs[1].default_value=(2.4,2.4,2.4); L.new(pos,ad.inputs[2])
        mp=N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value=(1,1,.42); L.new(ad.outputs[0],mp.inputs[0]); v=N.new("ShaderNodeTexVoronoi"); v.feature="DISTANCE_TO_EDGE"; v.inputs["Scale"].default_value=.13; L.new(mp.outputs[0],v.inputs["Vector"]); f=math_("MULTIPLY",math_("LESS_THAN",v.outputs[0],.0072*gold),step(noi(.06,1),.55)); c=mix(f,c,lin("d9a03a"))
    if sand:                                               # sand lying on it: by height above the floor for walls, by a painted mask for floors
        if sand=="floor": at=N.new("ShaderNodeAttribute"); at.attribute_name="st"; f=step(math_("ADD",at.outputs["Fac"],math_("MULTIPLY",math_("SUBTRACT",noi(.22,5),.5),1.5)),.42,.03); c=mix(f,SANDC(N,L,mix,step,noi),c)
        else: s=N.new("ShaderNodeSeparateXYZ"); L.new(pos,s.inputs[0]); f=step(math_("SUBTRACT",math_("MULTIPLY",noi(.3,5),6.),s.outputs[2]),1.9,.5); c=mix(math_("MULTIPLY",f,.55),c,lin("c79a62"))
    L.new(c,d.inputs[0]) if not isinstance(c,tuple) else setattr(d.inputs[0],"default_value",c); return m
def SANDC(N,L,mix,step,noi): return mix(step(noi(.045,6),.5,.03),mix(step(noi(.11,5),.56,.02),lin("e2b673"),lin("cf9f5e")),lin("a97a48"))
MA=mat("marble","e9e0d0","dccfba",.16,.52,(3.4,1.45,"v"),1,"wall"); FL=mat("floor","e4d9c6","d5c6ae",.2,.5,(2.6,2.6,"h"),0,"floor"); TOP=mat("top","ddb273","c79658",.05,.5); PM=mat("plain","ebe3d5","dfd3c0",.3,.52,None,1.4); GO=mat("gold","e0a73f","b87a26",.5,.56); BZ=mat("bronze","6a4a2c","513722",.4); DK=mat("basalt","37323f","2c2834",.1); WA=mat("water","3f8088","68a5a4",.35,.6); RED=mat("red","9d2420"); LEA=mat("skin","5a3a2a"); IRON=mat("iron","3a3338"); TI=mat("tier","cfc3b0","bcae99",.2,.5); CR=mat("crowd","9b8371","6d5749",1.6,.5)
OV={"Marble":TI,"Basalt":DK,"Dark":DK,"Gold":GO,"Sand":TOP,"Iron":IRON,"Banner":RED,"Cloth":RED,"Ember":GO}
def ob(n,V,F,m,smooth=False):
    me=bpy.data.meshes.new(n); me.from_pydata(V,[],F); me.update(); me.materials.append(m); o=bpy.data.objects.new(n,me); COL.objects.link(o)
    if smooth: me.polygons.foreach_set("use_smooth",[True]*len(me.polygons))
    return o
def box(x0,y0,x1,y1,z0,z1,m,n="b"): V=[(x,y,z) for z in (z0,z1) for x,y in ((x0,y0),(x1,y0),(x1,y1),(x0,y1))]; return ob(n,V,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
_c={}
def imp(n,over=None):
    if n in _c: return _c[n]
    b=set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=E+n+".fbx"); new=[o for o in bpy.data.objects if o not in b]; o=next(x for x in new if x.type=="MESH"); me=o.data.copy(); me.transform(o.matrix_world)
    for i,s in enumerate(me.materials): me.materials[i]=OV.get((s.name if s else "").split(".")[0],over or TI)
    for x in new: bpy.data.objects.remove(x)
    _c[n]=me; return me
def put(n,M,over=None,all_=None):
    me=imp(n,over)
    if all_:
        k=n+all_.name
        if k not in _c:
            q=me.copy()
            for i in range(len(q.materials)): q.materials[i]=all_
            _c[k]=q
        me=_c[k]
    o=bpy.data.objects.new(n,me); o.matrix_world=M; COL.objects.link(o); return o
# ---- arena round it. gates look north and south
BAY=2*math.pi/64; rr=random.Random(4); Z=lambda k,z=0,rad=0,s=1:Matrix.Rotation(k*BAY+math.pi/2,4,"Z")@Matrix.Translation((rad,0,RIM+z))@Matrix.Scale(s,4)
F={4:"Ammon",12:"Parthenos",20:"Hercules",28:"Hope",36:"Ammon",44:"Parthenos",52:"Hercules",60:"Hope"}
for k in range(64):
    put("SM_Wall_Grand" if k in (0,32) else "SM_Wall_Gate" if k in (16,48,9,55,23,41) else "SM_Wall_"+"ABC"[k%3],Z(k)); put("SM_Pilaster_A",Z(k+.5)); put("SM_Balustrade",Z(k,19)); put("SM_Walk",Z(k,19))
    if k in F: put("SM_Face_"+F[k],Z(k,8.1))
    for i in range(1,7): put(f"SM_Tier{i}_Plain",Z(k,19))
    for i in range(1,6): put(f"SM_Podium{i}",Z(k,19))
    put("SM_Upper",Z(k,19))
for k in (3,61,6,58,10,54,13,51,19,45,22,42,26,38,29,35): put("SM_Banner_Long",Z(k,33.2,123.1,2.1))
for k,g in {0:"Zeus",4:"Neptune",12:"Hermanubis",16:"Neptune",20:"Zeus",28:"Apollo",32:"Hermanubis",36:"Neptune",44:"Apollo",48:"Zeus",52:"Hermanubis",60:"Apollo"}.items(): put("SM_Pedestal",Z(k,52.6,150.65,1.4)); put("SM_God_"+g,Z(k,61.6,150.65,1.6)@Matrix.Rotation(math.pi,4,"Z"),None,GO)
import glob
# people in the stands: dots of three tones on the steps
rows=[(131.0,24.2,141.5,29.1),(149,37.5,160,46),(166,51,178,60.5),(184,66,196,76),(201,83,212,93),(217,101,227,112)]; V=[];Fc=[];
for a,(r0,z0,r1,z1) in enumerate(rows):
    for j in range(7):
        t=j/6; rad=r0+(r1-r0)*t; zz=RIM+19-1.5+z0+(z1-z0)*t-0; n=int(rad*2*math.pi/1.35)
        for i in range(n):
            if rr.random()<.14: continue
            th=2*math.pi*(i+rr.random()*.4)/n; x,y=rad*math.cos(th),rad*math.sin(th); h=1.5+rr.random()*.4; w=.33; tx,ty=-math.sin(th)*w,math.cos(th)*w; b=len(V); V+=[(x-tx,y-ty,zz),(x+tx,y+ty,zz),(x+tx*.7,y+ty*.7,zz+h),(x-tx*.7,y-ty*.7,zz+h)]; Fc.append((b,b+1,b+2,b+3))
ob("crowd",V,Fc,CR)
# ---- the dig: top sheet with holes, walls with a cap and a foot
outer=[o for o,h in D["out"] if not h]; isl=[o for o,h in D["out"] if h]; ringp=[(123*math.cos(t),123*math.sin(t)) for t in np.linspace(0,2*math.pi,180,endpoint=False)]
def flat(polys,z,n):
    P=[[Vector((x,y,0)) for x,y in p] for p in polys]; T=geometry.tessellate_polygon(P); V=[(v.x,v.y,z) for p in P for v in p]; F_=[]
    for t in T:
        a,b,c=(Vector(V[i]) for i in t); F_.append(t if (b-a).cross(c-a).z>0 else t[::-1])
    return ob(n,V,F_,TOP)
flat([ringp]+outer,RIM,"land")
for i in isl: flat([i],RIM,"island")
def sweep(p,prof,m,n):
    p=[Vector((x,y)) for x,y in p]; k=len(p); N_=[]
    ar=sum(p[i].x*p[(i+1)%k].y-p[(i+1)%k].x*p[i].y for i in range(k))
    for i in range(k):
        a=(p[i]-p[i-1]).normalized(); b=(p[(i+1)%k]-p[i]).normalized(); t=(a+b); t=t.normalized() if t.length>.1 else a; nn=Vector((-t.y,t.x))*(1 if ar>0 else -1); c=max(.5,abs(t.dot(b))); N_.append(nn/c)
    V=[];F_=[]
    for d,z in prof: V+=[(p[i].x+N_[i].x*d,p[i].y+N_[i].y*d,z) for i in range(k)]
    for r in range(len(prof)-1):
        for i in range(k): j=(i+1)%k; F_.append((r*k+i,r*k+j,(r+1)*k+j,(r+1)*k+i))
    return ob(n,V,F_,m)
for p,s in [(o,1) for o in outer]+[(i,-1) for i in isl]:
    sweep(p,[(0,-3),(0,7.35),(s*.16,7.35),(s*.16,7.7),(s*.42,7.95),(s*.42,8.62),(s*.3,RIM+.02),(-s*1.1,RIM+.03)],MA,"wall")
# floors
F0,near,St,far,c,R=D["F"],D["near"],D["St"],D["far"],D["C"],D["R"]; n=F0.shape[0]; ys,xs=np.mgrid[0:n,0:n]; x=xs*c-R-.12; y=ys*c-R-.12
def fbm(sc,seed): 
    g=np.random.default_rng(seed); o=np.zeros((n,n))
    for k in range(3):
        m=int(n/sc*2**k)+3; a=g.random((m,m)); u=xs/n*(m-2); v=ys/n*(m-2); i=u.astype(int); j=v.astype(int); fu=u-i; fv=v-j; fu=fu*fu*(3-2*fu); fv=fv*fv*(3-2*fv); o+=(a[j,i]*(1-fu)*(1-fv)+a[j,i+1]*fu*(1-fv)+a[j+1,i]*(1-fu)*fv+a[j+1,i+1]*fu*fv)*.5**k
    return o/1.75
drift=(.35+1.5*fbm(34,3)**2)*np.exp(-np.maximum(near-.2,0)/.95); zf=F0+drift+(.16*fbm(20,5)-.08)*(1-St)
idx=-np.ones((n,n),int); k=far; idx[k]=np.arange(k.sum()); V=np.stack([x[k],y[k],zf[k]],1); q=k[:-1,:-1]&k[1:,:-1]&k[:-1,1:]&k[1:,1:]; Q=np.stack([idx[:-1,:-1][q],idx[:-1,1:][q],idx[1:,1:][q],idx[1:,:-1][q]],1)
me=bpy.data.meshes.new("floor"); me.vertices.add(len(V)); me.vertices.foreach_set("co",V.ravel()); me.loops.add(len(Q)*4); me.loops.foreach_set("vertex_index",Q.ravel()); me.polygons.add(len(Q)); me.polygons.foreach_set("loop_start",np.arange(0,len(Q)*4,4)); me.update(calc_edges=True); at=me.attributes.new("st","FLOAT","POINT"); at.data.foreach_set("value",np.clip(St[k]*.60-.55*np.exp(-near[k]/1.6),-1,1)); me.materials.append(FL); COL.objects.link(bpy.data.objects.new("floor",me))
def ht(px_,py_): return float(F0[int((py_+R)/c),int((px_+R)/c)])
box(-20.4,-23.4,25.9,-15.6,-1.55,-1.3,WA,"water"); box(24,-23.4,58,-15.6,-1.55,-1.3,WA,"water2")
box(-2.6,-23.6,6.6,-15.4,-.7,.03,MA,"bridge")
# ---- pieces
TALL={"Columns":19,"Middle":27}
def drum(x,y,r,h,z,lean=0,whole=False):
    s=r/.72; H=9.0*s
    if whole: put("SM_Column",Matrix.Translation((x,y,z-.1))@Matrix.Diagonal((s,s,h/9,1)),PM); return
    V=[];Fc=[];n_=40; rg=random.Random(x*7+y); hs=[h*(.78+.22*math.sin(j/n_*6.283+rg.random()*.35+x)) for j in range(n_)]
    for lv in (0,.12,.121,1):
        for j in range(n_): a=j/n_*6.283; rad=r*(1.13 if lv<.121 else 1)*(1-.035*(j%2)*(lv>.12)); V.append((x+rad*math.cos(a),y+rad*math.sin(a),z-.2+(hs[j]*lv if lv==1 else h*lv)))
    for l in range(3):
        for j in range(n_): Fc.append((l*n_+j,l*n_+(j+1)%n_,(l+1)*n_+(j+1)%n_,(l+1)*n_+j))
    V.append((x,y,z+h*.84)); Fc+=[(3*n_+j,3*n_+(j+1)%n_,len(V)-1) for j in range(n_)]; ob("drum",V,Fc,PM)
def lying(p0,p1,r,z):
    a=Vector((*p0,z+r*.45)); b=Vector((*p1,z+r*.45)); d=b-a; s=r/.62; put("SM_Column",Matrix.Translation(a)@d.to_track_quat("Z","X").to_matrix().to_4x4()@Matrix.Diagonal((s,s,d.length/9,1)),PM)
for k_,p in D["cover"]:
    xs_=[a for a,b in p]; ys_=[b for a,b in p]; x0,x1,y0,y1=min(xs_),max(xs_),min(ys_),max(ys_); cx,cy=(x0+x1)/2,(y0+y1)/2; z=ht(cx,cy)
    if any(abs(cx-s[0])<1 and abs(cy-s[1])<1 for s in D["statue"].values()): continue
    if k_=="S" and len(p)==20:
        r=(x1-x0)/2; mid=abs(cx-2)<1 and abs(cy+7.5)<1; cl=-73<cx<-44 and -70<cy<-47; gal=cx<-84
        if mid and os.environ.get("FALL"):
            s_=-1 if os.environ["FALL"]=="s" else 1; lying((cx,cy+s_*2),(cx,cy+s_*29),2.6,z+.6); drum(cx,cy,r*.85,3.4,z); [put("SM_Rock%d"%(1+i%3),Matrix.Translation((cx+rr.uniform(-6,6),cy+s_*rr.uniform(4,27),z+.2))@Matrix.Scale(rr.uniform(.5,1.6),4),None,PM) for i in range(16)]; continue
        drum(cx,cy,r*(.8 if (mid or cl or gal) else .92),27 if mid else 19 if cl else 11 if gal else 5.2+(hash((cx,cy))%30)/10,z,whole=mid or cl or gal)
    elif k_=="S":                                              # a broken length of old wall: thick, stepped foot, torn top
        rg=random.Random(int(cx*13+cy)); lx=x1-x0>=y1-y0; n_=7; Ht=[(5.6 if n_ else 0)*(1-.42*max(0,(i/n_-.45))*1.6)+rg.uniform(-.45,.45) for i in range(n_+1)]
        if rg.random()<.5: Ht=Ht[::-1]
        if x1-x0>9: Ht=[6+.0*i for i in Ht]
        V=[];Fc=[]; e0,e1,f0,f1=(x0+.2,x1-.2,y0+.2,y1-.2) if lx else (y0+.2,y1-.2,x0+.2,x1-.2)
        for i in range(n_+1):
            u=e0+(e1-e0)*i/n_
            for v_,w_ in ((f0,z-1),(f0,z+Ht[i]),(f1,z+Ht[i]+rg.uniform(-.3,.3)*(x1-x0<9)),(f1,z-1)): V.append((u,v_,w_) if lx else (v_,u,w_))
        for i in range(n_):
            for j in range(4): q_=(4*i+j,4*i+(j+1)%4,4*i+4+(j+1)%4,4*i+4+j); Fc.append(q_ if not lx else q_[::-1])
        Fc+=[(0,1,2,3),(4*n_+3,4*n_+2,4*n_+1,4*n_)]; ob("stub",V,Fc,MA); box(x0-.1,y0-.1,x1+.1,y1+.1,z-1,z+.55,PM)
        if x1-x0>9: box(x0-.1,y0-.1,x1+.1,y1+.1,z+5.7,z+6.3,PM)
    elif k_=="L":
        if len(p)==4 and p[0][1]!=p[1][1]: lying(((p[0][0]+p[3][0])/2,(p[0][1]+p[3][1])/2),((p[1][0]+p[2][0])/2,(p[1][1]+p[2][1])/2),1.15,z)
        else: box(x0,y0,x1,y1,z-1,z+1.2,PM)
    elif k_=="T":
        lx=x1-x0>y1-y0; n_=int(max(x1-x0,y1-y0)/.55)
        for i in range(n_+1):
            t=i/n_; bx,by=(x0+(x1-x0)*t,cy) if lx else (cx,y0+(y1-y0)*t); box(bx-.07,by-.07,bx+.07,by+.07,z,z+4.4,BZ)
        for zz in (.5,2.4,4.2): box(x0,y0+.4 if lx else y0,x1,y1-.4 if lx else y1,z+zz,z+zz+.28,BZ) if lx else box(x0+.4,y0,x1-.4,y1,z+zz,z+zz+.28,BZ)
    elif k_=="W": box(x0,y0,x1,y1,z-1,z+6.6,mat("crack","efe7d8","e2d6c2",.3,.5,None,6),"breaks")
    elif k_=="D":
        lx=False; zz=z+3.2                                          # half lifted
        for i in range(14): by=y0+(y1-y0)*i/13; box(cx-.09,by-.09,cx+.09,by+.09,zz,zz+4.6,BZ)
        for h in (.2,2.2,4.2): box(cx-.16,y0,cx+.16,y1,zz+h,zz+h+.3,BZ)
# roofs: low arches over the ways that have one
def arch(cx,cy,w,along,z,h=4.6,th=1.6,top=RIM):
    V=[];Fc=[];n_=18; r=w/2
    for s in (-th/2,th/2):
        for i in range(n_+1): a=math.pi*i/n_; u=-r*math.cos(a); v=z+h-1.9+1.9*math.sin(a); V.append((cx+u,cy+s,v) if along=="y" else (cx+s,cy+u,v)); V.append((cx+u,cy+s,top) if along=="y" else (cx+s,cy+u,top))
    m=2*(n_+1)
    for i in range(n_): a=2*i; Fc+=[(a,a+1,a+3,a+2),(m+a,m+a+2,m+a+3,m+a+1),(a,a+2,m+a+2,m+a),(a+1,m+a+1,m+a+3,a+3)]
    ob("arch",V,Fc,MA)
for y in (-60,-48,-36): arch(-10.2,y,9.6,"y",0,6); arch(14.2,y,9.6,"y",0,6)
for x in (-53,-46,-30,-22): arch(x,-32.7,8.6,"x",0,5.5)
for x in (24,33,48,55): arch(x,-36.5,9.2,"x",0,5.5)
arch(-1,8.2,12.2,"y",0,6); arch(12.5,35.5,9.2,"y",1.9,6); arch(-39,.5,11.2,"x",2.2,5.6); arch(-22,.5,11.2,"x",0,6.5)
# aqueduct: its open end over the middle, water falling off it
box(-19,14.3,-13.2,15.2,-.5,5.4,MA); box(-15.2,14.4,-13.2,23,-.5,4.6,MA); box(-41.9,17.6,-13.0,19.9,4.35,4.75,PM);  
# lifts: a slab on two chains each, in a marble frame
for lx,ly,z in ((-17,8.4,4.5),(27,-1.5,.15)):
    box(lx-3.1,ly-3.1,lx+3.1,ly+3.1,z-.5,z+.05,PM); 
    for sx in (-3.4,3.4):
        for sy in (-3.0,3.0): box(lx+sx-.4,ly+sy-.4,lx+sx+.4,ly+sy+.4,-.5,13,MA); box(lx+sx*.8-.09,ly+sy-.09,lx+sx*.8+.09,ly+sy+.09,z,13,BZ)
        box(lx+sx-.5,ly-3.6,lx+sx+.5,ly+3.6,12.6,13.5,PM)
    box(lx-4,ly-.6,lx+4,ly+.6,13.3,14.2,BZ)
# B: ribs of a broken vault, higher than the rim
def rib(x0,x1,y,z,h,th,a0=0,a1=1):
    V=[];Fc=[];n_=44; I=[i for i in range(n_+1) if a0<=i/n_<=a1]; r=(x1-x0)/2; cx=(x0+x1)/2
    for i in I:
        a=math.pi*i/n_
        for d in (0,1.7):
            for s in (-th/2,th/2): V.append((cx-(r+d)*math.cos(a),y+s,z+(h+d)*math.sin(a)))
    for i in range(len(I)-1): b=4*i; e=b+4; Fc+=[(b,e,e+1,b+1),(b+2,b+3,e+3,e+2),(b,b+2,e+2,e),(b+1,e+1,e+3,b+3)]
    Fc+=[(0,1,3,2),(len(V)-4,len(V)-2,len(V)-1,len(V)-3)]; ob("rib",V,Fc,PM)
for y,a0,a1 in ((33,0,1),(25,0,1),(17,0,.63),(9,0,.3),(9,.8,1),(1.5,.86,1)): rib(50,88,y,0,17.5,2.2,a0,a1)
# statues waiting to be woken, sunk in the sand to the knee; and the big wheel
def god(n,x,y,z,s,rot,m): put(n,Matrix.Translation((x,y,z))@Matrix.Rotation(rot,4,"Z")@Matrix.Scale(s,4),None,m)
for k_,g,s,rot in (("A","SM_God_Zeus",1.55,math.pi*.5),("B","SM_God_Neptune",1.35,math.pi*.5)):
    x_,y_,_r=D["statue"][k_]; z=ht(x_+4,y_); box(x_-2.9,y_-2.9,x_+2.9,y_+2.9,z-1,z+1.7,MA); box(x_-3.2,y_-3.2,x_+3.2,y_+3.2,z+1.7,z+2.2,PM); god(g,x_,y_,z+.4,s,rot,GO)
put("SM_Wheel",Matrix.Translation((79.2,-19,6.5))@Matrix.Rotation(math.pi/2,4,"Z")@Matrix.Diagonal((11,9,11,1)),None,BZ); box(76.5,-19.6,82,-18.4,6,7.1,BZ)
# sand still running down in two places
for x,y,w,z in ((-70.5,-55,5,0),(33,-62,0,0),(18.5,45,0,2)):
    pass
# people for scale
def man(x,y,rot=0,m=RED): put("SM_Crowd_ManTunic_L0",Matrix.Translation((x,y,ht(x,y)+.05))@Matrix.Rotation(rot,4,"Z"),m,m)
for x,y,m in ((-1.6,-104.5,RED),(-1,-27,RED),(9,-11,DK),(14,-26,DK),(-16,18.6,DK),(-60,3,RED),(-70,12,DK),(-54,20,DK),(64,-.0,RED),(76,13,DK),(60,20,DK),(-57,-58,RED),(42,10,DK)): man(x,y,1.6,m)
# ---- light and cameras
sun=bpy.data.lights.new("s","SUN"); sun.energy=3.6; sun.angle=.02; so=bpy.data.objects.new("s",sun); COL.objects.link(so); so.rotation_euler=Vector((.62,.42,-1.05)).to_track_quat("-Z","Y").to_euler()
w=bpy.data.worlds.new("w"); SC.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(.42,.58,.8,1); w.node_tree.nodes["Background"].inputs[1].default_value=.8
SC.render.engine="CYCLES"; cp=bpy.context.preferences.addons["cycles"].preferences; cp.compute_device_type="OPTIX"; cp.get_devices(); [setattr(d,"use",d.type=="OPTIX") for d in cp.devices]; SC.cycles.device="GPU"; SC.cycles.samples=48; SC.cycles.use_denoising=False; SC.cycles.max_bounces=2; SC.cycles.pixel_filter_type="BOX"; SC.render.use_persistent_data=True
vl=SC.view_layers[0]; vl.use_pass_z=vl.use_pass_normal=vl.use_pass_diffuse_color=vl.use_pass_diffuse_direct=vl.use_pass_diffuse_indirect=True; vl.use_pass_ambient_occlusion=True
SC.render.image_settings.media_type="MULTI_LAYER_IMAGE" if hasattr(SC.render.image_settings,"media_type") else SC.render.image_settings.media_type
SC.render.image_settings.file_format="OPEN_EXR_MULTILAYER"
CAM={"stairs":((-3.6,-110.5,12.6),(3,-10,4.5),24),"middle":((-6,-34.5,3.6),(3.5,4,7.2),18),"a":((-66,-9.5,5.6),(-61.5,24,8.4),19),"b":((60.5,1.5,3.2),(71,26,7.6),18),"drop":((-31,20,7.4),(3,-6,3.5),19),"col":((-39.5,-57.5,3.0),(-60,-59.5,8.4),18),"air":((0,-172,150),(0,-6,0),35),"top":((0,0,420),(0,0,0),0)}
want=[a for a in sys.argv[sys.argv.index("--")+1:]] if "--" in sys.argv else list(CAM); W,Hh=(1920,1080)
for n_ in want:
    p,t,f=CAM[n_]; cd=bpy.data.cameras.new(n_); cd.clip_end=2000; co=bpy.data.objects.new(n_,cd); COL.objects.link(co); co.location=p
    if f: cd.lens=f; co.rotation_euler=(Vector(t)-Vector(p)).to_track_quat("-Z","Y").to_euler(); SC.render.resolution_x,SC.render.resolution_y=W,Hh
    else: cd.type="ORTHO"; cd.ortho_scale=250; SC.render.resolution_x=SC.render.resolution_y=2200
    SC.camera=co; SC.render.filepath=f"C:/BattleOfGods/Art/under/shots/{n_}.exr"; bpy.ops.render.render(write_still=True); x=OI.ImageInput.open(SC.render.filepath); ch=[]; pl=[]; s_=0
    while x.seek_subimage(s_,0): c_n=list(x.spec().channelnames); ch+=c_n; pl.append(x.read_image(s_,0,0,len(c_n),"float")); s_+=1
    x.close(); a=np.concatenate(pl,2); print("CH",ch)
    def P_(*q): return a[...,[next(i for i,c_ in enumerate(ch) if c_.endswith(k_)) for k_ in q]].astype(np.float16)
    np.savez(SC.render.filepath[:-4]+".npz",al=P_("Diffuse Color.R","Diffuse Color.G","Diffuse Color.B") if any("Diffuse Color" in c_ for c_ in ch) else P_("DiffCol.R","DiffCol.G","DiffCol.B"),di=P_("Diffuse Direct.R") if any("Diffuse Direct" in c_ for c_ in ch) else P_("DiffDir.R"),z=a[...,[next(i for i,c_ in enumerate(ch) if c_.endswith((".Z",".V")) and "Depth" in c_)]].astype(np.float32),nm=P_("Normal.X","Normal.Y","Normal.Z"),ao=P_("Ambient Occlusion.R") if any("Ambient Occ" in c_ for c_ in ch) else P_("AO.R")); os.remove(SC.render.filepath); print("shot",n_)
