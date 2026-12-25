"""four drawn ground layers: scans give the shapes, then the same brush, tone steps and ink lines as the stadium stone. height in alpha. Usage: ground_paint.py <Loose|Earth|Gravel|Clay>"""
import sys; A=sys.argv[1]; sys.argv=["x","tone"]
src=open(r"C:\BattleOfGods\Art\scripts\paint.py").read().rsplit("globals()[",1)[0]; exec(src)
def layer(n,s,r,stops,ink,inkc,kn,lw,hw):
    d=rd(s+"_d",1); h=norm(rd(s+"_h",1),.5,99.5); d=norm(d-blur(d,110),1,99); hh=norm(h-blur(h,110),1,99)
    x=(1-hw)*d+hw*hh; x=kuwahara(kuwahara(x,r),r); x=.8*steps(x,4,.22)+.2*x; x=cv2.medianBlur((x*255).astype(np.uint8),9).astype(np.float32)/255                       # flat brushed shapes, four tones
    x=blur(x,.9); c=ramp(x,stops); hb=kuwahara(kuwahara(hh,r),6)
    k=norm(blur(lines(blur(hb,1.5),lw),1.),70,99.6); k=np.clip(k*2.2-.75,0,1)                                        # ink drawn only where the shape really dips
    if n=="Clay": q=cv2.imread(O+"T_Cracks.png",0).astype(np.float32)/255; k=np.maximum(k*.5,np.clip(blur(q,.8)*2.1-.55,0,1))          # dried plates, outlined
    nc,lab,st,_=cv2.connectedComponentsWithStats((k>.25).astype(np.uint8)); keep=np.zeros(nc,np.float32); keep[1:]=np.clip((st[1:,4]-70)/160,0,1); k=blur(k*keep[lab],.8)   # no peppery dots, only strokes
    br=.55+.45*norm(blur(np.random.default_rng(3).random((N,N)).astype(np.float32),22)); k=k*np.clip(br*1.5-.35,0,1)  # line weight comes and goes like a hand
    c=mix(c,inkc,ink*k); li=norm(blur(np.maximum(hb-blur(hb,7),0),1),88,99.8); c=mix(c,stops[-1][1],.45*np.clip(li*1.6-.4,0,1))
    cv2.imwrite(O+f"T_G_{n}_D.png",(np.dstack([np.clip(c,0,1),hb])*255+.5).clip(0,255).astype(np.uint8))
    v=blur(rd(s+"_n"),5.5)[...,::-1]*2-1; v[...,:2]*=kn; v/=np.linalg.norm(v,axis=2,keepdims=True)+1e-6; save(f"T_G_{n}_N",v[...,::-1]*.5+.5); print(n,c.mean((0,1))[::-1])
L=dict(
Loose=("sand_01",9,[(0,(.62,.46,.30)),(.35,(.73,.565,.375)),(.7,(.79,.625,.42)),(1,(.86,.70,.49))],.35,(.40,.26,.17),.5,9,.5),
Earth=("dry_ground_rocks",8,[(0,(.33,.20,.13)),(.35,(.47,.31,.20)),(.7,(.575,.40,.265)),(1,(.70,.52,.36))],.80,(.17,.095,.075),.6,15,.55),
Gravel=("rocky_trail",7,[(0,(.36,.27,.21)),(.35,(.52,.41,.31)),(.7,(.65,.53,.41)),(1,(.80,.69,.55))],.85,(.18,.11,.09),.7,15,.6),
Clay=("dry_ground_01",8,[(0,(.42,.28,.19)),(.35,(.57,.41,.28)),(.7,(.67,.50,.345)),(1,(.77,.61,.44))],.9,(.17,.095,.075),.6,19,.5))
layer(A,*L[A])
