import unreal
i = unreal.load_asset("/Game/Characters/Hero/MI_HeroGear"); o = i.get_editor_property("base_property_overrides"); o.set_editor_property("override_two_sided", True); o.set_editor_property("two_sided", True); i.set_editor_property("base_property_overrides", o); unreal.MaterialEditingLibrary.update_material_instance(i); unreal.EditorAssetLibrary.save_loaded_asset(i, False); print("two sided", i.get_editor_property("base_property_overrides").get_editor_property("two_sided"))
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); s = w.get_world_settings(); print("MODE was", w.get_name(), s.get_editor_property("default_game_mode"))
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    if isinstance(a, unreal.PlayerStart): print("START", a.get_actor_location(), a.get_actor_rotation())
