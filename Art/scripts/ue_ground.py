import unreal
src = open(r"C:\BattleOfGods\Art\scripts\ue_look.py", encoding="utf8").read(); exec(src[:src.index("def ink():")])
W = open(r"C:\BattleOfGods\Art\scripts\_what.txt").read().split(); TX = "/Game/Colosseum/Textures"; SC = unreal.TextureCompressionSettings
if "tex" in W or "loose" in W:
    ts = []
    for n in ["T_G_"+a+"_"+b for a in ("Loose", "Earth", "Gravel", "Clay") for b in "DN"]+["T_Ground_N", "T_Ground_M", "T_Ground_S", "T_Ground_W", "T_Ground_P"]:
        if "tex" not in W and "Loose" not in n: continue
        if "pave" in W and n != "T_Ground_P": continue
        t = unreal.AssetImportTask(); t.filename = r"C:\BattleOfGods\Art\textures\\"[:-1]+n+".png"; t.destination_path = TX; t.automated = True; t.replace_existing = True; t.save = False; ts.append(t)
    AT.import_asset_tasks(ts)
    for t in ts:
        n = t.filename.split("\\")[-1][:-4]; a = T(n)
        if n.endswith("_N"): a.set_editor_property("compression_settings", SC.TC_NORMALMAP); a.set_editor_property("srgb", False); a.set_editor_property("lod_group", unreal.TextureGroup.TEXTUREGROUP_WORLD_NORMAL_MAP)
        elif n.startswith("T_Ground"): a.set_editor_property("compression_settings", SC.TC_MASKS); a.set_editor_property("srgb", False)
        if n.startswith("T_Ground"): a.set_editor_property("max_texture_size", 8192); a.set_editor_property("address_x", unreal.TextureAddress.TA_CLAMP); a.set_editor_property("address_y", unreal.TextureAddress.TA_CLAMP)
        EAL.save_loaded_asset(a, False); print(n, a.blueprint_get_size_x())
