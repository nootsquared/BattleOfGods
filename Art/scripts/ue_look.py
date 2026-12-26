import unreal, sys, re
src = open(r"C:\BattleOfGods\Art\scripts\ue_mats.py").read(); exec(src[:src.index("S = stone(); G = gold()")])
MD = unreal.MaterialDomain
NOISE = """
struct F { float h(float2 p){ int2 k=int2(round(p*16)); uint n=uint(k.x)*1597334677u ^ uint(k.y)*3812015801u; n=(n^(n>>15))*2246822519u; n=(n^(n>>13))*3266489917u; n^=n>>16; return float(n>>8)/16777215.0; }
float n(float2 p){ float2 i=floor(p),f=frac(p); f=f*f*f*(f*(f*6-15)+10); return lerp(lerp(h(i),h(i+float2(1,0)),f.x),lerp(h(i+float2(0,1)),h(i+1),f.x),f.y);} 
float b(float2 p,int o){ float a=.5,s=0; for(int k=0;k<o;k++){ s+=a*n(p); p=mul(float2x2(.8,.6,-.6,.8),p)*2.03+17.1; a*=.5;} return s;} }; F f;
"""
INK = NOISE+"""
float2 uv = GetDefaultSceneTextureUV(Parameters, 14); float2 px = View.BufferSizeAndInvSize.zw; float z = CalcSceneDepth(uv); float3 sc = SC.rgb;
// a firm coloured line round everybody one can see: blue for his own side, red for theirs
{ float rw = 2.1*View.BufferSizeAndInvSize.y/1080; float me = CalcSceneCustomDepth(uv) < z*1.004+1 || ST.r > 4.5 ? ST.r : 0; float best = 1e9, who = 0; float2 R8[8] = {float2(1,0),float2(-1,0),float2(0,1),float2(0,-1),float2(.707,.707),float2(-.707,-.707),float2(.707,-.707),float2(-.707,.707)};
if (me < 2.5) for (int r=0;r<8;r++) { float2 u2 = uv+R8[r]*px*rw; float cz = CalcSceneCustomDepth(u2); float s2 = SceneTextureLookup(u2,25,false).r; if (cz < best && ((cz < z && cz < CalcSceneDepth(u2)*1.004+1) || s2 > 4.5)) { if (s2 > 2.5) { best = cz; who = s2; } } }
if (who > 4.5) who -= 2; if (who > 3.5) return float3(1.55,.085,.060); if (who > 2.5) return float3(.10,.52,1.75); }
 float3 Lb = normalize(SunDir); float3 rd = normalize(WP-CP); float dl = min(length(WP-CP), 46000); float bm = 0; for (int bi=0; bi<14; bi++) { float3 bp = CP+rd*dl*(bi+.5)/14; float2 bq = bp.xy+Lb.xy/Lb.z*max(15400-bp.z,0); float in1 = smoothstep(25200,20600,length(bq))*exp(-max(bp.z,0)/9000)*smoothstep(26000,20000,length(bp.xy)); bm += in1/14; }
float bmu = saturate(dot(rd,Lb)); bm = 1-exp(-bm*dl/100/BeamD); float3 bc = lerp(float3(.62,.52,.42), float3(1.35,.92,.52), pow(bmu,2)); bm *= .04+.13*pow(bmu,2); if (z > 160000) return lerp(sc, bc, bm*.45);
float3 base = max(BC.rgb, .004); float3 N = normalize(NN.rgb); float3 V = normalize(Cam); float3 wp = WP; float ao = AOT.r;
float3 L = normalize(SunDir); float e = dot(sc, float3(.3,.59,.11))/dot(base, float3(.3,.59,.11))/SunK; if (e > 3.5) return sc;
float wob = (f.b(wp.xy/70+wp.z/90, 3)-.45)*.10; float t = e + wob*step(.03, e);
float hz0 = CalcSceneCustomDepth(uv); float hero = hz0 < z*1.004+1 ? ST.r : 0; bool isH = hero > .5; float strong = step(1.5, hero);
float half1 = smoothstep(.02, isH ? .14 : .26, t), full = smoothstep(isH ? .30 : .20, isH ? .50 : .72, t); float sun = half1*.52 + full*.48;                 // shadow edges melt instead of being cut
float up = N.z*.5+.5; float inside = saturate((14200-length(wp.xy))/1800); float floorB = exp(-max(wp.z,0)/2400)*inside;
float3 amb = lerp(float3(.30,.25,.34), float3(.40,.43,.66), up)*AmbS; amb += float3(.66,.38,.19)*floorB*(1-up*.75)*BounceS*(.55+.45*saturate(dot(N.xy, -wp.xy/max(length(wp.xy),1)))); amb += float3(.42,.29,.20)*(1-inside)*.85*(1-up*.4);
amb *= lerp(.42, 1, smoothstep(.15,.9,ao)); float3 light = SunCol*sun*lerp(.75,1,ao) + amb;
float sh = 1-sun; float d = z/100; float lv = log2(max(d,2)/5); float l0 = floor(lv), lf = frac(lv); float3 w = pow(abs(N),4); w/=w.x+w.y+w.z; float2 hu = w.x>w.y ? (w.x>w.z? wp.yz: wp.xy) : (w.y>w.z? wp.xz : wp.xy);
float3 h0 = Texture2DSampleLevel(H, HSampler, hu/(170*exp2(l0)), 0).rgb, h1 = Texture2DSampleLevel(H, HSampler, hu/(170*exp2(l0+1)), 0).rgb; float3 h = lerp(h0,h1,smoothstep(.25,.75,lf));
float hk = h.r*smoothstep(.30,.75,sh)*.55 + h.g*smoothstep(.75,1,sh)*smoothstep(.75,.45,ao)*.7; hk *= HatchS*saturate(1.35-d/75)*(1-smoothstep(.45,.80,N.z)*(1-smoothstep(40,90,wp.z)));   // no pen lines on the arena floor: they crossed into a waffle
float wd = lerp(1.7, .8, saturate(d/90))*View.BufferSizeAndInvSize.y/1080; float2 o = px*wd; float ez=0, en=0; float2 D8[4] = {float2(1,0),float2(0,1),float2(.707,.707),float2(.707,-.707)};
for (int k=0;k<4;k++){ float a=CalcSceneDepth(uv+D8[k]*o), b=CalcSceneDepth(uv-D8[k]*o); ez=max(ez, max(0,(a+b-2*z))/z); en=max(en, 1-dot(SceneTextureLookup(uv+D8[k]*o,8,false).rgb, SceneTextureLookup(uv-D8[k]*o,8,false).rgb)); }
float graz = saturate(dot(N,V)); float line1 = smoothstep(.010,.028, ez*lerp(.25,1,graz)); float line2 = smoothstep(.40,.95,en)*saturate(1.25-d/60); float ink = max(line1*lerp(1,.45,saturate(d/160)), line2*.75)*InkS; ink *= 1-smoothstep(1.5,8,d)*(1-smoothstep(9,16,wp.z))*smoothstep(13200,12400,length(wp.xy))*.92;
if (strong > .5) {                                                                                   // drawn lines for the hero: a firm outer contour, thinner lines where forms and colours meet
  float2 q = px*1.6*View.BufferSizeAndInvSize.y/1080; float outl = 0, cr = 0, col = 0; float lb = dot(base, float3(.3,.59,.11));
  for (int j=0;j<4;j++){ float2 a2 = uv+D8[j]*q*1.5, b2 = uv-D8[j]*q*1.5; float ha = CalcSceneCustomDepth(a2), hb = CalcSceneCustomDepth(b2); outl = max(outl, max(step(z*1.05+18, ha), step(z*1.05+18, hb)));
    float za = CalcSceneDepth(uv+D8[j]*q), zb = CalcSceneDepth(uv-D8[j]*q); cr = max(cr, smoothstep(.003,.010, max(0, za+zb-2*z)/z)); cr = max(cr, .8*smoothstep(.16,.50, 1-dot(SceneTextureLookup(uv+D8[j]*q,8,false).rgb, SceneTextureLookup(uv-D8[j]*q,8,false).rgb)));
    float l1 = dot(SceneTextureLookup(uv+D8[j]*q,5,false).rgb, float3(.3,.59,.11)), l2 = dot(SceneTextureLookup(uv-D8[j]*q,5,false).rgb, float3(.3,.59,.11)); col = max(col, smoothstep(.45,.80, abs(l1-l2)/(l1+l2+.02))*step(lb, max(l1,l2)*.75)); }
  float far = saturate(1.3-d/14); ink = max(max(outl, cr*.85*far), max(ink, col*.55*far)); hk *= .55; }
float3 c = base*light; float3 inkc = c*float3(.20,.13,.17)+float3(.008,.004,.007); c = lerp(c, c*float3(.50,.40,.50), hk); c = lerp(c, inkc, ink);
float mu = saturate(dot(-V, L)); float3 hz = lerp(float3(.40,.38,.54), float3(1.15,.68,.36), pow(mu,3)); c = lerp(c, hz, (1-exp(-max(0,d-15)/HazeD))*.55); c = lerp(c, bc, bm); return c*Gain;
"""
def ink():
    m = new("PP_Ink"); m.set_editor_property("material_domain", MD.MD_POST_PROCESS); m.set_editor_property("blendable_location", unreal.BlendableLocation.BL_SCENE_COLOR_BEFORE_DOF)
    st = lambda i: ex(m, unreal.MaterialExpressionSceneTexture, -900, 0, scene_texture_id=i); ID = unreal.SceneTextureId
    I = dict(SC=(st(ID.PPI_POST_PROCESS_INPUT0), "Color"), BC=(st(ID.PPI_BASE_COLOR), "Color"), NN=(st(ID.PPI_WORLD_NORMAL), "Color"), AOT=(st(ID.PPI_MATERIAL_AO), "Color"), DP=(st(ID.PPI_SCENE_DEPTH), "Color"), ST=(st(ID.PPI_CUSTOM_STENCIL), "Color"), CD=(st(ID.PPI_CUSTOM_DEPTH), "Color"),
        WP=ex(m, unreal.MaterialExpressionWorldPosition, -900, 0), Cam=ex(m, unreal.MaterialExpressionCameraVectorWS, -900, 0), CP=ex(m, unreal.MaterialExpressionCameraPositionWS, -900, 0), H=tx(m, "Hatch", T("T_Hatch")), SunDir=vc(m, "SunDir", (.5273, .4120, .7431, 0)), SunCol=vc(m, "SunCol", (1.95, 1.34, .74, 1)))
    I["H"].set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_MASKS)
    for n, d in dict(SunK=2.3, AmbS=.70, BounceS=.95, HatchS=.55, InkS=.9, HazeD=1500, BeamD=300, Gain=1).items(): I[n] = sc(m, n, d)
    c = custom(m, INK, I); MEL.connect_material_property(c, "", P.MP_EMISSIVE_COLOR); MEL.recompile_material(m); EAL.save_loaded_asset(m); return m
