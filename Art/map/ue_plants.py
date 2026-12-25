"""plants: materials and meshes. env PLANTS="mats meshes" or mesh names (read from out/plants_do.txt)"""
import sys,glob,os; sys.path[:0]=[r"C:\BattleOfGods\Art\map",r"C:\BattleOfGods\Art\scripts"]; from ue_b import *
src=open(r"C:\BattleOfGods\Art\map\lead_mats.py").read(); exec(src[src.index("P=unreal.Mat"):src.index("tex=lambda")]); NOISE="""struct F { float h(float2 p){ p=frac(p*float2(.1031,.1030)); p+=dot(p,p.yx+33.33); return frac((p.x+p.y)*p.x*7.13); }
 float n(float2 p){ float2 i=floor(p),f=frac(p); f=f*f*(3-2*f); return lerp(lerp(h(i),h(i+float2(1,0)),f.x),lerp(h(i+float2(0,1)),h(i+1),f.x),f.y); }
 float b(float2 p,int o){ float a=.5,s=0; for(int i=0;i<o;i++){ s+=a*n(p); p=p*2.03+17.1; a*=.5; } return s; } }; F f;
"""
DO=open(r"C:\BattleOfGods\Art\map\out\plants_do.txt").read().split(); MPC=load("Materials/MPC_Barrow")
def sc(m,n,v,y=0): return ex(m,unreal.MaterialExpressionScalarParameter,-900,y,parameter_name=n,default_value=v)
def vc(m,n,v,y=0): return ex(m,unreal.MaterialExpressionVectorParameter,-900,y,parameter_name=n,default_value=unreal.LinearColor(*v,1))
GUST="""struct G { float a(float2 p,float t){ float al=dot(p,float2(.82,.57)), ac=dot(p,float2(-.57,.82)); float br=sin(ac*.0013+sin(al*.0005)*1.6)+.6*sin(ac*.0031+al*.0007+1.7); float s=.5+.5*sin(al*.00235-t*2.05+br*1.25); return .30*(.5+.5*sin(al*.0009-t*.55+ac*.0012))+.75*s*s*(3-2*s); } }; G gu;
"""
WIND=GUST+"""
float R=VC.a*120*Reach; float g=gu.a(WP.xy,Time); float2 D=float2(.82,.57), Q=float2(-.57,.82); float ph=UV.x*6.283;
float fl=sin(Time*4.7+ph+WP.x*.013+WP.z*.017)*.10+sin(Time*7.9+ph*2.7+WP.y*.019)*.05; float2 o=D*R*((.14+.62*g)*Wind*Sway+fl*Wind*(.35+g)*Flutter)+Q*R*(fl*.9*Flutter+.10*sin(Time*1.3+WP.x*.004+ph*.2))*Wind;
float3 h=WP-Hero.xyz; float d=length(h.xy); float k=saturate(1-d/HeroR); k=k*k*(3-2*k)*saturate(1.6-abs(h.z)/160); o=lerp(o,h.xy/max(d,1)*R*.95,k*Push);
float l=length(o), mx=R*.94; o*=min(1,mx/max(l,.001)); l=min(l,mx); return float3(o, -(R-sqrt(max(R*R-l*l,0))));
"""
SOILG="""float2 p=WP.xy/100; float big=f.b(p*.055+3,3), mid=f.b(p*.31+9,3); float2 q=p+(float2(f.b(p*.7+31,3),f.b(p*.7+77,3))-.45)*2.2; float2 zu=(q.yx+112)/224;
float3 A=ZA.SampleLevel(ZASampler,zu,0).rgb*.52, B=ZB.SampleLevel(ZBSampler,zu,0).rgb*.52; A=lerp(A,B,OnlyB); float bb=smoothstep(.42,.48,big+(mid-.45)*.4);
float3 c=lerp(B,A,bb); c=lerp(c,A*1.22,smoothstep(.56,.62,big+(mid-.45)*.45)*.7); c=lerp(c,B*.72,smoothstep(.40,.34,mid)*.5); return lerp(c,lerp(float3(.050,.086,.028),float3(.090,.135,.040),bb),Moss);
"""
GRASS=GUST+"""
float3 v=VC.rgb*VC.rgb; float t=1-UV.y; float3 tip=lerp(v, SG*float3(1.62,1.50,1.55)+float3(.012,.012,0), Follow); float3 c=lerp(SG*.93, tip, smoothstep(0,1,t*t*.6+t*.4)); c*=lerp(.90,1.10,UV.x); c*=1+GustLight*(gu.a(WP.xy,Time)-.35)*t; return c;
"""
LEAF="""
float3 c=VC.rgb*VC.rgb; float2 q=WP.xy/100; float a=.5+.25*sin(q.x*.19+sin(q.y*.11)*2)+.25*sin(q.y*.23+sin(q.x*.13)*2+1.3); c*=lerp(TintA.rgb,TintB.rgb,a); c*=lerp(1-Vary,1+Vary,UV.x); c=lerp(c,SG*.95,UV.y); return c;
"""
SOLID=NOISE+"""
float3 c=VC.rgb*VC.rgb; float3 q=WP/100*Grain.xxx; float3 n=abs(VN); float2 u=n.z>.6?q.xy:(n.x>n.y?q.yz:q.xz); float s=f.b(u*float2(3.2,1.1),3); c*=lerp(1-Mott,1+Mott,smoothstep(.36,.54,s)); return c;
"""
def common(m,leaf=True):
    m.set_editor_property("tangent_space_normal",False); m.set_editor_property("two_sided",leaf); v=ex(m,unreal.MaterialExpressionVertexColor,-1100,-500); ap=ex(m,unreal.MaterialExpressionAppendVector,-1000,-500); MEL.connect_material_expressions(v,"",ap,"A"); MEL.connect_material_expressions(v,"A",ap,"B")
    wp=ex(m,unreal.MaterialExpressionWorldPosition,-1100,-700,world_position_shader_offset=unreal.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS); uv=ex(m,unreal.MaterialExpressionTextureCoordinate,-1100,-300); n=ex(m,unreal.MaterialExpressionVertexNormalWS,-1100,-600); MEL.connect_material_property(n,"",P.MP_NORMAL)
    MEL.connect_material_property(ex(m,unreal.MaterialExpressionConstant,-300,300,r=1.),"",P.MP_ROUGHNESS); MEL.connect_material_property(sc(m,"Specular",0 if leaf else .06,360),"",P.MP_SPECULAR); return ap,wp,uv,n
