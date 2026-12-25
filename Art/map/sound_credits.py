import re,glob,os
M="C:/BattleOfGods/Art/map/"; T="".join(open(f).read() for f in glob.glob(M+"sound_*.py") if "credits" not in f); used={i for i in re.findall(r"\d{5,6}",T)}; new=[]; old=[]
for i in sorted(used,key=int):
    if os.path.exists(M+f"dl/sound/{i}/info.txt"): new.append(open(M+f"dl/sound/{i}/info.txt",encoding="utf8").read())
    elif glob.glob(f"C:/BattleOfGods/Art/sound_src/*/{i}.mp3"): old.append(i)
open(M+"out/credits_sound.txt","w",encoding="utf8").write("Barrow's sounds, built from freesound.org recordings, all CC0 (id | name | author | licence | address)\n"+"\n".join(new)+"\n\nAlready in the game's CREDITS.md, used again: "+", ".join(old)+"\n"); print(len(new),"new",len(old),"used before")