SKY = """
// Real cloud volume, 1.1 to 3.5 km up. Units are km. The sun is marched through it, so shade, thin bright rims and depth all come from the shape.
struct Cl {
 float3 wind; float2 rot(float2 v, float a, float b){ return float2(v.x*a-v.y*b, v.x*b+v.y*a); }
 float cov(Texture3D T, SamplerState S, float3 p){ float w = T.SampleLevel(S, float3(rot(p.xy+wind.xy*.6,.80,.60)/13.0, .37), 0).b*.80+T.SampleLevel(S, float3(rot(p.xy+wind.xy*.6,.35,-.937)/5.3, .71), 0).b*.20; return smoothstep(LO, HI, w); }
 float den(Texture3D T, SamplerState S, float3 p, bool fine){
  float h = (p.z-1.1)/2.4; if (h < 0 || h > 1) return 0; float c = cov(T,S,p); if (c <= .01) return 0; float2 rq = rot(p.xy+wind.xy,.53,.848); float rl = T.SampleLevel(S, float3(rq/2.9,.2), 0).g*.6+T.SampleLevel(S, float3(rq/1.1,.55), 0).g*.4; h = h-(1-rl)*.15*saturate(1-h*2.2); if (h <= 0) return 0;
  float top = lerp(.22, 1, c); float prof = smoothstep(-.02,.16,h)*(1-smoothstep(top*.30, top, h));
  float3 q = p+wind; q.xz = rot(q.xz,.866,.5); q.xy = rot(q.xy,.62,.785); float b = T.SampleLevel(S, q/5.2, 0).r*.72+T.SampleLevel(S, q/1.9+.31, 0).r*.28; float d = saturate((b-(1-prof*lerp(.45,.80,c)))/.30);
  if (fine && d > 0) { float3 q2 = q+wind*.35; float e = T.SampleLevel(S, q2/1.25, 0).g*.50+T.SampleLevel(S, q2/.47+.2, 0).g*.30+T.SampleLevel(S, q2/.19+.6, 0).g*.20; e = 1-e; e = lerp(e, 1-e, saturate(1-h*6)*.5); float er = .78*(1-d*.55); d = saturate((d-e*er)/(1-e*er)); d = pow(d,.75); }
  return d*lerp(.55,1.25,h); }
};
Cl k; k.wind = float3(.013,.006,0)*Time + float3(OFFX,OFFY,0); float3 d = normalize(WP-CP); float el = max(d.z, .02); float3 L = normalize(SunDir); float mu = dot(d,L); float an = acos(clamp(mu,-1,1));
float3 zen = float3(.070,.190,.43), midc = float3(.215,.42,.66), hor = float3(.86,.72,.56); float3 c = lerp(midc, zen, smoothstep(.25,.95,el)); c = lerp(hor, c, smoothstep(-.02,.34,el));
c = lerp(c, float3(1.02,.80,.50), exp(-an/.30)*.62); c += float3(1,.76,.42)*(exp(-an/.13)*.40 + exp(-an/.045)*.8); float3 disc = float3(1,.88,.64)*exp(-an*an/.00016)*8;
float t0 = 1.1/el, t1 = min(3.5/el, t0+7.5); const int N = 72; float ds = (t1-t0)/N; float2 px = Parameters.SvPosition.xy; float j = frac(52.9829189*frac(dot(px+5.588238*(View.StateFrameIndexMod8), float2(.06711056,.00583715))));
float T_ = 1, dist = 0, wsum = 0; float3 S = 0; float g2 = mu;
#define HG(g) ((1-(g)*(g))/pow(max(1+(g)*(g)-2*(g)*g2,1e-3),1.5))
float ph0 = lerp(HG(-.18), HG(.74), .42), ph1 = lerp(HG(-.1), HG(.40), .45), ph2 = 1; ph0 = min(ph0, 3.4);
[loop] for (int n=0;n<N;n++) { float t = t0+(n+j)*ds; float3 p = d*t; float dn = k.den(T,TSampler,p,true); if (dn < .004) continue;
  float tau = 0, a = 0; float st[5] = {.05,.10,.20,.38,.70}; for (int m=0;m<5;m++) { float l = a+st[m]*.5; a += st[m]; tau += k.den(T,TSampler,p+L*l, m<2)*st[m]; } tau *= 15;
  float h = saturate((p.z-1.1)/2.4); float sunE = ph0*exp(-tau)*.62 + ph1*exp(-tau*.42)*.42 + ph2*exp(-tau*.14)*.26; sunE *= lerp(.55,1,1-exp(-dn*9));
  float3 amb = lerp(float3(.40,.40,.62), float3(.58,.68,.92), smoothstep(0,.7,h))*lerp(1,.80,saturate(dn)); amb += float3(.13,.075,.05)*(1-h);
  float3 col = lerp(float3(1.40,1.12,.80), float3(1.70,1.20,.70), pow(saturate(mu),4))*sunE + amb*.50; float s = dn*ds*13; float tr = exp(-s); S += T_*(1-tr)*col; dist += T_*(1-tr)*t; wsum += T_*(1-tr); T_ *= tr; if (T_ < .015) { T_ = 0; break; } }
float al = 1-T_; if (al > .001) { float3 cc = S/al; float lum = dot(cc, float3(.3,.59,.11)); float q = lum*5; float ln = (floor(q)+smoothstep(.15,.85,frac(q)))/5; cc *= lerp(1, ln/max(lum,.01), .28); float far = 1-exp(-max(dist/max(wsum,.001)-2,0)/16); cc = lerp(cc, c, far*.75); S = cc*al; }
c = c*T_ + S; c += disc*T_*T_*T_; return c*Gain;
""".replace("LO, HI", ".44, .80").replace("OFFX", "3.1").replace("OFFY", "7.4")
def sky():
    m = new("M_Sky"); m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT); m.set_editor_property("two_sided", True); m.set_editor_property("is_sky", True)
    vol = ex(m, unreal.MaterialExpressionTextureObjectParameter, -900, 0, parameter_name="CloudVol", texture=T("VT_Cloud"), sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
    c = custom(m, SKY, dict(WP=ex(m, unreal.MaterialExpressionWorldPosition, -900, 0), CP=ex(m, unreal.MaterialExpressionCameraPositionWS, -900, 0), Time=ex(m, unreal.MaterialExpressionTime, -900, 0), T=vol, SunDir=vc(m, "SunDir", (.5273, .4120, .7431, 0)), Gain=sc(m, "Gain", 1)))
    MEL.connect_material_property(c, "", P.MP_EMISSIVE_COLOR); MEL.recompile_material(m); EAL.save_loaded_asset(m); return m
SAND = NOISE+"""
float2 p = WP.xy/100; float rr = length(p); float2 uv = p/6.2; float k = f.n(p*.33)*7.99; float i = floor(k), ff = smoothstep(.25,.75,frac(k)); float2 o1 = float2(f.h(i+.5),f.h(i+3.5)), o2 = float2(f.h(i+1.5),f.h(i+4.5)); float2 dx=ddx(uv), dy=ddy(uv);
float3 c = lerp(Texture2DSampleGrad(D,DSampler,uv+o1,dx,dy).rgb, Texture2DSampleGrad(D,DSampler,uv+o2,dx,dy).rgb, ff); float3 nt = lerp(UnpackNormalMap(Texture2DSampleGrad(NT,NTSampler,uv+o1,dx,dy)), UnpackNormalMap(Texture2DSampleGrad(NT,NTSampler,uv+o2,dx,dy)), ff);
c = lerp(dot(c,.333).xxx*float3(1.18,.98,.76), c, .62); float g1 = f.b(p*.055+3,5), g2 = f.b(p*.21+f.b(p*.08,3)*3,5); c *= lerp(.72,1.16,smoothstep(.28,.66,g1)); c *= lerp(.86,1.06,smoothstep(.35,.6,g2));
// packed earth shows through where feet have worn the sand: gate to gate and round the centre
float ang = atan2(p.y,p.x); float path = exp(-pow(p.y+4*sin(p.x*.06),2)/40)+exp(-pow(p.x+3*sin(p.y*.07),2)/60)*.7+exp(-pow(rr-26-3*sin(ang*3),2)/22)*.8; float worn = smoothstep(.55,.95, saturate(path)*.75+g2*.7-.12); float ck = Texture2DSample(CK,CKSampler,p/9).r*.6+Texture2DSample(CK,CKSampler,p/3.7+.3).r*.4*smoothstep(.45,.6,g1);
float3 earth = float3(.30,.185,.115)*lerp(.75,1.25,g2)*(.7+dot(c,.4)); c = lerp(c, earth, worn*.72); c = lerp(c, c*float3(.34,.26,.26), saturate(ck*1.4)*worn*.85);
// raked arcs left by the arena hands
float rk = sin(rr*9.5+f.b(p*.3,3)*9); float rake = smoothstep(.55,.95,rk)*smoothstep(.50,.62,f.b(p*.07+31,3))*(1-worn); c *= 1-rake*.13;
// old scorch and blood, soaked in unevenly
float sc1 = 0, bl = 0; for (int j=0;j<13;j++){ float a = f.h(float2(j,2.7))*6.283, R = 14+92*sqrt(f.h(float2(j,8.1))); float2 q = p-float2(cos(a),sin(a))*R; float qa = atan2(q.y,q.x); float s = lerp(1.3,3.4,f.h(float2(j,5.5))); float rad = length(q)/s; float ry = f.n(float2(qa*5+j*9, 1.5+rad*.5)); 
 if (j<5) sc1 = max(sc1, smoothstep(1.15,.25,rad*(.65+.8*ry))*(.65+.5*g2)); else { float b = f.b(q*1.3/s+j*7,5); bl = max(bl, smoothstep(.46,.56,b*(1.55-rad*.85))*smoothstep(1.9,.8,rad)); } }
c = lerp(c, float3(.055,.040,.042), saturate(sc1)*.80); c = lerp(c, c*float3(.50,.17,.13), bl*.72);
float cl = f.b(p*2.3+f.n(p*.7)*4,4); c *= 1-.16*smoothstep(.60,.70,cl); c = lerp(c, c*float3(.62,.55,.60), smoothstep(70.5,74.6,rr+g2*2)*.6);
NormalWS = normalize(normalize(VN)+float3(nt.xy,0)*.55+float3(p/max(rr,1),0)*rake*.18); return c;
"""
def sand():
    m = new("M_Sand"); m.set_editor_property("tangent_space_normal", False); ck = tx(m, "Cracks", T("T_Cracks")); ck.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_MASKS)
    c = custom(m, SAND, dict(WP=ex(m, unreal.MaterialExpressionWorldPosition, -900, 0), VN=ex(m, unreal.MaterialExpressionVertexNormalWS, -900, 0), D=tx(m, "Diffuse", T("T_Sand_D")), NT=tx(m, "NormalTex", T("T_Sand_N"), 0, True), CK=ck), extra=[("NormalWS", CT.CMOT_FLOAT3)])
    MEL.connect_material_property(c, "return", P.MP_BASE_COLOR); MEL.connect_material_property(c, "NormalWS", P.MP_NORMAL); MEL.connect_material_property(sc(m, "Rough", 1), "", P.MP_ROUGHNESS); MEL.connect_material_property(sc(m, "Spec", 0), "", P.MP_SPECULAR); fin(m); return m
