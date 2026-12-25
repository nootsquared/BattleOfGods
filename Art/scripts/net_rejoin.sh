#!/bin/bash
# net_rejoin.sh: one arena stays open while a friend walks in, quits, and walks in again; meanwhile a third game looks for the arena by itself through the menu
cd /c/BattleOfGods/Art/scripts; E="/g/Games/UE_5.8/Engine/Binaries/Win64/UnrealEditor-Cmd.exe"
go(){ n=$1; shift; timeout $T "$E" "C:\\BattleOfGods\\BattleOfGods.uproject" "/Game/Colosseum/Maps/Colosseum?game=/Script/BattleOfGods.HeroMode" -game -RenderOffscreen -windowed -ForceRes -ResX=960 -ResY=540 -nosplash -unattended -nosound -MULTIHOME=127.0.0.1 "$@" -abslog=C:\\BattleOfGods\\Saved\\Logs\\rejoin_$n.log >/dev/null 2>&1; echo "$n exit $?"; }
T=80 go host -HeroHost -HeroBot -BotSecs=62 & sleep 7
(T=60 go look -HeroDemo=keysnet) &
T=60 go a -HeroJoin=127.0.0.1 -HeroBot -BotSecs=12; T=60 go b -HeroJoin=127.0.0.1 -HeroBot -BotSecs=12; wait
cd ../../Saved/Logs; grep -E "joins side|friends join|UNetConnection::Close|Logout|Fatal|Assert|Ensure" rejoin_host.log | cut -c1-190 | head -12; echo "players each second:"; grep NETSTATE rejoin_host.log | awk '{print $3}' | uniq -c | awk '{printf $1" "}'; echo; grep -o "seen [1-9] \[[0-9.:]*\]" rejoin_look.log | sort | uniq -c; grep -E "Fatal|Assert|Ensure" rejoin_*.log | head
