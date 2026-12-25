import unreal
unreal.EditorLoadingAndSavingUtils.load_map("/Game/Colosseum/Maps/Colosseum")
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    n=a.get_class().get_name()
    if any(k in n for k in("Light","Fog","Sky","PostProcess","Atmos","Cloud")): 
        c=a.get_component_by_class(unreal.LightComponentBase); print("LQ",n,a.get_actor_label(),c and (c.get_editor_property("intensity"),str(c.get_editor_property("mobility"))), c and n=="SkyLight" and c.get_editor_property("real_time_capture"))
    if a.get_actor_label()=="SkyDome": m=a.static_mesh_component.get_material(0); print("LQ dome",m.get_path_name(),a.static_mesh_component.get_editor_property("mobility"),[str(x) for x in unreal.MaterialEditingLibrary.get_scalar_parameter_names(m)])
