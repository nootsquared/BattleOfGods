from PIL import Image,ImageDraw,ImageFont
D="Art/map/shots/"; f=ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf",30)
def sheet(o,L):
    S=Image.new("RGB",(1920,540*((len(L)+1)//2))); d=ImageDraw.Draw(S)
    for i,(n,t) in enumerate(L): x,y=i%2*960,i//2*540; S.paste(Image.open(D+n+".png").convert("RGB").resize((960,540),Image.LANCZOS),(x,y)); d.text((x+18,y+14),t,font=f,fill="white",stroke_width=3,stroke_fill="black")
    S.save(D+o,quality=92)
sheet("areas_1.jpg",[(f"p1_0{i}",t) for i,t in enumerate(("Site A, shrine of Zeus","Site B, Neptune's court","Hall","Left arch, the cells","Gallery","Court, the armoury","Middle","Tunnel, the wine store"))])
sheet("areas_2.jpg",[("p1_08","South stair")]+[(f"p2_0{i}",t) for i,t in enumerate(("North stair","A steps, the trophies","Street, the shops","Cages","Gatehouse","Channel","Columns, the stone yard","Wheel","B steps"))])
