#!/bin/bash
# net.sh [seconds]: two offscreen games on this machine, one opens its arena and the other walks in; both play by themselves. SPELL=n makes both keep to one spell, NET adds options (lag and loss)
export TAG; S=${1:-45}; W=${W:-960}; HH=${HH:-540}; rm -f /c/BattleOfGods/Saved/Hero/none_*.png; [ -n "$SPELL" ] && B="-BotSpell=$SPELL"
go(){ timeout $((S+60)) "/g/Games/UE_5.8/Engine/Binaries/Win64/UnrealEditor-Cmd.exe" "C:\\BattleOfGods\\BattleOfGods.uproject" "/Game/Colosseum/Maps/Colosseum?game=/Script/BattleOfGods.HeroMode" -game -RenderOffscreen -windowed -ForceRes -ResX=$W -ResY=$HH -nosplash -unattended -nosound -HeroBot -MULTIHOME=${IP:-127.0.0.1} $B $2 $3 $4 $5 -abslog=C:\\BattleOfGods\\Saved\\Logs\\net${TAG}_$1.log >/dev/null 2>&1; echo "$1 exit $?"; }
go host -HeroHost -BotSecs=$((S+8)) $NET & sleep 7; for c in $(seq ${C:-1}); do n=client; [ $c -gt 1 ] && n=client$c; go $n -HeroJoin=${IP:-127.0.0.1} -BotSecs=$S $NET & sleep 1; done; wait
for r in host client; do echo "== $r"; grep -E "HERO net|Fatal|Assertion|Ensure|LogNet: (Warning|Error)|LogNetPlayerMovement: Warn|Login|Join succeeded|Failure|Error:" /c/BattleOfGods/Saved/Logs/net${TAG}_$r.log | cut -c31-260 | sort | uniq -c | sort -rn | head -${N:-12}; done
python -I /c/BattleOfGods/Art/scripts/net_read.py $TAG
