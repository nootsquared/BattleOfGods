bash shot.sh s1 -60 -45 1.8 60 49 128 85 ${1:-5}; bash shot.sh s2 60 30 2 -70 -28 70 90 2; bash shot.sh s3 -100 30 1.8 -30 -5 60 90 2; bash shot.sh s4 196 -40 150 -30 10 40 85 2
python - <<'P'
from PIL import Image
P="C:/BattleOfGods/Art/previews/";s=Image.new('RGB',(2000,1130))
for i in range(4): s.paste(Image.open(P+f's{i+1}.png').convert('RGB').resize((996,560)),(i%2*1002,i//2*566))
s.save(P+'_grid.png')
P
grep -E "error X|\.ush|Failed to compile|/Engine/Generated" ../../Saved/Logs/BattleOfGods.log | tail -4 | cut -c1-300
