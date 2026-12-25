import sys; sys.path[:0]=[r"C:\BattleOfGods\Art\map",r"C:\BattleOfGods\Art\scripts"]; from ue_b import *
P=unreal.MaterialProperty; CT=unreal.CustomMaterialOutputType; ST=unreal.MaterialSamplerType
def new(n):
    p=D+"/Materials/"+n; m=load(p) if EAL.does_asset_exist(p) else AT.create_asset(n,D+"/Materials",unreal.Material,unreal.MaterialFactoryNew()); MEL.delete_all_material_expressions(m); return m
def ex(m,c,x=0,y=0,**k):
    e=MEL.create_material_expression(m,c,x,y); [e.set_editor_property(a,b) for a,b in k.items()]; return e
def custom(m,code,ins,extra=()):
    c=ex(m,unreal.MaterialExpressionCustom,-300,0,code=code,output_type=CT.CMOT_FLOAT3); L=[]
    for n in ins: i=unreal.CustomInput(); i.set_editor_property("input_name",n); L.append(i)
    c.set_editor_property("inputs",L); O=[]
    for n,t in extra: o=unreal.CustomOutput(); o.set_editor_property("output_name",n); o.set_editor_property("output_type",t); O.append(o)
    c.set_editor_property("additional_outputs",O)
    for n,s in ins.items(): e,p=s if isinstance(s,tuple) else (s,""); assert MEL.connect_material_expressions(e,p,c,n),n
    return c
