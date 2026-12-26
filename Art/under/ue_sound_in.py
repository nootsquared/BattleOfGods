import sys,glob,os; sys.path[:0]=[r"C:\BattleOfGods\Art\map",r"C:\BattleOfGods\Art\scripts"]; from ue_b import *; from ue_b import _task
import re; N=sorted(os.path.basename(f)[:-4] for f in glob.glob(r"C:\BattleOfGods\Art\map\snd\*.wav")); LOOPS={"BedGarden","BedRibs","BedVein","BedHigh","StreamRun","FallSmall","LeavesNear","Bees","Chimes","Crickets","BannerFlap","BirdsPerch","FieldHum","WaterWheel","HarpWind","BellsStir","ShipCreak","CandleFire","Brazier"}
P=lambda n:rf"C:\BattleOfGods\Content\Under\Sound\{n}.uasset"; W=rf"C:\BattleOfGods\Art\map\snd"; import ast; N=[n for n in N if re.match(r"(Totem|Zone|StoneHit|WallBreak|Pillar|LiftRun|Round|Match|Kill\d|Fight|Overtime|Danger|GodReady)",n)]; LOOPS={"TotemHum","ZoneFar","ZoneNear"}
NEW=[n for n in N if "all" in sys.argv or not os.path.exists(P(n)) or os.path.getmtime(P(n))<os.path.getmtime(W+"\\"+n+".wav")]; bad=[]; print("to bring in",len(NEW),"of",len(N))
AT.import_asset_tasks([_task(W+"\\"+n+".wav","/Game/Under/Sound") for n in NEW])
for n in NEW:
    s=unreal.load_asset("/Game/Under/Sound/"+n)
    if not s: bad.append(n); continue
    s.set_editor_property("looping",n in LOOPS)
    if not EAL.save_loaded_asset(s,False): bad.append(n)      # a running game can hold a file open: run this again later, it only takes what is newer
print("sounds in",len(NEW)-len(bad),"not saved",bad)
