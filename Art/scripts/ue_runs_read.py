import unreal, json
AL=unreal.AnimationLibrary; ML=unreal.MathLibrary; EAL=unreal.EditorAssetLibrary
P="/MoverExamples/Characters/Mannequins/Animations/Manny/"
C=[P+n for n in("MM_Run_Fwd","MM_Dash_Forward","MM_Walk_Fwd")]+["/Game/Characters/Mannequins/Anims/Unarmed/Jog/MF_Unarmed_Jog_Fwd","/Game/Characters/Mannequins/Anims/Rifle/Jog/MF_Rifle_Jog_Fwd"]
B=["root","pelvis","spine_01","spine_02","spine_03","spine_04","spine_05","neck_01","neck_02","head"]+[b+s for s in("_l","_r") for b in("clavicle","upperarm","lowerarm","hand","thigh","calf","foot","ball")]
R={}
for c in C:
    s=unreal.load_asset(c)
    if not s: print("no",c); continue
    L=s.get_play_length(); N=int(round(L*30)); T=[AL.get_bone_poses_for_time(s,B,L*i/N,False) for i in range(N)]
    R[c.split('/')[-1]]=dict(L=L,B=B,P=[[[x.translation.x,x.translation.y,x.translation.z,x.rotation.x,x.rotation.y,x.rotation.z,x.rotation.w] for x in r] for r in T]); r0,r1=T[0][0].translation,T[-1][0].translation; print(c.split('/')[-1],"len %.3f root moves %.0f cm => %.0f cm/s"%(L,r1.subtract(r0).length(),r1.subtract(r0).length()/L*N/(N-1)), s.get_editor_property("skeleton").get_path_name())
json.dump(R,open(r"C:\BattleOfGods\Saved\runs.json","w"))
t=unreal.load_asset("/Game/Characters/Mannequins/Anims/Unarmed/MM_Idle"); m=t.get_editor_property("skeleton")
c=[x for x in dir(unreal.AnimationDataController) if 'track' in x or 'frame' in x or 'model' in x or 'bracket' in x]; print(c)
