"""step 2 of 2: import the stands and give them their materials"""
import unreal
EAL = unreal.EditorAssetLibrary; D = "/Game/Colosseum/Materials"
open(r"C:\BattleOfGods\Art\scripts\_what.txt","w").write("SM_Stage SM_Stand SM_Shaft"); exec(open(r"C:\BattleOfGods\Art\scripts\ue_import.py").read())
for n in ("SM_Stage","SM_Stand"):
    m = unreal.load_asset("/Game/Colosseum/Meshes/"+n); [m.set_material(i, unreal.load_asset(D+"/M_Stand"+dict(Marble="Stone",Gold="Gold",Basalt="Black")[str(q.material_slot_name)])) for i, q in enumerate(m.static_materials)]; b = m.get_editor_property("body_setup"); b.set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE); EAL.save_loaded_asset(m); print("stage", n, m.get_bounding_box().max, [str(q.material_slot_name) for q in m.static_materials])
m = unreal.load_asset("/Game/Colosseum/Meshes/SM_Shaft"); ns = m.get_editor_property("nanite_settings"); ns.set_editor_property("enabled", False); m.set_editor_property("nanite_settings", ns); m.set_material(0, unreal.load_asset(D+"/M_Shaft")); EAL.save_loaded_asset(m)
print("nanite", unreal.load_asset("/Game/Colosseum/Meshes/SM_Shaft").get_editor_property("nanite_settings").get_editor_property("enabled"), unreal.load_asset(D+"/M_StandStone").get_editor_property("used_with_nanite"))
print("stage ok")
