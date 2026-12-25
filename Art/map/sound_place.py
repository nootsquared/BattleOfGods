"""Where every sound of Barrow stands -> out/sounds.json. at: map metres (one spot or a list), radius_m: silent beyond it, vol: 1 = as mixed in the file, zones: spots (barrow.AREAS) it belongs to, how: when the code plays it."""
import numpy as np,json,soundfile as sf,os,glob
M="C:/BattleOfGods/Art/map/"; F=np.load(M+"fields.npz"); C,Rr=float(F["C"]),float(F["R"]); names=[str(n) for n in F["names"]]
def z(x,y,h):
    j,i=int(round((y+Rr)/C)),int(round((x+Rr)/C)); v=F["floor"][j,i]; v=F["top"][j,i] if np.isnan(v) else v; return round(float(v)+h,2)
P=lambda h,*q: [[x,y,z(x,y,h) if zz is None else zz] for x,y,zz in [(a+(None,))[:3] for a in q]]
OUT=[]
def add(n,at,vol,rad,kind,zones,how="",**k):
    f=M+f"snd/{n}.wav"; many=[os.path.basename(q)[:-4] for q in sorted(glob.glob(M+f"snd/{n}[0-9].wav"))]; ok=os.path.exists(f) or many
    if not ok: print("NOT MADE",n); return
    bad=[q for q in zones if q not in names]; assert not bad,bad
    L=sf.info(f if not many else M+f"snd/{many[0]}.wav"); OUT.append(dict(name=n,at=at,vol=vol,radius_m=rad,kind=kind,zones=zones,how=how,takes=many or [n],secs=round(L.duration,2),**k))
