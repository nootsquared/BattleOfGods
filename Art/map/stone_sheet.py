import sys,json; from PIL import Image,ImageDraw
D="C:/BattleOfGods/Art/map/blend/"; N=[q["name"] for q in json.load(open(D+"stone_plan.json"))] if sys.argv[1].isdigit() else sys.argv[1:]
if sys.argv[1].isdigit(): a=int(sys.argv[1]); N=N[a*12:a*12+12]
c=4; w,h=480,315; S=Image.new("RGB",(c*w,-(-len(N)*2//c)*h),(90,110,90))
import os
for i,n in enumerate(N):
    for v in(0,1):
        f=D+f"cv_{n}_{v}.png"
        if os.path.exists(f): im=Image.open(f).convert("RGBA").resize((w,h)); j=i*2+v; S.paste(im,(j%c*w,j//c*h),im); ImageDraw.Draw(S).text((j%c*w+8,j//c*h+6),n,fill="yellow",font_size=22)
S.save(D+"st_sheet.png")
