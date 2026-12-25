import unreal
print([n for n in dir(unreal) if n.startswith("MaterialExpression") and any(k in n for k in("Transform","Local","Collection","Interpol","PerInstance","DepthFade","SceneDepth","InstanceP"))])
for e in (unreal.MaterialPositionTransformSource,unreal.MaterialVectorCoordTransformSource,unreal.DecalBlendMode if hasattr(unreal,"DecalBlendMode") else unreal.BlendMode, unreal.TranslucencyLightingMode): print([x for x in dir(e) if x.isupper()])
m=unreal.load_asset("/Game/Colosseum/Materials/M_Petal"); print(m.get_editor_property("translucency_pass"), unreal.MaterialTranslucencyPass)
