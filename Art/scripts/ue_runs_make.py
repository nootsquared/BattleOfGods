"""write the fitted runs as animation assets on the game skeleton"""
import unreal, json
R=json.load(open(r"C:\BattleOfGods\Saved\runs_new.json")); AT=unreal.AssetToolsHelpers.get_asset_tools(); EAL=unreal.EditorAssetLibrary; D="/Game/Characters/Hero/Runs"; sk=unreal.load_asset("/Game/Characters/Mannequins/Anims/Unarmed/MM_Idle").get_editor_property("skeleton")
for n,r in R.items():
    k="RUN_"+n; p=f"{D}/{k}"
    if EAL.does_asset_exist(p): EAL.delete_asset(p)
    f=unreal.AnimSequenceFactory(); f.set_editor_property("target_skeleton",sk); s=AT.create_asset(k,D,unreal.AnimSequence,f); c=s.controller if hasattr(s,"controller") else s.get_editor_property("controller"); N=len(r["P"])-1
    c.open_bracket("run"); c.set_number_of_frames(unreal.FrameNumber(N))
    for j,b in enumerate(r["B"]):
        if b=="root": continue
        c.add_bone_curve(b) if hasattr(c,"add_bone_curve") else c.add_bone_track(b)
        c.set_bone_track_keys(b,[unreal.Vector(*x[j][:3]) for x in r["P"]],[unreal.Quat(*x[j][3:]) for x in r["P"]],[unreal.Vector(1,1,1)]*(N+1))
    c.close_bracket(); EAL.save_loaded_asset(s); print(k,"len",s.get_play_length(),"keys",N,"tracks",len(r["B"]))
