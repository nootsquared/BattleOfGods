"""brings under/fbx/*.fbx in as /Game/Under/Meshes. names in under/want.txt, empty: all"""
import unreal,glob,os
EAL=unreal.EditorAssetLibrary; AT=unreal.AssetToolsHelpers.get_asset_tools(); U="/Game/Under"; M="/Game/Under/Materials/"; CO="/Game/Colosseum/Materials/"
MA=dict(UFloor=M+"M_UFloor",UGround=CO+"M_Ground",UWall=M+"MI_UWall",ULedge=M+"MI_ULedge",UBlock=M+"MI_UBlock",UArch=M+"MI_UArch",UCrack=M+"MI_UCrack",UDark=M+"MI_UDark",UBronze=M+"MI_UBronze",Gold=CO+"MI_Gold",Marble=CO+"MI_Marble",UWater=M+"M_UWater",UFall=M+"M_UFall",USandFall=M+"M_USandFall",UField=M+"M_UField",Air=M+"M_UCrown",UTotem=M+"M_UTotem",URibbon=M+"M_URibbon",UWood=M+"MI_UWood",UIron=M+"MI_UIron",UGold=M+"MI_UGold",UMarble=M+"MI_UMarble",UTrav=M+"MI_UTrav",UTerra=M+"MI_UTerra",UCloth=M+"MI_UCloth",UCream=M+"MI_UCream",UVoid=M+"MI_UVoid",UPool=M+"M_UJet",UMist=M+"M_UMist",UDrops=M+"M_UDrops",UDeep=M+"M_UDeep",Banner=M+"MI_UBanner",Fringe=M+"MI_UFringe",UJet=M+"M_UJet")
w=open(r"C:\BattleOfGods\Art\under\want.txt").read().split() if os.path.exists(r"C:\BattleOfGods\Art\under\want.txt") else []; L=w or [os.path.basename(f)[:-4] for f in glob.glob(r"C:\BattleOfGods\Art\under\fbx\*.fbx")]
def go(names,nanite):
    if not names: return
    o=unreal.FbxImportUI(); o.import_mesh=True; o.import_as_skeletal=False; o.import_materials=False; o.import_textures=False; o.import_animations=False; o.mesh_type_to_import=unreal.FBXImportType.FBXIT_STATIC_MESH; o.automated_import_should_detect_type=False
    s=o.static_mesh_import_data; s.combine_meshes=True; s.generate_lightmap_u_vs=False; s.auto_generate_collision=False; s.vertex_color_import_option=unreal.VertexColorImportOption.REPLACE; s.normal_import_method=unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS; s.build_nanite=nanite; T=[]
    for n in names: t=unreal.AssetImportTask(); t.filename=rf"C:\BattleOfGods\Art\under\fbx\{n}.fbx"; t.destination_path=U+"/Meshes"; t.automated=True; t.replace_existing=True; t.save=False; t.options=o; T.append(t)
    AT.import_asset_tasks(T)
    for n in names:
        m=unreal.load_asset(f"{U}/Meshes/{n}")
        if not m: print("MISSING",n); continue
        for i,q in enumerate(m.static_materials):
            k=str(q.material_slot_name); a=MA.get(k); a=M+'MI_ULift' if n=='SM_U_Lift' and k=='UBlock' else a; a=unreal.load_asset(a) if a and EAL.does_asset_exist(a) else None
            m.set_material(i,a) if a else print("NO MATERIAL",k,n)
        if n in("SM_U_Hull","SM_U_Arches","SM_U_Ribs","SM_U_Spill","SM_U_Start"):
            b=m.get_editor_property("body_setup"); b.set_editor_property("collision_trace_flag",unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE); b.set_editor_property("double_sided_geometry",True)
        EAL.save_loaded_asset(m,False); b=m.get_bounding_box(); print("in",n,[round((b.max.x-b.min.x)/100,1),round((b.max.y-b.min.y)/100,1),round((b.max.z-b.min.z)/100,1)])
NO=("SM_U_Hull","SM_U_Water","SM_U_Fall","SM_U_Mist","SM_U_Drops","SM_U_Field","SM_U_Crown","SM_U_Ribbon"); go([n for n in L if n not in NO],True); go([n for n in L if n in NO],False)

for n in ("SM_U_SandFall","SM_U_Heaps"):
    if EAL.does_asset_exist(U+"/Meshes/"+n): print("gone",n,EAL.delete_asset(U+"/Meshes/"+n))
for n in ("SM_U_Arches","SM_U_Ribs"):
    m=unreal.load_asset(U+"/Meshes/"+n); b=m.get_editor_property("body_setup"); b.set_editor_property("collision_trace_flag",unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE); b.set_editor_property("double_sided_geometry",True); EAL.save_loaded_asset(m,False)
m=unreal.load_asset("/Game/Colosseum/Meshes/SM_Wheel"); b=m.get_editor_property("body_setup"); b.set_editor_property("collision_trace_flag",unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE); EAL.save_loaded_asset(m,False); print("solid ok")
