// The third feel: the spear with an element on it. A tap throws a blast, holding it gathers a beam that is steered, and stone comes as one boulder or as five.
// The sun, winter, the thunderbolt and the mountain: each one gathers, leaves and lands in its own way, and none of them is a coloured ball.
#include "HeroCast.h"
#include "HeroRules.h"
#include "HeroCharacter.h"
#include "HeroHUD.h"
#include "Components/AudioComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"
#include "Materials/MaterialInstanceDynamic.h"

namespace
{
	const FVector Up = FVector::UpVector; constexpr float Wall = 12150.f, TapAt = .13f, Longest = 6.f;
	/** how long it takes until a cast is a beam, how long the beam lasts, how far it reaches, how fast it gets there, how fat it is, how eagerly it follows the eye */
	struct FGod { float Full, Last, Reach, Speed, Rad, Turn; }; const FGod God[4] = { { .95f, 1.20f, 1750.f, 5200.f, 92.f, 6.5f }, { .90f, 1.35f, 4500.f, 7600.f, 46.f, 9.f }, { .85f, .90f, 6000.f, 40000.f, 34.f, 13.f }, { 1.05f, 1.15f, 5200.f, 4400.f, 60.f, 12.f } };
	float Sm(float A, float B, float X) { const float T = FMath::Clamp((X - A)/(B - A), 0.f, 1.f); return T*T*(3.f - 2.f*T); }
	float Out(float t, float k = 3.f) { return 1.f - FMath::Pow(1.f - FMath::Clamp(t, 0.f, 1.f), k); }
	FVector Flat(const FVector& V) { return FVector(V.X, V.Y, 0).GetSafeNormal(1e-4, FVector::ForwardVector); }
	FVector On(const FVector& p, const FVector& a, const FVector& b, float* t = nullptr) { const FVector d = b - a; const float u = FMath::Clamp(float((p - a)|d)/FMath::Max(float(d.SizeSquared()), 1e-3f), 0.f, 1.f); if (t) *t = u; return a + d*u; }
	FVector Core(const AHeroCharacter* H, const FVector& P) { const float h = H->GetCapsuleComponent()->GetScaledCapsuleHalfHeight() - 30.f; const FVector C = H->GetActorLocation(); return FVector(C.X, C.Y, FMath::Clamp(P.Z, C.Z - h, C.Z + h)); }
	float Gap(const AHeroCharacter* H, const FVector& P) { return float(FVector::Dist(Core(H, P), P)) - 30.f; }
	AHeroHUD* Screen(const AHeroCharacter* H) { const APlayerController* PC = H ? Cast<APlayerController>(H->GetController()) : nullptr; return PC ? Cast<AHeroHUD>(PC->GetHUD()) : nullptr; }
	FVector Ring(float a) { return FVector(FMath::Cos(a), FMath::Sin(a), 0); }
	FQuat Along(const FVector& X, const FVector& Z = FVector::UpVector) { return FRotationMatrix::MakeFromXZ(X, Z).ToQuat(); } FQuat Tall(const FVector& Z) { return FRotationMatrix::MakeFromZ(Z).ToQuat(); }
	void Set(FFxSolid& S, const TCHAR* N, float V) { if (S.M) S.M->SetScalarParameterValue(N, V); }
	bool IsSpear(int32 C) { return C > CStatue && C < CastN; }
}
#include "HeroNear.h"

bool AHeroMagic::Gathers(const AHeroCharacter* H) const { const FCaster* C = Man(H); return C && IsSpear(C->Cast) && C->Stage == 0 && !C->bClick; }
float AHeroMagic::Charge(const AHeroCharacter* H) const { const FCaster* C = Man(H); return C && IsSpear(C->Cast) && C->Stage == 0 && !C->bClick ? FMath::Min(1.f, C->T/God[C->Cast - CSun].Full) : 0.f; }
bool AHeroMagic::Charged(const AHeroCharacter* H) const { const FCaster* C = Man(H); return C && IsSpear(C->Cast) && C->Stage == 0 && C->bFull; }
void AHeroMagic::Drop(AHeroCharacter* H)
{
	FCaster* C = Man(H); if (!C || !IsSpear(C->Cast) || C->Stage != 0) return; const int32 e = C->Cast - CSun; const FVector T = H->Spot(1); Fx->Sparks(T, -Up, 14, 240, 200, Book_(C->Cast), 1.1f, .5f); Fx->Bloom(Book_(C->Cast), T, 90, .3f, 7, 6, .1f, .8f); for (int32 g : C->Got) { FFxSolid& B = Fx->At(g); if (C->Cast == CTitan) { B.Mode = 0; B.Age = .01f; B.Life = 1.6f; B.V = R.VRand()*160.; B.W = R.VRand()*5.f; } else Fx->Drop(g); } C->Got.Reset(); const bool bHalf = C->T > .4f; Done(*C); H->Tell(DClick, 2); if (H->Owns()) { H->ElemMax[e] = H->ElemCd[e] = (bHalf ? 1.6f : .7f)*H->Ru().Wait(); }
}
bool AHeroMagic::Locked(const AHeroCharacter* H, FVector& P, float& Who) const { for (const FLock& L : Locks_) if (L.A == H || L.B == H) { P = L.P; Who = L.A == H ? L.U : 1.f - L.U; return true; } return false; }
const AHeroCharacter* AHeroMagic::Beamed(const AHeroCharacter* H, float Rad) const
{
	const FVector P = H->GetActorLocation(); for (const FCaster& C : Men) if (C.H && IsSpear(C.Cast) && C.H->Team != H->Team && C.bBeam && C.Stage == 1 && C.Cast != CTitan) { if (FVector::Dist(On(P, C.From, C.From + C.Dir*God[C.Cast - CSun].Reach), P) < Rad) return C.H; } return nullptr;
}
uint8 AHeroMagic::Book_(int32 C) const { return Spell(C).Pal; }

// ---------------------------------------------------------------- from the press to the last spark
void AHeroMagic::SpearStart(FCaster& C)
{
	AHeroCharacter* H = C.H; static const TCHAR* Sy[4] = { TEXT("FlameWind"), TEXT("IceWind"), TEXT("ChainWind"), TEXT("VolleyRip") }; const int32 e = C.Cast - CSun; C.Stage = 0; C.T = 0.f; C.bClick = C.bFull = C.bBeam = false; C.Next = C.Next2 = 0.f; C.N = 0; C.From = H->Spot(1); C.Dir = H->GetControlRotation().Vector(); H->bBeam = false; H->HoverG = 0.f; H->ActWind = TapAt; Fx->Say(Sy[e], H->GetActorLocation(), .55f, e == 3 ? 1.15f : 1.3f, H->GetRootComponent());
	FFxSwirl& s = Fx->Swirl(Book_(C.Cast), H->Spot(1), 120, 8, e == 3 ? -90.f : -20.f, 6, .22f, 7, 1.2f, 9); s.On = H; s.Where = 1; s.Len = .6f;
}
void AHeroMagic::SpearStep(FCaster& C, float Dt)
{
	AHeroCharacter* H = C.H; const int32 e = C.Cast - CSun;
	if (C.Stage == 0)
	{
		Gathering(C, Dt); if (!H->Far() && !C.bClick && C.T > Longest) Click(H, false); if (C.bClick && C.T >= TapAt) { C.Stage = 1; C.T = 0.f; C.bShot = false; H->HoverG = C.bBeam && C.Cast != CTitan ? .8f : 0.f; H->bBeam = C.bBeam; H->ActGo = 0.f; if (H->Owns()) H->Cool(e, C.bBeam); if (C.Loop.IsValid()) C.Loop->FadeOut(.12f, 0.f); C.Loop = nullptr; SpearGo(C); }
	}
	else if (C.Stage == 1) { if (!C.bBeam ? C.T > (C.Cast == CTitan ? .16f : .10f) : C.Cast == CTitan ? Volley(C, Dt) : Beaming(C, Dt)) { C.Stage = 2; C.T = 0.f; H->ActEnd = true; H->HoverG = 0.f; if (C.Loop.IsValid()) C.Loop->FadeOut(.22f, 0.f); } }
	else { if (C.bBeam && C.Cast != CTitan && C.Wide > .01f) BeamLine(C, Dt); if (C.T >= Spell(C.Cast).Rest) Done(C); }
}
void AHeroMagic::SpearDone(FCaster& C)
{
	for (int32 g : C.Got) Fx->Drop(g); C.Got.Reset(); for (int32 t : C.Ids) Fx->End(t); C.Ids.Reset(); if (C.H) C.H->HoverG = 0.f; for (int32 i = Locks_.Num() - 1; i >= 0; i--) if (Locks_[i].A == C.H || Locks_[i].B == C.H) { if (Locks_[i].Loop.IsValid()) Locks_[i].Loop->FadeOut(.1f, 0.f); Locks_.RemoveAt(i); }
}

