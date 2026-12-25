"""brings in every stone mesh whose fbx is newer than the last import"""
import sys; sys.path[:0]=[r"C:\BattleOfGods\Art\map"]; from ue_b import *; import json,time
F=r"C:\BattleOfGods\Art\map\blend\stone_in.json"; done=json.load(open(F)) if os.path.exists(F) else {}
M={k:"Materials/MI_B"+k for k in("Stone","Pale","Old","Wood","Bronze","Iron","Terra","TerraDark","Soil","Gild","Wax","Straw","Rope","Red","Leaf","Blue","Ochre","GWood","GStone","GIron","GBronze","Jade","Glaze","Fish","Soot","PaintRed","Brick","Slate","ClothA","ClothB")}
M.update(Tooth="Materials/MI_BTooth",Must="Materials/MI_BMust",Wood2="Materials/MI_BWoodPale",Water="Materials/M_BPool",Glow="Materials/M_BFlame",Fire="Materials/M_BFire",Mound="Materials/M_BSoil",Cloth="/Game/Colosseum/Materials/MI_Cloth",Banner="/Game/Colosseum/Materials/MI_Banner",Dark="/Game/Colosseum/Materials/M_Dark")
mine=[l.strip() for l in open(r"C:\BattleOfGods\Art\map\blend\stone_mine.txt")] if os.path.exists(r"C:\BattleOfGods\Art\map\blend\stone_mine.txt") else []
A=[f for f in glob.glob(r"C:\BattleOfGods\Art\map\fbx\*.fbx") if os.path.basename(f)[:-4] in mine or os.path.basename(f).startswith("SM_St_")]
N=[f for f in A if done.get(f)!=os.path.getmtime(f)]; print("to bring in",len(N),"of",len(A))
t={f:os.path.getmtime(f) for f in N}; meshes([os.path.basename(f)[:-4] for f in N],nanite=True,mats=M); done.update(t); json.dump(done,open(F,"w"))
