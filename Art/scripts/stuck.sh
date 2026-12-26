#!/bin/bash
# stuck.sh : he walks into walls, piers and things all over the map, four games at once; says where he could not walk away again and where the picture jumped
one(){ L=/c/BattleOfGods/Saved/Logs/stuck_$1.log; timeout ${TO:-110} "/g/Games/UE_5.8/Engine/Binaries/Win64/UnrealEditor-Cmd.exe" "C:\\BattleOfGods\\BattleOfGods.uproject" "/Game/Colosseum/Maps/Colosseum?game=/Script/BattleOfGods.HeroMode" -game -nullrhi -nosplash -unattended -nosound -usefixedtimestep -fps=60 -HeroDemo=duel1 -DuelSecs=400 "-Rules=0:0+5:1+34:1+10:3" -StuckTest -StuckPart=$1 -abslog=C:\\BattleOfGods\\Saved\\Logs\\stuck_$1.log >/dev/null 2>&1; grep -E "HERO stuck|Fatal|Assert" $L | sed 's/.*HERO/HERO/'; }
export -f one; printf '%s\n' 0 1 2 3 | xargs -P 4 -I{} bash -c 'one {}'
