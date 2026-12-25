bash shot.sh g1 -60 -14 1.75 -30 2 0.4 85 ${1:-6}; bash shot.sh g2 -20 9 1.75 -4 0 0 80 2; bash shot.sh g3 30 -4 2.2 45 2 0 80 2; bash shot.sh g4 -48 40 1.75 -62 30 0 80 2
python - <<'P'
from PIL import Image
P="C:/BattleOfGods/Art/previews/";s=Image.new('RGB',(2000,1130))
for i in range(4): s.paste(Image.open(P+f'g{i+1}.png').convert('RGB').resize((996,560)),(i%2*1002,i//2*566))
s.save(P+'_grid.png')
P
