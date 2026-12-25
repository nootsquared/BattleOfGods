#!/bin/bash
# hero_all.sh [gear] [paint] [skin] : rebuild what changed, everything that can run together does
[[ "$*" == *gear* ]] && { ./bl.sh hero_gear.py | grep -E "Error|pieces|FAILED"; }
if [[ "$*" == *paint* ]]; then python hero_paint.py gear 2>&1 | tail -2 & python hero_paint.py cloth 2>&1 | tail -2 & fi
if [[ "$*" == *skin* ]]; then ( for p in hr hl arms suit; do python hero_skin.py $p 2>&1 | grep -v ^part & done; wait; python hero_skin.py merge 2>&1 | tail -2 ) & fi
wait; ./bl.sh hero_join.py | grep -E "Error|tris|hidden|FAILED"
B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; sh(){ "$B" -b --python-exit-code 1 -P hero_show.py -- ../hero/hero.blend C:/BattleOfGods/Art/previews/$1.png $2 2>&1 | grep -E "Error|line "; }
[ -n "$NOSHOW" ] || { sh s1 f,tq,tqb & sh s2 face,faces,bust & sh s3 torso,legs,b & wait; }
