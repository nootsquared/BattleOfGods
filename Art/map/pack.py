"""pack.py : turns every list in Art/map/out into the one file the game reads (Content/Barrow/Data/things.bin). Takes a second, needs no engine."""
import json,glob,struct,os,sys,numpy as np
O=r"C:\BattleOfGods\Art\map\out"; T={}
def add(mesh,rows,far,shadow): T.setdefault((mesh,float(far),bool(shadow)),[]).append(np.asarray(rows,'f4').reshape(-1,9))      # x y z yaw pitch roll sx sy sz, map metres and degrees
for f in sorted(glob.glob(O+r"\*.json")):
    if os.path.basename(f) in("pots.json","sounds.json"): continue
    try: L=json.load(open(f))
    except Exception as e: print("SKIPPED",f,e); continue
    if not isinstance(L,list): continue
    for q in L:
        if "mesh" not in q: continue
        s=q.get("scale",1); s=[s]*3 if not isinstance(s,(list,tuple)) else s; t=q.get("tilt") or [0,0]; add(q["mesh"],[*q["at"],q.get("yaw",0),*t,*s],q.get("far",0) or 0,q.get("shadow",True))
    print(os.path.basename(f),len(L))
for f in sorted(glob.glob(O+r"\*.npz")):
    z=np.load(f)
    for k in z.files:
        if k.startswith(("far_","shadow_")): continue
        a=z[k].reshape(-1,z[k].shape[-1]); r=np.zeros((len(a),9),'f4'); r[:,:4]=a[:,:4]; r[:,6:]=a[:,4:5] if a.shape[1]>4 else 1; far=float(z["far_"+k]) if "far_"+k in z.files else 0; add(k,r,far,bool(z["shadow_"+k]) if "shadow_"+k in z.files else far<=0 or far>90)
    print(os.path.basename(f),{k:len(z[k]) for k in z.files if not k.startswith(("far_","shadow_"))})
B=struct.pack("<i",len(T)); n=0
for (m,far,sh),r in sorted(T.items()):
    r=np.concatenate(r); n+=len(r); e=m.encode(); B+=struct.pack("<i",len(e))+e+struct.pack("<fii",far,int(sh),len(r))+r.astype("<f4").tobytes()
os.makedirs(r"C:\BattleOfGods\Content\Barrow\Data",exist_ok=True); open(r"C:\BattleOfGods\Content\Barrow\Data\things.bin","wb").write(B); print(len(T),"kinds",n,"pieces",round(len(B)/1e6,2),"MB")
# what is heard where, what the feet sound like, and the lamps: one plain line each
try:
    S=json.load(open(O+r"\sounds.json")); W=[]; n0=lambda z: z.replace(" ","_")
    for q in S:
        k={"bed":"BED","loop":"LOOP","shot":"SHOT"}[q["kind"]]
        if k=="BED": W.append(f"BED {q['name']} {q['vol']} {','.join(map(n0,q['zones']))}")
        elif q["name"].startswith("Step"): W.append(f"STEP {q['name']} {len(q['takes'])} {','.join(map(n0,q['zones']))}")
        elif k=="LOOP" or q["name"] in("GiantIn","GiantOut","GiantStir","Heart","FishFlip"):
            for a in q["at"]: W.append(f"{k} {q['name']} {a[0]} {a[1]} {a[2]} {q['vol']} {q['radius_m']}")
    L=json.load(open(O+r"\air_lights.json"))["lights"]
    for l in L: W.append("LAMP "+" ".join(str(round(v,3)) for v in (*l["at"],*l["color"],l["candela"],l["radius_m"])))
    open(r"C:\BattleOfGods\Content\Barrow\Data\life.txt","w").write("\n".join(W)); print("life",len(W))
except Exception as e: print("no life",e)
