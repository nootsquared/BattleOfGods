"""Landmark materials. M_LmMove: the stone shader plus turning (wheel) and hanging (bells, ropes, lanterns). M_LmCloth: painted cloth, sways. M_LmCrystal, M_LmPour. Instances MI_Lm_*."""
import sys; sys.path[:0]=[r"C:\BattleOfGods\Art\map",r"C:\BattleOfGods\Art\scripts"]; from ue_b import *
src=open(r"C:\BattleOfGods\Art\map\lma_kit.py").read(); exec(src); MPC=load("Materials/MPC_Barrow")
def mpc(m,n,y): return ex(m,unreal.MaterialExpressionCollectionParameter,-1100,y,collection=MPC,parameter_name=n)
WPX=lambda m: ex(m,unreal.MaterialExpressionWorldPosition,-1100,-700,world_position_shader_offset=unreal.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS)
def mpo(m,v): m.set_editor_property("max_world_position_offset_displacement",float(v))
MOVE="""
float3 p=WP; float a=Time*Spin; float2 q=p.xz-Pivot.xz; float s=sin(a),c=cos(a); float2 r=float2(q.x*c-q.y*s,q.x*s+q.y*c); float3 o=float3(r.x-q.x,0,r.y-q.y)*step(.0001,abs(Spin));
float h=saturate((Foot.y-1)/2)*200; float ph=dot(p,float3(.0031,.0047,0)); float w=(sin(Time*1.35+ph)*.6+sin(Time*2.1+ph*1.7+.8)*.4)*Hang*(.35+.65*Wind); o+=float3(w,w*.55+.4*Hang*sin(Time*.9+ph*2.),0)*h; return o;
"""
def move(name="M_LmMove",moving=True):
    m=new(name); m.set_editor_property("tangent_space_normal",False); wp=WPX(m); t=ex(m,unreal.MaterialExpressionTime,-1100,-800); sp=sc(m,"Spin",0,2000); foot=ex(m,unreal.MaterialExpressionTextureCoordinate,-900,-330,coordinate_index=1); piv=vc(m,"Pivot",(0,0,0,1),2100)
    vn=ex(m,unreal.MaterialExpressionVertexNormalWS,-1100,-600); rn=custom(m,"float a=Time*Spin; float s=sin(a),c=cos(a); return float3(N.x*c-N.z*s,N.y,N.x*s+N.z*c);",dict(N=vn,Time=t,Spin=sp)); v=ex(m,unreal.MaterialExpressionVertexColor,-1100,-500); ap=ex(m,unreal.MaterialExpressionAppendVector,-900,-500); MEL.connect_material_expressions(v,"",ap,"A"); MEL.connect_material_expressions(v,"A",ap,"B")
    lp=custom(m,"return WP-Pivot;",dict(WP=wp,Pivot=piv))
    I=dict(WP=wp,LP=lp,VN=vn,Mask=ap,UV=ex(m,unreal.MaterialExpressionTextureCoordinate,-900,-400,coordinate_index=0),Foot=custom(m,"return float3(F.x,1-max(0,1-F.y)-1.*Hanging,0);",dict(F=foot,Hanging=sc(m,"Hanging",0,2200))),D=tx(m,"Diffuse",T("T_Marble_D"),0),NT=tx(m,"NormalTex",T("T_Marble_N"),60,"NORMAL"),M=tx(m,"MossTex",load("Textures/T_BSt_M"),120,"MASKS"))
    for i,(n,d) in enumerate(dict(Scale=420,Local=0,Grain=0,Streak=.8,FootH=.75,FootAmt=0,EdgeAmt=1.,EdgeMul=1.32,Lichen=0,Moss=1.,InkAmt=.75,NStr=.15).items()): I[n]=sc(m,n,d,200+i*50)
    for i,(n,d) in enumerate(dict(Tint=(.80,.75,.63,1),Grime=(.58,.52,.40,1),CavTint=(.42,.38,.40,1),Ink=(.030,.022,.018,1),MossA=(.070,.115,.022,1),MossB=(.150,.215,.045,1),LichA=(.60,.62,.46,1),LichB=(.58,.40,.10,1)).items()): I[n]=vc(m,n,d,820+i*70)
    c=custom(m,STONE,I,extra=[("NormalWS",CT.CMOT_FLOAT3),("AO",CT.CMOT_FLOAT1)]); MEL.connect_material_property(c,"return",P.MP_BASE_COLOR); MEL.connect_material_property(rn,"",P.MP_NORMAL); MEL.connect_material_property(c,"AO",P.MP_AMBIENT_OCCLUSION)
    if moving: o=custom(m,MOVE,dict(WP=wp,Time=t,Spin=sp,Pivot=piv,Foot=foot,Hang=sc(m,"Hang",0,2300),Wind=mpc(m,"Wind",2400))); MEL.connect_material_property(o,"",P.MP_WORLD_POSITION_OFFSET); mpo(m,900)
    MEL.connect_material_property(sc(m,"Roughness",.94,1500),"",P.MP_ROUGHNESS); MEL.connect_material_property(sc(m,"Specular",.08,1560),"",P.MP_SPECULAR); fin(m); return m
