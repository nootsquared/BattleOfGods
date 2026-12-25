import unreal
E=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
[E.destroy_actor(a) for a in E.get_all_level_actors() if any(str(t)=="ScaleRef" for t in a.tags) or a.get_actor_label()=="ShotCam"]
L=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); L.save_current_level(); L.editor_set_viewport_realtime(False); print("clean")