def mpc(m,n,y): return ex(m,unreal.MaterialExpressionCollectionParameter,-1100,y,collection=MPC,parameter_name=n)
def wind(m,ap,wp,uv):
    I=dict(WP=wp,VC=ap,UV=uv,Time=ex(m,unreal.MaterialExpressionTime,-1100,400),Wind=mpc(m,"Wind",460),Hero=mpc(m,"Hero",520),Reach=sc(m,"Reach",1,600),Sway=sc(m,"Sway",1,660),Flutter=sc(m,"Flutter",1,720),HeroR=sc(m,"HeroR",105,780),Push=sc(m,"Push",1,840))
    c=custom(m,WIND,I); MEL.connect_material_property(c,"",P.MP_WORLD_POSITION_OFFSET)
zt=lambda m,n,t: ex(m,unreal.MaterialExpressionTextureObjectParameter,-900,950,parameter_name=n,texture=load('Textures/'+t),sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_COLOR)
def vsoil(m,wp):
    c=custom(m,NOISE+SOILG,dict(WP=wp,ZA=zt(m,'ZA','T_ZoneA'),ZB=zt(m,'ZB','T_ZoneB'),OnlyB=sc(m,'OnlyB',0,1000),Moss=sc(m,'Moss',0,1060))); i=ex(m,unreal.MaterialExpressionVertexInterpolator,-200,900); MEL.connect_material_expressions(c,"",i,""); return i
def fin(m): m.set_editor_property("used_with_nanite",True); m.set_editor_property("used_with_instanced_static_meshes",True); m.set_editor_property("max_world_position_offset_displacement",130.); MEL.recompile_material(m); EAL.save_loaded_asset(m); print("mat",m.get_name())
def inst(n,parent,s={},v={}):
    p=D+"/Materials/"+n; i=unreal.load_asset(p) if EAL.does_asset_exist(p) else AT.create_asset(n,D+"/Materials",unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew()); MEL.set_material_instance_parent(i,parent); MEL.clear_all_material_instance_parameters(i)
    for k,x in s.items(): MEL.set_material_instance_scalar_parameter_value(i,k,x)
    for k,x in v.items(): MEL.set_material_instance_vector_parameter_value(i,k,unreal.LinearColor(*x,1))
    EAL.save_loaded_asset(i)
