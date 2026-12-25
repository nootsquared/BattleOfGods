import unreal,time
L=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); U=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem); st=dict(t0=time.time(),go=None,n=0,log=[])
unreal.SystemLibrary.execute_console_command(None,"au.UnfocusedVolumeMultiplier 1")
def tick(dt):
    w=U.get_game_world(); 
    if not w:
        if time.time()-st["t0"]>30: unreal.unregister_slate_post_tick_callback(h)
        return
    p=unreal.GameplayStatics.get_player_pawn(w,0)
    if not p: return
    if st["go"] is None: st["go"]=time.time(); unreal.AudioMixerLibrary.start_recording_output(w,40.0); st["log"].append("pawn "+p.get_class().get_name())
    t=time.time()-st["go"]; l=p.get_actor_location()
    if 9<t<28: p.add_movement_input(unreal.Vector(-1 if t<17 else 0,0 if t<17 else 1,0),1.0)
    if int(t)>st["n"]:
        st["n"]=int(t); mpc=unreal.load_asset("/Game/Colosseum/Materials/MPC_Crowd"); st["log"].append(f"{t:4.1f}s x{l.x:.0f} y{l.y:.0f} z{l.z:.0f} v{p.get_velocity().length():.0f} roar{unreal.MaterialLibrary.get_scalar_parameter_value(w,mpc,'Roar'):.2f}")
    if t>32:
        unreal.AudioMixerLibrary.stop_recording_output(w,unreal.AudioRecordingExportType.WAV_FILE,"arena_mix","C:/BattleOfGods/Saved/Rec/"); unreal.unregister_slate_post_tick_callback(h); open("C:/BattleOfGods/Saved/pie.txt","w").write("\n".join(st["log"])); L.editor_request_end_play()
h=unreal.register_slate_post_tick_callback(tick); L.editor_request_begin_play(); print("pie")
