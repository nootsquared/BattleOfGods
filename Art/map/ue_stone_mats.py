"""Barrow stone materials: M_BStone and its instances, M_BPool, M_BFlame"""
import sys; sys.path[:0]=[r"C:\BattleOfGods\Art\map",r"C:\BattleOfGods\Art\scripts"]; from ue_b import *
P=unreal.MaterialProperty; CT=unreal.CustomMaterialOutputType; MD=D+"/Materials"; CO="/Game/Colosseum"
textures(["T_BSt_M","T_BStZ","T_BStG"],linear=["T_BSt_M"])
for n_ in("T_BStZ","T_BStG"):
    q=load("Textures/"+n_); q.set_editor_property("filter",unreal.TextureFilter.TF_NEAREST); q.set_editor_property("mip_gen_settings",unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS); q.set_editor_property("compression_settings",unreal.TextureCompressionSettings.TC_EDITOR_ICON); q.set_editor_property("srgb",True); q.set_editor_property("address_x",unreal.TextureAddress.TA_CLAMP); q.set_editor_property("address_y",unreal.TextureAddress.TA_CLAMP); EAL.save_loaded_asset(q)
def T(n): return load(n if n.startswith("/") else f"{CO}/Textures/{n}")
def new(n):
    p=f"{MD}/{n}"; m=unreal.load_asset(p) if EAL.does_asset_exist(p) else AT.create_asset(n,MD,unreal.Material,unreal.MaterialFactoryNew()); MEL.delete_all_material_expressions(m); return m
def ex(m,c,x=-600,y=0,**k):
    e=MEL.create_material_expression(m,c,x,y); [e.set_editor_property(a,b) for a,b in k.items()]; return e
def custom(m,code,ins,out=CT.CMOT_FLOAT3,extra=(),y=0,name="c"):
    c=ex(m,unreal.MaterialExpressionCustom,-300,y,code=code,output_type=out,description=name); L=[]
    for n in ins: i=unreal.CustomInput(); i.set_editor_property("input_name",n); L.append(i)
    c.set_editor_property("inputs",L); O=[]
    for n,t in extra: o=unreal.CustomOutput(); o.set_editor_property("output_name",n); o.set_editor_property("output_type",t); O.append(o)
    c.set_editor_property("additional_outputs",O)
    for n,s in ins.items(): e,pin=s if isinstance(s,tuple) else (s,""); assert MEL.connect_material_expressions(e,pin,c,n),(n,pin)
    return c
def sc(m,n,v,y=0): return ex(m,unreal.MaterialExpressionScalarParameter,-900,y,parameter_name=n,default_value=v)
def vc(m,n,v,y=0): return ex(m,unreal.MaterialExpressionVectorParameter,-900,y,parameter_name=n,default_value=unreal.LinearColor(*v))
def tx(m,n,t,y=0,s="COLOR"): return ex(m,unreal.MaterialExpressionTextureObjectParameter,-900,y,parameter_name=n,texture=t,sampler_type=getattr(unreal.MaterialSamplerType,"SAMPLERTYPE_"+s))
def fin(m):
    m.set_editor_property("used_with_nanite",True); m.set_editor_property("used_with_instanced_static_meshes",True); MEL.recompile_material(m); EAL.save_loaded_asset(m)
