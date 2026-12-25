import unreal
EAS=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in EAS.get_all_level_actors():
    if isinstance(a,unreal.PlayerStart): a.set_actor_location(unreal.Vector(-10600,0,120),False,False); print("start moved")
    if any(str(t)=="ScaleRef" for t in a.tags):
        l=a.get_actor_location(); print("ref",l.x,l.y,l.z)
