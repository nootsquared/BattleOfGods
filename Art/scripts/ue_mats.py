import unreal
MEL = unreal.MaterialEditingLibrary; EAL = unreal.EditorAssetLibrary; AT = unreal.AssetToolsHelpers.get_asset_tools(); D = "/Game/Colosseum/Materials"; P = unreal.MaterialProperty; CT = unreal.CustomMaterialOutputType
def T(n): return unreal.load_asset("/Game/Colosseum/Textures/"+n)
def new(n):
    p = f"{D}/{n}"; m = unreal.load_asset(p) if EAL.does_asset_exist(p) else AT.create_asset(n, D, unreal.Material, unreal.MaterialFactoryNew()); MEL.delete_all_material_expressions(m); return m
def ex(m, c, x=0, y=0, **k):
    e = MEL.create_material_expression(m, c, x, y)
    for a, b in k.items(): e.set_editor_property(a, b)
    return e
def custom(m, code, ins, out=CT.CMOT_FLOAT3, extra=(), x=-300, y=0, name="c"):
    c = ex(m, unreal.MaterialExpressionCustom, x, y, code=code, output_type=out, description=name); L = []
    for n in ins: i = unreal.CustomInput(); i.set_editor_property("input_name", n); L.append(i)
    c.set_editor_property("inputs", L); O = []
    for n, t in extra: o = unreal.CustomOutput(); o.set_editor_property("output_name", n); o.set_editor_property("output_type", t); O.append(o)
    c.set_editor_property("additional_outputs", O)
    for n, src in ins.items():
        e, pin = src if isinstance(src, tuple) else (src, ""); assert MEL.connect_material_expressions(e, pin, c, n), (n, pin)
    return c
def sc(m, n, v, y=0): return ex(m, unreal.MaterialExpressionScalarParameter, -900, y, parameter_name=n, default_value=v)
def vc(m, n, v, y=0): return ex(m, unreal.MaterialExpressionVectorParameter, -900, y, parameter_name=n, default_value=unreal.LinearColor(*v))
def tx(m, n, t, y=0, normal=False): return ex(m, unreal.MaterialExpressionTextureObjectParameter, -900, y, parameter_name=n, texture=t, sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL if normal else unreal.MaterialSamplerType.SAMPLERTYPE_COLOR)
MASK = """
"""
STONE = """
float3 N = normalize(VN); float3 w = pow(abs(N), 6); w /= (w.x+w.y+w.z);
float3 p = WP/Scale + Mask.b*float3(17.31, 9.17, 5.73)*StoneShift;
float3 c = Texture2DSample(D, DSampler, p.yz).rgb*w.x + Texture2DSample(D, DSampler, p.xz).rgb*w.y + Texture2DSample(D, DSampler, p.xy).rgb*w.z;
float3 q = WP/(Scale*5.3); float big = dot(Texture2DSample(D, DSampler, q.yz).rgb*w.x + Texture2DSample(D, DSampler, q.xz).rgb*w.y + Texture2DSample(D, DSampler, q.xy).rgb*w.z, float3(.33,.34,.33));
c *= lerp(.80, 1.18, Mask.b*StoneShift + .5*(1-StoneShift)) * lerp(.82, 1.16, saturate((big/max(BigMid,.01)-.6)*1.25));
float2 su = float2(atan2(WP.y, WP.x)*3.2, WP.z/2600); float st = Texture2DSample(D, DSampler, su*float2(9, 1)).g/max(BigMid,.01); float streak = saturate((1.02-st)*3.0)*(w.x+w.y); c *= lerp(1, .70, streak*Streak);
float dust = saturate(1-(WP.z+ (big/max(BigMid,.01)-1)*220)/170)*Dust; c = lerp(c, DustCol, dust*.72);
c = lerp(c, c*1.55+EdgeAdd, saturate(Mask.g*1.15)*EdgeAmt*(1-dust));
c *= lerp(CavTint, float3(1,1,1), smoothstep(.12, .85, Mask.r));
c = lerp(c, Ink, saturate(Mask.a*1.25)*InkAmt);
float3 pn = p; float3 nx = UnpackNormalMap(Texture2DSample(NT, NTSampler, pn.yz)); float3 ny = UnpackNormalMap(Texture2DSample(NT, NTSampler, pn.xz)); float3 nz = UnpackNormalMap(Texture2DSample(NT, NTSampler, pn.xy));
float3 dN = float3(0, nx.x, nx.y)*w.x + float3(ny.x, 0, ny.y)*w.y + float3(nz.x, nz.y, 0)*w.z; NormalWS = normalize(N + dN*NStr); AO = lerp(.35, 1, Mask.r); return c;
"""
def stone():
    m = new("M_Stone"); m.set_editor_property("tangent_space_normal", False)
    I = dict(WP=ex(m, unreal.MaterialExpressionWorldPosition, -900, -700), VN=ex(m, unreal.MaterialExpressionVertexNormalWS, -900, -600)); v = ex(m, unreal.MaterialExpressionVertexColor, -1100, -500)
    ap = ex(m, unreal.MaterialExpressionAppendVector, -900, -500); MEL.connect_material_expressions(v, "", ap, "A"); MEL.connect_material_expressions(v, "A", ap, "B"); I["Mask"] = ap
    I["D"] = tx(m, "Diffuse", T("T_Marble_D"), 0); I["NT"] = tx(m, "NormalTex", T("T_Marble_N"), 100, True)
    for i, (n, d) in enumerate(dict(Scale=600, StoneShift=1, BigMid=.62, Streak=.5, Dust=.6, EdgeAmt=.45, InkAmt=.8, NStr=.35).items()): I[n] = sc(m, n, d, 200+i*60)
    for i, (n, d) in enumerate(dict(DustCol=(.50, .34, .20, 1), EdgeAdd=(.02, .018, .015, 1), CavTint=(.40, .33, .42, 1), Ink=(.022, .012, .016, 1)).items()): I[n] = vc(m, n, d, 700+i*80)
    c = custom(m, STONE, I, extra=[("NormalWS", CT.CMOT_FLOAT3), ("AO", CT.CMOT_FLOAT1)]); MEL.connect_material_property(c, "return", P.MP_BASE_COLOR); MEL.connect_material_property(c, "NormalWS", P.MP_NORMAL); MEL.connect_material_property(c, "AO", P.MP_AMBIENT_OCCLUSION)
    MEL.connect_material_property(sc(m, "Roughness", .92, 1100), "", P.MP_ROUGHNESS); MEL.connect_material_property(sc(m, "Specular", .12, 1160), "", P.MP_SPECULAR); fin(m); return m
