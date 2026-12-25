import unreal
E=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); R=[a for a in E.get_all_level_actors() if a.get_actor_label().startswith("Ray") and any(str(t)=="Life" for t in a.tags)]; print("rays removed",len(R)); [E.destroy_actor(a) for a in R]
