#!/bin/bash
# package.sh Development|Shipping : makes the game that runs without Unreal. Result in Dist/<config>/Windows, full log in Saved/package_<config>.log
C=${1:-Shipping}; cd /c/BattleOfGods; mkdir -p Dist
powershell -NoProfile -Command "(Get-Process -Id \$PID).PriorityClass='BelowNormal'; & 'G:\Games\UE_5.8\Engine\Build\BatchFiles\RunUAT.bat' BuildCookRun '-project=C:\BattleOfGods\BattleOfGods.uproject' -noP4 -platform=Win64 -clientconfig=$C -build -cook -stage -pak -iostore -compressed -prereqs -archive '-archivedirectory=C:\BattleOfGods\Dist\\Next' -utf8output -unattended ${EXTRA}" > Saved/package_$C.log 2>&1; R=$?
grep -E "error C|Error:|ERROR|BUILD SUCC|BUILD FAIL|Success -|Failure -|ExitCode" Saved/package_$C.log | sort -u | head -25 | cut -c1-260; du -sh Dist/Next/Windows 2>/dev/null; echo "exit $R"
