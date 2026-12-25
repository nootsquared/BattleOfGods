#!/bin/bash
# compile check that works while the editor is open
cd /c/BattleOfGods; powershell -NoProfile -Command "& 'G:\Games\UE_5.8\Engine\Build\BatchFiles\Build.bat' BattleOfGods Win64 Development '-Project=C:\BattleOfGods\BattleOfGods.uproject' -WaitMutex -SkipLink" > Saved/build_game.log 2>&1; grep -E "error|warning C|Result|Unable" Saved/build_game.log | sort -u | cut -c1-330 | head -40
