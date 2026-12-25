"""bring in the spear and give it the hero's drawn-metal look"""
import unreal
open(r"C:\BattleOfGods\Art\scripts\_what.txt","w").write("SM_Spear"); exec(open(r"C:\BattleOfGods\Art\scripts\ue_import.py").read())
src=open(r"C:\BattleOfGods\Art\scripts\ue_mats.py").read(); exec(src[:src.index("S = stone(); G = gold()")])
D="/Game/Characters/Hero"
def make(n,col,band,glow=0.,rough=.85,cord=0.):
    p=f"{D}/{n}"
    if EAL.does_asset_exist(p): EAL.delete_asset(p)
    m=new(n); I=dict(Mask=ex(m,unreal.MaterialExpressionVertexColor,-900,-600),Cam=ex(m,unreal.MaterialExpressionCameraVectorWS,-900,-500),VN=ex(m,unreal.MaterialExpressionVertexNormalWS,-900,-400),Time=ex(m,unreal.MaterialExpressionTime,-900,-300))
    I["Col"]=vc(m,"Col",(*col,1),0); I["Band"]=sc(m,"Band",band,100); I["Glow"]=sc(m,"Glow",glow,160); I["Heat"]=sc(m,"Heat",0.,220); I["Take"]=sc(m,"Take",0.,280)
    c=custom(m,"""
float3 N = normalize(VN), V = normalize(Cam); float3 R = reflect(-V,N); float t = R.z*.5+.5; float e = .035; float b = lerp(.62,1.0,smoothstep(.30-e,.30+e,t)); b = lerp(b,1.36,smoothstep(.62-e,.62+e,t)); b = lerp(b,1.08,smoothstep(.86-e,.86+e,t));
float3 c = Col*lerp(1,b,Band); c *= lerp(float3(.55,.45,.52),1,smoothstep(.15,.8,Mask.r)); c = lerp(c, c*1.45, Mask.g*.6*Band);
float3 hot = lerp(float3(1,.42,.06), float3(1,.10,.02), Heat); Em = Glow*lerp(float3(1,.60,.17), hot, saturate(Heat*1.4))*(.85+.15*sin(Time*1.7))*(1+Heat*1.2+Take*3.0); return saturate(c);""",I,extra=[("Em",CT.CMOT_FLOAT3)])
    MEL.connect_material_property(c,"return",P.MP_BASE_COLOR); MEL.connect_material_property(c,"Em",P.MP_EMISSIVE_COLOR); MEL.connect_material_property(sc(m,"Roughness",rough,1100),"",P.MP_ROUGHNESS); MEL.connect_material_property(sc(m,"Specular",.12,1160),"",P.MP_SPECULAR); MEL.recompile_material(m); EAL.save_loaded_asset(m); return m
M=dict(Wood=make("M_SpearWood",(.045,.030,.028),.5),Gold=make("M_SpearGold",(.62,.36,.075),1.),Steel=make("M_SpearSteel",(.60,.57,.50),1.),Leather=make("M_SpearCord",(.23,.022,.020),.35),Lit=make("M_SpearLit",(.9,.55,.12),0.,14.))
m=unreal.load_asset("/Game/Colosseum/Meshes/SM_Spear"); ns=m.get_editor_property("nanite_settings"); ns.set_editor_property("enabled",False); m.set_editor_property("nanite_settings",ns)
for i,q in enumerate(m.static_materials): m.set_material(i,M[str(q.material_slot_name)])
EAL.save_loaded_asset(m); b=m.get_bounding_box(); print("spear",b.min,b.max,[str(q.material_slot_name) for q in m.static_materials])
