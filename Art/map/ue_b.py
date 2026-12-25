"""Shared editor helpers for Barrow. In your editor script: import sys; sys.path[:0]=[r"C:\\BattleOfGods\\Art\\map",r"C:\\BattleOfGods\\Art\\scripts"]; from ue_b import *"""
import unreal, os, glob
EAL=unreal.EditorAssetLibrary; MEL=unreal.MaterialEditingLibrary; AT=unreal.AssetToolsHelpers.get_asset_tools(); D="/Game/Barrow"
def load(p): return unreal.load_asset(p if p.startswith("/") else D+"/"+p)
def _task(f,d,o=None):
    t=unreal.AssetImportTask(); t.filename=f; t.destination_path=d; t.automated=True; t.replace_existing=True; t.save=False
    if o: t.options=o
    return t
def meshes(names,nanite=True,mats={},folder="Meshes"):
    """brings in Art/map/fbx/<name>.fbx as /Game/Barrow/Meshes/<name>; mats: slot name -> material path (full, or relative to /Game/Barrow)"""
    o=unreal.FbxImportUI(); o.import_mesh=True; o.import_as_skeletal=False; o.import_materials=False; o.import_textures=False; o.import_animations=False; o.mesh_type_to_import=unreal.FBXImportType.FBXIT_STATIC_MESH; o.automated_import_should_detect_type=False
    s=o.static_mesh_import_data; s.combine_meshes=True; s.generate_lightmap_u_vs=False; s.auto_generate_collision=False; s.vertex_color_import_option=unreal.VertexColorImportOption.REPLACE; s.normal_import_method=unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS; s.build_nanite=nanite
    AT.import_asset_tasks([_task(rf"C:\BattleOfGods\Art\map\fbx\{n}.fbx",f"{D}/{folder}",o) for n in names])
    for n in names:
        m=load(f"{folder}/{n}")
        if not m: print("MISSING",n); continue
        for i,q in enumerate(m.static_materials):
            k=str(q.material_slot_name)
            if k in mats: m.set_material(i,load(mats[k]))
            else: print("no material for slot",k,"of",n)
        EAL.save_loaded_asset(m); b=m.get_bounding_box(); print("in",n,[round((b.max.x-b.min.x)/100,2),round((b.max.y-b.min.y)/100,2),round((b.max.z-b.min.z)/100,2)],"m")
def textures(names,normal=(),linear=()):
    """brings in Art/map/tex/<name>.png as /Game/Barrow/Textures/<name>"""
    AT.import_asset_tasks([_task(rf"C:\BattleOfGods\Art\map\tex\{n}.png",f"{D}/Textures") for n in names])
    for n in names:
        t=load("Textures/"+n)
        if n in normal: t.set_editor_property("compression_settings",unreal.TextureCompressionSettings.TC_NORMALMAP); t.set_editor_property("srgb",False)
        if n in linear: t.set_editor_property("compression_settings",unreal.TextureCompressionSettings.TC_MASKS); t.set_editor_property("srgb",False)
        EAL.save_loaded_asset(t)
def sounds(names):
    """brings in Art/map/snd/<name>.wav (48 kHz 16 bit) as /Game/Barrow/Sound/<name>"""
    AT.import_asset_tasks([_task(rf"C:\BattleOfGods\Art\map\snd\{n}.wav",f"{D}/Sound") for n in names]); [EAL.save_loaded_asset(load("Sound/"+n)) for n in names]
