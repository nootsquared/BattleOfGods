"""Golden dash: trail, ground sun and the gold that floods over his body. Flat tones, clean edges, dark amber rim: the game's drawn look."""
import unreal
exec(open(r"C:\BattleOfGods\Art\scripts\ue_life.py").read().split("BILL = ")[0])
def fx(n, code, vecs={}, params={}, skel=False, world=False):
    p = f"{D}/{n}"
    if EAL.does_asset_exist(p): EAL.delete_asset(p)
    m = new(n); m.set_editor_property("two_sided", True); m.set_editor_property("blend_mode", BM.BLEND_TRANSLUCENT); m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    if skel: m.set_editor_property("used_with_skeletal_mesh", True); m.set_editor_property("used_with_morph_targets", True)
    v = ex(m, unreal.MaterialExpressionVertexColor, -1100, -500); B = dict(VC=v, WP=ex(m, unreal.MaterialExpressionWorldPosition, -900, 0), Time=ex(m, unreal.MaterialExpressionTime, -900, 0), CP=ex(m, unreal.MaterialExpressionCameraPositionWS, -900, 0), UV=ex(m, unreal.MaterialExpressionTextureCoordinate, -900, 0), Cam=ex(m, unreal.MaterialExpressionCameraVectorWS, -900, 0), VN=ex(m, unreal.MaterialExpressionVertexNormalWS, -900, 0))
    [B.__setitem__(k, sc(m, k, x)) for k, x in params.items()]; [B.__setitem__(k, vc(m, k, x)) for k, x in vecs.items()]
    c = custom(m, NOISE+code, B, extra=[("Al", CT.CMOT_FLOAT1)], y=400); MEL.connect_material_property(c, "return", P.MP_EMISSIVE_COLOR); MEL.connect_material_property(c, "Al", P.MP_OPACITY); MEL.recompile_material(m); EAL.save_loaded_asset(m); print(n, "ok")
PAL = "float3 Rim = float3(.13,.030,.006), Dk = float3(.40,.105,.010), Md = float3(1.05,.37,.030), Hi = float3(2.1,1.08,.20); float e = .035;"
# VC.r age 0..1, VC.g kind (0 body of light, .25 spark, .5 hot heart, 1 ribbon), VC.b seed. UV.x metres along, UV.y across
fx("M_DashTrail", PAL+"""
float a = VC.r, k = VC.g, s = VC.b*37; float v = abs(UV.y-.5)*2; float3 c; 
if (k > .2 && k < .3) { Al = 1; float q = v; c = q > .72 ? Dk : (q > .36 ? Md : Hi); return c; }
float near = smoothstep(340,190,length(WP-CP));
if (k > .9) { float d = (1-v) - near*1.2; Al = smoothstep(0,.10,d)*lerp(1,.7,a); c = d < .22 ? Dk : lerp(Hi, Md, smoothstep(.1,.8,a)); return c; }
// long threads drawn out along the way he went; the sheet tears open between them as it cools
float2 q = float2(UV.x*.42 - Time*1.5 + s, UV.y*3.6 + s*1.7); float w = f.b(q*float2(1,.6)+7, 3); float n = f.b(q + float2(0,(w-.5)*1.7), 4), n2 = f.b(float2(UV.x*1.3 - Time*3.2 + s, UV.y*13 + (w-.5)*4 + s*2), 3);
float body = n*.72 + n2*.42; float hot = saturate(1-a*3.2); float d = body - lerp(.27,.80,pow(a,.9)) + hot*.16 - pow(v,3)*.42 - near*.9; Al = smoothstep(0,.022,d)*lerp(.96,.72,a);
float lift = d + hot*.07 + (n2-.5)*.22 + (k > .4 ? .04 : 0); c = d < .022 ? Rim*1.6 : (lift < .13 ? Dk*1.25 : (lift < .40 ? Md : (lift < .60 ? lerp(Md,Hi,.45) : Hi))); return lerp(c, c*.8, a);""")
# a sun struck into the ground: ring, short rays, gone as it widens
fx("M_DashSun", PAL+"""
float2 p = (UV-.5)*2; float r = length(p), an = atan2(p.y,p.x)/6.28318; float t = T; float n = f.b(float2(an*18, r*3-t*2), 3); float w = .10*(1-t)*(1-t)+.004; float ring = abs(r-.60)-w-(n-.5)*.07*(1-t); float id = frac(an*16)-.5; float long_ = step(.5,frac(an*8)); float tip = .66+(long_ ? .30 : .18)*smoothstep(0,.35,t)*(1-t*.3); float ray = abs(id)*6.28318*r/16*2 - (tip-r)*.30*(1-t); float rayd = (r < .66 || r > tip) ? 1 : ray; float d = -min(ring, rayd); d -= (n-.35)*t*.20; Al = smoothstep(0,.006,d)*smoothstep(1,.7,t); float3 c = d < .012 ? Rim : (d < .035 ? Dk : (d < .07 ? Md : Hi)); return c;""", params=dict(T=0.))
# gold over the body: a torn edge sweeps along the way he goes. Cover 0 none, 1.25 all
fx("M_DashBody", PAL+"""
float3 q = WP-Mid.xyz; float along = dot(q, Dir.xyz)/80, h = q.z/190; float n = f.b(float2(dot(q.xy,float2(.7,.7))*.055+q.z*.018, q.z*.050-dot(q.xy,float2(.7,-.7))*.035-Time*.6), 4); float g = Cover*1.5-.62 - along*.28 + h*.18 - (n-.5)*1.25; float d = g; Al = smoothstep(0,.02,d); float f1 = pow(1-saturate(dot(normalize(VN),normalize(Cam))), 1.6); float b = dot(normalize(VN), normalize(float3(.53,.41,.74)))*.55+f1*.55+(n-.5)*.25+.30; float3 c = b < .36 ? Dk : (b < .62 ? Md*.62 : (b < .80 ? Md : Hi)); c = d < .05 ? Hi*1.4 : c; return c;""", params=dict(Cover=0.), vecs=dict(Dir=(1,0,0,0), Mid=(0,0,0,0)), skel=True)
