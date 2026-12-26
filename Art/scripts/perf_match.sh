#!/bin/bash
# perf_match.sh [flags]: how fast a full ten player fight runs at 2560x1440, picture not shown
timeout 100 "/g/Games/UE_5.8/Engine/Binaries/Win64/UnrealEditor-Cmd.exe" "C:\\BattleOfGods\\BattleOfGods.uproject" "/Game/Colosseum/Maps/Colosseum?game=/Script/BattleOfGods.HeroMode" -game -RenderOffscreen -windowed -ForceRes -ResX=2560 -ResY=1440 -nosplash -unattended -nosound -HeroDemo=duel6 -DuelSecs=60 -FilmFps=.001 "-Rules=0:0+34:0" "-ExecCmds=r.VSync 0,t.MaxFPS 0,r.GPUCsvStatsEnabled 1" -csvCaptureFrames=${F:-2600} -csvCategories=GPU,Exclusive,Ticks -ExitAfterCsvProfiling "$@" -abslog=C:\\BattleOfGods\\Saved\\Logs\\perfm.log >/dev/null 2>&1
python C:/BattleOfGods/Art/scripts/perf.py
