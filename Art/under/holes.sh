#!/bin/bash
# four at once: where can one look past the stone. holes.sh [skip mesh ...]
cd /c/BattleOfGods; for i in 0 1 2 3; do "/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --python-exit-code 1 -P Art/under/holes.py -- $i 4 "$@" 2>&1 | grep -E "HOLE|JOINT|Error" & done; wait
