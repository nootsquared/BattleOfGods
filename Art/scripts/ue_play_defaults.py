import unreal
D="/Game/Colosseum/Sound/"; L=lambda ns:[unreal.load_asset(D+n) for n in ns]; F="/Game/Colosseum/Play/"
v=unreal.load_asset(F+"BP_Visitor"); c=unreal.load_asset(F+"BP_Conductor"); [unreal.BlueprintEditorLibrary.compile_blueprint(b) for b in (v,c)]
unreal.get_default_object(v.generated_class()).set_editor_property("Steps",L([f"S_Step_{i}" for i in range(1,11)])); d=unreal.get_default_object(c.generated_class()); d.set_editor_property("Roars",L([f"S_Roar_{i}" for i in range(1,6)])); d.set_editor_property("Fars",L(["S_Chain_1","S_Chain_2","S_Chain_3","S_Chain_4","S_Eagle_1","S_Eagle_2","S_Eagle_3"]))
unreal.EditorAssetLibrary.save_directory(F,False)
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    if a.get_actor_label()=="Conductor": print("cond roars",len(a.get_editor_property("Roars")),"fars",len(a.get_editor_property("Fars")))
print("steps",len(unreal.get_default_object(v.generated_class()).get_editor_property("Steps"))); unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
