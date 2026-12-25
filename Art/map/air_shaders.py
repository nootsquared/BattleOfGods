# ------------------------------------------------------------------ water
WATER="""
struct V2 { float2 h2(float2 p){ F g; return float2(g.h(p), g.h(p+37.3)); } float3 plates(float2 p){ float2 i=floor(p), q=frac(p); float a=9, b=9, id=0; for(int y=-1;y<2;y++) for(int x=-1;x<2;x++){ float2 o=float2(x,y); float2 r=o+h2(i+o)*.86-q; float d=dot(r,r); if(d<a){ b=a; a=d; id=h2(i+o+5.5).x; } else b=min(b,d); } return float3(sqrt(a), sqrt(b)-sqrt(a), id); } }; V2 v2;
float phi=U1.x+57-WP.y/100, psi=1-U1.y, dist=U2.x, churn=1-U2.y, sun=VC.r; float t=Time; float a=phi-t*.85; float3 V=normalize(CP-WP); float graz=1-saturate(abs(V.z)); float cd=length(CP-WP); float farq=saturate(cd/6000);
float n1=f.b(float2(a*.42,psi*.85),3), n2=f.b(float2(a*1.15+n1*2.2,psi*2.7),3); float wob=(f.b(float2(phi*.9-t*.38,psi*.6+t*.05),2)-.375); float px=max(cd*.0011,.35)*.01; 
#define LN(d,w) smoothstep((w)+px,(w)-px*.3,abs(d))
float3 cS=float3(.115,.54,.47), cM=float3(.040,.335,.335), cD=float3(.014,.190,.225), cL=float3(.36,.86,.76), cF=float3(1.02,1.10,.98);
float tone=saturate(dist/1.5)*.62+(n1-.44)*1.25; float e=.012+px; float3 c=lerp(cS,cM,smoothstep(.20-e,.20+e,tone)); c=lerp(c,cD,smoothstep(.56-e,.56+e,tone));
// long drawn lines running with the water
float streak=LN(n2-.47,.011)*smoothstep(.40,.47,n1)*(1-farq*.7); float glint=smoothstep(.62,.63,n2)*smoothstep(.48,.55,n1)*pow(graz,2);
c=lerp(c,cL,saturate(streak*.62+glint*.5));
// light playing on the bed, seen through
float3 bed=CP+(WP-CP)*(SD/max(PD,1)); float h=WP.z-bed.z; float2 bp=bed.xy/100; float m1=f.b(bp*1.45+float2(t*.16,-t*.11),2), m2=f.b(bp*1.55+float2(-t*.13,t*.15)+9.7,2); float web=smoothstep(.050,.012,abs(m1-m2))*smoothstep(60,30,h)*(1-graz*.75)*(1-farq); c+=float3(.17,.27,.17)*web;
// foam: a torn edge on the bank, two thinner lines that echo it and break up
float d1=dist-.075-wob*.22-.025*sin(t*1.15+phi*.8); float foam=smoothstep(px,-px,d1); foam=max(foam,LN(dist-.36-wob*.55-.05*sin(t*.9+phi*.55),.018)*smoothstep(.34,.42,n1)*.92); foam=max(foam,LN(dist-.74-wob*1.0,.011)*smoothstep(.45,.53,n1)*.75);
float ch=f.b(float2(a*2.3+t*.5,psi*2.4-t*.35),3); foam=max(foam,step(.80-churn*.62,ch)*step(.02,churn));
float ring=smoothstep(6.0,4.6,h+wob*9)*smoothstep(-.5,.6,h); foam=max(foam,ring);                        // hugs whatever stands in it, legs too
float2 hv=(WP-Hero.xyz).xy; float hr=length(hv)+wob*14; float on=smoothstep(230,60,abs(Hero.z-WP.z))*smoothstep(260,60,hr); float rp=frac(hr/62-t*1.25); foam=max(foam,on*smoothstep(.10,.06,abs(rp-.5))*step(26,hr)*.85);
// four-pointed sparks where the sun catches
float2 sp=float2(phi-t*.35,psi)*1.7; float2 id=floor(sp); float r1=f.h(id+.7), r2=f.h(id+4.9); float2 q=(frac(sp)-.5-(float2(r1,r2)-.5)*.6); float tw=pow(saturate(sin(t*(1.1+r1*1.4)+r2*40)),14); float star=step(abs(q.x)*abs(q.y)*420+(abs(q.x)+abs(q.y))*5.5,tw)*step(.62,r2)*sun*(1-farq*.5);
c=lerp(c,cF,saturate(foam)); float al=lerp(.60,.86,smoothstep(.35,.95,graz)); al=lerp(al,.97,saturate(foam)); al=max(al,streak*.8);
// where the banks and the vault keep the sun off
float shd=smoothstep(.42-e,.42+e,sun+(n2-.44)*.10); c*=lerp(float3(.30,.36,.46),1,shd); c=lerp(c,float3(2.4,2.3,1.7),star); al=max(al,star);
// ---- Ice 0..1: grows out from the banks as pale drawn plates
if (Ice>.001) { float g=saturate(dist/3.4)*.72+f.n(WP.xy/70)*.26; float edge=Ice*1.06-g; float on2=smoothstep(0,.008,edge); float3 pl=v2.plates(WP.xy/115+(f.b(WP.xy/60,2)-.375)*.5); float3 pl2=v2.plates(WP.xy/38+7); float3 ic=pl.z<.33?float3(.50,.76,.80):(pl.z<.70?float3(.62,.86,.88):float3(.76,.95,.95)); ic=lerp(ic,ic*float3(.80,.90,.95),step(.62,f.b(WP.xy/float2(60,22)+pl.z*9,3)*1.25));
 ic=lerp(ic,float3(.95,1.08,1.10),smoothstep(.10+px*2,.07,abs(pl.y-.10))*.7); ic=lerp(ic,float3(.17,.42,.52),smoothstep(.035+px,.02,pl.y)); ic=lerp(ic,float3(.40,.68,.75),smoothstep(.03+px,.012,pl2.y)*step(.62,pl.z)*.8); float rim=smoothstep(.06,.045,edge); ic=lerp(ic,float3(1.05,1.15,1.12),rim); ic*=lerp(float3(.42,.50,.62),1,shd); c=lerp(c,ic,on2); al=lerp(al,.95,on2); }
// ---- Volt 0..1: lightning walks through it
if (Volt>.001) { float k=floor(t*13); float2 vq=WP.xy/125; float z1=f.b(vq+float2(f.h(float2(k,1)),f.h(float2(k,2)))*7+ (f.b(vq*3+k,2)-.375)*.35,3); float z2=f.b(vq*2.3+float2(f.h(float2(k,3)),f.h(float2(k,4)))*9,3); float l1=abs(z1-.44), l2=abs(z2-.44); float b1=smoothstep(.016+px,.007,l1), b0=smoothstep(.040,.030,l1), b2=smoothstep(.010+px,.004,l2)*step(l1,.10); float fl=(.55+.45*f.h(float2(k,9)))*Volt; c=lerp(c,float3(.03,.12,.62),b0*fl); c=lerp(c,float3(.75,1.45,2.6),max(b1,b2)*fl); c=lerp(c,float3(2.6,3.0,3.5),smoothstep(.007,.003,l1)*fl); c+=float3(.05,.12,.30)*fl*(1-b0); al=max(al,max(b0,b2)*fl); }
Al=al; return c*Gain;"""
fx("M_BWater",WATER,params=dict(Ice=0.,Volt=0.,Gain=1.))
FALL="""float u=UV.x, v=1-UV.y; float t=Time; float layer=step(6.5,v); v-=layer*7; float s=layer*13; float y=v/2.4; float n=f.b(float2(u*7+s,v*.75-t*2.1),3), n2=f.b(float2(u*19+s,v*1.5-t*3.0),2); float side=min(u,1-u)*2; float d=n*1.0+(n2-.375)*.5+side*.55-.42-layer*.12; Al=smoothstep(0,.03,d)*lerp(.88,.80,y);
float3 c=d<.06?float3(.62,.98,.90):(n2<.31?float3(.07,.40,.40):(n2<.44?float3(.17,.62,.57):float3(.42,.88,.80))); c=lerp(c,float3(1.05,1.12,1.02),step(.52,n2+smoothstep(.72,1.05,y)*.34)); c=lerp(c,float3(1.05,1.12,1.02),smoothstep(.06,.02,y)*.6); return c*Shade;"""
fx("M_BFall",FALL,"float v=(1-UV.y); v-=step(6.5,v)*7; return float3(0,1,.2)*sin(v*5-Time*7+UV.x*9)*2.2*saturate(v);",params=dict(Shade=.72))
# ------------------------------------------------------------------ mist: soft heaped banks in three tones, one card each
BILL="float S=length(AX-Obj); float3 vd=CP-C0; float2 r=normalize(float2(-vd.y,vd.x)); float2 q=float2(UV.x-.5,1-UV.y); return C0+float3(r*q.x*Wd*S,(q.y-.12)*Ht*S)-WP;"
PUFF="""float2 p=float2((UV.x-.5)*Asp,1-UV.y); float s=sd*31.7, t=Time*Spd+s; float dn=0, top=0; float hf=f.b(p*float2(1.5,2.2)+float2(s-t*.22,t*.06),3)-.44; float hs=f.b(p*4.6+float2(s-t*.35,s),2)-.375; float2 w=p+float2(hf*.30,hf*.24+hs*.10); float best=-9, ly=0;
for(int i=0;i<6;i++){ float a=(i+.5)/6; float h1=f.h(float2(i,floor(sd*97))), h2=f.h(float2(i+9,floor(sd*97))); float x=(a-.5)*Asp*.74+sin(t*.5+i*2.1)*.06; float arch=1-pow(abs(a-.5)*2,2); float R=.17+.17*h1+.15*arch; float2 c=float2(x,.13+R*.28+.13*h2*arch+.03*sin(t*.8+i)); float2 d=(w-c)/float2(R*1.45,R); float k=1-dot(d,d); if(k>best){ best=k; ly=d.y; } }
float ed=best+hs*.55; float a0=smoothstep(.0,.42,ed)*smoothstep(0,.10,p.y+.02)*smoothstep(.5,.40,abs(UV.x-.5)); float lit=ly*.62+hf*1.1+.12; float3 c=lerp(Lo,Md,smoothstep(-.18,.02,lit)); c=lerp(c,Hi,smoothstep(.34,.52,lit)); """
MV=dict(Hi=(1.02,.96,.80),Md=(.70,.78,.72),Lo=(.44,.56,.56)); MP=dict(Wd=520.,Ht=150.,Asp=2.9,Spd=.10,Amt=.42)
fx("M_BMist",PUFF.replace("sd","Rnd")+"float cd=length(WP-CP); Al=a0*Amt*smoothstep(260,900,cd)*(.70+.30*sin(t*1.7)); return c;","float3 C0=Obj+float3(sin(Time*.045+Rnd*40)*160,cos(Time*.037+Rnd*70)*110,0); "+BILL,fade=90,params=MP,vecs=MV)
mi("MI_BMistVein","M_BMist",dict(Amt=.34,Wd=420.,Ht=90.),dict(Hi=(.52,.72,.66),Md=(.30,.46,.45),Lo=(.17,.29,.32)))
# the giant breathing out: heaps born in the mouth roll south and thin out. Obj carries nothing but a seed place at the mouth
BR="float h1=f.h(float2(Rnd*977,1)), h2=f.h(float2(Rnd*977,2)), h3=f.h(float2(Rnd*977,3)); float cyc=frac(h3+Time*(.085+.03*h1)); float s=pow(cyc,.85)*27; "
fx("M_BBreath",PUFF.replace("sd","Rnd")+BR.replace("float s=","float sB=")+"""float env=smoothstep(sB/30-.02,sB/30+.30,max(Breath,Force)*1.12); float thick=lerp(1.0,.34,smoothstep(6.5,13,sB)); float cd=length(WP-CP); Al=a0*env*thick*smoothstep(0,.05,cyc)*smoothstep(1,.80,cyc)*smoothstep(90,300,cd); return c;""",
 BR+"""float grow=lerp(.55,1,smoothstep(0,3,s)); float env=smoothstep(s/30-.02,s/30+.30,max(Breath,Force)*1.12); float lat=(h2-.5)*(3.2+s*.46)*100; float2 p=Obj.xy+float2(-s*100, lat+sin(Time*.2+h1*30)*40); float lift=(s<8?h1*140:h1*60)+s*2.0; float S0=lerp(1.0,.72,smoothstep(7,15,s)); float3 C0=float3(p,Obj.z+lift*.55*S0);
float3 vd=CP-C0; float2 r=normalize(float2(-vd.y,vd.x)); float2 q=float2(UV.x-.5,1-UV.y); float k=grow*S0*(.55+.45*env)*step(.002,env); return C0+float3(r*q.x*Wd*k,(q.y-.10)*Ht*k*(1+.15*h2))-WP;""",fade=130,params=dict(MP,Wd=820.,Ht=360.,Asp=2.3,Spd=.24,Force=0.),vecs=dict(Hi=(1.06,1.0,.85),Md=(.80,.86,.80),Lo=(.55,.65,.64)))
# ------------------------------------------------------------------ things in the air
DOT="float3 v=normalize(CP-p); float3 r=normalize(cross(float3(0,0,1),v)), u=cross(v,r); float2 q=float2(UV.x-.5,.5-UV.y); "
WAN="float h1=f.h(float2(Rnd*977,1)), h2=f.h(float2(Rnd*977,2)), h3=f.h(float2(Rnd*977,3)); float t=Time*(.7+.6*h3); "
fx("M_BPollen","float d=length(UV-.5)*2; float cd=length(WP-CP); float h=f.h(float2(Rnd*977,2)); float tw=.55+.45*sin(Time*(.7+Rnd)+Rnd*90); Al=smoothstep(1,.55,d)*tw*Amt*smoothstep(60,220,cd)*smoothstep(4200,2400,cd); return lerp(Ca,Cb,step(.6,h));",
 WAN+"""float3 p=Obj+float3(sin(t*.23+h1*30)*170+sin(t*.61+h2*9)*50, cos(t*.19+h2*30)*170+sin(t*.53)*40, sin(t*.31+h3*30)*70); float3 a=p-Hero.xyz; float dh=length(a.xy); p+=float3(a.xy/max(dh,1),.5)*60*smoothstep(170,20,dh)*smoothstep(260,120,abs(a.z)); """+DOT+"float cd=length(p-CP); float s=(Sz*(.6+.8*h1))+cd*.0011; return p+(r*q.x+u*q.y)*s-WP;",params=dict(Sz=1.9,Amt=.85),vecs=dict(Ca=(1.25,.84,.30),Cb=(1.35,1.12,.62)))
