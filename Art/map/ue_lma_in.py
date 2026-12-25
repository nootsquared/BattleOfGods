"""landmark meshes into the game. which: blend/lma_in.txt (names), or every one newer than its last import"""
import sys; sys.path[:0]=[r"C:\BattleOfGods\Art\map",r"C:\BattleOfGods\Art\scripts"]
if open(r"C:\BattleOfGods\Art\map\blend\lma_do.txt").read().strip()=="mats": exec(open(r"C:\BattleOfGods\Art\map\ue_lma_mats.py").read())
from ue_b import *; import json
F=r"C:\BattleOfGods\Art\map\blend\lma_in.json"; done=json.load(open(F)) if os.path.exists(F) else {}
MINE="Hull Deck Spar BlueWood WhiteWood OchreWood Press PressPale PolePale Stain Hound Raven Stag Gold Clay Slate Rock EyeWhite WheelWood WheelPale WheelIron BellBronze BellRope BellWood LanternWood Sail Ribbon Tent Lantern".split()
M={k:"Materials/MI_Lm_"+k for k in MINE}; M.update({k:"Materials/MI_Lm_"+k for k in("Stone","Pale","Old","Bronze","Iron","Terra","Wax","Rope")}); M.update(LBone="Materials/MI_Lm_Bone",Cloth="Materials/MI_Lm_Sail",Crystal="Materials/M_LmCrystal",Pour="Materials/M_LmPour",Glow="Materials/M_BFlame",Dark="/Game/Colosseum/Materials/M_Dark")
A=[f for f in glob.glob(r"C:\BattleOfGods\Art\map\fbx\SM_Lm_*.fbx")]; N=[f for f in A if done.get(f)!=os.path.getmtime(f)]; t={f:os.path.getmtime(f) for f in N}; nm=lambda L:[os.path.basename(f)[:-4] for f in L]; print("to bring in",len(N),"of",len(A))
soft=("Sail","Ribbons","TentA","TentB","TentC","LanternA","LanternB","LanternC","WheelWater","PipeWater"); S=[f for f in N if os.path.basename(f)[6:-4] in soft or f.endswith("ShipSail.fbx")]; H=[f for f in N if f not in S]
if H: meshes(nm(H),True,M)
if S: meshes(nm(S),False,M)
done.update(t); json.dump(done,open(F,"w"))
