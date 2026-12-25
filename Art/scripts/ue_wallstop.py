import unreal, math
E = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); L = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if "Colosseum" not in unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_name(): L.load_level("/Game/Colosseum/Maps/Colosseum")
n = 0
for a in E.get_all_level_actors():
    if a.get_actor_label().startswith("WallStop"):
        p = a.get_actor_location(); r = math.hypot(p.x, p.y); a.set_actor_location(unreal.Vector(p.x*12200/r, p.y*12200/r, p.z), False, False); n += 1
print("WALLSTOP", n); L.save_current_level()