# stone: calm the grain with distance so the far stands read as clean tiers
i0 = src.index('STONE = """'); STONE = STONE.replace("float3 N = normalize(VN);", "float3 N = normalize(VN); float far = saturate(length(WP-CP)/9000);").replace("saturate(Mask.a*1.25)*InkAmt", "saturate(Mask.a*1.25)*InkAmt*(1-far*.75)").replace("dN*NStr", "dN*NStr*(1-far*.8)").replace("smoothstep(.12, .85, Mask.r)", "smoothstep(.05, .62, Mask.r)")
STONE = STONE.replace("return c;", "return c*Tint.rgb;")
def stone2():
    global I2; import types
    s = src[src.index("def stone():"):src.index("def fin(m):")].replace("I = dict(WP=", "I = dict(CP=ex(m, unreal.MaterialExpressionCameraPositionWS, -900, -800), WP="); s = s.replace('dict(DustCol=', 'dict(Tint=(1,1,1,1), DustCol='); exec(s, globals()); return stone()
W = sys.argv[1:] if False else open(r"C:\BattleOfGods\Art\scripts\_what.txt").read().split()
if "ink" in W: ink()
if "sky" in W: sky()
if "sand" in W: unreal.load_asset("/Game/Colosseum/Meshes/SM_Floor").set_material(0, sand()); EAL.save_asset("/Game/Colosseum/Meshes/SM_Floor")
if "stone" in W: stone2(); inst("MI_Marble", unreal.load_asset(D+"/M_Stone"), dict(EdgeAmt=.35), dict(Tint=(1.0, .93, .82, 1))); inst("MI_Basalt", unreal.load_asset(D+"/M_Stone"), dict(Scale=380, BigMid=.022, Streak=.45, Dust=.85, EdgeAmt=.55, NStr=.5, Bright=1), dict(CavTint=(.42, .34, .46, 1), EdgeAdd=(.035, .028, .028, 1), Tint=(2.1, 1.95, 2.0, 1)))
if "gold" in W: inst("MI_Gold", unreal.load_asset(D+"/M_Gold"), dict(Glow=.03), dict(Umber=(.135,.045,.012,1), Deep=(.34,.15,.026,1), Mid=(.60,.315,.055,1), Hi=(.80,.56,.20,1)))
if "ember" in W: flat("M_Ember", (.05, .02, .01), 1, (3.2, .62, .06))
if "level" in W:
    EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); A = {a.get_actor_label(): a for a in EAS.get_all_level_actors()}
    for n in ("Atmosphere", "Haze"): 
        if n in A: EAS.destroy_actor(A[n])
    A["SkyFill"].light_component.set_editor_property("intensity", 0.0); A["SkyFill"].light_component.set_editor_property("real_time_capture", False); s = A["Sun"].light_component; s.set_editor_property("atmosphere_sun_light", False); s.set_light_color(unreal.LinearColor(1, 1, 1)); s.set_editor_property("intensity", 9.0); A["Sun"].set_actor_rotation(unreal.Rotator(0, -48, 218), False)
    if "SkyDome" not in A: x = EAS.spawn_actor_from_object(unreal.load_asset("/Engine/EngineSky/SM_SkySphere"), unreal.Vector(0, 0, 0)); x.set_actor_label("SkyDome"); x.tags = ["ColKit"]; x.set_folder_path("Colosseum/Light")
    else: x = A["SkyDome"]
    x.static_mesh_component.set_material(0, unreal.load_asset(D+"/M_Sky")); x.static_mesh_component.set_editor_property("cast_shadow", False); x.static_mesh_component.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION); b = x.static_mesh_component.static_mesh.get_bounds().sphere_radius; k = 250000/b; x.set_actor_scale3d(unreal.Vector(k, k, k))
    v = A["Look"]; q = v.settings; w = unreal.WeightedBlendables(); w.set_editor_property("array", [unreal.WeightedBlendable(1.0, unreal.load_asset(D+"/PP_Ink"))]); q.set_editor_property("weighted_blendables", w)
    for kk, vv in dict(auto_exposure_bias=0.0, film_slope=.80, film_toe=.45, film_shoulder=.24, bloom_intensity=.45, bloom_threshold=1.1, color_contrast=unreal.Vector4(1.12,1.12,1.12,1.0), color_saturation=unreal.Vector4(1.14,1.14,1.14,1.0), color_gain_shadows=unreal.Vector4(.94,.95,1.06,1.0), color_gain_highlights=unreal.Vector4(1.06,1.01,.93,1.0)).items(): q.set_editor_property("override_"+kk, True); q.set_editor_property(kk, vv)
    v.settings = q; unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
print("look ok", W)
