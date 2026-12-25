#!/bin/bash
# rebuild lobby/title materials from nothing (editing existing ones crashes the editor), then the stands
cd /c/BattleOfGods/Art/scripts; M=/c/BattleOfGods/Content/Colosseum/Materials
rm -f $M/M_StandStone.uasset $M/M_StandGold.uasset $M/M_StandBlack.uasset $M/M_Shaft.uasset $M/M_Title.uasset $M/M_Shade.uasset
for s in ue_stage ue_stage_mesh; do N=60 bash uecmd.sh $s.py | grep -E "LogPython: (mats|stage|nanite)|Assertion|LogPython: Error: [A-Z][a-z]+Error" | cut -c30-120; done; rm -f $M/M_Shaft.uasset; bash uecmd.sh ue_shaft.py >/dev/null   # the light goes last: importing its mesh after it breaks it
ls $M/M_Stand* $M/M_Shaft* $M/M_Title* $M/M_Shade* | wc -l
