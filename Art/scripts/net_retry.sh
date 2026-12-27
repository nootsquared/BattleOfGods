#!/bin/bash
# net_retry.sh : quick match is pointed at a match that turns it away, then at one that does not answer; both times it has to look on and open its own
E="/g/Games/UE_5.8/Engine/Binaries/Win64/UnrealEditor-Cmd.exe"; L=/c/BattleOfGods/Saved/Logs; rm -f $L/nr_*.log
go(){ n=$1; t=$2; shift 2; timeout $t "$E" "C:\\BattleOfGods\\BattleOfGods.uproject" "/Game/Colosseum/Maps/Colosseum?game=/Script/BattleOfGods.HeroMode" -game -RenderOffscreen -windowed -ForceRes -ResX=320 -ResY=180 -nosplash -unattended -nosound -forcelogflush -MULTIHOME=127.0.0.$n "$@" -abslog=C:\\BattleOfGods\\Saved\\Logs\\nr_$n.log >/dev/null 2>&1; }
cat > $L/fake.py <<'P'
import socket,time,sys
s=socket.socket(socket.AF_INET,socket.SOCK_DGRAM); s.bind((sys.argv[1],0)); T=time.time()
while time.time()-T<float(sys.argv[3]):
    s.sendto(b"BATTLEOFGODS3|7777|1|4|"+sys.argv[4].encode()+b"|0|1",("127.0.0."+sys.argv[2],7787)); time.sleep(.5)
P
go 1 85 -HeroHost -MaxIn=1 -HeroBot -BotSecs=75 & python C:/BattleOfGods/Saved/Logs/fake.py 127.0.0.1 2 80 AAAAA & python C:/BattleOfGods/Saved/Logs/fake.py 127.0.0.6 3 80 BBBBB &
sleep 16; go 2 70 -HeroQuick -HeroBot -BotSecs=55 & sleep 1; go 3 70 -HeroQuick -HeroBot -BotSecs=55 & wait
for i in 1 2 3; do echo "== $i"; grep -E "HERO net|HERO quick|Fatal|Assert|Network Failure" $L/nr_$i.log | grep -v "ommand" | cut -c12-20,42-160 | head -14; done
