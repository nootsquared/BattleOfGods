import unreal, glob, os
W = open(r"C:\BattleOfGods\Art\scripts\_what.txt").read().split()
KEEP = {}
at = unreal.AssetToolsHelpers.get_asset_tools(); EAL = unreal.EditorAssetLibrary
def task(f, d, opt=None):
    t = unreal.AssetImportTask(); t.filename = f; t.destination_path = d; t.automated = True; t.replace_existing = True; t.save = False
    if opt: t.options = opt
    return t
tx = [task(f, "/Game/Colosseum/Textures") for f in [r"C:\BattleOfGods\Art\textures\\"[:-1]+w+".png" for w in W if w.startswith("T_")]]; at.import_asset_tasks(tx)
for p in EAL.list_assets("/Game/Colosseum/Textures"):
    t = unreal.load_asset(p); n = t.get_name()
    if n.endswith("_N"): t.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_NORMALMAP); t.set_editor_property("srgb", False); t.set_editor_property("lod_group", unreal.TextureGroup.TEXTUREGROUP_WORLD_NORMAL_MAP)
    if n in ("T_Hatch", "T_Cracks"): t.set_editor_property("srgb", False); t.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_MASKS)
o = unreal.FbxImportUI(); o.import_mesh = True; o.import_as_skeletal = False; o.import_materials = False; o.import_textures = False; o.import_animations = False; o.mesh_type_to_import = unreal.FBXImportType.FBXIT_STATIC_MESH; o.automated_import_should_detect_type = False
s = o.static_mesh_import_data; s.combine_meshes = True; s.generate_lightmap_u_vs = False; s.auto_generate_collision = False; s.vertex_color_import_option = unreal.VertexColorImportOption.REPLACE; s.normal_import_method = unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS; s.build_nanite = True
at.import_asset_tasks([task(f, "/Game/Colosseum/Meshes", o) for f in [r"C:\BattleOfGods\Art\export\\"[:-1]+w+".fbx" for w in W if w.startswith("SM_")]])
MI = {k: "/Game/Colosseum/Materials/"+("M_" if k in ("Dark", "Ember") else "MI_")+k for k in ("Marble", "Basalt", "Relief", "Gold", "Cloth", "Banner", "Iron", "Dark", "Ember")}; MI["Sand"] = "/Game/Colosseum/Materials/M_Sand"
for w in W:
    if w.startswith("SM_"):
        m = unreal.load_asset("/Game/Colosseum/Meshes/"+w)
        for i, q in enumerate(m.static_materials):
            k = str(q.material_slot_name)
            if k in MI: m.set_material(i, unreal.load_asset(MI[k]))
        EAL.save_loaded_asset(m); print("in", w)