def fin(m):
    m.set_editor_property("used_with_nanite", True); m.set_editor_property("used_with_instanced_static_meshes", True); MEL.recompile_material(m); EAL.save_loaded_asset(m)
GOLD = """
float3 N = normalize(VN); float3 V = normalize(Cam); float3 R = reflect(-V, N);
float wob = sin(WP.x*.011+WP.z*.017)*sin(WP.y*.013-WP.z*.009); float t = (R.z + wob*.10)*.5+.5; float e = .012;
float3 c = lerp(Deep, Umber, smoothstep(.36-e,.36+e,t)); c = lerp(c, Deep, smoothstep(.47-e,.47+e,t)); c = lerp(c, Mid, smoothstep(.55-e,.55+e,t)); c = lerp(c, Hi, smoothstep(.76-e,.76+e,t)); c = lerp(c, Mid, smoothstep(.83-e,.83+e,t));
c = lerp(c, Hi, saturate(Mask.g)*.30); c *= lerp(float3(.50,.28,.20), float3(1,1,1), smoothstep(.10,.70,Mask.r)); c = lerp(c, float3(.030,.014,.012), saturate(Mask.a*1.2)*.75); Em = c*Glow; return c;
"""
def gold():
    m = new("M_Gold"); v = ex(m, unreal.MaterialExpressionVertexColor, -1100, -500); ap = ex(m, unreal.MaterialExpressionAppendVector, -900, -500); MEL.connect_material_expressions(v, "", ap, "A"); MEL.connect_material_expressions(v, "A", ap, "B")
    I = dict(WP=ex(m, unreal.MaterialExpressionWorldPosition, -900, -700), VN=ex(m, unreal.MaterialExpressionVertexNormalWS, -900, -600), Cam=ex(m, unreal.MaterialExpressionCameraVectorWS, -900, -400), Mask=ap)
    for i, (n, d) in enumerate(dict(Umber=(.20, .075, .02, 1), Deep=(.48, .23, .04, 1), Mid=(.82, .47, .09, 1), Hi=(1, .80, .34, 1)).items()): I[n] = vc(m, n, d, i*80)
    I["Glow"] = sc(m, "Glow", .10, 400); c = custom(m, GOLD, I, extra=[("Em", CT.CMOT_FLOAT3)]); MEL.connect_material_property(c, "return", P.MP_BASE_COLOR); MEL.connect_material_property(c, "Em", P.MP_EMISSIVE_COLOR); MEL.connect_material_property(sc(m, "Roughness", .55, 500), "", P.MP_ROUGHNESS); MEL.connect_material_property(sc(m, "Specular", .35, 560), "", P.MP_SPECULAR); fin(m); return m
