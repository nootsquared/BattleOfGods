"""Torch smoke: many simulated puffs (puff_sim.py, puff_atlas.py) rise from each flame, swell, thin out and drift off."""
s = open(r"C:\BattleOfGods\Art\scripts\ue_life.py", encoding="utf8").read(); exec(s[:s.index('F = card("M_Flame"')])
TD = "/Game/Colosseum/Textures"; t = unreal.AssetImportTask(); t.filename = r"C:\BattleOfGods\Art\textures\T_Puff.png"; t.destination_path = TD; t.automated = True; t.replace_existing = True; unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t]); tex = unreal.load_asset(TD+"/T_Puff")
tex.set_editor_property("srgb", False); tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_BC7); tex.set_editor_property("address_x", unreal.TextureAddress.TA_CLAMP); tex.set_editor_property("address_y", unreal.TextureAddress.TA_CLAMP); EAL.save_loaded_asset(tex)
SM = """float2 p = float2((UV.x-.5)*W, (1-UV.y)*H)/3000; float2 gx = ddx(p), gy = ddy(p); float T_ = Time*.082+Seed*3.7; const int N = 22; float3 C = 0; float A = 0;
float breeze = .5+.5*sin(Time*.21+Seed)+.25*sin(Time*.47+Seed*2.3);
for (int k = 0; k < N; k++) { float q = T_+float(k)/N; float life = floor(q), a = frac(q); float2 id = float2(k*3.1+Seed*7, life*1.7+k); float r1 = f.h(id), r2 = f.h(id+11.3), r3 = f.h(id+23.9), r4 = f.h(id+37.1);
 float up = pow(a,.90); float y = .012+up*(.80+.14*r1); float x = y*y*(.10+.13*breeze)+(r2-.5)*.16*a+.030*sin(y*9-Time*.55+Seed*5)*smoothstep(0,.35,a); float size = lerp(.070,.42,pow(a,.70))*(.80+.45*r3);
 float an = (r4-.5)*1.1+(r1-.5)*.7*a; float cs = cos(an), sn = sin(an); float2 d = p-float2(x,y); d = float2(cs*d.x+sn*d.y, -sn*d.x+cs*d.y)/size; if (max(abs(d.x),abs(d.y)) > .5) continue;
 float fr = 5+a*57; float f0 = floor(fr), fb = fr-f0; float2 cuv = clamp(float2(d.x+.5,.5-d.y),.004,.996); float2 dx = gx/size/8, dy = gy/size/8;
 float4 s0 = Puff.SampleGrad(PuffSampler, (float2(fmod(f0,8), floor(f0/8))+cuv)/8, dx, dy), s1 = Puff.SampleGrad(PuffSampler, (float2(fmod(f0+1,8), floor((f0+1)/8))+cuv)/8, dx, dy); float4 s_ = lerp(s0,s1,fb); float2 m = r2 > .5 ? s_.xy : s_.zw;
 float o = smoothstep(0,.03,a)*pow(1-a,1.25)*(.62+.38*r3)*Dens; float al = m.y*o; float L = m.x/max(m.y,.001); float lit = smoothstep(.55,.86,L);
 float3 c = lerp(float3(.075,.062,.076), float3(.42,.355,.315), lit); c = lerp(c, float3(.46,.375,.31), .30*a); c += float3(.75,.27,.06)*exp(-y*17)*(1-.5*lit); C = C*(1-al)+c*al; A = A*(1-al)+al; }
Al = saturate(A)*smoothstep(.5,.42,abs(UV.x-.5))*smoothstep(0,.05,UV.y); return C/max(A,.001);"""
n = "M_Smoke"; m = new(n); m.set_editor_property("two_sided", True); m.set_editor_property("used_with_instanced_static_meshes", True); m.set_editor_property("blend_mode", BM.BLEND_TRANSLUCENT); m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
B = dict(WP=ex(m, unreal.MaterialExpressionWorldPosition, -900, 0), CP=ex(m, unreal.MaterialExpressionCameraPositionWS, -900, 0), Time=ex(m, unreal.MaterialExpressionTime, -900, 0), UV=ex(m, unreal.MaterialExpressionTextureCoordinate, -900, 0)); [B.__setitem__(k, sc(m, k, v)) for k, v in dict(W=1900, H=3000, Low=0, Seed=0, Dens=.60).items()]
c = custom(m, NOISE+BILL, dict(B, Obj=ex(m, unreal.MaterialExpressionObjectPositionWS, -900, 0))); MEL.connect_material_property(c, "", P.MP_WORLD_POSITION_OFFSET)
c = custom(m, NOISE+SM, dict(B, Puff=ex(m, unreal.MaterialExpressionTextureObjectParameter, -900, 0, parameter_name="Puff", texture=tex, sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)), extra=[("Al", CT.CMOT_FLOAT1)], y=400); MEL.connect_material_property(c, "return", P.MP_EMISSIVE_COLOR); MEL.connect_material_property(c, "Al", P.MP_OPACITY); MEL.recompile_material(m); EAL.save_loaded_asset(m); print("SMOKE ok")
for i in range(12):
    p = f"/Game/Colosseum/Materials/MI_Smoke{i}"
    if EAL.does_asset_exist(p): q = unreal.load_asset(p); MEL.update_material_instance(q); EAL.save_loaded_asset(q, False)
