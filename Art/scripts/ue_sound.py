import unreal, glob, os, math
EAL=unreal.EditorAssetLibrary; AT=unreal.AssetToolsHelpers.get_asset_tools(); D="/Game/Colosseum/Sound"; EAS=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ts=[]
for f in glob.glob(r"C:\BattleOfGods\Art\sound\*.wav"):
    t=unreal.AssetImportTask(); t.filename=f; t.destination_path=D; t.automated=True; t.replace_existing=True; t.save=False; ts.append(t)
AT.import_asset_tasks(ts)
LOOP=("Crowd","Wind","Flags","Fire")
for t in ts:
    n=os.path.basename(t.filename)[:-4]; s=unreal.load_asset(f"{D}/{n}"); s.set_editor_property("looping",any(k in n for k in LOOP)); s.set_editor_property("volume",1.0); EAL.save_loaded_asset(s)
p="/Game/Colosseum/Materials/MPC_Crowd"
if not EAL.does_asset_exist(p):
    m=AT.create_asset("MPC_Crowd","/Game/Colosseum/Materials",unreal.MaterialParameterCollection,unreal.MaterialParameterCollectionFactoryNew()); q=unreal.CollectionScalarParameter(); q.set_editor_property("parameter_name","Roar"); q.set_editor_property("default_value",0.0); m.set_editor_property("scalar_parameters",[q]); EAL.save_loaded_asset(m)
# one hall: everything close by is sent into the same long, dark outdoor tail
r="/Game/Colosseum/Sound/RE_Arena"; R=unreal.load_asset(r) if EAL.does_asset_exist(r) else AT.create_asset("RE_Arena",D,unreal.ReverbEffect,unreal.ReverbEffectFactory())
for k,v in dict(density=.7,diffusion=.75,gain=.32,gain_hf=.45,decay_time=3.4,decay_hf_ratio=.45,reflections_gain=.16,reflections_delay=.12,late_gain=.9,late_delay=.1).items(): R.set_editor_property(k,v)
EAL.save_loaded_asset(R)
def att(n,inner,fall,rev,lpf=None):
    a=f"{D}/{n}"; A=unreal.load_asset(a) if EAL.does_asset_exist(a) else AT.create_asset(n,D,unreal.SoundAttenuation,unreal.SoundAttenuationFactory()); s=A.get_editor_property("attenuation"); s.set_editor_property("attenuation_shape_extents",unreal.Vector(inner,0,0)); s.set_editor_property("falloff_distance",fall); s.set_editor_property("distance_algorithm",unreal.AttenuationDistanceModel.NATURAL_SOUND); s.set_editor_property("d_b_attenuation_at_max",-48.0); s.set_editor_property("non_spatialized_radius_start",inner*.6)
    s.set_editor_property("enable_reverb_send",True); s.set_editor_property("reverb_send_method",unreal.ReverbSendMethod.MANUAL); s.set_editor_property("manual_reverb_send_level",rev)
    if lpf: s.set_editor_property("attenuate_with_lpf",True); s.set_editor_property("lpf_radius_min",lpf[0]); s.set_editor_property("lpf_radius_max",lpf[1]); s.set_editor_property("lpf_frequency_at_min",18000); s.set_editor_property("lpf_frequency_at_max",lpf[2])
    A.set_editor_property("attenuation",s); EAL.save_loaded_asset(A); return A
near=att("ATT_Fire",350,5200,.35,(800,5000,3500)); flag=att("ATT_Flag",900,9000,.35,(1500,9000,3500)); crowd=att("ATT_Crowd",6000,26000,.0,(8000,30000,5200)); step=att("ATT_Step",300,3000,.22); far=att("ATT_Far",2500,20000,.5,(3000,20000,4500))
[EAS.destroy_actor(a) for a in EAS.get_all_level_actors() if any(str(t)=="Snd" for t in a.tags)]
def amb(n,loc,vol,a=None,pitch=1.):
    x=EAS.spawn_actor_from_class(unreal.AmbientSound,unreal.Vector(*[c*100 for c in loc])); c=x.get_editor_property("audio_component"); c.set_editor_property("sound",unreal.load_asset(f"{D}/{n}")); c.set_editor_property("volume_multiplier",vol); c.set_editor_property("pitch_multiplier",pitch); c.set_editor_property("allow_spatialization",a is not None)
    if a: c.set_editor_property("attenuation_settings",a)
    x.tags=["Snd"]; x.set_folder_path("Colosseum/Sound"); x.set_actor_label("Snd_"+n); return x
P=lambda k,r,z:(r*math.cos(math.radians(k*360/64)),r*math.sin(math.radians(k*360/64)),z)
amb("S_Crowd_Wide",(0,0,40),.95); amb("S_Wind",(0,0,60),.5)
for i,k in enumerate((8,24,40,56)): amb(f"S_Crowd_{i+1}",P(k,165,62),1.5,crowd)
for i,k in enumerate((2,62,7,57,14,50,18,46,25,39,30,34)): amb("S_Fire",P(k,121,15),.75,near,.92+.03*(i*5%6))
for i,k in enumerate((6,58,22,42,32,0,13,51)): amb("S_Flags",P(k,123,26),.55,flag,.9+.04*(i*3%5))
E_=unreal.load_class(None,"/Game/Colosseum/Play/BP_Conductor.BP_Conductor_C"); x=EAS.spawn_actor_from_class(E_,unreal.Vector(0,0,3000)); x.tags=["Snd"]; x.set_folder_path("Colosseum/Sound"); x.set_actor_label("Conductor")
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); w.get_world_settings().set_editor_property("default_game_mode",unreal.load_class(None,"/Game/Colosseum/Play/BP_ArenaMode.BP_ArenaMode_C"))
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level(); print("sound ok",len(ts))
