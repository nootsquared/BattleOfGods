"""Bring the cast sounds in: /Game/Casts/S_*, and how they carry across the arena."""
import unreal,glob,os
AT=unreal.AssetToolsHelpers.get_asset_tools(); EAL=unreal.EditorAssetLibrary; D="/Game/Casts"; ts=[]
for f in glob.glob(r"C:\BattleOfGods\Art\casts_snd\S_*.wav"):
    t=unreal.AssetImportTask(); t.filename=f; t.destination_path=D; t.automated=True; t.replace_existing=True; t.save=True; ts.append(t)
AT.import_asset_tasks(ts)
n="ATT_Cast"; a=D+"/"+n; A=unreal.load_asset(a) if EAL.does_asset_exist(a) else AT.create_asset(n,D,unreal.SoundAttenuation,unreal.SoundAttenuationFactory()); s=A.get_editor_property("attenuation"); s.set_editor_property("attenuation_shape_extents",unreal.Vector(700,0,0)); s.set_editor_property("falloff_distance",9500); s.set_editor_property("distance_algorithm",unreal.AttenuationDistanceModel.NATURAL_SOUND); s.set_editor_property("d_b_attenuation_at_max",-42.0); s.set_editor_property("non_spatialized_radius_start",500)
s.set_editor_property("enable_reverb_send",True); s.set_editor_property("reverb_send_method",unreal.ReverbSendMethod.LINEAR); s.set_editor_property("reverb_distance_min",300); s.set_editor_property("reverb_distance_max",5000); s.set_editor_property("reverb_wet_level_min",.24); s.set_editor_property("reverb_wet_level_max",.62)
s.set_editor_property("attenuate_with_lpf",True); s.set_editor_property("lpf_radius_min",1500); s.set_editor_property("lpf_radius_max",9000); s.set_editor_property("lpf_frequency_at_min",19000); s.set_editor_property("lpf_frequency_at_max",4200); A.set_editor_property("attenuation",s); EAL.save_loaded_asset(A); L=[x for x in EAL.list_assets(D) if "S_" in x]; print("CASTSND",len(ts),len(L))
