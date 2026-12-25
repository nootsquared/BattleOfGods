import unreal, json
m = unreal.load_asset("/Game/Colosseum/Meshes/SM_PavingDark"); L = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); L.load_level("/Game/Colosseum/Maps/Colosseum")
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    if isinstance(a, unreal.StaticMeshActor):
        c = a.static_mesh_component; s = c.static_mesh
        if s and "Paving" in s.get_name(): print("PV", a.get_actor_label(), s.get_name(), c.get_material(0).get_path_name(), [str(x.material_slot_name) for x in s.static_materials], c.get_editor_property("override_materials"))
q = unreal.load_asset("/Game/Colosseum/Materials/MI_Paving"); print("PV par", q.get_editor_property("parent"))
v = unreal.ProceduralMeshLibrary.get_section_from_static_mesh(m, 0, 0)[0]; json.dump([(p.x, p.y, p.z) for p in v], open(r"C:\BattleOfGods\Art\blend\probe.json", "w")); print("PV n", len(v))
