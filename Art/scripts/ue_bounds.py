import unreal
for n in ("SM_Pilaster_A","SM_Wall_Gate","SM_Wall_Grand","SM_Wall_A","SM_Brazier","SM_Banner_Long","SM_Face_Ammon","SM_Rubble","SM_Paving","SM_Floor"):
    m=unreal.load_asset("/Game/Colosseum/Meshes/"+n); b=m.get_bounding_box(); print(n,b.min,b.max,[str(s.material_slot_name) for s in m.static_materials])
