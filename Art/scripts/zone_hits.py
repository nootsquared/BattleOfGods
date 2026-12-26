"""what the overtime wall does to a fight: how many blows land, and how near the wall the people hit were standing"""
import re
H=[tuple(map(float,re.findall(r"-?\d+(?:\.\d+)?",l.split("HERO zone:")[1]))) for l in open(r"C:/BattleOfGods/Saved/Logs/soak_1.log",errors="ignore") if "HERO zone: hit" in l]
C=[h for h in H if h[3]<1300]; print("hits in overtime",len(H),"| dome closed",len(C),"of them within 1.5 m of its edge",sum(h[1]<150 for h in C),"nearest cm",sorted(h[1] for h in C)[:8],"| while closing within 1.5 m",sum(h[1]<150 for h in H if h[3]>1300))