DBG = 1 if "dbg" in W else 0
GROUND = NOISE.replace("}; F f;", """
 float2 r2(float2 p, float a, float b){ return float2(p.x*a-p.y*b, p.x*b+p.y*a); }
 // the same earth seen twice, turned and rescaled, so no tile ever lines up with itself
 float4 col(Texture2D T, SamplerState S, float2 p, float s, float m){ return lerp(T.Sample(S, p/s), T.Sample(S, r2(p,.809,.588)/(s*1.37)+.37), m); }
 float2 nor(Texture2D T, SamplerState S, float2 p, float s, float m){ float2 a = T.Sample(S, p/s).xy*2-1; float2 b = T.Sample(S, r2(p,.809,.588)/(s*1.37)+.37).xy*2-1; return lerp(a, r2(b,.809,-.588), m); }
}; F f;""")+"""
float2 p = WP.xy/100; float rr = length(p); float2 mu = p/252+.5; float dist = length(WP-CP)/100;
float2 mt = 1.6/8192.0; float2 mn = (GN.SampleBias(GNSampler, mu+mt*float2(1,.4),.8).xy+GN.SampleBias(GNSampler, mu+mt*float2(-.4,1),.8).xy+GN.SampleBias(GNSampler, mu+mt*float2(-1,-.4),.8).xy+GN.SampleBias(GNSampler, mu+mt*float2(.4,-1),.8).xy)*.5-1; float3 mk = GM.Sample(GNSampler, mu).rgb; float3 st = GS.Sample(GNSampler, mu).bgr; float damp = GW.Sample(GNSampler, mu).r;
float b1 = f.b(f.r2(p,.6,.8)*.11+4, 4), b2 = f.b(f.r2(p,.28,.96)*.43+9, 4), b3 = f.b(f.r2(p,.9,.44)*1.9, 3); float m = smoothstep(.36,.58,b2);
float4 lo = f.col(LD,LDSampler,p,3.4,m), ea = f.col(ED,LDSampler,p,4.6,m), gr = f.col(RD,LDSampler,p,2.9,m), cl = f.col(CD,LDSampler,p,6.5,smoothstep(.40,.44,b1));
// layers meet by height: stones poke out of the sand, sand lies in the cracks
float b4 = f.b(f.r2(p,-.5,.866)*5.3, 3); float brk = (b2-.45)*1.1+(b3-.42)*.9+(b4-.42)*.6; float wl = 1, we = saturate(mk.r*1.5+brk*1.3-.22), wg = saturate(mk.g*1.4+brk*1.2-.20), wc = saturate(mk.b*1.5+brk*.7-.15);
float hl = .42+lo.a*.25+(1-max(max(we,wg),wc))*.35, he = we*(.62+ea.a*.55), hg = wg*(.50+gr.a*.85), hc = wc*(.66+cl.a*.42); float top = max(max(hl,he),max(hg,hc))-.46;
float4 w = max(float4(hl,he,hg,hc)-top, 0); w /= dot(w,1);
float3 c = lo.rgb*w.x+ea.rgb*w.y+gr.rgb*w.z+cl.rgb*w.w; float near = saturate(1.25-dist/16); float3 fa = LD.Sample(LDSampler, f.r2(p,.45,.89)/.83).rgb, fb_ = RD.Sample(LDSampler, f.r2(p,-.67,.74)/.71).rgb; c *= lerp(1, clamp((dot(fa,.333)/.42*.55+dot(fb_,.333)/.36*.45), .66, 1.36), near*.85);                     // a finer second look up close, so nothing goes blurry underfoot
float hgt = lo.a*w.x+ea.a*w.y+gr.a*w.z+cl.a*w.w;
float2 dn = f.nor(LN,LDSampler,p,3.4,m)*w.x*.9+f.nor(EN,LDSampler,p,4.6,m)*w.y*1.1+f.nor(RN,LDSampler,p,2.9,m)*w.z*1.2+f.nor(CN,LDSampler,p,6.5,smoothstep(.40,.44,b1))*w.w*1.1; dn *= lerp(1,.45,saturate(dist/70));
c = lerp(dot(c,float3(.3,.59,.11)).xxx*float3(1.07,.99,.90), c, .66)*.86;
// broad colour: sun bleached crowns, iron-red earth, cool damp hollows
c *= lerp(float3(.86,.80,.78), float3(1.10,1.07,1.02), smoothstep(.40,.50,b1)); c = lerp(c, c*float3(1.08,.90,.76), smoothstep(.50,.56,b2)*.45); c = lerp(c, c*float3(.60,.53,.55), damp*(1-w.x*.45)*.8); 
float3 vn = normalize(VN); float2 g = -vn.xy*1.0; float ml = length(mn); mn *= 3.6/(1+6*ml);
// trodden lumps, a hand to a stride across, gone where clay has dried level
float2 lp = f.r2(p,.72,.69); float e_ = .07; float l0 = f.b(lp*1.15,4), lx = f.b((lp+float2(e_,0))*1.15,4), ly = f.b((lp+float2(0,e_))*1.15,4); float2 lg = f.r2(float2(l0-lx,l0-ly)/e_,.72,-.69)*lerp(.21,.09,w.w)*lerp(1,.6,saturate(dist/90)); c *= lerp(.90,1.05,smoothstep(.42,.47,l0));
float3 N = normalize(float3(vn.xy*7+mn+lg+dn*.38, 1));
// the light rakes across every dent in clear drawn steps: lit, plain, shade, deep shade, each edge a little unsteady
float3 L = normalize(float3(.5273,.4120,.7431)); float rel = dot(N, L)-L.z+(b4-.42)*.05; float aa = clamp(fwidth(rel)*.8, .062, .20); float up = smoothstep(.055-aa,.055+aa,rel), s1 = smoothstep(.055-aa,.055+aa,-rel), s2 = smoothstep(.19-aa,.19+aa,-rel);
c *= lerp(1, float3(1.17,1.14,1.06), up*Rel); c *= lerp(1, float3(.80,.72,.72), s1*Rel); c *= lerp(1, float3(.74,.64,.70), s2*Rel);
float2 hp = f.r2(p,.91,.41); float3 hs = HT.Sample(HTSampler, hp/1.9).rgb; float hk = (hs.r*s1+hs.g*s2*.8)*saturate(1.2-dist/28); c *= lerp(1, float3(.52,.40,.43), saturate(hk)*0);                        // pen hatching in the shade
c *= lerp(1, float3(.62,.52,.52), saturate(st.r)*.55);
c = lerp(c, float3(.060,.045,.045)*(1+hgt), saturate(st.g)*.78); c = lerp(c, c*float3(.50,.17,.13), smoothstep(.25,.75,st.b)*.70);
c = lerp(c, c*float3(.66,.58,.62), smoothstep(117,123,rr+b2*4)*.6);
float pe = (PM.Sample(GNSampler, mu).g-.5)*.8; float rim = smoothstep(-.10,-.005,pe+(b3-.45)*.05)*Rim; c *= lerp(1, float3(.66,.56,.55), rim*.55);                // soft contact where a stone sits
c = lerp(c, float3(mn*.5+.5,0), Dbg); NormalWS = N; return c;
"""
def ground_node(m, vn, y=0):
    I = dict(WP=ex(m, unreal.MaterialExpressionWorldPosition, -900, 0), CP=ex(m, unreal.MaterialExpressionCameraPositionWS, -900, 0), VN=vn, Rel=sc(m, "Relief", .85), Rim=sc(m, "Rim", 1), Dbg=sc(m, "Dbg", DBG))
    for k, n in dict(L="Loose", E="Earth", R="Gravel", C="Clay").items(): I[k+"D"] = tx(m, n+"D", T("T_G_"+n+"_D")); I[k+"N"] = tx(m, n+"N", T("T_G_"+n+"_N"), 0, True)
    ht = tx(m, "Hatch", T("T_Hatch")); ht.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_MASKS); I["HT"] = ht
    I["GN"] = tx(m, "MapN", T("T_Ground_N"), 0, True)
    for k in "MSWP": e = tx(m, "Map"+k, T("T_Ground_"+k)); e.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_MASKS); I["PM" if k == "P" else "G"+k] = e
    return custom(m, GROUND, I, extra=[("NormalWS", CT.CMOT_FLOAT3)], y=y), I["PM"]
