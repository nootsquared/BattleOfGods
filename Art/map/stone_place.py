"""writes out/stone.json from the plan and from blend/stone_put_*.json (lists written by the modelling scripts)"""
import json,glob
P=json.load(open(r"C:\BattleOfGods\Art\map\blend\stone_plan.json")); S={}; import os
for f in sorted(glob.glob(r"C:\BattleOfGods\Art\map\blend\stone_seat_*.json"),key=os.path.getmtime): S.update(json.load(open(f)))
L=[dict(mesh="SM_St_"+q["name"],at=[q["x"],q["y"],S.get(q["name"],[0,0,round(q["z"],3)])[2]],yaw=0,scale=1,shadow=True,far=0) for q in P]
for f in sorted(glob.glob(r"C:\BattleOfGods\Art\map\blend\stone_put_*.json")): L+=json.load(open(f))
json.dump(L,open(r"C:\BattleOfGods\Art\map\out\stone.json","w")); print(len(L),"placed",len({q["mesh"] for q in L}),"meshes")
