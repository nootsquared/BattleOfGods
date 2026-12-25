# hero materials: painted base colour, gold that catches moving bands of light, glowing gems and veins, soft cloth
import unreal
src = open(r"C:\BattleOfGods\Art\scripts\ue_mats.py").read(); exec(src[:src.index("S = stone(); G = gold()")])
D = "/Game/Characters/Hero"; TD = "/Game/Characters/Hero/Textures/"; H = lambda n: unreal.load_asset(TD+n)
def usage(m):
    m.set_editor_property("used_with_skeletal_mesh", True); m.set_editor_property("used_with_morph_targets", True); MEL.recompile_material(m); EAL.save_loaded_asset(m)
HERO = """
float4 c4 = Texture2DSample(D, DSampler, UV); float4 m = Texture2DSample(M, MSampler, UV); float3 n = UnpackNormalMap(Texture2DSample(NT, NTSampler, UV)); n.xy *= NStr; n = normalize(n);
float3 c = c4.rgb; float3 N = normalize(mul(n, Parameters.TangentToWorld)); float3 V = normalize(Cam); float occ = lerp(1, Mask.r, OccAmt);
float3 R = reflect(-V, N); float t = R.z*.5+.5; float e = .035; float bandv = lerp(.70, 1.0, smoothstep(.30-e,.30+e,t)); bandv = lerp(bandv, 1.34, smoothstep(.64-e,.64+e,t)); bandv = lerp(bandv, 1.05, smoothstep(.86-e,.86+e,t));
c *= lerp(1, bandv, saturate(m.r)*GoldBand); c *= lerp(1, lerp(.86,1.16,smoothstep(.5,.75,t)), saturate(m.g)*SteelBand);
float f = pow(1-saturate(dot(N,V)), 3); c += c*f*Fuzz;
c *= lerp(float3(.62,.50,.56), 1, smoothstep(.1,.8,occ)); c = max(c*Tint, 0);
float pulse = .85+.15*sin(Time*1.7); Em = c4.rgb*m.b*Glow*pulse; NormalTS = n; AO = saturate(lerp(.55,1,m.a)*lerp(.45,1,occ)); return c;
"""
def hero():
    m = new("M_Hero"); I = dict(UV=ex(m, unreal.MaterialExpressionTextureCoordinate, -900, -700), Mask=ex(m, unreal.MaterialExpressionVertexColor, -900, -600), Cam=ex(m, unreal.MaterialExpressionCameraVectorWS, -900, -500), Time=ex(m, unreal.MaterialExpressionTime, -900, -450))
    I["D"] = tx(m, "Diffuse", H("T_Hero_Gear_D"), 0); I["NT"] = tx(m, "NormalTex", H("T_Hero_Gear_N"), 100, True); I["M"] = tx(m, "Masks", H("T_Hero_Gear_M"), 150); I["M"].set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
    for i, (n, d) in enumerate(dict(NStr=.8, GoldBand=1, SteelBand=1, Fuzz=0, Glow=14, OccAmt=.8).items()): I[n] = sc(m, n, d, 200+i*60)
    I["Tint"] = vc(m, "Tint", (1, 1, 1, 1), 700)
    c = custom(m, HERO, I, extra=[("NormalTS", CT.CMOT_FLOAT3), ("AO", CT.CMOT_FLOAT1), ("Em", CT.CMOT_FLOAT3)]); MEL.connect_material_property(c, "return", P.MP_BASE_COLOR); MEL.connect_material_property(c, "NormalTS", P.MP_NORMAL); MEL.connect_material_property(c, "AO", P.MP_AMBIENT_OCCLUSION); MEL.connect_material_property(c, "Em", P.MP_EMISSIVE_COLOR)
    MEL.connect_material_property(sc(m, "Roughness", .85, 1100), "", P.MP_ROUGHNESS); MEL.connect_material_property(sc(m, "Specular", .12, 1160), "", P.MP_SPECULAR); usage(m); return m
