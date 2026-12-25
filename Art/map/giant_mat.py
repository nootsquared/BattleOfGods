from ue_b import *
P=unreal.MaterialProperty; CT=unreal.CustomMaterialOutputType; MD=D+"/Materials"; ST=unreal.MaterialSamplerType
def new(n):
    p=f"{MD}/{n}"; m=unreal.load_asset(p) if EAL.does_asset_exist(p) else AT.create_asset(n,MD,unreal.Material,unreal.MaterialFactoryNew()); MEL.delete_all_material_expressions(m); return m
def ex(m,c,x=-600,y=0,**k):
    e=MEL.create_material_expression(m,c,x,y); [e.set_editor_property(a,b) for a,b in k.items()]; return e
def custom(m,code,ins,out=CT.CMOT_FLOAT3,extra=(),y=0):
    c=ex(m,unreal.MaterialExpressionCustom,-300,y,code=code,output_type=out); L=[]
    for n in ins: i=unreal.CustomInput(); i.set_editor_property("input_name",n); L.append(i)
    c.set_editor_property("inputs",L); O=[]
    for n,t in extra: o=unreal.CustomOutput(); o.set_editor_property("output_name",n); o.set_editor_property("output_type",t); O.append(o)
    c.set_editor_property("additional_outputs",O)
    for n,s in ins.items(): e,p=s if isinstance(s,tuple) else (s,""); assert MEL.connect_material_expressions(e,p,c,n),n
    return c
def sc(m,n,v,y=0): return ex(m,unreal.MaterialExpressionScalarParameter,-900,y,parameter_name=n,default_value=v)
def vc(m,n,v,y=0): return ex(m,unreal.MaterialExpressionVectorParameter,-900,y,parameter_name=n,default_value=unreal.LinearColor(*v))
def mpc(m,n,y=0): return ex(m,unreal.MaterialExpressionCollectionParameter,-900,y,collection=load("Materials/MPC_Barrow"),parameter_name=n)
def col(m):
    v=ex(m,unreal.MaterialExpressionVertexColor,-1100,-500); a=ex(m,unreal.MaterialExpressionAppendVector,-900,-500); MEL.connect_material_expressions(v,"",a,"A"); MEL.connect_material_expressions(v,"A",a,"B"); return a
def fin(m,wpo=0):
    m.set_editor_property("used_with_nanite",True); m.set_editor_property("used_with_instanced_static_meshes",True)
    if wpo: m.set_editor_property("max_world_position_offset_displacement",wpo)
    MEL.recompile_material(m); EAL.save_loaded_asset(m)
def inst(n,parent,s={},v={},sw={}):
    p=f"{MD}/{n}"; i=unreal.load_asset(p) if EAL.does_asset_exist(p) else AT.create_asset(n,MD,unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew()); MEL.set_material_instance_parent(i,parent)
    for k,x in s.items(): MEL.set_material_instance_scalar_parameter_value(i,k,x)
    for k,x in v.items(): MEL.set_material_instance_vector_parameter_value(i,k,unreal.LinearColor(*x))
    for k,x in sw.items(): MEL.set_material_instance_static_switch_parameter_value(i,k,x)
    MEL.update_material_instance(i); EAL.save_loaded_asset(i); return i
