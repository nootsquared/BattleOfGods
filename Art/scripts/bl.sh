#!/bin/bash
# bl.sh script.py [more.py...] : run each in background Blender, showing only useful output
for s in "$@"; do "/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --python-exit-code 1 -P "$s" 2>&1 | grep -vE "^(Blender |$)|Saved:|Saved as|Quit" | tail -${LINES_MAX:-25}; [ ${PIPESTATUS[0]} = 0 ] || { echo "FAILED $s"; exit 1; }; done