def ground():
    m = new("M_Ground"); m.set_editor_property("tangent_space_normal", False); c, _ = ground_node(m, ex(m, unreal.MaterialExpressionVertexNormalWS, -900, 0)); MEL.connect_material_property(c, "return", P.MP_BASE_COLOR); MEL.connect_material_property(c, "NormalWS", P.MP_NORMAL); MEL.connect_material_property(sc(m, "Rough", 1), "", P.MP_ROUGHNESS); MEL.connect_material_property(sc(m, "Spec", 0), "", P.MP_SPECULAR); fin(m); return m
SLAB = NOISE.replace("}; F f;", " float2 r2(float2 p, float a, float b){ return float2(p.x*a-p.y*b, p.x*b+p.y*a); } }; F f;")+"""
float2 p = WP.xy/100; float v = Mask.b; float2 q = f.r2(p, cos(v*40), sin(v*40))/2.1+v*17; float3 a = D.Sample(DSampler, q).rgb; float3 big = D.Sample(DSampler, q*.23+v).rgb; float2 nt = NT.Sample(NTSampler, q).xy*2-1; nt = f.r2(nt, cos(v*40), -sin(v*40));
float g = dot(a,.333)*.65+dot(big,.333)*.35; float3 c = lerp(Lo.rgb, Hi.rgb, lerp(g, (floor(g*4)+smoothstep(.35,.65,frac(g*4)))/4, .8)); float h1 = frac(v*7.31), h2 = frac(v*13.7); c *= lerp(.70,1.16,h1); c = lerp(c, c*float3(1.10,.90,.78), h2*.7); c = lerp(c, c*float3(.84,.90,.98), saturate(h2*3-2.2));
float ck = CK.Sample(DSampler, q*.55).r; float has = step(.45, frac(v*29.3)); c *= 1-.62*smoothstep(.45,.55,ck)*has;                       // hair cracks in the older stones
float b1 = f.b(f.r2(p,.6,.8)*.55+4,4), b2 = f.b(f.r2(p,.28,.96)*2.7+9,4); float pit = f.b(p*17,2); 
float3 vn = normalize(VN); float top = saturate(vn.z*1.6-.6); c = lerp(c, c*1.30+.02, saturate(Mask.g)*.6); c *= lerp(float3(.42,.32,.34), 1, smoothstep(.25,.80,Mask.r));
float3 pm = PM.Sample(DSampler, p/252+.5).rgb; float de = (pm.g-.5)*.8, bu = pm.r*2-1; float b3 = f.b(f.r2(p,.9,.44)*7.3,3); float worn = de-(b2-.36)*.11-(b3-.42)*.07;                                    // how far in from the stone's own edge, bitten and rounded by wear
float drift = f.b(f.r2(p,.75,.66)*.16+21,3); float cover = bu*.95+(drift-.40)*2.3+.10+(b1-.46)*1.9+(b2-.45)*.95+(b3-.44)*.45+(.40-g)*.35+exp(-max(worn,0)/.075)*.62; float sandy = max(smoothstep(.16,.62,cover), smoothstep(.022,-.012,worn)); c = lerp(c, c*Gnd/max(dot(Gnd,.333),.05), .20);        // the same dirt has soaked into every stone
c *= lerp(float3(.70,.62,.60), 1, smoothstep(.0,.075,worn));
float3 N = normalize(float3(vn.xy*1.3+nt*.35*(1-sandy*.6)*top, max(vn.z,.05))); float3 L = normalize(float3(.5273,.4120,.7431)); float rel = (dot(N,L)-L.z)*top; c *= lerp(1, float3(1.12,1.09,1.05), smoothstep(.02,.14,rel)); c *= lerp(1, float3(.84,.78,.79), smoothstep(.03,.16,-rel)); float film = saturate(sandy+.20+(b1-.45)*.5); sandy = saturate(sandy); c = lerp(c, Gnd, lerp(film*.45, 1, sandy)); N = normalize(lerp(N, GndN, sandy));
c = lerp(Gnd*float3(.62,.52,.50), c, smoothstep(.15,.70,vn.z));                    // the cut sides carry dirt, not black
NormalWS = N; return c;
"""
def slab():
    m = new("M_Slab"); m.set_editor_property("tangent_space_normal", False); v = ex(m, unreal.MaterialExpressionVertexColor, -1100, -500); ap = ex(m, unreal.MaterialExpressionAppendVector, -900, -500); MEL.connect_material_expressions(v, "", ap, "A"); MEL.connect_material_expressions(v, "A", ap, "B")
    ck = tx(m, "Cracks", T("T_Cracks")); ck.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_MASKS)
    I = dict(WP=ex(m, unreal.MaterialExpressionWorldPosition, -900, 0), VN=ex(m, unreal.MaterialExpressionVertexNormalWS, -900, 0), Mask=ap, D=tx(m, "Diffuse", T("T_Relief_D")), NT=tx(m, "NormalTex", T("T_Relief_N"), 0, True), CK=ck, Lo=vc(m, "Lo", (.19,.140,.105,1)), Hi=vc(m, "Hi", (.47,.395,.315,1)))
    gn, pm = ground_node(m, vc(m, "Up", (0,0,1,0)), 900); I["Gnd"] = (gn, "return"); I["GndN"] = (gn, "NormalWS"); I["PM"] = pm
    c = custom(m, SLAB, I, extra=[("NormalWS", CT.CMOT_FLOAT3)]); MEL.connect_material_property(c, "return", P.MP_BASE_COLOR); MEL.connect_material_property(c, "NormalWS", P.MP_NORMAL); MEL.connect_material_property(sc(m, "Rough", 1), "", P.MP_ROUGHNESS); MEL.connect_material_property(sc(m, "Spec", 0), "", P.MP_SPECULAR); fin(m); return m