// ---------------------------------------------------------------- gathering
void AHeroMagic::Gathering(FCaster& C, float Dt)
{
	AHeroCharacter* H = C.H; const int32 e = C.Cast - CSun; const float t = C.T/God[e].Full; C.From = H->Spot(1); C.Dir = H->GetControlRotation().Vector();
	if (C.T > .30f && !C.bShot) { C.bShot = true; static const TCHAR* Dr[4] = { TEXT("DrawStar"), TEXT("DrawIce"), TEXT("DrawThunder"), TEXT("DrawVolley") }; C.Loop = Fx->Say(Dr[e], H->GetActorLocation(), .95f, 1.f, H->GetRootComponent()); H->HoverG = e == 3 ? 0.f : 1.f; }
	if (t >= 1.f && !C.bFull)
	{
		// it is a beam from here on: everybody can hear that and see it
		C.bFull = true; const uint8 Pal = Book_(C.Cast); const FVector T = C.From, Ft = Floor(H->GetActorLocation()); Fx->Bloom(Pal, T, 300, .4f, 16, 13, .2f, 1.1f); Fx->Bloom(PalLight, T, 150, .24f, 9, 7, .1f, .5f); Fx->Shell(Ball, Pal, T, FVector(.2f), FVector(2.f), .22f); Fx->Sparks(T, Up, 30, 700, 620, Pal, 1.5f, .7f); Fx->Lamp(T, Pal, 130, .3f, 1700); Fx->Mark(GWave, PalSand, Ft, 460, .5f); Fx->Dust(Ft, 60, 10, 620, 100, PalSand, 1.1f, 30); Fx->Say(TEXT("GodReady"), T, .55f, 1.12f); H->KickCam(-14.f); for (AHeroCharacter* O : All) if (O && O->Team != H->Team && !O->bDown && FVector::Dist(O->GetActorLocation(), T) < 3600. && !Hidden(T, O->GetActorLocation() + Up*30.)) if (AHeroHUD* U = Screen(O)) U->Warn(false, 1.6f);
	}
	switch (C.Cast) { case CSun: SunGather(C, Dt, t); break; case CWinter: WinterGather(C, Dt, t); break; case CZeus: ZeusGather(C, Dt, t); break; default: TitanGather(C, Dt, t); break; }
}
/** the sun: light runs out of everything around him and into one point above the spear */
void AHeroMagic::SunGather(FCaster& C, float Dt, float t)
{
	AHeroCharacter* H = C.H; const FVector Tip = H->Spot(1), Ax = (Tip - H->Spot(2)).GetSafeNormal(1e-3, Up), Look = H->GetControlRotation().Vector(); const float g = Sm(.25f, 1.f, t), Sz = .13f*Out(C.T/.14f) + .50f*g, Br = 1.f + .05f*FMath::Sin(Clock*19.f) + (C.bFull ? .06f*FMath::Sin(Clock*7.f) : 0.f); const FVector S = Tip + Ax*double(Sz*84.f); C.Spot = S; C.Wide = Sz;
	if (!C.Got.Num()) { const int32 b = Fx->Shell(Ball, PalFire, S, FVector(.02f), FVector(.02f), 99, 3.f); Fx->At(b).Mode = 3; Fx->At(b).Life = 99; C.Got.Add(b); } { FFxSolid& B = Fx->At(C.Got[0]); B.P = S; B.S0 = B.S1 = FVector(Sz*Br); Set(B, TEXT("Lit"), .25f + .75f*g); }
	const FVector Sd = (Look ^ Up).GetSafeNormal(1e-3, FVector::RightVector); const int32 nB = g > .02f ? 5 : 2; for (int r = 0; r < nB; r++) { TArray<FVector> L; TArray<float> W; const FVector A = (Up + Ring(r*1.3f + Clock*.5f)*.55).GetSafeNormal(), X = (A ^ Look).GetSafeNormal(1e-3, Sd), Y = A ^ X; const float Rr = Sz*100.f*(1.35f + .30f*r)*Br; for (int i = 0; i <= 30; i++) { const float s = i/30.f, a = s*4.9f + Clock*(9.f - r) + r*2.1f; L.Add(S + (X*FMath::Cos(a) + Y*FMath::Sin(a))*Rr*(1.f + .16f*s)); W.Add((r%2 ? 2.2f : 15.f*Sz + 3.f)*FMath::Sin(PI*FMath::Clamp(s, .02f, .98f))); } Fx->Line(L, W, r%3 == 2 ? PalLight : PalFire, r%2 ? 1.f : r%4 ? .5f : 0.f, .08f + .05f*r); }
	// flares that stand up off it and bend back down
	if (g > .1f) for (int r = 0; r < 4; r++) { const float f = FMath::Frac(Clock*1.3f + r*.27f), a = FMath::FloorToFloat(Clock*1.3f + r*.27f)*2.4f + r*1.7f; const FVector D = (Ring(a)*.8 + Up*FMath::Sin(a*1.7f)).GetSafeNormal(), X = (D ^ Look).GetSafeNormal(1e-3, Sd); TArray<FVector> L; TArray<float> W; for (int i = 0; i <= 14; i++) { const float s = i/14.f; L.Add(S + D*double(Sz*96.f + 70.f*Sz*4.f*s*(1.f - s)*FMath::Sin(PI*f)*2.f) + X*double((s - .5f)*Sz*90.f)); W.Add(9.f*Sz*FMath::Sin(PI*s)*(1.f - f)*2.f); } Fx->Line(L, W, PalLight, .5f, f); }
	C.Next -= Dt; if (C.Next <= 0.f) { C.Next = .028f; const int32 n = g > .02f ? 3 : 1; for (int i = 0; i < n; i++) { const float d = R.FRandRange(260.f, 700.f)*(.5f + .7f*g); const FVector Q = S + R.VRand()*d*FVector(1, 1, .7); const float Lf = R.FRandRange(.28f, .46f); FFxBit& b = Fx->Bit(0, i%2 ? PalLight : PalFire, Q, (S - Q)/Lf, Lf, 5.5f, 1.5f); b.Drag = 0.f; b.Lift = 0.f; } Fx->Lamp(S, PalFire, 14.f + 60.f*g, .09f, 700.f + 900.f*g); }
	if (g > .05f && (C.Next2 -= Dt) <= 0.f) { C.Next2 = .24f; FFxSwirl& s = Fx->Swirl(PalFire, S, 430, 12, -120, 0, .42f, 8, .9f, 10); s.Len = .5f; Fx->Dust(Floor(H->GetActorLocation()), 330, 4, -260, 70, PalSand, .8f, 60); Fx->Shake(S, .05f + .06f*g, 1200); } H->Heat = FMath::Max(H->Heat, .16f*g); H->Shiver = .3f*g;
}
/** winter: the air around the spear goes hard, and a crown of ice turns round its point */
void AHeroMagic::WinterGather(FCaster& C, float Dt, float t)
{
	AHeroCharacter* H = C.H; const FVector Tip = H->Spot(1), Look = H->GetControlRotation().Vector(), Ft = Floor(H->GetActorLocation()); const FVector X = (Up ^ Look).GetSafeNormal(1e-3, FVector::RightVector), Y = Look ^ X; const float g = Sm(.25f, 1.f, t); C.Spot = Tip; C.Vib += Dt*(2.f + 7.f*g);
	while (C.Got.Num() < 1 || (C.Got.Num() < 8 && C.T > .26f + C.Got.Num()*.075f)) { const int32 k = C.Got.Num(); const int32 b = Fx->Solid(k ? int32(IceShard) : int32(Ice1), PalIce, Tip, FVector(.01f), 99, 3); C.Got.Add(b); C.Ts.Add(C.T); if (k) { Fx->Sparks(Tip, R.VRand(), 5, 260, 200, PalIce, 1.f, .4f); } }
	for (int i = 0; i < C.Got.Num(); i++) { FFxSolid& B = Fx->At(C.Got[i]); const float u = Out((C.T - C.Ts[i])/.22f, 2.4f); if (!i) { B.P = Tip - Look*18.; B.Q = Tall(Look)*FQuat(Up, C.Vib); B.S0 = B.S1 = FVector(.20f, .20f, .52f + .5f*g)*u; } else { const float a = i*.8976f + C.Vib, Rr = 30.f + 26.f*g; B.P = Tip + (X*FMath::Cos(a) + Y*FMath::Sin(a))*double(Rr + 160.f*(1.f - u)) + Look*(20. + 14.*FMath::Sin(Clock*6.f + i)); B.Q = Tall((Look + (X*FMath::Cos(a) + Y*FMath::Sin(a))*(.35 - .3*g)).GetSafeNormal()); B.S0 = B.S1 = FVector(.42f + .3f*g)*u; } }
	C.Next -= Dt; if (C.Next <= 0.f) { C.Next = .03f; const int32 n = g > .02f ? 3 : 2; for (int i = 0; i < n; i++) { const float a = R.FRand()*6.28f, d = R.FRandRange(120.f, 380.f)*(.6f + .6f*g); const FVector Q = Tip + (X*FMath::Cos(a) + Y*FMath::Sin(a))*d - Look*R.FRandRange(-60.f, 160.f); const float Lf = R.FRandRange(.3f, .5f); FFxBit& b = Fx->Bit(i ? 0 : 2, PalIce, Q, (Tip - Q)/Lf + (Look ^ (Q - Tip).GetSafeNormal())*260., Lf, i ? 5.f : 60.f, i ? 2.f : 16.f); b.Drag = 0.f; b.Lift = 0.f; if (!i) b.Fade = .16f; } Fx->Lamp(Tip, PalIce, 10.f + 34.f*g, .09f, 900); }
	if (g > .02f && (C.Next2 -= Dt) <= 0.f) { C.Next2 = .20f; const float a = R.FRand()*6.28f, d = R.FRandRange(70.f, 240.f); const FVector q = Floor(Ft + Ring(a)*d); const int32 k = Fx->Solid(Ice1 + R.RandRange(0, 2), PalIce, q - Up*4., FVector(.22f, .22f, .30f)*R.FRandRange(.7f, 1.6f), 1.5f, 2); Fx->At(k).Q = FQuat(FVector(-FMath::Sin(a), FMath::Cos(a), 0), .35f)*FQuat(Up, a*3.f); if (C.N++ % 3 == 1) Fx->Mark(GCrack, PalIce, Ft, 190.f + 130.f*g, 1.3f, .2f); } H->Shiver = .2f*g;
}
/** the thunderbolt: he lifts the spear and the sky answers */
void AHeroMagic::ZeusGather(FCaster& C, float Dt, float t)
{
	AHeroCharacter* H = C.H; const FVector Tip = H->Spot(1), P = H->GetActorLocation(); const float g = Sm(.25f, 1.f, t); C.Spot = Tip; C.Next -= Dt; H->Volt = FMath::Max(H->Volt, .18f*g);
	if (C.Next <= 0.f)
	{
		C.Next = .04f; for (int i = 0; i < (g > .3f ? 3 : 2); i++) Fx->Zap(Tip, Tip + R.VRand()*(50.f + 150.f*g), 2.2f + 2.6f*g, .07f, i%2 ? PalLight : PalVolt, 1, .22f); if (g > .1f) { const FVector A = P + Ring(R.FRand()*6.28f)*34. + Up*R.FRandRange(-70.f, 60.f); Fx->Zap(A, A + R.VRand()*60., 2.f + 2.f*g, .07f, PalVolt, 1, .24f); } Fx->Lamp(Tip, PalVolt, 18.f + 70.f*g, .07f, 1200);
	}
	if (C.T > .30f && (C.Next2 -= Dt) <= 0.f)
	{
		// down out of the dark into the point he holds up, again and again, each one thicker
		C.Next2 = C.bFull ? .20f : .13f; const float Top = 1500.f + 900.f*g; const FVector Sky = Tip + Up*Top + FVector(R.FRandRange(-420.f, 420.f), R.FRandRange(-420.f, 420.f), 0); Fx->Zap(Sky, Tip, 6.f + 15.f*g, .11f, PalVolt, 5, .07f); Fx->Zap(Sky, Tip, 3.f + 6.f*g, .15f, PalLight, 0, .05f); Fx->Lamp(Tip + Up*180., PalLight, 60.f + 110.f*g, .1f, 1900); Fx->Say(TEXT("ChainJump"), Tip, .30f + .25f*g, 1.15f + .3f*g); Fx->Shake(Tip, .08f + .10f*g, 1500); const FVector Ft = Floor(P); Fx->Zap(P - Up*50., Ft + Ring(R.FRand()*6.28f)*R.FRandRange(140.f, 330.f), 4.f + 4.f*g, .12f, PalVolt, 2, .16f); Fx->Sparks(Ft, Up, 6, 460, 420, PalVolt, 1.1f, .5f); if (g > .4f) Fx->Mark(GScorch, PalVolt, Ft + Ring(R.FRand()*6.28f)*160., 46, 1.4f, .05f);
	}
	if (g > .02f) { H->Shiver = .45f*g; }
}
/** the mountain: the floor comes to him. One stone for a throw, five for the storm of them */
void AHeroMagic::TitanGather(FCaster& C, float Dt, float t)
{
	AHeroCharacter* H = C.H; const FVector P = H->GetActorLocation(), Look = H->GetControlRotation().Vector(), F = Flat(Look), Sd = Up ^ F, Ft = Floor(P); const float g = Sm(.24f, 1.f, t); C.Spot = P + Up*80. + F*140.;
	auto Rip = [&](int32 i, const FVector& Q) { const int32 b = Fx->Solid(Rock1 + i%3, PalStone, Q - Up*60., FVector(.1f), 99, 3); C.Got.Add(b); C.Pts.Add(Q); C.Ts.Add(C.T); Set(Fx->At(b), TEXT("Heat"), .8f); Fx->Dust(Q, 40, i ? 7 : 4, 420, i ? 100 : 70, PalSand, i ? 1.f : .6f, i ? 220 : 90); Fx->Mark(GCrack, PalFire, Q, i ? 200 : 170, 3.f, .1f); Upheave(Q, i ? 90 : 70, i ? 5 : 4, i ? .42f : .34f, .8f, 1.3f); Fx->Shake(Q, i ? .26f : .16f, 1500); if (i) Fx->Say(TEXT("VolleyRip"), Q, .7f, .84f + .07f*i); };
	if (!C.Got.Num()) Rip(0, Floor(Ft + F*150. + Sd*50.)); for (int i = C.Got.Num(); i < 5 && C.T > .24f + i*.155f; i++) { const float a = i*1.257f; Rip(i, Floor(Ft + (F*FMath::Cos(a) + Sd*FMath::Sin(a))*210.)); }
	const float Turn = C.T*1.9f; for (int i = 0; i < C.Got.Num(); i++)
	{
		FFxSolid& B = Fx->At(C.Got[i]); const float u = Out((C.T - C.Ts[i])/(i ? .42f : .15f), 2.4f), a = i*1.257f + Turn; const FVector Near_ = P + F*118. + Sd*64. + Up*58., Hi = P + (F*FMath::Cos(a) + Sd*FMath::Sin(a))*165. + Up*(238. + 14.*FMath::Sin(Clock*4.f + i*2)); const FVector Go = i ? Hi : FMath::Lerp(Near_, Hi, double(Sm(.26f, .55f, C.T))); B.P = FMath::Lerp(C.Pts[i] - Up*50., Go, double(u)); const float s = i ? (.92f + .07f*(i%3))*u : FMath::Lerp(.35f + 1.05f*Out(C.T/.20f), .98f, Sm(.26f, .55f, C.T)); B.S0 = B.S1 = FVector(FMath::Max(s, .02f)); B.Q = FQuat(FVector(.4, .8, .3).GetSafeNormal(), Dt*(2.f + i*.6f))*B.Q; Set(B, TEXT("Heat"), .45f + .4f*g); if (R.FRand() < Dt*14.f) { FFxBit& b = Fx->Bit(0, PalSand, B.P - Up*30. + R.VRand()*30., FVector(0, 0, -60), .6f, 4.5f, 0); b.Lift = -800; }
	}
	// bits of masonry that fly in and stick to the one he is about to throw
	C.Next -= Dt; if (C.Next <= 0.f) { C.Next = .05f; if (C.T < .30f && C.Got.Num()) { const FVector T = Fx->At(C.Got[0]).P; for (int i = 0; i < 2; i++) { const FVector Q = Floor(T + Ring(R.FRand()*6.28f)*R.FRandRange(120.f, 320.f)); const int32 k = Fx->Solid(i, PalStone, Q, FVector(R.FRandRange(.12f, .3f)), .22f, 0); FFxSolid& B = Fx->At(k); B.V = (T - Q)/.20 + Up*90.; B.W = R.VRand()*12.f; B.bDust = false; } } if (g > .05f) { Fx->Dust(Ft, 260, 3, -120, 90, PalSand, 1.1f, 110); Fx->Shake(Ft, .07f + .05f*g, 1300); } } if (g > .05f && (C.Next2 -= Dt) <= 0.f) { C.Next2 = .5f; Fx->Mark(GCrack, PalFire, Ft, 280.f + 160.f*g, 2.f, .3f); } H->Shiver = .25f*g;
}

