"""The golden cape's silk: the dash's gold in flat tones, light running down the threads, a hem that burns away into strands."""
import unreal
exec(open(r"C:\BattleOfGods\Art\scripts\ue_dash.py").read().split("# VC.r age")[0])
def cape():
    n = "M_Cape"; p = f"{D}/{n}"
    if EAL.does_asset_exist(p): EAL.delete_asset(p)
    m = new(n); m.set_editor_property("two_sided", True); m.set_editor_property("blend_mode", BM.BLEND_MASKED); m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    B = dict(VC=ex(m, unreal.MaterialExpressionVertexColor, -1100, -500), WP=ex(m, unreal.MaterialExpressionWorldPosition, -900, 0), Time=ex(m, unreal.MaterialExpressionTime, -900, 0), UV=ex(m, unreal.MaterialExpressionTextureCoordinate, -900, 0), Cam=ex(m, unreal.MaterialExpressionCameraVectorWS, -900, 0), VN=ex(m, unreal.MaterialExpressionVertexNormalWS, -900, 0), Sd=ex(m, unreal.MaterialExpressionTwoSidedSign, -900, 0))
    c = custom(m, NOISE+PAL+"""
float u = UV.x, v = UV.y, eu = min(u,1-u); float3 N = normalize(VN)*(dot(VN,Cam) < 0 ? -1 : 1); float back = dot(VN,Cam) < 0 ? 1 : 0;
float3 Dk2 = float3(.40,.150,.016), Md2 = float3(.98,.46,.050), Hi2 = float3(1.75,.90,.16);
float sw = (f.b(float2(v*1.3, u*2+Time*.2), 2)-.5)*.10; float th = f.b(float2((u+sw)*34, v*.42 - Time*(.05+.30*VC.g)), 3), fine = f.b(float2((u+sw)*95, v*.55 - Time*(.08+.45*VC.g)), 3);
// hem: long flames of silk, each strand burnt to its own length
float s1 = f.b(float2(u*11+5, v*1.4 - Time*.35), 3), s2 = f.b(float2(u*46, v*2.2 - Time*.8), 3); float end = .80 + s1*.24 + (s2-.5)*.16*smoothstep(.72,.95,v); float d = end - v; float ds = eu*2.2 - .010*s2; Al = (d > 0 && ds > 0) ? 1 : 0;
float fold = (VC.r-.5)*2; float b = dot(N, normalize(float3(.53,.41,.74)))*.36 + .42 - fold*.62 + (th-.5)*.44 + (fine-.5)*.20 + VC.b*.5; b += smoothstep(.20,0,d)*.34;
float3 c = b < .17 ? Rim*2.0 : (b < .33 ? Dk2 : (b < .56 ? lerp(Dk2,Md2,.82) : (b < .74 ? Md2 : (b < .90 ? lerp(Md2,Hi2,.42) : Hi2))));
if (fine > .66 && b > .30) c = lerp(c, Hi2, .45); c *= back > .5 ? .50 : 1; float graze = abs(dot(N,normalize(Cam))); if (graze < .10) c = Rim; 
if (d < .010) c = Dk; else if (d < .030) c = Hi*1.15; if (ds < .020) c = Rim*1.4; else if (ds < .062) c = lerp(Md,Hi,.55); return c;""", B, extra=[("Al", CT.CMOT_FLOAT1)], y=400)
    MEL.connect_material_property(c, "return", P.MP_EMISSIVE_COLOR); MEL.connect_material_property(c, "Al", P.MP_OPACITY_MASK); MEL.recompile_material(m); EAL.save_loaded_asset(m); print(n, "ok")
cape()
