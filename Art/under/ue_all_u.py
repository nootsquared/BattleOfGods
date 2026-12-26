"""materials, then meshes, in one go"""
for f in ("ue_mats_u.py","ue_air_u.py","ue_in_u.py"):
    print("== ",f); exec(compile(open(rf"C:\BattleOfGods\Art\under\{f}",encoding="utf8").read(),f,"exec"),{"__name__":"x"})