STONE="""
float3 N=normalize(VN); float3 w=pow(abs(N),6); w/=(w.x+w.y+w.z); float3 Q=lerp(WP,LP,Local); float h=1-Foot.y; float moss=Foot.x;
float3 p=Q/Scale+Mask.b*float3(17.31,9.17,5.73);
#define TRI(T,q) (Texture2DSample(T,T##Sampler,(q).yz)*w.x+Texture2DSample(T,T##Sampler,(q).xz)*w.y+Texture2DSample(T,T##Sampler,(q).xy)*w.z)
float3 c=TRI(D,p).rgb;
float gr=Texture2DSample(M,MSampler,float2(UV.y*1.7,UV.x*.22)).b; float band=lerp(.62,1.,smoothstep(.22,.27,gr))*lerp(1.,1.22,smoothstep(.74,.79,gr)); c=lerp(c,dot(c,.33).xxx*band,Grain);
float2 zu=float2(ZoneUV.x,1-ZoneUV.y); zu=dot(zu,1)<.01?(WP.yx/100+112)/224:zu; float4 zs=ZS.SampleLevel(ZSSampler,zu,0), zg=ZG.SampleLevel(ZGSampler,zu,0);
float lum=dot(c,.333)/BigMid; float3 za=lerp(zs.rgb,sqrt(max(zs.rgb,0))*float3(1,.965,.88)*.86,Pale)*Zone1; c=lerp(c*Tint.rgb,(lerp(1,c/max(dot(c,.333),.01),.35)*lerp(1,lum,.75))*za*Tint.rgb,ZoneAmt); c*=lerp(.82,1.14,Mask.b);
float n=TRI(M,Q/320.).r; float n2=TRI(M,Q/61.+.37).r; float big=TRI(M,Q/900.+.11).r; c*=lerp(.86,1.10,smoothstep(.35,.65,big));
float side=1-saturate(abs(N.z)*1.6); float2 su=float2(Q.x*(1-w.x)+Q.y*(w.x),Q.z*.35)/260.; float st=Texture2DSample(M,MSampler,su).b; c=lerp(c,c*Grime.rgb,smoothstep(.70,.76,st)*side*Streak*.75);
float up=saturate(N.z*1.5-.35); float foot=saturate(1-h/FootH); float cav=saturate(1-Mask.r);
float low=foot*1.05-n*.8; c=lerp(c,c*Grime.rgb,smoothstep(.0,.05,low)*FootAmt);
c=lerp(c,c*EdgeMul+.012,saturate(Mask.g)*EdgeAmt*(1-foot*.6)*smoothstep(.12,.3,n2));
float l=TRI(M,Q/170.+.71).g; float lm=step(.05,l)*saturate(up+.35*side)*step(big,Lichen*lerp(1,zg.a,ZoneMoss)); c=lerp(c,lerp(LichA.rgb,LichB.rgb,step(.72,l))*lerp(.8,1.05,step(.2,frac(l*7))),lm*.85);
c*=lerp(CavTint.rgb,1,smoothstep(.10,.80,Mask.r)); c=lerp(c,Ink.rgb,saturate(Mask.a)*InkAmt);
float amt=saturate(moss*1.5)*Moss*lerp(.55,zs.a*1.35,ZoneMoss)*(foot*.80+up*.52+cav*.42*up+cav*.22+.10); float k=amt-n; float mk=smoothstep(0,.025,k); float3 mA=lerp(MossA.rgb,zg.rgb*.42,ZoneMoss),mB=lerp(MossB.rgb,zg.rgb*.80,ZoneMoss); float3 mc=lerp(mA,mB,smoothstep(.46,.52,n2)*smoothstep(.03,.10,k)); mc*=lerp(.55,1.,smoothstep(.1,.7,Mask.r))*lerp(.8,1.,saturate(N.z*.5+.7)); c=lerp(c,c*.62,smoothstep(-.045,-.02,k)*(1-mk)*step(.01,moss)); c=lerp(c,mc,mk);
float3 a=UnpackNormalMap(Texture2DSample(NT,NTSampler,p.yz)),b=UnpackNormalMap(Texture2DSample(NT,NTSampler,p.xz)),d=UnpackNormalMap(Texture2DSample(NT,NTSampler,p.xy));
float3 dN=float3(0,a.x,a.y)*w.x+float3(b.x,0,b.y)*w.y+float3(d.x,d.y,0)*w.z; NormalWS=normalize(N+dN*NStr); AO=lerp(.4,1,Mask.r); return c;
"""
def stone():
    m=new("M_BStone"); m.set_editor_property("tangent_space_normal",False)
    wp=ex(m,unreal.MaterialExpressionWorldPosition,-900,-700); lp=ex(m,unreal.MaterialExpressionTransformPosition,-700,-700,transform_source_type=unreal.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_WORLD,transform_type=unreal.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_LOCAL); MEL.connect_material_expressions(wp,"",lp,"")
    v=ex(m,unreal.MaterialExpressionVertexColor,-1100,-500); ap=ex(m,unreal.MaterialExpressionAppendVector,-900,-500); MEL.connect_material_expressions(v,"",ap,"A"); MEL.connect_material_expressions(v,"A",ap,"B")
    I=dict(WP=wp,LP=lp,VN=ex(m,unreal.MaterialExpressionVertexNormalWS,-900,-600),Mask=ap,UV=ex(m,unreal.MaterialExpressionTextureCoordinate,-900,-400,coordinate_index=0),Foot=ex(m,unreal.MaterialExpressionTextureCoordinate,-900,-330,coordinate_index=1),D=tx(m,"Diffuse",T("T_Marble_D"),0),ZoneUV=ex(m,unreal.MaterialExpressionTextureCoordinate,-900,-260,coordinate_index=2),ZS=tx(m,"ZoneStone",load("Textures/T_BStZ"),160),ZG=tx(m,"ZoneGreen",load("Textures/T_BStG"),180),NT=tx(m,"NormalTex",T("T_Marble_N"),60,"NORMAL"),M=tx(m,"MossTex",load("Textures/T_BSt_M"),120,"MASKS"))
    for i,(n,d) in enumerate(dict(Scale=420,Local=0,Grain=0,Streak=.8,FootH=.75,FootAmt=.7,EdgeAmt=1.,EdgeMul=1.32,Lichen=.62,Moss=1.,ZoneAmt=0,Zone1=.80,Pale=0,ZoneMoss=0,BigMid=.62,InkAmt=.75,NStr=.35).items()): I[n]=sc(m,n,d,200+i*50)
    for i,(n,d) in enumerate(dict(Tint=(.80,.75,.63,1),Grime=(.58,.52,.40,1),CavTint=(.42,.38,.40,1),Ink=(.030,.022,.018,1),MossA=(.070,.115,.022,1),MossB=(.150,.215,.045,1),LichA=(.60,.62,.46,1),LichB=(.58,.40,.10,1)).items()): I[n]=vc(m,n,d,820+i*70)
    c=custom(m,STONE,I,extra=[("NormalWS",CT.CMOT_FLOAT3),("AO",CT.CMOT_FLOAT1)]); [MEL.connect_material_property(c,a,b) for a,b in(("return",P.MP_BASE_COLOR),("NormalWS",P.MP_NORMAL),("AO",P.MP_AMBIENT_OCCLUSION))]
    MEL.connect_material_property(sc(m,"Roughness",.94,1500),"",P.MP_ROUGHNESS); MEL.connect_material_property(sc(m,"Specular",.10,1560),"",P.MP_SPECULAR); fin(m); return m
