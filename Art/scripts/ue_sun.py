import unreal
E = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); L = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if "Colosseum" not in unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_name(): L.load_level("/Game/Colosseum/Maps/Colosseum")
for a in E.get_all_level_actors():
    if isinstance(a, unreal.DirectionalLight):
        c = a.light_component; print("SUN", c.get_editor_property("light_source_angle"), c.get_editor_property("light_source_soft_angle")); c.set_editor_property("light_source_angle", 2.2)
L.save_current_level()