N3="""struct G { float h(float3 p){ p=frac(p*float3(.1031,.1030,.0973)); p+=dot(p,p.yxz+33.33); return frac((p.x+p.y)*p.z*5.31); }
 float n(float3 p){ float3 i=floor(p),f=p-i; f=f*f*(3-2*f); return lerp(lerp(lerp(h(i),h(i+float3(1,0,0)),f.x),lerp(h(i+float3(0,1,0)),h(i+float3(1,1,0)),f.x),f.y),lerp(lerp(h(i+float3(0,0,1)),h(i+float3(1,0,1)),f.x),lerp(h(i+float3(0,1,1)),h(i+float3(1,1,1)),f.x),f.y),f.z); }
 float b(float3 p,int o){ float a=.5,s=0; for(int i=0;i<o;i++){ s+=a*n(p); p=p*2.03+17.1; a*=.5; } return s/(1-exp2(-o))*.94; } }; G g;
"""
SKIN=N3+"""
float3 N=normalize(VN); float3 p=WP/100; float dist=length(WP-CP)/100, near=saturate(1.25-dist/40); float big=g.b(p*.11+3,3), mid=g.b(p*.42+9,3), fine=g.b(p*2.4,2);
float cav=1-Mask.r, up=N.z;
// the stone: warm pale skin in two clear tones, worn paler where weather and hands reach it
float3 c=lerp(Low.rgb,Base.rgb,smoothstep(.44,.49,big*.55+mid*.45+(Mask.r-.6)*.12)); c=lerp(c,High.rgb,smoothstep(.53,.57,mid*.6+big*.4+Mask.g*.25)*.75); c*=lerp(.96,1.03,step(.5,fine));
c=lerp(c,High.rgb*1.10,saturate(Mask.g*1.3)*.55);
// rain has drawn long stains down him, under every ledge
float st=g.b(float3(p.x*1.5,p.y*1.5,p.z*.10)+5,3); float drip=smoothstep(.52,.57,st+(big-.5)*.3)*saturate(1.15-abs(up)*1.5); c=lerp(c,Stain.rgb,drip*.50*Stains);
// cracks: a few long ones with a pale lip, hair-thin ones only up close
float ck=abs(g.b(p*.30+13,4)-.5); float cr=smoothstep(.0085,.0035,ck); c=lerp(c,High.rgb*1.05,smoothstep(.022,.010,ck)*(1-cr)*.45*near); c=lerp(c,Ink.rgb,cr*.75*saturate(near+.25)); float c2=smoothstep(.007,.0025,abs(g.b(p*1.15+41,3)-.48))*step(.5,mid); c=lerp(c,Low.rgb*.55,c2*.6*near);
c=lerp(c,Ink.rgb,saturate(Mask.a*1.1-.12)*.62); c*=lerp(float3(.58,.52,.56),1,smoothstep(.10,.62,Mask.r));
// lichen: flat round blots, ochre and pale grey
float3 q=p*1.7; float3 i0=floor(q); float bd=9,id=0; for(int z=0;z<=1;z++) for(int y=0;y<=1;y++) for(int x=0;x<=1;x++){ float3 k=i0+float3(x,y,z)-step(frac(q),.5)*1; float3 o=k+float3(g.h(k+1.7),g.h(k+5.1),g.h(k+8.3)); float d=length(q-o)-(.10+.26*g.h(k+2.9)); if(d<bd){ bd=d; id=g.h(k+11.3);} }
float li=smoothstep(.02,-.02,bd+(fine-.5)*.30)*step(.62,id)*smoothstep(.50,.56,mid*.5+big*.5+up*.06)*(1-Mask.a); c=lerp(c,id>.84?float3(.40,.29,.085):float3(.37,.37,.29),li*.72*Lichen);
// moss sits where rain rests: on what faces the sky and in the hollows
float m=up*.62+cav*.55+(big-.5)*1.25+(mid-.5)*.9+(fine-.5)*.42+Moss; float ms=smoothstep(.60,.635,m); float3 mc=lerp(float3(.050,.086,.028),float3(.098,.145,.042),smoothstep(.45,.5,fine*.5+mid*.5)); mc=lerp(mc,float3(.155,.190,.055),smoothstep(.64,.70,m-(fine-.5)*.3)*smoothstep(.5,.55,fine)*.6); c=lerp(c,Low.rgb*.55,smoothstep(.55,.60,m)*(1-ms)*.45); c=lerp(c,mc,ms);
float3 w=pow(abs(N),4); w/=w.x+w.y+w.z; float3 u=p/2.7; float3 nx=UnpackNormalMap(NT.Sample(NTSampler,u.yz)),ny=UnpackNormalMap(NT.Sample(NTSampler,u.xz)),nz=UnpackNormalMap(NT.Sample(NTSampler,u.xy)); NormalWS=normalize(N+(float3(0,nx.x,nx.y)*w.x+float3(ny.x,0,ny.y)*w.y+float3(nz.x,nz.y,0)*w.z)*lerp(.16,.34,ms)); AO=lerp(.45,1,Mask.r); return c;
"""
def skin():
    m=new("M_GSkin"); m.set_editor_property("tangent_space_normal",False); M=col(m); vn=ex(m,unreal.MaterialExpressionVertexNormalWS)
    I=dict(WP=ex(m,unreal.MaterialExpressionWorldPosition,world_position_shader_offset=unreal.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS),VN=vn,CP=ex(m,unreal.MaterialExpressionCameraPositionWS),Mask=M,NT=ex(m,unreal.MaterialExpressionTextureObjectParameter,-900,100,parameter_name="NormalTex",texture=unreal.load_asset("/Game/Colosseum/Textures/T_Marble_N"),sampler_type=ST.SAMPLERTYPE_NORMAL))
    for i,(n,v) in enumerate(dict(Base=(.43,.375,.285,1),Low=(.31,.27,.21,1),High=(.55,.49,.385,1),Stain=(.17,.155,.115,1),Ink=(.050,.040,.032,1)).items()): I[n]=vc(m,n,v,200+i*70)
    for i,(n,v) in enumerate(dict(Moss=0.,Lichen=1.,Stains=1.).items()): I[n]=sc(m,n,v,600+i*60)
    c=custom(m,SKIN,I,extra=[("NormalWS",CT.CMOT_FLOAT3),("AO",CT.CMOT_FLOAT1)]); MEL.connect_material_property(c,"return",P.MP_BASE_COLOR); MEL.connect_material_property(c,"NormalWS",P.MP_NORMAL); MEL.connect_material_property(c,"AO",P.MP_AMBIENT_OCCLUSION)
    MEL.connect_material_property(sc(m,"Roughness",.96,900),"",P.MP_ROUGHNESS); MEL.connect_material_property(sc(m,"Specular",.08,960),"",P.MP_SPECULAR)
    w=custom(m,"return (float3(0,0,1)*.7+N*.5)*Mask.b*(Chest-.5)*2*Rise;",dict(N=vn,Mask=M,Chest=mpc(m,"Chest",1100),Rise=sc(m,"Rise",5.,1160)),y=900); MEL.connect_material_property(w,"",P.MP_WORLD_POSITION_OFFSET); fin(m,8.); return m
