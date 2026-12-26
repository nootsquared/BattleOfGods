cd /c/BattleOfGods/Art/under; BL="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; run(){ "$BL" -b --python-exit-code 1 -P $1 -- "${@:2}" 2>&1 | grep -E "OUT|Error|error|line " ; }
for a in "$@"; do run parts.py ${a//+/ } & done; wait
