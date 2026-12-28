#!/bin/bash
# every aimed spell at a target that stands, runs and hangs in the air: does it land, and does the ring tell the truth? About 80 s.
L="$@"; [ -z "$L" ] && L=$(echo air{s,m,h}{0,1,2,3}); cd /c/BattleOfGods; X="-nullrhi" J=4 W=320 HH=180 FPS=60 TO=70 bash Art/scripts/demo.sh $L >/dev/null 2>&1
python - <<'P'
import re,glob,os,time
D={}
for k in 'smh':
    for n in range(4):
        f='Saved/Logs/hero_air%s%d.log'%(k,n)
        for l in open(f,encoding='utf8',errors='ignore'):
            m=re.search(r'AIRTEST spell (\d+) (first touch ([\d.]+) s, ring says ([-\d.]+)|took (-?\d+) health, threw him ([\d.]+)|would not start)',l)
            if not m: continue
            e=D.setdefault(int(m[1]),{}).setdefault(k,['-','-','-','-'])
            if m[3]: e[0],e[1]=m[3],m[4]
            elif m[5]: e[2],e[3]=m[5],m[6]
            else: e[0]='NO'
N="Flame Snap Quake Fist Ice Tether Chain Volley Heaven Judge Seek Comet Smoke Swap Sanc Oracle Arrow Mend Light Renew Steal Wall Bronze Mirror Prints Eye Cry Borrow Cage Flip Still Blades Lash Recall Thunder Chariot Serpent Wave Brand Hands Star Statue".split()
print('%-9s'%'spell','   '.join('%-27s'%x for x in('standing: touch ring dmg far','running','in the air')))
for s in sorted(D): print('%-9s'%N[s],'   '.join('%-27s'%('%5s %5s %4s %5s'%tuple(D[s].get(k,['?']*4))) for k in 'smh'))
P
