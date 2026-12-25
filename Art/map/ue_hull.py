import unreal
m=unreal.load_asset("/Game/Barrow/Meshes/SM_B_Hull"); b=m.get_editor_property("body_setup"); print("HULL before",b.get_editor_property("collision_trace_flag"),m.get_bounding_box().min,m.get_bounding_box().max, m.get_num_triangles(0))
S=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem); n=S.get_nanite_settings(m); n.set_editor_property("enabled",False); S.set_nanite_settings(m,n,True)
b=m.get_editor_property("body_setup"); b.set_editor_property("collision_trace_flag",unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE); b.set_editor_property("double_sided_geometry",True); S.set_allow_cpu_access(m,True); unreal.EditorAssetLibrary.save_loaded_asset(m,False); print("HULL after",b.get_editor_property("collision_trace_flag"))
