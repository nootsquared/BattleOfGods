import unreal
EAL=unreal.EditorAssetLibrary; AT=unreal.AssetToolsHelpers.get_asset_tools(); D="/Game/Colosseum/Textures"
t=unreal.AssetImportTask(); t.filename=r"C:\BattleOfGods\Art\textures\T_CloudVol.png"; t.destination_path=D; t.automated=True; t.replace_existing=True; AT.import_asset_tasks([t]); a=unreal.load_asset(D+"/T_CloudVol")
for k,v in dict(srgb=False,compression_settings=unreal.TextureCompressionSettings.TC_VECTOR_DISPLACEMENTMAP,mip_gen_settings=unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS).items(): a.set_editor_property(k,v)
p=D+"/VT_Cloud"; v=unreal.load_asset(p) if EAL.does_asset_exist(p) else AT.create_asset("VT_Cloud",D,unreal.VolumeTexture,unreal.VolumeTextureFactory())
for k,x in dict(source2d_texture=a,source2d_tile_size_x=128,source2d_tile_size_y=128,srgb=False,compression_settings=unreal.TextureCompressionSettings.TC_VECTOR_DISPLACEMENTMAP,mip_gen_settings=unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS).items():
    try: v.set_editor_property(k,x)
    except Exception as e: print(k,str(e)[:150])
[EAL.save_loaded_asset(q,False) for q in (a,v)]; print("vol", v.get_editor_property("source2d_tile_size_x"), [x for x in dir(v) if "size" in x][:6])