mi("MI_BDust","M_BPollen",dict(Sz=1.0,Amt=.55),dict(Ca=(.95,.86,.66),Cb=(1.05,.98,.80)))
mi("MI_BSeed","M_BPollen",dict(Sz=3.2,Amt=.9),dict(Ca=(1.15,1.12,1.0),Cb=(1.2,1.1,.85)))
fx("M_BFirefly","float2 q=UV-.5; float d=length(q)*2; float b=smoothstep(.35,.9,sin(Time*(.9+Rnd)+Rnd*90)*.5+.5); float cd=length(WP-CP); float a=smoothstep(.26,.18,d)+smoothstep(1,.2,d)*.16; Al=a*b*smoothstep(40,160,cd)*smoothstep(5000,3500,cd); return lerp(float3(1.1,1.0,.16),float3(2.2,2.1,.75),step(d,.16));",
 WAN+"float3 p=Obj+float3(sin(t*.41+h1*30)*120+sin(t*1.1+h2*9)*30, cos(t*.37+h2*30)*120+sin(t*.93)*30, sin(t*.53+h3*30)*45+sin(t*1.7+h1*8)*12); float3 a=p-Hero.xyz; float dh=length(a.xy); p+=float3(a.xy/max(dh,1),.4)*110*smoothstep(260,60,dh); "+DOT+"return p+(r*q.x+u*q.y)*(13+4*h1)-WP;")