if "mats" in DO:
    m=new("M_BGrass"); ap,wp,uv,n=common(m); c=custom(m,GRASS,dict(VC=ap,WP=wp,UV=uv,SG=vsoil(m,wp),Time=ex(m,unreal.MaterialExpressionTime,-900,0),Follow=sc(m,"Follow",.75,60),GustLight=sc(m,"GustLight",.20,120))); MEL.connect_material_property(c,"",P.MP_BASE_COLOR); wind(m,ap,wp,uv); fin(m)
    inst("MI_PGrass",m); inst("MI_PGrassB",m,dict(OnlyB=1.,Follow=.6)); inst("MI_PLip",m,dict(Moss=.55,Follow=.45,GustLight=.26)); inst("MI_PDune",m,dict(Follow=.15,GustLight=.28)); inst("MI_PGrassTall",m,dict(Follow=.55,GustLight=.26)); inst("MI_PGrassGold",m,dict(Follow=0.,GustLight=.30))
    m=new("M_Leaf"); ap,wp,uv,n=common(m); c=custom(m,LEAF,dict(VC=ap,WP=wp,UV=uv,SG=vsoil(m,wp),TintA=vc(m,"TintA",(.90,.94,.92),60),TintB=vc(m,"TintB",(1.12,1.06,1.0),120),Vary=sc(m,"Vary",.08,180))); MEL.connect_material_property(c,"",P.MP_BASE_COLOR); wind(m,ap,wp,uv); fin(m)
    inst("MI_PLeaf",m,dict(Moss=.6)); inst("MI_PFlower",m,dict(Vary=.05),dict(TintA=(1,1,1),TintB=(1,1,1))); inst("MI_PTree",m,dict(Sway=.8,Flutter=1.2,Push=.0)); inst("MI_PHang",m,dict(Push=.0,Flutter=.6))
    m=new("M_BSolid"); ap,wp,uv,n=common(m,False); c=custom(m,SOLID,dict(VC=ap,WP=wp,VN=n,Grain=sc(m,"Grain",1,60),Mott=sc(m,"Mott",.13,120))); MEL.connect_material_property(c,"",P.MP_BASE_COLOR); em=ex(m,unreal.MaterialExpressionMultiply,-200,500); MEL.connect_material_expressions(c,"",em,"A"); MEL.connect_material_expressions(sc(m,"Glow",0,200),"",em,"B"); MEL.connect_material_property(em,"",P.MP_EMISSIVE_COLOR); fin(m)
    inst("MI_PBark",m,dict(Mott=.18,Grain=1.4)); inst("MI_PGlow",m,dict(Mott=.05,Glow=1.5)); inst("MI_PWax",m,dict(Mott=.08,Glow=.06)); inst("MI_PHoney",m,dict(Mott=.05,Grain=.6,Glow=.75)); inst("MI_PClay",m,dict(Mott=.07,Grain=3)); inst("MI_PBud",m,dict(Mott=.05,Glow=1.1)); 
def matmap(n):
    L="MI_PLeaf"
    if n.startswith(("SM_GrassGold","SM_GrassWheat")): L="MI_PGrassGold"
    elif n.startswith(("SM_GrassDune","SM_GrassGrey","SM_Fescue")): L="MI_PDune"
    elif n=="SM_GrassOrchard": L="MI_PGrassB"
    elif n in ("SM_LipA","SM_LipB"): L="MI_PLip"
    elif n.startswith("SM_LipGold"): L="MI_PGrassGold"
    elif n.startswith(("SM_GrassTall","SM_Lip")): L="MI_PGrassTall"
    elif n.startswith("SM_Grass"): L="MI_PGrass"
    elif n.startswith(("SM_Flw","SM_Petals","SM_Pot","SM_Lily","SM_Mushrooms","SM_Iris","SM_Heather","SM_Crocus","SM_Lavender","SM_Sunflower","SM_Thistle","SM_GoldLeaves","SM_Feathers","SM_Oranges","SM_Nest")): L="MI_PFlower"
    elif n.startswith(("SM_Tree","SM_Willow")): L="MI_PTree"
    elif n.startswith(("SM_RootHang","SM_Moss")): L="MI_PHang"
    k={"Leaf":L,"Bark":"MI_PHang" if n.startswith("SM_RootHang") else "MI_PBark","Clay":"MI_PClay","Bud":"MI_PBud","Glow":"MI_PGlow","Wax":"MI_PWax","Honey":"MI_PHoney"}; return {a:"Materials/"+b for a,b in k.items()}
SRC=r"C:\BattleOfGods\Art\map\blend\plants"; allm=sorted(os.path.basename(f)[:-4] for f in glob.glob(SRC+r"\*.npz")); W=[n for n in allm if "meshes" in DO or n in DO]
import re
PLAIN=re.compile(r"SM_(Grass|Fescue|Iris(Yellow|Blue)|Heather|Crocus|Lavender|Sunflower|Thistle|Cress|GoldLeaves|Feathers|Oranges|Lip|IvyClump|LeafClump|Flw|Clover|Petals|Fern|Moss[AB]|Reeds|Lily|Mushrooms)"); g={}
for n in W: g.setdefault((not PLAIN.match(n),tuple(sorted(matmap(n).items()))),[]).append(n)
for (nan,mm),L in g.items():
    meshes(L,nan,dict(mm))
    for n in L:
        a=load("Meshes/"+n)
        if nan and n.startswith(("SM_Tree","SM_Ivy","SM_Hedge","SM_Vine","SM_Bush","SM_Rose","SM_Gold","SM_Wist","SM_Bramble","SM_Willow","SM_Creeper")):
            try: s=a.get_editor_property("nanite_settings"); s.set_editor_property("shape_preservation",unreal.NaniteShapePreservation.PRESERVE_AREA); a.set_editor_property("nanite_settings",s); EAL.save_loaded_asset(a)
            except Exception as e: print("nanite",n,str(e)[:160])
print("plants in",len(W))
q=load("Materials/MI_BLeaf"); print("stone's MI_BLeaf parent", q.get_editor_property("parent").get_name() if q else None)
