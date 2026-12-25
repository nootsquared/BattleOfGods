import unreal, os
at = unreal.AssetToolsHelpers.get_asset_tools(); EAL = unreal.EditorAssetLibrary; D = "/Game/Characters/Hero"
W = open(r"C:\BattleOfGods\Art\scripts\_hero_what.txt").read().split()
def task(f, d, o=None):
    t = unreal.AssetImportTask(); t.filename = f; t.destination_path = d; t.automated = True; t.replace_existing = True; t.save = False
    if o: t.options = o
    return t
if "tex" in W:
    F = [rf"C:\BattleOfGods\Art\textures\T_Hero_{a}_{b}.png" for a in ("Skin", "Gear", "Cloth", "Shield") for b in "DNM"]; at.import_asset_tasks([task(f, D+"/Textures") for f in F])
    for f in F:
        n = os.path.basename(f)[:-4]; t = unreal.load_asset(f"{D}/Textures/{n}")
        if n.endswith("_N"): t.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_NORMALMAP); t.set_editor_property("srgb", False); t.set_editor_property("lod_group", unreal.TextureGroup.TEXTUREGROUP_CHARACTER_NORMAL_MAP); t.set_editor_property("flip_green_channel", False)
        elif n.endswith("_M"): t.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_BC7); t.set_editor_property("srgb", False); t.set_editor_property("lod_group", unreal.TextureGroup.TEXTUREGROUP_CHARACTER)
        else: t.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_BC7); t.set_editor_property("lod_group", unreal.TextureGroup.TEXTUREGROUP_CHARACTER)
        EAL.save_loaded_asset(t); print(n, t.blueprint_get_size_x(), t.blueprint_get_size_y())
if "mesh" in W:
    sk = unreal.load_asset("/Game/Characters/Mannequins/Meshes/SK_Mannequin"); print("skeleton", sk)
    o = unreal.FbxImportUI(); o.import_mesh = True; o.import_as_skeletal = True; o.mesh_type_to_import = unreal.FBXImportType.FBXIT_SKELETAL_MESH; o.automated_import_should_detect_type = False; o.import_materials = False; o.import_textures = False; o.import_animations = False; o.create_physics_asset = False; o.skeleton = sk
    s = o.skeletal_mesh_import_data; 
    for a, v in dict(import_morph_targets=True, vertex_color_import_option=unreal.VertexColorImportOption.REPLACE, normal_import_method=unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS, use_t0_as_ref_pose=False, update_skeleton_reference_pose=False).items():
        try: s.set_editor_property(a, v)
        except Exception as e: print("no option", a)
    if 1: pass
    at.import_asset_tasks([task(r"C:\BattleOfGods\Art\hero\SK_Hero.fbx", D, o)]); m = unreal.load_asset(D+"/SK_Hero"); print("mesh", m, m and m.get_editor_property("skeleton")); b = m.get_bounds(); print("bounds", b.box_extent, b.origin, "morphs", m.get_all_morph_target_names())
    [EAL.save_loaded_asset(x) for x in (m, m.get_editor_property("skeleton"))]
