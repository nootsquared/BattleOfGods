#!/bin/bash
# net_lobby.sh: one game opens a lobby and starts once two friends stand in it. One friend walks in by the code, the other clicks the lobby in the nearby list. GAME=path runs a packaged game instead of the editor
cd /c/BattleOfGods/Art/scripts; E="/g/Games/UE_5.8/Engine/Binaries/Win64/UnrealEditor-Cmd.exe"; L=/c/BattleOfGods/Saved/Logs; rm -f $L/lob_*.log /c/BattleOfGods/Saved/Hero/net[hc]_*.png /c/BattleOfGods/Saved/Hero/keysnet_*.png
go(){ n=$1; shift; if [ -n "$GAME" ]; then timeout $T "$GAME" "${C[@]}" "$@" -abslog=C:\\BattleOfGods\\Saved\\Logs\\lob_$n.log >/dev/null 2>&1; else timeout $T "$E" "C:\\BattleOfGods\\BattleOfGods.uproject" "/Game/Colosseum/Maps/Colosseum?game=/Script/BattleOfGods.HeroMode" -game "${C[@]}" "$@" -abslog=C:\\BattleOfGods\\Saved\\Logs\\lob_$n.log >/dev/null 2>&1; fi; echo "$n exit $?"; }
C=(-RenderOffscreen -windowed -ForceRes -ResX=1280 -ResY=720 -nosplash -unattended -nosound -forcelogflush -MULTIHOME=127.0.0.1)
T=112 go host -HeroLobby=2 -HeroBot -BotSecs=75 & for i in $(seq 30); do sleep 1; grep -q "lobby code" $L/lob_host.log 2>/dev/null && break; done; K=$(grep -o "lobby code [A-Z0-9]*" $L/lob_host.log | head -1 | awk '{print $3}'); echo "code $K"
(T=88 go click -HeroDemo=keysnet -NearTest) & sleep ${GAP:-24}; T=62 go code -HeroJoin=$K -HeroBot -BotSecs=45; wait
for r in host click code; do echo "== $r"; grep -E "HERO net|HERO online|Fatal|Assert|Ensure|Network Failure|joins? " $L/lob_$r.log | grep -v "Toolset\|Python\|Command" | cut -c31-190 | head -14; done
