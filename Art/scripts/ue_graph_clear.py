import unreal
b=unreal.load_asset("/Game/Colosseum/Play/BP_Conductor"); g=unreal.BlueprintEditorLibrary.find_event_graph(b)
for n in list(unreal.BlueprintEditorLibrary.list_nodes(g)) if hasattr(unreal.BlueprintEditorLibrary,"list_nodes") else []: print(n)
print([x for x in dir(unreal.BlueprintEditorLibrary) if "node" in x or "graph" in x])
