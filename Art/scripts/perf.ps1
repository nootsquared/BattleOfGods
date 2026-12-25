param([string]$x="", [int]$w=1920, [int]$h=1080)
$cmd = "HighResShot 1600x900,r.VSync 0,t.MaxFPS 0,r.GPUCsvStatsEnabled 1,r.ProfileGPU.ShowUI 0" + $x
$p = Start-Process -FilePath "G:\Games\UE_5.8\Engine\Binaries\Win64\UnrealEditor.exe" -ArgumentList "`"C:\BattleOfGods\BattleOfGods.uproject`" /Game/Colosseum/Maps/Colosseum -game -windowed -ResX=$w -ResY=$h -NoSplash -nosound -ExecCmds=`"$cmd`" -csvCaptureFrames=900 -csvCategories=GPU -ExitAfterCsvProfiling -unattended -abslog=C:\BattleOfGods\Saved\Logs\perf.log" -PassThru
if (-not $p.WaitForExit(80000)) { $p.Kill(); "timed out, stopped own game process" }
python C:\BattleOfGods\Art\scripts\perf.py