fx("M_BShaft","float x=abs(UV.x-.5)*2, y=1-UV.y; float n=f.n(float2(UV.x*3.1+Rnd*19,Time*.05+Rnd*7)); float a=smoothstep(1,.62,x+n*.22)*.55+smoothstep(.62,.42,x+n*.30)*.45; float cd=length(WP-CP); Al=a*smoothstep(0,.06,y)*smoothstep(1,.55,y)*Amt*(.72+.28*sin(Time*.21+Rnd*40))*smoothstep(150,700,cd); return Col;",
 "float S=length(AX-Obj); float3 L=normalize(SunDir); float3 v=normalize(CP-Obj); float3 s=normalize(cross(L,v)); return Obj+L*(1-UV.y)*Ht*S+s*(UV.x-.5)*Wd*S*(.7+.6*Rnd)-WP;",fade=160,params=dict(Wd=170.,Ht=900.,Amt=.13),vecs=dict(SunDir=(.5273,.4120,.7431),Col=(1.25,.98,.56)))
PETAL="""float h1=f.h(float2(Rnd*977,1)), h2=f.h(float2(Rnd*977,2)), h3=f.h(float2(Rnd*977,3)); float per=(Hf/62)/(.75+.5*h1)/.58; float k=Time/per+h2; float n=floor(k), c=frac(k); float dn=saturate(c/.58); float z=(1-dn)*Hf*(.75+.25*h3); float air=smoothstep(0,40,z); float sz=smoothstep(0,.04,c)*smoothstep(1,.90,c)*Size*(.75+.5*h1)*(length(AX-Obj));
float2 jit=(float2(f.h(float2(n,h1*31)),f.h(float2(n+.5,h2*31)))-.5)*240; float sw=Time*(1.0+h3*.7)+h1*20; float3 p=Obj+float3(jit,z+.8)+float3(-(1-dn)*z*.35*Wind,-(1-dn)*z*.16,0)+float3(sin(sw)*38+sin(sw*.43+h2*9)*55,cos(sw*.8)*38,sin(sw*2)*9)*air;
float3 w0=p-Hero.xyz; float dh=length(w0.xy); p+=float3(w0.xy/max(dh,1)*55,34)*smoothstep(150,30,dh)*smoothstep(200,90,abs(w0.z))*(1-air*.5);
float2 uv0=UV; float3 l=(WP-Obj)/max(length(AX-Obj),1e-4)*sz; float A=sin(sw)*1.1*air+.12, B=(sw*.9+h2*6)*air; float3 q=float3(l.x*cos(A)+l.z*sin(A),l.y,-l.x*sin(A)+l.z*cos(A)); l=float3(q.x,q.y*cos(B)-q.z*sin(B),q.y*sin(B)+q.z*cos(B)); float C=h1*6.28+n+sw*.3*air; l.xy=float2(l.x*cos(C)-l.y*sin(C),l.x*sin(C)+l.y*cos(C)); return p+l-WP;"""
fx("M_BPetal","Al=1; float h=f.h(float2(Rnd*977,5)); float v=UV.x; float3 c=h<.50?Ca:(h<.84?Cb:Cc); return lerp(c*float3(.80,.62,.66),c,smoothstep(.02,.35,v));",PETAL,mode="opaque",lit=True,params=dict(Hf=520.,Size=.046),vecs=dict(Ca=(.93,.88,.82),Cb=(.90,.80,.76),Cc=(.95,.93,.90)))
mi("MI_BLeaf","M_BPetal",dict(Hf=330.,Size=.075),dict(Ca=(.30,.36,.07),Cb=(.52,.40,.07),Cc=(.44,.15,.045)))
mi("MI_BLaurel","M_BPetal",dict(Hf=420.,Size=.085),dict(Ca=(.80,.50,.07),Cb=(.92,.68,.16),Cc=(.55,.30,.04)))
mi("MI_BRust","M_BPetal",dict(Hf=480.,Size=.080),dict(Ca=(.48,.12,.035),Cb=(.62,.20,.04),Cc=(.33,.07,.035)))
mi("MI_BFeather","M_BPetal",dict(Hf=520.,Size=.24),dict(Ca=(.93,.91,.87),Cb=(.88,.85,.80),Cc=(.62,.62,.64)))
mi("MI_BRuby","M_BPollen",dict(Sz=1.5,Amt=.9),dict(Ca=(1.5,.22,.14),Cb=(1.6,.50,.24)))
RISE="""float h1=f.h(float2(Rnd*977,1)), h2=f.h(float2(Rnd*977,2)), h3=f.h(float2(Rnd*977,3)); float k=Time*(.6+.8*h1)*Up/Hf+h2; float c=frac(k), n=floor(k); float2 j=float2(f.h(float2(n,h1*31)),f.h(float2(n,h3*31)))-.5; float t=Time; float3 p=Obj+float3(j*Spr+float2(sin(t*1.1+h1*20)+sin(t*2.3+h2*9)*.5,cos(t*.9+h3*20))*Wob*(.3+c),c*Hf); """
fx("M_BEmber",RISE.replace("float3 p=","float3 pu=").split("float3 pu=")[0]+"float d=length(UV-.5)*2; Al=smoothstep(1,.6,d)*smoothstep(0,.04,c)*smoothstep(1,.45,c)*Amt*(.6+.4*sin(Time*9*(.4+h1)*Fl+h2*40)); return lerp(Ca,Cb,smoothstep(.2,.9,c+h3*.3));",RISE+DOT+"float cd=length(p-CP); float s=(Sz*(.5+h3))*(1-.6*c)+cd*.0011; return p+(r*q.x+u*q.y)*s-WP;",params=dict(Up=150.,Hf=900.,Spr=120.,Wob=45.,Sz=5.,Amt=1.,Fl=1.),vecs=dict(Ca=(3.0,1.35,.30),Cb=(1.7,.30,.05)))
mi("MI_BSpore","M_BEmber",dict(Up=16.,Hf=260.,Spr=160.,Wob=22.,Sz=3.4,Amt=.9,Fl=.12),dict(Ca=(.55,1.15,1.6),Cb=(.30,.75,1.35)))
mi("MI_BAsh","M_BEmber",dict(Up=-14.,Hf=520.,Spr=260.,Wob=60.,Sz=3.0,Amt=.85,Fl=.15),dict(Ca=(.62,.44,.90),Cb=(.42,.30,.62)))
# drips from a cold roof: a thread of water, then a flat little crown where it lands
fx("M_BDrip","float h2=f.h(float2(Rnd*977,2)), h1=f.h(float2(Rnd*977,1)); float c=frac(Time*(.35+.3*h1)+h2); float2 q=UV-.5; if(c<.45){ Al=smoothstep(.5,.30,abs(q.x))*smoothstep(.5,.2,abs(q.y))*.85; } else { float g=(c-.45)/.22; float2 e=float2(q.x,q.y); float r=length(e)*2; Al=smoothstep(.10,.05,abs(r-g*.9))*smoothstep(1,.3,g)*.8; } return float3(.72,.95,1.0);",
 "float h2=f.h(float2(Rnd*977,2)), h1=f.h(float2(Rnd*977,1)); float c=frac(Time*(.35+.3*h1)+h2); float2 q=float2(UV.x-.5,.5-UV.y); float S=length(AX-Obj); if(c<.45){ float k=c/.45; float z=Hf*S*(1-k*k); float3 p=Obj+float3(0,0,z); float3 v=CP-p; float3 r=normalize(float3(-v.y,v.x,0)); return p+r*q.x*1.3+float3(0,0,q.y*(10+26*k))-WP; } float g=step(c,.67); return Obj+float3(q.x,q.y,0)*34*g+float3(0,0,1.5)-WP;",params=dict(Hf=460.))
