import unreal,glob,os
EAL=unreal.EditorAssetLibrary; D="/Game/UI"; ts=[]
for f in [os.path.join(r"C:\BattleOfGods\Art\ui","i_"+w+".png") for w in "blades sunlash recall thunder chariot serpent wave brand hands star statue".split()]:
    t=unreal.AssetImportTask(); t.filename=f; t.destination_path=D; t.automated=True; t.replace_existing=True; t.save=False; ts.append(t)
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(ts); C=unreal.TextureCompressionSettings
for t in ts:
    n=os.path.basename(t.filename)[:-4]; a=unreal.load_asset(f"{D}/{n}")
    if isinstance(a,unreal.Texture2D): a.set_editor_property("compression_settings",C.TC_EDITOR_ICON); a.set_editor_property("mip_gen_settings",unreal.TextureMipGenSettings.TMGS_SIMPLE_AVERAGE if n[0]=="i" else unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS); a.set_editor_property("srgb",True); a.set_editor_property("never_stream",True); a.set_editor_property("lod_group",unreal.TextureGroup.TEXTUREGROUP_UI); a.set_editor_property("address_x",(unreal.TextureAddress.TA_WRAP if n=="f_stone" else unreal.TextureAddress.TA_CLAMP)); a.set_editor_property("address_y",(unreal.TextureAddress.TA_WRAP if n=="f_stone" else unreal.TextureAddress.TA_CLAMP)); a.set_editor_property("filter",unreal.TextureFilter.TF_TRILINEAR if n[0]=="i" else unreal.TextureFilter.TF_BILINEAR)
    EAL.save_loaded_asset(a,False)
print("UI imported",len(ts))
