import unreal
for n in ("SM_WaterStream","SM_AirKoi","SM_Field"):
    m=unreal.load_asset("/Game/Barrow/Meshes/"+n); print(n,m.get_num_lods(),m.get_num_uv_channels(0) if hasattr(m,"get_num_uv_channels") else "-")
    for h in (unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem),unreal.EditorStaticMeshLibrary):
        print(h, h.get_num_uv_channels(m,0), h.get_lod_build_settings(m,0).get_editor_property("use_full_precision_u_vs"))
    print([x for x in dir(m) if "lod" in x or "source" in x or "build" in x])
