import unreal,time
L=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); U=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem); st=dict(t0=time.time(),go=None,log=[],k=-1,z=[])
A=[(-6500,0,1,.02,"paved road"),(0,-1600,.1,1,"sun disc"),(4000,6000,1,.4,"open sand"),(-11000,2500,-1,0,"into the wall")]
def tick(dt):
    w=U.get_game_world()
    if not w:
        if time.time()-st["t0"]>25: unreal.unregister_slate_post_tick_callback(h)
        return
    p=unreal.GameplayStatics.get_player_pawn(w,0)
    if not p: return
    if st["go"] is None: st["go"]=time.time()
    t=time.time()-st["go"]; k=int(t/5); l=p.get_actor_location()
    if k!=st["k"]:
        if st["z"]: a=st["z"]; st["log"].append(f"{A[st['k']][4]}: walked {a[0][0]:.0f},{a[0][1]:.0f} -> {a[-1][0]:.0f},{a[-1][1]:.0f}  height {min(q[2] for q in a):.2f}..{max(q[2] for q in a):.2f} cm")
        st["k"]=k; st["z"]=[]
        if k>=len(A): unreal.unregister_slate_post_tick_callback(h); open("C:/BattleOfGods/Saved/walk.txt","w").write("\n".join(st["log"])); L.editor_request_end_play(); return
        p.set_actor_location(unreal.Vector(A[k][0],A[k][1],130),False,True)
    p.add_movement_input(unreal.Vector(A[k][2],A[k][3],0),1.0)
    if t-k*5>1.5: st["z"].append((l.x,l.y,l.z))
h=unreal.register_slate_post_tick_callback(tick); L.editor_request_begin_play(); print("go")
