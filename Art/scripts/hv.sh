#!/bin/bash
"/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --python-exit-code 1 -P hero_view.py -- "$@" 2>&1 | grep -E "Error|error|line " 
