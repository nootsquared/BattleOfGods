"""see.py name i j k ... : lay chosen frames of a scripted run side by side, big enough to judge"""
import sys; from PIL import Image
n=sys.argv[1]; F=[int(x) for x in sys.argv[2:]]; I=[Image.open(f"C:/BattleOfGods/Saved/Hero/{n}_{i:02d}.png").convert("RGB") for i in F]; w=960; h=int(I[0].height*w/I[0].width); c=2; S=Image.new("RGB",(w*c,h*((len(I)+1)//c)))
for k,im in enumerate(I): S.paste(im.resize((w,h),Image.LANCZOS),((k%c)*w,(k//c)*h))
S.save("C:/BattleOfGods/Saved/_"+n+".jpg",quality=88)
