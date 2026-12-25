import unreal
EAL=unreal.EditorAssetLibrary; AT=unreal.AssetToolsHelpers.get_asset_tools(); F="/Game/Colosseum/Play"
def bp(n,parent):
    p=f"{F}/{n}"
    if EAL.does_asset_exist(p): return unreal.load_asset(p)
    f=unreal.BlueprintFactory(); f.set_editor_property("parent_class",parent); return AT.create_asset(n,F,unreal.Blueprint,f)
v=bp("BP_Visitor",unreal.Character); g=bp("BP_ArenaMode",unreal.GameModeBase); c=bp("BP_Conductor",unreal.Actor)
sub=unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); L=unreal.SubobjectDataBlueprintFunctionLibrary
hs=sub.k2_gather_subobject_data_for_blueprint(v); names={str(L.get_variable_name(L.get_data(h))):h for h in hs}; print(list(names))
if not any("Eyes" in n for n in names):
    cap=[h for n,h in names.items() if "Capsule" in n or "CollisionCylinder" in n][0]
    h,_=sub.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=cap,new_class=unreal.CameraComponent,blueprint_context=v)); sub.rename_subobject(h,"Eyes")
    cam=L.get_associated_object(L.get_data(h)); cam.set_editor_property("relative_location",unreal.Vector(0,0,72)); cam.set_editor_property("use_pawn_control_rotation",True); cam.set_editor_property("field_of_view",88)
unreal.BlueprintEditorLibrary.compile_blueprint(v)
d=unreal.get_default_object(v.generated_class()); m=d.get_editor_property("character_movement")
for k,x in dict(max_walk_speed=330,max_acceleration=1100,braking_deceleration_walking=1300,ground_friction=6,jump_z_velocity=380,air_control=.2).items(): m.set_editor_property(k,x)
gd=unreal.get_default_object(g.generated_class()); gd.set_editor_property("default_pawn_class",v.generated_class())
unreal.BlueprintEditorLibrary.compile_blueprint(g); EAL.save_directory(F); print("bp ok")
