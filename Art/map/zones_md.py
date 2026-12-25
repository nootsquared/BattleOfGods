from places import PLACE; from barrow import AREAS; o=["# What you see in each area, and who makes it\n","Written by `zones_md.py` from `places.py`. Binding. If a thing is listed for one area it may not appear in any other.\n","| Area | People will call it | Maker | What it is | Grows or lies only here | Ground, wall |","|---|---|---|---|---|---|"]
G="grass flagstones sand+boards leaves+petals his-skin moss ploughed pebbles".split(); K="field-stone brick slate earth+roots his-skin chalk palisade bone".split()
for k,v in PLACE.items(): o.append(f"| {k} | **{v[0]}** | {v[1]} | {v[2]} | {v[9]} | {G[v[3]]} {v[4]} {v[5]}, {K[v[6]]} {v[7]} |")
open("PLACES.md","w").write("\n".join(o)+"\n")
