# click test and menu shots side by side, short report
W=1920 HH=1080 J=2 LG=1 TO=100 bash demo.sh menu keysui 2>&1 | grep frames
grep -h "HERO ui" /c/BattleOfGods/Saved/Logs/hero_keysui.log | sed -E 's/.*HERO ui (.*): hot (-?[0-9]+).*(screen [0-9]).*(casts [-0-9 ]+) cool.*menu ([0-9]) .*posed ([0-9]) yaw (-?[0-9]+) at (.*)/\1 | hot \2 | \3 | \4 | posed \6 yaw \7 at \8/' | cut -c1-120
grep -h "missing usage\|Invalid material\|Critical\|Fatal" /c/BattleOfGods/Saved/Logs/hero_menu.log /c/BattleOfGods/Saved/Logs/hero_keysui.log | cut -c1-200 | head -5
