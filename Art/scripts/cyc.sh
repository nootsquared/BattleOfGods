#!/bin/bash
# save + close my editor, rebuild the game code, reopen
cd /c/BattleOfGods/Art/scripts; if python ue.py ue_dirty.py >/dev/null 2>&1; then python ue.py ue_idle.py >/dev/null; python ue.py ue_save.py | tail -2; timeout 20 python ue.py ue_quit.py >/dev/null 2>&1; for i in $(seq 40); do tasklist | grep -q "UnrealEditor.exe" || break; sleep 1; done; fi
bash build.sh
