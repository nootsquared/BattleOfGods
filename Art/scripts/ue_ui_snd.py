import unreal,glob,os
EAL=unreal.EditorAssetLibrary; ts=[]
for f in glob.glob(r"C:\BattleOfGods\Art\ui\S_UI_*.wav"):
    n=os.path.basename(f)[:-4]
    if n in("S_UI_Hover","S_UI_Press","S_UI_Horn","S_UI_Ready","S_UI_Warn"): continue
    t=unreal.AssetImportTask(); t.filename=f; t.destination_path="/Game/UI"; t.automated=True; t.replace_existing=True; t.save=False; ts.append(t)
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(ts)
for t in ts: a=unreal.load_asset("/Game/UI/"+os.path.basename(t.filename)[:-4]); print("ui",a.get_name(),round(a.get_editor_property("duration"),2),EAL.save_loaded_asset(a,False))
for p in ["/Game/UI/S_UI_"+n for n in("Hover","Press","Horn","Ready","Warn")]+["/Game/Under/Sound/RoundWon","/Game/Under/Sound/RoundLost"]:      # the old struck tones: nothing plays them any more
    if EAL.does_asset_exist(p): print("gone",p,EAL.delete_asset(p))
