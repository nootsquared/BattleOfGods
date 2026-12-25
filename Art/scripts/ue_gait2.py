import unreal, json
A = "/Game/Characters/Mannequins/Anims/"; DN = ["Fwd", "Fwd_Right", "Right", "Bwd_Right", "Bwd", "Bwd_Left", "Left", "Fwd_Left"]; AL = unreal.AnimationLibrary; R = {}; ML = unreal.MathLibrary
B = ["root", "pelvis", "spine_05", "head", "foot_l", "foot_r", "ball_l", "ball_r", "hand_l", "hand_r"]
for st in ("Unarmed", "Pistol", "Rifle"):
    for g in ("Walk", "Jog"):
        for d in DN:
            s = unreal.load_asset(f"{A}{st}/{g}/MF_{st}_{g}_{d}"); L = s.get_play_length(); N = 60; O = []; pa = {b: list(AL.find_bone_path_to_root(s, b)) for b in B}
            for i in range(N):
                t = L*i/N; ca = {}; row = []
                def comp(p):
                    x = None
                    for n in reversed(p) if str(p[0]) != "root" else p:
                        n = str(n)
                        if n in ca: x = ca[n]; continue
                        k = AL.get_bone_pose_for_time(s, n, t, False); x = k if x is None else ML.compose_transforms(k, x); ca[n] = x
                    return x
                for b in B:
                    x = comp(pa[b]); v = x.translation; q = x.rotation; row.append([v.x, v.y, v.z, q.x, q.y, q.z, q.w])
                O.append(row)
            R[f"{st}_{g}_{d}"] = dict(L=L, P=O)
json.dump(R, open(r"C:\BattleOfGods\Saved\gait2.json", "w")); print("ok", len(R))