if "mat" in W: ground(); slab()
if "inst" in W:
    S = unreal.load_asset(D+"/M_Stone"); R = dict(Diffuse="T_Relief_D", NormalTex="T_Relief_N")
    B = unreal.load_asset(D+"/M_Slab"); inst("MI_Paving", B); inst("MI_PavingDark", B, {}, dict(Lo=(.050,.042,.050,1), Hi=(.150,.128,.130,1))); inst("MI_PebbleDark", S, dict(Scale=60, BigMid=.50, Dust=.30, Streak=0, EdgeAmt=0, InkAmt=0, NStr=.3), dict(DustCol=(.36,.27,.20,1), Tint=(.92,.84,.84,1)), R)
    inst("MI_Pebble", S, dict(Scale=60, BigMid=.50, Dust=.30, Streak=0, EdgeAmt=0, InkAmt=0, NStr=.3), dict(DustCol=(.52,.37,.23,1), Tint=(1.35,1.27,1.22,1)), R)
if "place" in W:
    EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); M = "/Game/Colosseum/Meshes/"; mats = dict(SM_Floor="M_Ground", SM_Paving="MI_Paving", SM_PavingDark="MI_PavingDark", SM_Pebbles="MI_Pebble", SM_PebblesDark="MI_PebbleDark", SM_Rubble="MI_Basalt")
    for a in EAS.get_all_level_actors():
        if any(str(t) == "ColKit" for t in a.tags) and str(a.get_folder_path()) == "Colosseum/Floor": EAS.destroy_actor(a)
    for n, k in mats.items():
        s = unreal.load_asset(M+n); s.set_material(0, unreal.load_asset(D+"/"+k)); s.get_editor_property("body_setup").set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_DEFAULT)
        x = EAS.spawn_actor_from_object(s, unreal.Vector(0, 0, 0)); x.tags = ["ColKit"]; x.set_folder_path("Colosseum/Floor"); c = x.static_mesh_component; c.set_mobility(unreal.ComponentMobility.STATIC); c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION); c.set_editor_property("cast_shadow", True); EAL.save_loaded_asset(s); print(n, s.get_num_triangles(0))
    q = EAS.spawn_actor_from_object(unreal.load_asset("/Engine/BasicShapes/Cube"), unreal.Vector(0, 0, -50)); q.set_actor_scale3d(unreal.Vector(252, 252, 1)); q.set_actor_label("FlatWalk"); q.set_actor_hidden_in_game(True); q.set_is_temporarily_hidden_in_editor(True); q.static_mesh_component.set_editor_property("cast_shadow", False); q.static_mesh_component.set_visibility(False); q.tags = ["ColKit"]; q.set_folder_path("Colosseum/Floor")
if "mat" in W or "inst" in W:
    for n, lo, hi in (("MI_Paving", (.19,.140,.105,1), (.47,.395,.315,1)), ("MI_PavingDark", (.060,.048,.052,1), (.165,.138,.135,1))):
        q = unreal.load_asset(D+"/"+n); MEL.set_material_instance_parent(q, unreal.load_asset(D+"/M_Slab")); MEL.clear_all_material_instance_parameters(q); [MEL.set_material_instance_vector_parameter_value(q, k, unreal.LinearColor(*v)) for k, v in (("Lo", lo), ("Hi", hi))]; MEL.update_material_instance(q); EAL.save_loaded_asset(q, False)
    for n in ("SM_Paving", "SM_PavingDark"): s = unreal.load_asset("/Game/Colosseum/Meshes/"+n); s.set_material(0, unreal.load_asset(D+"/MI_"+n[3:])); EAL.save_loaded_asset(s, False); print(n, s.get_material(0).get_name())
