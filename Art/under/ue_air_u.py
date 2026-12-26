"""water, sand, the closing wall and the totem: materials"""
import sys; sys.path[:0]=[r"C:\BattleOfGods\Art\map",r"C:\BattleOfGods\Art\scripts"]
s=open(r"C:\BattleOfGods\Art\map\ue_air_mats.py",encoding="utf8").read(); s=s[:s.index('if want("M_BTint")')]; s=s.replace('MPC=load("Materials/MPC_Barrow")','MPC=unreal.load_asset("/Game/Under/Materials/MPC_Under"); D="/Game/Under"').replace('"Breath","Wind","Chest","Hero","Hit","HitW"','"FieldR","FieldDrop","FieldAmt","Surge","Wind","Hero","Hit","HitW"'); exec(s); WHAT=["all"]
GOLD="float3 G0=float3(.115,.030,.004), G1=float3(.66,.27,.022), G2=float3(1.15,.62,.075), G3=float3(1.55,1.05,.30), G4=float3(2.6,2.15,1.25); "
# ---- the totem: gold drawn in flat tones, lit from inside, a slow light climbing it
fx("M_UTotem",GOLD+"""float3 N=normalize(VN), V=normalize(CP-WP); float3 L=normalize(float3(.55,.45,.70)); float t=Time; float fr=1-saturate(dot(N,V)); float2 q=float2(dot(WP.xy,float2(.7,.7)),WP.z)*.02; float n=f.b(q*2.3+float2(0,-t*.5)+Seed,3); float up=frac((WP.z-Obj.z)*.0022-t*.32+Seed); float band=smoothstep(.10,.0,abs(up-.5)-.02+(n-.44)*.25);
float b=dot(N,L)*.36+.60+N.z*.08+(n-.44)*.16; b*=lerp(.55,1,smoothstep(.15,.8,VC.r)); b+=band*.34+Hot*.35; float e=.02; float3 c=lerp(G0,G1,smoothstep(.17-e,.17+e,b)); c=lerp(c,G2,smoothstep(.40-e,.40+e,b)); c=lerp(c,G3,smoothstep(.70-e,.70+e,b)); c=lerp(c,G4,smoothstep(.97-e,.97+e,b)); c=lerp(c,G4,saturate(VC.g)*smoothstep(.45,.55,b)*.6); c=lerp(c,G3*1.15,smoothstep(.70,.76,fr)); Al=1; return c*Gain;""",None,mode="opaque",params=dict(Seed=0.,Hot=0.,Gain=1.))
# ---- the channel: turquoise in two flat tones, thin pale lines that slide with the current, foam along the stone
fx("M_UWater","""float2 p=float2(WP.y,WP.x)/100; float t=Time; float px=length(WP-CP)*.0011/100; float e=min(min(p.y+20.5,-12.5-p.y),9); if(abs(p.x)<9) e=min(e,abs(abs(p.x)-4.5)); float ed=length((p-float2(34,-19.4))*float2(1,1.25)); float n1=f.b(p*.45+float2(-t*.22,0),3), n2=f.b(p*1.5+float2(-t*.45,t*.05),2), n3=f.b(p*1.5*float2(1,1.2)+float2(-t*.30,-t*.09)+7.7,2);
float3 c=lerp(float3(.030,.215,.235),float3(.060,.385,.375),smoothstep(.43,.46,n1+(n2-.4)*.3)); c=lerp(c,float3(.12,.56,.50),smoothstep(.56,.585,n1+(n3-.4)*.35)); float li=abs(n2-n3); float w=.012+.020*smoothstep(.35,.6,n1); c=lerp(c,float3(.62,.90,.82),smoothstep(w+px*1.2,w*.4,li)*.75*saturate(1.6-px*40));
float fo=e+(n2-.44)*.8+.10*sin(t*1.1+p.x*.9); float rg=abs(frac(ed*.55-t*.75)-.5)*2; float splash=smoothstep(3.6,.8,ed)*smoothstep(.62,.72,rg+(n2-.44)*.9); c=lerp(c,float3(.86,.95,.90),saturate(smoothstep(.15,.10,fo)*.9+smoothstep(.030,.015,abs(fo-.36))*.6+splash+smoothstep(1.25,1.05,ed+(n3-.44)*2))); Al=1; return c;""",None,mode="opaque",lit=True)
fx("M_UFall","""float t=Time; float x=UV.x, y=UV.y; float s=y*1.9-t*1.25; float n=f.b(float2(x*9,s*1.6),3), n2=f.b(float2(x*26+3,s*2.6-t*.5),2); float3 c=lerp(float3(.10,.44,.44),float3(.30,.68,.64),smoothstep(.40,.44,n)); c=lerp(c,float3(.90,.98,.95),smoothstep(.50,.54,n2*.7+n*.4+y*.10)); float ed=min(x,1-x)*2; float br=ed+(n-.44)*.7-.10-y*.10; c=lerp(c,float3(.92,.98,.95),smoothstep(.20,.12,br)); Al=smoothstep(.0,.05,br)*.96; return c;""","float k=UV.y; return float3(sin(Time*3.1+UV.x*9+k*7)*4*k,sin(Time*2.3+k*9)*3*k,0);",lit=True)
# ---- sand running off the wall
fx("M_USandFall","""float t=Time; float id=floor(UV.x); float x=frac(UV.x), y=UV.y; float s=sqrt(y+.02)*3.4-t*1.55; float n=f.b(float2(x*7+id*3,s*1.2),3), n2=f.b(float2(x*31+id,s*2.3),2); float gust=.5+.5*sin(t*.31+id*2.1)*sin(t*.17+id); float ed=min(x,1-x)*2; float d=ed*.9+(n-.44)*1.5+(n2-.44)*.7-lerp(.50,.16,gust)-y*.12; float3 c=lerp(float3(.50,.285,.115),float3(.74,.47,.22),smoothstep(.40,.45,n2)); c=lerp(c,float3(.86,.62,.34),smoothstep(.30,.34,d)); Al=smoothstep(0,.05,d)*lerp(.95,.55,smoothstep(.75,1,y))*smoothstep(0,.03,y); return c;""","float k=UV.y; return float3(sin(Time*1.3+UV.x*3)*9*k*k,sin(Time*1.1+UV.x*5)*9*k*k,0);",lit=True)
# ---- the closing wall. It hangs from the top of the arena, pours down, then walks in. Drawn like the dash: silk ribbons that twist, fine pale edges, dark amber behind
VSF="""float a=UV.x*6.2831853, t=Time; float3 o=float3(cos(a),sin(a),0); float rr=FieldR*100; float top=lerp(2300,5800,saturate(FieldR/121)), bot=-1180; float z=lerp(top,bot,UV.y); float k=saturate((z+900)/2600); float bow=(sin(a*7+t*.6)*.5+sin(a*13-t*.9+z*.0011)*.35+sin(a*29+t*1.4+z*.002)*.18); float w=min(rr*.012,120)*bow*(.35+.65*k); return float3(o.xy*(rr+w),z)-WP;"""
PSF="""float R=length(WP.xy)/100, a=atan2(WP.y,WP.x)/6.2831853+.5, t=Time, h=(WP.z+880)/100, cd=length(WP-CP)/100, px=cd*.0011; float top=lerp(23,58,saturate(FieldR/121))+8.8; float hem=lerp(top,-3,smoothstep(0,1,FieldDrop)); float dep=(SD-PD)/100; float hn=max(0,h);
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
float tp=smoothstep(top,top-9,h+(nz-.44)*14); float self=smoothstep(.5,2.2,cd); Al=saturate(A*tp*lerp(.35,1,self))*FieldAmt; return c;"""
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
