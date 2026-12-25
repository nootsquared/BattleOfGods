#!/bin/bash
# giant_all.sh "raw parts" "mesh names or none for all" : finish, export, import, pack
cd /c/BattleOfGods/Art/map; [ "$1" != none ] && python giant_finish.py $1 | tail -12
export PARTS=${2:-$(cd blend/giant; ls SM_*.npz | sed 's/.npz//' | paste -sd,)}; LINES_MAX=40 bash ../scripts/bl.sh giant_fbx.py | grep -E "OUT|Err|FAIL|line"; MATS=${MATS:-1} MAX=1500 N=60 bash uerun.sh ue_giant.py giant; python pack.py | grep giant