// ---------------------------------------------------------------- letting go
void AHeroMagic::SpearGo(FCaster& C)
{
	AHeroCharacter* H = C.H; const FVector P = H->GetActorLocation(), T = H->Spot(1), Ft = Floor(P); const uint8 Pal = Book_(C.Cast), Tm = H->Team; const int32 e = C.Cast - CSun; const FAimAt A = Aim(H, 9000.f, H->bPuppet ? 0.f : 14.f); const FVector D = (A.P - T).GetSafeNormal(1e-3, C.Dir), X = (Up ^ D).GetSafeNormal(1e-3, FVector::RightVector); C.Next = C.Next2 = C.Hit = 0.f; C.N = 0; C.Had.Reset(); C.From = T; C.Dir = D;
	if (C.bBeam)
	{
		C.Len = 40.f; C.Wide = 1.f; C.Dirs.Reset(); C.Ts.Reset(); C.Pts.Reset(); if (C.Cast == CTitan) { Fx->Say(TEXT("QuakeGo"), P, .8f, 1.2f); Fx->Mark(GWave, PalSand, Ft, 620, .5f); Fx->Dust(Ft, 80, 14, 900, 130, PalSand, 1.2f, 60); return; }
		static const TCHAR* S0[4] = { TEXT("SunlashGo"), TEXT("IceGo"), TEXT("ThunderGo"), TEXT("VolleyGo") }; static const TCHAR* S1[4] = { TEXT("FlameGo"), TEXT("HeavenHold"), TEXT("ChainHold"), TEXT("") }; Fx->Say(S0[e], T, 1.f, e == 1 ? .85f : 1.f); C.Loop = Fx->Say(S1[e], P, 1.f, e == 0 ? .78f : e == 1 ? 1.25f : .8f, H->GetRootComponent());
		Fx->Bloom(Pal, T, 420, .4f, 18, 20, .1f, 1.1f, D, .8f); Fx->Bloom(e == 1 ? uint8(PalVolt) : uint8(PalLight), T, 240, .24f, 10, 10, .1f, .6f, D, .6f); Fx->Shell(Ball, e ? Pal : uint8(PalLight), T, FVector(.3f), FVector(2.4f), .2f); Fx->Mark(GCrack, Pal, Ft, 300, 3.f, .06f); Fx->Mark(GWave, PalSand, Ft, 720, .5f); Fx->Dust(Ft, 70, 18, 1300, 140, PalSand, 1.3f, 40); Fx->Sparks(T, D, 40, 1900, 420, Pal, 1.6f, .5f); Fx->Lamp(T + D*80., Pal, 240, .3f, 2400); Fx->Shake(T, .55f, 2600); H->KickCam(-62.f); H->Rush = FMath::Max(H->Rush, .30f); H->Shock(T + D*200., 1.f); if (H->Here()) { static const FLinearColor Fc[4] = { FLinearColor(1.f, .78f, .42f), FLinearColor(.78f, .92f, 1.f), FLinearColor(.80f, .86f, 1.f), FLinearColor(1, .8f, .5f) }; H->Flash(Fc[e], .22f); } if (e == 2) H->InkFlash(.07f); return;
	}
	H->KickCam(-30.f); Fx->Mark(GWave, PalSand, Ft, 340, .4f); Fx->Dust(Ft, 40, 7, 520, 90, PalSand, .9f, 40);
	switch (C.Cast)
	{
	case CSun:
	{
		// a piece of the sun, torn loose
		FShot& S = Shoot(CSun, H, T, D*3500., 30, 14, 1.9f); S.Body = C.Got.Num() ? C.Got[0] : -1; C.Got.Reset(); S.Trail = Fx->Trail(PalFire, 1.9f, .42f, 9, T, D); S.X = X; Fx->Say(TEXT("StarGo"), T, .95f, 1.25f); Fx->Bloom(PalFire, T, 260, .34f, 13, 15, .1f, 1.2f, D, .75f); Fx->Bloom(PalLight, T, 130, .2f, 7, 7, .1f, .5f, D, .5f); Fx->Sparks(T, D, 26, 1500, 380, PalFire, 1.5f, .5f); Fx->Lamp(T + D*40., PalFire, 110, .2f, 1400); Fx->Fire(T + D*50., 70, .4f); break;
	}
	case CWinter:
	{
		FShot& S = Shoot(CWinter, H, T, D*5000., 26, 12, 1.5f); for (int32 i = 1; i < C.Got.Num(); i++) Fx->Drop(C.Got[i]); S.Body = C.Got.Num() ? C.Got[0] : -1; C.Got.Reset(); S.Trail = Fx->Trail(PalIce, 1.2f, .40f, 9, T, D); S.X = X; S.To = T; Fx->Say(TEXT("IceThrow"), T, 1.f, .82f); Fx->Say(TEXT("IceGo"), T, .7f, 1.2f); Fx->Bloom(PalIce, T, 240, .34f, 13, 13, .1f, .7f, D, .7f); Fx->Sparks(T, D, 24, 1500, 300, PalIce, 1.4f, .45f); Fx->Dust(T, 14, 5, 240, 80, PalLight, .7f, 10); Fx->Lamp(T + D*40., PalIce, 80, .2f, 1300); break;
	}
	case CZeus:
	{
		// there and back before anybody has moved: a crooked bar of light, and then the sky's own answer on the same spot
		FVector E = A.P; float Wt = 0.f; int32 Wi = -1; if (FVector::Dist(T, E) > 6000.) E = T + D*6000.; AHeroCharacter* W = A.Who; if (Walled(T, E, &Wt, &Wi)) { E = FMath::Lerp(T, E, double(Wt)); W = nullptr; Struck(Wi, 3.f, E, D, CZeus, H); } const FVector Tp = T; for (int i = 0; i < 6; i++) After(i*.032f, [this, Tp, E, i] { Fx->Zap(Tp, E, 44.f*(1.f - .13f*i), .12f, PalVolt, i < 2 ? 9 : 4, .06f); Fx->Zap(Tp, E, 20.f*(1.f - .12f*i), .10f, PalLight, 0, .045f); if (i < 3) for (int k = 1; k < 4; k++) Fx->Lamp(FMath::Lerp(Tp, E, k*.25), PalVolt, 90, .07f, 1500); });
		Fx->Say(TEXT("ChainGo"), T, 1.f, .9f); Fx->Lamp(T, PalLight, 120, .14f, 1500); Fx->Lamp(E, PalVolt, 160, .2f, 1900); Fx->Lamp((T + E)*.5, PalVolt, 90, .14f, 1900); Fx->Bloom(PalVolt, E, 210, .3f, 12, 11, .3f, 1.2f); Fx->Sparks(E, -D + Up*.4, 30, 1100, 620, PalVolt, 1.3f, .55f); H->Flash(FLinearColor(.72f, .84f, 1.f), .18f); Fx->Shake(E, .3f, 2200);
		for (AHeroCharacter* O : TArray<AHeroCharacter*>(All)) if (O && O->Team != Tm && !O->bDown && (O == W || Gap(O, On(O->GetActorLocation(), T, E)) < 34.f)) { FHeroHit Q; Q.Damage = 8; Q.From = T; Q.Push = D*160.; Q.Stun = .25f; Q.ShieldCost = 40; Q.Cast = CZeus; Q.By = H; Q.Pal = PalVolt; if (Strike(O, Q) == 2) { O->Volt = 1.f; O->Ln.Neg = .6f; O->Skin(PalVolt, .9f, .4f); } W = O; } TWeakObjectPtr<AHeroCharacter> Hw = H; const FVector Sk = W ? W->GetActorLocation() : E; After(.24f, [this, Hw, Sk, Pal] { if (Hw.IsValid()) SkyBolt(Hw.Get(), Sk, Pal); }); break;
	}
	default:
	{
		// the whole of his weight behind one stone
		const FVector S0 = C.Got.Num() ? Fx->At(C.Got[0]).P : T; FVector V = (Aim(H, 9000.f, 30.f).P - S0).GetSafeNormal(1e-3, D)*3000.; FShot& S = Shoot(CTitan, H, S0, V + Up*120., 60, 16, 2.6f); S.Grav = 620; S.Body = C.Got.Num() ? C.Got[0] : -1; for (int32 i = 1; i < C.Got.Num(); i++) Fx->Drop(C.Got[i]); C.Got.Reset(); S.Trail = Fx->Trail(PalSand, 1.5f, .34f, 7, S0, V); S.X = X; if (S.Body >= 0) { FFxSolid& B = Fx->At(S.Body); B.S0 = B.S1 = FVector(1.95f); Set(B, TEXT("Heat"), .9f); } Fx->Say(TEXT("VolleyGo"), S0, 1.f, .78f); Fx->Say(TEXT("FistGo"), S0, .8f, .8f); Fx->Bloom(PalSand, S0 - D*60., 300, .3f, 11, 15, .1f, .5f, -D, .9f); Fx->Dust(Floor(S0), 60, 6, 760, 90, PalSand, .8f, 20); Fx->Sparks(S0, D, 22, 1100, 420, PalFire, 1.5f, .6f); Chunks(S0, 6, 60, 420, 260, .24f, .7f); Fx->Shake(S0, .45f, 1900); H->KickCam(-26.f); break;
	}
	}
}

// ---------------------------------------------------------------- on the way
void AHeroMagic::SpearShot(FShot& S, float Dt)
{
	const FVector D = S.V.GetSafeNormal(), P = S.P; const float Sp = float(S.V.Size()); if (FBarrow::bBowls && (S.Cast == CSun || S.Cast == CWinter)) if (AHeroState* St = AHeroState::Get(this)) St->Fan(S.Cast == CSun ? KFire : KFrost, P, 30.f); if (S.Body < 0) return; FFxSolid& B = Fx->At(S.Body);
	if (S.Cast == CSun)
	{
		const float Sz = FMath::Lerp(.16f, .44f, Out(S.Age/.18f))*(1.f + .07f*FMath::Sin(Clock*31.f)); B.P = P + S.V*Dt; B.S0 = B.S1 = FVector(Sz); Set(B, TEXT("Lit"), .8f); const FVector X = S.X, Y = D ^ X, C = B.P;
		for (int r = 0; r < 4; r++) { TArray<FVector> L; TArray<float> W; for (int i = 0; i <= 22; i++) { const float s = i/22.f, a = s*5.f - Clock*(17.f - 2.f*r) + r*1.57f, Rr = Sz*100.f*(1.25f + .5f*s); L.Add(C - D*double(s*(210.f + 60.f*r)) + (X*FMath::Cos(a) + Y*FMath::Sin(a))*Rr*(1.f - .55f*s)); W.Add((r%2 ? 3.f : 26.f*Sz + 6.f)*(1.f - s)*FMath::Min(1.f, s*6.f + .3f)); } Fx->Line(L, W, r == 3 ? PalLight : PalFire, r%2 ? 1.f : .5f*(r/2), .08f + .06f*r); }
		S.Seed += Dt; if (R.FRand() < Dt*70.f) { FFxBit& b = Fx->Bit(1, PalFire, C - D*50. + R.VRand()*26., S.V*.15 + R.VRand()*120., R.FRandRange(.25f, .42f), 46, 100); b.Var = R.RandRange(0, 1); b.F0 = 3; b.F1 = 26; b.Heat = .5f; } if (R.FRand() < Dt*60.f) Fx->Sparks(C, -D, 2, 420, 260, PalFire, 1.3f, .6f);
		// what it passes over glows and runs
		S.Froze += Sp*Dt; if (S.Froze > 150.f) { S.Froze = 0.f; const FVector g = Floor(C); if (C.Z - g.Z < 330.) { Fx->Mark(GScorch, PalFire, g, 74, 2.4f, .05f); Fx->Mark(GCrack, PalFire, g, 105, 2.6f, .08f); FFxBit& b = Fx->Bit(1, PalFire, g + Up*30., Up*70., .55f, 44, 92); b.Var = 3; b.F0 = R.FRand()*20.f; b.F1 = b.F0 + 26; b.Turn = 0; } Fx->Lamp(C, PalFire, 46, .16f, 1100); } return;
	}
	if (S.Cast == CWinter)
	{
		B.P = P + S.V*Dt - D*40.; const float g = Out(S.Age/.10f); B.S0 = B.S1 = FVector(.34f + .20f*g, .34f + .20f*g, .9f + 1.25f*g); B.Q = Tall(D)*FQuat(Up, S.Age*16.f); Fx->Dart(B.P + D*140., D, 330.f, 26.f, PalLight); if (R.FRand() < Dt*80.f) Fx->Sparks(B.P, -D, 2, 420, 240, PalIce, 1.2f, .5f); if (R.FRand() < Dt*40.f) Fx->Bit(2, PalLight, B.P, S.V*.08 + R.VRand()*60., .8f, 40, 150).Fade = .14f;
		// and the floor under it stands up: a row of teeth that runs after the lance
		S.Froze += Sp*Dt; while (S.Froze > 92.f)
		{
			S.Froze -= 92.f; const FVector Q = FVector(P.X, P.Y, P.Z) - D*double(S.Froze); if (FVector::Dist(Q, S.To) < 150.) continue; const FVector g0 = Floor(Q); const float High = float(Q.Z - g0.Z); if (High > 420.f || (FBarrow::bOn && (!FBarrow::Walk(g0) || FBarrow::Pit(g0)))) continue; const int32 n = S.Beat++; const float Sd = n%2 ? 1.f : -1.f, Tall_ = R.FRandRange(.95f, 1.45f)*FMath::Min(1.6f, .62f + .10f*n), Gap_ = 58.f + 5.f*FMath::Min(n, 14); const FVector Fl = Flat(D), Xs = Up ^ Fl; const float Dly = .035f + .02f*R.FRand(); const uint8 Tm = S.Team; AHeroCharacter* By = S.By; const bool bLast = n%3 == 0;
			for (int k = 0; k < 2; k++) { const FVector q = g0 + Xs*double(Sd*(k ? Gap_ + 52.f : Gap_)*R.FRandRange(.85f, 1.15f)) + Fl*R.FRandRange(-30.f, 30.f); const float s = Tall_*(k ? .55f : 1.f); const int32 b = Fx->Solid(Ice1 + R.RandRange(0, 2), PalIce, q - Up*14., FVector(s*.62f, s*.62f, s*1.25f), R.FRandRange(1.0f, 1.5f), 2); FFxSolid& I = Fx->At(b); I.Delay = Dly + k*.03f; I.Q = FQuat(Xs, .34f + .2f*R.FRand())*FQuat(Fl, -Sd*(k ? .74f : .46f))*FQuat(Up, R.FRand()*6.f); }
			After(Dly, [this, g0, Tm, By, Fl, bLast] { Fx->Dust(g0, 20, 2, 260, 80, PalIce, .6f, 150); Fx->Sparks(g0 + Up*40., Up + Fl*.6, 5, 520, 260, PalIce, 1.2f, .5f); if (bLast) { Fx->Mark(GCrack, PalIce, g0, 170, 2.6f, .06f); Fx->Say(TEXT("IceGo"), g0, .4f, 1.45f); Fx->Shake(g0, .10f, 900); } if (By && IsValid(By)) Near(g0 + Up*70., 118.f, Tm, [&](AHeroCharacter* O) { if (Clock - O->ChillAt < .5f) return; O->ChillAt = Clock; FHeroHit Q; Q.Damage = 5; Q.From = g0 - Fl*80.; Q.Push = Fl*140. + Up*160.; Q.ShieldCost = 14; Q.Cast = CWinter; Q.bCast = false; Q.By = By; Q.Pal = PalIce; Strike(O, Q); }); });
		} if (R.FRand() < Dt*22.f) Fx->Lamp(B.P, PalIce, 40, .12f, 1100); return;
	}
	// ---- the boulder. Once it is down it rolls, and the floor breaks under it
	const float Rr = S.Beat == 1 ? 46.f : 78.f; const FVector Ax = (Up ^ Flat(S.V)).GetSafeNormal(1e-3, FVector::RightVector); B.P = P + S.V*Dt; B.Q = FQuat(Ax, Sp*Dt/Rr*(S.bBack ? 1.f : .45f))*B.Q; Set(B, TEXT("Heat"), .7f + .2f*FMath::Sin(Clock*9.f)); Fx->Horn([&](float d) { return B.P - D*double(d - 40.f); }, 230.f, Rr*.9f, Rr*.25f, .15f, .5f, PalSand, [](FVector&) {});
	if (S.bBack)
	{
		const float Gz = float(Floor(B.P).Z); S.V *= FMath::Exp(-.42f*Dt); if (B.P.Z - Gz > Rr + 90.f) { S.bBack = false; S.Grav = 900.f; S.V.Z = 0.f; } else { S.P.Z = Gz + Rr*.86f; B.P.Z = S.P.Z; S.V.Z = 0.f; }
		S.Froze += Sp*Dt; if (S.Froze > 120.f) { S.Froze = 0.f; const FVector g = Floor(B.P), Fl = Flat(S.V), Xs = Up ^ Fl; Fx->Mark(GCrack, PalFire, g, 130, 3.4f, .06f); Fx->Dust(g - Fl*40., 40, 4, 320, 120, PalSand, 1.1f, 130); Fx->Sparks(g, Up - Fl*.4, 6, 620, 300, PalFire, 1.3f, .5f); for (int s = -1; s <= 1; s += 2) { const float z = R.FRandRange(.34f, .6f); const int32 k = Fx->Solid(Slab1 + R.RandRange(0, 2), PalStone, g + Xs*double(s*R.FRandRange(70.f, 105.f)), FVector(z), 1.6f, 1); FFxSolid& I = Fx->At(k); I.High = R.FRandRange(4.f, 24.f); I.Q = FQuat(Up, FMath::Atan2(Fl.Y, Fl.X) + R.FRandRange(-.3f, .3f)); I.W = Fl*double(-s)*R.FRandRange(.4f, .8f); I.Heat = .7f; } Fx->Say(TEXT("RockLand"), g, .5f, .8f); Fx->Shake(g, .22f, 1700); } if (Sp < 900.f || S.Age > S.Life - .05f) { SpearLand(S, nullptr, Up); }
	}
	else if (R.FRand() < Dt*30.f) { FFxBit& b = Fx->Bit(0, PalSand, B.P + R.VRand()*Rr*.7, S.V*.2, .6f, 6, 0); b.Lift = -900; }
}