WAKE=N3+"""
float3 N=normalize(VN); float3 l=LP/100; float k=saturate(Sec>.5?WB:WA); float h=saturate(l.z/4.7); float mid=g.b(l*1.3+4,3), fine=g.b(l*6.5,2);
float ck=min(abs(g.b(l*.95+13,3)-.5),abs(g.b(l*1.9+3,3)-.5)*.62); float crack=smoothstep(.020,.007,ck); float front=k*1.35; float lit=smoothstep(.0,.10,front-h-(mid-.5)*.25);                   // how far up the light has run
float open=smoothstep(.42,.52,k*1.45-h*.45-(mid-.5)*.5-abs(ck)*2.2);                                                                                         // the grey skin gone, marble and gold beneath
float3 grey=lerp(float3(.150,.148,.142),float3(.245,.238,.222),smoothstep(.45,.5,mid+(Mask.r-.6)*.2)); grey=lerp(grey,float3(.33,.32,.30),saturate(Mask.g*1.2)*.6); grey=lerp(grey,float3(.035,.032,.034),crack*.85); float ms=smoothstep(.62,.66,N.z*.55+(1-Mask.r)*.55+(mid-.5)*1.1+(fine-.5)*.4); grey=lerp(grey,lerp(float3(.050,.086,.028),float3(.098,.145,.042),step(.5,fine)),ms*(1-lit));
float3 marble=lerp(float3(.60,.55,.46),float3(.80,.76,.67),smoothstep(.42,.5,mid+(Mask.r-.6)*.3)); float3 V=normalize(Cam); float t=reflect(-V,N).z*.5+.5; float3 gold=lerp(float3(.48,.23,.04),float3(.82,.47,.09),smoothstep(.40,.42,t)); gold=lerp(gold,float3(1,.80,.34),smoothstep(.74,.76,t)); float gm=step(.5,Mask.b); marble=lerp(marble,gold,gm); marble=lerp(marble,gold,smoothstep(.013,.006,ck)*(1-gm)*.85);
float3 c=lerp(grey,marble,open); c*=lerp(float3(.45,.40,.46),1,smoothstep(.10,.75,Mask.r)); c=lerp(c,float3(.03,.02,.02),saturate(Mask.a*1.1-.1)*.7);
float edge=smoothstep(.16,.0,abs(front-h-(mid-.5)*.25)); float busy=saturate(k*12)*saturate((1-k)*6+.0); Em=float3(1,.56,.13)*(crack*lit*(1-open)*7+crack*edge*busy*8+smoothstep(.34,.42,k*1.45-h*.45-(mid-.5)*.5-abs(ck)*2.2)*(1-open)*busy*3)+marble*open*(.06+gm*.10); return c;
"""
def wake():
    m=new("M_Wake"); M=col(m); I=dict(LP=ex(m,unreal.MaterialExpressionLocalPosition),VN=ex(m,unreal.MaterialExpressionVertexNormalWS),Cam=ex(m,unreal.MaterialExpressionCameraVectorWS),Mask=M)
    s=ex(m,unreal.MaterialExpressionStaticSwitchParameter,-700,300,parameter_name="Second",default_value=False); a,b=mpc(m,"WakeA",300),mpc(m,"WakeB",360); MEL.connect_material_expressions(b,"",s,"True"); MEL.connect_material_expressions(a,"",s,"False"); z=ex(m,unreal.MaterialExpressionConstant,-700,420,r=0.); I.update(WA=s,WB=z,Sec=z)
    c=custom(m,WAKE,I,extra=[("Em",CT.CMOT_FLOAT3)]); MEL.connect_material_property(c,"return",P.MP_BASE_COLOR); MEL.connect_material_property(c,"Em",P.MP_EMISSIVE_COLOR); MEL.connect_material_property(sc(m,"Roughness",.92,600),"",P.MP_ROUGHNESS); MEL.connect_material_property(sc(m,"Specular",.10,660),"",P.MP_SPECULAR); fin(m); return m
