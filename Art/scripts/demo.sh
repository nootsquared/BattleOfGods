#!/bin/bash
# demo.sh name [name...] : play scripted moves in separate offscreen game processes I start, two at a time; frames go to Saved/Hero, sheets to previews/hero_<name>.png
W=${W:-720}; HH=${HH:-900}; mkdir -p /c/BattleOfGods/Saved/Hero
one(){ rm -f /c/BattleOfGods/Saved/Hero/$1_*.png; timeout ${TO:-110} "/g/Games/UE_5.8/Engine/Binaries/Win64/UnrealEditor-Cmd.exe" "C:\\BattleOfGods\\BattleOfGods.uproject" "/Game/Colosseum/Maps/Colosseum?game=/Script/BattleOfGods.HeroMode" -game -RenderOffscreen -windowed -ForceRes -ResX=$W -ResY=$HH -nosplash -unattended -nosound -usefixedtimestep -fps=${FPS:-60} -HeroDemo=$1 $X -abslog=C:\\BattleOfGods\\Saved\\Logs\\hero_$1.log >/dev/null 2>&1; echo "$1 exit $? frames $(ls /c/BattleOfGods/Saved/Hero/$1_*.png 2>/dev/null | wc -l)"; grep -E "HERO|Fatal|Assert|Ensure cond|LogHero|Failed to load.*Hero" /c/BattleOfGods/Saved/Logs/hero_$1.log | grep -vE "HERO (cape|cursor|style|idle)" | cut -c42-260 | head -${LG:-6}; }
export -f one; export X W HH FPS TO LG; printf '%s\n' "$@" | xargs -P ${J:-2} -I{} bash -c 'one {}'
python /c/BattleOfGods/Art/scripts/demo_sheet.py "$@"