# the wind drawn: thin white strokes that run along the cliff and curl once
fx("M_BWind","float x=1-UV.y; float h2=f.h(float2(Rnd*977,2)); float c=frac(Time*.21+h2); float hd=c*2.4; float w=smoothstep(hd-1.1,hd-.1,x)*step(x,hd); Al=smoothstep(1,.55,abs(UV.x-.5)*2/max(.12+w*.88,.01))*w*smoothstep(1,.7,x)*.65; return float3(1.05,1.08,1.05);",
 "float x=1-UV.y; float h1=f.h(float2(Rnd*977,1)); float S=length(AX-Obj); float3 ax=(AX-Obj)/S; float3 ay=float3(-ax.y,ax.x,0); float n=floor(Time*.21+f.h(float2(Rnd*977,2))); float jz=(f.h(float2(n,h1*9))-.3)*160; float an=x*7.5; float cu=smoothstep(.45,1,x); float3 p=Obj+ax*(x*620+sin(an)*55*cu)*S+float3(0,0,jz+sin(x*3.1+h1*6)*45+(1-cos(an))*42*cu)+ay*sin(x*4+h1*9)*30; float3 v=normalize(CP-p); return p+normalize(cross(ax,v))*(UV.x-.5)*7-WP;")
# ------------------------------------------------------------------ creatures. at(t) is the path; s how much it is flying; pose blends rest -> flight
HEADP="struct Pt { float3 o,ax,hero; float r1,r2,r3,tm,fl; "
CRE="""float S=length(AX-Obj); float3 ax=(AX-Obj)/S; ax.z=0; ax=normalize(ax); float3 ay=float3(-ax.y,ax.x,0); Pt k; k.o=Obj; k.ax=ax; k.hero=Hero.xyz; k.r1=f.h(float2(Rnd*977,1)); k.r2=f.h(float2(Rnd*977,2)); k.r3=f.h(float2(Rnd*977,3)); k.tm=Time; k.fl=0; float T=Time;
float s=k.sat(T); float3 p=k.at(T), p1=k.at(T+.08), p2=k.at(T+.45), p3=k.at(T+.53); float3 d=p1-p, d2=p3-p2; float sp=length(d); float3 hd=lerp(ax,d/max(sp,.01),smoothstep(0,.12,s)*smoothstep(.02,.5,sp)); float2 h=normalize(hd.xy+ax.xy*.0005); float pit=clamp(hd.z,-.7,.7); 
float3 w=WP-Obj; float3 l=float3(dot(w,ax),dot(w,ay),w.z)+float3(U1.x,U1.y-1,U2.x)*100*S*s; float wn=1-U2.y; float side=sign(l.y); """
END="""float3 H=float3(h*sqrt(1-pit*pit),pit), R=float3(-h.y,h.x,0), U=cross(H,R); float bk=clamp((h.x*d2.y-h.y*d2.x)/max(length(d2),.01)*Bk,-.9,.9)*s; float3 R2=R*cos(bk)+U*sin(bk), Uu=U*cos(bk)-R*sin(bk); return p+H*l.x+R2*l.y+Uu*l.z-WP;"""
FLAP="""float ph=T*Fq*(.85+.3*k.r1)+k.r2*30; float clm=saturate(.35+d.z*.09); float act=max(smoothstep(-.25,.25,sin(T*1.3+k.r3*20)),clm*step(.12,d.z)); act=max(act,1-smoothstep(.7,1,s)); float A=(sin(ph-wn*.9)*Am+.10)*lerp(.10,1,act)*s; float ex=max(wn-.02,0)*step(.021,wn); float r=abs(l.y); l.z+=sin(A)*r*step(.001,ex); l.y=side*lerp(r,r*cos(A),step(.001,ex)); l.z-=sin(ph)*S*Bob*act*s; """
BIRDP=HEADP+"""float fr(float x){ return frac(x); } float sat(float t){ float dd=distance(hero.xy,o.xy); float a=smoothstep(NEAR*(1.15+.5*r1),NEAR*(.75+.4*r1),dd); float c=frac(t/(PER*(.8+.6*r2))+r3); return max(a,smoothstep(0,.05,c)*smoothstep(AIRT,AIRT-.07,c)); }
 float3 at(float t){ float s=sat(t); s=s*s*(3-2*s); float dirn=r1>.5?1:-1; float R=RAD*(.7+.7*r2); float a=t*SPD/R*dirn+r3*6.283; float2 c0=o.xy+(r2-.5)*300; float3 q=float3(c0+float2(cos(a),sin(a)*(.7+.3*r1))*R,o.z+HGT*(.8+.5*r3)+sin(t*.4+r1*9)*110+sin(a*2)*90); return lerp(o,q,s)+float3(0,0,sin(s*3.1416)*60); } }; """