tex=lambda m,n,t,y,nm=False: ex(m,unreal.MaterialExpressionTextureObjectParameter,-900,y,parameter_name=n,texture=unreal.load_asset("/Game/Colosseum/Textures/"+t),sampler_type=ST.SAMPLERTYPE_NORMAL if nm else ST.SAMPLERTYPE_COLOR)
NOISE="""struct F { float h(float2 p){ p=frac(p*float2(.1031,.1030)); p+=dot(p,p.yx+33.33); return frac((p.x+p.y)*p.x*7.13); }
 float n(float2 p){ float2 i=floor(p),f=frac(p); f=f*f*(3-2*f); return lerp(lerp(h(i),h(i+float2(1,0)),f.x),lerp(h(i+float2(0,1)),h(i+1),f.x),f.y); }
 float b(float2 p,int o){ float a=.5,s=0; for(int i=0;i<o;i++){ s+=a*n(p); p=p*2.03+17.1; a*=.5; } return s; } }; F f;
"""
# ---- every area has its own ground and its own walls, looked up in four small maps of the plan
VOR=""" float3 v(float2 p){ float2 i=floor(p),f_=p-i; float a=9,b=9,id=0; for(int y=-1;y<=1;y++) for(int x=-1;x<=1;x++){ float2 o=float2(x,y),c=i+o; float2 r=o+float2(h(c+3.1),h(c*1.7+9.7))*.8+.1-f_; float d=dot(r,r); if(d<a){ b=a; a=d; id=h(c*2.3+5); } else if(d<b) b=d; } return float3(sqrt(a),sqrt(b)-sqrt(a),id); } }; F f;
"""
NZ=NOISE.replace(" } }; F f;\n"," }\n")+VOR
SOIL=NZ+"""
float2 p=WP.xy/100; float dist=length(WP-CP)/100; float far=saturate((dist-18)/40); float big=f.b(p*.055+3,3), mid=f.b(p*.31+9,3), fine=f.b(p*2.3,3);
float2 q=p+(float2(f.b(p*.7+31,3),f.b(p*.7+77,3))-.45)*2.2; float2 zu=(q.yx+112)/224; float3 A=ZA.SampleLevel(ZASampler,zu,0).rgb*Gain, B=ZB.SampleLevel(ZBSampler,zu,0).rgb*Gain; float kd=floor(ZK.SampleLevel(ZKSampler,zu,0).r*255/30);
float3 c=A; float hard=0, bump=0; float mm=smoothstep(.44,.50,mid+(fine-.45)*.3), bb=smoothstep(.42,.48,big+(mid-.45)*.4);
float blade=step(.55,f.n(float2(p.x*9+f.n(p*3)*2,p.y*26)));
if(kd<.5){ c=lerp(B,A,bb); c=lerp(c,A*1.22,smoothstep(.56,.62,big+(mid-.45)*.45)*.7); c=lerp(c,B*.72,smoothstep(.40,.34,mid)*.5); c*=lerp(1,lerp(.94,1.06,blade),saturate(1.2-dist/14)); }
else if(kd<1.5){ float3 v=f.v(p*.85+(fine-.45)*.12); c=lerp(B,A,v.z); c*=lerp(.93,1.07,step(.5,frac(v.z*7.7))); float j=smoothstep(.10,.045,v.y); c=lerp(c,B*.38,j*.9); c=lerp(c,A*1.15,smoothstep(.10,.16,v.y)*smoothstep(.24,.16,v.y)*.35); hard=1; }
else if(kd<2.5){ float r=sin((p.x*.8+p.y*.35+f.b(p*.35,3)*5)*5.2); c=lerp(B,A,smoothstep(-.25,.05,r+(mid-.45)*2.)); c=lerp(c,A*1.12,smoothstep(.8,.9,r)*.6); hard=.6; float gr=smoothstep(.50,.56,mid+(fine-.45)*.5)*step(.5,1)*smoothstep(118,108,length(p)); c=lerp(c,float3(.33,.36,.10)*Gain,gr*smoothstep(105,109,length(p))); }
else if(kd<3.5){ c=lerp(B,B*1.18,bb); float3 v=f.v(p*3.4), v2=f.v(p*5.1+9); float dens=smoothstep(.30,.62,mid+(big-.45)*.5); c=lerp(c,A,smoothstep(.30,.24,v.x)*step(v.z,dens)); c=lerp(c,A*.82,smoothstep(.27,.21,v2.x)*step(v2.z,dens*.8)); c=lerp(c,lerp(B,A,.35+.3*mid),far*.7); }
else if(kd<4.5){ c=lerp(B,A,mm*.75+.25*bb); float ck=abs(f.b(p*.42+13,4)-.47); float cr=smoothstep(.016,.005,ck); float c2=smoothstep(.010,.003,abs(f.b(p*1.3+41,3)-.45)); c=lerp(c,A*1.13,smoothstep(.040,.018,ck)*(1-cr)*.5); c=lerp(c,B*.36,cr*.9); c=lerp(c,B*.62,c2*.6*(1-far)); hard=1; }
else if(kd<5.5){ float3 v=f.v(p*1.15+(fine-.45)*.25); c=lerp(B,A,smoothstep(.62,.30,v.x)); c=lerp(c,A*1.25,smoothstep(.32,.24,v.x)*step(.55,v.z)*.7); c*=lerp(1,lerp(.93,1.07,step(.5,fine+.05)),.8*(1-far)); }
else if(kd<6.5){ float r=frac(p.x*1.15+(mid-.45)*.35); float s=smoothstep(.08,.16,r)*smoothstep(.72,.60,r); c=lerp(B*.72,A,s); c=lerp(c,A*1.16,smoothstep(.50,.56,r)*smoothstep(.68,.62,r)*.6); c=lerp(c,float3(.10,.17,.05),smoothstep(.62,.66,mid)*.8); }
else { float3 v=f.v(p*2.6), w2=f.v(p*1.1+20); float us=step(.6,w2.z); float3 V=us>.5?float3(w2.x,w2.y,frac(w2.z*9.1)):v; c=lerp(B,A,V.z); c=lerp(c,B*.45,smoothstep(.12,.05,V.y)*lerp(.9,.45,far)); c=lerp(c,A*1.14,smoothstep(.34,.26,V.x)*.45); hard=.8; }
// where people walk: earth shows through green, and stone is rubbed pale
float wk=Mask.g*.92+(mid-.45)*.75+(fine-.45)*.35; float w=smoothstep(.40,.50,wk-.02); float3 ea=E.Sample(ESampler,p/3.7).rgb; float el=dot(ea,float3(.3,.59,.11)); float3 e=lerp(float3(.115,.080,.052),float3(.205,.155,.102),smoothstep(.16,.42,el+(mid-.45)*.3)); e=lerp(e,(A+B)*.42,.35); float rim=smoothstep(.30,.42,wk)-w; c=lerp(c,lerp(e,c*1.10,hard),w); c=lerp(c,B*.6,saturate(rim)*.4*(1-hard));
c*=lerp(.60,1,smoothstep(.55,.95,Mask.r)); float slope=normalize(VN).z; c=lerp(c,lerp(float3(.15,.112,.076)*lerp(.8,1.15,step(.5,fine)),B*.8,hard),smoothstep(.80,.55,slope));
float3 nn=UnpackNormalMap(NT.Sample(NTSampler,p/3.7)); NormalWS=normalize(normalize(VN)+float3(nn.xy*(.10+.20*w),0)); AO=lerp(.6,1,Mask.r); return c;
"""
BANK=NZ+"""
float3 N=normalize(VN); float2 u=abs(N.x)>abs(N.y)?WP.yz/100:WP.xz/100; float2 p=WP.xy/100; float h=Mask.b; float big=f.b(p*.09+5,3), q=f.b(u*float2(.7,1.6),4), fine=f.b(u*3.1,3); float dist=length(WP-CP)/100, near=saturate(1.3-dist/45);
float2 zp=p-N.xy*1.2+(f.b(float2(p.x+p.y,u.y)*.5,3)-.45)*2.; float2 zu=(zp.yx+112)/224; float3 A=ZW.SampleLevel(ZWSampler,zu,0).rgb*Gain; float3 K=ZK.SampleLevel(ZKSampler,zu,0).rgb; float kd=floor(K.g*255/30), gr=K.b;
float warp=(f.b(p*.35+2,3)-.45)*1.3; float3 st=S.Sample(SSampler,u/3.1).rgb; float sl=dot(st,.333); float3 c=A, dk=A*.24; float3 ew=lerp(float3(.075,.054,.038),float3(.118,.086,.058),smoothstep(.40,.5,q));
if(kd<.5||(kd>.5&&kd<2.5)){ float hs=kd<.5?.95:kd<1.5?3.4:4.6, lo=kd<.5?1.4:kd<1.5?.62:1.1, hi=kd<.5?3.1:kd<1.5?.62:2.9; float y=u.y+warp*(kd<1.5&&kd>.5?.12:1.); float cy=y*hs; float row=floor(cy), fy=frac(cy); float rw=lerp(lo,hi,f.h(float2(row,2.7))); float cx=u.x/rw+(kd>.5&&kd<1.5?.5*fmod(abs(row),2):f.h(float2(row,9.1))*5)+(f.n(u*1.3)-.5)*(kd<.5?.18:.03); float col=floor(cx), fx=frac(cx); float id=f.h(float2(col*3.1,row*5.7));
 float jd=min(min(fx,1-fx)*rw,min(fy,1-fy)/hs); float jw=kd<.5?.10:.035; float joint=smoothstep(jw,jw*.45,jd+(fine-.45)*jw); c=A*lerp(.76,1.16,id); c*=lerp(.90,1.08,smoothstep(.45,.62,sl)); c=lerp(c,c*1.16,smoothstep(.70,.90,fy)*.6); float gone=smoothstep(.66,.70,f.h(float2(col*1.7+3,row*2.9))+(big-.45)*.9)*(kd<.5?1:.35); c=lerp(c,ew,gone); c=lerp(c,dk,joint*(1-gone)*lerp(.35,.85,near)); }
else if(kd<3.5){ c=lerp(A*.72,A*1.12,smoothstep(.42,.5,q)); float r=abs(frac(u.x*.55+f.b(u*float2(.5,.35)+7,3)*1.6)-.5); float rt=smoothstep(.10,.07,r)*step(.4,f.n(float2(u.x*.4,u.y*.5+3))); c=lerp(c,A*.42,smoothstep(.14,.10,r)*.7); c=lerp(c,A*1.55,rt); float3 v=f.v(u*1.3); c=lerp(c,float3(.26,.24,.20),smoothstep(.20,.15,v.x)*step(.72,v.z)*(1-rt)); }
else if(kd<4.5){ c=A*lerp(.84,1.06,smoothstep(.43,.49,q+(big-.45)*.4)); float ck=abs(f.b(u*float2(.34,.26)+13,4)-.47); c=lerp(c,A*1.14,smoothstep(.040,.018,ck)*.5); c=lerp(c,dk,smoothstep(.015,.005,ck)*.85); c=lerp(c,A*.7,smoothstep(.009,.003,abs(f.b(u*1.1+41,3)-.45))*.5*near); }
else if(kd<5.5){ float y=u.y+warp*.5; c=A*lerp(.88,1.05,step(.5,frac(y*.62+f.n(u*.6)*.35))); float3 v=f.v(u*float2(1.1,1.9)); c=lerp(c,float3(.09,.09,.10),smoothstep(.16,.12,v.x)*step(.68,v.z)); c*=lerp(.94,1.04,smoothstep(.45,.6,sl)); }
else if(kd<6.5){ float cx=u.x*2.1, fx=frac(cx), id=f.h(float2(floor(cx),4)); c=A*lerp(.74,1.18,id); c=lerp(c,c*1.18,smoothstep(.25,.4,fx)*smoothstep(.6,.45,fx)*.6); c*=lerp(1,.80,step(.62,f.n(float2(u.x*17,u.y*.9)))); c=lerp(c,dk,smoothstep(.10,.04,min(fx,1-fx))); float by=frac(u.y/2.4+.2); c=lerp(c,A*.46,smoothstep(.02,.03,by)*smoothstep(.11,.10,by)); }
else { c=A*lerp(.86,1.05,smoothstep(.44,.5,f.b(float2(u.x*.6,u.y*3.2+f.n(u*.7)*2),3))); float3 v=f.v(u*float2(1.4,.8)+5); c=lerp(c,A*.45,smoothstep(.15,.10,v.x)*step(.7,v.z)); c=lerp(c,dk,smoothstep(.010,.003,abs(f.b(u*float2(.8,.25)+3,3)-.45))*.7); }
float3 g1=float3(.050,.086,.028), g2=float3(.090,.135,.040); float moss=smoothstep(.50,.56,smoothstep(.45,1.,h)*.50+big*.30+(fine-.45)*.55+N.z*.45+(gr-.3)*.55); moss=max(moss*smoothstep(0,.12,gr),smoothstep(.95,.985,h+(fine-.45)*.05)*saturate(gr*6)); c=lerp(c,lerp(g1,g2,smoothstep(.44,.5,fine)),moss); float foot=smoothstep(.09,.02,h+(fine-.45)*.12); c=lerp(c,c*.55,foot*.8);
float drip=f.n(float2(u.x*3.2,u.y*.25)); c*=lerp(1,.86,smoothstep(.62,.72,drip)*(1-moss)); c*=lerp(.60,1,smoothstep(.2,.7,Mask.r));
float3 nn=UnpackNormalMap(NT.Sample(NTSampler,u/2.6)); NormalWS=normalize(N+(abs(N.x)>abs(N.y)?float3(0,nn.x,nn.y):float3(nn.x,0,nn.y))*.24); AO=lerp(.45,1,Mask.r); return c;
"""
ZT=["T_ZoneA","T_ZoneB","T_ZoneW","T_ZoneK"]; textures(ZT)
for n_ in ZT:
    q=load("Textures/"+n_); q.set_editor_property("filter",unreal.TextureFilter.TF_NEAREST); q.set_editor_property("mip_gen_settings",unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS); q.set_editor_property("compression_settings",unreal.TextureCompressionSettings.TC_EDITOR_ICON); q.set_editor_property("srgb",n_!="T_ZoneK"); q.set_editor_property("address_x",unreal.TextureAddress.TA_CLAMP); q.set_editor_property("address_y",unreal.TextureAddress.TA_CLAMP); EAL.save_loaded_asset(q)
