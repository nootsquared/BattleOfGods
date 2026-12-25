#!/bin/bash
# check.sh : compiles without linking, so it needs no engine slot. Errors only.
cd /c/BattleOfGods; powershell -NoProfile -Command "& 'G:\Games\UE_5.8\Engine\Build\BatchFiles\Build.bat' BattleOfGodsEditor Win64 Development '-Project=C:\BattleOfGods\BattleOfGods.uproject' -WaitMutex -NoHotReloadFromIDE -NoLink" > Saved/check.log 2>&1; echo "exit $?"
grep -E "error|Result|Total exec|up to date" Saved/check.log | sed 's/.*BattleOfGods[\\/]//' | sort -u | cut -c1-330 | head -30
