"""Which stone stands where: every S and L of cover.py that people built, with its name. Read by the modelling and placing scripts."""
import sys; sys.path[:0]=[r"C:\BattleOfGods\Art\map"]
NAMES=dict([ # corner of the rectangle -> name
 ((-59,30),"Trough"),((-62,-.5),"HandWall"),((-72,4),"Naiskos"),((-72,-1),"OfferTable"),((-53,5.5),"Lion"),((-52,22),"WineJars"),((-64,33),"Beehives"),((-75,24),"HerbTrough"),((-48,11),"Architrave"),
 ((-62,-24),"PillarA"),((-56,-34),"Sarcophagus"),((-56.3,-17),"Dovecote"),((-72,-30),"DryWall"),((-64,-57),"OlivePress"),
 ((-9,-73),"Colonnade"),((-27,-70),"TempleCorner"),((25,-77),"Aqueduct"),((28.5,-65.5),"Hut"),((16,-67),"FallenStele"),
 ((-10,-39),"HighAltar"),((-3,-33),"BrokenBeam"),((6.5,-37),"LycianTomb"),((12,-30),"FallenCapital"),((-12,-31),"BrokenColumn"),((-12,-8),"SeatRow"),((-2.5,-3),"Sundial"),((-9,3),"Balustrade"),((-1.5,-26),"Wells"),
 ((-2.2,10),"ToothFront"),((10.6,30),"ToothBack"),((-5,22.5),"ToothRow"),
 ((27,-38),"BlockStack"),((49,-35),"Lararium"),((-27,-36),"Kiln"),((-46,-36),"StoneChest"),
 ((-31,4.8),"PillarE"),((-38.5,-1),"Fountain"),((-24,0),"Planter"),((-30,17),"ParapetW"),((-19,19.5),"ParapetE"),
 ((-9,41),"Owl"),((3,43),"Dolmen"),((13,40),"GameBoard"),((-27,56),"Ram"),((24,56),"LowTomb"),((-11,61.5),"GreatWall"),((31,60),"Obelisk"),((13,56.5),"BoundaryStone"),((-35,61),"ThreeSisters"),((-43,58),"Oven"),((-21,64.5),"TripodBase"),
 ((-60,43.5),"DieBig"),((-52,49),"Knucklebone"),((-52,41),"DieSmall"),
 ((36,-62),"JarWall"),((68,-66),"WineVat"),((58.5,-44),"PillarB"),((66,-.5),"RibsGate"),((71,-20),"Laver"),((65,-12),"MoonBench"),((81,-24),"ShrineAltar"),
 ((56,12),"FallenShaft"),((79,20),"LongBench"),((47,14),"UrnStack"),((64,31),"FallenRib"),((72,7.5),"HeadStone"),
 ((42,8),"CollarS"),((42,21),"CollarN"),((33,13),"Cistern"),((94,2),"MarrowStone"),((-91,14),"FingerRing")])
def plan():
    import numpy as np, barrow as B
    Z=np.load(r"C:\BattleOfGods\Art\map\fields.npz"); H=Z["floor"]; C=float(Z["C"]); R=float(Z["R"]); out=[]
    for k,p in B.COVER:
        if k not in "SL": continue
        x0=min(a for a,b in p); x1=max(a for a,b in p); y0=min(b for a,b in p); y1=max(b for a,b in p); key=min(NAMES,key=lambda q:abs(q[0]-p[0][0])+abs(q[1]-p[0][1]))
        if abs(key[0]-p[0][0])+abs(key[1]-p[0][1])>.01: continue
        j0,j1=[int(round((v+R)/C)) for v in(y0,y1)]; i0,i1=[int(round((v+R)/C)) for v in(x0,x1)]; h=H[max(0,j0-1):j1+2,max(0,i0-1):i1+2]; h=h[~np.isnan(h)]
        out.append(dict(name=NAMES[key],kind=k,x=(x0+x1)/2,y=(y0+y1)/2,w=x1-x0,d=y1-y0,z=float(np.median(h)),zmin=float(h.min()),zmax=float(h.max()),poly=[list(map(float,q)) for q in p]))
    return out
if __name__=="__main__":
    import json,barrow as B,numpy as np; from scipy.ndimage import distance_transform_edt as edt; Z=np.load(r"C:\BattleOfGods\Art\map\fields.npz"); H=Z["floor"]; ix=edt(np.isnan(H),return_indices=True)[1]; np.savez(r"C:\BattleOfGods\Art\map\blend\stone_floor.npz",near=H[ix[0],ix[1]],floor=H,top=Z["top"],C=Z["C"],R=Z["R"])
    P=plan(); json.dump(P,open(r"C:\BattleOfGods\Art\map\blend\stone_plan.json","w")); print(len(P),set(NAMES.values())-{q["name"] for q in P})
    for q in P: print(f'{q["name"]:14}{q["kind"]} {q["x"]:7.2f},{q["y"]:7.2f}  {q["w"]:.1f} x {q["d"]:.1f}  floor {q["zmin"]:.2f}..{q["zmax"]:.2f}')
    print("not mine:",[(k,p[0]) for k,p in B.COVER if k in "SL" and not any(abs(p[0][0]-a)+abs(p[0][1]-b)<.01 for a,b in NAMES)])
