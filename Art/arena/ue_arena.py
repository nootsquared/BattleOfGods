"""floors, stones and pieces of the arenas"""
import unreal
s=open(r"C:\BattleOfGods\Art\under\ue_mats_u.py",encoding="utf8").read(); a=s.index("TK=unreal"); b=s.index("def T(n)"); s=s[:a]+s[b:]; s=s[:s.index("S=stoneu(); flooru()")]; exec(s)
if not EAL.does_directory_exist("/Game/Arena"): EAL.make_directory("/Game/Arena"); 
U="/Game/Arena"; D=U
def rep(t,a,b):
    assert t.count(a)==1,(t.count(a),a[:60]); return t.replace(a,b)
F=FLOORU; F=rep(F,KINDS,KINDS[:KINDS.index("float2 zc=")]+"\nfloat4 Mask=float4(1,0,0,0);\n")
F=rep(F,VEIN,VEIN[:0]+"""
float2 E=float2(WP.y,WP.x)/100; float gz=max(smoothstep(GoldR,GoldR*.25,length(E)),GoldAll)*GoldAmt; float gold=0, rimk=0; float wk=.5;
if(gz>.02){ float2 v=f.vein(VP,6.2); float n5=f.b(VP*.21+5,2); float on=smoothstep(.62-.42*gz,.70-.42*gz,n5+.22*v.y); float wd=(.018+.060*pow(f.b(VP*.9+31,2)*1.6,2.))*on*saturate(gz*1.4); wd=min(wd,.05); float px=length(WP-CP)*.0011/100; gold=smoothstep(wd+px,wd-px*.4,v.x)*step(.006,wd); rimk=smoothstep(wd+.055+px,wd+.02,v.x)*step(.006,wd); }
""")
F=rep(F,"int F=(int)round(zk.y); if(length(float2(WP.y,WP.x)/100-float2(-62,3))<19.05) F=0;","int F=(int)round(Pat);")
F=rep(F,"float st=Mask.g*2-1;","float st=Clean-smoothstep(96,121,length(p))*.55;")
F=rep(F,"float gA=length(p-float2(-62,3)), gB=length(p-float2(67,0)); float ka=0; float2 q=gA<gB?p-float2(-62,3):p-float2(67,0); float r=min(gA,gB), RR=gA<gB?19.05:13.35;","float ka=0; float2 q=p; float r=length(p), RR=F==1?400:RingR; float gA=0,gB=1;")
F=rep(F,"else { float2 s=float2(2.9,2.3);","else if(F==5){ float2 sg=floor(p/4.2), sl=p-(sg+.5)*4.2; float2 al=abs(sl); id=f.h(sg); ka=fmod(sg.x+sg.y+400,2)<.5?1:0; d=2.1-max(al.x,al.y); lc=sl; }\nelse { float2 s=float2(2.9,2.3);")
i=F.index("int Q=F==4?4:F;"); j=F.index("float3 c=lerp(PL[Q]"); F=F[:i]+"int A_=(int)round(SA),B_=(int)round(SB),C_=(int)round(SC); int Q=A_; if(F==3) Q=ka>.5?A_:(frac(id*5.3)>Odd?B_:C_); else if(F==5) Q=ka>.5?(id<Odd?C_:A_):(id>1-Odd?C_:B_); else if(r<RR) Q=ka>1.5?C_:ka>.5?B_:A_; else if(id<Odd) Q=frac(id*77.)>.5?B_:C_; "+F[j:]
F=rep(F,"-(F==4?.85:0)","")
if "smooth" and F.count("ka=k<1?2:ka"): pass
def floora():
    m=new("M_AFloor"); m.set_editor_property("tangent_space_normal",False); vn=ex(m,unreal.MaterialExpressionVertexNormalWS,-900,-600); I=dict(WP=ex(m,unreal.MaterialExpressionWorldPosition,-900,-700),VN=vn,CP=ex(m,unreal.MaterialExpressionCameraPositionWS,-900,-650),D=tx(m,"Diffuse",T("T_Marble_D")),NT=tx(m,"NormalTex",T("T_Marble_N"),100,True))
    for i,(n,d) in enumerate(dict(GoldAmt=.7,GoldR=40,GoldAll=0,Pat=0,Clean=.4,RingR=14,SA=0,SB=3,SC=1,Odd=.12).items()): I[n]=sc(m,n,d,200+i*60)
    for i,(n,d) in enumerate(dict(SandT=(.80,.80,.82,1),CavTint=(.52,.42,.46,1)).items()): I[n]=vc(m,n,d,800+i*80)
    gn,_=ground_node(m,vc(m,"Up",(0,0,1,0)),900); I["Gnd"]=(gn,"return"); I["GndN"]=(gn,"NormalWS"); ends(m,custom(m,F,I,extra=[("NormalWS",CT.CMOT_FLOAT3),("Em",CT.CMOT_FLOAT3)]),1.); return m
