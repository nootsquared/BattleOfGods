import unreal
open(r"C:\BattleOfGods\Art\scripts\_what.txt","w").write("SM_Shield SM_Heap"); exec(open(r"C:\BattleOfGods\Art\scripts\ue_import.py").read())
for n,mt in(("SM_Shield","/Game/Characters/Hero/MI_HeroShield"),("SM_Heap","/Game/Colosseum/Materials/M_Ground")):
    m=unreal.load_asset("/Game/Colosseum/Meshes/"+n); ns=m.get_editor_property("nanite_settings"); ns.set_editor_property("enabled",False); m.set_editor_property("nanite_settings",ns)
    for i in range(len(m.static_materials)): m.set_material(i,unreal.load_asset(mt))
    EAL.save_loaded_asset(m); b=m.get_bounding_box(); print("GEAR",n,b.min,b.max)
b=unreal.load_asset("/Game/Colosseum/Meshes/SM_Spear").get_bounding_box(); print("GEAR spear",b.min,b.max); print("GEAR floor",[x.material_interface.get_name() for x in unreal.load_asset("/Game/Colosseum/Meshes/SM_Floor").static_materials])
