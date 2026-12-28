#!/bin/bash
# net_far.sh: two copies on this machine, each its own guest, meet over the internet service by lobby code and fight. Nothing in the logs shows an id
cd /c/BattleOfGods; E="/g/Games/UE_5.8/Engine/Binaries/Win64/UnrealEditor-Cmd.exe"; L=Saved/Logs; rm -f $L/far_*.log
go(){ n=$1; t=$2; shift 2; timeout $t "$E" "C:\\BattleOfGods\\BattleOfGods.uproject" "/Game/Colosseum/Maps/Colosseum?game=/Script/BattleOfGods.HeroMode" -game -RenderOffscreen -windowed -ForceRes -ResX=640 -ResY=360 -nosplash -unattended -nosound -forcelogflush -Tally "$@" -abslog=C:\\BattleOfGods\\Saved\\Logs\\far_$n.log >/dev/null 2>&1; echo "$n exit $?"; }
go host 260 -HeroLobby=1 -HeroBot -BotSecs=$((${1:-60}+80)) "-Rules=3:1+4:1+2:2" & for i in $(seq 90); do sleep 1; grep -qE "code published" $L/far_host.log 2>/dev/null && break; done
K=$(grep -o "lobby code [A-Z0-9]*" $L/far_host.log | head -1 | awk '{print $3}'); echo "code $K"; go code 160 -FreshId -HeroJoin=$K -HeroBot -BotSecs=$((${1:-60}-10)); wait
for r in host code; do echo "== $r"; grep -E "HERO online|HERO net|HERO sees|Fatal|Assert|Network Failure|TravelFailure|LogEOSP2P.*(Error|Warn)" $L/far_$r.log | cut -c31-220 | sed -E 's/[0-9a-f]{32}/<id>/g' | awk '!s[$0]++' | head -${2:-24}; done
