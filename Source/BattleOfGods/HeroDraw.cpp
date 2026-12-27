// The second feel: what every spell that hurts looks like while it is being gathered, before its own wind-up. Each one is a different thing done with the hands, and it can be read from across a room.
#include "HeroCast.h"
#include "HeroRules.h"
#include "HeroCharacter.h"
#include "HeroFx.h"
#include "HeroMap.h"
#include "Components/AudioComponent.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "GameFramework/CharacterMovementComponent.h"

namespace
{
	const FVector UpD = FVector::UpVector; float Sd_(float A, float B, float X) { const float T = FMath::Clamp((X - A)/(B - A), 0.f, 1.f); return T*T*(3.f - 2.f*T); } FVector Flat_(const FVector& V) { return FVector(V.X, V.Y, 0).GetSafeNormal(); } FVector Rnd(float a) { return FVector(FMath::Cos(a), FMath::Sin(a), 0); }
	const TCHAR* DrawSay(int32 C) { switch (C) { case CFlame: return TEXT("DrawFlame"); case CQuake: return TEXT("DrawQuake"); case CFist: return TEXT("DrawFist"); case CIce: return TEXT("DrawIce"); case CChain: return TEXT("DrawChain"); case CVolley: return TEXT("DrawVolley"); case CHeaven: return TEXT("DrawHeaven"); case CJudge: return TEXT("DrawJudge"); case CSeek: return TEXT("DrawSeek"); case CComet: return TEXT("DrawComet"); case CBlades: return TEXT("DrawBlades"); case CLash: return TEXT("DrawLash"); case CRecall: return TEXT("DrawRecall"); case CThunder: return TEXT("DrawThunder"); case CChariot: return TEXT("DrawChariot"); case CSerpent: return TEXT("DrawSerpent"); case CWave: return TEXT("DrawWave"); case CBrand: return TEXT("DrawBrand"); case CHands: return TEXT("DrawHands"); case CStar: return TEXT("DrawStar"); case CStatue: return TEXT("DrawStatue"); default: return nullptr; } }
}
void AHeroMagic::DrawStart(FCaster& C)
{
	AHeroCharacter* H = C.H; const FVector P = H->GetActorLocation(), F = Flat_(H->GetControlRotation().Vector()), Sd = UpD ^ F, Ft = Floor(P); const float L = H->DrawL; C.Next = C.Next2 = 0.f; if (const TCHAR* N = DrawSay(C.Cast)) Fx->Say(N, P, 1.f, 1.f, H->GetRootComponent());
	auto r_ = [&](float a, float b) { return R.FRandRange(a, b); }; auto Put = [&](uint8 Mesh, uint8 Pal, const FVector& At, float S) { const int32 k = Fx->Solid(Mesh, Pal, At, FVector(S), 9.f, 3); C.Dw.Add(k); return k; };
	switch (C.Cast)
	{
	case CIce: for (int i = 0; i < 7; i++) { const int32 k = Put(IceShard, PalIce, P + F*150., .01f); C.Pts.Add(FVector(R.FRandRange(-1.f, 1.f), R.FRandRange(-.6f, 1.f), R.FRandRange(-1.f, 1.f)).GetSafeNormal()*R.FRandRange(120.f, 210.f)); Fx->At(k).Q = FRotator(R.FRandRange(-80.f, 80.f), R.FRandRange(0.f, 360.f), 0).Quaternion(); } break;
	case CVolley: for (int i = 0; i < 6; i++) { Put(uint8(Rock1 + i%3), PalStone, Ft, r_(.14f, .24f)); C.Pts.Add(Ft + (F*FMath::Cos(i*1.05f + .4f) + Sd*FMath::Sin(i*1.05f + .4f))*R.FRandRange(90.f, 210.f)); } Fx->Mark(GCrack, PalFire, Ft, 230, L + .5f, L); break;
	case CHands: for (int i = 0; i < 5; i++) Put(uint8(Rock1 + i%3), PalStone, P, .1f); break;
	case CQuake: for (int i = 0; i < 7; i++) { Put(uint8(Rock1 + i%3), PalStone, Ft, r_(.12f, .22f)); C.Pts.Add(Ft + Rnd(i*.9f + .3f)*R.FRandRange(110.f, 280.f)); } Fx->Mark(GCrack, PalFire, Ft + F*50., 150, L + .4f, L*.9f); break;
	case CBlades: Fx->Bloom(PalLight, H->Spot(1), 60, .2f, 5, 5, .1f, .4f, F, .5f); break;
	case CJudge: Fx->Mark(GSun, PalLight, Ft, 170, L + .3f, L*.8f); break;
	case CStatue: Fx->Mark(GSun, PalGold, Ft, 220, L + .4f, L*.9f); Fx->Mark(GWave, PalSand, Ft, 260, .4f); Fx->Dust(Ft, 40, 8, 420, 80, PalSand, .9f, 40); break;
	case CThunder: Fx->Dust(Ft - F*40., 40, 8, 260, 70, PalSand, .7f, 30); break;
	case CComet: Fx->Mark(GCrack, PalFire, Ft, 130, L + .4f, L); break;
	default: break;
	}
}
void AHeroMagic::Drawing(FCaster& C, float Dt)
{
	AHeroCharacter* H = C.H; const float L = FMath::Max(H->DrawL, .05f), t = FMath::Clamp(C.T/L, 0.f, 1.f), e = t*t; const FVector P = H->GetActorLocation(), Look = H->GetControlRotation().Vector(), F = Flat_(Look), Sd = UpD ^ F, Ft = Floor(P), Tip = H->Spot(1), Lh = H->Spot(3), Rh = H->Spot(2); C.Next -= Dt; const bool bTick = C.Next <= 0.f; if (bTick) C.Next = .022f; auto r = [&](float a, float b) { return R.FRandRange(a, b); };
	// something small that starts over there and arrives here just as it goes out
	auto Pull = [&](const FVector& From, const FVector& To, uint8 Pal, uint8 Kind, float S0, float Life, float Bow = 0.f) { FFxBit& b = Fx->Bit(Kind, Pal, From, (To - From)/Life + (UpD ^ (To - From).GetSafeNormal())*Bow, Life, S0, S0*.35f); b.Drag = 0; b.Lift = 0; return &b; };
	auto Thread = [&](const TArray<FVector>& Q, float W, uint8 Pal, float K, float Ag) { TArray<float> Wd; const int32 n = Q.Num(); for (int i = 0; i < n; i++) Wd.Add(W*FMath::Sin(PI*FMath::Clamp((i + .4f)/n, 0.f, 1.f))); Fx->Line(Q, Wd, Pal, K, Ag); };
	switch (C.Cast)
	{
	case CIce:
	{
		// a handful of nothing out in front of him turns white, cracks into splinters, and he drags them back to the point of the spear
		const FVector M = P + F*(170.f - 60.f*Sd_(.45f, 1.f, t)) + UpD*46.; const float Bk = Sd_(.50f, 1.f, t); for (int i = 0; i < C.Dw.Num() && i < C.Pts.Num(); i++) { const float a = Sd_(.02f + i*.06f, .30f + i*.06f, t); const FVector O = C.Pts[i], W = Sd*O.X + F*O.Y*.6 + UpD*O.Z*.8, Q = FMath::Lerp(M + W*(1.25 - .45*a), Tip + W*.10, double(Bk*Bk)); FFxSolid& B = Fx->At(C.Dw[i]); B.P = Q; B.S0 = B.S1 = FVector(FMath::Max(.01f, .62f*a*(1.f - .45f*Bk))); B.Q = FQuat(UpD, Dt*(2.f + 9.f*Bk))*B.Q; if (bTick && a > .2f && i%2 == int32(C.T*50)%2) Fx->Line({ Q, FMath::Lerp(Q, Tip, .5) + UpD*8., Tip }, { 0.f, 1.6f*a, .6f }, PalIce, 1.f, .25f); }
		if (bTick) { for (int k = 0; k < 2; k++) Pull(M + R.VRand()*r(130, 260), FMath::Lerp(M, Tip, double(Bk)), PalIce, 0, r(3, 7), .22f, 60); Fx->Lamp(FMath::Lerp(M, Tip, double(Bk)), PalIce, 6 + 22*t, .1f, 800); } break;
	}
	case CFlame:
		// one long breath: every ember round his feet runs up him into the hand
		for (int k = 0; k < 3; k++) { TArray<FVector> Q; for (int i = 0; i <= 16; i++) { const float s = i/16.f*Sd_(0.f, .6f, t), a = k*2.094f + s*5.f + C.T*9.f; Q.Add(FMath::Lerp(Ft + Rnd(a)*(95.f*(1.f - .6f*s)), Tip, double(FMath::Pow(s, 1.7f))) + UpD*(120.f*s*(1.f - s))); } Thread(Q, 9.f + 7.f*t, PalFire, k ? .5f : 0.f, .25f); }
		if (bTick) { for (int k = 0; k < 2; k++) Pull(Ft + Rnd(r(0, 6.28f))*r(120, 330) + UpD*8., Tip, PalFire, 0, r(4, 9), r(.18f, .30f), 120); FFxBit& b = Fx->Bit(1, PalFire, Tip + R.VRand()*10., UpD*70., .22f, 10 + 16*t, 20 + 34*t); b.Var = 1; b.F1 = 20; Fx->Lamp(Tip, PalFire, 10 + 34*e, .1f, 900); } break;
	case CFist:
		// four sparks close round his hand like fingers; the hand shuts and they go in
		for (int k = 0; k < 4; k++) { const float a = k*1.571f + C.T*(6.f + 9.f*t), d = FMath::Lerp(95.f, 9.f, Sd_(.1f, .95f, t)); const FVector X = (Look ^ UpD).GetSafeNormal(), Y = X ^ Look; TArray<FVector> Q; for (int i = 0; i <= 9; i++) { const float b = a - i*.13f; Q.Add(Rh + (X*FMath::Cos(b) + Y*FMath::Sin(b))*d + Look*(14.f*FMath::Sin(b*2.f))); } Thread(Q, 7.f + 4.f*t, PalGold, 0.f, .15f); }
		if (bTick) { Pull(Rh + R.VRand()*r(90, 190), Rh, PalGold, 0, r(3, 6), .2f, 90); Fx->Lamp(Rh, PalGold, 8 + 40*e, .1f, 900); } if (t > .86f && !C.bShot) { C.bShot = true; Fx->Bloom(PalGold, Rh, 90, .22f, 9, 8, .05f, .7f, Look, 1.f); Fx->Sparks(Rh, UpD, 16, 420, 260, PalGold, 1.2f, .35f); } break;
	case CChain:
		// he drags the point through the air and it catches: crooked lines jump to it from the ground on both sides
		if (bTick) { const float a = r(-1.f, 1.f)*1.4f; const FVector G0 = Ft + (F*FMath::Cos(a) + Sd*FMath::Sin(a))*r(120, 290)*(1.1f - .4f*t); Fx->Zap(G0, Tip, 2.f + 3.6f*t, .09f, PalVolt, 2, .20f); if (int32(C.T*46)%2) Fx->Zap(Tip, Lh, 2.4f + 2.f*t, .07f, PalVolt, 1, .26f); Fx->Sparks(G0, UpD, 2, 260, 80, PalVolt, 1.f, .3f); Fx->Lamp(Tip, PalVolt, 12 + 40*t, .07f, 1100); } H->Volt = FMath::Max(H->Volt, .25f*t); break;
	case CVolley:
		// crumbs of the floor come loose and hang at his knees before the big ones follow
		for (int i = 0; i < C.Dw.Num(); i++) { FFxSolid& B = Fx->At(C.Dw[i]); const float a = Sd_(.05f + .07f*i, .55f + .07f*i, t); B.P = C.Pts[i] + UpD*(4.f + (58.f + 14.f*(i%3))*a + 3.f*FMath::Sin(Clock*19.f + i*2.f)); B.Q = FQuat(FVector(.6, .3, .7).GetSafeNormal(), Dt*4.f*(1.f + i%3))*B.Q; } if (bTick) Fx->Dust(C.Pts[R.RandRange(0, C.Pts.Num() - 1)], 14, 1, 90, 34, PalSand, .5f, 110); H->Shiver = .35f*t; break;
	case CQuake:
		for (int i = 0; i < C.Dw.Num(); i++) { FFxSolid& B = Fx->At(C.Dw[i]); const float a = Sd_(.04f*i, .7f + .04f*i, t); B.P = C.Pts[i] + UpD*(3.f + (26.f + 34.f*(i%3))*a) + Rnd(Clock*70.f + i)*1.6f*t; B.Q = FQuat(FVector(.3, .9, .2).GetSafeNormal(), Dt*3.f)*B.Q; }
		if (bTick) { const float a = r(0, 6.28f); Pull(Ft + Rnd(a)*r(260, 420) + UpD*6., Ft + UpD*14., PalFire, 0, r(3, 6), .3f, 40); if (R.FRand() < .5f) Fx->Dust(Ft + Rnd(a)*r(60, 200), 20, 1, 60, 40, PalSand, .6f, 90); } H->Shiver = .5f*t; Fx->Shake(P, .10f*t, 900); break;
	case CHeaven:
		// light is laid along his arm piece by piece until there is a line as long as he is
		{ const FVector A0 = Rh - Look*40., A1 = Rh + Look*(20.f + 190.f*Sd_(.05f, .95f, t)); TArray<FVector> Q; TArray<float> W; for (int i = 0; i <= 10; i++) { Q.Add(FMath::Lerp(A0, A1, i/10.)); W.Add((2.f + 4.f*t)*(1.f - .7f*i/10.f)); } Fx->Line(Q, W, PalLight, .75f, .1f); if (bTick) { const FVector q = FMath::Lerp(A0, A1, R.FRand()); for (int k = 0; k < 2; k++) Pull(q + R.VRand()*r(80, 170), q, PalLight, 0, r(3, 6), .18f, 0); Fx->Lamp(A1, PalLight, 8 + 26*t, .1f, 900); } } break;
	case CJudge:
		// he turns the spear over his head and a ring of light hangs where it has been
		{ const FVector O = H->Spot(5) + UpD*30.; const float a0 = C.T*15.7f; for (int k = 0; k < 2; k++) { TArray<FVector> Q; for (int i = 0; i <= 16; i++) { const float a = a0 + k*PI - i*.115f; const FVector q = Rnd(a)*(88.f - 1.6f*i); Q.Add(O + q + UpD*(q.X*.22 + 1.9*i*(k ? -1. : 1.))); } Thread(Q, 9.f - 2.f*k, k ? PalGold : PalLight, k ? .5f : 0.f, .12f); } if (bTick) { Pull(O + UpD*r(260, 420) + Rnd(r(0, 6.28f))*r(0, 70), O + Rnd(r(0, 6.28f))*60., PalLight, 0, r(3, 6), .24f); Fx->Lamp(O, PalLight, 8 + 30*t, .1f, 1000); } } break;
	case CSeek:
		// two palms, a gap, and three lights that run round in it faster and faster
		{ const FVector O = (Lh + Tip)*.5 + F*14.; for (int k = 0; k < 3; k++) { const float a = k*2.094f + C.T*(8.f + 22.f*t), d = 8.f + 40.f*FMath::Sin(PI*FMath::Min(t*.62f + .06f, 1.f)); const FVector X = Sd*FMath::Cos(k*1.05f) + UpD*FMath::Sin(k*1.05f), Y = F; TArray<FVector> Q; for (int i = 0; i <= 8; i++) { const float b = a - i*.22f; Q.Add(O + (X*FMath::Cos(b) + Y*FMath::Sin(b))*d); } Thread(Q, 6.5f, PalGold, k ? .4f : 0.f, .1f); } if (bTick) { Fx->Sparks(O + R.VRand()*30., UpD, 1, 130, 90, PalGold, 1.f, .3f); Fx->Lamp(O, PalGold, 8 + 18*t, .1f, 700); } } break;
	case CComet:
		// he goes down on his haunches and the fire climbs his legs
		if (bTick) { for (int k = 0; k < 3; k++) { const float a = r(0, 6.28f), h = 150.f*t*R.FRand(); FFxBit& b = Fx->Bit(1, PalFire, Ft + Rnd(a)*r(20, 44) + UpD*h, UpD*r(120, 260) - Rnd(a)*40., .3f, 16 + 10*t, 40 + 30*t); b.Var = R.RandRange(0, 1); b.F1 = 26; } Pull(Ft + Rnd(r(0, 6.28f))*r(200, 380) + UpD*10., Ft + UpD*30., PalFire, 0, r(4, 8), .24f, 160); Fx->Lamp(Ft + UpD*60., PalFire, 14 + 44*e, .1f, 1100); } H->Shiver = .45f*t; H->Skin(PalFire, .30f*t, .1f); break;
	case CBlades:
		// the edge of the spear is drawn along the rim of his shield, slowly, and it sings
		{ const FVector S = H->Spot(6), q = FMath::Lerp(S - Sd*46., S + Sd*46., double(Sd_(.05f, .95f, t))) + F*18.; Fx->Line({ S - Sd*46. + F*18., (S - Sd*46. + F*18. + q)*.5 + UpD*7., q }, { .4f, 2.6f, 4.8f }, PalLight, .75f, .15f); if (bTick) { Fx->Sparks(q, (Sd + UpD*.8 + F*.3).GetSafeNormal(), 4, 520, 130, PalLight, 1.2f, .32f); Fx->Lamp(q, PalLight, 12 + 16*t, .07f, 700); } } break;
	case CLash:
		// fire runs off the point like honey and piles up in a coil on the floor
		{ const FVector G0 = Ft + F*70. + Sd*36.; const float Dn = Sd_(0.f, .35f, t); TArray<FVector> Q; for (int i = 0; i <= 8; i++) { const float s = i/8.f*Dn; Q.Add(FMath::Lerp(Tip, G0, double(s)) + Sd*(7.f*FMath::Sin(s*7.f + C.T*13.f))); } if (Dn > .95f) { const float Tn = 14.f*Sd_(.3f, 1.f, t); for (int i = 1; i <= 26; i++) { const float a = Tn*i/26.f, d = 10.f + 46.f*i/26.f; Q.Add(G0 + (F*FMath::Cos(a) + Sd*FMath::Sin(a))*d + UpD*(5.f + 14.f*(1.f - i/26.f))); } } TArray<float> W; for (int i = 0; i < Q.Num(); i++) W.Add(4.5f + 5.f*FMath::Sin(PI*(i + 1.f)/(Q.Num() + 1.f))); Fx->Line(Q, W, PalFire, 0.f, .12f); if (bTick) { Fx->Sparks(Q.Last(), UpD, 2, 220, 90, PalFire, 1.f, .4f); Fx->Lamp(G0 + UpD*30., PalFire, 10 + 22*t, .1f, 900); } } break;
	case CRecall:
		// the spear turns over in his hand, a full wheel of it
		{ const FVector Ax = Sd, X = F, Y = UpD; const float a0 = C.T*31.f; for (int k = 0; k < 2; k++) { TArray<FVector> Q; for (int i = 0; i <= 12; i++) { const float a = a0 + k*PI - i*.13f; Q.Add(Rh + (X*FMath::Cos(a) + Y*FMath::Sin(a))*(96.f + 8.f*k)); } Thread(Q, 8.f, k ? PalLight : PalGold, k ? .6f : 0.f, .1f); } if (bTick) Fx->Sparks(Rh + (X*FMath::Cos(a0) + Y*FMath::Sin(a0))*100., (Y*FMath::Cos(a0) - X*FMath::Sin(a0)), 2, 300, 60, PalGold, 1.f, .25f); } break;
	case CThunder:
		// down like a runner on the line; the charge crawls up from his fingers on the floor
		if (bTick) { for (int k = 0; k < 2; k++) { const float a = r(0, 6.28f); Fx->Zap(Ft + Rnd(a)*r(40, 150)*(.4f + t), P + UpD*(-60.f + 110.f*t*R.FRand()) + Rnd(a)*18., 2.f + 2.6f*t, .08f, PalVolt, 1, .24f); } Fx->Lamp(Ft + UpD*40., PalVolt, 10 + 40*t, .07f, 1000); } H->Skin(PalVolt, .10f + .35f*t, .1f); H->Shiver = .5f*t; break;
	case CChariot:
		// behind him two lines of light are ruled along the floor, and between them hooves are already falling
		{ const float Ln = 620.f*Sd_(0.f, .85f, t); for (int s = -1; s < 2; s += 2) { TArray<FVector> Q; TArray<float> W; for (int i = 0; i <= 12; i++) { Q.Add(Floor(Ft - F*(620.f - Ln*i/12.f) + Sd*(78.f*s)) + UpD*5.); W.Add(7.f*(.3f + .7f*i/12.f)); } Fx->Line(Q, W, PalLight, .3f, .12f); } C.Next2 -= Dt; if (C.Next2 <= 0.f) { C.Next2 = .085f; const FVector q = Floor(Ft - F*(600.f - Ln*.9f) + Sd*r(-50, 50)); Fx->Dust(q, 24, 3, 240, 56, PalSand, .7f, 90); Fx->Mark(GWave, PalLight, q, 74, .3f); Fx->Sparks(q, UpD, 5, 330, 120, PalLight, 1.1f, .3f); } if (bTick) Fx->Lamp(Ft - F*(620.f - Ln) + UpD*50., PalLight, 8 + 26*t, .1f, 1200); } break;
	case CSerpent:
		// he writes in the sand with the point: one long bend, and it goes on moving after the spear has passed
		{ TArray<FVector> Q; TArray<float> W; const float Hd = Sd_(0.f, .92f, t); for (int i = 0; i <= 26; i++) { const float s = Hd*i/26.f; Q.Add(Floor(Ft + F*(60.f + 210.f*s) + Sd*(74.f*FMath::Sin(s*7.6f - C.T*4.f)*(.35f + .65f*s))) + UpD*(6.f + 5.f*FMath::Sin(i*.9f + C.T*20.f))); W.Add(4.f + 15.f*FMath::Sin(PI*FMath::Min(1.f, i/26.f*.9f + .08f))); } Fx->Line(Q, W, PalStone, .1f, .12f); if (bTick) { Fx->Dust(Q.Last(), 16, 2, 150, 44, PalSand, .8f, 120); Pull(Q[R.RandRange(0, Q.Num() - 1)] + UpD*r(20, 90), Q.Last(), PalSand, 0, r(3, 5), .25f); } } break;
	case CWave:
		// both arms go down and back, and the water comes up out of the floor behind him to meet them
		for (int k = 0; k < 7; k++) { TArray<FVector> Q; const float u = k/6.f, a = Sd_(.05f*k, .65f + .05f*k, t), Lp = 1.9f*u*a, Hh = 96.f*a; for (int i = 0; i <= 22; i++) { const float s = i/11.f - 1.f, m = FMath::Pow(FMath::Max(0.f, 1.f - s*s), .6f), w = 7.f*FMath::Sin(s*7.f + C.T*11.f + k*1.3f); Q.Add(Floor(Ft) - F*(150. - 44.f*FMath::Sin(Lp)*m + 30.f*(1.f - m) + w*.5f) + Sd*(s*(250.f - 30.f*u)) + UpD*(5.f + (Hh*(1.f - FMath::Cos(Lp*1.25f))*.72f + w*u)*m)); } Thread(Q, (24.f - 10.f*u)*a + 1.f, k == 6 ? PalLight : k%2 ? PalIce : PalBlue, k == 6 ? .6f : k%2 ? .45f : .05f, .14f); } if (bTick) { const float s = r(-1, 1); Fx->Sparks(Ft - F*120. + Sd*(220.f*s) + UpD*(70.f*t), (UpD - F*.2).GetSafeNormal(), 2, 240, 90, PalBlue, 1.2f, .45f); Pull(Ft + F*r(60, 300) + Sd*r(-260, 260) + UpD*8., Ft - F*130. + Sd*r(-160, 160) + UpD*20., PalBlue, 0, r(4, 8), .26f, 60); Fx->Lamp(Ft - F*60. + UpD*70., PalBlue, 8 + 26*t, .1f, 1100); } break;
	case CBrand:
		// he holds the point up to his mouth and blows on it until it is white
		{ const FVector Mo = H->Spot(0) + UpD*70. + F*20.; if (bTick) { for (int k = 0; k < 2; k++) Pull(Mo + R.VRand()*6., Tip + R.VRand()*8., PalFire, 0, r(3, 5), .10f); Fx->Sparks(Tip, (Tip - Mo).GetSafeNormal(), 3, 320, 130, t > .6f ? PalLight : PalFire, 1.1f, .35f); FFxBit& b = Fx->Bit(1, PalFire, Tip, UpD*60., .16f, 8 + 10*t, 16 + 18*t); b.Var = 0; b.F1 = 16; Fx->Lamp(Tip, PalFire, 8 + 40*e, .08f, 800); } } break;
	case CHands:
		// palms pressed together, then pulled apart, with broken stone hanging in the gap
		{ const FVector M = (Lh + Rh)*.5 + F*34. + UpD*26., A = M - Sd*(16.f + 52.f*t), B = M + Sd*(16.f + 52.f*t); for (int i = 0; i < C.Dw.Num(); i++) { FFxSolid& S = Fx->At(C.Dw[i]); const float s = (i + .5f)/C.Dw.Num(), o = Clock*(5.f + i) + i*2.f; S.P = FMath::Lerp(A, B, double(s)) + F*(13.f*FMath::Cos(o)) + UpD*(13.f*FMath::Sin(o)); S.S0 = S.S1 = FVector((.07f + .15f*t)*(1.f + .3f*FMath::Sin(i*2.3f))); S.Q = FQuat(FVector(.4, .2, .9).GetSafeNormal(), Dt*(5.f + i))*S.Q; } if (bTick) { Pull(Ft + Rnd(r(0, 6.28f))*r(110, 260) + UpD*6., FMath::Lerp(A, B, R.FRand()), PalStone, 0, r(6, 12), .26f, 120); Fx->Dust(FMath::Lerp(A, B, R.FRand()), 8, 1, 40, 26, PalSand, .5f, -90); Fx->Dust(Ft + Rnd(r(0, 6.28f))*r(90, 230), 20, 1, 90, 54, PalSand, .7f, 150); } H->Shiver = .3f*t; } break;
	case CStar:
		// he squeezes the air between his hands and everything near leans in
		{ const FVector O = H->Spot(6) + F*26.; for (int k = 0; k < 3; k++) { TArray<FVector> Q; const float Rr = FMath::Lerp(150.f - 24.f*k, 12.f, Sd_(0.f, 1.f, t)); const FVector X = Sd.RotateAngleAxis(k*60.f, F), Y = (X ^ F).GetSafeNormal()*.45 + F*.9; for (int i = 0; i <= 14; i++) { const float a = C.T*(9.f + 14.f*t) + k*2.f - i*.19f; Q.Add(O + (X*FMath::Cos(a) + Y*FMath::Sin(a))*Rr); } Thread(Q, 9.f, k == 1 ? PalLight : PalFire, k == 1 ? .6f : 0.f, .16f); } if (bTick) { for (int k = 0; k < 2; k++) Pull(O + R.VRand()*r(180, 380), O, PalFire, 0, r(3, 7), .24f, 170); Fx->Lamp(O, PalFire, 8 + 36*e, .1f, 1000); } } break;
	case CStatue:
		// down on one knee with the spear in the floor; what he asks for comes down on him from the stands
		{ for (int k = 0; k < 4; k++) { TArray<FVector> Q; const float Hd = 1.f - .92f*Sd_(.06f*k, .8f + .06f*k, t); for (int i = 0; i <= 15; i++) { const float s = i/15.f, h = Hd*330.f + s*150.f, a = k*1.571f + h*.0145f + C.T*2.f; Q.Add(P + Rnd(a)*(34.f + h*.30f) + UpD*(h - 40.f)); } Thread(Q, 11.f - 1.5f*k, k%2 ? PalLight : PalGold, k%2 ? .5f : 0.f, .15f); } if (bTick) { for (int k = 0; k < 2; k++) Pull(P + Rnd(r(0, 6.28f))*r(60, 190) + UpD*r(200, 420), Tip, PalGold, 0, r(4, 8), .26f, 90); Fx->Lamp(P + UpD*120., PalGold, 8 + 36*t, .1f, 1200); } } break;
	default: break;
	}
}
