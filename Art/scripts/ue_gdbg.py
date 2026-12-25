import unreal
for n in ("T_Ground_N","T_Ground_M","T_G_Loose_N"):
    t=unreal.load_asset("/Game/Colosseum/Textures/"+n); print(n,t.blueprint_get_size_x(),t.get_editor_property("compression_settings"),t.get_editor_property("lod_group"),t.get_editor_property("mip_gen_settings"),t.get_editor_property("virtual_texture_streaming"),t.get_editor_property("lod_bias"),t.get_editor_property("max_texture_size"))
