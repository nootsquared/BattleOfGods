#!/bin/bash
# look.sh "c00 1 3 5 8" "s02 0 2 4" ... : play the scripted runs together, then lay out the frames asked for
cd /c/BattleOfGods/Art/scripts; export W=${W:-1280} HH=${HH:-720} J=${J:-4} LG=${LG:-2}; N=""; for a in "$@"; do N="$N ${a%% *}"; done
timeout ${TL:-110} bash demo.sh $N > ../../Saved/_look.txt 2>&1; for a in "$@"; do python see.py $a & done; wait
for n in $N; do grep -hE "Fatal|Ensure cond|HERO cast" ../../Saved/Logs/hero_$n.log | cut -c1-200 | head -3; grep -h "HERO t " ../../Saved/Logs/hero_$n.log | sed 's/.*HERO t/'$n' t/; s/at V.*//' | tail -${TAIL:-2}; done
