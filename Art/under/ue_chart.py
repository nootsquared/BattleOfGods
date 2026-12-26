"""the map on screen and the picture of Barrow in the menu -> /Game/UI"""
import unreal,os
EAL=unreal.EditorAssetLibrary; ts=[]
for f in (*[r"C:\BattleOfGods\Art\map\tex\%s.png"%n for n in ("t_under","t_underb","m_man","m_cone")], r"C:\BattleOfGods\Art\ui\m_under.png"):
    if not os.path.exists(f): print("no",f); continue
    t=unreal.AssetImportTask(); t.filename=f; t.destination_path="/Game/UI"; t.automated=True; t.replace_existing=True; t.save=False; ts.append(t)
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(ts)
for t in ts:
    n=os.path.basename(t.filename)[:-4]; a=unreal.load_asset("/Game/UI/"+n); a.set_editor_property("compression_settings",unreal.TextureCompressionSettings.TC_EDITOR_ICON); a.set_editor_property("mip_gen_settings",unreal.TextureMipGenSettings.TMGS_SIMPLE_AVERAGE); a.set_editor_property("power_of_two_mode",unreal.TexturePowerOfTwoSetting.PAD_TO_POWER_OF_TWO if False else unreal.TexturePowerOfTwoSetting.NONE); a.set_editor_property("srgb",True); a.set_editor_property("never_stream",True); a.set_editor_property("lod_group",unreal.TextureGroup.TEXTUREGROUP_UI); EAL.save_loaded_asset(a,False)
print("chart imported",len(ts))
