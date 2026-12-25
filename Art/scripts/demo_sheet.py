import sys,glob
from PIL import Image,ImageDraw
for n in sys.argv[1:]:
    F=sorted(glob.glob(f"C:/BattleOfGods/Saved/Hero/{n}_*.png")); 
    if not F: print("no frames",n); continue
    I=[Image.open(f).convert("RGB") for f in F]; w,h=I[0].size; C=min(4,len(I)); s=min(1,1980/(C*w)); w2,h2=int(w*s),int(h*s); R=(len(I)+C-1)//C; S=Image.new("RGB",(C*w2,R*h2)); d=ImageDraw.Draw(S)
    for i,x in enumerate(I): S.paste(x.resize((w2,h2),Image.LANCZOS),(i%C*w2,i//C*h2)); d.text((i%C*w2+6,i//C*h2+4),str(i),fill=(255,255,0))
    S.save(f"C:/BattleOfGods/Art/previews/hero_{n}.png")
