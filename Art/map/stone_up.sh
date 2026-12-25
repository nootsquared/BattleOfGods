#!/bin/bash
# materials (with "m"), then every changed mesh, then the packed list
cd /c/BattleOfGods/Art/map; [ "$1" = m ] && bash uerun.sh ue_stone_mats.py stone; N=60 bash uerun.sh ue_stone_in.py stone | grep -vE "LogPython: in "; python stone_place.py; python pack.py | tail -1
