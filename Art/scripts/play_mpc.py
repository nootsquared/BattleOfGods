import json; from uemcp import UE
T="editor_toolset.toolsets.blueprint.BlueprintTools"; u=UE(); B={"refPath":"/Game/Colosseum/Play/BP_Conductor.BP_Conductor"}; G={"refPath":B["refPath"]+":EventGraph"}
def c(t,a):
    r=u.call(T,t,a)
    try: return json.loads(r)["returnValue"]
    except Exception: print(t,r[:500]); raise
if "MPC_Crowd" not in u.call(T,"read_graph_dsl",{"graph":G}):
    n=c("create_node",{"graph":G,"type_id":"Rendering|Material|SetScalarParameterValue","pos":{"x":600,"y":2600},"declaring_class":{"refPath":"/Script/Engine.KismetMaterialLibrary"}}); 
    n=n if "refPath" in n else n.get("node",n); I=c("get_node_infos",{"nodes":[n]})[0]; print([p["name"] for p in I["input_pins"]]); pin={p["name"]:p["pin_id"] for p in I["input_pins"]}; po={p["name"]:p["pin_id"] for p in I["output_pins"]}
    N=c("find_nodes",{"graph":G,"title":"Set Roar","node_class":None,"entry_points_only":False}) if 0 else None
    S=None
    for q in c("get_node_infos",{"nodes":c("find_nodes",{"graph":G,"title":"Roar"})}):
        if any(p["name"]=="execute" for p in q["input_pins"]) and any(p["name"]=="Roar" for p in q["input_pins"]): S=q
    o={p["name"]:p for p in S["output_pins"]}; print(list(o)); nxt=o["then"]["connected_pins"]
    c("set_pin_value",{"pin":pin["Collection"],"value":"/Game/Colosseum/Materials/MPC_Crowd.MPC_Crowd"}); c("set_pin_value",{"pin":pin["ParameterName"],"value":"Roar"})
    for x in nxt: c("break_pins",{"output_pin":o["then"]["pin_id"],"input_pin":x.get("pin_id",x)}); c("connect_pins",{"output_pin":po["then"],"input_pin":x.get("pin_id",x)})
    c("connect_pins",{"output_pin":o["then"]["pin_id"],"input_pin":pin["execute"]}); c("connect_pins",{"output_pin":[p for k,p in o.items() if k!="then"][0]["pin_id"],"input_pin":pin["ParameterValue"]})
print(u.call(T,"compile_blueprint",{"blueprint":B})); print(u.call(T,"read_graph_dsl",{"graph":G}).replace("\\n","\n")[-1900:])
