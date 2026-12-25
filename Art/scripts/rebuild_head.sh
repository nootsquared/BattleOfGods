#!/bin/bash
# hair, clothes and face paint together, then join, rig and three pictures together
( bash bl.sh hero_hair.py | grep -E "tris|Err|FAIL"; bash bl.sh hero_gear.py | grep -E "Err|pieces|FAIL"; bash bl.sh hero_dress.py | grep -E "Error|dressed|FAIL" )      # writes the bakes the painter reads, so it goes first
for p in hr hl; do python hero_skin.py $p 2>&1 | grep -v ^part & done; wait; python hero_skin.py merge 2>&1 | tail -1
NOSHOW=1 bash hero_all.sh | grep -E "tris|Err"
B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
bash bl.sh hero_rig.py | grep -E "Err|FAIL|exported"; for v in "s1 facel" "s2 faces" "s3 face"; do set -- $v; "$B" -b --python-exit-code 1 -P hero_show.py -- ../hero/rigged.blend C:/BattleOfGods/Art/previews/$1.png $2 2>&1 | grep -E "Error" & done; wait
cd ../previews; python -c "from PIL import Image as I; L=[I.open(f's{i}.png').convert('RGB') for i in (1,2,3)]; o=I.new('RGB',(sum(i.width for i in L),L[0].height)); x=0
for i in L: o.paste(i,(x,0)); x+=i.width
o.save('_face.png')"
