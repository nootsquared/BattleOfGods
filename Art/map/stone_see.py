import sys; from PIL import Image; import glob
N=sys.argv[1:]; I=[]
for n in N: I+=sorted(glob.glob(f"blend/ar_{n}_*.png"))
c=3; w,h=640,427; S=Image.new("RGB",(c*w,-(-len(I)//c)*h))
for i,f in enumerate(I): S.paste(Image.open(f).convert("RGB").resize((w,h)),(i%c*w,i//c*h))
S.save("blend/ar_sheet.png")
