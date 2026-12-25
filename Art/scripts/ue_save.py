import unreal
P=[p for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages() if p.get_name().startswith(("/Game/Colosseum","/Game/Characters"))]; print("saving",len(P),unreal.EditorLoadingAndSavingUtils.save_packages(P,False)); print("left",[p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()])
