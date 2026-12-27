"""the fire bowl, its coals and the flames that stand in it"""
import unreal,glob,os
s=open(r"C:\BattleOfGods\Art\under\ue_in_u.py",encoding="utf8").read(); i=s.index('NO=("SM_U_Hull"'); exec(s[:i]); go(["SM_U_Brazier","SM_U_Coals"],True)
MEL=unreal.MaterialEditingLibrary; P=unreal.load_asset("/Game/Colosseum/Materials/M_Flame")
for n,d in (("MI_UFlameGreat",dict(W=330,H=560,Seed=8)),("MI_UFlameTip",dict(W=62,H=104,Seed=12))):
    p=f"/Game/Under/Materials/{n}"; m=unreal.load_asset(p) if EAL.does_asset_exist(p) else AT.create_asset(n,"/Game/Under/Materials",unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew()); MEL.set_material_instance_parent(m,P); [MEL.set_material_instance_scalar_parameter_value(m,k,float(v)) for k,v in d.items()]; MEL.update_material_instance(m); EAL.save_loaded_asset(m,False); print("flame",n)
print("params",[str(x) for x in MEL.get_scalar_parameter_names(P)],[str(x) for x in MEL.get_vector_parameter_names(P)])