fl=floora(); BS=dict(Diffuse="T_Basalt_D",NormalTex="T_Basalt_N")
L=dict(Rotunda=dict(Pat=1,SA=0,SB=3,SC=1,Clean=.5,GoldR=45),Green=dict(Pat=1,SA=5,SB=0,SC=1,Clean=.5,GoldR=60),Hall=dict(Pat=3,SA=0,SB=3,SC=3,Clean=.6,GoldAmt=0,RingR=0),Gallery=dict(Pat=3,SA=0,SB=1,SC=3,Odd=.3,Clean=.6,RingR=12.5,GoldAmt=.4),
 Street=dict(Pat=0,SA=4,SB=0,SC=1,Odd=.22,Clean=.35,RingR=0,GoldAmt=0),Cages=dict(Pat=2,SA=2,SB=2,SC=4,Odd=0,Clean=.18,RingR=9.3,GoldAmt=0),Court=dict(Pat=0,SA=1,SB=0,SC=4,Odd=.16,Clean=.4,RingR=17.5,GoldR=30),Columns=dict(Pat=0,SA=4,SB=4,SC=0,Odd=.1,Clean=-.12,RingR=0,GoldAmt=0),
 Steps=dict(Pat=5,SA=5,SB=0,SC=1,Odd=.10,Clean=.5,RingR=11.3,GoldAmt=.3),Pillar=dict(Pat=0,SA=1,SB=1,SC=3,Odd=.2,Clean=.5,RingR=23.6,GoldR=110,GoldAmt=1),Gold=dict(Pat=5,SA=1,SB=3,SC=0,Odd=.03,Clean=.6,GoldAll=.75,GoldAmt=1,RingR=13.4),Terrace=dict(Pat=1,SA=4,SB=2,SC=0,Clean=.3,GoldAmt=0))
for n,d in L.items(): inst("MI_F_"+n,fl,d)
S=unreal.load_asset("/Game/Under/Materials/M_UStone"); C=dict(Marble=((.225,.187,.150),(.318,.272,.222),(.405,.355,.298)),Black=((.036,.031,.043),(.060,.052,.068),(.100,.087,.104)),Brick=((.150,.058,.036),(.220,.090,.053),(.295,.133,.078)),Red=((.070,.021,.028),(.110,.035,.041),(.170,.066,.066)),Trav=((.200,.143,.088),(.292,.218,.140),(.380,.297,.200)),Green=((.027,.046,.039),(.047,.078,.066),(.092,.136,.115)))
for n,c in C.items():
    v=dict(zip(("Lo","Mid","Hi"),[(*q,1) for q in c])); inst("MI_A_"+n,S,dict(GoldAmt=0,TopSand=.35,Dust=.25,EdgeAmt=.8),v); inst("MI_AW_"+n,S,dict(GoldAmt=0,TopSand=.2,Dust=.4,EdgeAmt=.55,Streak=.6),v)
Q=unreal.load_asset("/Game/Colosseum/Materials/MI_Banner"); print("AR banner",[str(x) for x in MEL.get_vector_parameter_names(Q)],[str(x) for x in MEL.get_scalar_parameter_names(Q)]); Q=unreal.load_asset("/Game/Colosseum/Materials/MI_Basalt"); print("AR basalt",[str(x) for x in MEL.get_vector_parameter_names(Q)],[str(x) for x in MEL.get_scalar_parameter_names(Q)])
q=open(r"C:\BattleOfGods\Art\under\ue_in_u.py",encoding="utf8").read(); q=q[:q.index("NO=(")].replace("U=\"/Game/Under\"","U=\"/Game/Arena\"").replace('n in("SM_U_Hull"','n.startswith("SM_A_") or n in("SM_U_Hull"'); exec(q); go(["SM_A_Rib","SM_A_RibB","SM_A_Gate","SM_A_Wall","SM_A_WallB","SM_A_Block"],True); print("AR done")
