import unreal, json
A = "/Game/Characters/Mannequins/Anims/Unarmed/"; DN = ["Fwd", "Fwd_Right", "Right", "Bwd_Right", "Bwd", "Bwd_Left", "Left", "Fwd_Left"]; AL = unreal.AnimationLibrary; R = {}
def comp(s, b, t):
    p = AL.find_bone_path_to_root(s, b); x = unreal.Transform()
    for i, n in enumerate(p):
        k = AL.get_bone_pose_for_time(s, n, t, False); x = k if i == 0 else unreal.MathLibrary.compose_transforms(x, k)
    return x
for g in ("Walk", "Jog"):
    for d in DN:
        s = unreal.load_asset(f"{A}{g}/MF_Unarmed_{g}_{d}"); L = s.get_play_length(); N = 72; O = []
        for i in range(N):
            t = L*i/N; r = comp(s, "root", t); l = comp(s, "foot_l", t); q = comp(s, "foot_r", t); f = lambda v: [round(v.translation.x, 2), round(v.translation.y, 2), round(v.translation.z, 2)]
            O.append(f(r)+f(l)+f(q))
        R[f"{g}_{d}"] = dict(L=L, P=O)
json.dump(R, open(r"C:\BattleOfGods\Saved\gait.json", "w")); print("ok", len(R))
