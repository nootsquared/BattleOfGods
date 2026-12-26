# sheet.py out.png cols w h file... : frames side by side
import sys; from PIL import Image
o,c,w,h=sys.argv[1],*map(int,sys.argv[2:5]); f=sys.argv[5:]; S=Image.new("RGB",(c*w,h*((len(f)+c-1)//c)))
for i,x in enumerate(f): S.paste(Image.open(x).convert("RGB").resize((w,h)),(i%c*w,i//c*h))
S.save(o); print(len(f))
