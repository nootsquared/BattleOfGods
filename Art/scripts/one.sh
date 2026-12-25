#!/bin/bash
# one.sh name secs args... : a single off-screen game, log in Saved/Logs/one_<name>.log
n=$1; t=$2; shift 2; timeout $t "/g/Games/UE_5.8/Engine/Binaries/Win64/UnrealEditor-Cmd.exe" "C:\\BattleOfGods\\BattleOfGods.uproject" "/Game/Colosseum/Maps/Colosseum?game=/Script/BattleOfGods.HeroMode" -game -RenderOffscreen -windowed -ForceRes -ResX=1280 -ResY=720 -nosplash -unattended -nosound -forcelogflush -abslog=C:\\BattleOfGods\\Saved\\Logs\\one_$n.log "$@" >/dev/null 2>&1; echo "$n exit $?"