// ---------------------------------------------------------------- and where it ends
void AHeroMagic::SpearLand(FShot& S_, AHeroCharacter* Who, const FVector& N)
{
	if (S_.bDead) return; const FVector D = S_.V.GetSafeNormal();
	if (S_.Cast == CTitan && S_.Beat != 1 && !Who && !S_.bBack && N.Z > .55 && S_.V.Size2D() > 1300. && S_.Age < 1.7f)
	{
		// it comes down and goes on
		S_.bBack = true; S_.Grav = 0.f; S_.V = Flat(S_.V)*S_.V.Size2D()*.96; S_.Life = FMath::Min(S_.Life, S_.Age + 1.25f); S_.Froze = 999.f; S_.P.Z += 20.; const FVector g = Floor(S_.P); Fx->Say(TEXT("RockHit"), g, 1.f, .7f); Fx->Mark(GCrack, PalFire, g, 330, 4.f, .06f); Fx->Mark(GWave, PalSand, g, 520, .5f); Fx->Dust(g, 60, 12, 900, 140, PalSand, 1.3f, 90); Fx->Shake(g, .5f, 2400); Upheave(g, 130, 6, .6f, .8f, 1.8f); return;
	}
	if (S_.Cast == CTitan && S_.bBack && !Who && N.Z > .55 && S_.V.Size2D() > 900. && S_.Age < S_.Life - .06f) { S_.P.Z += 26.; return; }
	S_.bDead = true; const FShot S = S_; Fx->End(S.Trail); Fx->End(S.Trail2); if (S.Body >= 0) Fx->Drop(S.Body); const FVector P = S.P;
	if (S.Cast == CSun) { FHeroHit Q; Q.Damage = S.Dmg; Q.From = P - D*70.; Q.Push = D*260. + Up*120.; Q.ShieldCost = 50; Q.Burn = 1.3f; Q.bHeavy = true; Q.Cast = CSun; Q.By = S.By; Q.Pal = PalFire; const int32 q = Who ? Strike(Who, Q) : 0; if (q == 1 && Who->bPerfect) return; const int32 b = Fx->Shell(Ball, PalFire, P + N*24., FVector(.50f), FVector(.07f), .13f, 3.f); Set(Fx->At(b), TEXT("Lit"), 1.f); Fx->Swirl(PalFire, P + N*24., 420, 10, -60, 0, .15f, 10, .8f, 13).Len = .6f; Fx->Lamp(P, PalFire, 60, .12f, 900); AHeroCharacter* By = S.By; const uint8 Tm = S.Team; TWeakObjectPtr<AHeroCharacter> Wh = Who; const FVector At = P + N*30.; After(.12f, [this, By, Tm, At, Wh] { Nova(IsValid(By) ? By : nullptr, Tm, At, Wh.Get(), 1.f); }); return; }
	if (S.Cast == CWinter) { FHeroHit Q; Q.Damage = S.Dmg; Q.From = P - D*70.; Q.Push = D*420. + Up*60.; Q.ShieldCost = 50; Q.bHeavy = true; Q.Cast = CWinter; Q.By = S.By; Q.Pal = PalIce; if (Who && (Who->bThrown || Who->GetCharacterMovement()->IsFalling())) Q.Freeze = .9f; const int32 q = Who ? Strike(Who, Q) : 0; if (q == 1 && Who->bPerfect) return; Frost(S.By, S.Team, P, D, Who); return; }
	if (S.Cast == CTitan) { const bool bBig = S.Beat != 1; FHeroHit Q; Q.Damage = S.Dmg; Q.From = P - D*90.; Q.Push = Flat(D)*(bBig ? 520. : 300.) + Up*(bBig || S.X.Z > 1.5 ? 690. : 170.); Q.ShieldCost = bBig ? 60 : 34; Q.bHeavy = true; Q.Cast = CTitan; Q.By = S.By; Q.Pal = PalStone; const int32 q = Who ? Strike(Who, Q) : 0; if (q == 1 && Who->bPerfect) return; if (S.Froze > 0.f && S.Froze < 2.f && !S.bBack && bBig) Frost(S.By, S.Team, P, D, Who); Rock(S.By, S.Team, P, N, Who, bBig ? 1.f : .55f); }
}
/** the piece of sun gives everything back at once */
void AHeroMagic::Nova(AHeroCharacter* By, uint8 Team, const FVector& P, AHeroCharacter* Who, float Big)
{
	const FVector G0 = Floor(P); const bool bLow = P.Z - G0.Z < 300.; const float k = Big; Fx->Say(TEXT("StarBurst"), P, 1.f, 1.35f - .25f*k); Fx->Say(TEXT("SunlashHit"), P, .8f, .9f); Fx->Shell(Ball, PalLight, P, FVector(.25f), FVector(3.0f*k), .20f); Fx->Shell(Ball, PalFire, P, FVector(.3f), FVector(4.6f*k), .34f); Fx->Bloom(PalFire, P, 680*k, .6f, 24, 30*k, .5f, .8f); Fx->Bloom(PalLight, P, 420*k, .3f, 14, 14*k, .3f, .4f); Fx->Fire(P, 215*k, .85f); for (int i = 0; i < 5; i++) Fx->Fire(P + Ring(i*1.257f + .4f)*150.*k + Up*R.FRandRange(-20.f, 110.f), 120*k, .75f); Fx->Sparks(P, Up*.6, 80, 1700, 1300, PalFire, 1.9f, 1.f); Fx->Lamp(P + Up*40., PalFire, 330*k, .45f, 2900); Fx->Lamp(P, PalLight, 220*k, .12f, 2600); Fx->Shake(P, .75f*k, 4000);
	// arcs of it that fall back down
	for (int i = 0; i < 6; i++) { const float a = i*1.047f + R.FRand(); const FVector O = Ring(a); const float L = R.FRandRange(260.f, 480.f)*k, Hh = R.FRandRange(180.f, 420.f)*k; for (int f = 0; f < 9; f++) After(f*.034f, [this, P, O, L, Hh, f] { TArray<FVector> Q; TArray<float> W; const float u = (f + 1)/9.f; for (int j = 0; j <= 14; j++) { const float s = FMath::Max(0.f, u*1.25f - .42f + .42f*j/14.f); const float c = FMath::Min(s, 1.f); Q.Add(P + O*double(L*c) + Up*double(Hh*4.f*c*(1.f - c)*.9f)); W.Add(24.f*FMath::Sin(PI*(j + .5f)/15.f)*(1.f - u*.7f)); } Fx->Line(Q, W, f%2 ? PalFire : PalLight, .5f, .1f + .75f*u); }); }
	if (bLow) { Fx->Mark(GSun, PalFire, G0, 420*k, 1.2f); Fx->Mark(GCrack, PalFire, G0, 430*k, 5.f, .06f); Fx->Mark(GScorch, PalFire, G0, 300*k, 6.f, .05f); Fx->Mark(GWave, PalFire, G0, 760*k, .5f); Fx->Dust(G0, 80, 20, 1700, 170, PalSand, 1.5f, 90); Chunks(G0, 10, 90, 700, 900, .30f*k, 1.f); if (By) for (int i = 0; i < 3; i++) Burn(By, G0 + Ring(i*2.1f + .5f)*150.*k, 90, 2.6f); }
	React(KFire, By, P, 300*k); for (AHeroCharacter* O : All) if (O && O->Here() && FVector::Dist(O->GetActorLocation(), P) < 900.) { O->Shock(P, 1.1f*k); O->Heat = FMath::Max(O->Heat, .5f); } if (!By) return; int32 Hits = 0; Near(P, 400.f*k, Team, [&](AHeroCharacter* O) { if (O == Who && O->Clock_() - O->PerfectAt < .5f) return; FHeroHit Q; Q.Damage = O == Who ? 5.f : 9.f; Q.From = P; Q.Push = Flat(O->GetActorLocation() - P)*560. + Up*250.; Q.ShieldCost = 24; Q.Burn = 1.2f; Q.bHeavy = O != Who; Q.Cast = CSun; Q.bCast = false; Q.By = By; Q.Pal = PalFire; if (Strike(O, Q) == 2) Hits++; }); if (Hits && By->Here()) HitStop(.05f);
}
/** a flower of ice, all of it points */
void AHeroMagic::Frost(AHeroCharacter* By, uint8 Team, const FVector& P, const FVector& D, AHeroCharacter* Who)
{
	const FVector G0 = Floor(P); const bool bLow = P.Z - G0.Z < 260.; const FVector C = bLow ? FVector(P.X, P.Y, G0.Z + 8.) : P; for (int i = 0; i < 22; i++) { const float a = i*2.399f, z = bLow ? .34f + .62f*FMath::Frac(i*.618f) : 1.f - 2.f*(i + .5f)/15.f; const float Rr = FMath::Sqrt(FMath::Max(0.f, 1.f - z*z)); const FVector O = (Ring(a)*double(Rr) + Up*double(z) + Flat(D)*.45).GetSafeNormal(); const float s = R.FRandRange(1.0f, 2.3f)*(1.f + .55f*z*z); const int32 k = Fx->Solid(Ice1 + i%3, PalIce, C - O*18., FVector(s*.5f, s*.5f, s*1.25f), R.FRandRange(1.3f, 1.8f), 2); FFxSolid& B = Fx->At(k); B.Q = Tall(O)*FQuat(Up, a); B.Delay = .012f*i; }
	Fx->Say(TEXT("IceBreak"), P, 1.f, .8f); Fx->Say(TEXT("IceGo"), P, .9f, .9f); Fx->Bloom(PalIce, P, 560, .5f, 20, 20, .5f, .5f); Fx->Bloom(PalVolt, P, 300, .26f, 10, 9, .3f, .3f); Fx->Shell(Ball, PalIce, P, FVector(.2f), FVector(2.7f), .24f); Fx->Sparks(P, Up, 60, 1100, 900, PalIce, 1.7f, .9f); Fx->Dust(P, 40, 9, 820, 150, PalIce, 1.1f, 40); Fx->Lamp(P, PalIce, 170, .35f, 2000); Fx->Shake(P, .5f, 2600); if (bLow) { Fx->Mark(GFrost, PalIce, G0, 250, 3.f, .12f); Fx->Mark(GCrack, PalIce, G0, 400, 3.4f, .06f); Fx->Mark(GWave, PalIce, G0, 620, .4f); } React(KFrost, By, P, 260);
	if (By && IsValid(By)) Near(P, 250.f, Team, [&](AHeroCharacter* O) { if (O == Who) return; FHeroHit Q; Q.Damage = 7; Q.From = P; Q.Push = Flat(O->GetActorLocation() - P)*300. + Up*120.; Q.ShieldCost = 20; Q.Cast = CWinter; Q.bCast = false; Q.By = By; Q.Pal = PalIce; Strike(O, Q); });
}
/** and the sky answers */
void AHeroMagic::SkyBolt(AHeroCharacter* By, const FVector& P0, uint8 Pal)
{
	const FVector G0 = Floor(P0); const bool bLow = P0.Z < G0.Z + 330.; const FVector P = bLow ? G0 : P0; const uint8 Tm = By->Team; const FVector Sky = P + Up*3000. + FVector(R.FRandRange(-260.f, 260.f), R.FRandRange(-260.f, 260.f), 0); Fx->Say(TEXT("J4Go"), P, 1.f, .84f); Fx->Say(TEXT("ThunderGo"), P, .7f, 1.1f);
	for (int i = 0; i < 6; i++) After(i*.036f, [this, Sky, P, i] { const FVector J = R.VRand()*(i ? 90. : 0.); Fx->Zap(Sky + J*3., P + FVector(J.X, J.Y, 0)*.5, 48.f*(1.f - .13f*i), .15f, i%2 ? PalLight : PalVolt, i < 2 ? 8 : 4, .06f); if (i < 3) Fx->Lamp(P + Up*170., PalLight, 300 - 70*i, .13f, 2900); });
	Fx->Shell(Tube, PalLight, P - Up*20., FVector(.8f, .8f, 30), FVector(.06f, .06f, 30), .22f, 2.f); Fx->Shell(Ball, PalVolt, P, FVector(.3f), FVector(3.4f, 3.4f, 2.2f), .24f); Fx->Bloom(PalVolt, P + Up*14., 520, .45f, 20, 20, .5f, 1.1f); Fx->Sparks(P + Up*20., Up, 70, 1900, 950, PalVolt, 1.7f, .8f); if (bLow) { Fx->Mark(GCrack, PalVolt, P, 390, 4.f, .05f); Fx->Mark(GScorch, PalVolt, P, 230, 5.f, .04f); Fx->Mark(GWave, PalSand, P, 620, .5f); Fx->Dust(P, 60, 16, 1300, 150, PalSand, 1.4f, 160); Chunks(P, 7, 50, 460, 900, .26f, .4f); for (int i = 0; i < 6; i++) { const float a = i*1.047f + R.FRand(); Fx->Zap(P + Up*6., P + Ring(a)*R.FRandRange(230.f, 430.f) + Up*10., 7.f, .24f, PalVolt, 3, .16f); } } Fx->Shake(P, .7f, 3200); React(KStorm, By, P, 230.f);
	int32 Hits = 0; Near(P + Up*60., 235.f, Tm, [&](AHeroCharacter* O) { FHeroHit Q; Q.Damage = 8; Q.From = By->GetActorLocation() + Up*40.; Q.Push = Flat(O->GetActorLocation() - P)*280. + Up*180.; Q.ShieldCost = 24; Q.bHeavy = true; Q.bCast = false; Q.Stun = .3f; Q.Cast = CZeus; Q.By = By; Q.Pal = PalVolt; if (Strike(O, Q) == 2) { Hits++; O->Volt = 1.f; O->Ln.Neg = .8f; } }); for (AHeroCharacter* O : All) if (O && O->Here() && FVector::Dist(O->GetActorLocation(), P) < 1000.) O->Shock(P, .9f); if (Hits && By->Here()) { By->InkFlash(.08f); HitStop(.05f); }
}
/** the stone comes apart, and so does whatever it met */
void AHeroMagic::Rock(AHeroCharacter* By, uint8 Team, const FVector& P, const FVector& N, AHeroCharacter* Who, float Big)
{
	const FVector G0 = Floor(P); const float z = Big; const bool bLow = P.Z - G0.Z < 260.; for (int i = 0; i < int32(7 + 9*z); i++) { const int32 k = Fx->Solid(i%3, PalStone, P + R.VRand()*50.*z, FVector(R.FRandRange(.16f, .52f)*(.4f + .6f*z)), R.FRandRange(1.5f, 2.6f), 0); FFxSolid& B = Fx->At(k); B.V = (N*R.FRandRange(150.f, 620.f) + R.VRand()*560. + Up*R.FRandRange(260.f, 720.f))*double(.6f + .4f*z); B.W = R.VRand()*R.FRandRange(4.f, 14.f); B.Heat = 1.f; }
	Fx->Say(TEXT("RockHit"), P, 1.f, 1.f - .28f*z); if (z > .8f) Fx->Say(TEXT("QuakeToss"), P, 1.f, .8f); else Fx->Say(TEXT("VolleyLand"), P, .8f, 1.1f); Fx->Dust(P, 60*z, int32(22*z), 1100, 190*z + 40, PalSand, 1.5f, 170); Fx->Bloom(PalSand, P, 520*z, .5f, 16, 28*z, .5f, .4f); Fx->Bloom(PalFire, P, 320*z, .34f, 12, 14*z, .5f, .6f); Fx->Sparks(P, N + Up*.3, 34, 1200, 800, PalFire, 1.6f, .7f); Fx->Lamp(P, PalFire, 160*z, .3f, 1900); Fx->Shake(P, .75f*z, 3200); if (bLow) { Fx->Mark(GCrack, PalFire, G0, 560*z, 6.f, .06f); Fx->Mark(GWave, PalSand, G0, 860*z, .6f); Upheave(G0, 170*z, 9, .95f*z, .9f, 2.4f); if (z > .8f) After(.06f, [this, G0] { Upheave(G0, 330, 11, .62f, .7f, 2.1f); }); }
	React(KStone, By, P, 260*z); if (!By || !IsValid(By)) return; Near(P, 330.f*z, Team, [&](AHeroCharacter* O) { if (O == Who) return; FHeroHit Q; Q.Damage = 10*z; Q.From = P; Q.Push = Flat(O->GetActorLocation() - P)*420.*z + Up*(z > .8f ? 560. : 160.); Q.ShieldCost = 26*z; Q.bHeavy = z > .8f; Q.Cast = CTitan; Q.bCast = false; Q.By = By; Q.Pal = PalStone; Strike(O, Q); });
}