IDLE="float hop=floor(T*(.5+k.r1*.5)+k.r2*9); float ya=(f.h(float2(hop,k.r3*7))-.5)*1.5*(1-s)*IdA; float pk=step(.72,f.h(float2(hop,k.r1*7)))*saturate(sin(frac(T*(.5+k.r1*.5)+k.r2*9)*3.1416*3))*(1-s)*.45*IdA; { float cz=cos(pk), sz=sin(pk); l.xz=float2(l.x*cz+l.z*sz*.7,l.z*cz-l.x*sz); float2 e0=l.xy; l.xy=float2(e0.x*cos(ya)-e0.y*sin(ya),e0.x*sin(ya)+e0.y*cos(ya)); } "
def birdv(near,per,airt,rad,spd,hgt): 
    c=BIRDP
    for a,b in (("NEAR",near),("PER",per),("AIRT",airt),("RAD",rad),("SPD",spd),("HGT",hgt)): c=c.replace(a,str(float(b)))
    return c+CRE+IDLE+FLAP+END
fx("M_BBird","Al=1; return VC.rgb;",birdv(750,34,.36,700,620,420),mode="opaque",lit=True,params=dict(Fq=34.,Am=1.05,Bob=2.5,Bk=1.6,IdA=1.))
fx("M_BDove","Al=1; return VC.rgb;",birdv(950,46,.42,1700,820,1050),mode="opaque",lit=True,params=dict(Fq=19.,Am=.95,Bob=4.,Bk=1.4,IdA=1.))
fx("M_BHeronM","Al=1; return VC.rgb;",birdv(800,140,.20,2600,900,1900),mode="opaque",lit=True,params=dict(Fq=7.5,Am=.62,Bob=7.,Bk=1.0,IdA=.25))
fx("M_BCrow","Al=1; return VC.rgb;",birdv(900,38,.30,1100,700,520),mode="opaque",lit=True,params=dict(Fq=15.,Am=.9,Bob=5.,Bk=1.4,IdA=1.2))
fx("M_BGull","Al=1; return VC.rgb;",birdv(900,30,.62,1500,560,900),mode="opaque",lit=True,params=dict(Fq=9.,Am=.6,Bob=5.,Bk=1.6,IdA=.8))
fx("M_BEagle","Al=1; return VC.rgb;",birdv(10,50,1.2,1500,650,0),mode="opaque",lit=True,params=dict(Fq=5.,Am=.5,Bob=6.,Bk=1.5,IdA=0.))
mi("MI_BDove","M_BDove"); mi("MI_BHeron","M_BHeronM")
BFP=HEADP+"""float sat(float t){ return 1; } float3 at(float t){ float u=t*(.55+.35*r1)+r2*50; float3 q=o+float3(sin(u)*150+sin(u*2.7+r1*9)*55,cos(u*.83+r3*6)*150+sin(u*2.3)*55,70+38*sin(u*1.7+r3*8)+16*sin(t*5.5+r2*20)); float3 a=q-hero; float dh=length(a.xy); float fl=smoothstep(430,130,dh)*smoothstep(500,250,abs(a.z)); return q+float3(a.xy/max(dh,1)*210,190)*fl; } }; """
fx("M_BButterfly","Al=1; float h=f.h(float2(Rnd*977,5)); float3 c=h<.45?Ca:(h<.8?Cb:Cc); return VC.r<.1?VC.rgb:c*VC.rgb;",BFP+CRE+"pit*=.35; float ph=T*(19+6*k.r1)+k.r2*30; float A=(sin(ph)*.95+.38)*lerp(.25,1,smoothstep(-.7,-.2,sin(T*1.1+k.r3*20))); float r=abs(l.y)*step(.021,wn); l.z+=sin(A)*r; l.y=lerp(l.y,side*r*cos(A),step(.021,wn)); "+END,mode="opaque",lit=True,params=dict(Bk=.8),vecs=dict(Ca=(.90,.50,.05),Cb=(.93,.80,.42),Cc=(.72,.24,.04)))
mi("MI_BButterflyLee","M_BButterfly",{},dict(Ca=(.34,.22,.62),Cb=(.30,.42,.80),Cc=(.62,.54,.82)))
mi("MI_BMoth","M_BButterfly",{},dict(Ca=(.88,.90,.84),Cb=(.74,.80,.76),Cc=(.93,.92,.80)))
mi("MI_BMothTiny","M_BButterfly",{},dict(Ca=(.42,.60,.86),Cb=(.36,.52,.80),Cc=(.60,.74,.90)))
DFP=HEADP+"""float sat(float t){ return 1; } float3 hp(float k){ F g; return o+float3((g.h(float2(k,r1*77))-.5)*620,(g.h(float2(k,r2*77))-.5)*300,30+75*g.h(float2(k,r3*77))); } float3 at(float t){ float u=t*(.42+.3*r1)+r2*50; float n=floor(u); float3 q=lerp(hp(n),hp(n+1),smoothstep(.0,.34,frac(u)))+float3(sin(t*2.1+r1*9)*7,cos(t*1.7)*7,sin(t*3.1)*4); float3 a=q-hero; float dh=length(a.xy); float fl=smoothstep(380,120,dh); return q+float3(a.xy/max(dh,1)*170,130)*fl; } }; """
fx("M_BDragonfly","Al=1; float w=1-U2.y; return w>.021?lerp(float3(.62,.78,.76),VC.rgb,step(VC.r,.1)*.75):(Rnd<.5?float3(.02,.36,.34):float3(.62,.10,.05));",DFP+CRE+"pit*=.2; l.x=l.x<-1.2*S?-1.2*S+(l.x+1.2*S)*3.6:l.x; float A=sin(T*61+l.x*.6)*.34; float r=abs(l.y)*step(.021,wn); l.z+=sin(A)*r; "+END,mode="opaque",lit=True,params=dict(Bk=.3))
BEEP=HEADP+"""float sat(float t){ return 1; } float3 hp(float k){ F g; float z=g.h(float2(k,r3*77)); return o+float3((g.h(float2(k,r1*77))-.5)*260,(g.h(float2(k,r2*77))-.5)*260,(z-.35)*130); } float3 at(float t){ float u=t*(.8+.5*r1)+r2*50; float n=floor(u); return lerp(hp(n),hp(n+1),smoothstep(.0,.6,frac(u)))+float3(sin(t*7+r1*9)*7,cos(t*8.3+r2*9)*7,sin(t*9.7)*5); } }; """
fx("M_BBee","Al=1; return VC.rgb;",BEEP+CRE+"pit*=.2; float A=sin(T*83+k.r1*9)*.7; float r=abs(l.y)*step(.021,wn); l.z+=sin(A)*r; "+END,mode="opaque",lit=True,params=dict(Bk=.3))
KOP=HEADP+"""float sat(float t){ return 0; } float3 at(float t){ float u=(t*(.20+.10*r1)+r2*6.28)*(r3>.5?1:-1); float3 ay=float3(-ax.y,ax.x,0); float3 q=o+ax*(cos(u)*330+sin(u*2.3+r1*9)*40)+ay*(sin(u)*(75+60*r2)); float3 a=q-hero; float dh=length(a.xy); return q+ax*(dot(a,ax)>0?1:-1)*150*smoothstep(330,90,dh); } }; """
fx("M_BKoi","Al=1; float2 q=float2(UV.y*5+Rnd*31,Rnd*17+UV.x*3+VC.r); float n=f.b(q,2); float h=f.h(float2(Rnd*977,6)); float3 a=h<.45?float3(.90,.84,.74):(h<.7?float3(.10,.11,.13):float3(.85,.42,.06)); float3 b=h<.45?float3(.80,.13,.04):(h<.7?float3(.75,.20,.06):float3(.92,.66,.24)); return lerp(a,b,step(.40,n))*VC.rgb;",
 KOP+CRE.replace("smoothstep(0,.12,s)*","")+"pit=0; float dn=wn; l.y+=sin(dn*7.5-T*(5+3*k.r1)+k.r2*30)*S*100*(.012+.085*dn*dn); "+END,mode="opaque",lit=True,params=dict(Bk=0.))
