import unreal, math, random
LES = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); EAL = unreal.EditorAssetLibrary
L = "/Game/Colosseum/Maps/Colosseum"
if EAL.does_asset_exist(L): LES.load_level(L); [EAS.destroy_actor(a) for a in EAS.get_all_level_actors() if any(str(t) == "ColKit" for t in a.tags) and str(a.get_folder_path()) != "Colosseum/Light"]
else: LES.new_level(L)
r = random.Random(12); n = 0; UP = 19.0; DG = 360/64   # everything that rides on the raised wall
def put(m, a=0., rad=0., z=0., yaw=0., s=1., folder="Arch"):
    """a in bays; meshes authored around arena centre use rad=0"""
    global n
    if folder in ("Stands", "Colonnade", "Gods") or m in ("SM_Balustrade", "SM_Walk") or m == "SM_Banner_Small": z += UP
    if folder == "Faces": z += 8.1
    t = math.radians(a*DG); loc = unreal.Vector(rad*100*math.cos(t), rad*100*math.sin(t), z*100); x = EAS.spawn_actor_from_object(unreal.load_asset("/Game/Colosseum/Meshes/"+m), loc, unreal.Rotator(0, 0, a*DG+yaw)); x.set_actor_scale3d(unreal.Vector(s, s, s)) if s != 1 else None
    x.tags = ["ColKit"]; x.set_folder_path("Colosseum/"+folder); x.static_mesh_component.set_mobility(unreal.ComponentMobility.STATIC); n += 1; return x
FACES = {4: "Ammon", 12: "Parthenos", 20: "Hercules", 28: "Hope", 36: "Ammon", 44: "Parthenos", 52: "Hercules", 60: "Hope"}; GATES = {16, 48, 9, 55, 23, 41}; GRAND = {0, 32}; prev = "A"
for k in range(64):
    if k in GRAND: w = "SM_Wall_Grand"
    elif k in GATES: w = "SM_Wall_Gate"
    else: prev = r.choice([q for q in "ABC" if q != prev]); w = "SM_Wall_"+prev
    put(w, k, folder="Wall"); put("SM_Pilaster_"+("A" if (k*5//3) % 2 else "B"), k+.5, folder="Wall"); put("SM_Balustrade", k, folder="Wall"); put("SM_Walk", k, folder="Wall")
    if k in FACES: put("SM_Face_"+FACES[k], k, folder="Faces")
    v = "Vom" if k % 4 == 2 else "Plain"; put("SM_Tier1_"+v, k, folder="Stands"); put("SM_Tier2_"+("Vom" if k % 4 == 0 else "Plain"), k, folder="Stands"); put("SM_Tier3_"+("Vom" if k % 4 == 2 else "Plain"), k, folder="Stands")
    put("SM_Podium1", k, folder="Stands"); put("SM_Podium2", k, folder="Stands"); put("SM_Upper", k, folder="Colonnade")
    for i in (3, 4, 5): put(f"SM_Podium{i}", k, folder="Stands"); put(f"SM_Tier{i+1}_"+("Vom" if k % 4 == (1, 3, 1)[i-3] else "Plain"), k, folder="Stands")
    for h in (-1/3, 0, 1/3): put("SM_Column", k+h, 233.35, 115.2, r.choice([0, 90, 180, 270]), 1.6, folder="Colonnade")
    for h in (-1/6, 1/6): put("SM_Banner_Small", k+h, 232.85, 128.6, s=1.6, folder="Cloth")
for k in (1, 63, 8, 56, 15, 17, 47, 49, 24, 40, 31, 33): put("SM_WallChain", k, z=31.0, folder="Wall")
for k in (2, 62, 7, 57, 14, 50, 18, 46, 25, 39, 30, 34): put("SM_Brazier", k, 121.1, 18.1, s=1.25, folder="Fire")
for k in (3, 61, 6, 58, 10, 54, 13, 51, 19, 45, 22, 42, 26, 38, 29, 35): put("SM_Banner_Long", k, 123.1, 33.2, s=2.1, folder="Cloth")
for k, g in {0: "Zeus", 4: "Neptune", 12: "Hermanubis", 16: "Neptune", 20: "Zeus", 28: "Apollo", 32: "Hermanubis", 36: "Neptune", 44: "Apollo", 48: "Zeus", 52: "Hermanubis", 60: "Apollo"}.items(): put("SM_Pedestal", k, 150.65, 33.6, s=1.4, folder="Gods"); put("SM_God_"+g, k, 150.65, 42.6, s=1.6, folder="Gods")
for k, g in {8: "Zeus", 24: "Neptune", 40: "Apollo", 56: "Hermanubis"}.items(): put("SM_Pedestal", k, 199.65, 80.5, s=3.1, folder="Gods"); put("SM_God_"+g, k, 199.65, 100.4, s=4.2, folder="Gods")
f = put("SM_Floor", folder="Floor"); put("SM_Rubble", folder="Floor")
b = f.static_mesh_component.static_mesh.get_editor_property("body_setup"); b.set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
for k in range(64):                                                 # smooth unseen collision ring on the wall face, gateways included
    t = math.radians(k*DG); q = EAS.spawn_actor_from_object(unreal.load_asset("/Engine/BasicShapes/Cube"), unreal.Vector(12200*math.cos(t), 12200*math.sin(t), 2000), unreal.Rotator(0, 0, k*DG)); q.set_actor_scale3d(unreal.Vector(1, 12.3, 42)); q.set_actor_hidden_in_game(True); q.set_is_temporarily_hidden_in_editor(True); q.static_mesh_component.set_editor_property("cast_shadow", False); q.static_mesh_component.set_visibility(False); q.tags = ["ColKit"]; q.set_folder_path("Colosseum/Blockers"); q.set_actor_label(f"WallStop{k}")
print("placed", n); LES.save_current_level()
