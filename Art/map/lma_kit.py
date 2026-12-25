# editor-side helpers
P=unreal.MaterialProperty; CT=unreal.CustomMaterialOutputType; MD=D+"/Materials"; CO="/Game/Colosseum"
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
c*=Tint.rgb*lerp(.80,1.16,Mask.b);
float n=TRI(M,Q/230.).r; float n2=TRI(M,Q/61.+.37).r; float big=TRI(M,Q/900.+.11).r; c*=lerp(.86,1.10,smoothstep(.35,.65,big));
float side=1-saturate(abs(N.z)*1.6); float2 su=float2(Q.x*(1-w.x)+Q.y*(w.x),Q.z*.35)/260.; float st=Texture2DSample(M,MSampler,su).b; c=lerp(c,c*Grime.rgb,smoothstep(.70,.76,st)*side*Streak*.75);
float up=saturate(N.z*1.5-.35); float foot=saturate(1-h/FootH); float cav=saturate(1-Mask.r);
float low=foot*1.05-n*.8; c=lerp(c,c*Grime.rgb,smoothstep(.0,.05,low)*FootAmt);
c=lerp(c,c*EdgeMul+.012,saturate(Mask.g)*EdgeAmt*(1-foot*.6)*smoothstep(.12,.3,n2));
float l=TRI(M,Q/170.+.71).g; float lm=step(.05,l)*saturate(up+.35*side)*step(big,Lichen); c=lerp(c,lerp(LichA.rgb,LichB.rgb,step(.72,l))*lerp(.8,1.05,step(.2,frac(l*7))),lm*.85);
c*=lerp(CavTint.rgb,1,smoothstep(.10,.80,Mask.r)); c=lerp(c,Ink.rgb,saturate(Mask.a)*InkAmt);
float amt=saturate(moss*1.5)*Moss*(foot*.80+up*.52+cav*.42*up+cav*.22+.10); float k=amt-n; float mk=smoothstep(0,.025,k); float3 mc=lerp(MossA.rgb,MossB.rgb,smoothstep(.46,.52,n2)*smoothstep(.03,.10,k)); mc*=lerp(.55,1.,smoothstep(.1,.7,Mask.r))*lerp(.8,1.,saturate(N.z*.5+.7)); c=lerp(c,c*.62,smoothstep(-.045,-.02,k)*(1-mk)*step(.01,moss)); c=lerp(c,mc,mk);
float3 a=UnpackNormalMap(Texture2DSample(NT,NTSampler,p.yz)),b=UnpackNormalMap(Texture2DSample(NT,NTSampler,p.xz)),d=UnpackNormalMap(Texture2DSample(NT,NTSampler,p.xy));
float3 dN=float3(0,a.x,a.y)*w.x+float3(b.x,0,b.y)*w.y+float3(d.x,d.y,0)*w.z; NormalWS=normalize(N+dN*NStr); AO=lerp(.4,1,Mask.r); return c;
"""
def inst(n,parent,s={},v={},t={}):
    p=f"{MD}/{n}"; i=unreal.load_asset(p) if EAL.does_asset_exist(p) else AT.create_asset(n,MD,unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew()); MEL.set_material_instance_parent(i,parent)
    for k,x in s.items(): MEL.set_material_instance_scalar_parameter_value(i,k,x)
    for k,x in v.items(): MEL.set_material_instance_vector_parameter_value(i,k,unreal.LinearColor(*x,1))
    for k,x in t.items(): MEL.set_material_instance_texture_parameter_value(i,k,T(x))
    EAL.save_loaded_asset(i); return i
