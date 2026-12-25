"""The giant's materials and meshes. env PARTS picks meshes (default all), MATS=0 skips materials"""
import sys,os; sys.path[:0]=[r"C:\BattleOfGods\Art\map",r"C:\BattleOfGods\Art\scripts"]; from ue_b import *
from giant_mat import *
if os.environ.get("MATS","1")!="0": build()
L=[n for n in os.environ.get("PARTS","").split(",") if n] or [os.path.basename(f)[:-4] for f in glob.glob(r"C:\BattleOfGods\Art\map\fbx\SM_G_*.fbx")+glob.glob(r"C:\BattleOfGods\Art\map\fbx\SM_Statue?.fbx")]
MT=dict(GSkin="Materials/MI_GSkin",GBone="Materials/MI_GBone",WakeA="Materials/MI_WakeA",WakeB="Materials/MI_WakeB",Plinth="Materials/MI_GPlinth",GRoot="Materials/MI_GRoot",GHeart="Materials/M_GHeart",GTear="Materials/MI_GTear",Gold="Materials/MI_GGold",GRuby="Materials/MI_GRuby",GTongue="Materials/MI_GTongue")
import time
for n in L:
    if n!="none": t=time.time(); meshes([n],True,MT); print("done",n,round(time.time()-t))