def inst(n,parent,s={},v={},t={}):
    p=f"{MD}/{n}"; i=unreal.load_asset(p) if EAL.does_asset_exist(p) else AT.create_asset(n,MD,unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew()); MEL.set_material_instance_parent(i,parent)
    for k,x in s.items(): MEL.set_material_instance_scalar_parameter_value(i,k,x)
    for k,x in v.items(): MEL.set_material_instance_vector_parameter_value(i,k,unreal.LinearColor(*x,1))
    for k,x in t.items(): MEL.set_material_instance_texture_parameter_value(i,k,T(x))
    EAL.save_loaded_asset(i); return i
POOL="""
float2 q=WP.xy/100.; float t=Time; float a=sin(q.x*3.1+sin(q.y*2.3+t*.7)*1.3+t*.5)+sin(q.y*3.7+sin(q.x*1.9-t*.6)*1.4-t*.4); float l=smoothstep(.16,.10,abs(a)); float b=smoothstep(.2,.3,sin(q.x*1.1+q.y*.8+t*.2)+sin(q.y*1.7-t*.3));
float3 c=lerp(Deep.rgb,Light.rgb,b); return lerp(c,Line.rgb,l*.55);
"""
def pool():
    m=new("M_BPool"); c=custom(m,POOL,dict(WP=ex(m,unreal.MaterialExpressionWorldPosition,-900,-100),Time=ex(m,unreal.MaterialExpressionTime,-900,0),Deep=vc(m,"Deep",(.012,.20,.20,1),100),Light=vc(m,"Light",(.03,.33,.31,1),180),Line=vc(m,"Line",(.42,.80,.70,1),260))); MEL.connect_material_property(c,"",P.MP_BASE_COLOR); MEL.connect_material_property(sc(m,"Roughness",.35,400),"",P.MP_ROUGHNESS); MEL.connect_material_property(sc(m,"Specular",.25,460),"",P.MP_SPECULAR); fin(m); return m
