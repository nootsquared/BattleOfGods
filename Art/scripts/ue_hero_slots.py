# point the hero mesh at its finished materials, without touching the materials themselves
import unreal
D = "/Game/Characters/Hero"; EAL = unreal.EditorAssetLibrary; MEL = unreal.MaterialEditingLibrary; h = unreal.load_asset(D+"/MI_HeroHair")
for n, c in dict(Root=(.012, .0065, .005), Mid=(.055, .029, .017), Tip=(.125, .068, .036), Shine=(.20, .115, .062)).items(): MEL.set_material_instance_vector_parameter_value(h, n, unreal.LinearColor(*c, 1))
MEL.update_material_instance(h); EAL.save_loaded_asset(h, False); m = unreal.load_asset(D+"/SK_Hero"); L = []
for x in m.get_editor_property("materials"): q = x.copy(); q.set_editor_property("material_interface", unreal.load_asset(D+"/"+str(x.get_editor_property("material_slot_name")))); L.append(q)
m.set_editor_property("materials", L); EAL.save_loaded_asset(m, False); print("HEROSLOTS", [x.get_editor_property("material_interface").get_name() for x in m.get_editor_property("materials")])
for n, k in dict(MI_HeroHair=dict(Specular=0, Roughness=1), MI_HeroGear=dict(NStr=.45), MI_HeroCloth=dict(NStr=.5), MI_HeroShield=dict(NStr=.6)).items():
    i = unreal.load_asset(D+"/"+n); [MEL.set_material_instance_scalar_parameter_value(i, a, v) for a, v in k.items()]; MEL.update_material_instance(i); EAL.save_loaded_asset(i, False)
