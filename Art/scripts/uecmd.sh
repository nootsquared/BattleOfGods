#!/bin/bash
# run an editor Python script without opening the editor. The shell sometimes misses the program ending, so the log's last line is what we wait for
F=$(cygpath -w "$(realpath $1)"); L=/c/BattleOfGods/Saved/Logs/cmd.log; : > $L
"/g/Games/UE_5.8/Engine/Binaries/Win64/UnrealEditor-Cmd.exe" "C:\\BattleOfGods\\BattleOfGods.uproject" -run=pythonscript -script="$F" -unattended -nosplash -nosound -AllowCommandletRendering -abslog=C:\\BattleOfGods\\Saved\\Logs\\cmd.log >/dev/null 2>&1 </dev/null & P=$!
for i in $(seq 1 ${MAX:-170}); do sleep 1; grep -q "Log file closed" $L 2>/dev/null && break; kill -0 $P 2>/dev/null || break; done; disown $P 2>/dev/null
echo "ended after ${i}s"; grep -E "LogPython|Failed to compile|error X|: error" $L | grep -v "Missing cached" | cut -c1-600 | tail -${N:-15}
