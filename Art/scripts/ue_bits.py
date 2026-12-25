import unreal
W0=["SM_Bit%d"%i for i in range(1,9)]
open(r"C:\BattleOfGods\Art\scripts\_what.txt","w").write(" ".join(W0)); exec(open(r"C:\BattleOfGods\Art\scripts\ue_import.py").read())
for n in W0:
    m=unreal.load_asset("/Game/Colosseum/Meshes/"+n); ns=m.get_editor_property("nanite_settings"); ns.set_editor_property("enabled",False); m.set_editor_property("nanite_settings",ns)
    for i in range(len(m.static_materials)): m.set_material(i,unreal.load_asset("/Game/Characters/Hero/MI_HeroShield"))
    EAL.save_loaded_asset(m); b=m.get_bounding_box(); print("GEAR",n,b.min.to_tuple(),b.max.to_tuple())
b=unreal.load_asset("/Game/Colosseum/Meshes/SM_Shield").get_bounding_box(); print("GEAR shield",b.min.to_tuple(),b.max.to_tuple())
k=unreal.load_asset("/Game/Characters/Hero/SK_Hero"); print("GEAR sk",k.get_bounds().origin.to_tuple(),k.get_bounds().box_extent.to_tuple())
