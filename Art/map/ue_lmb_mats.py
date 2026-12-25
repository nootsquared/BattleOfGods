"""landmark metals, wood, cloth: M_BLandmark (instances from lmb_look.json) and M_BLmCloth; then brings in the meshes named in out/lmb_do.txt"""
import sys,json,os; sys.path[:0]=[r"C:\BattleOfGods\Art\map",r"C:\BattleOfGods\Art\scripts"]; from ue_b import *
src=open(r"C:\BattleOfGods\Art\map\ue_stone_mats.py").read(); P=unreal.MaterialProperty; CT=unreal.CustomMaterialOutputType; MD=D+"/Materials"; CO="/Game/Colosseum"; exec(src[src.index("def new(n)"):src.index('STONE="""')])
MPC=load("Materials/MPC_Barrow"); X=unreal
CODE="""
float3 N=normalize(VN); float3 w=pow(abs(N),5); w/=(w.x+w.y+w.z); float3 Q=WP/Size;
#define TRI(T,q) (Texture2DSample(T,T##Sampler,(q).yz)*w.x+Texture2DSample(T,T##Sampler,(q).xz)*w.y+Texture2DSample(T,T##Sampler,(q).xy)*w.z)
float cav=saturate(1-Mask.r); float up=saturate(N.z*1.4-.2), side=1-saturate(abs(N.z)*1.5);
float big=TRI(M,Q/1450.+.13).r, mid=TRI(M,Q/520.+.37).r, fine=TRI(M,Q/150.+.71).r;
float3 c=Tint.rgb*lerp(.84,1.14,Mask.b); c*=lerp(.80,1.10,smoothstep(.40,.47,big*.7+mid*.3)); c*=lerp(1,.88,smoothstep(.62,.66,mid)*(1-Calm));
// the green (or lichen, or grime): gathers in hollows, on tops, and runs down the sides
float2 su=float2(Q.x*(1-w.x)+Q.y*w.x,Q.z*.35)/380.; float run=step(.72,Texture2DSample(M,MSampler,su).b)*side; float n=mid*.62+fine*.20+big*.18; float amt=Green.x*Pat*(.62+.55*cav+.30*up)+run*Run*.30-.02; float k=amt-n; float mk=smoothstep(0,.018,k); float3 pc=lerp(PatA.rgb,PatB.rgb,smoothstep(.10,.13,k+(fine-.5)*.06)); c=lerp(c,c*.70,smoothstep(-.035,-.015,k)*(1-mk)*step(.02,Pat)); c=lerp(c,pc,mk);
// worn edges, and what hands and weather have rubbed bright
float ew=saturate(Mask.g*1.25)*smoothstep(.12,.30,fine*.6+mid*.5); c=lerp(c,c*EdgeMul+Rub.rgb*EdgeAdd,ew*(1-mk*.55)); float rb=smoothstep(.0,.05,Green.y*1.35-.30-n*.55); c=lerp(c,Rub.rgb*lerp(.86,1.08,step(.5,big)),rb);
c*=lerp(CavTint.rgb,1,smoothstep(.06,.62,Mask.r)); c=lerp(c,Ink.rgb,saturate(Mask.a*1.1)*InkAmt); AO=lerp(.35,1,Mask.r);
// hammer marks: small flats, only seen up close
float3 e=float3(.012,0,0); float3 g=float3(TRI(M,Q/210.+e.xyy).r-TRI(M,Q/210.-e.xyy).r,TRI(M,Q/210.+e.yxy).r-TRI(M,Q/210.-e.yxy).r,TRI(M,Q/210.+e.yyx).r-TRI(M,Q/210.-e.yyx).r); NormalWS=normalize(N-g*Hammer*saturate(1-Dist/3500.)); return c;
"""
def landmark():
    m=new("M_BLandmark"); m.set_editor_property("tangent_space_normal",False); v=ex(m,X.MaterialExpressionVertexColor,-1100,-500); ap=ex(m,X.MaterialExpressionAppendVector,-900,-500); MEL.connect_material_expressions(v,"",ap,"A"); MEL.connect_material_expressions(v,"A",ap,"B")
    I=dict(WP=ex(m,X.MaterialExpressionWorldPosition,-900,-700),VN=ex(m,X.MaterialExpressionVertexNormalWS,-900,-600),Mask=ap,Green=ex(m,X.MaterialExpressionTextureCoordinate,-900,-330,coordinate_index=1),Dist=ex(m,X.MaterialExpressionPixelDepth,-900,-260),M=tx(m,"Noise",load("Textures/T_BSt_M"),120,"MASKS"))
    for i,(n,d) in enumerate(dict(Size=1,Pat=1,Run=1,Calm=0,EdgeMul=1.35,EdgeAdd=.12,InkAmt=.85,Hammer=.35).items()): I[n]=sc(m,n,d,200+i*50)
    for i,(n,d) in enumerate(dict(Tint=(.3,.2,.1,1),PatA=(.06,.2,.15,1),PatB=(.1,.3,.2,1),Rub=(.5,.3,.12,1),CavTint=(.36,.33,.38,1),Ink=(.022,.017,.016,1)).items()): I[n]=vc(m,n,d,820+i*70)
    c=custom(m,CODE,I,extra=[("NormalWS",CT.CMOT_FLOAT3),("AO",CT.CMOT_FLOAT1)]); [MEL.connect_material_property(c,a,b) for a,b in(("return",P.MP_BASE_COLOR),("NormalWS",P.MP_NORMAL),("AO",P.MP_AMBIENT_OCCLUSION))]
    MEL.connect_material_property(sc(m,"Roughness",.92,1500),"",P.MP_ROUGHNESS); MEL.connect_material_property(sc(m,"Specular",.10,1560),"",P.MP_SPECULAR); fin(m); return m
