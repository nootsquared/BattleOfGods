"""marble, dark stone, bronze and the floor of the new map. args: none"""
import sys,re; sys.argv=["x"]; sys.path[:0]=[r"C:\BattleOfGods\Art\scripts"]
gsrc=open(r"C:\BattleOfGods\Art\scripts\ue_ground.py",encoding="utf8").read(); lk=open(r"C:\BattleOfGods\Art\scripts\ue_look.py",encoding="utf8").read(); exec(lk[:lk.index("def ink():")]); W=[]; exec(gsrc[gsrc.index("DBG ="):gsrc.index("SLAB = NOISE")])
U="/Game/Under/Materials"; D0=D; D=U
def fin(m): m.set_editor_property("used_with_nanite",True); m.set_editor_property("used_with_instanced_static_meshes",True); MEL.recompile_material(m); EAL.save_loaded_asset(m); print("mat",m.get_name())
TK=unreal.AssetImportTask(); TK.filename=r"C:\BattleOfGods\Art\under\tex\T_UnderZone.png"; TK.destination_path="/Game/Under/Textures"; TK.automated=True; TK.replace_existing=True; TK.save=False; AT.import_asset_tasks([TK]); zt_=unreal.load_asset("/Game/Under/Textures/T_UnderZone"); [zt_.set_editor_property(a,b) for a,b in (("srgb",False),("compression_settings",unreal.TextureCompressionSettings.TC_VECTOR_DISPLACEMENTMAP),("mip_gen_settings",unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS),("filter",unreal.TextureFilter.TF_NEAREST),("address_x",unreal.TextureAddress.TA_CLAMP),("address_y",unreal.TextureAddress.TA_CLAMP))]; EAL.save_loaded_asset(zt_)
def T(n): return unreal.load_asset("/Game/Colosseum/Textures/"+n)
# ---- the live numbers every shader of the map reads
pc=f"{U}/MPC_Under"; mpc=unreal.load_asset(pc) if EAL.does_asset_exist(pc) else AT.create_asset("MPC_Under",U,unreal.MaterialParameterCollection,unreal.MaterialParameterCollectionFactoryNew())
have={str(q.get_editor_property("parameter_name")) for q in mpc.get_editor_property("scalar_parameters")}; sp=list(mpc.get_editor_property("scalar_parameters")); vp=list(mpc.get_editor_property("vector_parameters")); hv={str(q.get_editor_property("parameter_name")) for q in vp}
for n,v in dict(WakeA=1.,WakeB=1.,FieldR=121.,FieldDrop=0.,FieldAmt=1.,Wind=1.,Surge=0.).items():
    if n not in have: q=unreal.CollectionScalarParameter(); q.set_editor_property("parameter_name",n); q.set_editor_property("default_value",v); sp.append(q)
for n in ("Hero","Hit","FieldC"):
    if n not in hv: q=unreal.CollectionVectorParameter(); q.set_editor_property("parameter_name",n); q.set_editor_property("default_value",unreal.LinearColor(0,0,0,0)); vp.append(q)
