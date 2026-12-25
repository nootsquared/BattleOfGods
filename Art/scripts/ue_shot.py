import unreal, json, math, os
C = json.load(open(r"C:\BattleOfGods\Art\scripts\_shot.json")); UES = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
f = C["out"]
if os.path.exists(f): os.remove(f)
e = unreal.Vector(*[v*100 for v in C["eye"]]); t = unreal.Vector(*[v*100 for v in C["to"]]); r = unreal.MathLibrary.find_look_at_rotation(e, t); UES.set_level_viewport_camera_info(e, r)
LES = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); LES.editor_set_game_view(True); LES.editor_set_viewport_realtime(True)
unreal.SystemLibrary.execute_console_command(None, "r.ScreenPercentage 100")
cam = next((a for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors() if a.get_actor_label() == "ShotCam"), None)
if not cam: cam = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).spawn_actor_from_class(unreal.CameraActor, e, r); cam.set_actor_label("ShotCam")
cam.set_actor_location_and_rotation(e, r, False, False); cam.camera_component.set_field_of_view(C.get("fov", 80)); cam.camera_component.set_editor_property("constrain_aspect_ratio", False)
unreal.AutomationLibrary.take_high_res_screenshot(C.get("w", 1600), C.get("h", 900), f, cam, delay=C.get("delay", 1.5))
