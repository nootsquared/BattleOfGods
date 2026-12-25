"""sheet of the last Blender looks: names"""
import sys,glob; from PIL import Image
F=[f for n in sys.argv[1:] for f in sorted(glob.glob(rf"C:\BattleOfGods\Art\map\shots\lma_b_{n}_*.png"))]; I=[Image.open(f).convert("RGB") for f in F]; I=[Image.eval(a,lambda v:min(255,int(v*1.6+12))) for a in I]; w,h=I[0].size; c=2; S=Image.new("RGB",(c*w,-(-len(I)//c)*h))
for i,a in enumerate(I): S.paste(a.resize((w,h)),(i%c*w,i//c*h))
S.save(r"C:\BattleOfGods\Art\map\shots\lma_b.png")
