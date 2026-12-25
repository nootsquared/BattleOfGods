#!/bin/bash
# tour.sh part parts : pictures of its share of tour.txt, labelled, on contact sheets shots/tour_<part>_<sheet>.png
cd /c/BattleOfGods; P=$1; M=$2; mapfile -t L < <(awk -v p=$P -v m=$M 'int((NR-1)/2)%m==p' Art/map/tour.txt); C=(); for l in "${L[@]}"; do C+=("${l#*|}"); done
W=960 HH=540 TO=${TO:-400} X="$X" bash Art/map/look.sh tour$P "${C[@]}" | grep -v sheet
printf '%s\n' "${L[@]}" | python -c "
import sys,glob; from PIL import Image,ImageDraw,ImageFont
P='$P'; n=[l.split('|')[0] for l in sys.stdin.read().splitlines()]; D='C:/BattleOfGods/Art/map/shots/'; F=ImageFont.truetype('arialbd.ttf',26)
for s in range(0,len(n),12):
    S=Image.new('RGB',(4*480,3*270))
    for i,m in enumerate(n[s:s+12]):
        try: a=Image.open(f'{D}tour{P}_{s+i:02d}.png').convert('RGB').resize((480,270),1)
        except Exception as e: continue
        d=ImageDraw.Draw(a); d.text((9,7),m,font=F,fill=(255,255,255),stroke_width=3,stroke_fill=(0,0,0)); S.paste(a,(i%4*480,i//4*270))
    S.save(f'{D}tour_{P}_{s//12}.png'); print(f'{D}tour_{P}_{s//12}.png')"
