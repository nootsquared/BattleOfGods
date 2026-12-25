import unreal, json
B=json.load(open(r"C:\BattleOfGods\Saved\runs.json"))["MM_Run_Fwd"]["B"]; B=[b for b in B]
s=unreal.load_asset("/Game/Characters/Mannequins/Anims/Unarmed/MM_Idle"); E=unreal.AnimPoseExtensions; sk=unreal.load_asset("/Game/Characters/Hero/SK_Hero")
o=unreal.AnimPoseEvaluationOptions(); p=E.get_anim_pose_at_time(s,0.0,o); R=[]
AL=unreal.AnimationLibrary; O=[]; PR=[]
for b in B:
    x=E.get_ref_bone_pose(p,b,unreal.AnimPoseSpaces.WORLD); O.append([x.translation.x,x.translation.y,x.translation.z,x.rotation.x,x.rotation.y,x.rotation.z,x.rotation.w]); path=[str(q) for q in AL.find_bone_path_to_root(s,b)]; PR.append(next((B.index(q) for q in path[1:] if q in B),-1) if path[0]==b else next((B.index(q) for q in reversed(path[:-1]) if q in B),-1))
json.dump(dict(B=B,P=O,PAR=PR),open(r"C:\BattleOfGods\Saved\refpose.json","w")); print("ref",[(b,PR[i],[round(v) for v in O[i][:3]]) for i,b in enumerate(B)])
