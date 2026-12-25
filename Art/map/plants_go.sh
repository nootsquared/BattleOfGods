#!/bin/bash
# plants_go.sh [names] : npz -> fbx -> engine. No names: everything
cd /c/BattleOfGods/Art/map; D="$*"; A="${D:-$(ls blend/plants | sed 's/.npz//' | tr '\n' ' ')}"; set -- $A; H=$(( ($#+1)/2 )); 
PL="${*:1:$H}" LINES_MAX=400 bash ../scripts/bl.sh 'C:\BattleOfGods\Art\map\plants_bl.py' > out/plants_x1.log 2>&1 & 
[ $# -gt 1 ] && { PL="${*:$((H+1))}" LINES_MAX=400 bash ../scripts/bl.sh 'C:\BattleOfGods\Art\map\plants_bl.py' > out/plants_x2.log 2>&1 & }
wait; cat out/plants_x[12].log | grep -E "FAILED|Error" ; [ -n "$D" ] && echo "$D" > out/plants_do.txt || echo "mats meshes" > out/plants_do.txt
N=200 bash uerun.sh ue_plants.py plants > out/plants_ue.log 2>&1; grep -vE "LogPython: (in|mat) |Missing AppendVector" out/plants_ue.log | cut -c1-260 | tail -8; echo GO-DONE
