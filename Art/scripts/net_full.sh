#!/bin/bash
# net_full.sh : a lobby for four and five people who want in. The fifth has to be told, the four have to play
E="/g/Games/UE_5.8/Engine/Binaries/Win64/UnrealEditor-Cmd.exe"; L=/c/BattleOfGods/Saved/Logs; rm -f $L/nf_*.log
go(){ n=$1; t=$2; shift 2; timeout $t "$E" "C:\\BattleOfGods\\BattleOfGods.uproject" "/Game/Colosseum/Maps/Colosseum?game=/Script/BattleOfGods.HeroMode" -game -RenderOffscreen -windowed -ForceRes -ResX=320 -ResY=180 -nosplash -unattended -nosound -forcelogflush -MULTIHOME=127.0.0.$n "$@" -abslog=C:\\BattleOfGods\\Saved\\Logs\\nf_$n.log >/dev/null 2>&1; }
go 1 100 -HeroLobby=3 -HeroBot -BotSecs=90 "-Rules=${R:-0:0}" & for i in $(seq 40); do sleep 1; grep -q "lobby code" $L/nf_1.log 2>/dev/null && break; done; K=$(grep -o "lobby code [A-Z0-9]*" $L/nf_1.log | head -1 | awk '{print $3}')
for i in 2 3 4; do go $i 70 -HeroJoin=$K -HeroBot -BotSecs=60 & sleep 1; done; sleep 9; go 5 45 -HeroJoin=$K -HeroBot -BotSecs=40 & wait
for i in 1 2 3 4 5; do echo "== $i"; grep -E "HERO net|HERO sees|Fatal|Assert|Network Failure|erver full" $L/nf_$i.log | grep -v "ommand" | cut -c12-20,42-160 | head -12; done