high=["Forearm","Steps","Eye","Collar","Temple","Shoulder","Back steps","Fingertips"]; stony=["Ribs","Jaw","Marrow","Spine","Blade","Lych","Burrow","Cleft","Narrow","Shrine"]; low=["Vein","Vein out"]
add("BedGarden",[],1,0,"bed",[n for n in names if n not in high+stony+low],"cross-fade over 1.5 s with the other beds, by where the listener stands")
add("BedRibs",[],1,0,"bed",stony); add("BedVein",[],1,0,"bed",low); add("BedHigh",[],1,0,"bed",high)
add("StreamRun",P(.25,(-11,-17.2),(-1,-17.2),(9,-17.2),(18,-17.2),(28,-17.2),(38,-17.2),(48,-17.2)),1,15,"loop",["Basin","Vein"],"along the water every 10 m; start each copy at another second")
add("FallSmall",P(.7,(55.8,-17.2)),1,24,"loop",["Vein","Vein out"],"the fall at the head of the Vein")
add("FallSmall",[[-16.3,-17.2,-1.6]],.55,14,"loop",["Basin"],"the drain under the west bank")
add("FallSmall",P(1.2,(-37,1.3)),.4,11,"loop",["Elbow"],"the wall fountain")
add("FallSmall",P(1.5,(49.6,-8)),.45,12,"loop",["Vein out"],"the three clay pipes")
add("LeavesNear",P(3.,(-60,-60),(-45,-57),(-25,-66),(28,-70),(-22,-8),(24,-10),(8,2),(-22,-24),(26,-27),(20,63),(-30,62),(-70,13),(75,-7),(84,11),(54,-62)),1,17,"loop",["Orchard","Meadow","Basin","Lee","Palm","Hip","Ribs","Trellis"],"in the big trees and hedges; start each at another second, pitch .94 to 1.06; louder with MPC Wind")
add("Bees",P(1.,(47,-62),(62,-62),(47,-67),(62,-56)),1,10,"loop",["Trellis"],"over the vines"); add("Bees",P(1.,(-62,34.2)),1.1,9,"loop",["Palm"],"the stone beehives"); add("Bees",P(1.6,(96,-14),(97,12),(95,33)),.9,11,"loop",["Marrow"],"wild bees in the honeycomb")
add("Chimes",P(3.,(82,-22),(41,-33.5)),1,20,"loop",["Shrine","Lych"],"hung from the roof; the gate and the altar"); add("Crickets",P(.3,(-30,-63),(-9,-90),(-30,57),(36,63),(-72,-29),(72,-54),(-49,46)),1,16,"loop",["Meadow","Landing","Lee","Cuff","Trellis","Knuckles"])
add("BannerFlap",P(4.5,(-27,25,14.),(-92,-6),(-92,22)),1,24,"loop",["Forearm","Fingertips"],"the pennant on the spear, the ribbons"); add("BannerFlap",P(5.,(0,-99),(30,75)),.8,22,"loop",["Landing","Lee"],"the ship's sail, the tents")
add("BirdsPerch",P(1.8,(-54.6,-15.2),(-52,-66),(-7.5,5),(26.5,56.7),(68,34)),1,18,"loop",["Wrist","Orchard","Basin","Lee","Ribs"],"the dovecote, the old orange tree, low stones; stop it for 20 s when BirdsUp plays there")
for n,a,v,r,zz,h in (("WaterWheel",P(2.,(-18.5,-17)),1,20,["Basin"],"the turning wheel"),("HarpWind",P(4.,(54,58)),1,26,["Blade","Spine"],"the strings in the shoulder blade; louder with MPC Wind"),("BellsStir",P(4.5,(-8.5,-56),(-8.5,-47)),1,16,["Cleft"],"the seven bells, barely moving"),("ShipCreak",P(1.5,(0,-97)),1,22,["Landing"],"the hull on the lip"),("CandleFire",P(.6,(82,-24)),1,8,["Shrine"],"the candles"),("Brazier",[[0,86,12.]],1,28,["Cairn"],"the fire on the cairn")): add(n,a,v,r,"loop",zz,h) if os.path.exists(M+f"snd/{n}.wav") else None
add("GiantIn",[[8,26,3.]],1,85,"shot",["Jaw","Nape","Eye","Basin"],"ends as MPC Breath starts to rise (3.7 s before it)"); add("GiantOut",[[-1,10,1.5]],1,85,"shot",["Jaw","Basin","Eye"],"with MPC Breath, every 25 s"); add("GiantStir",[[0,24,6.],[60,18,8.],[-52,16,6.]],1,150,"shot",names[:],"rare: every 90 to 200 s, one of the three places")
add("Heart",[[68,34,7.]],1,26,"shot",["Ribs","Collar","Spine"],"one beat every 3 s, with the glow of his heart")
STEP={"StepGrass":["Landing","Meadow","Orchard","Cuff","Basin","Lee","Blade","Knuckles","Trellis","Nape"],"StepStone":["Wrist","Palm","Fingertips","Elbow","Steps","Forearm","Eye","Temple","Cleft","Narrow","Jaw","Shoulder","Collar","Back steps","Hip","Shrine","Lych","Ribs","Cairn","Spine","Burrow"],"StepWater":["Vein","Vein out"],"StepBone":["Marrow"],"StepWood":["Basin"]}
for n,q in STEP.items(): add(n,[],1,38,"shot",q,{"StepWater":"anywhere the feet are under water (Stream too)","StepWood":"only on the bridge, x -3.5..3.5, y -21..-13.5"}.get(n,"by ground"))
for n,q,h in (("Splash",["Basin","Vein"],"landing or dashing into water"),("LandGrass",[],"instead of a step after a fall over 1.2 m or a dash"),("LandStone",[],"the same on stone, bone and wood"),("DashGrass",[],"on top of the dash sound when it starts on grass or cuts through a hedge")): add(n,[],1,45,"shot",q,h)
R_=[[-35.2,-35.5,1.5],[21.7,0,2.]]; G=[[5.7,22,2.5],[40.7,-34.7,2.5]]
add("RootsHit",R_,1,50,"shot",["Burrow","Shoulder"]); add("RootsBreak",R_,1,110,"shot",["Burrow","Shoulder"],"the wall is through at 0.05 s"); add("RootsGrow",R_,1,45,"shot",["Burrow","Shoulder"],"closed at 1.46 s")
add("GateDrop",G,1,120,"shot",["Jaw","Lych"],"the gate must touch the floor at 0.46 s"); add("GateRise",G,1,60,"shot",["Jaw","Lych"],"moves from 0.05 to 2.5 s, locks at 2.53 s"); add("GateHit",G,1,55,"shot",["Jaw","Lych"]); add("GateBreak",G,1,120,"shot",["Jaw","Lych"]); add("ChainPull",G,1,30,"shot",["Jaw","Lych"],"the pull lands at 0.6 s; start GateDrop there")
add("HedgeRustle",[],1,28,"shot",[],"at the hedge or bush that is brushed"); add("BirdsUp",[],1,55,"shot",[],"where the flock sat"); add("FishFlip",P(.1,(-10,-17),(8,-17.5),(16,-17),(31,-17),(45,-17)),1,14,"shot",["Basin","Vein"],"every 12 to 40 s, one place")
S=[[-63,18,3.3],[68,18,3.]]
for n,r,h in (("WakeLoop",80,"start with the waking; builds for 5 s and holds to 8 s; stop it (0.08 s fade) when it ends"),("WakeBreak",90,"it was stopped"),("Awake",0,"heard everywhere"),("RiseLoop",0,"heard everywhere; full strength at 40 s, RisenA comes right after"),("LullLoop",80,"5 s, one time through"),("Asleep",0,"heard everywhere"),("RisenA",0,"heard everywhere; the blast is at 0.62 s")): add(n,S,1,r,"shot",["Palm","Ribs"],h)
add("Tick10",[],1,0,"shot",[],"once a second for the last ten seconds, pitch up 1 % each time"); add("Barrier",[[0,-77,2.],[0,69,3.]],1,0,"shot",["Landing","Cairn"],"the field falls from 0.05 s and is gone by 2 s")
add("FieldHit",[],1,140,"shot",[],"at MPC Hit"); add("FieldHum",[[121*round(float(np.cos(a)),3),121*round(float(np.sin(a)),3),18.] for a in np.arange(8)*np.pi/4],1,34,"loop",[],"on the wall")
json.dump(OUT,open(M+"out/sounds.json","w"),indent=0); print(len(OUT),"entries",len({t for o in OUT for t in o["takes"]}),"files placed; made but not placed:",sorted({os.path.basename(q)[:-4] for q in glob.glob(M+"snd/*.wav")}-{t for o in OUT for t in o["takes"]}))
