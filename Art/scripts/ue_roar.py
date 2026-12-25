import unreal
v=float(open(r"C:\BattleOfGods\Art\scripts\_what.txt").read().strip() or 0); m=unreal.load_asset("/Game/Colosseum/Materials/MPC_Crowd"); w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); unreal.MaterialLibrary.set_scalar_parameter_value(w,m,"Roar",v); print("roar",v)
