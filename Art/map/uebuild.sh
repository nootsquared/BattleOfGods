#!/bin/bash
# compiles the game's C++
source /c/BattleOfGods/Art/map/slot.sh; take_all; cd /c/BattleOfGods; timeout 400 bash Art/scripts/build_beside.sh 2>&1 | grep -vi "warning" | sed 's/.*BattleOfGods[\\/]//' | sort -u | cut -c1-260 | head -${N:-40}