HEART=N3+"""
float3 N=normalize(VN); float3 l=LP/100; float t=frac(Time/3.1); float beat=exp(-pow((t-.10)/.055,2))+.62*exp(-pow((t-.26)/.075,2)); float mid=g.b(l*1.3+4,3), fine=g.b(l*7,2);
float3 V=normalize(Cam); float r=reflect(-V,N).z*.5+.5; float3 c=lerp(float3(.105,.008,.012),float3(.235,.020,.022),smoothstep(.44,.49,mid+(Mask.r-.6)*.25+N.z*.05)); c=lerp(c,float3(.46,.055,.045),smoothstep(.76,.775,r)*.8); c=lerp(c,float3(.40,.05,.04),saturate(Mask.g)*.5);
float ck=min(abs(g.b(l*.85+13,3)-.5),abs(g.b(l*1.7+3,3)-.5)*.65); float cr=smoothstep(.020,.009,ck), lip=smoothstep(.040,.020,ck)*(1-cr); c=lerp(c,float3(.05,.004,.006),lip*.8); c=lerp(c,float3(.90,.50,.10),cr); c*=lerp(float3(.45,.35,.5),1,smoothstep(.1,.6,Mask.r)); c=lerp(c,float3(.025,.004,.008),saturate(Mask.a*1.1-.1)*.7*(1-cr));
Em=float3(1.,.42,.07)*cr*(.35+2.6*beat)+float3(.30,.02,.015)*beat*(.25+.75*smoothstep(.10,.02,ck))*Glow; return c;
"""
def heart():
    m=new("M_GHeart"); M=col(m); vn=ex(m,unreal.MaterialExpressionVertexNormalWS); tm=ex(m,unreal.MaterialExpressionTime); lp=ex(m,unreal.MaterialExpressionLocalPosition)
    c=custom(m,HEART,dict(LP=lp,VN=vn,Cam=ex(m,unreal.MaterialExpressionCameraVectorWS),Mask=M,Time=tm,Glow=sc(m,"Glow",.5,300)),extra=[("Em",CT.CMOT_FLOAT3)]); MEL.connect_material_property(c,"return",P.MP_BASE_COLOR); MEL.connect_material_property(c,"Em",P.MP_EMISSIVE_COLOR); MEL.connect_material_property(sc(m,"Roughness",.75,600),"",P.MP_ROUGHNESS); MEL.connect_material_property(sc(m,"Specular",.15,660),"",P.MP_SPECULAR)
    w=custom(m,"float t=frac(Time/3.1); float a=exp(-pow((t-.10)/.055,2)), b=exp(-pow((t-.26)/.075,2)); float3 l=LP/100; return LP*(a*.045*smoothstep(1.5,-2.,l.z)+b*.05*smoothstep(-1.,2.,l.z)-.012);",dict(LP=lp,Time=tm),y=900); MEL.connect_material_property(w,"",P.MP_WORLD_POSITION_OFFSET); fin(m,20.); return m