mpc.set_editor_property("scalar_parameters",sp); mpc.set_editor_property("vector_parameters",vp); EAL.save_loaded_asset(mpc)
def live(m,n,y=0): return ex(m,unreal.MaterialExpressionCollectionParameter,-900,y,collection=mpc,parameter_name=n)
N2=NOISE.replace("}; F f;",""" float h3(int3 k){ uint n=uint(k.x)*1597334677u ^ uint(k.y)*3812015801u ^ uint(k.z)*2798796415u; n=(n^(n>>15))*2246822519u; n=(n^(n>>13))*3266489917u; n^=n>>16; return float(n>>8)/16777215.0; }
 float v3(float3 p){ float3 g=floor(p),t=p-g; int3 k=int3(g); t=t*t*(3-2*t); return lerp(lerp(lerp(h3(k),h3(k+int3(1,0,0)),t.x),lerp(h3(k+int3(0,1,0)),h3(k+int3(1,1,0)),t.x),t.y),lerp(lerp(h3(k+int3(0,0,1)),h3(k+int3(1,0,1)),t.x),lerp(h3(k+int3(0,1,1)),h3(k+int3(1,1,1)),t.x),t.y),t.z); }
 float b3(float3 p,int o){ float a=.5,s=0; for(int k=0;k<o;k++){ s+=a*v3(p); p=float3(p.x*.8+p.y*.6,p.y*.8-p.x*.6,p.z).yzx*2.03+17.1; a*=.5; } return s; }
 float2 r2(float2 p,float a,float b){ return float2(p.x*a-p.y*b,p.x*b+p.y*a); }
 float2 h2(float2 p){ return float2(h(p+.13),h(p+37.3)); }
 // long breaks in the stone, with gold run into them. x: how far from the line in metres, y: how wide it is there
 float2 vein(float2 p,float s){ float2 w=float2(b(p*.33+3,3),b(p*.33+17,3))-.45; float2 q=(p+w*5.5+(float2(b(p*1.7,2),b(p*1.7+9,2))-.4)*.55)/s; float2 g=floor(q),fr=frac(q); float2 mr=0,mg=0; float md=9; for(int j=-1;j<=1;j++) for(int i=-1;i<=1;i++){ float2 o=float2(i,j); float2 r=o+h2(g+o)*.9-fr; float d=dot(r,r); if(d<md){ md=d; mr=r; mg=o; } }
  float e=9; float id=0; for(int j2=-2;j2<=2;j2++) for(int i2=-2;i2<=2;i2++){ float2 o=mg+float2(i2,j2); float2 r=o+h2(g+o)*.9-fr; float2 dd=r-mr; if(dot(dd,dd)>.0001){ float k=dot(.5*(mr+r),normalize(dd)); if(k<e){ e=k; id=h(g+o)+h(g+mg); } } } return float2(e*s, frac(id*7.31)); }
}; F f;""")
VEIN="""
float2 E=float2(WP.y,WP.x)/100; float dA=length(E-float2(-62,3)), dB=length(E-float2(67,0)), dM=length(E); float nearA=smoothstep(27,7,dA), nearB=smoothstep(27,7,dB), nearM=smoothstep(22,6,dM)*.8; float gz=max(max(nearA,nearB),nearM)*GoldAmt; float gold=0, rimk=0; float wk=nearA>nearB?WakeA:WakeB; if(nearM>max(nearA,nearB)) wk=.25;
if(gz>.02){ float2 v=f.vein(VP,6.2); float n5=f.b(VP*.21+5,2); float on=smoothstep(.62-.42*gz,.70-.42*gz,n5+.22*v.y); float wd=(.018+.060*pow(f.b(VP*.9+31,2)*1.6,2.))*on*saturate(gz*1.4); wd=min(wd,.040); float px=length(WP-CP)*.0011/100; gold=smoothstep(wd+px,wd-px*.4,v.x)*step(.006,wd); rimk=smoothstep(wd+.055+px,wd+.02,v.x)*step(.006,wd); }
"""
KINDS="""
// the six stones it is all built of: old marble, the arena's black stone, brick, porphyry, travertine, green marble
static const float3 PL[6]={float3(.225,.187,.150),float3(.036,.031,.043),float3(.150,.058,.036),float3(.058,.018,.024),float3(.200,.143,.088),float3(.027,.043,.038)};
static const float3 PM[6]={float3(.318,.272,.222),float3(.060,.052,.068),float3(.220,.090,.053),float3(.092,.030,.036),float3(.292,.218,.140),float3(.047,.073,.063)};
static const float3 PH[6]={float3(.405,.355,.298),float3(.100,.087,.104),float3(.295,.133,.078),float3(.150,.060,.060),float3(.380,.297,.200),float3(.092,.130,.112)};
static const int KEY[7]={255,128,190,162,186,130,254};
float2 zc=(float2(WP.y,WP.x)/100+float2(VN.y,VN.x)*1.3+122)/244; float2 zk=ZT.SampleLevel(ZTSampler,zc,0).rg*12.75;
"""
STONEU=N2+KINDS+"""
float3 N=normalize(VN); float3 w=pow(abs(N),6); w/=(w.x+w.y+w.z); float side=1-saturate(abs(N.z)*1.5); float dist=length(WP-CP)/100; float var=Mask.b, vq=Mask.b, foot=9;
int K=(int)round(zk.x); float pier=Course>.5?step(.5,Mask.a):0; float key=0, trimln=0; int K0=K;
if(Zoned<.5) K=0; else if(Course<.5){ K=Trim>.5?((K==0||K==4)?1:0):(K==2?4:K); }
float2 wu=float2(UV.x,(WP.z+880)/100); float seam=9, tone=.5; float2 VP=side>.5?wu+float2(0,floor(WP.x/4000)*0):float2(WP.y,WP.x)/100;
if(Course>.5){ foot=Mask.b*4; // how a wall is put together: black foot with a marble line, the room's own stone between piers, a carved band under the coping
 float ft=Mask.b*4; int tr=(K==0||K==4)?1:0; if(side>.5){ if(ft<1.30) K=1; else if(ft<1.46) K=0; else if(wu.y>7.86) K=0; else if(wu.y>6.60){ K=(K0==0||K0==4)?1:0; if(wu.y>7.08&&wu.y<7.78){ float2 kq=float2(frac(wu.x/.8)*8,(wu.y-7.08)/.1); key=(KEY[clamp((int)kq.y,0,6)]>>(7-(int)kq.x))&1; } } else if(pier>.5) K=tr; } else K=0;
 float br=(K==2)?1:0; float ch=br>.5?.235:.94; float bw=br>.5?.62:2.15; float row=floor(wu.y/ch); float u=wu.x/bw+frac(row*.5)+f.h(float2(row,7))*.35; float ci=floor(u); float jl=(f.h(float2(ci,row))-.5)*.34, jr=(f.h(float2(ci+1,row))-.5)*.34; float fx=frac(u); if(fx<jl){ ci-=1; } else if(fx>1+jr){ ci+=1; } var=vq=f.h(float2(ci+.5,row+.5)); float a=abs(u-(ci+(f.h(float2(ci,row))-.5)*.34))*bw, b_=abs(u-(ci+1+(f.h(float2(ci+1,row))-.5)*.34))*bw; float vy=wu.y-row*ch; seam=min(min(a,b_),min(vy,ch-vy)); if(br>.5) var=lerp(.5,var,saturate(1.6-dist/28)); if(wu.y>6.98||side<.5||foot<1.02) seam=wu.y>8.6||side<.5?9:min(a,b_); }
float3 QP=WP-OP*Rides; float3 p=QP/Scale+vq*float3(17.31,9.17,5.73);
#define TRI(T,q) (Texture2DSample(T,T##Sampler,(q).yz)*w.x+Texture2DSample(T,T##Sampler,(q).xz)*w.y+Texture2DSample(T,T##Sampler,(q).xy)*w.z)
float3 c=TRI(D,p).rgb; float lum=dot(c,.333)/BigMid; float big=dot(TRI(D,QP/(Scale*4.7)).rgb,.333)/BigMid; float n1=.44+(f.b3(QP/125,4)-.44)*1.25, n2=.44+(f.b3(QP/34+5,3)-.44)*1.25;
// two quiet tones of marble with drawn edges, a third in the older stones
float t=lum*.55+big*.45+(var-.5)*.22; float e=.02+dist*.0006; float3 cl=Zoned>.5?PL[K]:Lo.rgb, cm=Zoned>.5?PM[K]:Mid.rgb, chh=Zoned>.5?PH[K]:Hi.rgb; c=lerp(cl,cm,smoothstep(.86-e,.86+e,t)); c=lerp(c,chh,smoothstep(1.03-e,1.03+e,t)); c*=lerp(.88,1.07,var); c*=lerp(1,lum,.18); c=lerp(c,c*float3(1.03,.96,.86),smoothstep(.5,.54,frac(vq*7.7))*.6);
// rain has run down it
float2 su=float2(Course>.5?UV.x*1.05:dot(QP.xy,float2(-N.y,N.x))/95,QP.z/900); float st=f.b(su*float2(1,1)+vq*3,4); c*=lerp(1,.86,smoothstep(.50,.53,st)*side*Streak*smoothstep(9.2,6.5,Course>.5?wu.y:5));
// seams, and arrises rubbed pale
float px=dist*.0011; float sj=seam+(n2-.44)*.035; float ln=smoothstep(.017+px,.008,sj); c=lerp(c,c*float3(.40,.31,.30),ln*.85*saturate(1.4-dist/((Zoned>.5&&K==2&&Course>.5)?26:90))); c=lerp(c,c*1.10+.015,smoothstep(.075,.05,sj)*(1-ln)*smoothstep(.40,.46,n2)); c=lerp(c,c*1.16+.02,saturate(Mask.g)*EdgeAmt*smoothstep(.30,.42,n2));
// sand has dried on the foot of it
float up=saturate(N.z*1.6-.5); float sd=smoothstep(.0,.05,(1.05-foot)*.62-.12+(n1-.44)*.9+(n2-.44)*.35)*Dust; c=lerp(c,lerp(SandC.rgb,c,.30),sd*side); float lay=smoothstep(.47,.50,n1*.8+n2*.25)*up*TopSand; c=lerp(c,SandC.rgb*lerp(.86,1.05,step(.44,n2)),lay);
"""+VEIN+"""
c=lerp(c,c*float3(.34,.24,.20),rimk*(1-gold)*.8); float3 gc=lerp(float3(.62,.27,.035),float3(.98,.60,.13),smoothstep(.42,.45,n2)); c=lerp(c,gc,gold);
if(key>.5){ float roy=(K0==1||K0==3||K0==5||K0==0)?1:0; float3 kg=lerp(float3(.30,.135,.020),float3(.62,.34,.060),smoothstep(.40,.44,n2)); c=roy>.5?kg:c*.45; }
c*=lerp(CavTint.rgb,1,smoothstep(.08,.80,Mask.r)); c=lerp(c,float3(.022,.012,.016),saturate(Mask.a*1.2)*.6*(1-step(.5,Course))); Em=gc*gold*(.10+1.05*wk);
float3 pn=p; float3 nx=UnpackNormalMap(Texture2DSample(NT,NTSampler,pn.yz)), ny=UnpackNormalMap(Texture2DSample(NT,NTSampler,pn.xz)), nz=UnpackNormalMap(Texture2DSample(NT,NTSampler,pn.xy)); float3 dN=float3(0,nx.x,nx.y)*w.x+float3(ny.x,0,ny.y)*w.y+float3(nz.x,nz.y,0)*w.z; NormalWS=normalize(N+dN*NStr); return c;
"""
def mask(m): v=ex(m,unreal.MaterialExpressionVertexColor,-1100,-500); ap=ex(m,unreal.MaterialExpressionAppendVector,-900,-500); MEL.connect_material_expressions(v,"",ap,"A"); MEL.connect_material_expressions(v,"A",ap,"B"); return ap
def ends(m,c,rough=.95): MEL.connect_material_property(c,"return",P.MP_BASE_COLOR); MEL.connect_material_property(c,"NormalWS",P.MP_NORMAL); MEL.connect_material_property(c,"Em",P.MP_EMISSIVE_COLOR); MEL.connect_material_property(sc(m,"Rough",rough),"",P.MP_ROUGHNESS); MEL.connect_material_property(sc(m,"Spec",.08),"",P.MP_SPECULAR); fin(m)
SAND=(.30,.19,.095,1)
def zt(m): return ex(m,unreal.MaterialExpressionTextureObject,-900,-800,texture=unreal.load_asset('/Game/Under/Textures/T_UnderZone'),sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
def stoneu():
    m=new("M_UStone"); m.set_editor_property("tangent_space_normal",False); I=dict(WP=ex(m,unreal.MaterialExpressionWorldPosition,-900,-700),VN=ex(m,unreal.MaterialExpressionVertexNormalWS,-900,-600),CP=ex(m,unreal.MaterialExpressionCameraPositionWS,-900,-650),UV=ex(m,unreal.MaterialExpressionTextureCoordinate,-900,-560),Mask=mask(m),D=tx(m,"Diffuse",T("T_Marble_D")),NT=tx(m,"NormalTex",T("T_Marble_N"),100,True),ZT=zt(m),WakeA=live(m,"WakeA"),WakeB=live(m,"WakeB"),OP=ex(m,unreal.MaterialExpressionObjectPositionWS,-900,-750))
    for i,(n,d) in enumerate(dict(Rides=0,Zoned=0,Trim=0,Scale=520,BigMid=.72,Course=0,GoldAmt=0,Streak=.5,Dust=0,TopSand=0,EdgeAmt=.7,NStr=.22).items()): I[n]=sc(m,n,d,200+i*60)
    for i,(n,d) in enumerate(dict(Lo=(.60,.50,.39,1),Mid=(.74,.655,.54,1),Hi=(.83,.755,.645,1),SandC=SAND,CavTint=(.46,.36,.42,1)).items()): I[n]=vc(m,n,d,800+i*80)
    ends(m,custom(m,STONEU,I,extra=[("NormalWS",CT.CMOT_FLOAT3),("Em",CT.CMOT_FLOAT3)])); return m
FLOORU=N2+KINDS+"""
int F=(int)round(zk.y); if(length(float2(WP.y,WP.x)/100-float2(-62,3))<19.05) F=0;
float2 p=float2(WP.y,WP.x)/100; float dist=length(WP-CP)/100, px=dist*.0011; float n1=f.b(p*.22,5), n2=f.b(p*2.7+9,3), n3=f.b(p*9.3,2); float st=Mask.g*2-1;
// slabs: rings about a totem, straight courses everywhere else. d: metres to the slab's own edge
float gA=length(p-float2(-62,3)), gB=length(p-float2(67,0)); float ka=0; float2 q=gA<gB?p-float2(-62,3):p-float2(67,0); float r=min(gA,gB), RR=gA<gB?19.05:13.35; float d, id, it=-1; float2 lc;
if(r<RR){ float k=floor((r-3.05)/2.06); float r0=3.05+k*2.06; float cnt=max(6,round(6.28318*(r0+1.03)/2.7)); float a=atan2(q.y,q.x)/6.28318*cnt+frac(k*.5)+f.h(float2(k,3)); a=frac(a/cnt+2)*cnt; float ai=floor(a); d=min(min(r-r0,r0+2.06-r),min(a-ai,ai+1-a)*6.28318*r/cnt); id=f.h(float2(ai+.5,k+17.5)); lc=float2((a-ai)*2.7,r-r0); d=min(d,RR-r); ka=fmod(k,3)>1.5?1:0; ka=k<1?2:ka; }
else if(F==2){ float2 hq=float2(p.x+p.y,p.y-p.x)*.7071/.21; float2 hg=floor(hq); float m6=fmod(hg.x-hg.y+6000,6); if(m6<3){ lc=float2(hq.x-hg.x+m6,hq.y-hg.y); d=min(min(lc.x,3-lc.x),min(lc.y,1-lc.y)); id=f.h(float2(hg.x-m6,hg.y)); } else { float k2=5-m6; lc=float2(hq.x-hg.x,hq.y-hg.y+k2); d=min(min(lc.x,1-lc.x),min(lc.y,3-lc.y)); id=f.h(float2(hg.x+.5,hg.y-k2)); } d*=.21; lc*=.21; it=lerp(.5,id,saturate(1.7-dist/22)); }
else if(F==3){ float2 sg=floor(p/2.4), sl=p-(sg+.5)*2.4; float2 al=abs(sl); float sq=max(al.x,al.y); id=f.h(sg); float rd=length(sl), dia=al.x+al.y; ka=sq>1.02?1:(fmod(sg.x+sg.y+400,2)<.5?(rd<.74?1:0):(dia<1.0?1:0)); float eg=fmod(sg.x+sg.y+400,2)<.5?abs(rd-.74):abs(dia-1.)*.7071; d=min(1.2-sq,min(abs(sq-1.02),eg)); lc=sl; }
else { float2 s=float2(2.9,2.3); float row=floor(p.y/s.y); float u=p.x/s.x+frac(row*.5)+f.h(float2(row,2))*.3; float ci=floor(u); d=min(min(u-ci,ci+1-u)*s.x,min(p.y-row*s.y,(row+1)*s.y-p.y)); id=f.h(float2(ci+.5,row+.5)); lc=float2((u-ci)*s.x,p.y-row*s.y); d=min(d,r-RR); }
if(it<0) it=id; float an=floor(id*4)*1.5708; float2 mq=f.r2(p,cos(an),sin(an))/5.2+id*17; float3 m0=D.Sample(DSampler,mq).rgb; float lum=dot(m0,.333)/.72, big=dot(D.Sample(DSampler,mq*.21).rgb,.333)/.72; float t=lum*.55+big*.45+(it-.5)*.30; float e=.02+dist*.0006;
int Q=F==4?4:F; if(F==3) Q=ka>.5?0:3; else if(r<RR){ Q=gA<gB?(ka>1.5?1:ka>.5?3:0):(ka>1.5?1:ka>.5?0:5); } else if(F==1&&id>.86) Q=0; else if(F==5&&id>.55) Q=0; else if(F==0&&id>.88) Q=1; float3 c=lerp(PL[Q],PM[Q],smoothstep(.85-e,.85+e,t)); c=lerp(c,PH[Q],smoothstep(1.02-e,1.02+e,t)); c*=lerp(.87,1.06,it)*lerp(1,lum,.18); c=lerp(c,c*float3(1.04,.95,.84),step(.7,frac(id*9.1))*.7);
// worn edges, seams packed with dirt, some slabs broken across
float dj=d+(n2-.44)*.06+(n3-.4)*.018; float ln=smoothstep(.020+px,.010,dj); c=lerp(c,c*1.09+.012,smoothstep(.10,.07,dj)*(1-ln)*smoothstep(.40,.45,n2)); float br=frac(id*31.7); if(br<.22){ float th=br*28; float2 dv=float2(cos(th),sin(th)); float bl=abs(dot(lc-1.25,dv)+(f.b(p*1.9+id*9,3)-.44)*1.1); c=lerp(c,c*float3(.45,.36,.34),smoothstep(.014+px,.004,bl)*.9); }
c=lerp(c,c*float3(.40,.29,.25),ln*.9*saturate(1.5-dist/(F==2?24:70)));
c=lerp(c,c*float3(.93,.86,.76),smoothstep(.45,.62,n1)*.5);
float2 VP=p; """+VEIN+"""
c=lerp(c,c*float3(.34,.24,.20),rimk*(1-gold)*.8); float3 gc=lerp(float3(.62,.27,.035),float3(.98,.60,.13),smoothstep(.42,.45,n2)); c=lerp(c,gc,gold);
// the sand: lies deep by the walls, thins to drifts, keeps to the seams
float gone=step(.965,id)*.9; float n0=f.b(p*.075+3,3); float sv=st+.30+(n0-.44)*1.0+(n1-.44)*.42+(n2-.44)*.16-.26*exp(-max(dj,0)/.10)-gone*.6-(F==4?.85:0); float th=.10; float sand=smoothstep(th+.035,th-.005,sv); float lip=smoothstep(th-.16,th-.02,sv)*sand, shade=smoothstep(th+.12,th+.02,sv)*(1-sand);
float3 gnd=Gnd*SandT.rgb; { float gb=dot(gnd,.333); gnd=lerp(gnd,gnd/max(gb,.02)*.165,.55); float w1=smoothstep(.425,.445,n1+(n2-.44)*.10), w2=smoothstep(.52,.535,n1+(n2-.44)*.16); gnd*=lerp(.80,1.,w1)*lerp(1.,1.14,w2);
 float2 pg=p*2.6; float2 pi_=floor(pg); float pr=f.h(pi_+3.1); if(pr>.80&&dist<45){ float2 po=pg-pi_-.5-(float2(f.h(pi_+7.7),f.h(pi_+1.3))-.5)*.5; float pa=pr*61; po=f.r2(po,cos(pa),sin(pa)); po.y*=1.5; float ps=.06+.17*frac(pr*37.); float pd=length(po)+(f.b(po*5+pr*50,2)-.44)*.12-ps; float pin=smoothstep(.012,-.012,pd); float3 pc=frac(pr*91.)<.4?PM[1]:frac(pr*91.)<.7?PM[4]:PM[0]*.8; pc*=po.y+po.x*.4>0?1.12:.72; gnd=lerp(gnd,gnd*.45,smoothstep(.055,.02,pd)*(1-pin)); gnd=lerp(gnd,pc,pin); } } c=lerp(c,c*.55+gnd*.42,smoothstep(th+.55,th,sv)*.62*smoothstep(.36,.52,n1*.6+n2*.4)); gnd*=lerp(1,1.10,lip); c*=lerp(1,float3(.80,.71,.68),shade*.8); c=lerp(c,gnd,sand); c*=lerp(CavTint.rgb,1,smoothstep(.10,.92,Mask.r)); Em=gc*gold*(1-sand)*(.10+1.05*wk);
float3 vn=normalize(VN); float3 nt=UnpackNormalMap(NT.Sample(NTSampler,mq)); NormalWS=normalize(lerp(normalize(vn+float3(nt.xy*.14,0)),normalize(vn*.6+GndN),sand)); return c;
"""
def flooru():
    m=new("M_UFloor"); m.set_editor_property("tangent_space_normal",False); vn=ex(m,unreal.MaterialExpressionVertexNormalWS,-900,-600); I=dict(WP=ex(m,unreal.MaterialExpressionWorldPosition,-900,-700),VN=vn,CP=ex(m,unreal.MaterialExpressionCameraPositionWS,-900,-650),Mask=mask(m),D=tx(m,"Diffuse",T("T_Marble_D")),NT=tx(m,"NormalTex",T("T_Marble_N"),100,True),ZT=zt(m),WakeA=live(m,"WakeA"),WakeB=live(m,"WakeB"),GoldAmt=sc(m,"GoldAmt",.72))
    for i,(n,d) in enumerate(dict(Lo=(.58,.475,.36,1),Mid=(.70,.61,.49,1),Hi=(.785,.705,.59,1),SandT=(.80,.80,.82,1),CavTint=(.52,.42,.46,1)).items()): I[n]=vc(m,n,d,800+i*80)
    gn,_=ground_node(m,vc(m,"Up",(0,0,1,0)),900); I["Gnd"]=(gn,"return"); I["GndN"]=(gn,"NormalWS"); ends(m,custom(m,FLOORU,I,extra=[("NormalWS",CT.CMOT_FLOAT3),("Em",CT.CMOT_FLOAT3)]),1.); return m
def inst(n,parent,s={},v={},t={}):
    p=f"{U}/{n}"; m=unreal.load_asset(p) if EAL.does_asset_exist(p) else AT.create_asset(n,U,unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew()); MEL.set_material_instance_parent(m,parent)
    [MEL.set_material_instance_scalar_parameter_value(m,a,b) for a,b in s.items()]; [MEL.set_material_instance_vector_parameter_value(m,a,unreal.LinearColor(*b)) for a,b in v.items()]; [MEL.set_material_instance_texture_parameter_value(m,a,T(b)) for a,b in t.items()]; MEL.update_material_instance(m); EAL.save_loaded_asset(m); return m
S=stoneu(); flooru(); BS=dict(Diffuse="T_Basalt_D",NormalTex="T_Basalt_N")
inst("MI_UWall",S,dict(Zoned=1,Course=1,GoldAmt=1,Dust=.42,TopSand=.35)); inst("MI_ULedge",S,dict(Zoned=1,Course=0,GoldAmt=.8,Dust=.0,TopSand=0)); inst("MI_UArch",S,dict(Zoned=1,Trim=1,GoldAmt=.3,TopSand=.6)); inst("MI_UBlock",S,dict(Zoned=1,GoldAmt=0,TopSand=.8)); inst("MI_ULift",S,dict(Zoned=1,GoldAmt=0,TopSand=.8,Rides=1)); inst("MI_UCrack",S,dict(GoldAmt=0,EdgeAmt=.9),dict(Lo=(.27,.22,.165,1),Mid=(.40,.335,.26,1),Hi=(.50,.43,.345,1)))
inst("MI_UDark",S,dict(Scale=380,BigMid=.022,EdgeAmt=.6,NStr=.4,TopSand=.4),dict(Lo=(.022,.019,.028,1),Mid=(.036,.031,.042,1),Hi=(.055,.047,.058,1)),BS); inst("MI_UBronze",S,dict(Scale=200,BigMid=.022,EdgeAmt=1.,Streak=.8,NStr=.3),dict(Lo=(.085,.045,.018,1),Mid=(.135,.072,.028,1),Hi=(.21,.115,.045,1)),BS)
F0=dict(GoldAmt=0,TopSand=.25,Dust=0)
for n,s_,c in (("Wood",dict(Scale=150,BigMid=.03,EdgeAmt=.7,Streak=1.,NStr=.35),((.050,.024,.012),(.088,.044,.021),(.14,.075,.037))),("Iron",dict(Scale=200,BigMid=.022,EdgeAmt=1.,NStr=.4),((.012,.012,.015),(.024,.023,.027),(.055,.050,.052))),("Gold",dict(Scale=200,BigMid=.022,EdgeAmt=1.,NStr=.25),((.21,.095,.014),(.36,.185,.032),(.60,.36,.085))),
  ("Marble",dict(EdgeAmt=.8),((.225,.187,.150),(.318,.272,.222),(.405,.355,.298))),("Trav",dict(EdgeAmt=.7),((.200,.143,.088),(.292,.218,.140),(.380,.297,.200))),("Terra",dict(Scale=200,BigMid=.022,EdgeAmt=.7,NStr=.2),((.19,.060,.026),(.29,.100,.044),(.39,.155,.075))),("Cloth",dict(Scale=300,BigMid=.022,EdgeAmt=.2,NStr=.15),((.125,.010,.014),(.205,.018,.020),(.29,.034,.030))),
  ("Cream",dict(Scale=300,BigMid=.022,EdgeAmt=.2,NStr=.15),((.26,.20,.135),(.40,.325,.225),(.50,.42,.31))),("Void",dict(EdgeAmt=0,NStr=0,TopSand=0),((.002,.002,.003),(.003,.003,.004),(.004,.004,.006)))):
    inst("MI_U"+n,S,{**F0,**s_},dict(zip(("Lo","Mid","Hi"),[(*q,1) for q in c])),{} if n in("Marble","Trav") else BS)
inst("MI_UFlame",unreal.load_asset("/Game/Colosseum/Materials/M_Flame"),dict(W=74,H=112,Seed=3)); inst("MI_UFlameBig",unreal.load_asset("/Game/Colosseum/Materials/M_Flame"),dict(W=150,H=210,Seed=5))
for n_ in ("Banner","Fringe"): inst("MI_U"+n_,unreal.load_asset("/Game/Colosseum/Materials/M_Cloth"),dict(UseUV=1,Wind=.16)); MEL.set_material_instance_texture_parameter_value(unreal.load_asset(U+"/MI_U"+n_),"Diffuse",unreal.load_asset("/Game/Colosseum/Textures/T_Banner_D")); EAL.save_asset(U+"/MI_U"+n_)
lf=unreal.load_asset('/Game/Under/Meshes/SM_U_Lift'); lf.set_material(0,unreal.load_asset(U+'/MI_ULift')); EAL.save_loaded_asset(lf); print('lift slots',[str(q.material_slot_name) for q in lf.static_materials]); cb=unreal.load_asset('/Game/Colosseum/Meshes/SM_Column').get_bounding_box(); print('column box',cb.min,cb.max)
print("done mats")
