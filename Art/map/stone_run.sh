#!/bin/bash
# stone_run.sh script.py : both halves of a modelling script side by side ; stone_run.sh script.py names... : only those
cd /c/BattleOfGods/Art/map; B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; s=$1; shift; t=$(basename $s .py)
if [ $# -gt 0 ]; then "$B" -b --python-exit-code 1 -P $s -- "$@" > blend/$t.0.log 2>&1; rm -f blend/$t.1.log; else for j in 0 1; do "$B" -b --python-exit-code 1 -P $s -- $j 2 > blend/$t.$j.log 2>&1 & done; wait; fi
grep -hA9 -E "BROKE|Traceback" blend/$t.*.log | cut -c1-260 | head -40; echo "made $(grep -hc '^OUT' blend/$t.*.log | paste -sd+ | bc 2>/dev/null)"