// ---------------------------------------------------------------- beams
/** every part of the beam flies on the way it was sent, so a turn of the wrist bends it like water from a hose */
FVector AHeroMagic::BeamAt(const FCaster& C, float s) const
{
	const float Ago = s/God[C.Cast - CSun].Speed; for (int32 i = 0; i + 1 < C.Ts.Num(); i++) if (Clock - C.Ts[i + 1] >= Ago) { const float a = Clock - C.Ts[i], b = Clock - C.Ts[i + 1], u = FMath::Clamp((Ago - a)/FMath::Max(b - a, 1e-4f), 0.f, 1.f); return C.From + FMath::Lerp(C.Dirs[i], C.Dirs[i + 1], double(u)).GetSafeNormal()*double(s); } return C.From + (C.Dirs.Num() ? C.Dirs.Last() : C.Dir)*double(s);
}
void AHeroMagic::BeamLine(FCaster& C, float Dt)
{
	AHeroCharacter* H = C.H; const int32 e = C.Cast - CSun; const FGod& Gd = God[e]; C.From = H->Spot(1); FVector Lp; float Who = 0.f; const bool bLock = Locked(H, Lp, Who); const FVector Want = bLock ? (Lp - C.From).GetSafeNormal() : (Aim(H, Gd.Reach + 300.f, H->bPuppet ? 0.f : 26.f).P - C.From).GetSafeNormal(1e-3, C.Dir); C.Dir = (C.Dir + (Want - C.Dir)*double(1.f - FMath::Exp(-(bLock ? 20.f : Gd.Turn)*Dt))).GetSafeNormal(1e-3, Want); C.Dirs.Insert(C.Dir, 0); C.Ts.Insert(Clock, 0); while (C.Ts.Num() > 3 && Clock - C.Ts[C.Ts.Num() - 2] > Gd.Reach/Gd.Speed + .05f) { C.Dirs.Pop(); C.Ts.Pop(); }
	float To = Gd.Reach; const float Step = FMath::Max(150.f, Gd.Reach/18.f); C.bRight = false; for (float s = Step; s <= Gd.Reach + 1.f; s += Step) { float t = 0.f; int32 Wi = -1; if (Walled(BeamAt(C, s - Step), BeamAt(C, s), &t, &Wi)) { To = s - Step + Step*t; C.bRight = true; C.Mask = Wi; break; } if (!FBarrow::bOn) { const FVector q = BeamAt(C, s); if (q.Z < G(q)) { const FVector p = BeamAt(C, s - Step); To = s - Step + Step*float((p.Z - G(p))/FMath::Max(p.Z - G(p) - (q.Z - G(q)), 1.)); C.bRight = true; C.Mask = -1; break; } if (q.Size2D() > Wall) { To = s; C.bRight = true; break; } } }
	// a shield in the way takes all of it: whoever stands behind it is safe
	for (AHeroCharacter* O : All) if (O && O->Team != H->Team && !O->bDown && O->IsGuarding() && (Flat(O->GetActorForwardVector())|C.Dir) < -.1) { const float s = float((O->GetActorLocation() - C.From)|C.Dir); if (s > 40.f && s < To && Gap(O, BeamAt(C, s)) < Gd.Rad + 26.f) { To = s - 40.f; C.bRight = false; } }
	if (bLock) { To = float(FVector::Dist(C.From, Lp)); C.bRight = false; C.Len = To; } C.Reach = To; C.Len = FMath::Min(C.Len + Gd.Speed*Dt, To); C.Spot = C.Head = BeamAt(C, C.Len);
	const float k = C.Wide*(C.Stage == 1 ? FMath::Min(1.f, .35f + C.T*9.f) : 1.f); switch (C.Cast) { case CSun: SunBeam(C, Dt, k); break; case CWinter: WinterBeam(C, Dt, k); break; default: ZeusBeam(C, Dt, k); break; } if (C.Stage == 2) C.Wide = FMath::Max(0.f, C.Wide - Dt*6.f);
}
bool AHeroMagic::Beaming(FCaster& C, float Dt)
{
	AHeroCharacter* H = C.H; const FGod& Gd = God[C.Cast - CSun]; FVector Lp; float Who = 0.f; const bool bLock = Locked(H, Lp, Who); if (bLock) C.T = FMath::Min(C.T - Dt, Gd.Last - .30f); BeamLine(C, Dt); H->KickCam(-46.f*Dt*(C.Cast == CSun ? 5.f : 3.f)); H->Shiver = C.Cast == CSun ? .5f : .3f; Fx->Shake(C.From, C.Cast == CSun ? .20f : .14f, 1400);
	if (!bLock) switch (C.Cast) { case CSun: Tick_(C, Gd.Rad, 3.0f, .10f, PalFire, 95.f); break; case CWinter: Tick_(C, Gd.Rad, 2.1f, .10f, PalIce, 40.f); break; default: Tick_(C, Gd.Rad, 2.6f, .10f, PalVolt, 60.f); break; }
	// spells that fly into it burn up in it
	for (int32 i = 0, Nn = Shots.Num(); i < Nn && i < Shots.Num(); i++) if (FShot& S = Shots[i]; !S.bDead && S.Team != H->Team && S.Wait <= 0.f && S.Cast != CArrow && S.Cast != CRecall) { float u = 0.f; const float s = float((S.P - C.From)|C.Dir); (void)u; if (s < 60.f || s > C.Len + 40.f || FVector::Dist(BeamAt(C, s), S.P) > Gd.Rad + S.Rad + 20.f) continue; if (S.Cast == CTitan && S.Beat != 1) { if ((S.Dmg -= Dt*40.f) > 2.f) continue; } Land(S, nullptr, -C.Dir); }
	return C.T >= Gd.Last;
}
/** ten times a second, everybody the beam lies on */
void AHeroMagic::Tick_(FCaster& C, float Rad, float Dmg, float Every, uint8 Pal, float Push)
{
	C.Hit -= GetWorld()->GetDeltaSeconds(); if (C.Hit > 0.f) return; C.Hit += Every; if (C.Hit < 0.f) C.Hit = 0.f; AHeroCharacter* H = C.H; if (C.bRight && C.Mask != -1 && C.Len >= C.Reach - 60.f) Struck(C.Mask, .8f, C.Head, C.Dir, C.Cast, H); React(Force(C.Cast), H, C.Head, 90.f); if (FBarrow::bBowls && C.Cast != CZeus) if (AHeroState* St = AHeroState::Get(this)) for (int i = 0; i < 2; i++) St->Fan(C.Cast == CSun ? KFire : KFrost, On(FBarrow::Statue(i) + Up*260., C.From, C.Head), 60.f);
	for (AHeroCharacter* O : TArray<AHeroCharacter*>(All)) if (O && O->Team != H->Team && !O->bDown)
	{
		const float s0 = float((O->GetActorLocation() - C.From)|C.Dir); float Best = 1e9f, bs = 0.f; for (float s = FMath::Max(30.f, s0 - 240.f); s <= FMath::Min(C.Len + (O->IsGuarding() ? 70.f : 20.f), s0 + 240.f); s += 40.f) { const float g = Gap(O, BeamAt(C, s)); if (g < Best) { Best = g; bs = s; } }
		if (Best > Rad && C.Cast == CZeus && Best < 430.f && C.N%2 == 0 && !Hidden(BeamAt(C, bs), O->GetActorLocation())) { const FVector A = BeamAt(C, bs), B = O->GetActorLocation() + Up*20.; Fx->Zap(A, B, 9.f, .12f, PalVolt, 4, .14f); Fx->Zap(A, B, 4.f, .16f, PalLight, 0, .1f); FHeroHit Q; Q.Damage = Dmg*.8f; Q.From = A; Q.ShieldCost = 7; Q.Cast = C.Cast; Q.bCast = false; Q.By = H; Q.Pal = Pal; Strike(O, Q); continue; }
		if (Best > Rad) continue; FHeroHit Q; Q.Damage = Dmg; Q.From = BeamAt(C, FMath::Max(bs - 260.f, 0.f)); Q.Push = C.Dir*double(O->IsGuarding() ? Push*1.6f : Push); Q.ShieldCost = 9; Q.Cast = C.Cast; Q.bCast = !C.Had.Contains(O); Q.By = H; Q.Pal = Pal; if (C.Cast == CSun) Q.Burn = 1.2f; if (C.Cast == CWinter && (O->bThrown || O->GetCharacterMovement()->IsFalling())) Q.Freeze = 1.1f; const int32 r = Strike(O, Q); C.Had.AddUnique(O); if (r == 2) { const FVector q = Core(O, BeamAt(C, bs)); Fx->Sparks(q, -C.Dir + Up*.4, 5, 700, 420, Pal, 1.3f, .4f); if (C.Cast == CSun) O->Heat = FMath::Max(O->Heat, .7f); if (C.Cast == CZeus) { O->Volt = 1.f; O->Skin(PalVolt, .8f, .2f); } if (C.Cast == CWinter) O->FrostS = FMath::Max(O->FrostS, .6f); }
	}
	C.N++;
}
/** a pillar of daylight, laid on its side */
void AHeroMagic::SunBeam(FCaster& C, float Dt, float k)
{
	AHeroCharacter* H = C.H; const float L = C.Len, Rd = God[0].Rad*k, Pu = 1.f + .06f*FMath::Sin(Clock*43.f); auto At = [&](float d) { return BeamAt(C, d); }; auto No = [](FVector&) {}; const FVector D = C.Dir, X = (Up ^ D).GetSafeNormal(1e-3, FVector::RightVector), Y = D ^ X, T = C.From;
	if (C.Got.Num()) { FFxSolid& B = Fx->At(C.Got[0]); const float Sz = (.30f - .10f*Sm(0.f, God[0].Last, C.Stage == 1 ? C.T : 9.f))*k*Pu; B.P = T + D*18.; B.S0 = B.S1 = FVector(FMath::Max(Sz, .01f)); Set(B, TEXT("Lit"), 1.f); }
	Fx->Horn(At, L, 13.f*k*Pu, Rd*.70f*Pu, .95f, k, PalLight, No); Fx->Horn(At, L, 17.f*k, Rd*1.45f*Pu, .60f, .9f*k, PalFire, No); Fx->Horn(At, L*.96f, 15.f*k, Rd*2.0f, .20f, .55f*k, PalFire, No);
	{ TArray<FVector> P; TArray<float> W; for (int i = 0; i <= 16; i++) { const float s = i/16.f; P.Add(At(L*s)); W.Add(Rd*1.05f*FMath::Min(1.f, .16f + s*L/620.f)); } Fx->Line(P, W, PalLight, .75f, .04f, k); }
	for (int r = 0; r < 8; r++) { TArray<FVector> P; TArray<float> W; const float Sg = r%2 ? 1.f : -1.f; for (int i = 0; i <= 26; i++) { const float s = i/26.f, d = L*s, a = r*.785f + d*.0058f*Sg - Clock*Sg*(13.f + r), Rr = Rd*(1.05f + .30f*(r%3) + .16f*FMath::Sin(d*.011f - Clock*21.f + r)); P.Add(At(d) + (X*FMath::Cos(a) + Y*FMath::Sin(a))*Rr*FMath::Min(1.35f, .12f + d/700.f)); W.Add((r%4 == 3 ? 3.f : 26.f - 3.f*(r%3))*k*FMath::Sin(PI*FMath::Clamp(s*.94f + .04f, 0.f, 1.f))); } Fx->Line(P, W, r%4 == 2 ? PalLight : PalFire, r%4 == 3 ? 1.f : r%2 ? .5f : 0.f, .10f + .04f*r, k); }
	// two walls of fire that race along the floor on either side of it: they show how long it is, also from behind
	if (C.Stage == 1 && L > 200.f) for (int s = -1; s < 2; s += 2) for (float d = 150.f + 210.f*R.FRand(); d < L; d += 210.f) { if (R.FRand() > Dt*22.f) continue; const FVector q = At(d) + X*double(s*(74.f + d*.13f)), g = Floor(q); if (q.Z - g.Z > 420.) continue; const float Hh = R.FRandRange(150.f, 250.f)*FMath::Min(1.f, .55f + d*.0006f); FFxBit& b = Fx->Bit(1, PalFire, g + Up*(Hh*.38f), Up*150. + D*420. + X*double(s*70), R.FRandRange(.34f, .5f), Hh*.42f, Hh); b.Lift = 260; b.Drag = 1.5f; b.Heat = .4f; b.Fade = .14f; if (R.FRand() < .18f) Fx->Mark(GScorch, PalFire, g, 100, 3.f, .05f); }
	// loops of it that leap out of the side and fall back in
	for (int r = 0; r < 6; r++) { const float q = Clock*2.3f + r*.37f, f = FMath::Frac(q), id = FMath::FloorToFloat(q) + r*7.f, s0 = FMath::Frac(id*.618f)*L*.85f, a = id*2.4f, Hh = (80.f + 90.f*FMath::Frac(id*.37f))*FMath::Sin(PI*f)*k; const FVector O = X*FMath::Cos(a) + Y*FMath::Sin(a); TArray<FVector> P; TArray<float> W; for (int i = 0; i <= 14; i++) { const float s = i/14.f; P.Add(At(s0 + 190.f*s + f*120.f) + O*double(Rd*.8f + Hh*4.f*s*(1.f - s))); W.Add(15.f*k*FMath::Sin(PI*FMath::Clamp(s, .03f, .97f))*(1.f - f*.6f)); } Fx->Line(P, W, r%2 ? PalLight : PalFire, .5f, .15f + .6f*f, k); }
	for (C.Next -= Dt; C.Next <= 0.f; C.Next += .016f) { const float d = L*R.FRandRange(.1f, 1.f); const FVector J = (X*R.FRandRange(-1.f, 1.f) + Y*R.FRandRange(-1.f, 1.f)); FFxBit& b = Fx->Bit(1, PalFire, At(d) + J*Rd*.9, D*R.FRandRange(500.f, 1100.f) + J*240. + Up*90., R.FRandRange(.22f, .42f), 44, R.FRandRange(90.f, 170.f)); b.bAlong = true; b.Drag = 2.f; b.Lift = 320; b.Heat = .45f; b.Fade = .16f; }
	if ((C.Next2 -= Dt) <= 0.f)
	{
		C.Next2 = .055f; for (float d = 300.f; d < L; d += 520.f) Fx->Lamp(At(d), PalFire, 60.f*k, .08f, 1300); const FVector E = C.Head, Ge = Floor(E); for (float d = 160.f; d < L; d += 170.f) { const FVector q = At(d + R.FRand()*120.f), g = Floor(q); if (q.Z - g.Z < 230.) { FFxBit& b = Fx->Bit(1, PalFire, g + Up*24., Up*120. + D*160., .5f, 40, 100); b.Var = 3; b.F0 = R.FRand()*20.f; b.F1 = b.F0 + 24; b.Turn = 0; if (R.FRand() < .22f) Fx->Mark(GScorch, PalFire, g, 80, 2.6f, .06f); } }
		if (C.bRight && L > C.Reach - 40.f) { Fx->Fire(E - D*30., 150, .5f); Fx->Sparks(E, -D + Up*.5, 14, 1300, 900, PalFire, 1.7f, .7f); Fx->Bloom(PalFire, E - D*10., 260, .26f, 8, 16, .2f, .9f, -D, 1.f); Fx->Dust(E, 40, 3, 420, 130, PalStone, 1.f, 80); if (E.Z - Ge.Z < 120.) { Fx->Mark(GCrack, PalFire, Ge, 170, 4.f, .06f); Fx->Mark(GScorch, PalFire, Ge, 150, 4.f, .05f); if (C.N%4 == 0) Burn(H, Ge, 90, 2.4f); } Fx->Lamp(E - D*40., PalFire, 130, .1f, 1700); Fx->Shake(E, .3f, 1600); } else if (L > C.Reach - 40.f) { Fx->Fire(E, 110, .4f); }
	}
	H->Heat = FMath::Max(H->Heat, .30f*k);
}
/** a line of cold so hard that the air stays standing where it has been */
void AHeroMagic::WinterBeam(FCaster& C, float Dt, float k)
{
	AHeroCharacter* H = C.H; const float L = C.Len, Rd = God[1].Rad*k; auto At = [&](float d) { return BeamAt(C, d); }; auto No = [](FVector&) {}; const FVector D = C.Dir, X = (Up ^ D).GetSafeNormal(1e-3, FVector::RightVector), Y = D ^ X, T = C.From;
	{ TArray<FVector> P; TArray<float> W, V; for (int i = 0; i <= 44; i++) { const float s = i/44.f, w = FMath::Min(1.f, .22f + s*L/420.f)*k*(1.f + .10f*FMath::Sin(s*L*.02f - Clock*46.f)); P.Add(At(L*s)); W.Add(w); } auto Coat = [&](float Wd, uint8 Pl, float Kd, float Ag, float Al_) { V.Reset(); for (float w : W) V.Add(w*Wd); Fx->Line(P, V, Pl, Kd, Ag, Al_*FMath::Min(1.f, k*2.f)); }; Coat(78.f, PalIce, 0.f, .30f, .75f); Coat(52.f, PalIce, .5f, .12f, 1.f); Coat(34.f, PalIce, .75f, .03f, 1.f); Coat(19.f, PalVolt, .75f, .0f, 1.f); }
	for (int r = 0; r < 6; r++) { TArray<FVector> P; TArray<float> W; const float Sg = r%2 ? 1.f : -1.f, Lr = L*(.7f + .3f*FMath::Frac(r*.618f)); for (int i = 0; i <= 34; i++) { const float s = i/34.f, d = Lr*s, a = r*1.047f + d*.0036f*Sg - Clock*9.f*Sg, Rr = Rd*(.9f + .5f*(r%3)); P.Add(At(d) + (X*FMath::Cos(a) + Y*FMath::Sin(a))*Rr*FMath::Min(1.f, s*6.f)); W.Add((r%3 == 0 ? 11.f : 2.2f)*k*FMath::Sin(PI*FMath::Clamp(s*.95f + .03f, 0.f, 1.f))); } Fx->Line(P, W, r%3 == 1 ? PalLight : PalIce, r%3 == 0 ? .5f : 1.f, .12f + .05f*r, k); }
	for (int i = 0; i < C.Got.Num(); i++) { FFxSolid& B = Fx->At(C.Got[i]); const float a = i*.8976f + Clock*15.f; if (!i) { B.S0 = B.S1 = FVector(.01f); continue; } B.P = T + (X*FMath::Cos(a) + Y*FMath::Sin(a))*double(34.f*k) + D*24.; B.Q = Tall(D); B.S0 = B.S1 = FVector(.66f*k + .01f); }
	if (C.Stage == 1) for (C.Next -= Dt; C.Next <= 0.f; C.Next += .034f)
	{
		// crystals that grow where it has passed, hang there, and go all at once
		const float d = R.FRandRange(260.f, FMath::Max(300.f, FMath::Min(L, 3200.f))), a = R.FRand()*6.28f; const FVector O = X*FMath::Cos(a) + Y*FMath::Sin(a), q = At(d) + O*R.FRandRange(8.f, 34.f); const float s = R.FRandRange(.5f, 1.25f), Lf = FMath::Max(.3f, God[1].Last - C.T + .34f + d*.00006f); const int32 b = Fx->Solid(R.FRand() < .5f ? int32(IceShard) : int32(Ice1 + R.RandRange(0, 2)), PalIce, q, FVector(s*.5f, s*.5f, s*.8f), Lf + .02f, 2); Fx->At(b).Q = Tall((D*R.FRandRange(-.5f, 1.f) + O*1.1 + R.VRand()*.35).GetSafeNormal()); TWeakObjectPtr<AHeroCharacter> By = H; const uint8 Tm = H->Team; const bool bSay = R.FRand() < .22f; After(Lf, [this, q, s, By, Tm, bSay] { Fx->Sparks(q, Up, 9, 520, 520, PalIce, 1.3f, .7f); Fx->Bloom(PalIce, q, 120*s, .26f, 7, 7, .2f, .4f); Fx->Dust(q, 12, 2, 160, 70, PalLight, .8f, 0); if (bSay) { Fx->Say(TEXT("IceBreak"), q, .7f, R.FRandRange(.95f, 1.3f)); Fx->Lamp(q, PalIce, 40, .16f, 900); } for (int i = 0; i < 2; i++) { const int32 k_ = Fx->Solid(IceShard, PalIce, q, FVector(s*.22f), .9f, 0); FFxSolid& B = Fx->At(k_); B.V = R.VRand()*320. + Up*90.; B.W = R.VRand()*12.; B.bDust = false; } if (By.IsValid()) Near(q, 95.f, Tm, [&](AHeroCharacter* O) { if (Clock - O->ChillAt < .5f) return; O->ChillAt = Clock; FHeroHit Q; Q.Damage = 6; Q.From = q; Q.ShieldCost = 12; Q.Cast = CWinter; Q.bCast = false; Q.By = By.Get(); Q.Pal = PalIce; Strike(O, Q); }); });
		for (int i = 0; i < 2; i++) { FFxBit& f = Fx->Bit(i ? 2 : 0, i ? PalLight : PalIce, At(L*R.FRand()) + R.VRand()*26., D*R.FRandRange(400.f, 1200.f) + R.VRand()*60., .5f, i ? 26.f : 5.f, i ? 90.f : 1.f); f.Drag = 2.f; if (i) f.Fade = .16f; }
	}
	if ((C.Next2 -= Dt) <= 0.f) { C.Next2 = .07f; for (float d = 300.f; d < L; d += 900.f) Fx->Lamp(At(d), PalIce, 38.f*k, .1f, 1200); const FVector E = C.Head, Ge = Floor(E); if (C.bRight && L > C.Reach - 60.f && C.Stage == 1) { const FVector N = -D; const FVector O = (N + R.VRand()*.8).GetSafeNormal(); const float s = R.FRandRange(.5f, 1.15f); const int32 b = Fx->Solid(Ice1 + R.RandRange(0, 2), PalIce, E + R.VRand()*50. - O*10., FVector(s*.5f, s*.5f, s), R.FRandRange(1.2f, 1.9f), 2); Fx->At(b).Q = Tall((O + Up*.4).GetSafeNormal()); Fx->Sparks(E, N + Up*.3, 9, 900, 620, PalIce, 1.4f, .6f); Fx->Dust(E, 20, 2, 420, 110, PalLight, 1.f, 40); Fx->Lamp(E, PalIce, 90, .12f, 1400); if (E.Z - Ge.Z < 140. && C.N%3 == 0) Fx->Mark(GFrost, PalIce, Ge, 190, 3.4f, .12f); } }
}
/** a river of lightning with a mind of its own */
void AHeroMagic::ZeusBeam(FCaster& C, float Dt, float k)
{
	AHeroCharacter* H = C.H; const float L = C.Len; auto At = [&](float d) { return BeamAt(C, d); }; const FVector D = C.Dir, X = (Up ^ D).GetSafeNormal(1e-3, FVector::RightVector), Y = D ^ X, T = C.From; C.Vib = FMath::FloorToFloat(Clock*32.f); auto Hash = [&](float a) { return FMath::Frac(FMath::Sin(a*12.9898f + C.Vib*78.233f)*43758.5453f)*2.f - 1.f; };
	{ TArray<FVector> P; TArray<float> W, V; const int32 n = FMath::Clamp(int32(L/170.f), 8, 34); for (int i = 0; i <= n; i++) { const float s = float(i)/n, e = FMath::Min(1.f, FMath::Min(s*6.f, (1.f - s)*6.f)); P.Add(At(L*s) + (X*double(Hash(i*1.7f)*15.f + FMath::Sin(s*L*.0022f - Clock*17.f)*20.f) + Y*double(Hash(i*2.3f + 5.f)*15.f + FMath::Cos(s*L*.0019f - Clock*13.f)*16.f))*double(e)); W.Add(k*FMath::Min(1.f, .16f + s*L/420.f)*(1.f + .35f*Hash(i*3.1f))); } auto Coat = [&](float Wd, uint8 Pl, float Kd, float Ag, float Al_) { V.Reset(); for (float w : W) V.Add(w*Wd); Fx->Line(P, V, Pl, Kd, Ag, Al_*FMath::Min(1.f, k*2.f)); }; Coat(88.f, PalVolt, 0.f, .34f, .8f); Coat(54.f, PalVolt, .5f, .14f, 1.f); Coat(34.f, PalVolt, .75f, .02f, 1.f); Coat(17.f, PalLight, .75f, 0.f, 1.f);
	for (int r = 0; r < 4; r++) { TArray<FVector> Q; TArray<float> U; const float Am = 55.f + 26.f*r, Sg = r%2 ? 1.f : -1.f; for (int i = 0; i <= n; i++) { const float s = float(i)/n, e = FMath::Min(1.f, FMath::Min(s*7.f, (1.f - s)*7.f)), a = r*1.57f + s*L*.0040f*Sg - Clock*Sg*19.f; Q.Add(At(L*s) + (X*double(FMath::Cos(a)*Am + Hash(i*1.3f + r*31.f)*30.f) + Y*double(FMath::Sin(a)*Am + Hash(i*2.9f + r*17.f)*30.f))*double(e)); U.Add((r%2 ? 5.f : 9.f)*k*(1.f + .6f*Hash(i*4.1f + r))); } Fx->Line(Q, U, r%2 ? PalLight : PalVolt, .75f, .03f, k); } }
	if ((C.Next -= Dt) <= 0.f)
	{
		C.Next = .034f; for (int i = 0; i < 2; i++) { const FVector A = At(L*FMath::Pow(R.FRand(), .8f)); FVector B = A + (X*R.FRandRange(-1.f, 1.f) + Y*R.FRandRange(-1.f, .6f) + D*.4).GetSafeNormal()*R.FRandRange(180.f, 520.f); float t = 0.f; if (Walled(A, B, &t)) { B = FMath::Lerp(A, B, double(t)); Fx->Sparks(B, Up, 5, 420, 320, PalVolt, 1.1f, .4f); } else if (B.Z < G(B)) B.Z = G(B); Fx->Zap(A, B, R.FRandRange(3.f, 8.f), .10f, i ? PalLight : PalVolt, 3, .16f); } if (R.FRand() < .5f) { const FVector A = At(L*R.FRandRange(.1f, .9f)), g = Floor(A); if (A.Z - g.Z < 420.) { Fx->Zap(A, g + Ring(R.FRand()*6.28f)*90., 7.f, .12f, PalVolt, 2, .14f); Fx->Mark(GScorch, PalVolt, g, 52, 1.6f, .04f); Fx->Sparks(g, Up, 6, 620, 320, PalVolt, 1.2f, .4f); } } Fx->Sparks(At(L*R.FRand()), D, 3, 900, 420, PalVolt, 1.1f, .35f);
	}
	if ((C.Next2 -= Dt) <= 0.f) { C.Next2 = .05f; for (float d = 200.f; d < L; d += 1100.f) Fx->Lamp(At(d), PalVolt, 90.f*k*R.FRandRange(.6f, 1.2f), .07f, 1700); const FVector E = C.Head; Fx->Lamp(E, PalLight, 150.f*k, .07f, 1700); Fx->Bloom(PalVolt, E, 210, .2f, 8, 9, .2f, 1.4f); Fx->Sparks(E, -D + Up*.4, 12, 1300, 900, PalVolt, 1.4f, .5f); if (C.bRight) { Fx->Dust(E, 20, 2, 520, 100, PalSand, .9f, 60); const FVector Ge = Floor(E); if (E.Z - Ge.Z < 140.) Fx->Mark(GCrack, PalVolt, Ge, 160, 2.6f, .05f); } Fx->Shake(E, .3f, 1600); } 
}
/** the mountain, thrown a piece at a time: every blow of his arm sends the next one */
bool AHeroMagic::Volley(FCaster& C, float Dt)
{
	AHeroCharacter* H = C.H; const FVector P = H->GetActorLocation(), Look = H->GetControlRotation().Vector(), F = Flat(Look), Sd = Up ^ F; constexpr float Each = .17f; const int32 n = C.Got.Num(); C.Vib += Dt; for (int i = C.N; i < n; i++) { FFxSolid& B = Fx->At(C.Got[i]); const float a = i*1.257f + (God[3].Full + C.T)*1.9f; const FVector Hi = P + (F*FMath::Cos(a)*.7 + Sd*FMath::Sin(a))*165. + Up*(246. + 14.*FMath::Sin(Clock*4.f + i*2)); B.P = FMath::Lerp(B.P, Hi, double(1.f - FMath::Exp(-16.f*Dt))); B.Q = FQuat(FVector(.4, .8, .3).GetSafeNormal(), Dt*3.f)*B.Q; }
	if (C.N < n && C.T > .05f + C.N*Each)
	{
		const int32 i = C.N++; const FVector S0 = Fx->At(C.Got[i]).P; const FAimAt A = Aim(H, 6000.f, H->bPuppet ? 0.f : 40.f); const FVector D = (A.P - S0).GetSafeNormal(1e-3, Look); const bool bLast = i == n - 1; FShot& S = Shoot(CTitan, H, S0, D*4600., 44, bLast ? 13.f : 9.5f, 1.8f); S.Beat = 1; S.X = FVector(0, 0, bLast ? 2 : 0); S.Grav = 120; S.Body = C.Got[i]; Fx->At(S.Body).S0 = Fx->At(S.Body).S1 = FVector(bLast ? 1.35f : 1.02f); S.Trail = Fx->Trail(PalSand, 1.1f, .30f, 7, S0, D); C.Got[i] = -1; Fx->Say(TEXT("VolleyGo"), S0, .95f, .86f + .05f*i); Fx->Bloom(PalSand, S0, 230, .34f, 11, 15, .1f, .7f, D, .8f); Fx->Dust(S0, 24, 6, 360, 110, PalSand, .9f, 0); Fx->Sparks(S0, D, 14, 1100, 340, PalFire, 1.3f, .4f); Fx->Lamp(S0, PalFire, 60, .15f, 1000); Fx->Shake(S0, .3f, 1300); H->KickCam(-24.f); H->Touch_(i);
	}
	if (C.N >= n) C.Got.Reset(); return C.T > .05f + n*Each + .10f;
}

