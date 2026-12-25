import unreal
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level("/Game/Colosseum/Maps/Colosseum")
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); s = w.get_world_settings(); print("MODE was", s.get_editor_property("default_game_mode"))
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    if isinstance(a, unreal.PlayerStart): print("START", a.get_actor_location(), a.get_actor_rotation())