FL="""
float3 o=WP; float s=dot(Obj,float3(.013,.017,.007)); float h=saturate(1-Foot.y*1.); float k=sin(Time*11+s*7)*.6+sin(Time*17.3+s*3)*.4; return float3(k*h*h*1.1,sin(Time*13+s*5)*h*h*1.1,abs(k)*h*.8)*Foot.x;
"""
def flame():
    m=new("M_BFlame"); m.set_editor_property("shading_model",unreal.MaterialShadingModel.MSM_UNLIT); v=ex(m,unreal.MaterialExpressionVertexColor,-900,0); c=custom(m,"return lerp(float3(3.2,.75,.10),float3(4.2,2.6,.9),saturate(V.b));",dict(V=v)); MEL.connect_material_property(c,"",P.MP_EMISSIVE_COLOR); fin(m); return m
def coll(m,n,y=0):
    e=ex(m,unreal.MaterialExpressionCollectionParameter,-900,y); q=load("Materials/MPC_Barrow"); e.set_editor_property("collection",q); e.set_editor_property("parameter_name",n); return e
def cloth():
    """hangs and lifts with the slow gusts; Foot.x = how freely a point swings"""
    m=new("M_BCloth"); m.set_editor_property("two_sided",True); v=ex(m,unreal.MaterialExpressionVertexColor,-900,0); ft=ex(m,unreal.MaterialExpressionTextureCoordinate,-900,60,coordinate_index=1); wp=ex(m,unreal.MaterialExpressionWorldPosition,-900,120); ti=ex(m,unreal.MaterialExpressionTime,-900,180)
    c=custom(m,"float f=saturate(Foot.x*1.02); float3 c=Color.rgb*lerp(.62,1.08,smoothstep(.15,.95,V.r)); float b=step(.86,f)*step(f,.90)+step(.93,f)*step(f,.945); return lerp(c,Trim.rgb,saturate(b)*TrimAmt)*(.93+.14*step(.5,frac(f*9+.3*sin(f*31))));",dict(V=v,Foot=ft,Color=vc(m,"Color",(.05,.10,.30,1),240),Trim=vc(m,"Trim",(.55,.36,.10,1),320),TrimAmt=sc(m,"TrimAmt",1,400))); MEL.connect_material_property(c,"",P.MP_BASE_COLOR); MEL.connect_material_property(sc(m,"Roughness",1,460),"",P.MP_ROUGHNESS); MEL.connect_material_property(sc(m,"Specular",.05,500),"",P.MP_SPECULAR)
    w=custom(m,"float f=saturate(Foot.x); f*=f; float s=dot(WP,float3(.011,.013,.0)); float a=sin(Time*1.5+s)+.45*sin(Time*2.9+s*2.3+Foot.x*3); float l=sin(Time*3.4-Foot.x*6+s*3); return float3(a*22+l*5,cos(Time*1.1+s)*14+l*7,abs(a)*6)*f*Wind;",dict(Foot=ft,WP=wp,Time=ti,Wind=coll(m,"Wind",560)),y=500); MEL.connect_material_property(w,"",P.MP_WORLD_POSITION_OFFSET); fin(m); return m
