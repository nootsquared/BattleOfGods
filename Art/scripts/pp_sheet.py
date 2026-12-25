import glob,re,os
from PIL import Image,ImageDraw
L=sorted(glob.glob("t_*.webp")); S=Image.new("RGB",(4*300,3*260),"white"); d=ImageDraw.Draw(S)
for k,f in enumerate(L):
    i=f[2:-5]; h=open(f"m_{i}.html",encoding="utf8",errors="ignore").read(); a=re.search(r'"Animat[^:]*":([^,}]{1,30})',h); li=re.findall(r'(CC0[^"<]{0,12}|CC-BY[^"<]{0,8}|Public Domain|Creative Commons[^"<]{0,20})',h)[:2]; g=re.findall(r'static.poly.pizza/([\w-]+)\.glb',h)[:1]; cr=re.search(r'"Username":"([^"]+)"',h); an=re.findall(r'[Aa]nimations?[^<]{0,40}',h)[:2]
    im=Image.open(f).convert("RGB"); im.thumbnail((290,225)); S.paste(im,(k%4*300,k//4*260)); d.text((k%4*300+4,k//4*260+230),i+" "+str(li[:1]),fill="black"); print(i,li,g,cr and cr[1],an)
S.save("sheet.png")
