"""plain first version of every cover piece: right size, real masonry"""
import sys; sys.path[:0]=[r"C:\BattleOfGods\Art\map"]; from stone_lib import *
P=json.load(open(r"C:\BattleOfGods\Art\map\blend\stone_plan.json")); a=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else ["0","1"]
for i,q in enumerate(P):
    if i%int(a[1])!=int(a[0]): continue
    reset(); k=K(i+1)
    if q["name"]=="FallenRib":
        import math as m; k.ashlar(9.18,1.62,1.2,(0,0,0),rz=-m.degrees(m.atan2(4.5,8)),cap=.2,course=.5)
    elif q["kind"]=="L": k.ashlar(q["w"],q["d"],1.2,rz=0,cap=.2,course=.5) if q["w"]>q["d"] else k.ashlar(q["d"],q["w"],1.2,rz=90,cap=.2,course=.5)
    else:
        k.ashlar(q["w"],q["d"],2.95,cap=.25) if q["w"]>q["d"] else k.ashlar(q["d"],q["w"],2.95,rz=90,cap=.25)
    k.save("SM_St_"+q["name"],rays=6)
    if i==int(a[0]): look(r"C:\BattleOfGods\Art\map\blend\st_plain%d.png",[((6,-8,3),(0,0,1),32)])
