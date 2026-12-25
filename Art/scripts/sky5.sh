bash shot.sh s1 -106 0 1.8 -60 0 48 85 ${1:-5}; bash shot.sh s2 60 30 2 -70 -28 70 90 2; bash shot.sh s3 -100 30 1.8 -30 -5 60 90 2; bash shot.sh s4 0 -100 2 0 0 75 90 2
python - <<'P'
from PIL import Image
P="C:/BattleOfGods/Art/previews/";s=Image.new('RGB',(2000,1130))
for i in range(4): s.paste(Image.open(P+f's{i+1}.png').convert('RGB').resize((996,560)),(i%2*1002,i//2*566))
s.save(P+'_grid.png')
P
