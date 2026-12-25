import unreal
exec(open(r"C:\BattleOfGods\Art\scripts\ue_import.py").read())
for n in("BowLimb","BowSun","GodArrow"):
    m=unreal.load_asset("/Game/Colosseum/Meshes/SM_"+n); s=m.get_editor_property("nanite_settings"); s.set_editor_property("enabled",False); m.set_editor_property("nanite_settings",s); EAL.save_loaded_asset(m); b=m.get_bounding_box(); print("BOW",n,b.min,b.max)