CLOTH="""
float3 c=VC.rgb*VC.rgb; float n=Texture2DSample(M,MSampler,UV*float2(.31,.27)+.13).r; float n2=Texture2DSample(M,MSampler,UV*float2(.9,.12)).b; c*=lerp(.90,1.06,smoothstep(.42,.52,n)); c*=lerp(.94,1,smoothstep(.3,.4,n2)); c=lerp(c*float3(.50,.42,.46),c,smoothstep(.25,.75,VC.a)); return c;
"""
SWAY="""
float R=U1.x*300; float ph=U1.y*6.283; float2 D=float2(.82,.57); float al=dot(WP.xy,D); float g=.5+.5*sin(al*.0024-Time*2.05+sin(dot(WP.xy,float2(-.57,.82))*.0013)*1.6); g=.25+.75*g*g*(3-2*g);
float w1=sin(Time*(2.3+.5*frac(U1.y*7.1))+ph-R*.028), w2=sin(Time*4.9+ph*2.3-R*.055+WP.z*.012); float2 Q=float2(-.57,.82); float2 o=D*R*(Push*(.35+.65*g)*Wind+w1*.16*Wind+w2*.05*g)+Q*R*(w2*.13+w1*.07)*Wind; float l=length(o); return float3(o,Lift*l*.45*(1+.4*w1)-l*l/max(R*2.2,1)*(1-Lift));
"""
def cloth():
    m=new("M_LmCloth"); m.set_editor_property("two_sided",True); v=ex(m,unreal.MaterialExpressionVertexColor,-1100,-500); ap=ex(m,unreal.MaterialExpressionAppendVector,-900,-500); MEL.connect_material_expressions(v,"",ap,"A"); MEL.connect_material_expressions(v,"A",ap,"B")
    c=custom(m,CLOTH,dict(VC=ap,UV=ex(m,unreal.MaterialExpressionTextureCoordinate,-900,-400,coordinate_index=0),M=tx(m,"MossTex",load("Textures/T_BSt_M"),120,"MASKS"))); MEL.connect_material_property(c,"",P.MP_BASE_COLOR)
    e=ex(m,unreal.MaterialExpressionMultiply,-200,500); MEL.connect_material_expressions(c,"",e,"A"); MEL.connect_material_expressions(sc(m,"Glow",0,600),"",e,"B"); MEL.connect_material_property(e,"",P.MP_EMISSIVE_COLOR)
    o=custom(m,SWAY,dict(WP=WPX(m),U1=ex(m,unreal.MaterialExpressionTextureCoordinate,-900,-330,coordinate_index=1),Time=ex(m,unreal.MaterialExpressionTime,-1100,-800),Wind=mpc(m,"Wind",700),Push=sc(m,"Push",.45,760),Lift=sc(m,"Lift",0,820))); MEL.connect_material_property(o,"",P.MP_WORLD_POSITION_OFFSET)
    MEL.connect_material_property(sc(m,"Roughness",1.,1500),"",P.MP_ROUGHNESS); MEL.connect_material_property(sc(m,"Specular",0.,1560),"",P.MP_SPECULAR); mpo(m,260); fin(m); return m