GOLDT=N3+"""
float3 N=normalize(VN), V=normalize(Cam); float r=reflect(-V,N).z*.5+.5; float run=frac(WP.z/210+Time*.16+g.n(WP/240)*.5); float glint=smoothstep(.06,.0,abs(run-.5))*.9; float3 c=lerp(A.rgb,B.rgb,smoothstep(.42,.44,r+glint*.3)); c=lerp(c,Hi.rgb,saturate(smoothstep(.70,.72,r)+glint*Flow)); c*=lerp(float3(.5,.3,.25),1,smoothstep(.1,.6,Mask.r)); Em=c*Glow+Hi.rgb*glint*Flow*.6; return c;
"""
def goldt():
    m=new("M_GGold"); M=col(m); I=dict(WP=ex(m,unreal.MaterialExpressionWorldPosition),VN=ex(m,unreal.MaterialExpressionVertexNormalWS),Cam=ex(m,unreal.MaterialExpressionCameraVectorWS),Mask=M,Time=ex(m,unreal.MaterialExpressionTime))
    for i,(n,v) in enumerate(dict(A=(.48,.23,.04,1),B=(.84,.48,.09,1),Hi=(1,.82,.36,1)).items()): I[n]=vc(m,n,v,200+i*70)
    for i,(n,v) in enumerate(dict(Flow=1.,Glow=.12).items()): I[n]=sc(m,n,v,500+i*60)
    c=custom(m,GOLDT,I,extra=[("Em",CT.CMOT_FLOAT3)]); MEL.connect_material_property(c,"return",P.MP_BASE_COLOR); MEL.connect_material_property(c,"Em",P.MP_EMISSIVE_COLOR); MEL.connect_material_property(sc(m,"Roughness",.55,900),"",P.MP_ROUGHNESS); MEL.connect_material_property(sc(m,"Specular",.3,960),"",P.MP_SPECULAR); fin(m); return m
def build():
    heart(); q=goldt(); inst("MI_GTear",q); inst("MI_GGold",q,dict(Flow=0.,Glow=.08)); inst("MI_GRuby",q,dict(Flow=0.,Glow=.25),dict(A=(.16,.006,.012,1),B=(.42,.018,.026,1),Hi=(1.,.30,.24,1)))
    s=skin(); inst("MI_GSkin",s,dict(Moss=.0)); inst("MI_GBone",s,dict(Moss=-.10,Stains=.7,Lichen=.7),dict(Base=(.53,.47,.355,1),Low=(.40,.345,.255,1),High=(.67,.61,.48,1))); inst("MI_GPlinth",s,dict(Moss=.04,Rise=0.),dict(Base=(.33,.315,.28,1),Low=(.24,.23,.21,1),High=(.44,.42,.37,1)))
    inst("MI_GRoot",s,dict(Moss=-.02,Lichen=0.,Stains=.3,Rise=0.),dict(Base=(.120,.078,.048,1),Low=(.066,.042,.028,1),High=(.205,.140,.085,1))); inst("MI_GTongue",s,dict(Moss=-.12,Lichen=0.,Rise=0.),dict(Base=(.33,.150,.120,1),Low=(.235,.092,.080,1),High=(.45,.235,.185,1)))
    w=wake(); inst("MI_WakeA",w); inst("MI_WakeB",w,sw=dict(Second=True)); print("giant materials ok")
