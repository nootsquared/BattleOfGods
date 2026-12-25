#!/bin/bash
# shot.sh name ex ey ez tx ty tz fov
O="C:\\\\BattleOfGods\\\\Art\\\\previews\\\\$1.png"; F="/c/BattleOfGods/Art/previews/$1.png"; rm -f "$F"
echo "{\"out\":\"$O\",\"eye\":[$2,$3,$4],\"to\":[$5,$6,$7],\"fov\":${8:-80},\"delay\":${9:-1.5}}" > /c/BattleOfGods/Art/scripts/_shot.json
python /c/BattleOfGods/Art/scripts/ue.py /c/BattleOfGods/Art/scripts/ue_shot.py | grep -iE "error|Trace"
for i in $(seq 45); do [ -s "$F" ] && sleep 1 && echo "$1 ok" && exit; sleep 1; done; echo "$1 TIMEOUT"
