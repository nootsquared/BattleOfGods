import unreal, math, random
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); [EAS.destroy_actor(a) for a in EAS.get_all_level_actors() if any(str(t) == "Crowd" for t in a.tags)]
T = [(128.25, 21.1, 15, .52), (146.25, 33.5, 14, .64), (163.25, 47.2, 11, .75), (177.45, 60.4, 16, .86), (196.35, 79.2, 16, .96), (215.25, 99.8, 14, 1.06)]; UP = 19.0; rnd = random.Random(77); R = rnd.random; BAY = math.radians(360/64)
VAR = [("ManTunic", .30), ("ManToga", .20), ("Elder", .10), ("Woman", .22), ("Veiled", .12), ("Waver", .06)]; cum = []; c = 0
for v, w in VAR: c += w; cum.append((c, v))
pick = lambda t: next(v for c, v in cum if t <= c or v == "Waver")
out = {}; PED = [(k, 150.65, 6.0) for k in (0, 4, 12, 16, 20, 28, 32, 36, 44, 48, 52, 60)]+[(k, 199.65, 12.1) for k in (8, 24, 40, 56)]
def vom(i, k): return (k % 4 == 2, k % 4 == 0, k % 4 == 2, k % 4 == 1, k % 4 == 3, k % 4 == 1)[i]
Tr, V3, Ro = unreal.Transform, unreal.Vector, unreal.Rotator
for i, (r0, z0, rows, rise) in enumerate(T):
    for q in range(rows):
        ra = r0+q*.95; z = z0+(q+1)*rise+UP; n = int(2*math.pi*ra/.60)
        for s in range(n):
            if R() > .965: continue
            a = (s+(q % 2)*.5+(R()-.5)*.35)/n*2*math.pi; kb = round(a/BAY); d = (a-kb*BAY); k = kb % 64
            if (BAY/2-abs(d))*ra < .95: continue
            if vom(i, k) and 3 <= q <= 8 and abs(d)*ra < 1.95: continue
            sit = i < 2 and R() < .10; rr = ra+(.80 if sit else .50+(R()-.5)*.16); x, y = rr*math.cos(a), rr*math.sin(a)
            if any(abs(rr-pr) < pw and (x-pr*math.cos(pk*BAY))**2+(y-pr*math.sin(pk*BAY))**2 < pw*pw*1.35 for pk, pr, pw in PED): continue
            v = "Sit" if sit else pick(R()); g = .96+R()*.13
            out.setdefault(v, []).append(Tr(V3(x*100, y*100, z*100), Ro(0, 0, math.degrees(a)+90+(R()-.5)*34), V3(g, g, g*(.97+R()*.06))))
sub = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); BFL = unreal.SubobjectDataBlueprintFunctionLibrary; tot = 0
for v, L in out.items():
    act = EAS.spawn_actor_from_class(unreal.Actor, V3(0, 0, 0)); act.set_actor_label("Crowd_"+v); act.tags = ["Crowd"]; act.set_folder_path("Colosseum/Crowd"); root = sub.k2_gather_subobject_data_for_instance(act)[0]
    p = unreal.AddNewSubobjectParams(parent_handle=root, new_class=unreal.HierarchicalInstancedStaticMeshComponent); h, _ = sub.add_new_subobject(p); comp = BFL.get_object(BFL.get_data(h)); m = "ManTunic" if v == "Sit" else v
    comp.set_static_mesh(unreal.load_asset(f"/Game/Colosseum/Crowd/SM_Crowd_{m}_L0")); comp.set_material(0, unreal.load_asset("/Game/Colosseum/Materials/"+("MI_CrowdSit" if v == "Sit" else "M_CrowdF" if v in ("Woman", "Veiled") else "M_CrowdM"))); comp.set_editor_property("cast_shadow", False); comp.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION); comp.set_editor_property("bounds_scale", 1.3)
    comp.add_instances(L, False, False); tot += len(L); print(v, len(L), comp.get_instance_count())
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level(); print("CROWD", tot)
