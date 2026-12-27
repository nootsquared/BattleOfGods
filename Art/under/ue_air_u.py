"""water, sand, the closing wall and the totem: materials"""
import sys; sys.path[:0]=[r"C:\BattleOfGods\Art\map",r"C:\BattleOfGods\Art\scripts"]
s=open(r"C:\BattleOfGods\Art\map\ue_air_mats.py",encoding="utf8").read(); s=s[:s.index('if want("M_BTint")')]; s=s.replace('MPC=load("Materials/MPC_Barrow")','MPC=unreal.load_asset("/Game/Under/Materials/MPC_Under"); D="/Game/Under"').replace('"Breath","Wind","Chest","Hero","Hit","HitW"','"FieldR","FieldDrop","FieldAmt","Surge","Wind","FieldC","Hero","Hit","HitW"'); q_='[("Al",CT.CMOT_FLOAT1)]'; assert s.count(q_)==1; s=s.replace(q_,'[("Al",CT.CMOT_FLOAT1),("Em",CT.CMOT_FLOAT3)]').replace('cus(ps,"ps"','cus("Em=0; "+ps,"ps"').replace('MEL.connect_material_property(c,"return",P.MP_BASE_COLOR)','MEL.connect_material_property(c,"return",P.MP_BASE_COLOR); MEL.connect_material_property(c,"Em",P.MP_EMISSIVE_COLOR)'); exec(s); _w=r"C:\BattleOfGods\Art\under\air_what.txt"; import os; WHAT=(open(_w).read().split() if os.path.exists(_w) else []) or ["all"]
GOLD="float3 G0=float3(.115,.030,.004), G1=float3(.66,.27,.022), G2=float3(1.15,.62,.075), G3=float3(1.55,1.05,.30), G4=float3(2.6,2.15,1.25); "
# ---- the totem: gold drawn in flat tones, lit from inside, a slow light climbing it
fx("M_UTotem",GOLD+"""float3 N=normalize(VN), V=normalize(CP-WP); float3 L=normalize(float3(.55,.45,.70)); float t=Time; float fr=1-saturate(dot(N,V)); float2 q=float2(dot(WP.xy,float2(.7,.7)),WP.z)*.02; float n=f.b(q*2.3+float2(0,-t*.5)+Seed,3); float up=frac((WP.z-Obj.z)*.0022-t*.32+Seed); float band=smoothstep(.10,.0,abs(up-.5)-.02+(n-.44)*.25);
float b=dot(N,L)*.36+.60+N.z*.08+(n-.44)*.16; b*=lerp(.55,1,smoothstep(.15,.8,VC.r)); b+=band*.34+Hot*.35; float e=.02; float3 c=lerp(G0,G1,smoothstep(.17-e,.17+e,b)); c=lerp(c,G2,smoothstep(.40-e,.40+e,b)); c=lerp(c,G3,smoothstep(.70-e,.70+e,b)); c=lerp(c,G4,smoothstep(.97-e,.97+e,b)); c=lerp(c,G4,saturate(VC.g)*smoothstep(.45,.55,b)*.6); c=lerp(c,G3*1.15,smoothstep(.70,.76,fr)); Al=1; return c*Gain;""",None,mode="opaque",params=dict(Seed=0.,Hot=0.,Gain=1.))
# ---- water. Everything below speaks in metres on the map: p.x east, p.y north
SPL="float2(34,-17.62)"
fx("M_UWater","""float2 p=float2(WP.y,WP.x)/100; float t=Time; float3 V=normalize(float3(CP.y-WP.y,CP.x-WP.x,CP.z-WP.z)); float far=length(WP-CP)/100; float px=far*.0011;
float2 q0=p-SPLASH; float ed=length(q0*float2(1,1.25)); float dir=q0.x<0?-1:1; float2 fl=float2(dir*t*.42,0);
// how deep: what the eye sees through it, and how far down the bed lies under this very spot
float k=SD/max(PD,1); float3 bed=CP+(WP-CP)*k; float vd=max(0,(WP.z-bed.z)/100), thick=max(0,(k-1)*far); float2 bp=float2(bed.y,bed.x)/100;
struct H { float o(float2 p,float2 fl,float t,float ed){ F g; return g.b(p*.55-fl*.55+float2(0,t*.05),2)*1.0+g.b(p*float2(1.6,2.3)-fl*1.7+float2(3,-t*.16),2)*.42+sin(ed*6.2-t*8.)*.10*exp(-ed*.30); } }; H hh;
float e0=.05; float h0=hh.o(p,fl,t,ed); float hx=hh.o(p+float2(e0,0),fl,t,length((q0+float2(e0,0))*float2(1,1.25))), hy=hh.o(p+float2(0,e0),fl,t,length((q0+float2(0,e0))*float2(1,1.25)));
float calm=lerp(.16,.42,exp(-ed*.22))/(1+far*.05); float3 N=normalize(float3(-(hx-h0)/e0*calm,-(hy-h0)/e0*calm,1)); float3 R=reflect(-V,N); R.z=abs(R.z);
float F=.03+.97*pow(1-saturate(dot(N,V)),5); float up=smoothstep(.10,.62,R.z); float3 env=lerp(float3(.030,.026,.030),float3(.20,.255,.30),up); env=lerp(env,float3(.42,.24,.09),smoothstep(.16,.10,abs(R.z-.20))*smoothstep(.50,.62,f.b(float2(atan2(R.y,R.x)*3.,1.),2))*.8);
float gl=smoothstep(.978,.992,dot(R,normalize(float3(.45,.55,.70))))*saturate(1.4-far*.02);
float ab=1-exp(-thick*.95-vd*.55); float3 c=lerp(float3(.105,.150,.125),float3(.012,.050,.056),saturate(vd*1.25));
// light the ripples gather on the bed
float c1=f.b(bp*2.7+float2(t*.17,t*.11),2), c2=f.b(bp*2.7*float2(1.1,.9)+float2(-t*.14,t*.09)+5.3,2); float cm=f.b(bp*.7+float2(-t*.06,t*.04),2); float ca=(smoothstep(.030,.0,abs(c1-c2))*.8+smoothstep(.13,.02,abs(c1-c2))*.35)*smoothstep(.36,.58,cm)*exp(-thick*.55)*smoothstep(.03,.25,vd)*saturate(1.5-far*.04);
// foam: a churning heap where the fall lands, rags of it that drift off and thin out, a lip along stone and shore
float n1=f.b(p*1.1-fl*1.0+float2(0,t*.07),3), n2=f.b(p*4.6-fl*4.2+float2(t*.25,-t*.21),3); float2 dq=normalize(q0+1e-3); float n3=f.b(float2(atan2(dq.y,dq.x)*2.2,ed*1.3-t*1.9),3);
float web=smoothstep(.10,.03,abs(n2-.44))*.55+smoothstep(.47,.60,n2)*.6; float boil=smoothstep(.0,.35,1.18-ed/2.35+(n3-.44)*1.7+(n2-.44)*.8); float rag=smoothstep(.60,.40,(ed-2)/13)*smoothstep(.47,.60,n1+.10*exp(-ed*.25))*web;
float e=min(p.y+20.5,-12.5-p.y); if(abs(p.x)<9) e=min(e,abs(abs(p.x)-4.5)); float sh=min(e*1.0,vd*2.4); float lip=smoothstep(.16,.03,sh+(n2-.44)*.35+.03*sin(t*1.3+p.x))*.85+smoothstep(.45,.12,sh)*web*.35;
float fo=saturate(max(boil*(.72+.28*smoothstep(.36,.52,n2)),max(rag*.8,lip))); c=lerp(c,float3(.70,.77,.76)*lerp(.74,1,smoothstep(.34,.56,n2)),fo);
Em=(env*F*1.5+float3(1.1,.95,.70)*gl*.55)*(1-fo)+float3(.13,.16,.12)*ca*(1-fo)+c*float3(.40,.42,.50); Al=saturate(max(max(ab*.97,F*.9),max(fo*.96,ca*.30))); return c;""".replace("SPLASH",SPL),
"""float2 p=float2(WP.y,WP.x)/100; float t=Time; float ed=length((p-SPLASH)*float2(1,1.25)); F f; return float3(0,0,(sin(ed*4.4-t*7.)*5.5*exp(-ed*.42)+(f.b(p*2.4+float2(t*.9,-t*.7),2)-.4)*26*exp(-ed*.75)+sin(p.x*.8+t*.9)*.7+sin(p.y*1.3-t*1.2)*.6));""".replace("SPLASH",SPL).replace("F f; ",""),lit=True)
# the fall. A knot of water keeps its place in time, not in space: it is drawn out longer and longer as it gathers speed
fx("M_UFall","""float t=Time; float x=UV.x*1.5, ta=UV.y, L=VC.g*2; float back=smoothstep(.45,.25,VC.r); float s=ta-t; float air=saturate(ta/1.25); float far=length(WP-CP)/100;
float cl=f.b(float2(x*1.1+L*5.3,s*2.3),3); float xx=x*lerp(1.12,.94,air)+(cl-.44)*.30; float st=f.b(float2(xx*4.2+L*9.1,s*2.9+cl*.6),3), fi=f.b(float2(xx*15+L*3.7,s*5.2),3), dr=f.b(float2(x*34+L*11,s*17),2);
float body=st*.55+fi*.30+cl*.25; float wh=smoothstep(.40,.60,body+air*.24-.05+(dr-.44)*.22*air); float gap=smoothstep(.37,.30,body+air*.03);
float3 c=lerp(float3(.075,.125,.125),float3(.30,.385,.385),smoothstep(.36,.47,body)); c=lerp(c,float3(.74,.81,.81),wh); c=lerp(c,float3(.030,.055,.060),gap*.75*(1-air*.5)); c*=lerp(1,.45,back);
float edge=1-abs(UV.x); float ex=smoothstep(.0,.10+.10*air,edge+(fi-.44)*.5*(.35+air)); float glint=smoothstep(.60,.68,fi*.6+st*.4)*smoothstep(.9,.2,air);

if(L<.5) Al=lerp(.72,.95,saturate(wh+air*.4+smoothstep(.36,.5,body)*.5))*lerp(1,smoothstep(.24,.36,body+edge*.4),air*.8); else { float th=.485+L*.022-air*.045; Al=smoothstep(th,th+.05,st*.45+fi*.38+dr*.17)*smoothstep(.02,.30,ta)*ex*lerp(.9,.62,L-1); c=lerp(c,float3(.80,.86,.86),.6); }
Em=(float3(.10,.125,.13)*wh*.35+float3(.42,.44,.42)*glint*.5)*(1-back)+c*float3(.44,.46,.54); Al*=smoothstep(-.88,-.80,ta)*smoothstep(-1.40,-1.24,(WP.z+880)/100); return c;""","""float ta=UV.y; float a=saturate(ta/1.25); float s=(ta-Time)*2.3; float x=UV.x*1.5; float n=f.b(float2(x*1.1,s),3)-.44, m=f.b(float2(x*3.2+4,s*1.7),2)-.42; return VN*(n*(10+46*a)+m*(3+20*a))+float3(m*8*a,n*16*a*sin(x*2+Time),0);""",lit=True)
# the breath of it: soft rags of mist that swell up from the foot and drift apart
BB="""float3 vf=normalize(CP-WP); float3 rt=normalize(cross(float3(0,0,1),vf)); float3 uu=cross(vf,rt); """
fx("M_UMist","""float ph=frac(Time*(.13+.07*VC.g)+VC.r); float2 q=UV-.5; float n=f.b(q*2.6+VC.b*19+float2(0,-Time*.16),4); float r=length(q)*2; float d=smoothstep(1,.15,r+(n-.44)*1.5); Em=float3(.33,.36,.41)*d; Al=d*d*sin(3.14159*pow(ph,.7))*lerp(.17,.30,frac(VC.r*7.31+VC.g*3.7+VC.b*11.9))*saturate((PD-60)/220); return float3(.66,.72,.73);""",
BB+"""float ph=frac(Time*(.13+.07*VC.g)+VC.r); float sz=lerp(70,235,sqrt(ph))*(.75+.6*VC.b); float a=VC.b*40+Time*.05*(VC.g-.5); float2 q=UV-.5; q=float2(q.x*cos(a)-q.y*sin(a),q.x*sin(a)+q.y*cos(a)); return rt*q.x*sz*1.25+uu*q.y*sz+float3((VC.g-.35)*150*ph,(frac(VC.r*7.31+VC.g*3.7+VC.b*11.9)-.5)*210*ph,20+(120+150*frac(VC.r*7.31+VC.g*3.7+VC.b*11.9))*ph);""",lit=True,fade=70)
fx("M_UDrops","""float2 q=(UV-.5)*2; float d=length(q); Em=float3(.36,.40,.44)+float3(.10,.12,.12)*smoothstep(.7,.1,d); Al=smoothstep(1,.55,d)*.85; return float3(.80,.87,.87);""",
BB+"""float T=.42+.45*VC.g; float ph=frac(Time/(T*1.02)*.62+VC.r); float w=ph*T/.62; float g=9.81; float v=g*T*.5/.62*(.75+.45*frac(VC.r*7.31+VC.g*3.7+VC.b*11.9)); float z=v*w-.5*g*w*w; float an=VC.b*6.2832; float ot=(.5+1.7*frac(VC.r*7.31+VC.g*3.7+VC.b*11.9))*w; float sp=v-g*w; float sz=lerp(2.2,5.0,VC.b*VC.g+.15)*smoothstep(0,.08,ph); return rt*(UV.x-.5)*sz+uu*(UV.y-.5)*sz*(1+abs(sp)*.45)+float3(sin(an)*ot,cos(an)*ot,z)*100;""",lit=True)
# small falls and basins: the same water, drawn on solid stone
fx("M_UJet","""float t=Time; float2 p=float2(WP.y,WP.x)/100; float fz=smoothstep(.5,.8,normalize(VN).z); float n=f.b(p*3.1+float2(t*.21,-t*.17),3), n2=f.b(p*9+float2(-t*.5,t*.4),2); float3 V=normalize(CP-WP); float F=pow(1-saturate(V.z),4); float3 a=lerp(float3(.018,.050,.052),float3(.050,.105,.100),smoothstep(.42,.50,n)); a=lerp(a,float3(.60,.68,.67),smoothstep(.56,.62,n2*.6+n*.4)*.7); float h=WP.z/100; float s=f.b(float2((p.x+p.y)*22,h*1.4+t*3.4),3); float3 b=lerp(float3(.16,.23,.23),float3(.72,.79,.79),smoothstep(.38,.52,s)); Em=fz*(float3(.12,.15,.17)*F+smoothstep(.050,.02,abs(n-n2))*.05)+(1-fz)*.05*smoothstep(.45,.6,s); Al=1; return lerp(b,a,fz);""",None,mode="opaque",lit=True)
# ---- what lies behind every barred way: one dark vaulted passage, worked out from the place on the opening. uv in metres, x across (+100: only a shallow niche), y up
fx("M_UDeep","""float2 q=UV; float niche=step(q.y,-.5); if(niche>.5) q.y=-1-q.y; float3 n=normalize(float3(VN.xy,0)); float3 D=normalize(WP-CP); float3 rt=float3(SIDE*n.y,-SIDE*n.x,0); float3 d=float3(dot(D,rt),D.z,max(.02,-dot(D,n)));
float hw=lerp(1.75,1.5,niche), ht=3.3, L=lerp(7.5,.9,niche); float3 o=float3(clamp(q.x,-hw+.02,hw-.02),max(q.y,.02),0); float best=L/d.z; float id=0; float tx=((d.x>0?hw:-hw)-o.x)/(abs(d.x)<1e-4?1e-4:d.x); if(tx<best){best=tx;id=1;} if(d.y<0){ float ty=-o.y/d.y; if(ty<best){best=ty;id=2;} }
float3 h=o+d*best; if(h.y>ht&&id==1){ id=3; } // the vault above
float2 u=id==2?h.xz:(id==1||id==3?float2(h.z,h.y):h.xy); float row=floor(u.y/.46); float2 b=float2(u.x/.95+frac(row*.5),u.y/.46); float2 fr=frac(b); float jt=min(min(fr.x,1-fr.x)*.95,min(fr.y,1-fr.y)*.46); float r=f.h(floor(b)+id*7); float nz=f.b(u*3.+id*5,3);
float3 c=lerp(float3(.060,.050,.050),float3(.115,.096,.086),smoothstep(.40,.46,r*.5+nz*.6)); c*=lerp(.35,1,smoothstep(.006,.016,jt)); if(id==2) c*=1.15; c*=lerp(1,.35,smoothstep(ht-1.1,ht+.4,h.y));
c*=exp(-h.z*lerp(.62,.9,niche))*lerp(.16,.22,niche); c*=smoothstep(-.1,.5,h.y)*.5+.5; Al=1; return c;""".replace("SIDE","1"),None,mode="opaque")
# ---- the closing wall. It hangs from the top of the arena, pours down, then walks in. Drawn like the dash: silk ribbons that twist, fine pale edges, dark amber behind
VSF="""float a=UV.x*6.2831853, t=Time; float3 o=float3(cos(a),sin(a),0); float rr=FieldR*100; float top=lerp(2300,5800,saturate(FieldR/121)), bot=-1180; float z=lerp(top,bot,UV.y); float k=saturate((z+900)/2600); float bow=(sin(a*7+t*.6)*.5+sin(a*13-t*.9+z*.0011)*.35+sin(a*29+t*1.4+z*.002)*.18); float w=min(rr*.012,120)*bow*(.35+.65*k); return float3(FieldC.xy+o.xy*(rr+w),z)-WP;"""
PSF="""float2 Wc=WP.xy-FieldC.xy; float R=length(Wc)/100, a=atan2(Wc.y,Wc.x)/6.2831853+.5, t=Time, h=(WP.z+880)/100, cd=length(WP-CP)/100, px=cd*.0011; float top=lerp(23,58,saturate(FieldR/121))+8.8; float hem=lerp(top,-3,smoothstep(0,1,FieldDrop)); float dep=(SD-PD)/100; float hn=max(0,h);
float3 Ink=float3(.17,.040,.004), Dk=float3(.46,.150,.012), Md=float3(1.05,.46,.045), Hi=float3(1.70,.98,.20), Co=float3(2.7,2.1,1.05);
float lv=max(0,log2(124/max(R,3))); float l0=floor(lv), lf=smoothstep(.45,1,frac(lv)); float3 c=Md; float A=0;
// two sheets of silk one behind the other; each is a row of folds lapped over the next, torn into tongues along the top
for(int g=0;g<2;g++){ float wg=g==0?1-lf:lf; if(wg<.02) continue; float sc=exp2(l0+g);
 for(int k=1;k>=0;k--){ float N=max(3,round((k==0?92:58)/sc)); float W=6.2831853*R/N; float dr=k==0?1:-1; float a6=a*6.2831853;
  float sway=sin(a6*3+t*.5*dr+hn*.09)*.55+sin(a6*7-t*.8+hn*.17+k)*.30+sin(hn*.33-t*1.5+a6*(11+k*4))*.13*saturate(hn*.2);
  float n=f.b(float2(a*floor(N*1.6),hn*.085-t*.42*dr+k*7),3), n2=f.b(float2(a*floor(N*5),hn*.24-t*1.15+k*3),3);
  float ph=a*N+sway+(n-.44)*1.5+dr*t*.05*(1+1.5*Surge); float id=floor(ph); id-=N*floor(id/N); float fr=frac(ph); float r1=f.h(float2(id,3.1+k*9)), r2=f.h(float2(id,8.3+k*5));
  float ht=(k==0?13:22)+(k==0?11:15)*r1+3.2*sin(t*(.7+r2)+r1*6.28); float bow=1-pow(abs(fr*2-1.1),2.2)*.62; float v=hn/(ht*max(bow,.12)); float tear=(n2-.44)*.75+(n-.44)*.5; float d=1-v+tear*saturate(.25+v*.9);
  float ew=px*1.6/ht; float in_=smoothstep(0,ew+.004,d); float el=smoothstep((.07+px*.7)/ht*2.2+.004,0,d);                              // the torn upper edge
  float lap=(1-fr)*W, lap2=fr*W; float ln=smoothstep(.07+.05*r2+px*.6,.02,lap), sh=smoothstep(.95,.0,lap2);                              // where one fold lies over the next
  float tone=fr*.86+(n2-.44)*.55+.20*saturate(1-hn/5)-.16*saturate(v)+(k==0?0:-.12); float3 q=tone<.24?Dk:(tone<.52?lerp(Dk,Md,.62):(tone<.80?Md:(tone<1.0?lerp(Md,Hi,.7):Hi))); float al=tone<.24?.34:(tone<.52?.46:(tone<.80?.62:.78)); q=lerp(q,Ink,sh*.55); al=lerp(al,.62,sh*.6);
  float th=abs(frac(ph*4+(n2-.44)*.8)-.5)*W/4; float fine=smoothstep(.035+px,.012,th)*step(.35,f.h(float2(floor(ph*4),k+2.)))*smoothstep(.12,.05,px); q=lerp(q,Hi,fine*.55); al=max(al,fine*.55);
  q=lerp(q,Co,max(ln*.9,el)); al=max(al,max(ln*.92,el*.95)); al*=lerp(1,.72,saturate(v*1.1))*(k==0?1:.72); al*=in_*wg; c=lerp(c,q,A<.001?1:saturate(al*1.25)); A=1-(1-A)*(1-al); } }
// above the tongues only a breath of it, and thin threads that climb back to the crown
{ float N=max(4,round(150/exp2(l0))); float q=a*N+sin(hn*.13+t*.5+a*18.85)*.35+sin(hn*.31-t*.8)*.10; float id=floor(q); float r1=f.h(float2(id,41.)); float x=abs(frac(q)-.5-(r1-.5)*.5)*6.2831853*R/N; float run=frac(hn*.022-t*(.16+.14*r1)+r1*7); float s=smoothstep(.09+px,.03,x)*smoothstep(.0,.08,run)*smoothstep(.62,.10,run)*step(.86,r1)*.6; c=lerp(c,Hi,s*(1-A)); A=max(A,s*.5); float veil=.075*smoothstep(top,0,hn)+.03; c=lerp(Md,c,saturate(A*6)); A=max(A,veil); }
// it bites into the ground: a pale line, sparks of it thrown up
float b0=f.b(float2(a*floor(900/exp2(l0)),t*1.4),2); float ft=.10+.16*b0+.10*Surge; float bite=smoothstep(ft+px*1.5,ft*.5,dep)*step(0,dep)*smoothstep(16,3,hn); c=lerp(c,Co,bite); A=max(A,bite*.9);
// the lower edge while it pours down
float nz=f.b(float2(a*150,h*.05+t*.4),3), he=h-hem-9*(nz-.44)-2.5*sin(a*150+t*2)*.4; float below=smoothstep(-px,px,he); float hl=smoothstep(.55+px,.15,abs(he-.3)); float body=saturate(exp(-max(he,0)*.09))*(1-smoothstep(.75,1,FieldDrop)); c=lerp(c,he<2.2?Hi:(he<6?Md:Dk),body*below*(1-A)); A=max(A*below,body*below*.7); c=lerp(c,Co,hl); A=max(A,hl);
// it answers a hero who comes close, and a blow that lands
float hd=length((WP-Hero.xyz)*float3(1,1,.8))/100; float nh=smoothstep(9,1.5,hd); float rg=abs(frac(hd*.30-t*.9)-.5)*2; float rl=nh*smoothstep(.86,.95,rg+(nz-.44)*.4); c=lerp(c,Co,rl*.85); A=max(A,rl*.8);
float hs=saturate(Hit.w); if(hs>.003){ float d=length(WP-Hit.xyz)/100; float r=(1-hs)*26; float a1=smoothstep(.9,.25,abs(d-r+(nz-.44)*4))*hs; c=lerp(c,Co,a1); A=max(A,a1); }
float tp=smoothstep(top,top-9,h+(nz-.44)*14); float oc=saturate((length(CP.xy-FieldC.xy)/100-FieldR+.5)/.7); float self=lerp(smoothstep(.5,2.2,cd),smoothstep(5,12,cd),oc); Al=saturate(A*tp*lerp(lerp(.35,.03,oc),1,self))*FieldAmt; return c;"""
fx("M_UField",PSF,VSF,params={})

