"""the named plan and the picture sheet"""
from PIL import Image,ImageDraw,ImageFont; F="C:/BattleOfGods/Content/UI/Fonts/"; f=lambda n,s:ImageFont.truetype(F+n,s); PS,BC,BM="ProtestStrike.ttf","BarlowCondensed-SemiBold.ttf","BarlowCondensed-Medium.ttf"
im=Image.open("shots/top.png").convert("RGB"); s=8.8; q=lambda x,y:(1100+x*s,1100-y*s); P=760; o=Image.new("RGB",(2200+P,2200),(24,21,26)); o.paste(im,(P,0)); d=ImageDraw.Draw(o); INK=(26,18,20); CR=(251,240,216); G=(232,170,62)
def lab(x,y,t,h=None,z=30,c=CR):
    a,b=q(x,y); a+=P; ft=f(PS,z); d.text((a,b),t,font=ft,fill=c,anchor="mm",stroke_width=max(4,z//8),stroke_fill=INK)
    if h: d.text((a,b+z*.86),h,font=f(BC,int(max(22,z*.66))),fill=c,anchor="mm",stroke_width=4,stroke_fill=INK)
for x,y,t,h,z in ((0,-101,"ATTACKERS START","8.8 m, old arena floor",34),(0,90,"DEFENDERS START","8.8 m, old arena floor",34),(-3,-80,"COURT","0 m",30),(-54,-77,"COLUMNS","0 m",36),(-64,-33,"RAMP","up to 2.5 m",28),(-64,29,"A","2.5 m",70),(-93,12,"GALLERY","5.5 m",25),(-30,-1.5,"PASSAGE",None,22),(-28,22.5,"AQUEDUCT","4.5 m",27),(-10,-57,"LEFT ARCH",None,23),(15,-54,"RIGHT ARCH",None,23),(2,-28,"MIDDLE","0 m",44),(-30,-33.5,"CELLS",None,24),(-3,15,"GATEHOUSE",None,24),(3,50,"HALL","2 m",30),(38,24,"BALCONY","4.5 m",25),(53,-64.5,"CAGES","0 m",36),(73,-38,"WHEEL","0 m",30),(31,-36.8,"CROSS",None,24),(43,-19.5,"DRAIN","under the ground",24),(69,26,"B","0 m",70),(100,12,"TUNNEL",None,23),(24,64,"STREET","2 m",30),(-52,56,"A STEPS",None,25),(72,48,"B STEPS",None,25)): lab(x,y,t,h,z)
def tag(x,y,n):
    a,b=q(x,y); a+=P; d.polygon([(a,b-25),(a+25,b),(a,b+25),(a-25,b)],fill=G,outline=INK,width=4); d.text((a,b-1),n,font=f(PS,26),fill=INK,anchor="mm")
for t in [(2,-7.5,"1"),(-17,10,"2"),(27,-1.5,"2"),(-38.7,-33,"3"),(5.7,22.5,"4"),(40.7,-36.5,"4"),(46,-69.3,"5"),(49,-58.8,"5"),(62.7,-60,"5"),(-13,18.7,"6"),(45.5,20,"6"),(14,-19.5,"7")]: tag(*t)
x=56; d.text((x,60),"UNDER",font=f(PS,118),fill=CR); d.text((x,172),"THE FLOOR",font=f(PS,118),fill=CR); y=330
def para(t,ft,c,w=650,g=1.22):
    global y
    l=""
    for k in t.split():
        if d.textlength(l+" "+k,font=ft)>w: d.text((x,y),l.strip(),font=ft,fill=c); y+=int(ft.size*g); l=k
        else: l+=" "+k
    d.text((x,y),l.strip(),font=ft,fill=c); y+=int(ft.size*g)
para("The arena floor has been dug open. This is what the Colosseum was hiding.",f(BM,38),(214,200,182)); y+=34
for n,h,t in (("1","The Pillar","27 m of marble. Three big spells bring it down, away from the last hit. North crushes the gate, south splits the middle."),("2","The two lifts","One chain. When one goes up, the other comes down."),("3","Cracked wall","Wide gold cracks mean it breaks. One spell."),("4","Bronze gates","They drop and lift. Spells pass, people don't."),("5","Cages","Hidden behind bars, but never safe."),("6","Drops","Knock somebody off the edge."),("7","The channel","Two metres down. Lightning runs along it, ice shuts it.")):
    d.polygon([(x+22,y),(x+44,y+22),(x+22,y+44),(x,y+22)],fill=G); d.text((x+22,y+21),n,font=f(PS,25),fill=INK,anchor="mm"); x+=66; d.text((x,y-3),h,font=f(PS,38),fill=G); y+=50; para(t,f(BM,34),CR,590); x-=66; y+=26
y+=20; d.text((x,y),"Measured",font=f(PS,46),fill=CR); y+=70
for a,b in (("Attackers run to A or B","25 s"),("Defenders run to A or B","18 to 19 s"),("A to B, then back","23 s, 31 s"),("Longest view, usual spot","61 m"),("Longest view on the map","114 m"),("Pieces standing around","63, was 113")): d.text((x,y),a,font=f(BM,34),fill=(214,200,182)); d.text((x+650,y),b,font=f(BC,36),fill=CR,anchor="ra"); y+=50
print("end",y); o.save("plan_named.png",optimize=True)
W=1600; H=900; g=14; v=Image.new("RGB",(W*2+g,H*3+g*2),(24,21,26))
for i,(n,t) in enumerate((("stairs","From the attackers' stairs"),("a","A"),("b","B"),("middle","Middle: the Pillar and both lifts"),("col","Columns"),("air","All of it"))):
    p=Image.open(f"shots/{n}.png").convert("RGB").resize((W,H),Image.LANCZOS); a,b=(i%2)*(W+g),(i//2)*(H+g); v.paste(p,(a,b)); ImageDraw.Draw(v).text((a+34,b+H-34),t,font=f(PS,46),fill=CR,anchor="ls",stroke_width=6,stroke_fill=INK)
v.save("views.png",optimize=True)
