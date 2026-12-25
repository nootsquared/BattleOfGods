import unreal, json
exec(open(r"C:\BattleOfGods\Art\scripts\ue_mats.py").read().split("S = stone(); G = gold()")[0])
tab = json.load(open(r"C:\BattleOfGods\Art\mocap\clips.json")); fl = [c for g in "EIST" for c in tab[g]]; nE, nI, nS, nT = [len(tab[g]) for g in "EIST"]
arr = "static const int2 CL[%d] = {%s};" % (len(fl), ",".join("int2(%d,%d)" % tuple(c) for c in fl))
SKIN = arr+"""
struct S { Texture2D<float4> T; float h(float a, float b){ return frac(sin(a*91.37+b*47.13+3.1)*4375.85); }
float3x4 bone(int b, int2 c, float t){ float f = frac(t/(c.y/20.0))*c.y; int i = min((int)f, c.y-1), j = (i+1)%%c.y; float w = f-i; int x = b*3; return float3x4(lerp(T.Load(int3(x,c.x+i,0)),T.Load(int3(x,c.x+j,0)),w), lerp(T.Load(int3(x+1,c.x+i,0)),T.Load(int3(x+1,c.x+j,0)),w), lerp(T.Load(int3(x+2,c.x+i,0)),T.Load(int3(x+2,c.x+j,0)),w)); } };
S s; s.T = Tex; float r = Rnd; float r2 = s.h(r,1), r3 = s.h(r,2), r4 = s.h(r,3);
// every spectator lives on their own clock: rises into a cheer, settles, picks something new
float P = lerp(9, 19, r2); float cy = Time/P + r3*37; float k = floor(cy), f = frac(cy); float e = smoothstep(.22-.10*Mood, .30-.10*Mood, f)*(1-smoothstep(.66+.18*Mood*r4, .75+.18*Mood*r4, f)); 
int nI = Sit > .5 ? %d : %d, bI = Sit > .5 ? %d : %d, nE = Sit > .5 ? %d : %d, bE = Sit > .5 ? %d : 0;
e = max(e, smoothstep(r4*.5, r4*.5+.45, Roar)); int ci = bI + min(nI-1, (int)(s.h(r, floor(cy+.5)+5)*nI)); int ce = bE + min(nE-1, (int)(s.h(r+.31, k+9)*nE)); float rate = lerp(.88, 1.14, r4); float t = Time*rate + r2*60;
int a = (int)round(UV0.x), b = (int)round(1-UV0.y); float w = UV1.x, sw = 1-UV1.y;
float3x4 M = s.bone(a, CL[ci], t)*w*(1-e); M += s.bone(a, CL[ce], t)*w*e; if (w < .999) { M += s.bone(b, CL[ci], t)*(1-w)*(1-e); M += s.bone(b, CL[ce], t)*(1-w)*e; }
float3 q = mul(M, float4(LP, 1)); float g = Time*2.6 + r*60; q += sw*float3(sin(g+LP.z*.05)*9 + sin(g*2.3+LP.z*.11)*4, cos(g*.8+LP.x*.04)*8, sin(g*1.9+LP.x*.09)*4)*(.4+.6*Mood);
NL = normalize(mul((float3x3)M, LN)); return q-LP;
""" % (nS, nI, nE+nI, nE, nT, nE, nE+nI+nS)
COL = """
float r = Rnd; float3 h = frac(sin(float3(r*127.1+1, r*311.7+2, r*74.7+3))*43758.5453); float3 h2 = frac(sin(float3(r*269.5+4, r*183.3+5, r*419.2+6))*24634.6345); float g = Mask.g*4;
float3 sk[5] = {float3(.62,.38,.25), float3(.50,.28,.17), float3(.36,.19,.11), float3(.23,.115,.065), float3(.70,.46,.33)};
float3 ca[8] = {float3(.74,.66,.52), float3(.66,.55,.39), float3(.80,.74,.63), float3(.52,.30,.13), float3(.42,.115,.07), float3(.17,.18,.23), float3(.22,.20,.12), float3(.55,.37,.14)};
float3 cb[7] = {float3(.46,.045,.04), float3(.33,.03,.05), float3(.66,.36,.07), float3(.40,.04,.04), float3(.78,.71,.58), float3(.16,.19,.10), float3(.52,.30,.07)};
float3 ha[5] = {float3(.035,.025,.022), float3(.10,.055,.03), float3(.20,.10,.045), float3(.42,.39,.36), float3(.06,.04,.035)};
float3 c = sk[min(4,(int)(h.x*5))]; if (g > .5) c = ca[min(7,(int)(pow(h.y,1.25)*8))]*lerp(.82,1.1,h2.x); if (g > 1.5) c = cb[min(6,(int)(pow(h.z,1.4)*7))]*lerp(.85,1.15,h2.y); if (g > 2.5) c = ha[min(4,(int)(h2.z*5))]; if (g > 3.5) c = float3(.60,.33,.07);
c *= lerp(float3(.34,.24,.30), float3(1,1,1), smoothstep(.10,.85,Mask.r)); c = lerp(dot(c, float3(.3,.59,.11)).xxx*float3(1.06,1,.9), c, .82); return c*.66;
"""
def build(n, x):
    m = new(n); m.set_editor_property("two_sided", True); m.set_editor_property("tangent_space_normal", False); m.set_editor_property("used_with_instanced_static_meshes", True)
    tex = ex(m, unreal.MaterialExpressionTextureObjectParameter, -1200, 0, parameter_name="Anim", texture=unreal.load_asset(f"/Game/Colosseum/Crowd/T_Crowd_{x}"), sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR); rn = ex(m, unreal.MaterialExpressionPerInstanceRandom, -1200, 100)
    I = dict(LP=ex(m, unreal.MaterialExpressionPreSkinnedPosition, -1200, 200), LN=ex(m, unreal.MaterialExpressionPreSkinnedNormal, -1200, 300), UV0=ex(m, unreal.MaterialExpressionTextureCoordinate, -1200, 400, coordinate_index=0), UV1=ex(m, unreal.MaterialExpressionTextureCoordinate, -1200, 500, coordinate_index=1), Rnd=rn, Time=ex(m, unreal.MaterialExpressionTime, -1200, 600), Tex=tex, Mood=sc(m, "Mood", .75, 700), Sit=sc(m, "Sit", 0, 760), Roar=ex(m, unreal.MaterialExpressionCollectionParameter, -1200, 820, collection=unreal.load_asset("/Game/Colosseum/Materials/MPC_Crowd"), parameter_name="Roar"))
    c = custom(m, SKIN, I, extra=[("NL", CT.CMOT_FLOAT3)], x=-700); TS = unreal.MaterialVectorCoordTransformSource
    def tr(pin, y): t = ex(m, unreal.MaterialExpressionTransform, -400, y, transform_source_type=TS.TRANSFORMSOURCE_INSTANCE, transform_type=unreal.MaterialVectorCoordTransform.TRANSFORM_WORLD); assert MEL.connect_material_expressions(c, pin, t, ""); return t
    MEL.connect_material_property(tr("return", 0), "", P.MP_WORLD_POSITION_OFFSET); vi = ex(m, unreal.MaterialExpressionVertexInterpolator, -200, 200); assert MEL.connect_material_expressions(tr("NL", 200), "", vi, ""); 
    nn = custom(m, "return normalize(V)*(Side > 0 ? 1 : -1);", dict(V=vi, Side=ex(m, unreal.MaterialExpressionTwoSidedSign, -200, 400)), x=0, y=200); MEL.connect_material_property(nn, "", P.MP_NORMAL)
    v = ex(m, unreal.MaterialExpressionVertexColor, -900, 900); ap = ex(m, unreal.MaterialExpressionAppendVector, -700, 900); MEL.connect_material_expressions(v, "", ap, "A"); MEL.connect_material_expressions(v, "A", ap, "B"); MEL.connect_material_property(custom(m, COL, dict(Mask=ap, Rnd=rn), y=900), "", P.MP_BASE_COLOR)
    MEL.connect_material_property(sc(m, "Rough", 1, 1100), "", P.MP_ROUGHNESS); MEL.connect_material_property(sc(m, "Spec", 0, 1160), "", P.MP_SPECULAR); MEL.recompile_material(m); EAL.save_loaded_asset(m); return m
A = build("M_CrowdM", "M"); F = build("M_CrowdF", "F"); inst("MI_CrowdSit", A, dict(Sit=1)); print("crowd mat ok", fl)
