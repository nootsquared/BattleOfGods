#!/bin/bash
# net_pack.sh: the packaged game walks into a lobby over the internet by its code, fights, and quits in the middle. It has to end with 0
cd /c/BattleOfGods; E="/g/Games/UE_5.8/Engine/Binaries/Win64/UnrealEditor-Cmd.exe"; L=Saved/Logs; rm -f $L/pk_*.log; C=(-RenderOffscreen -windowed -ForceRes -ResX=640 -ResY=360 -nosplash -unattended -nosound -forcelogflush -Tally)
ed(){ n=$1; t=$2; shift 2; timeout $t "$E" "C:\\BattleOfGods\\BattleOfGods.uproject" "/Game/Colosseum/Maps/Colosseum?game=/Script/BattleOfGods.HeroMode" -game "${C[@]}" "$@" -abslog=C:\\BattleOfGods\\Saved\\Logs\\pk_$n.log >/dev/null 2>&1; echo "$n exit $?"; }
w(){ for i in $(seq $3); do sleep 1; grep -q "$2" $L/pk_$1.log 2>/dev/null && return 0; done; return 1; }
ed host 300 -HeroLobby=1 -HeroBot -BotSecs=200 "-Rules=3:1+4:1+2:2" & w host "code published" 90; K=$(grep -o "lobby code [A-Z0-9]*" $L/pk_host.log | head -1 | awk '{print $3}'); echo "code $K"
ed swap 130 -FreshId -HeroBot -BotSecs=5 & w swap "signed in" 120 && echo swapped
(timeout 100 Dist/Shipping/Windows/BattleOfGods/Binaries/Win64/BattleOfGods-Win64-Shipping.exe "${C[@]}" -HeroJoin=$K -HeroBot -BotSecs=45 >/dev/null 2>&1; echo "packaged exit $?") & w host "HeroCharacter_1 waits" 80 && echo JOINED; w host "stage 2" 25 && echo FIGHTING; wait
