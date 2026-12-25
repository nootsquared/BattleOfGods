"""Materials for water, mist, petals, creatures and the golden field, then the meshes. Which: words in out/_air_what.txt, or everything."""
import sys, re, os; sys.path[:0]=[r"C:\BattleOfGods\Art\map",r"C:\BattleOfGods\Art\scripts"]; from ue_b import *
P=unreal.MaterialProperty; CT=unreal.CustomMaterialOutputType; BM=unreal.BlendMode; SM_=unreal.MaterialShadingModel; X=unreal; MD=unreal.MaterialDomain
NOISE=open(r"C:\BattleOfGods\Art\scripts\ue_look.py").read().split('NOISE = """')[1].split('"""')[0]; MPC=load("Materials/MPC_Barrow")
_w=r"C:\BattleOfGods\Art\map\out\_air_what.txt"; WHAT=open(_w).read().split() if os.path.exists(_w) else ["all"]; want=lambda n:WHAT==["all"] or n in WHAT
def fx(n,ps,vs=None,mode="alpha",lit=False,fade=0,params={},vecs={},twoside=True,nodepth=False,tex={}):
    """vs returns the new world position, ps the colour with Al the opacity. Any known name used in the code is wired by itself."""
    if not want(n): return
    p=f"{D}/Materials/{n}"; m=unreal.load_asset(p) if EAL.does_asset_exist(p) else AT.create_asset(n,D+"/Materials",unreal.Material,unreal.MaterialFactoryNew()); MEL.delete_all_material_expressions(m)
    m.set_editor_property("two_sided",twoside); m.set_editor_property("disable_depth_test",nodepth)
    if mode=="decal": m.set_editor_property("material_domain",MD.MD_DEFERRED_DECAL); m.set_editor_property("blend_mode",BM.BLEND_TRANSLUCENT)
    else:
        m.set_editor_property("used_with_instanced_static_meshes",True); m.set_editor_property("blend_mode",dict(alpha=BM.BLEND_TRANSLUCENT,add=BM.BLEND_ADDITIVE,mod=BM.BLEND_MODULATE,opaque=BM.BLEND_OPAQUE)[mode]); m.set_editor_property("shading_model",SM_.MSM_DEFAULT_LIT if lit else SM_.MSM_UNLIT)
    E=lambda c,**k: _e(m,c,k); cache={}
    def src(k,stage):
        kk=(k,stage if k in("Obj","AX") else "")
        if kk in cache: return cache[kk]
        if k in("WP","CP","Time","Rnd","PD","SD","VC","VN"): r=E(dict(WP=X.MaterialExpressionWorldPosition,CP=X.MaterialExpressionCameraPositionWS,Time=X.MaterialExpressionTime,Rnd=X.MaterialExpressionPerInstanceRandom,PD=X.MaterialExpressionPixelDepth,SD=X.MaterialExpressionSceneDepth,VC=X.MaterialExpressionVertexColor,VN=X.MaterialExpressionVertexNormalWS)[k])
        elif k in("UV","U1","U2"): r=E(X.MaterialExpressionTextureCoordinate,coordinate_index=("UV","U1","U2").index(k))
        elif k in("Obj","AX"):
            c=E(X.MaterialExpressionConstant3Vector,constant=unreal.LinearColor(1. if k=="AX" else 0.,0,0,1)); r=E(X.MaterialExpressionTransformPosition,transform_source_type=X.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_INSTANCE,transform_type=X.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_WORLD); MEL.connect_material_expressions(c,"",r,"")
            if stage=="ps": v=E(X.MaterialExpressionVertexInterpolator); MEL.connect_material_expressions(r,"",v,"VS"); r=v
        elif k in("Breath","Wind","Chest","Hero","Hit","HitW"): r=E(X.MaterialExpressionCollectionParameter,collection=MPC,parameter_name=k.replace("HitW","Hit"))
        elif k in params: r=E(X.MaterialExpressionScalarParameter,parameter_name=k,default_value=params[k])
        elif k in tex: r=E(X.MaterialExpressionTextureObjectParameter,parameter_name=k,texture=load(tex[k]),sampler_type=X.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
        elif k in vecs: r=E(X.MaterialExpressionVectorParameter,parameter_name=k,default_value=unreal.LinearColor(*(tuple(vecs[k])+(1,))[:4]))
        cache[kk]=r; return r
    known=["WP","CP","Time","Rnd","PD","SD","VC","VN","UV","U1","U2","Obj","AX","Breath","Wind","Chest","Hero","Hit","HitW"]+list(params)+list(vecs)+list(tex)
    def cus(code,stage,extra):
        c=E(X.MaterialExpressionCustom,code=NOISE+code,output_type=CT.CMOT_FLOAT3,description=n+"_"+stage); ks=[k for k in known if re.search(r"\b"+k+r"\b",code)]; L=[]
        for k in ks: i=unreal.CustomInput(); i.set_editor_property("input_name",k); L.append(i)
        c.set_editor_property("inputs",L); O=[]
        for a,t in extra: o=unreal.CustomOutput(); o.set_editor_property("output_name",a); o.set_editor_property("output_type",t); O.append(o)
        c.set_editor_property("additional_outputs",O)
        for k in ks:
            s=src(k,stage); assert MEL.connect_material_expressions(s,"A" if k=="HitW" else "",c,k),(n,k)
        return c
    c=cus(ps,"ps",[("Al",CT.CMOT_FLOAT1)])
    if vs: MEL.connect_material_property(cus(vs,"vs",[]),"",P.MP_WORLD_POSITION_OFFSET)
    if lit:
        MEL.connect_material_property(c,"return",P.MP_BASE_COLOR)
        for v,q in ((1.,P.MP_ROUGHNESS),(0.,P.MP_SPECULAR)): MEL.connect_material_property(E(X.MaterialExpressionConstant,r=v),"",q)
    else: MEL.connect_material_property(c,"return",P.MP_EMISSIVE_COLOR)
    if mode!="opaque":
        if fade: d=E(X.MaterialExpressionDepthFade,fade_distance_default=fade); MEL.connect_material_expressions(c,"Al",d,"Opacity"); MEL.connect_material_property(d,"",P.MP_OPACITY)
        else: MEL.connect_material_property(c,"Al",P.MP_OPACITY)
    MEL.recompile_material(m); EAL.save_loaded_asset(m); print("mat",n); return m
def _e(m,c,k):
    e=MEL.create_material_expression(m,c,-600,0)
    for a,b in k.items(): e.set_editor_property(a,b)
    return e
def mi(n,parent,s={},v={}):
    if not want(parent) and not want(n): return
    p=f"{D}/Materials/{n}"; i=unreal.load_asset(p) if EAL.does_asset_exist(p) else AT.create_asset(n,D+"/Materials",unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew()); MEL.set_material_instance_parent(i,load("Materials/"+parent))
    for k,x in s.items(): MEL.set_material_instance_scalar_parameter_value(i,k,x)
    for k,x in v.items(): MEL.set_material_instance_vector_parameter_value(i,k,unreal.LinearColor(*(tuple(x)+(1,))[:4]))
    EAL.save_loaded_asset(i)
if want("M_BTint"):
    textures(["T_AirTint"]); t_=load("Textures/T_AirTint"); t_.set_editor_property("srgb",False); t_.set_editor_property("compression_settings",unreal.TextureCompressionSettings.TC_VECTOR_DISPLACEMENTMAP); t_.set_editor_property("mip_gen_settings",unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS); t_.set_editor_property("never_stream",True); t_.set_editor_property("address_x",unreal.TextureAddress.TA_CLAMP); t_.set_editor_property("address_y",unreal.TextureAddress.TA_CLAMP); EAL.save_loaded_asset(t_)
exec(open(r"C:\BattleOfGods\Art\map\air_shaders.py").read())
if WHAT==["all"] or "meshes" in WHAT:
    A=lambda n,mt: (n,{"Air":mt})
    one=[A("SM_WaterStream","Materials/M_BWater"),A("SM_WaterVein","Materials/M_BWater"),A("SM_FallVein","Materials/M_BFall"),A("SM_AirDot","Materials/M_BPollen"),A("SM_AirPuff","Materials/M_BMist"),A("SM_AirBreath","Materials/M_BBreath"),A("SM_AirShaft","Materials/M_BShaft"),A("SM_AirPetal","Materials/M_BPetal"),A("SM_AirLeaf","Materials/MI_BLeaf"),A("SM_AirFinch","Materials/M_BBird"),A("SM_AirDove","Materials/MI_BDove"),A("SM_AirHeron","Materials/MI_BHeron"),A("SM_AirButterfly","Materials/M_BButterfly"),A("SM_AirDragonfly","Materials/M_BDragonfly"),A("SM_AirKoi","Materials/M_BKoi"),A("SM_Field","Materials/M_Field"),A("SM_VeinLight","Materials/M_BVeinLight"),A("SM_AirTint","Materials/M_BTint"),A("SM_AirCrow","Materials/M_BCrow"),A("SM_AirGull","Materials/M_BGull"),A("SM_AirEagle","Materials/M_BEagle"),A("SM_AirBee","Materials/M_BBee"),A("SM_AirFeather","Materials/MI_BFeather")]
    C="/Game/Colosseum/Materials/"; st={"Marble":"Materials/MI_BWetStone","Bronze":C+"MI_Iron","Dark":C+"M_Dark"}
    p=f"{D}/Materials/MI_BWetStone"; i=unreal.load_asset(p) if EAL.does_asset_exist(p) else AT.create_asset("MI_BWetStone",D+"/Materials",unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew()); MEL.set_material_instance_parent(i,load(C+"M_Stone"))
    for k,v in dict(Scale=300,BigMid=.72,Dust=0,Streak=.2,EdgeAmt=.30).items(): MEL.set_material_instance_scalar_parameter_value(i,k,v)
    MEL.set_material_instance_vector_parameter_value(i,"Tint",unreal.LinearColor(.36,.41,.36,1)); EAL.save_loaded_asset(i)
    for n,q in one: meshes([n],nanite=False,mats=q)
    # one quad, many jobs: pollen, fireflies, dust each get their own copy so the placing list can name them
    meshes(["SM_StreamStones","SM_FallLip","SM_Drain"],nanite=False,mats=st)
    for n,o_,mt in (("SM_AirFirefly","SM_AirDot","M_BFirefly"),("SM_AirDust","SM_AirDot","MI_BDust"),("SM_AirSeed","SM_AirDot","MI_BSeed"),("SM_AirRuby","SM_AirDot","MI_BRuby"),("SM_AirEmber","SM_AirDot","M_BEmber"),("SM_AirSpore","SM_AirDot","MI_BSpore"),("SM_AirAsh","SM_AirDot","MI_BAsh"),("SM_AirDrip","SM_AirDot","M_BDrip"),("SM_AirWind","SM_AirShaft","M_BWind"),("SM_AirMistVein","SM_AirPuff","MI_BMistVein"),("SM_AirLaurel","SM_AirLeaf","MI_BLaurel"),("SM_AirRust","SM_AirLeaf","MI_BRust"),("SM_AirButterflyLee","SM_AirButterfly","MI_BButterflyLee"),("SM_AirMoth","SM_AirButterfly","MI_BMoth"),("SM_AirMothTiny","SM_AirButterfly","MI_BMothTiny")):
        q=f"{D}/Meshes/{n}"; EAL.delete_asset(q) if EAL.does_asset_exist(q) else None; k=EAL.duplicate_asset(f"{D}/Meshes/{o_}",q); k.set_material(0,load("Materials/"+mt)); EAL.save_loaded_asset(k)
    for n,b in dict(SM_AirDot=300,SM_AirFirefly=300,SM_AirDust=300,SM_AirRuby=300,SM_AirSeed=400,SM_AirEmber=1100,SM_AirSpore=400,SM_AirAsh=700,SM_AirDrip=520,SM_AirWind=900,SM_AirPuff=900,SM_AirMistVein=900,SM_AirBreath=3000,SM_AirShaft=1600,SM_AirPetal=800,SM_AirLeaf=700,SM_AirLaurel=700,SM_AirRust=700,SM_AirFeather=800,SM_AirFinch=2200,SM_AirDove=3500,SM_AirCrow=2600,SM_AirGull=3500,SM_AirEagle=3500,SM_AirHeron=4200,SM_AirButterfly=700,SM_AirButterflyLee=700,SM_AirMoth=700,SM_AirMothTiny=700,SM_AirBee=400,SM_AirDragonfly=700,SM_AirKoi=400,SM_Field=300).items():
        m=load("Meshes/"+n); v=unreal.Vector(b,b,b); m.set_editor_property("positive_bounds_extension",v); m.set_editor_property("negative_bounds_extension",v); EAL.save_loaded_asset(m)
print("air mats done")