CLOTH = """
float3 c = Texture2DSample(D, DSampler, UseUV > .5 ? UV : (abs(VN.z)>.7 ? WP.xy : float2(atan2(WP.y,WP.x)*13000, WP.z))/420).rgb; c *= lerp(float3(.42,.30,.40), float3(1,1,1), smoothstep(.1,.85,Mask.r)); return c;
"""
WIND = """
float w = Mask.b*Wind; float ph = dot(Obj, float3(.0021,.0017,.0011)); float t = Time*1.15+ph; float gust = .55+.45*sin(Time*.31+ph*.7)*sin(Time*.17+1.3);
float swing = sin(t)*.6+sin(t*1.73+.8)*.3; float rip = sin(t*3.1-WP.z*.013+WP.y*.011+WP.x*.009)*.55+sin(t*5.3-WP.z*.021)*.22; float2 d = -normalize(Obj.xy+.01); float2 s = float2(-d.y, d.x);
return float3((d*(swing*70+26+rip*30) + s*swing*16)*gust*w*(.35+.65*w), abs(swing)*9*w*w);
"""
def cloth():
    m = new("M_Cloth"); m.set_editor_property("two_sided", True); v = ex(m, unreal.MaterialExpressionVertexColor, -1100, -500); ap = ex(m, unreal.MaterialExpressionAppendVector, -900, -500); MEL.connect_material_expressions(v, "", ap, "A"); MEL.connect_material_expressions(v, "A", ap, "B")
    wp = ex(m, unreal.MaterialExpressionWorldPosition, -900, -700); n = ex(m, unreal.MaterialExpressionVertexNormalWS, -900, -600)
    c = custom(m, CLOTH, dict(WP=wp, VN=n, Mask=ap, UV=ex(m, unreal.MaterialExpressionTextureCoordinate, -900, -300), D=tx(m, "Diffuse", T("T_Cloth_D"), 0), UseUV=sc(m, "UseUV", 0, 100))); MEL.connect_material_property(c, "", P.MP_BASE_COLOR)
    wd = custom(m, WIND, dict(WP=wp, Mask=ap, Obj=ex(m, unreal.MaterialExpressionObjectPositionWS, -900, 300), Time=ex(m, unreal.MaterialExpressionTime, -900, 380), Wind=sc(m, "Wind", 0, 460)), y=300, name="wind"); MEL.connect_material_property(wd, "", P.MP_WORLD_POSITION_OFFSET)
    MEL.connect_material_property(sc(m, "Roughness", .95, 600), "", P.MP_ROUGHNESS); MEL.connect_material_property(sc(m, "Specular", .05, 660), "", P.MP_SPECULAR); fin(m); return m
def flat(n, col, rough=.8, em=None):
    m = new(n); MEL.connect_material_property(ex(m, unreal.MaterialExpressionConstant3Vector, -300, 0, constant=unreal.LinearColor(*col, 1)), "", P.MP_BASE_COLOR); MEL.connect_material_property(ex(m, unreal.MaterialExpressionConstant, -300, 100, r=rough), "", P.MP_ROUGHNESS)
    if em: MEL.connect_material_property(ex(m, unreal.MaterialExpressionConstant3Vector, -300, 200, constant=unreal.LinearColor(*em, 1)), "", P.MP_EMISSIVE_COLOR)
    fin(m); return m
def inst(n, parent, s={}, v={}, t={}):
    p = f"{D}/{n}"; i = unreal.load_asset(p) if EAL.does_asset_exist(p) else AT.create_asset(n, D, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew()); MEL.set_material_instance_parent(i, parent)
    for k, x in s.items(): MEL.set_material_instance_scalar_parameter_value(i, k, x)
    for k, x in v.items(): MEL.set_material_instance_vector_parameter_value(i, k, unreal.LinearColor(*x))
    for k, x in t.items(): MEL.set_material_instance_texture_parameter_value(i, k, T(x))
    EAL.save_loaded_asset(i); return i
S = stone(); G = gold(); C = cloth()
R = dict(Marble=inst("MI_Marble", S, dict(Scale=520, BigMid=.72, Dust=.0, Streak=.35)), Basalt=inst("MI_Basalt", S, dict(Scale=380, BigMid=.022, Streak=.55, Dust=.85, EdgeAmt=.55, NStr=.5), dict(CavTint=(.30, .24, .34, 1), EdgeAdd=(.014, .011, .011, 1)), dict(Diffuse="T_Basalt_D", NormalTex="T_Basalt_N")),
    Relief=inst("MI_Relief", S, dict(Scale=420, BigMid=.30, StoneShift=0, Dust=0, Streak=.7, InkAmt=.95), {}, dict(Diffuse="T_Relief_D", NormalTex="T_Relief_N")), Sand=inst("MI_Sand", S, dict(Scale=760, BigMid=.38, StoneShift=0, Dust=0, Streak=0, EdgeAmt=0, InkAmt=0, NStr=.55), {}, dict(Diffuse="T_Sand_D", NormalTex="T_Sand_N")),
    Gold=inst("MI_Gold", G), Cloth=inst("MI_Cloth", C), Banner=inst("MI_Banner", C, dict(UseUV=1, Wind=1), {}, dict(Diffuse="T_Banner_D")), Iron=inst("MI_Iron", S, dict(Scale=200, BigMid=.022, StoneShift=0, Dust=.3, Streak=.2, EdgeAmt=.6), dict(EdgeAdd=(.05, .045, .045, 1)), dict(Diffuse="T_Basalt_D", NormalTex="T_Basalt_N")),
    Dark=flat("M_Dark", (.012, .009, .012), 1), Ember=flat("M_Ember", (.05, .02, .01), 1, (14, 3.6, .5)))
for p in EAL.list_assets("/Game/Colosseum/Meshes"):
    m = unreal.load_asset(p)
    if isinstance(m, unreal.StaticMesh):
        for i, q in enumerate(m.static_materials):
            k = str(q.material_slot_name)
            if k in R: m.set_material(i, R[k])
        EAL.save_loaded_asset(m)
print("materials ok")
