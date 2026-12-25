import unreal
v=float(open(r"C:\BattleOfGods\Art\scripts\_what.txt").read()); E=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in E.get_all_level_actors():
    if isinstance(a,unreal.PlayerStart): a.set_actor_rotation(unreal.Rotator(0,v,0),False); print("pitch",a.get_actor_rotation())
