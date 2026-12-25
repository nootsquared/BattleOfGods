import unreal
s = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_world_settings(); s.set_editor_property("default_game_mode", unreal.load_class(None, "/Script/BattleOfGods.HeroMode")); print("mode", s.get_editor_property("default_game_mode")); unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