HAIR = """
float r = Mask.r, g = Mask.g, b = Mask.b; float3 N = normalize(VN); float3 V = normalize(Cam); float3 L = normalize(float3(.5273,.4120,.7431)); float h = saturate(dot(N, normalize(V+L))); float ring = smoothstep(.72,.80,h+(g-.5)*.16)*smoothstep(.12,.35,r)*(1-smoothstep(.80,.98,r)*.5);
float3 c = lerp(Root, Mid, smoothstep(.05,.55,r)); c = lerp(c, Tip, smoothstep(.55,1,r)*.75); c *= lerp(.72,1.22,g); c = lerp(c, Shine, ring*.55); c = lerp(c, Root*.9, step(.25,b)); AO = lerp(.45,1,smoothstep(0,.5,r)); return c;
"""
def hair():
    m = new("M_HeroHair"); m.set_editor_property("two_sided", True); I = dict(Mask=ex(m, unreal.MaterialExpressionVertexColor, -900, -600), Cam=ex(m, unreal.MaterialExpressionCameraVectorWS, -900, -500), VN=ex(m, unreal.MaterialExpressionVertexNormalWS, -900, -400))
    for i, (n, d) in enumerate(dict(Root=(.018, .009, .007, 1), Mid=(.085, .040, .022, 1), Tip=(.22, .105, .045, 1), Shine=(.50, .27, .12, 1)).items()): I[n] = vc(m, n, d, i*80)
    c = custom(m, HAIR, I, extra=[("AO", CT.CMOT_FLOAT1)]); MEL.connect_material_property(c, "return", P.MP_BASE_COLOR); MEL.connect_material_property(c, "AO", P.MP_AMBIENT_OCCLUSION); MEL.connect_material_property(sc(m, "Roughness", .75, 1100), "", P.MP_ROUGHNESS); MEL.connect_material_property(sc(m, "Specular", .15, 1160), "", P.MP_SPECULAR); usage(m); return m
def inst(n, par, tex, **k):
    p = f"{D}/{n}"; i = unreal.load_asset(p) if EAL.does_asset_exist(p) else AT.create_asset(n, D, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew()); MEL.set_material_instance_parent(i, par)
    if tex: [MEL.set_material_instance_texture_parameter_value(i, a, H(f"T_Hero_{tex}_{b}")) for a, b in (("Diffuse", "D"), ("NormalTex", "N"), ("Masks", "M"))]
    two = k.pop("two", False)
    for a, v in k.items(): MEL.set_material_instance_scalar_parameter_value(i, a, v)
    if two: o = i.get_editor_property("base_property_overrides"); o.set_editor_property("override_two_sided", True); o.set_editor_property("two_sided", True); i.set_editor_property("base_property_overrides", o)
    MEL.update_material_instance(i); EAL.save_loaded_asset(i); return i
A = hero(); B = hair()
MI = dict(MI_HeroSkin=inst("MI_HeroSkin", A, "Skin", SteelBand=0, GoldBand=.3, NStr=.7, Glow=9), MI_HeroGear=inst("MI_HeroGear", A, "Gear", two=True, NStr=.45), MI_HeroCloth=inst("MI_HeroCloth", A, "Cloth", SteelBand=0, Fuzz=.9, NStr=.5, two=True), MI_HeroShield=inst("MI_HeroShield", A, "Shield", Glow=16), MI_HeroHair=inst("MI_HeroHair", B, None, Specular=0, Roughness=1))
m = unreal.load_asset(D+"/SK_Hero")
if m:
    L = []
    for x in m.get_editor_property("materials"):
        q = x.copy(); q.set_editor_property("material_interface", MI[str(x.get_editor_property("material_slot_name"))]); L.append(q)
    m.set_editor_property("materials", L); EAL.save_loaded_asset(m, False); print("HEROSLOTS", [str(x.get_editor_property("material_interface")) for x in m.get_editor_property("materials")])