WAVE="""
float u=U1.x; float t=Time*(2.6+1.1*Wind); float a=u*sqrt(u+.02); float s=sin(u*9.2-t*2.1+WP.z*.004)*.62+sin(u*15.7-t*3.4+WP.z*.011)*.24+sin(u*27-t*5.3+WP.z*.02)*.10*u; float3 n=normalize(float3(VN.xy,0)+1e-4); float3 side=float3(-.57,.82,0); side*=sign(dot(side,float3(-.57,.82,0)));
float droop=(1.15-Wind)*u*u*150; return side*(s*a*95*(.55+.55*Wind))+float3(0,0,-droop+sin(u*7-t*1.7)*a*26*Wind);
"""
def cloth():
    m=new("M_BLmCloth"); m.set_editor_property("two_sided",True); v=ex(m,X.MaterialExpressionVertexColor,-900,-300); wp=ex(m,X.MaterialExpressionWorldPosition,-900,-600,world_position_shader_offset=X.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS); u1=ex(m,X.MaterialExpressionTextureCoordinate,-900,-200,coordinate_index=1); M=tx(m,"Noise",load("Textures/T_BSt_M"),120,"MASKS"); uv=ex(m,X.MaterialExpressionTextureCoordinate,-900,-100,coordinate_index=0)
    c=custom(m,"float n=Texture2DSample(M,MSampler,UV*float2(.11,.11)).r, f=Texture2DSample(M,MSampler,UV*float2(.05,1.3)).r; float3 c=Tint.rgb*lerp(.80,1.08,smoothstep(.42,.48,n)); c*=lerp(.90,1.04,step(.5,f)); c=lerp(c,Fade.rgb,smoothstep(.55,1.1,U1.x+n*.35)*.55); c*=lerp(.62,1,smoothstep(.1,.7,V.r)); return c;",dict(M=M,UV=uv,U1=u1,V=v,Tint=vc(m,"Tint",(.55,.022,.018,1),820),Fade=vc(m,"Fade",(.40,.030,.022,1),900))); MEL.connect_material_property(c,"",P.MP_BASE_COLOR)
    w=custom(m,WAVE,dict(U1=u1,WP=wp,VN=ex(m,X.MaterialExpressionVertexNormalWS,-900,400),Time=ex(m,X.MaterialExpressionTime,-900,460),Wind=ex(m,X.MaterialExpressionCollectionParameter,-900,520,collection=MPC,parameter_name="Wind")),y=400); MEL.connect_material_property(w,"",P.MP_WORLD_POSITION_OFFSET); MEL.connect_material_property(sc(m,"Roughness",1,1500),"",P.MP_ROUGHNESS); MEL.connect_material_property(sc(m,"Specular",.02,1560),"",P.MP_SPECULAR); m.set_editor_property("max_world_position_offset_displacement",260.); fin(m); return m
def inst(n,parent,s,v):
    p=f"{MD}/{n}"; i=unreal.load_asset(p) if EAL.does_asset_exist(p) else AT.create_asset(n,MD,unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew()); MEL.set_material_instance_parent(i,parent); MEL.clear_all_material_instance_parameters(i)
    for k,x in s.items(): MEL.set_material_instance_scalar_parameter_value(i,k,x)
    for k,x in v.items(): MEL.set_material_instance_vector_parameter_value(i,k,unreal.LinearColor(*x,1))
    EAL.save_loaded_asset(i)
LOOK=json.load(open(r"C:\BattleOfGods\Art\map\lmb_look.json")); MAT={k:"Materials/MI_"+k for k in LOOK}; MAT["LmCloth"]="Materials/M_BLmCloth"; DO=r"C:\BattleOfGods\Art\map\out\lmb_do.txt"; L=open(DO).read().split() if os.path.exists(DO) else []; L=list(dict.fromkeys(L))
if "nomats" not in L:
    M=landmark(); cloth()
    for k,q in LOOK.items():
        if k!="LmCloth": inst("MI_"+k,M,{a:b for a,b in q.items() if not isinstance(b,list)},{a:b for a,b in q.items() if isinstance(b,list)})
N=[n for n in L if n.startswith("SM_")]; a=[n for n in N if n!="SM_Lm_Pennant"]
if a: meshes(a,True,MAT)
if "SM_Lm_Pennant" in N: meshes(["SM_Lm_Pennant"],False,MAT)
open(DO,"w").write(""); print("lmb done",len(N))