def fire():
    m=new("M_BFire"); m.set_editor_property("shading_model",unreal.MaterialShadingModel.MSM_UNLIT); v=ex(m,unreal.MaterialExpressionVertexColor,-900,0); ft=ex(m,unreal.MaterialExpressionTextureCoordinate,-900,60,coordinate_index=1); ti=ex(m,unreal.MaterialExpressionTime,-900,180)
    c=custom(m,"float f=saturate(Foot.x+.12*sin(Time*7+V.b*40)); return f<.34?float3(5.2,3.4,1.2):(f<.68?float3(4.4,1.7,.28):float3(3.0,.62,.07));",dict(V=v,Foot=ft,Time=ti)); MEL.connect_material_property(c,"",P.MP_EMISSIVE_COLOR)
    w=custom(m,"float f=saturate(Foot.x); float s=V.b*47; float a=sin(Time*6.3+s)+.6*sin(Time*10.7+s*2.1-f*4); return float3(a*13,sin(Time*5.1+s*1.7-f*3)*13,(sin(Time*8.3+s)*.5+.3)*52)*f*f;",dict(V=v,Foot=ft,Time=ti),y=300); MEL.connect_material_property(w,"",P.MP_WORLD_POSITION_OFFSET); fin(m); return m
CL=cloth(); fire(); S=stone(); ZN=dict(ZoneAmt=1,ZoneMoss=1); W=dict(Grain=1,EdgeMul=1.35,Lichen=.35,NStr=.15,Streak=.3)
R=dict(Stone=inst("MI_BStone",S,ZN,dict(Tint=(1,1,1))),Pale=inst("MI_BPale",S,dict(ZN,Pale=.75,Moss=.8),dict(Tint=(1,1,1))),Old=inst("MI_BOld",S,dict(ZN,Scale=520,Moss=1.1,NStr=.6,BigMid=.36),dict(Tint=(.80,.80,.82)),dict(Diffuse="T_Relief_D",NormalTex="T_Relief_N")),
 Wood=inst("MI_BWood",S,W,dict(Tint=(.30,.185,.105),Grime=(.5,.5,.42))),Wood2=inst("MI_BWoodPale",S,W,dict(Tint=(.50,.36,.22),Grime=(.55,.5,.42))),
 Bronze=inst("MI_BBronze",S,dict(Lichen=0,Moss=.9,EdgeMul=1.7,FootAmt=.2,Streak=.6),dict(Tint=(.27,.165,.07),MossA=(.09,.23,.185),MossB=(.16,.36,.29),Grime=(.45,.75,.62))),
 Iron=inst("MI_BIron",S,dict(Lichen=0,Moss=.7,EdgeMul=1.6,Streak=.6),dict(Tint=(.095,.092,.095),MossA=(.13,.045,.016),MossB=(.20,.075,.025),Grime=(1.3,.75,.5))),
 Terra=inst("MI_BTerra",S,dict(Lichen=.5,Moss=.8),dict(Tint=(.62,.255,.125),LichA=(.62,.50,.38))),TerraDark=inst("MI_BTerraDark",S,dict(Lichen=.3,Moss=.6),dict(Tint=(.085,.06,.055))),
 Soil=inst("MI_BSoil",S,dict(Lichen=0,EdgeAmt=0),dict(Tint=(.115,.070,.042))),Gild=inst("MI_BGild",S,dict(Lichen=0,Moss=.45,EdgeMul=1.45,Streak=.7,InkAmt=.9,NStr=.1),dict(Tint=(.80,.50,.135),Grime=(.55,.42,.3),CavTint=(.35,.22,.15))),
 Wax=inst("MI_BWax",S,dict(Lichen=0,Moss=0,Streak=.2,FootAmt=0),dict(Tint=(.98,.85,.62))),Straw=inst("MI_BStraw",S,dict(W,Lichen=0,Moss=.6),dict(Tint=(.74,.52,.22))),Rope=inst("MI_BRope",S,dict(W,Lichen=0,Moss=.4),dict(Tint=(.55,.42,.26))),
 Red=inst("MI_BRed",S,dict(Lichen=0,Moss=.3,FootAmt=.3),dict(Tint=(.62,.085,.045))),Leaf=inst("MI_BLeaf",S,dict(Lichen=0,Moss=0),dict(Tint=(.16,.27,.07))),Blue=inst("MI_BBlue",S,dict(Lichen=.3,Moss=.6,FootAmt=.4),dict(Tint=(.085,.24,.33))),Ochre=inst("MI_BOchre",S,dict(Lichen=.3,Moss=.6,FootAmt=.4),dict(Tint=(.78,.47,.14))),
 Tooth=inst("MI_BTooth",S,dict(ZN,ZoneMoss=1,ZoneAmt=0,Scale=520,Moss=.8,EdgeMul=1.15),dict(Tint=(1.05,.93,.70),Grime=(.55,.44,.26))),Must=inst("MI_BMust",S,dict(Lichen=0,Moss=0,FootAmt=0,Streak=0),dict(Tint=(.24,.035,.12))),
 Brick=inst("MI_BBrick",S,dict(ZN,Moss=.55,Lichen=.12,EdgeMul=1.2,Scale=360),dict(Tint=(1.05,.98,.95))),Slate=inst("MI_BSlate",S,dict(Moss=1,Lichen=.7),dict(Tint=(.21,.235,.28))),ClothA=inst("MI_BClothA",CL,{},dict(Color=(.045,.085,.26),Trim=(.60,.42,.13))),ClothB=inst("MI_BClothB",CL,dict(TrimAmt=0),dict(Color=(.70,.62,.47))),
 Jade=inst("MI_BJade",S,dict(Lichen=0,Moss=.5,EdgeMul=1.5),dict(Tint=(.13,.42,.33))),Glaze=inst("MI_BGlaze",S,dict(Lichen=0,Moss=.35,EdgeMul=1.55,FootAmt=.35),dict(Tint=(.035,.125,.36))),Fish=inst("MI_BFish",S,dict(Lichen=0,Moss=.3,FootAmt=.35),dict(Tint=(1.05,1.02,.92))),Soot=inst("MI_BSoot",S,dict(Lichen=0,Moss=.5),dict(Tint=(.21,.095,.06))),PaintRed=inst("MI_BPaintRed",S,dict(Lichen=0,Moss=.5,Streak=1),dict(Tint=(.62,.075,.04))),
 GWood=inst("MI_BGWood",S,dict(W,Local=1),dict(Tint=(.27,.165,.095))),GStone=inst("MI_BGStone",S,dict(ZN,Local=1,Moss=.8),dict(Tint=(1,1,1))),GIron=inst("MI_BGIron",S,dict(Local=1,Lichen=0,Moss=.6,EdgeMul=1.6),dict(Tint=(.095,.092,.095),MossA=(.13,.045,.016),MossB=(.20,.075,.025))),GBronze=inst("MI_BGBronze",S,dict(Local=1,Lichen=0,Moss=.9,EdgeMul=1.7,FootAmt=.2),dict(Tint=(.27,.165,.07),MossA=(.09,.23,.185),MossB=(.16,.36,.29),Grime=(.45,.75,.62))))
pool(); flame(); print("stone materials ready",len(R))