CRY="""
float3 N=normalize(VN); float3 V=normalize(CP-WP); float f=saturate(dot(N,V)); float t=VC.r; float k=VC.b; float pul=.88+.12*sin(Time*.9+WP.x*.004+WP.y*.003); float fac=frac(dot(N,float3(3.1,5.7,2.3))*1.7+k*3.); 
float3 c=lerp(float3(.16,.008,.012),float3(.62,.035,.03),smoothstep(.0,.75,t)); c=lerp(c,float3(1.0,.20,.10),step(.72,fac)*.55*smoothstep(.2,.8,t)); c=lerp(c,float3(1.05,.42,.26),smoothstep(.45,.30,f)*step(.35,t)*.55); c=lerp(c,c*.30,VC.a); Em=c*pul*Glow*lerp(.25,1.,t); return c*.55;
"""
def crystal():
    m=new("M_LmCrystal"); m.set_editor_property("tangent_space_normal",False); v=ex(m,unreal.MaterialExpressionVertexColor,-1100,-500); ap=ex(m,unreal.MaterialExpressionAppendVector,-900,-500); MEL.connect_material_expressions(v,"",ap,"A"); MEL.connect_material_expressions(v,"A",ap,"B"); vn=ex(m,unreal.MaterialExpressionVertexNormalWS,-1100,-600)
    c=custom(m,CRY,dict(VN=vn,CP=ex(m,unreal.MaterialExpressionCameraPositionWS,-1100,-650),WP=ex(m,unreal.MaterialExpressionWorldPosition,-1100,-700),VC=ap,Time=ex(m,unreal.MaterialExpressionTime,-1100,-800),Glow=sc(m,"Glow",1.5,600)),extra=[("Em",CT.CMOT_FLOAT3)]); MEL.connect_material_property(c,"return",P.MP_BASE_COLOR); MEL.connect_material_property(c,"Em",P.MP_EMISSIVE_COLOR); MEL.connect_material_property(vn,"",P.MP_NORMAL)
    MEL.connect_material_property(sc(m,"Roughness",.7,1500),"",P.MP_ROUGHNESS); MEL.connect_material_property(sc(m,"Specular",.1,1560),"",P.MP_SPECULAR); fin(m); return m
POUR="""
float u=UV.x, v=1-UV.y; float a=Texture2DSample(M,MSampler,float2(u*.55+.1,v*.16-Time*.42)).r; float b=Texture2DSample(M,MSampler,float2(u*1.3+.4,v*.30-Time*.62)).r; float3 c=lerp(float3(.10,.40,.42),float3(.30,.66,.62),smoothstep(.47,.50,a)); c=lerp(c,float3(.86,.95,.90),smoothstep(.55,.575,b*.6+a*.4+VC.r*.12)); return c;
"""
def pour():
    m=new("M_LmPour"); m.set_editor_property("two_sided",True); c=custom(m,POUR,dict(UV=ex(m,unreal.MaterialExpressionTextureCoordinate,-900,-400),Time=ex(m,unreal.MaterialExpressionTime,-900,-300),VC=ex(m,unreal.MaterialExpressionVertexColor,-900,-200),M=tx(m,"MossTex",load("Textures/T_BSt_M"),120,"MASKS"))); MEL.connect_material_property(c,"",P.MP_BASE_COLOR); e=ex(m,unreal.MaterialExpressionMultiply,-200,500); MEL.connect_material_expressions(c,"",e,"A"); MEL.connect_material_expressions(sc(m,"Glow",.10,600),"",e,"B"); MEL.connect_material_property(e,"",P.MP_EMISSIVE_COLOR)
    MEL.connect_material_property(sc(m,"Roughness",.6,1500),"",P.MP_ROUGHNESS); MEL.connect_material_property(sc(m,"Specular",.1,1560),"",P.MP_SPECULAR); fin(m)
S=move("M_LmHard",False); V_=move(); C_=cloth(); crystal(); pour(); W=dict(Grain=1,EdgeMul=1.35,Lichen=0,NStr=.12,Streak=.35,Moss=.6)
BR=dict(Lichen=0,Moss=.8,EdgeMul=1.7,Streak=.6); BRV=dict(Tint=(.34,.20,.075),MossA=(.09,.23,.185),MossB=(.16,.36,.29),Grime=(.45,.75,.62))
exec(open(r"C:\BattleOfGods\Art\map\lma_tints.py").read())
print("landmark materials ready")
