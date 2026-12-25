#!/bin/bash
# compile the game code, show only what matters; full log in Saved/build.log
cd /c/BattleOfGods; mkdir -p Saved
powershell -NoProfile -Command "& 'G:\Games\UE_5.8\Engine\Build\BatchFiles\Build.bat' BattleOfGodsEditor Win64 Development '-Project=C:\BattleOfGods\BattleOfGods.uproject' -WaitMutex -NoHotReloadFromIDE" > Saved/build.log 2>&1; R=$?
grep -E "error|Error|warning C|Result|Total exec|Unable|Live Coding|up to date" Saved/build.log | sort -u | head -${N:-40}; echo "exit $R"; [ $R = 0 ] || tail -5 Saved/build.log