// ---------------------------------------------------------------- two beams that meet
void AHeroMagic::Locks(float Dt)
{
	auto Live = [](const FCaster& C) { return C.H && C.Cast > CStatue && C.Cast < CTitan && C.bBeam && C.Stage == 1 && !C.H->bDown; };
	for (int32 i = 0; i < Men.Num(); i++) for (int32 j = i + 1; j < Men.Num(); j++)
	{
		FCaster& A = Men[i]; FCaster& B = Men[j]; if (!Live(A) || !Live(B) || A.H->Team == B.H->Team || (A.Dir|B.Dir) > -.35) continue; if (Locks_.ContainsByPredicate([&](const FLock& L) { return L.A == A.H || L.B == A.H || L.A == B.H || L.B == B.H; })) continue; FVector p, q; FMath::SegmentDistToSegment(A.From, A.From + A.Dir*double(A.Len), B.From, B.From + B.Dir*double(B.Len), p, q); if (FVector::Dist(p, q) > God[A.Cast - CSun].Rad + God[B.Cast - CSun].Rad + 70.f || FVector::Dist(p, A.From) < 130. || FVector::Dist(q, B.From) < 130.) continue;
		FLock& L = Locks_.AddDefaulted_GetRef(); L.A = A.H; L.B = B.H; L.P = (p + q)*.5; const double Da = FVector::Dist(A.From, L.P), Db = FVector::Dist(B.From, L.P); L.U = FMath::Clamp(float(Da/FMath::Max(Da + Db, 1.)), .2f, .8f); L.Seed = R.FRand()*20.f; Fx->Say(TEXT("Clash"), L.P, 1.f, .7f); Fx->Say(TEXT("StatueHit"), L.P, .7f, 1.2f); L.Loop = Fx->Say(TEXT("StarGo"), L.P, 1.f, .7f); Fx->Shell(Ball, PalLight, L.P, FVector(.3f), FVector(5.f), .3f); Fx->Bloom(Book_(A.Cast), L.P, 700, .5f, 18, 26, .5f, 1.f); Fx->Bloom(Book_(B.Cast), L.P, 700, .5f, 18, 26, .5f, 1.f); Fx->Mark(GWave, PalSand, Floor(L.P), 1500, .7f); Fx->Shake(L.P, .8f, 4000); if (A.H->Here() || B.H->Here()) { (A.H->Here() ? A.H : B.H)->InkFlash(.09f); SlowDown(.22f, .25f); if (AHeroHUD* U = Screen(A.H->Here() ? A.H : B.H)) U->Tell(TEXT("Keep your aim on the clash")); }
	}
	for (int32 i = Locks_.Num() - 1; i >= 0; i--)
	{
		FLock& L = Locks_[i]; FCaster* A = Man(L.A); FCaster* B = Man(L.B); if (!A || !B || !Live(*A) || !Live(*B)) { if (L.Loop.IsValid()) L.Loop->FadeOut(.15f, 0.f); Locks_.RemoveAt(i); continue; } L.T += Dt; const FVector Sa = A->From, Sb = B->From, Ln = Sb - Sa, D = Ln.GetSafeNormal(), X = (Up ^ D).GetSafeNormal(1e-3, FVector::RightVector); const float Am = FMath::Min(150.f, float(Ln.Size())*.10f)*Sm(.15f, .9f, L.T), q = L.T*2.1f + L.Seed; L.P = FMath::Lerp(Sa, Sb, double(L.U)) + X*double(Am*(FMath::Sin(q) + .5f*FMath::Sin(q*1.7f + 1.f))) + Up*double(Am*.6f*FMath::Sin(q*1.31f + 2.f) + 20.f*Sm(0.f, .5f, L.T)); if (L.P.Z < G(L.P) + 50.) L.P.Z = G(L.P) + 50.;
		// it wanders, and whoever keeps his eye on it pushes it
		auto Good = [&](const AHeroCharacter* H) { const FVector E = H->AimEye, V = H->GetControlRotation().Vector(); const float d = float(FVector::Dist(E, L.P)), Off = float((E + V*double(d) - L.P).Size()); return FMath::Exp(-FMath::Square(Off/(70.f + .045f*d))); }; const float a = Good(L.A), b = Good(L.B); L.V += (a - b)*Dt*.95f; L.V *= FMath::Exp(-1.5f*Dt); L.U += (L.V + (a - b)*.16f)*Dt*FMath::Min(1.f, L.T*2.f)*(1.f + .35f*L.T);
		const uint8 Pa = Book_(A->Cast), Pb = Book_(B->Cast); for (int r = 0; r < 6; r++) { TArray<FVector> P; TArray<float> W; const FVector Ax = (D*double(r%2 ? 1.f : .4f) + Ring(r*1.05f + Clock*3.f)*.7 + Up*.2*(r%3)).GetSafeNormal(), U = (Ax ^ Up).GetSafeNormal(1e-3, X), V = Ax ^ U; const float Rr = 70.f + 26.f*r + 14.f*FMath::Sin(Clock*31.f + r*2.f); for (int k = 0; k <= 30; k++) { const float s = k/30.f, an = s*5.6f + Clock*(r%2 ? 15.f : -17.f) + r; P.Add(L.P + (U*FMath::Cos(an) + V*FMath::Sin(an))*double(Rr)); W.Add((r%2 ? 4.f : 22.f)*FMath::Sin(PI*FMath::Clamp(s, .03f, .97f))); } Fx->Line(P, W, r%3 == 2 ? PalLight : r%2 ? Pa : Pb, r%2 ? 1.f : .5f, .08f + .05f*r); }
		if ((L.Next -= Dt) <= 0.f) { L.Next = .045f; Fx->Shell(Ball, PalLight, L.P, FVector(.55f), FVector(1.5f), .11f); Fx->Sparks(L.P, X*double(R.FRandRange(-1.f, 1.f)) + Up*.6, 16, 1500, 1200, R.FRand() < .5f ? Pa : Pb, 1.7f, .6f); Fx->Bloom(R.FRand() < .5f ? Pa : Pb, L.P, 330, .24f, 8, 14, .3f, 1.2f, D, .2f); Fx->Lamp(L.P, PalLight, 240, .07f, 2600); Fx->Shake(L.P, .30f, 2600); const FVector g = Floor(L.P); Fx->Dust(g, 60, 3, 1100, 130, PalSand, .9f, 30); if (R.FRand() < .3f) Fx->Mark(GCrack, PalFire, g, 240, 3.f, .06f); if (R.FRand() < .35f) Chunks(g, 1, 80, 400, 600, .2f, .8f); for (AHeroCharacter* H : { L.A, L.B }) H->KickCam(-9.f); } if (L.Loop.IsValid()) L.Loop->SetWorldLocation(L.P); for (AHeroCharacter* O : All) if (O->Here() && FVector::Dist(O->GetActorLocation(), L.P) < 1500.) O->Rush = FMath::Max(O->Rush, .25f);
		const bool bA = L.U > .92f, bB = L.U < .08f, bTie = L.T > 4.5f; if (!bA && !bB && !bTie) continue; AHeroCharacter* Wn = bA ? L.A : L.B; AHeroCharacter* Ls = bA ? L.B : L.A; FCaster* Cw = bA ? A : B; FCaster* Cl = bA ? B : A; const FVector At = L.P; const uint8 Pw = Book_(Cw->Cast); AHeroCharacter* const Ha = L.A; AHeroCharacter* const Hb = L.B; if (L.Loop.IsValid()) L.Loop->FadeOut(.1f, 0.f); Locks_.RemoveAt(i); Fx->Say(TEXT("StarBurst"), At, 1.f, .8f); Fx->Say(TEXT("StatueHit"), At, 1.f, .9f); Fx->Shell(Ball, PalLight, At, FVector(.5f), FVector(7.f), .3f); Fx->Bloom(Pw, At, 1000, .7f, 26, 36, .5f, .8f); Fx->Fire(At, 260, .8f, Pw == PalFire ? PalFire : PalLight); Fx->Mark(GCrack, Pw, Floor(At), 760, 6.f, .06f); Fx->Mark(GWave, PalSand, Floor(At), 1700, .8f); Fx->Dust(Floor(At), 120, 26, 2300, 200, PalSand, 1.7f, 80); Upheave(Floor(At), 220, 10, .9f, .9f); Fx->Lamp(At, PalLight, 420, .5f, 3600); Fx->Shake(At, 1.f, 5000); HitStop(.09f);
		auto Hurl = [&](AHeroCharacter* O, AHeroCharacter* By, float Dmg, double Fast) { FHeroHit Q; Q.Damage = Dmg; Q.From = At; Q.Push = Flat(O->GetActorLocation() - By->GetActorLocation())*Fast + Up*620.; Q.bNoBlock = Q.bHeavy = true; { const FCaster* Mb = Man(By); Q.Cast = Mb ? Mb->Cast : int32(CSun); } Q.By = By; Q.Pal = Book_(Q.Cast); Strike(O, Q); O->Shock(At, 1.6f); if (O->Here()) O->InkFlash(.14f); }; if (bTie) { A->T = B->T = 99.f; Hurl(Ha, Hb, 10, 620.); Hurl(Hb, Ha, 10, 620.); } else { Cl->T = 99.f; Cw->T = God[Cw->Cast - CSun].Last - .35f; Hurl(Ls, Wn, 36, 1050.); if (Wn->Here()) { Wn->InkFlash(.12f); Wn->Rush = 1.f; if (AHeroHUD* U = Screen(Wn)) U->Tell(TEXT("Clash won")); } }
	}
}