# ---- the crown the wall comes out of, as it always hung over the arena
FVS="""float v=1-UV.y; float a=atan2(WP.x,WP.y); float t=Time; float3 o=float3(sin(a),cos(a),0); float w=sin(a*23+t*.55)*.55+sin(a*41-t*.83+1.3)*.30+sin(a*9+t*.21)*.6; float up=sin(a*31-t*.7)*.5+sin(a*17+t*.43+2)*.6+sin(a*67+t*1.1)*.22; float k=v*v; return o*w*95*k+float3(0,0,up*150*k);"""
FPS="""float v=1-UV.y; float L=781.4; float x=frac(atan2(WP.x,WP.y)/6.28318+1)*L; float t=Time; float cd=length(WP-CP); float px=cd*.0010/100; float y=v*14;
struct W2 { float sn(float2 p, float per){ F g; float w=smoothstep(per-6,per,p.x); return lerp(g.b(p,2),g.b(p-float2(per,0),2),w); }
 float hem(float x, float t, float k){ float a=x/781.4*6.28318; return 9.6-k*2.3+1.5*sin(a*(13+k*4)+t*.21*(1-2*k)+1.4*sin(a*4-t*.08+k*2))+.75*sin(a*(31-k*7)-t*.34+k*4)+.28*sin(a*83+t*.6+k); } }; W2 g;
float ls=smoothstep(.20,-.25,dot(normalize(WP.xy),float2(.788,.616)));                 // the sunlit half of the stands is pale: draw darker there
float n1=g.sn(float2(x*.052,y*.05-t*.03),L*.052);
// brightness travelling round, slow and slanted like a breeze in cloth
float run=0; for(int i=0;i<3;i++){ float dr=(i==1?-1:1); float c=frac(t*(.013+.004*i)*dr+i*.37)*L; float d=x-c+(y-6)*1.6*dr; d=abs(d-L*round(d/L)); run=max(run,smoothstep(26,2,d)); }
float al=0, core=0, rim=0;
for(int k=0;k<2;k++){ float h=g.hem(x,t,k); float e=.9; float sl=(g.hem(x+e,t,k)-g.hem(x-e,t,k))/(2*e); float nd=(y-h)/sqrt(1+sl*sl); // true distance to the hem line, so its weight stays even
 float in_=smoothstep(px,-px,nd); al+=in_*(k==0?.060:.050)*(1+.9*step(h-y,2.2+3*n1)); al+=in_*.05*step(y,1.4+2.4*n1);
 float w=(1+.5*ls)*(.09+.14*pow(.5+.5*sin(x*.33+t*.27+k*2),2))*(k==0?1:.75); core=max(core,smoothstep(w+px,w-px*.3,abs(nd))*(k==0?1.:.7)); rim=max(rim,smoothstep(w+.16+px,w+.10,abs(nd))*(k==0?1.:.7));
 // folds: they hang from the hem, broad there and drawn out to nothing below
 float q=(x+ (n1-.375)*5*(1-y/14) + sin(y*.45+x*.12+t*.25+k)*.45)/(k==0?3.1:4.3)+k*.5; float id=floor(q), fr=frac(q)-.5; float h1=f.h(float2(id,3.1+k)), h2=f.h(float2(id,7.7+k)); float len=3+7*h1; float s=(h-y)/len; float fw=(.045+.055*h2)*saturate(1-s)*(k==0?3.1:4.3); float dl=abs(fr-(h2-.5)*.5)*(k==0?3.1:4.3); float on=step(0,h-y)*step(.18,h1);
 core=max(core,smoothstep(fw*.5+px*.8,fw*.5-px*.4,dl)*saturate(fw/px*1.2)*on*(k==0?.62:.42)); rim=max(rim,smoothstep(fw+px,fw*.6,dl)*saturate(fw/px)*on*(k==0?.60:.40)); }
// where it stands on the stone
float b0=.16; core=max(core,smoothstep(b0+px,b0-px*.3,abs(y-.25))*.9); rim=max(rim,smoothstep(.42+px,.34,abs(y-.25))*.8); al+=.10*smoothstep(1.6,0,y);
// above the hem it comes apart: slim flakes of light that rise and go out
float2 c2=float2(x*.55,y*.42-t*.16); float2 ci=floor(c2); float r1=f.h(ci+.3), r2=f.h(ci+5.1); float2 cq=(frac(c2)-.5-(float2(r1,r2)-.5)*.5)/float2(.55,.42); float up=y-g.hem(x,t,0); float sz=.34*smoothstep(4.2,.2,up)*step(-.2,up)*(.5+.5*sin(t*1.3+r1*30)); core=max(core,step(abs(cq.x)*2.6+abs(cq.y)*.9,sz)*step(.45,r2));
float gain=.62+.75*run; al=al*(1.15+.9*run)*(1+1.1*ls); float3 deep=lerp(float3(.92,.44,.07),float3(.34,.105,.010),ls), pale=lerp(float3(1.45,1.0,.42),float3(.98,.42,.040),ls); if(core<.02&&rim<.02) deep=lerp(deep,float3(.80,.36,.045),ls); float3 c=lerp(deep*1.12,deep,saturate(rim)); c=lerp(c,pale,saturate(core*1.3)); al=max(al,rim*(.55+.30*ls)*gain); al=max(al,core*.95*gain);
// a spell struck it: a ring of light runs out through the silk
float hs=saturate(Hit.w); if(hs>.003){ float d=length(WP-Hit.xyz)/100; float r=(1-hs)*32; float w=(n1-.375)*4; float a1=smoothstep(.75,.35,abs(d-r+w)), a2=smoothstep(.40,.12,abs(d-r*.70+w*1.3)), a3=smoothstep(r,r*.3,d); float k=pow(hs,.5); al=max(al,(a1*.95+a2*.7)*k); al+=a3*.16*k; c=lerp(c,float3(2.4,1.8,.90),saturate(a1+a2)*k); }
Al=saturate(al)*Amt; return c;"""
fx("M_UCrown",FPS.replace("float hs=Hs;","float hs=saturate(Hit.w);"),FVS,params=dict(Amt=1.))
