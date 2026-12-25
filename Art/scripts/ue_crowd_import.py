import unreal, json
exec(open(r"C:\BattleOfGods\Art\scripts\ue_mats.py").read().split("S = stone(); G = gold()")[0])
V = ["ManTunic", "ManToga", "Elder", "Woman", "Veiled", "Waver"]; DM = "/Game/Colosseum/Crowd"
def task(f, o=None):
    t = unreal.AssetImportTask(); t.filename = f; t.destination_path = DM; t.automated = True; t.replace_existing = True; t.save = False
    if o: t.options = o
    return t
o = unreal.FbxImportUI(); o.import_mesh = True; o.import_as_skeletal = False; o.import_materials = False; o.import_textures = False; o.import_animations = False; o.mesh_type_to_import = unreal.FBXImportType.FBXIT_STATIC_MESH; o.automated_import_should_detect_type = False
s = o.static_mesh_import_data; s.combine_meshes = True; s.generate_lightmap_u_vs = False; s.auto_generate_collision = False; s.vertex_color_import_option = unreal.VertexColorImportOption.REPLACE; s.normal_import_method = unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS; s.build_nanite = False; s.remove_degenerates = False
AT.import_asset_tasks([task(rf"C:\BattleOfGods\Art\export\SM_Crowd_{v}_L{k}.fbx", o) for v in V for k in range(4)]); AT.import_asset_tasks([task(rf"C:\BattleOfGods\Art\textures\T_Crowd_{x}.exr") for x in "MF"])
for x in "MF":
    t = unreal.load_asset(f"{DM}/T_Crowd_{x}"); t.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_HDR); t.set_editor_property("mip_gen_settings", unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS); t.set_editor_property("filter", unreal.TextureFilter.TF_NEAREST); t.set_editor_property("srgb", False); t.set_editor_property("never_stream", True); t.set_editor_property("power_of_two_mode", unreal.TexturePowerOfTwoSetting.NONE); EAL.save_loaded_asset(t); print("tex", x, t.blueprint_get_size_x(), t.blueprint_get_size_y())
SMS = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
for v in V:
    m = unreal.load_asset(f"{DM}/SM_Crowd_{v}_L0")
    for k in range(4): q = unreal.load_asset(f"{DM}/SM_Crowd_{v}_L{k}"); b = SMS.get_lod_build_settings(q, 0); b.set_editor_property("use_full_precision_u_vs", True); b.set_editor_property("recompute_normals", False); SMS.set_lod_build_settings(q, 0, b)
    for k in (1, 2, 3): SMS.set_lod_from_static_mesh(m, k, unreal.load_asset(f"{DM}/SM_Crowd_{v}_L{k}"), 0, True)
    SMS.set_lod_screen_sizes(m, [1.0, .075, .034, .017]); EAL.save_loaded_asset(m); print(v, SMS.get_lod_count(m), m.get_num_triangles(0), m.get_num_triangles(3), "uvs", SMS.get_num_uv_channels(m, 0))
