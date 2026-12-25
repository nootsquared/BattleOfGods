#!/bin/bash
# look.sh tag "x,y,z,yaw,pitch[,fov]" "..." : pictures of Barrow in the real game. Map metres (x east, y north, z above map zero), yaw in map degrees (0 east, 90 north), pitch up positive.
# writes Art/map/shots/<tag>_00.png ... and <tag>_sheet.png . W, HH set the size (default 1280x720)
source /c/BattleOfGods/Art/map/slot.sh; take_one; cd /c/BattleOfGods; T=$1; shift; C=$(IFS=';'; echo "$*"); rm -f Saved/Hero/look_${T}_*.png
timeout ${TO:-220} "/g/Games/UE_5.8/Engine/Binaries/Win64/UnrealEditor-Cmd.exe" "C:\\BattleOfGods\\BattleOfGods.uproject" "/Game/Colosseum/Maps/Colosseum?game=/Script/BattleOfGods.HeroMode" -game -RenderOffscreen -windowed -ForceRes -ResX=${W:-1280} -ResY=${HH:-720} -nosplash -unattended -nosound -usefixedtimestep -fps=30 -HeroDemo=look -LookTag=$T "-Cams=$C" $X -abslog=C:\\BattleOfGods\\Saved\\Logs\\look_$T.log >/dev/null 2>&1
echo "exit $?"; grep -E "HERO look|Fatal|Assert|Failed to compile|error X" Saved/Logs/look_$T.log | cut -c1-300 | tail -8
python - "$T" <<'P'
import sys,glob; from PIL import Image
t=sys.argv[1]; f=sorted(glob.glob(f"C:/BattleOfGods/Saved/Hero/look_{t}_*.png")); D="C:/BattleOfGods/Art/map/shots/"
I=[Image.open(x).convert("RGB") for x in f]
for i,a in enumerate(I): a.save(f"{D}{t}_{i:02d}.png")
if I:
    c=2 if len(I)>1 else 1; w=960; h=int(I[0].height*w/I[0].width); S=Image.new("RGB",(c*w,-(-len(I)//c)*h))
    for i,a in enumerate(I): S.paste(a.resize((w,h)),((i%c)*w,i//c*h))
    S.save(f"{D}{t}_sheet.png"); print("sheet",f"{D}{t}_sheet.png",len(I))
P