// ---------------------------------------------------------------- the shield raised at the last moment
void AHeroMagic::Return(AHeroCharacter* Who, const FHeroHit& H)
{
	AHeroCharacter* To = H.By; const FVector S = Who->Spot(6), F = Flat(Who->GetActorForwardVector()); Who->PerfectAt = Who->Clock_(); Fx->Say(TEXT("BronzeRing"), S, 1.f, .8f); Fx->Say(TEXT("MirrorBack"), S, 1.f, .9f); Fx->Say(TEXT("Counter"), S, .9f); Fx->Sigil(GSun, PalGold, S + F*26., F, 190, .5f, .05f); Fx->Shell(Ball, PalLight, S + F*20., FVector(.3f), FVector(3.8f), .26f); Fx->Bloom(PalGold, S + F*18., 460, .5f, 20, 20, .1f, 1.2f, F); Fx->Bloom(PalLight, S + F*18., 260, .26f, 12, 10, .1f, .5f, F); Fx->Sparks(S + F*20., F, 60, 1700, 900, PalGold, 1.8f, .7f); Fx->Mark(GWave, PalSand, Floor(S), 720, .5f); Fx->Dust(Floor(S), 60, 12, 1200, 130, PalSand, 1.2f, 40); Fx->Lamp(S + F*40., PalLight, 220, .35f, 2200); Fx->Shake(S, .5f, 2400); Who->Shock(S, 1.3f); Who->Flash(FLinearColor(1.f, .88f, .55f), .3f); Who->Skin(PalGold, 1.f, .25f); if (Who->Here()) Who->InkFlash(.09f); if (Who->Here() || (To && To->Here())) SlowDown(.42f, .22f); if (AHeroHUD* U = Screen(Who)) U->Tell(TEXT("Perfect block"));
	if (!To || To == Who || To->bDown) return; const FVector D = (To->GetActorLocation() + Up*20. + To->GetVelocity()*.10 - S).GetSafeNormal(1e-3, F); const FVector P = S + F*40.; FCaster* C = Man(To);
	if (C && IsSpear(C->Cast) && C->Cast == H.Cast && C->bBeam && C->Stage == 1 && C->Cast != CTitan)
	{
		// the whole beam runs back up the way it came
		C->T = 99.f; const FVector A = To->Spot(1); for (int i = 0; i < 6; i++) After(i*.022f, [this, P, A, i, H] { TArray<FVector> Q; TArray<float> W; for (int j = 0; j <= 18; j++) { Q.Add(FMath::Lerp(P, A, j/18.)); W.Add((i ? 26.f : 60.f)*(1.f - .15f*i)); } Fx->Line(Q, W, i%2 ? PalLight : H.Pal, i%2 ? .75f : 0.f, .08f + .12f*i); }); Fx->Bloom(H.Pal, A, 520, .5f, 20, 22, .3f, 1.f); Fx->Shell(Ball, H.Pal, A, FVector(.3f), FVector(3.4f), .26f); Fx->Lamp(A, H.Pal, 220, .3f, 2000); FHeroHit Q; Q.Damage = 16; Q.From = P; Q.Push = D*760. + Up*560.; Q.bNoBlock = Q.bHeavy = true; Q.Cast = H.Cast; Q.By = Who; Q.Pal = H.Pal; Strike(To, Q); return;
	}
	if (H.Cast == CZeus) { const FVector E = To->GetActorLocation() + Up*20.; for (int i = 0; i < 5; i++) After(.05f + i*.03f, [this, P, E, i] { Fx->Zap(P, E, 26.f*(1.f - .15f*i), .1f, i%2 ? PalLight : PalVolt, 6, .075f); }); FHeroHit Q; Q.Damage = 14; Q.From = P; Q.Push = D*300.; Q.Stun = .5f; Q.ShieldCost = 40; Q.bHeavy = true; Q.Cast = CZeus; Q.By = Who; Q.Pal = PalVolt; Strike(To, Q); return; }
	if (H.Cast == CBolt) { FShot& S1 = Shoot(CBolt, Who, P, D*6200., 22, FMath::Max(6.f, H.Damage*1.4f), 1.6f); S1.Beat = 1; S1.X = (Up ^ D).GetSafeNormal(1e-3, FVector::RightVector); S1.Trail = Fx->Trail(PalGold, 1.1f, .3f, 9, P, D); return; }
	if (H.Cast == CSun) { FShot& S1 = Shoot(CSun, Who, P, D*4600., 32, 18, 1.9f); S1.Body = Fx->Shell(Ball, PalFire, P, FVector(.4f), FVector(.4f), 99, 3.f); Fx->At(S1.Body).Mode = 3; Fx->At(S1.Body).Life = 99; S1.Trail = Fx->Trail(PalFire, 1.9f, .42f, 9, P, D); S1.X = (Up ^ D).GetSafeNormal(1e-3, FVector::RightVector); }
	else if (H.Cast == CWinter && H.bCast) { FShot& S1 = Shoot(CWinter, Who, P, D*6000., 28, 15, 1.5f); S1.Body = Fx->Solid(Ice1, PalIce, P, FVector(.5f), 99, 3); S1.Trail = Fx->Trail(PalIce, 1.2f, .4f, 9, P, D); S1.X = (Up ^ D).GetSafeNormal(1e-3, FVector::RightVector); S1.To = P; }
	else if (H.Cast == CTitan) { FShot& S1 = Shoot(CTitan, Who, P, D*4200. + Up*90., 50, H.Damage*1.2f, 2.2f); S1.Beat = 1; S1.X = FVector(0, 0, 2); S1.Body = Fx->Solid(Rock1, PalStone, P, FVector(1.25f), 99, 3); S1.Trail = Fx->Trail(PalFire, 1.3f, .4f, 9, P, D); S1.Grav = 160; }
}
/** the plain blow has gone into stone close by its own thrower, or close by somebody else */
void AHeroMagic::Lifted(AHeroCharacter* By, const FVector& P, const FVector& N)
{
	if (!By || !By->Ru().Spear()) return; const FVector C = By->GetActorLocation(); const float d = float(FVector::Dist(Core(By, P), P));
	if (d < 265.f && By->Lifts == 0 && By->Owns()) { const FVector Aw = (Flat(C - P)*(N.Z > .6 ? .35 : .5) + N*(N.Z > .6 ? 0. : .9)); By->Launch(FVector(Aw.X, Aw.Y, 0)*(N.Z > .6 ? 420. : 620.) + Up*(N.Z > .6 ? 830. : 600.)); Fx->Bloom(PalGold, P, 330, .4f, 15, 17, .8f, .8f, N); Fx->Shell(Ball, PalGold, P, FVector(.2f), FVector(2.6f, 2.6f, 1.6f), .2f); Fx->Mark(GCrack, PalGold, P, 210, 2.6f, .05f); Fx->Mark(GWave, PalSand, P, 480, .42f); Fx->Dust(P, 40, 12, 900, 120, PalSand, 1.1f, 60); Fx->Sparks(P, Up, 28, 1100, 420, PalGold, 1.4f, .5f); Fx->Say(TEXT("ThunderGo"), P, .5f, 1.5f); Fx->Shake(P, .3f, 1200); }
	Near(P + Up*40., 170.f, By->Team, [&](AHeroCharacter* O) { if (O->Clock_() - O->PopAt < 2.6f || O->GetCharacterMovement()->IsFalling() || N.Z < .5) return; O->PopAt = O->Clock_(); FHeroHit Q; Q.Damage = 2; Q.From = P - Up*40.; Q.Push = Flat(O->GetActorLocation() - P)*110. + Up*590.; Q.ShieldCost = 8; Q.bCast = false; Q.Cast = CBolt; Q.By = By; Q.Pal = PalGold; if (Strike(O, Q) == 2) { Fx->Bloom(PalGold, P, 260, .34f, 13, 13, 1.f, .7f); Fx->Dust(P, 30, 9, 520, 110, PalSand, 1.f, 260); Fx->Mark(GCrack, PalGold, P, 170, 2.4f, .05f); Fx->Say(TEXT("J3"), P, .8f, .8f); } });
}
