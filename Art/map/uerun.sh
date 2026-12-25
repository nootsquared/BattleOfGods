#!/bin/bash
# uerun.sh script.py [tag]   one editor script. Two engine programs may run at a time (slots); uebuild.sh takes both. Prints our own lines and errors only.
source /c/BattleOfGods/Art/map/slot.sh; take_one
S=$(realpath "$1"); T=${2:-map}; L=/c/BattleOfGods/Saved/Logs/ue_$T.log; : > $L
"/g/Games/UE_5.8/Engine/Binaries/Win64/UnrealEditor-Cmd.exe" "C:\\BattleOfGods\\BattleOfGods.uproject" -run=pythonscript -script="$(cygpath -w "$S")" -unattended -nosplash -nosound -AllowCommandletRendering -abslog="$(cygpath -w $L)" >/dev/null 2>&1 </dev/null & P=$!
for i in $(seq 1 ${MAX:-600}); do sleep 1; grep -q "Log file closed" $L 2>/dev/null && break; kill -0 $P 2>/dev/null || break; done; sleep 1; kill -0 $P 2>/dev/null && { sleep 5; kill -9 $P 2>/dev/null; }
echo "ran ${i}s"; grep -E "LogPython|Failed to compile|error X|: error" $L | grep -vE "Missing cached|start-up script|ControlRigWorkflows|pip-enabled|ForceEnablePython|LogPythonScriptCommandlet" | cut -c1-500 | tail -${N:-25}
