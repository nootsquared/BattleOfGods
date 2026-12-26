#!/bin/bash
# net_bots.sh: a host and one friend, with bots on both sides, play rounds; what each machine saw is compared afterwards
cd /c/BattleOfGods/Art/scripts; E="/g/Games/UE_5.8/Engine/Binaries/Win64/UnrealEditor-Cmd.exe"; L=/c/BattleOfGods/Saved/Logs; rm -f $L/nb_*.log
go(){ n=$1; shift; timeout $T "$E" "C:\\BattleOfGods\\BattleOfGods.uproject" "/Game/Colosseum/Maps/Colosseum?game=/Script/BattleOfGods.HeroMode" -game -RenderOffscreen -windowed -ForceRes -ResX=640 -ResY=360 -nosplash -unattended -nosound -forcelogflush -MULTIHOME=127.0.0.1 "$@" -abslog=C:\\BattleOfGods\\Saved\\Logs\\nb_$n.log >/dev/null 2>&1; echo "$n exit $?"; }
S=${1:-75}; T=$((S+110)) go host -HeroLobby=1 -HeroBot -BotSecs=$S "-Rules=${R:-3:1+4:1+2:2}" & for i in $(seq 40); do sleep 1; grep -q "lobby code" $L/nb_host.log 2>/dev/null && break; done; K=$(grep -o "lobby code [A-Z0-9]*" $L/nb_host.log | head -1 | awk '{print $3}'); echo "code $K"; T=$((S+90)) go code -HeroJoin=$K -HeroBot -BotSecs=$((S-10)); wait
for r in host code; do echo "== $r"; grep -E "HERO net|HERO sees|Fatal|Assert|Ensure|Network Failure" $L/nb_$r.log | grep -v "Toolset\|Python\|Command" | cut -c42-150 | head -26; done
