#!/bin/bash
# run an editor Python script without opening the editor
F=$(cygpath -w "$(realpath $1)"); "/g/Games/UE_5.8/Engine/Binaries/Win64/UnrealEditor-Cmd.exe" "C:\\BattleOfGods\\BattleOfGods.uproject" -EnablePlugins=MoverExamples,Mover -run=pythonscript -script="$F" -unattended -nosplash -nosound -AllowCommandletRendering -abslog=C:\\BattleOfGods\\Saved\\Logs\\cmd.log >/dev/null 2>&1; echo "exit $?"; grep -E "LogPython|LogMaterial: |Failed to compile" /c/BattleOfGods/Saved/Logs/cmd.log | cut -c1-600 | tail -${N:-15}