ztex=lambda m,n,t,y: ex(m,unreal.MaterialExpressionTextureObjectParameter,-900,y,parameter_name=n,texture=load("Textures/"+t),sampler_type=ST.SAMPLERTYPE_LINEAR_COLOR if t=="T_ZoneK" else ST.SAMPLERTYPE_COLOR)
def ground(name,code,inst_z0=True):
    m=new(name); m.set_editor_property("tangent_space_normal",False); v=ex(m,unreal.MaterialExpressionVertexColor,-1100,-500)
    I=dict(WP=ex(m,unreal.MaterialExpressionWorldPosition,-900,-700),VN=ex(m,unreal.MaterialExpressionVertexNormalWS,-900,-600),CP=ex(m,unreal.MaterialExpressionCameraPositionWS,-900,-500),Mask=v,E=tex(m,"Earth","T_G_Earth_D",0),S=tex(m,"Stone","T_Marble_D",100),NT=tex(m,"Nor","T_G_Earth_N",200,True),ZA=ztex(m,"ZA","T_ZoneA",400),ZB=ztex(m,"ZB","T_ZoneB",500),ZW=ztex(m,"ZW","T_ZoneW",600),ZK=ztex(m,"ZK","T_ZoneK",700),Gain=ex(m,unreal.MaterialExpressionScalarParameter,-900,300,parameter_name="Gain",default_value=.52))
    c=custom(m,code,I,[("NormalWS",CT.CMOT_FLOAT3),("AO",CT.CMOT_FLOAT1)]); MEL.connect_material_property(c,"return",P.MP_BASE_COLOR); MEL.connect_material_property(c,"NormalWS",P.MP_NORMAL); MEL.connect_material_property(c,"AO",P.MP_AMBIENT_OCCLUSION)
    MEL.connect_material_property(ex(m,unreal.MaterialExpressionConstant,-300,300,r=.95),"",P.MP_ROUGHNESS); MEL.connect_material_property(ex(m,unreal.MaterialExpressionConstant,-300,360,r=.08),"",P.MP_SPECULAR)
    m.set_editor_property("used_with_nanite",True); m.set_editor_property("used_with_instanced_static_meshes",True); MEL.recompile_material(m); EAL.save_loaded_asset(m); print("mat",name)
ground("M_BSoil",SOIL); ground("M_BBank",BANK)
MM={"Soil":"Materials/M_BSoil","Mound":"Materials/M_BSoil","Bank":"Materials/M_BBank"}
meshes(["SM_B_Floor","SM_B_Mound","SM_B_Pit","SM_B_Bank"],True,MM); meshes(["SM_B_Hull"],False,MM)
h=load("Meshes/SM_B_Hull"); b=h.get_editor_property("body_setup"); b.set_editor_property("collision_trace_flag",unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE); b.set_editor_property("double_sided_geometry",True); EAL.save_loaded_asset(h); print("hull ok")
