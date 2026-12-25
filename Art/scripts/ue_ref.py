import unreal
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); [EAS.destroy_actor(a) for a in EAS.get_all_level_actors() if any(str(t) == "ScaleRef" for t in a.tags)]
for i, (x, y) in enumerate(((-119, 2.4), (-117.5, -1.4), (-85, -52))):
    a = EAS.spawn_actor_from_object(unreal.load_asset("/Game/Colosseum/Crowd/SM_Crowd_ManTunic_L0"), unreal.Vector(x*100, y*100, 6), unreal.Rotator(0, 0, -90+i*40)); a.static_mesh_component.set_material(0, unreal.load_asset("/Game/Colosseum/Materials/M_CrowdM")); a.tags = ["ScaleRef"]; a.set_actor_label("ScaleRef")