# ------------------------------------------------------------------ light playing on the Vein's vault
fx("M_BVeinLight","""float3 w=CP+(WP-CP)*(SD/max(PD,1)); float z=w.z+880; float in_=step(1500,w.y)*step(w.y,5760)*step(-2170,w.x)*step(w.x,-1270); Al=1; if(in_<.5||z>170) return 0; float2 p=w.xy/100+float2(z,z*.6)/90; float t=Time; float m1=f.b(p*1.15+float2(t*.17,-t*.11),2), m2=f.b(p*1.25+float2(-t*.13,t*.16)+9.7,2); float web=smoothstep(.040,.018,abs(m1-m2)); float g=smoothstep(-178,-150,z)*smoothstep(15.5,20,w.y/100)*smoothstep(4200,1500,SD); return Col*web*g*Amt;""",mode="add",params=dict(Amt=.12),vecs=dict(Col=(.62,.80,.66)),twoside=False,nodepth=True)
# ------------------------------------------------------------------ the golden field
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
fx("M_Field",FPS.replace("float hs=Hs;","float hs=saturate(Hit.w);"),FVS,params=dict(Amt=1.))

fx("M_BTint","""float3 w=CP+(WP-CP)*(SD/max(PD,1)); float2 uv=float2(w.y,-w.x)/22400+.5; float4 k=Texture2DSampleLevel(TT,TTSampler,uv,0); float z=w.z+880; float in_=smoothstep(1250,700,z)*smoothstep(11000,10400,length(w.xy))*Amt; Al=1; return lerp(float3(1,1,1),k.rgb*1.6,in_);""",mode="mod",params=dict(Amt=1.),twoside=False,nodepth=True,tex=dict(TT="Textures/T_AirTint"))
