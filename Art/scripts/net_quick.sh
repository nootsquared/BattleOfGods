#!/bin/bash
# net_quick.sh : five copies press quick match, two of them at once. Four must end up in one match, the fifth in one of its own
E="/g/Games/UE_5.8/Engine/Binaries/Win64/UnrealEditor-Cmd.exe"; L=/c/BattleOfGods/Saved/Logs; rm -f $L/nq_*.log; S=${1:-60}
go(){ timeout $((S+60)) "$E" "C:\\BattleOfGods\\BattleOfGods.uproject" "/Game/Colosseum/Maps/Colosseum?game=/Script/BattleOfGods.HeroMode" -game -RenderOffscreen -windowed -ForceRes -ResX=320 -ResY=180 -nosplash -unattended -nosound -forcelogflush -MULTIHOME=127.0.0.$1 -HeroQuick -HeroBot -BotSecs=$2 $X -abslog=C:\\BattleOfGods\\Saved\\Logs\\nq_$1.log >/dev/null 2>&1; echo "$1 exit $?"; }
go 1 $S & go 2 $S & sleep 7; go 3 $((S-7)) & go 4 $((S-7)) & sleep ${W5:-16}; go 5 $((S-23)) & wait
for i in 1 2 3 4 5; do echo "== $i"; grep -E "HERO quick|HERO net|HERO sees|Fatal|Assert|Ensure|Network Failure" $L/nq_$i.log | cut -c12-20,42-150 | head -${LG:-16}; done
