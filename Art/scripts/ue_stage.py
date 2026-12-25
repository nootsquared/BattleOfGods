"""Lobby and title pieces: import the stands, make the light shaft and the title plate materials."""
import unreal
exec(open(r"C:\BattleOfGods\Art\scripts\ue_life.py").read().split("BILL = ")[0])
# step 1 of 2: materials only. Never load the meshes here: rebuilding a material in use crashes the editor. Then run ue_stage_mesh.py
SH = """float h = 1-UV.y; float3 D = normalize(float3((CP-WP).xy,0)), N = normalize(float3((WP-C.xyz).xy,0)); float rim = abs(dot(N,D)); float t = Time; float2 q = N.xy;
// tall tongues of light in two flat tones with clean edges, drifting round the ring
float s1 = f.b(q*2.3+float2(Seed+t*.10, Seed-t*.07),2); float top = .26+.95*smoothstep(.22,.72,s1)+.05*sin(t*1.4+Seed); float e = .012; float a1 = smoothstep(top+e,top-e,h), a2 = smoothstep(top*.60+e,top*.60-e,h), a3 = smoothstep(top*.30+e,top*.30-e,h); float side = smoothstep(.10,.16,rim); float fade = saturate(1.12-h);
float2 g = float2(UV.x*18, h*6-t*.38); float2 id = floor(g); float2 o = float2(f.h(id+Seed), f.h(id+7.7+Seed))-.5; float2 dd = abs(frac(g)-.5-o*.5)*float2(1,.75); float on = step(.80,f.h(id+3.1+Seed)); float sp = step(dd.x+dd.y,.065)*on*step(h,.93);
Al = 1; return (float3(1.0,.46,.09)*(a1*.13+a2*.13+a3*.20)*side*fade + float3(1.4,.86,.30)*sp*side)*Amt;"""
card("M_Shaft", None, SH, params=dict(Amt=1., Seed=0.), vecs=dict(C=(0,0,0,0)))
def plate(n, tex):
    m = new(n); m.set_editor_property("two_sided", True); m.set_editor_property("blend_mode", BM.BLEND_TRANSLUCENT); m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    s = ex(m, unreal.MaterialExpressionTextureSample, -700, 0, texture=unreal.load_asset("/Game/UI/"+tex)); g = sc(m, "Glow", 1.); a = sc(m, "Amt", 1.)
    u = ex(m, unreal.MaterialExpressionMultiply, -300, 0); MEL.connect_material_expressions(s, "RGB", u, "A"); MEL.connect_material_expressions(g, "", u, "B"); MEL.connect_material_property(u, "", P.MP_EMISSIVE_COLOR)
    v = ex(m, unreal.MaterialExpressionMultiply, -300, 300); MEL.connect_material_expressions(s, "A", v, "A"); MEL.connect_material_expressions(a, "", v, "B"); MEL.connect_material_property(v, "", P.MP_OPACITY); MEL.recompile_material(m); EAL.save_loaded_asset(m)
plate("M_Title", "t_title"); plate("M_Shade", "t_shade")
GREY = (.185,.18,.172)   # one plain grey stone everywhere, plain on purpose
F3 = [flat("M_Stand"+k, GREY, .95) for k in ("Stone","Gold","Black")]
for n in ("M_StandStone","M_StandGold","M_StandBlack"):
    q = unreal.load_asset(D+"/"+n); q.set_editor_property("used_with_nanite", True); MEL.recompile_material(q); EAL.save_loaded_asset(q)
print("mats ok")
