// The eleven that only hurt: six swords, a whip of sun, a spear that comes home, a step through lightning, a chariot, a serpent of paving stones,
// a wave, a brand, two hands out of the floor, a dying star, and one of the statues getting up. Every one is a thing with a shape, never a coloured ball.
#include "HeroCast.h"
#include "HeroCharacter.h"
#include "HeroHUD.h"
#include "Components/AudioComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "Materials/MaterialInstanceDynamic.h"

namespace
{
	const FVector Up = FVector::UpVector; constexpr float Wall = 12150.f, LashLen = 1100.f, StepLen = 1700.f, WaveHalf = 750.f, StarPull = 1100.f, GodS = 14.f, GodR = 15700.f, GodH = 5200.f, GodW = 5.3f, FallAt = 2.0f, StatueHalf = 330.f, ClapAt = 1.0f;
	float Sm(float A, float B, float X) { const float T = FMath::Clamp((X - A)/(B - A), 0.f, 1.f); return T*T*(3.f - 2.f*T); }
	float Out(float t, float k = 3.f) { return 1.f - FMath::Pow(1.f - FMath::Clamp(t, 0.f, 1.f), k); }
	FVector Flat(const FVector& V) { return FVector(V.X, V.Y, 0).GetSafeNormal(1e-4, FVector::ForwardVector); }
	FVector On(const FVector& p, const FVector& a, const FVector& b, float* t = nullptr) { const FVector d = b - a; const float u = FMath::Clamp(float((p - a)|d)/FMath::Max(float(d.SizeSquared()), 1e-3f), 0.f, 1.f); if (t) *t = u; return a + d*u; }
	FVector Core(const AHeroCharacter* H, const FVector& P) { const float h = H->GetCapsuleComponent()->GetScaledCapsuleHalfHeight() - 30.f; const FVector C = H->GetActorLocation(); return FVector(C.X, C.Y, FMath::Clamp(P.Z, C.Z - h, C.Z + h)); }
	float Gap(const AHeroCharacter* H, const FVector& P) { return float(FVector::Dist(Core(H, P), P)) - 30.f; }
	AHeroHUD* Screen(const AHeroCharacter* H) { const APlayerController* PC = H ? Cast<APlayerController>(H->GetController()) : nullptr; return PC ? Cast<AHeroHUD>(PC->GetHUD()) : nullptr; }
	FVector Ring(float a) { return FVector(FMath::Cos(a), FMath::Sin(a), 0); }
	FQuat Along(const FVector& X, const FVector& Z = FVector::UpVector) { return FRotationMatrix::MakeFromXZ(X, Z).ToQuat(); }
	void Set(FFxSolid& S, const TCHAR* N, float V) { if (S.M) S.M->SetScalarParameterValue(N, V); }
	/** how far one can go from P along D before the ring of the arena wall */
	float Edge(const FVector& P, const FVector& D, float Rad) { const double a = D.X*D.X + D.Y*D.Y, b = P.X*D.X + P.Y*D.Y, c = P.X*P.X + P.Y*P.Y - double(Rad)*Rad; return a < 1e-6 || b*b < a*c ? 0.f : float((-b + FMath::Sqrt(b*b - a*c))/a); }
	constexpr int32 SnakeN = 15; constexpr float SnakeGap = 112.f;
}
#include "HeroNear.h"

// ---------------------------------------------------------------- pieces they share
void AHeroMagic::Chunks(const FVector& P, int32 N, float Rad, float Fast, float High, float Big, float Heat, uint8 Pal)
{
	for (int i = 0; i < N; i++) { const FVector O = Ring(R.FRand()*6.28f); const int32 k = Fx->Solid(i%3, Pal, P + O*Rad*R.FRand() + Up*12., FVector(Big*R.FRandRange(.35f, 1.f)), R.FRandRange(1.5f, 2.8f), 0); FFxSolid& B = Fx->At(k); B.V = O*Fast*R.FRandRange(.3f, 1.f) + Up*High*R.FRandRange(.45f, 1.f); B.W = R.VRand()*R.FRandRange(4.f, 13.f); B.Heat = Heat; }
}
void AHeroMagic::Upheave(const FVector& P, float Rad, int32 N, float Big, float Lean, float Life)
{
	const float a0 = R.FRand()*6.28f; for (int i = 0; i < N; i++) { const float a = a0 + (i + R.FRandRange(-.25f, .25f))/N*6.283f; const FVector O = Ring(a); const float s = Big*R.FRandRange(.65f, 1.15f); const int32 k = Fx->Solid(Slab1 + i%3, PalStone, P + O*Rad*R.FRandRange(.88f, 1.12f), FVector(s, s, s*1.1f), Life*R.FRandRange(.8f, 1.2f), 1); FFxSolid& B = Fx->At(k); B.Delay = R.FRand()*.04f; B.High = R.FRandRange(6.f, 50.f)*Big; B.Q = FQuat(Up, a + PI*.5f); B.W = FVector(-O.Y, O.X, 0)*Lean*R.FRandRange(.7f, 1.2f); B.Heat = .8f; }
}
/** everyone within reach is hit and thrown outward. Push.X: how fast away, Push.Z: how fast up */
void AHeroMagic::Knock(const FVector& P, float Rad, uint8 Team, const FHeroHit& Q0, TArray<AHeroCharacter*>* Had) { Near(P, Rad, Team, [&](AHeroCharacter* O) { if (Had && Had->Contains(O)) return; FHeroHit Q = Q0; Q.Push = Flat(O->GetActorLocation() - P)*Q0.Push.X + Up*Q0.Push.Z; if (Strike(O, Q) && Had) Had->Add(O); }); }
/** his spear is in his hand */
bool AHeroMagic::Armed(const AHeroCharacter* H) const { const FCaster* C = Man(H); if (!C || C->Cast < 0) return true; if (C->Cast == CRecall) return C->Stage == 0 || C->N == 3; return !((C->Cast == CHands || C->Cast == CStar) && (C->Stage == 0 ? C->T > .10f : C->Stage == 1 || C->T < .18f)); }
void AHeroMagic::Fed(AHeroCharacter* Who, float D, int32 Cast, uint8 Pal, AHeroCharacter* By)
{
	if (Cast == CBrand || !By) return; for (FZone& Z : Zones) if (Z.Cast == CBrand && !Z.bPop && Z.In.Num() && Z.In[0] == Who && By->Team == Z.Team)
	{
		Z.Hp += D; Z.N++; Z.HitT = 1.f; Z.Mark |= 1 << Pal; const FVector P = Who->GetActorLocation() + Up*22.; Fx->Say(TEXT("BrandTick"), P, .9f, .90f + .045f*FMath::Min(Z.N, 9)); Fx->Sparks(P, Up, 8, 300, 260, Pal, 1.1f, .5f); Fx->Lamp(P, PalFire, 20.f + 5.f*FMath::Min(Z.N, 10), .2f, 700);
	}
}
/** something huge is about to land where he stands */
bool AHeroMagic::Doom(const AHeroCharacter* H, float& In, FVector& Away) const
{
	const FVector P = H->GetActorLocation(); for (const FZone& Z : Zones)
	{
		if (Z.Team == H->Team || Z.bPop) continue; const FVector Sd = Up ^ Z.D; const float y = float((P - Z.P)|Sd), x = float((P - Z.P)|Z.D);
		if (Z.Cast == CStatue && Z.Age < FallAt && FMath::Abs(y) < 430.f && x > -300.f) { In = FallAt - Z.Age; Away = Sd*(y >= 0 ? 1. : -1.); return true; }
		if (Z.Cast == CChariot && FMath::Abs(y) < 330.f && x > 0.f && x < 2600.f) { In = x/2500.f; Away = Sd*(y >= 0 ? 1. : -1.); return true; }
		if (Z.Cast == CWave && Z.St != 2 && FMath::Abs(y) < WaveHalf + 60.f && x > 0.f && x < 1500.f) { In = x/1450.f; Away = -Z.D; return true; }
	}
	for (const FCaster& C : Men) if (C.H && C.Cast >= 0 && C.H->Team != H->Team && C.Stage == 1)
	{
		if (C.Cast == CHands && C.T < ClapAt && FVector::Dist2D(P, C.Spot) < 420.f) { In = ClapAt - C.T; const FVector F = C.Dir ^ Up; Away = F*(((P - C.Spot)|F) >= 0 ? 1. : -1.); return true; }
		if (C.Cast == CStar && FVector::Dist2D(P, C.Spot) < 900.f) { In = C.bShot ? .2f : 1.2f; Away = Flat(P - C.Spot); return true; }
		if (C.Cast == CSerpent && FVector::Dist2D(P, C.Spot) < 900.f) { In = float(FVector::Dist2D(P, C.Spot))/1500.f; Away = Up ^ Flat(P - C.Spot); return true; }
	}
	return false;
}

// ---------------------------------------------------------------- gathering
void AHeroMagic::WrathWind(FCaster& C)
{
	AHeroCharacter* H = C.H; const float Wd_ = Spell(C.Cast).Wind; const FVector P = H->GetActorLocation(), F = Flat(H->GetControlRotation().Vector()), Ft = Floor(P); auto Sw = [&](uint8 Pal, uint8 Where, float R0, float R1, float H0, float H1, int32 N, float Tn, float Wd) { FFxSwirl& s = Fx->Swirl(Pal, P, R0, R1, H0, H1, Wd_*1.08f, N, Tn, Wd); s.On = H; s.Where = Where; s.Len = .62f; };
	switch (C.Cast)
	{
	case CBlades: Sw(PalLight, 0, 250, 90, -60, 80, 8, .7f, 9); break;
	case CLash: Sw(PalFire, 1, 110, 8, -20, 0, 8, 1.6f, 10); Fx->Dust(Ft - F*120., 60, 6, 300, 70, PalSand, .8f, 40); break;
	case CRecall: Sw(PalGold, 1, 90, 6, -160, 0, 9, 1.4f, 8); break;
	case CThunder: Fx->Mark(GCrack, PalVolt, P, 230, 1.4f, .3f); Sw(PalVolt, 0, 260, 20, -70, 10, 10, .9f, 9); Fx->Dust(Ft, 200, 10, -380, 70, PalSand, .5f, 20); break;
	case CChariot: Sw(PalLight, 1, 170, 10, 300, 0, 11, .8f, 12); break;
	case CSerpent: Sw(PalSand, 3, 330, 20, 0, 6, 13, .8f, 15); Fx->Dust(Ft, 300, 14, -520, 90, PalSand, .6f, 20); break;
	case CWave: Sw(PalBlue, 4, 420, 120, 2, 60, 12, .5f, 17); break;
	case CBrand: Sw(PalFire, 1, 130, 5, -50, 0, 11, 1.7f, 8); break;
	case CHands: Sw(PalStone, 4, 280, 100, 2, 40, 9, .7f, 14); Fx->Dust(Ft, 150, 9, 200, 90, PalSand, .9f, 60); break;
	case CStar: { Sw(PalFire, 6, 280, 6, -40, 10, 14, 1.2f, 12); const int32 b = Fx->Shell(Ball, PalFire, H->Spot(6), FVector(.02f), FVector(.02f), 99, 3.f); Fx->At(b).Mode = 3; Fx->At(b).Life = 99; C.Got.Add(b); break; }
	case CStatue: Sw(PalGold, 1, 200, 8, 260, 0, 12, .8f, 13); Fx->Mark(GSun, PalGold, P, 300, .8f); break;
	default: break;
	}
}
void AHeroMagic::WrathWinding(FCaster& C, float Dt, float t, bool bTick)
{
	AHeroCharacter* H = C.H; const FVector P = H->GetActorLocation(), Look = H->GetControlRotation().Vector(), F = Flat(Look), Sd = Up ^ F, Ft = Floor(P);
	switch (C.Cast)
	{
	case CBlades:
		// the spear draws a half circle over his head and six swords slide out of the air along it
		for (int i = 0; i < 6; i++) if (C.T > .05f + i*.062f && C.Got.Num() <= i) { const int32 b = Fx->Solid(Sword, PalLight, P, FVector(1.1f), 99, 3); Set(Fx->At(b), TEXT("T"), 1.f); C.Got.Add(b); C.Ts.Add(C.T); const float a = (-75.f + 30.f*i)*PI/180.f; const FVector O = Sd*FMath::Sin(a) + Up*FMath::Cos(a), Q = P + Up*70. - F*42. + O*70.; Fx->Bloom(PalLight, Q, 70, .22f, 6, 5, .1f, .4f, O, .5f); Fx->Sparks(Q, O, 7, 620, 60, PalLight, 1.f, .35f); Fx->Lamp(Q, PalLight, 14, .14f, 600); }
		for (int i = 0; i < C.Got.Num(); i++) { FFxSolid& B = Fx->At(C.Got[i]); const float u = Out((C.T - C.Ts[i])/.20f, 2.6f), a = (-75.f + 30.f*i)*PI/180.f; const FVector O = Sd*FMath::Sin(a) + Up*FMath::Cos(a); B.P = P + Up*70. - F*42. + O*(18.f + 92.f*u); B.Q = Along(O, -F); B.S0 = B.S1 = FVector(.35f + .85f*u, 1.1f, 1.1f); Set(B, TEXT("T"), 1.f - u); Set(B, TEXT("Gain"), 1.f + 1.3f*(1.f - u)); } break;
	case CLash: Whip(C, Dt); break;
	case CRecall: if (bTick) { Fx->Sparks(H->Spot(1), F, 2, 300, 40, PalGold, 1.1f, .3f); Fx->Lamp(H->Spot(1), PalGold, 8 + 18*t, .1f, 600); } break;
	case CThunder:
		H->Skin(PalVolt, .3f + .95f*t, .12f); H->Shiver = .7f*t; if (bTick) { for (int i = 0; i < 2; i++) { const FVector O = Ring(R.FRand()*6.28f); Fx->Zap(Ft + O*R.FRandRange(120.f, 280.f)*(1.2f - .6f*t), P + O*20. + Up*R.FRandRange(-60.f, 60.f), 2.6f + 3.f*t, .08f, PalVolt, 1, .18f); } Fx->Lamp(P, PalVolt, 20 + 50*t, .08f, 1100); } break;
	case CChariot:
		if (bTick) Fx->Sparks(H->Spot(1), Up, 2, 260, 50, PalLight, 1.2f, .4f); if (C.T > .42f && !C.bShot)
		{
			// the butt of the spear on the floor, and the floor behind him comes open
			C.bShot = true; const FVector S = Ft + F*34. + Sd*30., Bk = Ft - F*430.; Fx->Mark(GCrack, PalLight, S, 260, 3.f, .05f); Fx->Mark(GWave, PalSand, S, 420, .4f); Fx->Dust(S, 24, 9, 620, 90, PalSand, 1.f, 60); Fx->Mark(GCrack, PalLight, Bk, 760, 4.f, .22f); Fx->Dust(Bk, 200, 14, 260, 130, PalSand, 1.4f, 260); Upheave(Bk, 300, 8, 1.0f, .5f, 1.9f); Fx->Swirl(PalLight, Bk, 330, 250, 0, 620, .55f, 11, .5f, 20).Len = .6f; Fx->Sparks(Bk, Up, 40, 1300, 420, PalLight, 1.7f, .8f); Fx->Lamp(Bk + Up*60., PalLight, 160, .5f, 1800); Fx->Shake(S, .5f, 2400); H->KickCam(-34.f);
		} break;
	case CSerpent: H->Shiver = .3f*t; if (bTick) { const FVector S = Ft + F*(120.f + 200.f*t); Fx->Dust(S, 40.f + 60.f*t, 2, 160, 90, PalSand, .9f, 160); Fx->Shake(S, .10f*t, 900); } if (C.T > .30f && !C.bShot) { C.bShot = true; Fx->Mark(GCrack, PalFire, Ft + F*320., 330, 4.f, .3f); } break;
	case CWave:
	{
		// ropes of water drawn up out of the floor and into his hands, like hauling a net
		const FVector L = H->Spot(3), Q = H->Spot(1); for (int i = 0; i < 9; i++) { const float y = (i - 4)*165.f, o = i*1.7f; const FVector A = Ft + F*(300.f - 40.f*FMath::Abs(i - 4)) + Sd*y, E = i%2 ? L : Q; TArray<FVector> S; TArray<float> W; for (int k = 0; k <= 16; k++) { const float s = k/16.f*Out(t*1.5f, 2.f); S.Add(FMath::Lerp(A, E, s) + Up*(FMath::Sin(s*PI)*(110.f + 60.f*FMath::Sin(o)) + 9.f*FMath::Sin(s*14.f - Clock*16.f + o)) + Sd*12.*FMath::Sin(s*9.f - Clock*11.f + o)); W.Add((i%3 == 0 ? 11.f : 4.f)*FMath::Sin(PI*FMath::Min(k/16.f*.9f + .08f, 1.f))); } Fx->Line(S, W, i%3 == 1 ? PalLight : PalBlue, i%3 == 0 ? .5f : 1.f, .22f); }
		if (bTick) { Fx->Dust(Ft + F*280. + Sd*R.FRandRange(-650.f, 650.f), 40, 2, 120, 80, PalIce, .6f, 160); H->Shiver = .5f*t; } break;
	}
	case CBrand: { const FVector T = H->Spot(1); if (bTick) { Fx->Sparks(T, Up, 2 + int32(4*t), 260, 160, t > .6f ? PalLight : PalFire, 1.1f, .4f); Fx->Lamp(T, PalFire, 12 + 50*t, .09f, 900); } Fx->Line({ T - F*6. - Up*10., T, T + F*3. + Up*9. }, { 3.f + 5.f*t, 4.f + 9.f*t, 2.f }, t > .55f ? PalLight : PalFire, .75f, .1f); break; }
	case CHands:
	{
		const FAimAt A = Aim(H, 2600, 170); C.Spot = A.Who ? Floor(A.Who->GetActorLocation() + A.Who->GetVelocity()*.22) : Aim(H, 2600, 0, true).P; if (bTick) { for (int q = -1; q <= 1; q += 2) { const FVector S = C.Spot + Sd*(560.*q); Fx->Dust(S, 60.f + 90.f*t, 2, 130, 110, PalSand, .8f, 170); } Fx->Shake(C.Spot, .12f*t, 1200); H->Shiver = .4f*t; } break;
	}
	case CStar: if (C.Got.Num()) { FFxSolid& B = Fx->At(C.Got[0]); B.P = P + F*46. + Up*(16.f + 5.f*FMath::Sin(C.T*22.f)*t); B.S0 = B.S1 = FVector(.05f + .17f*Out(t, 2.f)); Set(B, TEXT("Lit"), .4f*(1.f - t)); if (bTick) Fx->Lamp(B.P, PalFire, 18 + 24*t, .09f, 800); } break;
	case CStatue: StatueAim(C); if (H->Here()) { FVector A, D; float L; StatueLine(C, A, D, L); Lane(A, D, L, StatueHalf, PalGold, Sm(.05f, .30f, C.T)); } if (bTick) { Fx->Sparks(H->Spot(1), Look, 3, 900, 60, PalGold, 1.2f, .5f); Fx->Shake(P, .10f*FMath::Min(t, 1.f), 6000); } break;
	default: break;
	}
}

// ---------------------------------------------------------------- the whip, from the hand to the tip, as it lies at this moment
void AHeroMagic::Whip(FCaster& C, float Dt)
{
	AHeroCharacter* H = C.H; const FVector A = H->Spot(1), P = H->GetActorLocation(), Look = H->GetControlRotation().Vector(), F = Flat(Look), Sd = Up ^ F; constexpr int32 n = 44; TArray<FVector> L; L.SetNum(n + 1); L[0] = A; const float Ln_ = LashLen/n, Wd = Spell(CLash).Wind; float Fade = 1.f;
	if (C.Stage == 0)
	{
		// it runs out behind him along the floor, alive
		const float t = C.T/Wd, u = Out(t*1.15f, 1.7f); const FVector Bk = (Sd*.80 - F*.60).GetSafeNormal(), Bs = Up ^ Bk; for (int i = 1; i <= n; i++) { const float s = float(i)/n; const FVector D = (Bk*(s < .12f ? .5 : 1.) + Bs*.95*FMath::Sin(s*11.f - C.T*15.f)*(.25f + s*.8f) + Up*(s < .16f ? -1.1 : .10*FMath::Sin(s*17.f - C.T*21.f))).GetSafeNormal(); L[i] = L[i - 1] + D*Ln_*u*.72; L[i].Z = FMath::Max(L[i].Z, double(G(L[i]) + 8.f)); }
		for (C.Next2 -= Dt; C.Next2 <= 0; C.Next2 += .014f) { const FVector q = L[R.RandRange(5, n)]; Fx->Sparks(q, Up, 2, 260, 120, PalFire, 1.1f, .5f); if (R.FRand() < .5f) { FFxBit& b = Fx->Bit(1, PalFire, q + Up*14., Up*90., .34f, 16, 44); b.Var = 3; b.F1 = 28; b.Turn = 0; } if (R.FRand() < .3f) Fx->Mark(GScorch, PalFire, q, R.FRandRange(26.f, 48.f), 2.4f, .06f); }
	}
	else
	{
		// every bit of it is flung round by the bit before, a little later: that is all a whip is. Out to his right, over, and down the line he is looking along
		const FVector Fw = C.T > .235f ? C.Dir : Look, Ov = (Sd*.86 + Up*.50).GetSafeNormal(); for (int i = 1; i <= n; i++) { const float s = float(i)/n, w = Sm(0.f, 1.f, (C.T + .015f - .135f*s)/.105f), a = PI*.86f*(1.f - w); FVector D = Fw*FMath::Cos(a) + Ov*FMath::Sin(a); D += Up*.32*FMath::Sin(a)*(1.f - s); if (C.T > .30f) { const float g = C.T - .30f, k = FMath::Min(g*5.f, 1.f); D = C.Dir + Up*(-1.5*g*s) + Sd*.42*FMath::Sin(s*13.f - g*24.f)*k + Up*.16*FMath::Sin(s*9.f - g*19.f)*k; } L[i] = L[i - 1] + D.GetSafeNormal()*Ln_; L[i].Z = FMath::Max(L[i].Z, double(G(L[i]) + 7.f)); } Fade = 1.f - Sm(.40f, .52f, C.T);
	}
	C.Head = L[n]; auto Draw = [this](const TArray<FVector>& Q, float a, float g) { const int32 m = Q.Num(); TArray<float> W0, W1, W2; for (int i = 0; i < m; i++) { const float s = float(i)/(m - 1), th = 1.f - .80f*FMath::Pow(s, .8f); W0.Add(11.f*th*a); W1.Add(3.4f*th*a); W2.Add(30.f*(.35f + .65f*FMath::Sin(PI*FMath::Min(s + .05f, 1.f)))*(.6f + .4f*FMath::Sin(i*.9f + Clock*20.f))*a); } Fx->Line(Q, W2, PalFire, 0.f, .22f + g, a); Fx->Line(Q, W0, PalFire, .5f, .10f + g, a); if (g < .05f) Fx->Line(Q, W1, PalLight, .75f, .05f, a); };
	Draw(L, Fade, 0.f);
	if (C.Stage == 1 && C.T < .32f)
	{
		// the ground it has just crossed stays on fire in the air for a moment: a sheet between where it was and where it is
		if (C.Pts.Num() == n + 1) { TArray<FVector> Mid; Mid.SetNum(n + 1); for (int j = 1; j <= 3; j++) { for (int i = 0; i <= n; i++) Mid[i] = FMath::Lerp(C.Pts[i], L[i], j/4.); const TArray<FVector> K = Mid; After(.012f*(4 - j), [K, Draw, j] { Draw(K, .75f - .1f*(4 - j), .16f); }); } } for (int k = 1; k <= 3; k++) After(k*.022f, [L, k, Draw] { Draw(L, .8f - .2f*k, .15f*k); });
		if (C.T > .04f) for (int i = 8; i <= n; i += 6) { Fx->Sparks(L[i], (L[i] - L[i - 1]).GetSafeNormal(), 1, 700, 200, PalFire, 1.2f, .45f); if (i > 20) Fx->Lamp(L[i], PalFire, 22, .08f, 900); }
	}
	C.Pts = L; (void)P;
}

// ---------------------------------------------------------------- letting go
void AHeroMagic::WrathGo(FCaster& C)
{
	AHeroCharacter* H = C.H; const FVector P = H->GetActorLocation(), Look = H->GetControlRotation().Vector(), Ft = Floor(P); FVector F = Flat(Look); if (const AHeroCharacter* O = Locked_(H)) { const FVector d = O->GetActorLocation() - P; F = Flat(d + O->GetVelocity()*(C.Cast == CChariot ? d.Size()/2100. + .15 : C.Cast == CWave ? d.Size()/1700. : 0.)); } FVector Sd = Up ^ F; const uint8 Tm = H->Team; H->ActGo = 0; C.Next = C.Next2 = 0; C.N = 0; C.bShot = false; C.bClick = C.bRight = false; auto Pick = [&](AHeroCharacter* W) { if (!H->Far()) { H->TetherWho = W; H->Tell(DRope, 0, FVector::ZeroVector, W); } };
	switch (C.Cast)
	{
	case CBlades: Fx->Say(TEXT("BladesGo"), P, 1.f, 1.f, H->GetRootComponent()); Fx->Mark(GWave, PalLight, Ft, 420, .5f); Fx->Bloom(PalLight, P + Up*40., 230, .4f, 12, 8, .2f, 1.4f, F); H->KickCam(-18); C.Mask = 0; break;
	case CLash: Fx->Say(TEXT("SunlashGo"), P, 1.f); C.Dir = (Aim(H, LashLen, 60).P - H->Spot(1)).GetSafeNormal(); C.Got.Reset(); H->KickCam(-16); break;
	case CRecall:
	{
		const FVector T = H->Spot(1), D = (Aim(H, 9000, 40).P - T).GetSafeNormal(); FShot& S = Shoot(CRecall, H, T, D*7200., 18, 16, 3.f); S.Grav = 330; S.Body = Fx->Solid(HeroSpear, PalGold, T, FVector(1.12f), 99, 3); S.Trail = Fx->Trail(PalGold, 2.0f, .46f, 11, T, D); { const FVector Xs = (Up ^ D).GetSafeNormal(), Ys = D ^ Xs; for (int k = 0; k < 2; k++) for (int q = 0; q < 4; q++) After(q*.03f, [this, T, D, Xs, Ys, k, q] { TArray<FVector> L; TArray<float> W; for (int i = 0; i <= 30; i++) { const float s = i/30.f, a = s*17.f + k*PI; L.Add(T + D*(90. + 2300.*s) + (Xs*FMath::Cos(a) + Ys*FMath::Sin(a))*double(26.f + 60.f*s + 10.f*q)); W.Add(9.f*(1.f - q*.2f)*FMath::Sin(PI*FMath::Min(1.f, s + .08f))); } Fx->Line(L, W, k ? PalLight : PalGold, .55f, .12f + .05f*q); }); } Fx->Say(TEXT("RecallGo"), T, 1.f); Fx->Bloom(PalGold, T, 210, .32f, 11, 12, .1f, .8f, D, .6f); Fx->Swirl(PalGold, T, 14, 90, 0, 260, .28f, 7, 1.4f, 8, D); Fx->Dust(Ft, 40, 9, 520, 80, PalSand, .9f, 50); Fx->Shake(P, .3f, 1200); H->KickCam(-44); H->Rush = .5f; C.Had.Reset(); break;
	}
	case CThunder:
	{
		// one jagged line, and he is at the other end of it
		{ const FAimAt A = Aim(H, StepLen + 300.f, 170); if (A.Who) F = Flat(A.Who->GetActorLocation() - P); Sd = Up ^ F; } float L = FMath::Min(StepLen, Edge(P, F, Wall - 170.f)); for (const FZone& Z : Zones) if (Z.Cast == CSanc && !Z.bPop && Z.Team != Tm && FVector::Dist2D(Z.P, P) > Z.R) { const FVector d = Z.P - P; const float b = float(d|F), h = float((FVector(d.X, d.Y, 0) - F*b).Size()); if (h < Z.R && b > 0) L = FMath::Min(L, FMath::Max(60.f, b - FMath::Sqrt(Z.R*Z.R - h*h) - 60.f)); } if (FBarrow::bOn) L = FMath::Max(40.f, FBarrow::March(P, F, L)); const FVector A = P; const AHeroCharacter* Lo = Locked_(H); if (Lo) L = FMath::Min(L, float(FVector::Dist2D(Lo->GetActorLocation(), P)) + 260.f); FVector E = P + F*L; if (Lo) E.Z = FMath::Max(G(E) + 94.f, float(Lo->GetActorLocation().Z)); else if (FBarrow::bOn) E.Z = G(E) + 94.; C.From = A; C.Spot = E; if (!H->Far()) { H->SetActorLocation(E, false, nullptr, ETeleportType::TeleportPhysics); H->GetCharacterMovement()->Velocity = F*760.; if (E.Z > G(E) + 130.f) { H->GetCharacterMovement()->SetMovementMode(MOVE_Falling); H->Hang(1.f); } }
		Fx->Say(TEXT("ThunderGo"), FMath::Lerp(A, E, .6), 1.f); const float Wv = 1.f; TArray<FVector> J = { A }; const int32 Nj = FMath::Max(3, int32(L/240.f)); for (int i = 1; i < Nj; i++) J.Add(FMath::Lerp(A, E, double(i)/Nj) + Sd*R.FRandRange(-95.f, 95.f) + Up*R.FRandRange(-30.f, 55.f)); J.Add(E);
		for (int k = 0; k < 6; k++) After(k*.042f, [this, J, k, Wv] { for (int i = 0; i + 1 < J.Num(); i++) { Fx->Zap(J[i], J[i + 1], (k ? 15.f - 2.f*k : 24.f)*Wv, .13f, k%2 ? PalLight : PalVolt, k < 3 ? 2 : 1, .10f); if (k == 0) Fx->Zap(J[i], J[i + 1], 9.f, .20f, PalLight, 0, .05f); } });
		for (float d = 90.f; d < L; d += 170.f) { const FVector q = Floor(A + F*d + Sd*R.FRandRange(-40.f, 40.f)); Fx->Mark(GCrack, PalVolt, q, R.FRandRange(130.f, 210.f), 5.5f, .04f); Fx->Mark(GScorch, PalVolt, q, 90, 5.f, .04f); Fx->Dust(q, 26, 3, 420, 90, PalSand, 1.1f, 160); Fx->Sparks(q, Up, 6, 700, 260, PalVolt, 1.2f, .7f); } for (int i = 0; i < 4; i++) Fx->Lamp(FMath::Lerp(A, E, i/3.f), PalVolt, 170, .22f, 1700);
		Fx->Bloom(PalVolt, A, 260, .4f, 13, 10, .4f, .4f); Fx->Bloom(PalLight, E, 330, .45f, 14, 12, .2f, .5f); Fx->Mark(GWave, PalSand, E, 620, .5f); Fx->Dust(Floor(E), 60, 16, 1100, 120, PalSand, 1.3f, 60); Upheave(Floor(E), 130, 6, .6f, .8f, 1.5f); Fx->Shake(E, .7f, 3400); H->Skin(PalVolt, 1.25f, .16f); H->Volt = 1.f; H->Rush = 1.f; H->Ln.Slice = .8f; if (H->Here()) H->Ln.Neg = 1.f;
		for (float d = 160.f; d < L + 100.f; d += 320.f) React(KStorm, H, Floor(A + F*d), 150); { float Wt = 0; int32 Wi = -1; if (Walled(A, E, &Wt, &Wi)) Struck(Wi, 3.f, FMath::Lerp(A, E, double(Wt)), F, CThunder, H); }
		C.Had.Reset(); for (AHeroCharacter* O : TArray<AHeroCharacter*>(All)) if (O && O->Team != Tm && !O->bDown) { const FVector k = On(O->GetActorLocation(), A, E); if (Gap(O, k) > 135.f) continue; FHeroHit Q; Q.Damage = 26; Q.From = A; Q.Stun = .4f; Q.Push = Sd*(((O->GetActorLocation() - k)|Sd) >= 0 ? 260. : -260.) + Up*240.; Q.bHeavy = true; Q.ShieldCost = 40; Q.Cast = CThunder; Q.By = H; Q.Pal = PalVolt; if (Strike(O, Q)) { C.bShot = true; const FVector c = O->GetActorLocation(); O->Ln.Neg = 1.f; O->Volt = 1.f; Fx->Bloom(PalVolt, c, 260, .35f, 12, 11, .4f, .9f); for (int i = 0; i < 6; i++) After(.05f + i*.06f, [this, O] { if (!IsValid(O)) return; const FVector q = O->GetActorLocation(); Fx->Zap(q + R.VRand()*60., q + R.VRand()*80., 4.f, .09f, PalVolt, 1, .2f); }); } }
		if (C.bShot) HitStop(.06f); break;
	}
	case CChariot:
	{
		FZone& Z = Zone(CChariot, H, Ft - F*430., 250, 3.1f); Z.D = F; Z.Q = Along(F); Z.Got = { Fx->Solid(Chariot, PalLight, Z.P, FVector(1.f), 99, 3), Fx->Solid(Wheel, PalGold, Z.P, FVector(1.f), 99, 3), Fx->Solid(Wheel, PalGold, Z.P, FVector(1.f), 99, 3), Fx->Solid(EPiece::Horse, PalLight, Z.P, FVector(1.f), 99, 3), Fx->Solid(EPiece::Horse, PalLight, Z.P, FVector(1.f), 99, 3) }; for (int32 g : Z.Got) Set(Fx->At(g), TEXT("T"), 1.f); Z.Mark = Fx->Trail(PalGold, 1.1f, .34f, 6, Z.P, F); Z.Box = -1; Z.StT = 0; Z.V = FVector(float(Fx->Trail(PalLight, .6f, .32f, 5, Z.P, F)), float(Fx->Trail(PalLight, .6f, .32f, 5, Z.P, F)), 0);
		Fx->Say(TEXT("ChariotGo"), P, 1.f); Z.Loop = Fx->Say(TEXT("ChariotRun"), P, 1.f); const FVector Bk = Ft - F*430.; Fx->Bloom(PalLight, Bk, 520, .6f, 18, 22, 1.2f, .5f); Fx->Dust(Bk, 160, 20, 900, 170, PalSand, 1.6f, 380); Chunks(Bk, 12, 160, 700, 1000, .5f, 1.f); Fx->Lamp(Bk + Up*160., PalLight, 260, .5f, 2400); Fx->Shake(P, .8f, 3200); H->KickCam(-40); H->Shock(P, .8f); break;
	}
	case CSerpent:
	{
		C.Loop = Fx->Say(TEXT("SerpentRun"), P, .95f); Fx->Say(TEXT("SerpentGo"), P, 1.f); C.Spot = Ft + F*320. - Up*160.; C.Dir = F; C.Pts.Reset(); C.Got.Reset(); C.Mask = 0; C.Len = 0; C.Vib = 0; C.Prey = nullptr; for (int i = 0; i < 40; i++) C.Pts.Add(C.Spot - Up*(40.*i)); for (int i = 0; i < SnakeN; i++) C.Got.Add(Fx->Solid(SnakeBody, PalFire, C.Spot, FVector(1.f), 99, 3)); C.Got.Add(Fx->Solid(SnakeHead, PalFire, C.Spot, FVector(1.f), 99, 3)); C.Got.Add(Fx->Solid(SnakeJaw, PalFire, C.Spot, FVector(1.f), 99, 3));
		const FVector S = Ft + F*320.; Fx->Mark(GCrack, PalFire, S, 520, 6.f, .08f); Fx->Mark(GWave, PalSand, S, 700, .6f); Fx->Dust(S, 130, 22, 900, 170, PalSand, 1.7f, 520); Upheave(S, 210, 9, 1.0f, .7f); Chunks(S, 14, 120, 620, 950, .5f, .7f); Fx->Shake(S, .8f, 2800); H->Shock(S, .7f); break;
	}
	case CWave:
	{
		FZone& Z = Zone(CWave, H, Ft + F*230., WaveHalf, 2.55f); Z.D = F; Z.V = F*1450.; Z.Body = Fx->Solid(WaveM, PalBlue, Z.P, FVector(1.f), 99, 3); Set(Fx->At(Z.Body), TEXT("Ice"), 0.f); Set(Fx->At(Z.Body), TEXT("Wide"), 10.f); Z.Loop = Fx->Say(TEXT("WaveGo"), Z.P, 1.f); Fx->Dust(Z.P + F*160., 640, 18, 420, 130, PalIce, .8f, 380); Fx->Bloom(PalBlue, Z.P, 640, .6f, 18, 26, 1.0f, .3f); Fx->Mark(GWave, PalBlue, Z.P, 1100, .8f); Fx->Shake(P, .6f, 2600); H->KickCam(-46); H->Shock(P, .6f); break;
	}
	case CBrand:
	{
		AHeroCharacter* W = Aim(H, 2400, 190).Who; if (W && Walled(H->GetActorLocation(), W->GetActorLocation())) W = nullptr; Pick(W); if (H->Here() && !W) { if (AHeroHUD* U = Screen(H)) { U->Refund(CBrand); U->Tell(TEXT("Nobody there to brand")); } Fx->Say(TEXT("Clash"), H->Spot(1), .5f, .8f); C.T = 99; break; } H->KickCam(-28); break;
	}
	case CHands:
	{
		const FVector S = Floor(C.Spot); C.Spot = S; C.Dir = Sd; C.Got = { Fx->Solid(HandR, PalFire, S, FVector(1.f), 99, 3), Fx->Solid(HandL, PalFire, S, FVector(1.f), 99, 3) }; Fx->Say(TEXT("HandsGo"), S, 1.f); for (int q = -1; q <= 1; q += 2) { const FVector B = S + Sd*(620.*q); Fx->Mark(GCrack, PalFire, B, 430, 5.f, .08f); Fx->Mark(GWave, PalSand, B, 620, .6f); Fx->Dust(B, 130, 16, 700, 170, PalSand, 1.6f, 420); Upheave(B, 210, 8, 1.f, .6f, 2.2f); Chunks(B, 9, 120, 500, 900, .45f, .8f); Fx->Lamp(B + Up*80., PalFire, 90, .5f, 1400); } Fx->Shake(S, .7f, 3200); for (AHeroCharacter* O : All) if (O && O->Team != Tm && FVector::Dist2D(O->GetActorLocation(), S) < 620) if (AHeroHUD* U = Screen(O)) U->Warn(true, 1.f); break;
	}
	case CStar:
	{
		C.Loop = Fx->Say(TEXT("StarGo"), P, 1.f); C.Len = 0; C.Vib = 0; C.Spot = P + F*120. + Up*20.; C.bShot = false; C.Ts.Reset(); for (int i = 0; i < 12; i++) C.Got.Add(Fx->Solid(i%3, PalFire, C.Spot, FVector(.01f), 99, 3)); Fx->Bloom(PalFire, C.Spot, 260, .45f, 13, 12, -.4f, 1.2f); Fx->Shake(P, .4f, 1800); H->KickCam(-30); break;
	}
	case CStatue:
	{
		// from the rim of the arena behind them, back along his own line of sight
		StatueAim(C); FVector A0, D; float L0; StatueLine(C, A0, D, L0); const float Nr = float(FVector::Dist2D(A0, P)); FZone& Z = Zone(CStatue, H, A0, 300, FallAt + 2.1f); Z.D = D; Z.V = Floor(P + D*Edge(P, D, GodR)); Z.Q = Along(-D)*FQuat(Up, -.92f); Z.StT = 0; Z.Got = { Fx->Solid(StatueBody, PalGold, Z.V, FVector(GodS), 99, 3), Fx->Solid(StatueArm, PalGold, Z.V, FVector(GodS), 99, 3), Fx->Solid(Sword, PalLight, Z.V, FVector(GodS), 99, 3) }; for (int32 g : Z.Got) { Set(Fx->At(g), TEXT("T"), 1.f); Set(Fx->At(g), TEXT("Sc"), .030f); }
		Fx->Say(TEXT("StatueRise"), FMath::Lerp(P, Z.V, .35), 1.f); Fx->Say(TEXT("StatueSwing"), FMath::Lerp(P, Z.V, .25), 1.f, 1.f, nullptr, FallAt - .75f); const FVector Sp = H->Spot(1); Fx->Dart(Sp, Look, 500, 20, PalGold); Fx->Bloom(PalGold, Sp, 240, .4f, 12, 10, .1f, .8f, Look, .6f); Fx->Mark(GWave, PalGold, Ft, 700, .7f); H->KickCam(-30); Fx->Shake(P, .4f, 9000); for (AHeroCharacter* O : All) if (O && O->Team != Tm && FMath::Abs(float((O->GetActorLocation() - P)|(Up ^ D))) < 420.f && ((O->GetActorLocation() - P)|D) > Nr - 200.f) if (AHeroHUD* U = Screen(O)) U->Warn(true, 1.9f); break;
	}
	default: break;
	}
}

// ---------------------------------------------------------------- the serpent
void AHeroMagic::Snake(FCaster& C, float Dt, float Fade)
{
	// the body goes where the head has been
	if (C.Got.Num() < SnakeN + 2) return; const float Big = 1.30f; if (!C.Pts.Num() || FVector::Dist(C.Pts[0], C.Spot) > 26.) C.Pts.Insert(C.Spot, 0); while (C.Pts.Num() > 110) C.Pts.Pop(); int32 k = 0; float Run = float(FVector::Dist(C.Spot, C.Pts[0])); FVector A = C.Spot, B = C.Pts[0]; float Sg = Run, Back = 0.f;
	auto Walk = [&](float d, FVector& Tn) { while (Back + Sg < d && k + 1 < C.Pts.Num()) { Back += Sg; A = C.Pts[k]; B = C.Pts[++k]; Sg = float(FVector::Dist(A, B)); } Tn = (A - B).GetSafeNormal(1e-4, Up); return A + (B - A)*FMath::Clamp((d - Back)/FMath::Max(Sg, .01f), 0.f, 1.f); };
	for (int i = 0; i < SnakeN; i++) { FVector T; const float Tp = 1.f - .62f*FMath::Pow(float(i)/(SnakeN - 1), 1.7f); const FVector q = Walk(46.f + i*SnakeGap, T); FFxSolid& S = Fx->At(C.Got[i]); const FVector Sd = (Up ^ T).GetSafeNormal(1e-3, FVector::RightVector); S.P = q + Sd*FMath::Sin(C.Len*.010f - i*.75f)*24.*(float(i)/SnakeN); S.Q = FQuat(T, i*.4f)*Along(T, FMath::Abs(T.Z) > .95 ? C.Dir : Up); S.S0 = S.S1 = FVector(Big, Big*Tp, Big*Tp)*Fade; Set(S, TEXT("Heat"), C.Mask & 2 ? 1.f : .30f); }
	FVector T = (C.Spot - C.Pts[FMath::Min(3, C.Pts.Num() - 1)]).GetSafeNormal(1e-4, C.Dir); if (C.bShot && C.Prey) T = (T*.4 + Up*.9).GetSafeNormal(); FFxSolid& Hd = Fx->At(C.Got[SnakeN]); FFxSolid& Jw = Fx->At(C.Got[SnakeN + 1]); const FQuat Q = Along(T, FMath::Abs(T.Z) > .95 ? -C.Dir : Up); const FVector X = Q.GetAxisX(), Y = Q.GetAxisY(); Hd.P = C.Spot - X*40.; const float Gape = C.bShot ? .10f : .20f + .55f*C.Vib + .08f*FMath::Sin(Clock*9.f); Hd.Q = FQuat(Y, -Gape*.45f)*Q; Hd.S0 = Hd.S1 = FVector(Big*1.22f)*Fade; Jw.P = Hd.P; Jw.Q = FQuat(Y, Gape)*Q; Jw.S0 = Jw.S1 = FVector(Big*1.22f)*Fade; Set(Hd, TEXT("Heat"), 1.f); Set(Jw, TEXT("Heat"), .6f);
}

// ---------------------------------------------------------------- while it lasts
bool AHeroMagic::WrathHold(FCaster& C, float Dt)
{
	AHeroCharacter* H = C.H; const FVector P = H->GetActorLocation(), Look = H->GetControlRotation().Vector(), F = Flat(Look), Sd = Up ^ F, Ft = Floor(P); const uint8 Tm = H->Team;
	switch (C.Cast)
	{
	case CBlades:
	{
		// a wheel of swords turning behind his shoulders, every point where he looks
		const float In = Out(C.T/.34f, 2.4f), Al_ = C.bRight ? Out((C.T - C.Len)/.20f, 2.f) : 0.f; const FVector Mid = P + Up*72. - F*50., Rt = (Up ^ Look).GetSafeNormal(), Uv = Look ^ Rt; const int32 n = C.Got.Num(); C.Vib += Dt*(2.1f + 11.f*Al_*(1.f - Al_)); auto Slot_ = [&](int32 i) { return C.Vib + i*1.0472f; };
		for (int i = 0; i < n; i++) { if (C.Got[i] < 0) continue; FFxSolid& B = Fx->At(C.Got[i]); const float a0 = (-75.f + 30.f*i)*PI/180.f, a = Slot_(i), Rr = 112.f - 30.f*Al_ + 5.f*FMath::Sin(Clock*5.f + i); const FVector Fan = P + Up*70. - F*42. + (Sd*FMath::Sin(a0) + Up*FMath::Cos(a0))*110., Rg = Mid + (Rt*FMath::Sin(a) + Uv*FMath::Cos(a))*Rr + Look*(14.f*Al_); B.P = FMath::Lerp(Fan, Rg, In); const FVector To = (Aim(H, 6500, 30).P - B.P).GetSafeNormal(); B.Q = FQuat::Slerp(Along(Sd*FMath::Sin(a0) + Up*FMath::Cos(a0), -F), Along(To, Rt*FMath::Sin(a) + Uv*FMath::Cos(a)), In); B.S0 = B.S1 = FVector(1.2f, 1.1f, 1.1f); Set(B, TEXT("T"), 0.f); Set(B, TEXT("Pal"), C.Mask & 2 ? PalFire : C.Mask & 1 ? PalVolt : PalLight); Set(B, TEXT("Gain"), 1.35f + .9f*Al_); }
		if ((C.Next -= Dt) <= 0) { C.Next = .09f; const int32 i = R.RandRange(0, FMath::Max(n - 1, 0)); if (n && C.Got[i] >= 0) { const FVector q = Fx->At(C.Got[i]).P; Fx->Sparks(q + Look*60., Look, 1, 160, 30, C.Mask & 2 ? PalFire : PalLight, 1.f, .4f); if (C.Mask & 1) { const int32 j = (i + 1)%n; if (C.Got[j] >= 0) Fx->Zap(q, Fx->At(C.Got[j]).P, 3.f, .10f, PalVolt, 1, .16f); } } }
		auto Throw = [&](int32 i, float Wait) { FFxSolid& B = Fx->At(C.Got[i]); const FAimAt A = Aim(H, 6500, 46); const FVector To = A.Who ? A.Who->GetActorLocation() + Up*10. + A.Who->GetVelocity()*float(FVector::Dist(A.Who->GetActorLocation(), B.P))/7000.f : A.P, D = (To + R.VRand()*(Wait > 0 ? 26. : 4.) - B.P).GetSafeNormal(); FShot& S = Shoot(CBlades, H, B.P, D*7000., 16, 8, 1.f); S.Wait = Wait; S.Body = C.Got[i]; S.Beat = C.Mask; C.Got[i] = -1; const FVector q = B.P; S.Trail = Fx->Trail(C.Mask & 2 ? PalFire : C.Mask & 1 ? PalVolt : PalLight, .62f, .26f, 7, q, D); After(Wait, [this, q, D, H] { Fx->Say(TEXT("BladeThrow"), q, 1.f); Fx->Bloom(PalLight, q, 100, .2f, 7, 6, .1f, .5f, D, .6f); Fx->Sparks(q, D, 8, 1300, 90, PalLight, 1.f, .25f); if (IsValid(H)) H->KickCam(-13.f); }); C.N++; };
		if (C.T > (Locked_(H) ? .30f : 6.6f) && !C.bRight && !H->Far()) { H->Tell(DClick, 1); C.bRight = true; } if (C.bRight && C.Len <= 0.f) { C.Len = C.T; Fx->Say(TEXT("BladesWind"), P, .6f, 1.5f, H->GetRootComponent()); }
		if (C.bRight) { if (C.T > C.Len + .26f) { int32 k = 0; for (int i = 0; i < n; i++) if (C.Got[i] >= 0) Throw(i, .045f*k++); Fx->Shake(P, .35f, 1200); H->KickCam(-30); H->Rush = .6f; H->ActGo = 50.f; } }
		else if (C.bClick && C.T > C.Next2) { C.bClick = false; C.Next2 = C.T + .15f; int32 Bi = -1; float Bs = -2.f; for (int i = 0; i < n; i++) if (C.Got[i] >= 0) { const float s = FMath::Cos(Slot_(i) - .7f); if (s > Bs) { Bs = s; Bi = i; } } if (Bi >= 0) { Throw(Bi, 0.f); H->ActGo = .001f; } }
		return C.N >= 6;
	}
	case CLash:
		Whip(C, Dt); if (C.T >= .235f && !C.bShot)
		{
			C.bShot = true; const FVector A = H->Spot(1); C.Dir = (Aim(H, LashLen, 60).P - A).GetSafeNormal(); FVector E = A + C.Dir*double(LashLen); float Ln_ = LashLen; if (C.Dir.Z < -.01) { const float g = float((G(A) + 8.f - A.Z)/C.Dir.Z); if (g < LashLen) { const FVector S = A + C.Dir*double(g); E = S + F*double(LashLen - g); } } { float Wt = 0; int32 Wi = -1; if (Walled(A, E, &Wt, &Wi)) { E = FMath::Lerp(A, E, double(Wt)); Ln_ *= Wt; Struck(Wi, 3.f, E, C.Dir, CLash, H); } }
			// the crack: thin, white, at the very end of it
			for (int i = 0; i < 3; i++) { const FVector X = (Sd*FMath::Cos(i*1.05f + .4f) + Up*FMath::Sin(i*1.05f + .4f)); const float Lg = 330.f - 70.f*i; After(i*.012f, [this, E, X, Lg] { for (int k = 0; k < 4; k++) After(k*.016f, [this, E, X, Lg, k] { Fx->Line({ E - X*Lg*(1.f + .2f*k), E - X*Lg*.4, E, E + X*Lg*.4, E + X*Lg*(1.f + .2f*k) }, { .2f, 3.f, 7.f - 1.6f*k, 3.f, .2f }, PalLight, .75f, .05f + .2f*k); }); }); }
			Fx->Shell(Ball, PalLight, E, FVector(.12f), FVector(2.5f), .16f); Fx->Shell(Ball, PalFire, E, FVector(.2f), FVector(3.6f, 3.6f, 2.8f), .34f); Fx->Bloom(PalLight, E, 380, .26f, 14, 8, .1f, .2f); Fx->Bloom(PalFire, E, 460, .5f, 16, 17, .4f, .8f); Fx->Sparks(E, C.Dir, 60, 1700, 900, PalFire, 1.8f, .7f); Fx->Fire(E, 130, .6f); Fx->Lamp(E, PalLight, 260, .22f, 2200); Fx->Shake(E, .55f, 2600); H->KickCam(-58); H->Shock(E, .8f);
			for (float d = 150.f; d < Ln_; d += 130.f) { const FVector q = On(A + C.Dir*double(d), A, E); Fx->Mark(GScorch, PalFire, q, R.FRandRange(55.f, 90.f), 5.f, .04f); Fx->Sparks(Floor(q), Up, 5, 520, 160, PalFire, 1.2f, .7f); if (R.FRand() < .5f) { FFxBit& b = Fx->Bit(1, PalFire, Floor(q) + Up*40., Up*120., .55f, 60, 130); b.Var = 3; b.F1 = 30; b.Turn = 0; } } for (int i = 1; i <= 3; i++) Burn(H, FMath::Lerp(A, E, .28f*i + .14f), 95, 3.2f); for (int i = 1; i <= 4; i++) React(KFire, H, Floor(FMath::Lerp(A, E, .25f*i)), i == 4 ? 210.f : 120.f);
			for (FCaster& O : Men) if (O.Cast == CTether && O.H && O.H->Team != Tm && O.Prey && Gap(O.H, On(O.H->GetActorLocation(), A, E)) < 260.f) { O.T = 99.f; Fx->Say(TEXT("Clash"), O.Prey->GetActorLocation(), 1.f, .8f); }
			int32 Hits = 0; for (AHeroCharacter* O : TArray<AHeroCharacter*>(All)) if (O && O->Team != Tm && !O->bDown) { float u = 0; const FVector k = On(O->GetActorLocation(), A, E, &u); const float d = u*Ln_; const bool bTip = d > Ln_ - 250.f && Ln_ > 600.f; if (Gap(O, k) > (bTip ? 95.f : 58.f)) continue; FHeroHit Q; Q.Damage = bTip ? 34.f : d > 290.f ? 16.f : 6.f; Q.From = A; Q.Push = bTip ? F*1150. + Up*420. : d > 290.f ? F*430. + Up*90. : F*160.; Q.bHeavy = bTip; Q.ShieldCost = bTip ? 60 : 24; Q.Burn = bTip ? 1.6f : .8f; Q.Cast = CLash; Q.By = H; Q.Pal = PalFire; if (Strike(O, Q)) { Hits += bTip ? 2 : 1; Fx->Say(TEXT("SunlashHit"), O->GetActorLocation(), 1.f, bTip ? .95f : 1.15f); O->Ln.Sear = 1.f; } } if (Hits > 1) HitStop(.07f);
			for (AHeroCharacter* O : All) if (O && O->Here() && (O == H || FVector::Dist(O->GetActorLocation(), E) < 1500)) O->Ln.Sear = FMath::Max(O->Ln.Sear, O == H ? .75f : .5f);
		} break;
	case CRecall:
	{
		FFxSolid* B = C.Got.Num() ? &Fx->At(C.Got[0]) : nullptr; FShot* S = C.N == 0 ? Shots.FindByPredicate([&](const FShot& s) { return s.Cast == CRecall && s.By == H && !s.bDead; }) : nullptr; if (C.N == 0 && S) { C.Spot = S->P; C.From = S->V.GetSafeNormal(); } if (C.N == 0 && !S && !B) return true; const FVector Hd = H->Spot(2);
		if (C.N < 2)
		{
			// a thread of light from the spear to his empty hand, humming
			const FVector E = C.Spot - C.From*255.; const float d = float(FVector::Dist(E, Hd)); TArray<FVector> L, L3; TArray<float> W, W3; const FVector X = (Up ^ (E - Hd)).GetSafeNormal(); for (int i = 0; i <= 40; i++) { const float s = i/40.f; const FVector c0 = FMath::Lerp(Hd, E, s) - Up*FMath::Sin(s*PI)*FMath::Min(60.f, d*.02f); const float g = s*d*.012f - Clock*22.f, am = 9.f*FMath::Sin(s*PI); L.Add(c0 + X*am*FMath::Sin(g) + Up*am*FMath::Cos(g)); L3.Add(c0 - X*am*FMath::Sin(g) - Up*am*FMath::Cos(g)); W.Add(3.4f + 1.9f*FMath::Sin(s*24.f - Clock*18.f)); W3.Add(1.6f); } Fx->Line(L, W, PalGold, .55f, .09f, 1.f); Fx->Line(L3, W3, PalLight, .8f, .07f, 1.f); if (B && C.Len > 0) { const float q = C.T - C.Len; B->Q = FQuat(X, .12f*FMath::Exp(-q*5.f)*FMath::Sin(q*60.f))*FRotationMatrix::MakeFromZ(C.From).ToQuat(); Set(*B, TEXT("Gain"), 1.f + .35f*FMath::Sin(Clock*11.f)); if ((C.Next -= Dt) <= 0) { C.Next = .12f; Fx->Sparks(C.Spot, Up, 1, 160, 50, PalGold, 1.f, .6f); } }
			if (C.T < .22f) C.bClick = C.bRight = false; if (C.bRight || Spent(C, 4.6f))
			{
				if (S) { C.Got = { S->Body }; S->Body = -1; S->bDead = true; Fx->End(S->Trail); } C.N = 2; C.Len = C.T; C.Pts = { C.Spot }; C.Had.Reset(); C.bShot = false; C.Vib = FMath::Clamp(d/7600.f, .30f, .80f); H->ActGo = 50.f; if (UAudioComponent* U = Fx->Say(TEXT("RecallPull"), FMath::Lerp(C.Spot, Hd, .7), 1.f)) U->Play(FMath::Max(0.f, .75f - C.Vib)); C.Ids = { Fx->Trail(PalGold, 1.5f, .42f, 9, C.Spot, Hd - C.Spot), Fx->Trail(PalLight, .8f, .30f, 7, C.Spot, Hd - C.Spot) }; Fx->Mark(GCrack, PalGold, C.Spot, 210, 3.f, .05f); Fx->Dust(Floor(C.Spot), 30, 9, 500, 100, PalSand, 1.1f, 220); Chunks(C.Spot, 5, 30, 300, 600, .22f, .6f); Fx->Bloom(PalGold, C.Spot, 210, .35f, 11, 11, .5f, .8f); Fx->Shake(C.Spot, .3f, 1600); H->KickCam(26);
			} return false;
		}
		if (!B) return true; const float u = FMath::Min((C.T - C.Len)/C.Vib, 1.f), e = FMath::Pow(u, 1.9f); const FVector A = C.Pts[0], Old = C.Spot, Way = (Hd - A).GetSafeNormal(); C.Spot = FMath::Lerp(A, Hd, e) + Up*FMath::Sin(e*PI)*60.; B->P = C.Spot - Way*40.; {
			// end over end, a wheel of gold as tall as he is twice over, small enough for a hand again only at the very last
			const FVector Ax = (Up ^ Way).GetSafeNormal(); const float Sz = FMath::Lerp(2.7f, 1.12f, Sm(.80f, .98f, e)); const FQuat Tb = FQuat(Ax, -(C.T - C.Len)*36.f*(1.f - Sm(.90f, 1.f, e)))*FRotationMatrix::MakeFromZ(-Way).ToQuat(); B->Q = Tb; B->S0 = B->S1 = FVector(Sz); const FVector Tip = Tb.RotateVector(FVector::UpVector)*double(66.f*Sz); Fx->Follow(C.Ids[0], C.Spot + Tip); Fx->Follow(C.Ids[1], C.Spot - Tip); TArray<FVector> Rg; TArray<float> Rw; for (int i = 0; i <= 22; i++) { const float a = i*.2856f; Rg.Add(C.Spot + (Way*FMath::Cos(a) + Up*FMath::Sin(a))*double(66.f*Sz)); Rw.Add(4.5f*Sz*(i%2 ? 1.f : .6f)); } Fx->Line(Rg, Rw, PalGold, .5f, .10f); if (C.Spot.Z < G(C.Spot) + 260.) { Fx->Dust(Floor(C.Spot), 30, 1, 420, 110, PalSand, .8f, 80); }
		} Set(*B, TEXT("Gain"), 1.35f); Fx->Lamp(C.Spot, PalGold, 40, .08f, 900); Fx->Sparks(C.Spot, -Way, 2, 700, 120, PalGold, 1.2f, .5f);
		// it drags whatever hangs in the air along with it
		for (FZone& Z : Zones) if (!Z.bPop && FVector::Dist2D(On(Z.P, Old, C.Spot), Z.P) < Z.R + 90.f) { if (Z.Cast == CSmoke) Z.V = Flat(Way)*2100.; else if (Z.Cast == CFlame) { Z.P = Floor(Z.P + Flat(Way)*2600.*Dt); C.Mask |= 2; } else if (Z.Cast == CIce) C.Mask |= 4; } for (FShot& q : Shots) if (q.Cast == CSeek && q.Team != Tm && !q.bDead && FVector::Dist(q.P, C.Spot) < 420) { AHeroCharacter* Bk = q.By; q.Team = Tm; q.By = H; q.Prey = Bk; }
		for (AHeroCharacter* O : TArray<AHeroCharacter*>(All)) if (O && O->Team != Tm && !O->bDown && !C.Had.Contains(O) && Gap(O, On(O->GetActorLocation(), Old, C.Spot)) < 85.f) { FHeroHit Q; Q.Damage = 28; Q.From = O->GetActorLocation() - Way*90.; Q.Push = Flat(Way)*980. + Up*360.; Q.bHeavy = true; Q.ShieldCost = 60; Q.Burn = C.Mask & 2 ? 1.6f : 0.f; Q.Freeze = C.Mask & 4 ? 1.1f : 0.f; Q.Cast = CRecall; Q.By = H; Q.Pal = C.Mask & 4 ? PalIce : PalGold; if (Strike(O, Q)) { C.Had.Add(O); const FVector c = O->GetActorLocation(); Fx->Say(TEXT("RecallStick"), c, 1.f, 1.2f); Fx->Bloom(PalGold, c, 300, .4f, 13, 14, .1f, .9f, Way, .7f); Fx->Sparks(c, Way, 34, 1300, 420, PalGold, 1.6f, .5f); O->Ln.Slice = .8f; HitStop(.06f); } }
		if (u >= 1.f) { C.N = 3; H->ActGo = 0.f; for (int32 t : C.Ids) Fx->End(t); Fx->Drop(C.Got[0]); C.Got.Reset(); Fx->Say(TEXT("RecallCatch"), Hd, 1.f); Fx->Bloom(PalGold, Hd, 190, .3f, 11, 9, .1f, .9f, Way, .8f); Fx->Sparks(Hd, Way, 22, 700, 260, PalGold, 1.3f, .4f); Fx->Lamp(Hd, PalGold, 60, .2f, 900); Fx->Mark(GWave, PalSand, Ft, 260, .4f); Fx->Shake(P, .28f, 900); H->KickCam(-46); return true; } return false;
	}
	case CThunder:
	{
		// he comes out of it already facing back the way he came, when there is somebody there to face
		if (C.bShot && H->Here() && H->GetController()) { auto E = [](float t) { return 180.f*Sm(.04f, .26f, t); }; const float d = E(C.T) - E(C.T - Dt); if (d > 0) H->GetController()->SetControlRotation(H->GetControlRotation() + FRotator(0, d, 0)); } if ((C.Next -= Dt) <= 0) { C.Next = .05f; const float s = R.FRand(); const FVector q = Floor(FMath::Lerp(C.From, C.Spot, s)); Fx->Zap(q, q + Ring(R.FRand()*6.28f)*R.FRandRange(60.f, 190.f) + Up*8., 3.f, .09f, PalVolt, 1, .22f); if (C.T < .25f) Fx->Zap(P + R.VRand()*60., Ft + Ring(R.FRand()*6.28f)*120., 3.4f, .08f, PalVolt, 1, .2f); } break;
	}
	case CChariot: if (C.T > .06f && C.T < .4f) H->Shiver = .3f; break;
	case CSerpent:
	{
		const bool bBit = C.bShot; if (H->Far() && !H->FarMark.IsZero() && !bBit) { const FVector N = H->FarMark; C.Dir = Flat(N - C.Spot); C.Len += float(FVector::Dist(N, C.Spot)); C.Spot = N; }
		else if (!bBit)
		{
			const float Tu = 150.f*Dt, Yw = float(C.Dir.Rotation().Yaw), Go_ = H->GetControlRotation().Yaw, dY = [&] { if (const AHeroCharacter* O = Locked_(H)) return FMath::Clamp(FMath::FindDeltaAngleDegrees(Yw, float((O->GetActorLocation() - C.Spot).Rotation().Yaw)), -Tu*1.9f, Tu*1.9f); return FMath::Clamp(FMath::FindDeltaAngleDegrees(Yw, Go_), -Tu, Tu); }(); C.Dir = FRotator(0, Yw + dY, 0).Vector(); const float Em = Sm(.10f, .62f, C.T), Sp = (260.f + 1190.f*Em)*(1.f + .75f*C.Vib); FVector Q = C.Spot + C.Dir*Sp*Dt; C.Len += Sp*Dt; const float Stand = G(Q) + FMath::Lerp(-160.f, 430.f, Out(C.T/.34f, 2.f)), Swim = G(Q) + 62.f + 128.f*FMath::Cos(C.Len*.0062f); Q.Z = FMath::Lerp(Stand, Swim, Sm(.36f, .85f, C.T)); if (C.Vib > .05f) Q.Z = FMath::Lerp(float(Q.Z), G(Q) + 130.f, C.Vib); if (const AHeroCharacter* O = Locked_(H)) { const float Nr = Sm(900.f, 250.f, float(FVector::Dist2D(O->GetActorLocation(), Q))); if (Nr > 0.f && C.T > .5f) Q.Z = FMath::Lerp(Q.Z, FMath::Max(Q.Z, FMath::Min(O->GetActorLocation().Z, G(Q) + 1500.)), double(Nr)); } if (Q.Size2D() > Wall - 220) { const FVector g = Q.GetSafeNormal2D()*(Wall - 220); Q = FVector(g.X, g.Y, Q.Z); } C.Spot = Q;
		}
		if (C.bClick) { C.bClick = false; if (C.Vib < .05f && C.T > .5f && !bBit) { C.Vib = 1.f; Fx->Say(TEXT("SerpentGo"), C.Spot, .8f, 1.25f); } } C.Vib = FMath::Max(0.f, C.Vib - Dt*1.7f); if (C.Loop.IsValid()) C.Loop->SetWorldLocation(C.Spot);
		const bool bUnder = C.Spot.Z < G(C.Spot) + 30.f; if (bUnder != (C.N%2 == 1) && C.T > .3f) { C.N++; const FVector S = Floor(C.Spot); Fx->Mark(GCrack, PalFire, S, 300, 4.5f, .06f); Fx->Dust(S, 70, 13, 620, 140, PalSand, 1.4f, 260); Upheave(S, 120, 6, .7f, .8f, 1.6f); Chunks(S, 6, 60, 420, 760, .34f, .5f); Fx->Shake(S, .32f, 1700); }
		if ((C.Next -= Dt) <= 0) { C.Next = .05f; const FVector S = Floor(C.Spot); Fx->Dust(S - C.Dir*90., 60, 3, 260, 130, PalSand, 1.f, 90); Fx->Mark(GScorch, PalSand, S, 95, 3.5f, .05f); Fx->Sparks(C.Spot, -C.Dir, 2, 300, 200, C.Mask & 2 ? PalFire : PalSand, 1.5f, .6f); Fx->Shake(S, .06f, 1100); if (C.Mask & 2) Fx->Lamp(C.Spot, PalFire, 40, .1f, 900); } Snake(C, Dt, 1.f);
		if (InZone(CIce, C.Spot, -1, -40.f)) { Fx->Say(TEXT("IceBreak"), C.Spot, 1.f, .7f); for (int32 g : C.Got) Fx->Sparks(Fx->At(g).P, Up, 6, 400, 300, PalIce, 1.4f, .7f); return true; } if (!(C.Mask & 2) && InZone(CFlame, C.Spot, -1, 60.f)) { C.Mask |= 2; Fx->Say(TEXT("BlockFire"), C.Spot, .8f, .7f); }
		{ float Wt = 0; int32 Wi = -1; if (!bBit && C.Pts.Num() > 2 && Walled(C.Pts[2] + Up*60., C.Spot + C.Dir*70. + Up*60., &Wt, &Wi)) { Struck(Wi, 9.f, C.Spot, C.Dir, CSerpent, H, 900.f); if (Wi < 0) return true; }; }
		if (!bBit) { if (C.T > .5f) for (AHeroCharacter* O : TArray<AHeroCharacter*>(All)) if (O && O->Team != Tm && !O->bDown && !O->IsDashing() && Gap(O, C.Spot + C.Dir*70.) < 125.f + 60.f*C.Vib)
			{
				C.bShot = true; C.Prey = O; C.Ts = { C.T }; const FVector c = O->GetActorLocation(); FHeroHit Q; Q.Damage = C.Mask & 2 ? 45.f : 38.f; Q.From = C.Spot - C.Dir*120.; Q.Push = Up*1220. + C.Dir*140.; Q.bHeavy = true; Q.ShieldCost = 100; Q.Burn = C.Mask & 2 ? 2.f : 0.f; Q.Stun = .5f; Q.Cast = CSerpent; Q.By = H; Q.Pal = PalSand; const int32 r = Strike(O, Q); if (r != 2) C.Prey = nullptr; Fx->Say(TEXT("SerpentBite"), c, 1.f); Fx->Bloom(PalSand, c, 420, .5f, 16, 18, .7f, .6f); Fx->Sparks(c, Up, 50, 1500, 600, PalFire, 1.8f, .7f); Fx->Shell(Ball, PalSand, c, FVector(.4f), FVector(3.6f), .3f); Fx->Dust(Floor(c), 90, 18, 900, 160, PalSand, 1.6f, 320); Upheave(Floor(c), 190, 9, 1.f, .8f); Chunks(Floor(c), 10, 90, 600, 1000, .4f, .8f); Fx->Mark(GCrack, PalFire, c, 460, 5.f, .06f); Fx->Shake(c, .85f, 3000); React(KStone, H, Floor(c), 260); O->Shock(c, 1.f); O->Ln.Sand = 1.f; HitStop(.08f); break;
			} }
		else { const float q = C.T - C.Ts[0]; AHeroCharacter* O = C.Prey; const FVector To = O && IsValid(O) ? O->GetActorLocation() + Up*30. : C.Spot + Up*300.*Dt; if (O) C.Spot = FMath::Lerp(C.Spot, To, FMath::Min(1.f, Dt*22.f)); else C.Spot += (C.Dir*200. + Up*500.*(1.f - q*2.f))*Dt; if (q > (O ? .62f : .30f)) return true; return false; }
		if (C.T > 5.f) return true; return false;
	}
	case CWave: break;
	case CBrand:
	{
		AHeroCharacter* W = H->TetherWho; if (W && !C.bShot && C.T > .04f)
		{
			C.bShot = true; const FVector A = H->Spot(1), c = W->GetActorLocation() + Up*20., D = (c - A).GetSafeNormal(); FHeroHit Q; Q.Damage = 8; Q.From = A; Q.Push = D*150.; Q.ShieldCost = 20; Q.Burn = .5f; Q.Cast = CBrand; Q.By = H; Q.Pal = PalFire; const int32 r = Strike(W, Q); Fx->Say(TEXT("BrandGo"), c, 1.f); for (int k = 0; k < 5; k++) After(k*.02f, [this, A, c, k] { TArray<FVector> L; TArray<float> V; for (int i = 0; i <= 20; i++) { const float s = i/20.f; L.Add(FMath::Lerp(A, c, s)); V.Add((k ? 10.f : 17.f)*(1.f - .17f*k)*(.35f + .65f*s)); } Fx->Line(L, V, k ? PalFire : PalLight, k%2 ? .5f : .75f, .08f + .15f*k); }); Fx->Sparks(c, D, 40, 1000, 520, PalFire, 1.5f, .6f); Fx->Bloom(PalFire, c, 260, .4f, 13, 12, .1f, .6f, D); Fx->Shell(Ball, PalFire, c, FVector(.2f), FVector(1.9f), .2f); Fx->Dust(c, 20, 6, 220, 80, PalLight, .9f, 160); Fx->Lamp(c, PalFire, 130, .25f, 1300);
			if (r == 2) { Zones.RemoveAll([&](FZone& Z) { const bool b = Z.Cast == CBrand && Z.Team == Tm && Z.In.Num() && Z.In[0] == W; if (b) ZoneEnd(Z); return b; }); FZone& Z = Zone(CBrand, H, c, 60, 4.f); Z.In = { W }; Z.Mark = 0; Z.Hp = 0; W->Heat = FMath::Max(W->Heat, .5f); } else Fx->Say(TEXT("Clash"), c, .8f, .9f); } break;
	}
	case CHands:
	{
		// up out of the floor, a breath, and then exactly what he does with his own
		if (const AHeroCharacter* O = Locked_(H)) if (C.T < .78f) { const FVector g = Floor(O->GetActorLocation()); C.Spot = FMath::VInterpConstantTo(C.Spot, FVector(g.X, g.Y, FMath::Max(g.Z, O->GetActorLocation().Z - 300.)), Dt, 1300.f); }
		const float Up_ = Out(C.T/.40f, 2.6f)*(1.f + .05f*FMath::Sin(FMath::Min(C.T/.55f, 1.f)*PI)), Sh_ = Sm(.62f, .74f, C.T), Cl = C.T < ClapAt ? FMath::Pow(FMath::Clamp((C.T - .74f)/(ClapAt - .74f), 0.f, 1.f), 2.3f) : 1.f, Off = 620.f + 120.f*Sh_*(1.f - Cl) - 560.f*Cl; for (int i = 0; i < C.Got.Num() && i < 2; i++) { const float q = i ? -1.f : 1.f; FFxSolid& B = Fx->At(C.Got[i]); const FVector In_ = -C.Dir*q; const float Tr = 5.f*Sm(.4f, .7f, C.T)*(1.f - Cl); B.P = C.Spot + C.Dir*(q*Off) - Up*(700.f*(1.f - Up_)) + R.VRand()*Tr; B.Q = FQuat((In_ ^ Up).GetSafeNormal(), .20f*(1.f - Cl) - .28f*Sh_*(1.f - Cl))*Along(In_); B.S0 = B.S1 = FVector(6.6f); Set(B, TEXT("Heat"), .45f + .4f*Cl); } H->Shiver = .5f*(1.f - Cl);
		if ((C.Next -= Dt) <= 0 && C.T < ClapAt) { C.Next = .045f; for (int q = -1; q <= 1; q += 2) { const FVector S = C.Spot + C.Dir*(q*double(Off)); Fx->Dust(S, 130, 3, 240, 130, PalSand, 1.f, 120); if (R.FRand() < .4f) Chunks(S + Up*R.FRandRange(200.f, 500.f), 1, 90, 80, 20, .28f, .4f); } Fx->Shake(C.Spot, .10f + .25f*Cl, 1900); }
		if (C.T >= ClapAt && !C.bShot) { C.bShot = true; Clap(H, C.Spot, C.Dir); } return C.T > 1.22f;
	}
	case CStar:
	{
		// it goes where he looks, slowly, and everything that is not nailed down goes to it
		const float Dst = FMath::Min(170.f + 520.f*C.T, 1500.f); FVector To = P + Up*24. + Look*Dst; if (const AHeroCharacter* O = Locked_(H)) To = C.Spot + (O->GetActorLocation() - C.Spot).GetClampedToMaxSize(420.); To.Z = FMath::Clamp(To.Z, G(To) + 170., G(To) + (Locked_(H) ? 3000. : 900.)); if (To.Size2D() > Wall - 200) { const FVector g = To.GetSafeNormal2D()*(Wall - 200); To = FVector(g.X, g.Y, To.Z); } if (!C.bShot) C.Spot = H->Far() && !H->FarMark.IsZero() ? H->FarMark : FMath::VInterpTo(C.Spot, To, Dt, 5.f); const FVector S = C.Spot; if (C.Loop.IsValid()) C.Loop->SetWorldLocation(S); if (!C.bShot) C.Len = FMath::Min(1.f, C.Len + Dt*(H->Ru().Slow() ? .16f : .10f)); const float q = C.bShot ? C.T - C.Ts[0] : 0.f, Sz = (.95f + 1.15f*C.Len)*Out(C.T/.5f, 2.f)*(C.bShot ? FMath::Max(0.f, 1.f - Out(q/.20f, 1.6f)) : 1.f + .05f*FMath::Sin(Clock*17.f));
		if (C.Got.Num()) { FFxSolid& B = Fx->At(C.Got[0]); B.P = S; B.S0 = B.S1 = FVector(FMath::Max(Sz, .001f)); Set(B, TEXT("Lit"), C.Vib + (C.bShot ? 1.f : 0.f)); } C.Vib = FMath::Max(0.f, C.Vib - Dt*3.f);
		// bands of fire round its middle, tilted, each at its own speed
		if (Sz > .02f) for (int r = 0; r < 6; r++) { TArray<FVector> L; TArray<float> W; const FVector Ax = (Up*1. + Ring(r*1.1f + Clock*.35f)*.42).GetSafeNormal(), X = (Ax ^ Look).GetSafeNormal(1e-3, Sd), Y = Ax ^ X; const float Rr = Sz*100.f*(1.45f + .33f*r); for (int i = 0; i <= 40; i++) { const float s = i/40.f, a = s*5.2f + Clock*(7.f - .8f*r) + r*2.1f; L.Add(S + (X*FMath::Cos(a) + Y*FMath::Sin(a))*Rr*(1.f + .18f*s)); W.Add((r%2 ? 2.6f : 17.f*Sz)*FMath::Sin(PI*FMath::Clamp(s, .02f, .98f))); } Fx->Line(L, W, r%3 == 2 ? PalLight : PalFire, r%2 ? 1.f : r%4 ? .5f : 0.f, .10f + .05f*r); }
		for (int i = 1; i < C.Got.Num(); i++) { FFxSolid& B = Fx->At(C.Got[i]); const float u = C.bShot ? FMath::Min(1.f, FMath::Frac(C.Ts[0]*.62f + i*.0833f) + q*6.f) : FMath::Frac(C.T*.62f + i*.0833f), a = i*2.4f + u*8.f, Rr = 860.f*FMath::Pow(1.f - u, 1.25f); B.P = FVector(S.X, S.Y, FMath::Lerp(double(G(S) + 10.f), S.Z, double(FMath::Pow(u, 1.4f)))) + Ring(a)*Rr; B.Q = FQuat(FVector(FMath::Sin(i*2.f), .6f, FMath::Cos(i*1.f)).GetSafeNormal(), Dt*(3.f + 9.f*u))*B.Q; B.S0 = B.S1 = FVector((.16f + .10f*(i%4))*FMath::Min(1.f, u*8.f)*(1.f - Sm(.86f, 1.f, u))*(C.T < .4f ? C.T*2.5f : 1.f)); Set(B, TEXT("Heat"), u); }
		for (FFxBit& b : *Fx->All()) { const FVector d = S - b.P; const float l = float(d.Size()); if (l > 1050.f || l < 5.f) continue; const FVector n = d/l; b.V += (n*2400. + (Up ^ n)*1500.)*(1.f - l/1050.f)*Dt*2.2; if (l < 90.f) b.Age = b.Life; }
		if ((C.Next -= Dt) <= 0) { C.Next = .05f; if (!C.bShot) { const FVector g = Floor(S) + Ring(R.FRand()*6.28f)*R.FRandRange(300.f, 1000.f); Fx->Dust(g, 40, 2, 60, 90, PalSand, 1.2f, 90); Fx->Sparks(g, Flat(S - g) + Up*.3, 2, 700, 90, PalFire, 1.2f, .9f); Fx->Lamp(S, PalFire, 34 + 50*C.Len, .1f, 1500); Fx->Shake(S, .09f + .08f*C.Len, 1700); } } if ((C.Next2 -= Dt) <= 0 && !C.bShot) { C.Next2 = .34f; Fx->Swirl(PalFire, S, 620, 60, -40, 0, .6f, 7, .9f, 12).Len = .45f; Fx->Swirl(PalSand, Floor(S), 900, 120, 8, float(S.Z - G(S)) - 60.f, .7f, 7, .8f, 16).Len = .45f; }
		if (!C.bShot)
		{
			auto Eat = [&](float a, const FVector& q_) { C.Len = FMath::Min(1.f, C.Len + a); C.Vib = 1.f; Fx->Say(TEXT("StarFeed"), S, 1.f, .9f + .3f*C.Len); const int32 T = Fx->Trail(PalFire, 1.2f, .3f, 7, q_, S - q_); for (int i = 1; i <= 8; i++) After(i*.018f, [this, T, q_, S, i] { Fx->Follow(T, FMath::Lerp(q_, S, double(i/8.f))); if (i == 8) Fx->End(T); }); };
			for (FZone& Z : Zones) if ((Z.Cast == CFlame || Z.Cast == CSmoke) && !Z.bPop && Z.Life - Z.Age > .4f && FVector::Dist2D(Z.P, S) < 640.f + Z.R*.4f) { Z.bPop = true; Z.Life = FMath::Min(Z.Life, Z.Age + .3f); if (Z.Cast == CSmoke) Z.V = Flat(S - Z.P)*1500.; Eat(Z.Cast == CSmoke ? .16f : .09f, Z.P + Up*60.); break; }
			for (FShot& s : Shots) if (!s.bDead && s.Team != Tm && s.Wait <= 0 && s.Cast != CArrow && s.Cast != CRecall && FVector::Dist(s.P, S) < 520.f) { s.bDead = true; Fx->End(s.Trail); Fx->End(s.Trail2); if (s.Body >= 0) Fx->Drop(s.Body); Eat(s.Cast == CBolt ? .05f : .14f, s.P); }
			for (AHeroCharacter* O : All) if (O && O->Team != Tm && !O->bDown && !O->IsDashing() && O->CageT <= 0) { const FVector d = S - O->GetActorLocation(); const float l = float(d.Size2D()); if (l > StarPull || l < 60.f) continue; const float k = 1.f - l/StarPull; O->Tip(d, .02f + .05f*k); if (!O->Far()) O->GetCharacterMovement()->Velocity += Flat(d)*double((1500.f + 4200.f*k)*Dt); }
			H->Shiver = .35f + .4f*C.Len; if (C.T < .30f) C.bClick = false; if (C.bRight || Spent(C, H->Ru().Slow() ? 2.2f : 3.5f)) { C.bShot = true; C.Ts = { C.T }; if (C.Loop.IsValid()) C.Loop->FadeOut(.12f, 0.f); Fx->Say(TEXT("StarBurst"), S, 1.f); H->ActGo = 50.f; }
			return false;
		}
		if (q > .335f) { H->ActGo = 0.f; Supernova(H, S, C.Len); return true; } return false;
	}
	case CStatue: { H->Shiver = .2f; if (C.T < FallAt - .02f) { if ((C.Next -= Dt) <= 0) { C.Next = .07f; Fx->Sparks(H->Spot(1), Up, 2, 420, 60, PalGold, 1.2f, .5f); } } if (C.T > FallAt - .42f && !C.bShot) { C.bShot = true; H->ActGo = 50.f; } return C.T >= FallAt + .12f; }
	default: break;
	}
	return C.T >= Spell(C.Cast).Hold;
}
void AHeroMagic::WrathDone(FCaster& C)
{
	auto Let = [&](int32 g, float Life, const FVector& V) { FFxSolid& B = Fx->At(g); if (!B.bOn) return; B.Mode = 0; B.Age = .01f; B.Life = Life; B.V = V; B.W = R.VRand()*R.FRandRange(3.f, 9.f); B.bDust = true; };
	switch (C.Cast)
	{
	case CBlades: for (int32 g : C.Got) if (g >= 0) { Fx->At(g).bRang = true; Let(g, 1.5f, R.VRand()*220. + Up*160.); } break;        // he was stopped: they drop where they hang
	case CRecall: { for (FShot& S : Shots) if (S.Cast == CRecall && S.By == C.H && !S.bDead) { S.bDead = true; Fx->End(S.Trail); Fx->Drop(S.Body); } for (int32 g : C.Got) { Fx->Sparks(Fx->At(g).P, Up, 24, 500, 300, PalGold, 1.3f, .6f); Fx->Drop(g); } if (C.N == 2) for (int32 t : C.Ids) Fx->End(t); if (C.N != 3) Fx->Sparks(C.H->Spot(2), Up, 20, 300, 240, PalGold, 1.2f, .5f); break; }
	case CSerpent: if (C.Got.Num()) { Fx->Say(TEXT("SerpentFall"), C.Spot, 1.f); int32 i = 0; for (int32 g : C.Got) { const FVector q = Fx->At(g).P; Fx->Dust(q, 40, 6, 300, 150, PalSand, 1.5f, 60); Fx->Sparks(q, Up, 5, 300, 260, PalSand, 1.4f, .7f); if (q.Z > G(q) - 60.) Chunks(FVector(q.X, q.Y, FMath::Max(q.Z, double(G(q)))), 2, 40, 260, 260, .42f, C.Mask & 2 ? 1.f : .3f); if (i++ >= SnakeN) Let(g, 2.4f, C.Dir*260. + R.VRand()*140. + Up*220.); else Fx->Drop(g); } Fx->Shake(C.Spot, .4f, 1900); } break;
	case CHands: for (int32 g : C.Got) { const FVector q = Fx->At(g).P; const float Hh = FMath::Clamp(float(q.Z - G(q)) + 660.f, 0.f, 660.f); if (Hh > 60.f) { Fx->Say(TEXT("WallFall"), q, 1.f, .75f); for (int i = 0; i < 9; i++) Chunks(FVector(q.X, q.Y, G(q)) + Up*(Hh*(i + .5f)/9.f), 2, 130, 260, 120, .8f, .7f); Fx->Dust(q + Up*150., 130, 18, 420, 210, PalSand, 1.9f, 60); } Fx->Drop(g); } break;
	case CStar: for (int32 g : C.Got) Fx->Drop(g); if (C.Stage < 2 && C.Stage > 0) { Fx->Bloom(PalFire, C.Spot, 260, .5f, 12, 11, .4f, 1.f); Fx->Dust(C.Spot, 40, 8, 260, 130, PalStone, 1.4f, 80); } break;
	default: for (int32 g : C.Got) if (g >= 0) Fx->Drop(g); break;
	}
	C.Got.Reset();
}

// ---------------------------------------------------------------- the blows themselves
void AHeroMagic::Clap(AHeroCharacter* By, const FVector& P, const FVector& Sd)
{
	const FVector F = Sd ^ Up, Q0 = P + Up*300.; Fx->Say(TEXT("HandsClap"), P, 1.f); Fx->Shell(Ball, PalSand, Q0, FVector(.6f), FVector(3.f, 3.f, 6.f), .34f); Fx->Shell(Ball, PalSand, P, FVector(.8f), FVector(13.f, 13.f, 5.f), .55f); Fx->Bloom(PalSand, Q0, 900, .6f, 24, 34, .1f, .15f, Sd, 1.f); Fx->Bloom(PalFire, Q0, 620, .4f, 18, 14, .1f, .15f, Sd, 1.f); Fx->Mark(GCrack, PalFire, P, 900, 7.f, .06f); Fx->Mark(GWave, PalSand, P, 1500, .8f); Fx->Dust(P, 120, 34, 2100, 220, PalSand, 1.9f, 80);
	for (int i = 0; i < 16; i++) { const float a = i/16.f*6.28f; const FVector O = F*FMath::Cos(a) + Up*FMath::Sin(a); FFxBit& b = Fx->Bit(2, PalSand, Q0 + O*160., O*R.FRandRange(900.f, 1600.f), R.FRandRange(1.f, 1.7f), 90, 330); b.Drag = 3.f; } Fx->Sparks(Q0, F, 40, 1900, 700, PalFire, 2.f, .7f); Fx->Sparks(Q0, -F, 40, 1900, 700, PalFire, 2.f, .7f); Fx->Lamp(Q0, PalFire, 320, .4f, 2800); Chunks(Q0, 16, 120, 900, 500, .6f, 1.f); Upheave(P, 340, 12, 1.1f, .7f); Fx->Shake(P, 1.f, 6000);
	React(KStone, By, P, 360); int32 Hits = 0; for (AHeroCharacter* O : TArray<AHeroCharacter*>(All)) if (O && O->Team != By->Team && !O->bDown) { const FVector d = O->GetActorLocation() - P; if (FMath::Abs(d|Sd) > 420. || FMath::Abs(d|F) > 270. || d.Z > 640.) continue; FHeroHit Q; Q.Damage = 46; Q.From = O->GetActorLocation() + Sd*((d|Sd) >= 0 ? 200. : -200.); Q.Stun = .6f; Q.Push = Up*340.; Q.bHeavy = true; Q.ShieldCost = 100; Q.Cast = CHands; Q.By = By; Q.Pal = PalStone; if (Strike(O, Q)) { Hits++; O->Ln.Vise = 1.f; if (O->Here()) O->InkFlash(.13f); } }
	for (AHeroCharacter* O : All) if (O && O->Here() && FVector::Dist(O->GetActorLocation(), P) < 3200) { O->Shock(Q0, 1.4f); O->Ln.Vise = FMath::Max(O->Ln.Vise, .5f); } if (Hits) { HitStop(.11f); if (By->Here()) By->InkFlash(.12f); }
}
void AHeroMagic::Supernova(AHeroCharacter* By, const FVector& P, float Fed_)
{
	const float Rad = 560.f + 260.f*Fed_, k = 1.f + .7f*Fed_; const FVector G0 = Floor(P); Fx->Shell(Ball, PalLight, P, FVector(.4f), FVector(Rad*.0095f), .20f); Fx->Shell(Ball, PalFire, P, FVector(.5f), FVector(Rad*.0128f), .42f); Fx->Shell(Ball, PalSand, P, FVector(.5f), FVector(Rad*.021f, Rad*.021f, Rad*.008f), .7f); Fx->Fire(P, 330*k, 1.1f); for (int i = 0; i < 7; i++) { const FVector O = Ring(i*.8976f) + Up*R.FRandRange(-.2f, .6f); After(.02f + .015f*i, [this, P, O, Rad] { Fx->Fire(P + O*Rad*.45, Rad*.42f, 1.f); }); }
	Fx->Bloom(PalLight, P, Rad*1.9f, .5f, 26, 26, .15f, .3f); Fx->Bloom(PalFire, P, Rad*2.3f, .9f, 26, 46, .3f, .7f); Fx->Swirl(PalFire, P, 60, Rad*1.6f, -20, 40, .8f, 13, .7f, 30).Len = .5f; Fx->Sparks(P, FVector::ZeroVector, 130, 0, 2600, PalFire, 2.3f, 1.2f); Fx->Mark(GScorch, PalFire, G0, Rad*1.1f, 8.f, .08f); Fx->Mark(GCrack, PalFire, G0, Rad*1.4f, 7.f, .10f); Fx->Mark(GWave, PalFire, G0, Rad*2.2f, .6f); Fx->Mark(GWave, PalSand, G0, Rad*3.f, 1.f); Fx->Dust(G0, 200, 36, 2700, 230, PalSand, 1.8f, 90); Fx->Lamp(P, PalLight, 520, .3f, 4200); Fx->Lamp(P + Up*150., PalFire, 360, 1.f, 3600); Chunks(G0, 20, 260, 1500, 1200, .6f, 1.f); Upheave(G0, Rad*.55f, 12, 1.2f, .9f, 3.f); Fx->Shake(P, 1.f, 8000);
	FHeroHit Q; Q.Damage = 20.f + 32.f*Fed_; Q.From = P; Q.Push = FVector(1500.f*k, 0, 620.f); Q.bHeavy = true; Q.ShieldCost = 100; Q.Burn = 2.f; Q.Cast = CStar; Q.By = By; Q.Pal = PalFire; TArray<AHeroCharacter*> Had; Knock(FVector(P.X, P.Y, FMath::Min(P.Z, double(G(P) + 160.f))), Rad, By->Team, Q, &Had); React(KFire, By, G0, Rad); for (int i = 0; i < 6; i++) Burn(By, G0 + Ring(i*1.047f)*Rad*.55, 130, 4.f);
	for (AHeroCharacter* O : All) if (O && O->Here()) { const float d = float(FVector::Dist(O->GetActorLocation(), P)); if (d > 5200) continue; O->Shock(P, 1.8f); O->Heat = FMath::Max(O->Heat, d < Rad + 300.f ? 1.f : .5f); O->Flash(FLinearColor(1.f, .84f, .55f), .55f); if (O == By || Had.Contains(O)) O->InkFlash(.15f); } HitStop(.10f);
}
void AHeroMagic::Burst(FZone& Z)
{
	AHeroCharacter* W = Z.In.Num() ? Z.In[0] : nullptr; if (!W || !Z.By) return; const FVector P = W->GetActorLocation() + Up*20.; const float D = FMath::Clamp(Z.Hp*.7f, 4.f, 58.f), k = FMath::Clamp(D/22.f, .95f, 2.1f); Fx->Shell(Ball, PalLight, P, FVector(.2f), FVector(3.2f*k), .18f); Fx->Shell(Ball, PalFire, P, FVector(.3f), FVector(5.6f*k), .38f); Fx->Fire(P, 270*k, 1.0f); for (int q = 0; q < 8; q++) After(q*.022f, [this, P, k, q] { const float g = 1.f - q/8.f; const FVector B = Floor(P); Fx->Line({ B, B + Up*double(1100.f*k), B + Up*double(3000.f*k) }, { 120.f*k*g, 95.f*k*g, 14.f*g }, PalFire, .35f, .12f + .02f*q); Fx->Line({ B, B + Up*double(1000.f*k), B + Up*double(2600.f*k) }, { 58.f*k*g, 46.f*k*g, 5.f*g }, PalLight, .7f, .08f + .02f*q); }); for (int i = 0; i < 10; i++) { const FVector X = Ring(i*.628f + .2f); Fx->Dart(P, (X + Up*.5).GetSafeNormal(), 700.f*k, 14, i%2 ? PalFire : PalLight); } int32 n = 0; for (int p = 0; p < 11; p++) if (Z.Mark & (1 << p)) { Fx->Bloom(uint8(p), P, (520.f + 90.f*n)*k, .55f + .05f*n, 14, 16, .3f + .2f*n, .5f); Fx->Sparks(P, Up, 26, 900, 1100*k, uint8(p), 1.9f, .9f); n++; } Fx->Bloom(PalFire, P, 480*k, .5f, 16, 18, .4f, .8f); for (int i = 0; i < 12; i++) { const float a = i*.5236f; const FVector X = Ring(a); TArray<FVector> L = { P + X*40., P + X*(260.*k) + Up*20., P + X*(520.*k) }; for (int q = 0; q < 5; q++) After(q*.02f, [this, L, q, i] { Fx->Line(L, { 5.f, 15.f - 3.f*q, .3f }, i%2 ? PalLight : PalFire, .75f, .05f + .18f*q); }); }
	Fx->Mark(GSun, PalFire, P, 560*k, .8f); Fx->Mark(GScorch, PalFire, P, 260*k, 5.f, .06f); Fx->Mark(GWave, PalSand, P, 760*k, .6f); Fx->Dust(Floor(P), 70, 18, 1300*k, 140, PalSand, 1.4f, 80); Fx->Lamp(P, PalLight, 260*k, .4f, 2400); Fx->Shake(P, .5f + .3f*k, 3600);
	AHeroCharacter* By = Z.By; FHeroHit Q; Q.Damage = D; Q.From = P + Up*5.; Q.bNoBlock = Q.bHeavy = true; Q.Push = Up*(300.f + 260.f*k); Q.Burn = 1.f; Q.Cast = CBrand; Q.By = By; Q.Pal = PalFire; const uint8 Tm = Z.Team; After(0.f, [this, W, By, Q, P, k, Tm] { if (!IsValid(W) || !IsValid(By)) return; if (!W->bDown && Strike(W, Q) == 2) { W->Shock(P, 1.2f); W->Heat = 1.f; if (k > .9f) { HitStop(.08f); if (W->Here() || By->Here()) (W->Here() ? W : By)->InkFlash(.09f); } } FHeroHit S = Q; S.Damage = Q.Damage*.45f; S.bNoBlock = false; S.Push = FVector(700, 0, 260); TArray<AHeroCharacter*> Had = { W }; Knock(P, 330.f*k, Tm, S, &Had); React(KFire, By, Floor(P), 240.f*k); });
}
/** the spot under his crosshair; nothing pulls it towards anybody, except for the ones who play by themselves */
void AHeroMagic::StatueAim(FCaster& C)
{
	AHeroCharacter* H = C.H; if (H->Far() && !H->FarMark.IsZero()) { C.Spot = Floor(H->FarMark); return; } const FAimAt A = Aim(H, 25000, H->bPuppet ? 160.f : 0.f); C.Spot = Floor(A.Who ? A.Who->GetActorLocation() + (H->bPuppet ? A.Who->GetVelocity()*.35 : FVector::ZeroVector) : A.P);
}
void AHeroMagic::StatueLine(const FCaster& C, FVector& A, FVector& D, float& L) const
{
	const FVector P = C.H->GetActorLocation(); const float Ds = float(FVector::Dist2D(C.Spot, P)); D = Ds > 150.f ? Flat(C.Spot - P) : Flat(C.H->GetControlRotation().Vector()); if (C.H->Far() && C.Dirs.Num()) D = C.Dirs[0]; const float Rim = Edge(P, D, 12400.f); A = Floor(P + D*double(FMath::Clamp(Ds - 1600.f, 300.f, FMath::Max(300.f, Rim - 8000.f)))); L = FMath::Min(Edge(A, D, GodR), Edge(A, D, Wall - 60.f));
}
/** two edges on the floor with everything between them about to be hit. They climb steps and stop at walls */
void AHeroMagic::Lane(const FVector& A, const FVector& D, float L, float Half, uint8 Pal, float K)
{
	if (K <= .01f || L < 100.f) return; const FVector Sd = Up ^ D, E = Fx->Viewer(); const float St = 50.f; const int32 n = FMath::Max(2, FMath::CeilToInt(L*K/St)); TArray<FVector> Q; TArray<float> W; auto Out_ = [&] { if (Q.Num() > 1) Fx->Line(Q, W, Pal, .9f, .12f); Q.Reset(); W.Reset(); };
	auto Put = [&](const FVector& p) { FVector q = p; if (FBarrow::Solid(q)) { Out_(); return; } { const float g = G(q), a = FMath::Max(FMath::Max(G(q + D*26.), G(q - D*26.)), FMath::Max(G(q + Sd*26.), G(q - Sd*26.))); q.Z = a > g + 2.f && a < g + 45.f ? a + 12.f : g + 7.f; } if (Q.Num() && FMath::Abs(q.Z - Q.Last().Z) > 75.) Out_(); Q.Add(q); W.Add(FMath::Clamp(float(FVector::Dist(q, E))*.0036f, 4.5f, 26.f)); };
	for (int s = -1; s <= 1; s += 2) { for (int i = 0; i <= n; i++) Put(A + D*double(FMath::Min(i*St, L*K)) + Sd*double(s*Half)); Out_(); } for (int i = 0; i <= 14; i++) Put(A + Sd*double(Half*(i/7.f - 1.f))); Out_();
}
void AHeroMagic::StatueFall(FZone& Z)
{
	// sixty metres of bronze lands along one line
	const FVector A = Z.P, D = Z.D, Sd = Up ^ D; const float L = FMath::Min(float(FVector::Dist2D(Z.V, A)), Edge(A, D, Wall - 80.f)); const FVector E = A + D*double(L); AHeroCharacter* By = Z.By; const uint8 Tm = Z.Team; { static const bool bTally = FParse::Param(FCommandLine::Get(), TEXT("Tally")); if (bTally) UE_LOG(LogTemp, Display, TEXT("HERO tally blade of %s from %.0f %.0f towards %.3f %.3f, %.0f long"), By ? *By->Called() : TEXT("-"), A.X, A.Y, D.X, D.Y, L); } FVector Ear_ = A; for (AHeroCharacter* O : All) if (O && O->Here()) Ear_ = On(O->GetActorLocation(), A, E); Fx->Say(TEXT("StatueHit"), Ear_, 1.f); const int32 n = FMath::Clamp(int32(L/520.f), 3, 26);
	for (int i = 0; i <= n; i++) { const FVector q = FMath::Lerp(A, E, double(i)/n); const float w = i*.010f; After(w, [this, q, Sd, D, i] { Fx->Mark(GCrack, PalGold, q, 620, 8.f, .07f); Fx->Mark(GScorch, PalGold, q, 330, 7.f, .05f); for (int s = -1; s <= 1; s += 2) { const FVector S = Sd*double(s); for (int k = 0; k < 7; k++) { FFxBit& b = Fx->Bit(2, PalSand, q + S*R.FRandRange(120.f, 300.f) + D*R.FRandRange(-260.f, 260.f) + Up*50., S*R.FRandRange(900.f, 2700.f) + Up*R.FRandRange(60.f, 520.f), R.FRandRange(1.3f, 2.4f), 110, 390); b.Drag = 2.2f; b.Var = R.RandRange(0, 1); b.F1 = 40; } const int32 k = Fx->Solid(Slab1 + i%3, PalStone, q + S*R.FRandRange(320.f, 420.f), FVector(R.FRandRange(1.2f, 2.1f)), 3.4f, 1); FFxSolid& B = Fx->At(k); B.High = R.FRandRange(40.f, 150.f); B.Q = FQuat(Up, D.Rotation().Yaw*PI/180.f); B.W = (D*double(-s))*R.FRandRange(.5f, .95f); B.Heat = 1.f; } Fx->Sparks(q, Up, 14, 1900, 1300, PalGold, 2.2f, 1.1f); if (i%2 == 0) Chunks(q, 5, 220, 1100, 1300, .75f, 1.f); if (i%4 == 0) { Fx->Lamp(q + Up*160., PalLight, 380, .55f, 3000); Fx->Bloom(PalGold, q, 900, .7f, 16, 32, .6f, .25f); } }); }
	Fx->Mark(GWave, PalSand, A, 2600, 1.2f); for (AHeroCharacter* O : All) if (O && O->Here()) { O->Trauma = AHeroCharacter::MostShake; O->Shock(Ear_, 1.8f); O->Flash(FLinearColor(1.f, .90f, .66f), .45f); O->Rush = .8f; if (By == O || FVector::Dist2D(On(O->GetActorLocation(), A, E), O->GetActorLocation()) < 1500) O->InkFlash(.17f); }
	After(0.f, [this, A, E, Sd, By, Tm, L] { if (!IsValid(By)) return; for (float d = 0; d < L; d += 520.f) React(KStone, By, FMath::Lerp(A, E, double(d/L)), 420); for (AHeroCharacter* O : TArray<AHeroCharacter*>(All)) if (O && O->Team != Tm && !O->bDown) { const FVector c = O->GetActorLocation(), k = On(c, A, E); const FVector v(c.X - k.X, c.Y - k.Y, 0); const float w = float(v.Size()); if (w > 1000.f || c.Z > G(c) + 900.) continue; const bool bIn = w < StatueHalf + 30.f; const FVector W = (v|Sd) >= 0 ? Sd : -Sd; FHeroHit Q; Q.Damage = bIn ? 60.f : 0.f; Q.From = k + Up*400.; Q.Push = W*(bIn ? 1500. : 1000.) + Up*(bIn ? 720. : 380.); Q.bNoBlock = true; Q.bHeavy = bIn; Q.bCast = bIn; Q.Stun = bIn ? .5f : 0.f; Q.Cast = CStatue; Q.By = By; Q.Pal = PalGold; Strike(O, Q); } HitStop(.13f); });
}

// ---------------------------------------------------------------- what flies
bool AHeroMagic::WrathLand(FShot& S, AHeroCharacter* Who, const FVector& N)
{
	const FVector P = S.P, D = S.V.GetSafeNormal(); FHeroHit H; H.By = S.By; H.From = P - D*60.; H.Cast = S.Cast; H.Damage = S.Dmg; if (S.Cast == CBlades)
	{
		H.bCast = false; H.ShieldCost = 9; H.Pal = S.Beat & 2 ? PalFire : S.Beat & 1 ? PalVolt : PalLight; H.Push = D*210.; if (S.Beat & 1) { H.Damage += 3; H.Stun = .18f; } if (S.Beat & 2) H.Burn = 1.2f; const int32 r = Who ? Strike(Who, H) : 0; Fx->Say(TEXT("BladeHit"), P, 1.f); Fx->Bloom(H.Pal, P, 150, .26f, 9, 7, .1f, .4f, N); Fx->Sparks(P, N, 20, 1000, 420, H.Pal, 1.3f, .4f); Fx->Lamp(P, H.Pal, 40, .16f, 800); Fx->Shake(P, .12f, 1100); FFxSolid& B = Fx->At(S.Body); B.P = P - D*70.; B.Q = Along(D); B.S0 = B.S1 = FVector(1.2f, 1.1f, 1.1f);
		if (r == 2) { Who->Ln.Slice = FMath::Max(Who->Ln.Slice, .5f); FZone& Z = Zone(CBlades, S.By, P, 20, 1.5f); Z.Body = S.Body; Z.In = { Who }; const FTransform T = Who->GetActorTransform(); Z.V = T.InverseTransformPosition(FVector(Core(Who, P)) - D*62.); Z.D = T.InverseTransformVectorNoScale(D); }
		else if (r == 1) { B.Mode = 0; B.Age = .01f; B.Life = 1.4f; B.bRang = true; B.V = N*420. + R.VRand()*200. + Up*320.; B.W = R.VRand()*16.f; } else { B.Mode = 5; B.Age = 0; B.Life = 2.4f; if (N.Z > .5f) { Fx->Mark(GCrack, PalLight, P, 90, 2.4f, .05f); Fx->Dust(P, 12, 4, 200, 60, PalSand, .8f, 60); } } if (S.Beat & 2) After(0.f, [this, By = S.By, P] { React(KFire, By, Floor(P), 90); }); return true;
	}
	if (S.Cast == CRecall)
	{
		H.Pal = PalGold; H.Push = D*520. + Up*140.; H.ShieldCost = 30; H.bHeavy = true; if (Who) { Strike(Who, H); HitStop(.04f); } FVector Q = P; if (Who) { Q = P + Flat(D)*130.; Q.Z = G(Q) + 30.; } Fx->Say(TEXT("RecallStick"), P, 1.f); Fx->Bloom(PalGold, P, 270, .4f, 13, 13, .3f, .8f, N); Fx->Sparks(P, N, 34, 1200, 520, PalGold, 1.6f, .6f); Fx->Lamp(P, PalGold, 90, .25f, 1200); Fx->Shake(P, .4f, 2200); Fx->Mark(GCrack, PalGold, Q, 240, 4.5f, .05f); Fx->Mark(GWave, PalSand, Q, 380, .45f); Fx->Dust(Floor(Q), 34, 10, 620, 110, PalSand, 1.2f, 160); Chunks(Floor(Q), 6, 40, 420, 640, .26f, .7f);
		FCaster* C = S.By ? Man(S.By) : nullptr; if (!C || C->Cast != CRecall || C->N) { Fx->Drop(S.Body); return true; } C->N = 1; C->Spot = Q; C->From = (D + (N.Z > .5f || Who ? Up*-.35 : FVector::ZeroVector)).GetSafeNormal(); C->Len = C->T; C->Got = { S.Body }; Fx->At(S.Body).S0 = Fx->At(S.Body).S1 = FVector(2.5f); Fx->At(S.Body).P = Q - C->From*132.; Fx->At(S.Body).Q = FRotationMatrix::MakeFromZ(C->From).ToQuat(); return true;
	}
	return false;
}
void AHeroMagic::WrathShot(FShot& S, float Dt)
{
	if (S.Body < 0) return; FFxSolid& B = Fx->At(S.Body); const FVector D = S.V.GetSafeNormal(); B.P = S.P - D*(S.Cast == CRecall ? 120. : 50.); if (S.Cast == CRecall) B.S0 = B.S1 = FVector(FMath::Lerp(1.12f, 2.5f, Sm(.01f, .10f, S.Age))); B.Q = S.Cast == CRecall ? FQuat(D, S.Age*16.f)*FRotationMatrix::MakeFromZ(D).ToQuat() : FQuat(D, S.Age*46.f)*Along(D); if (S.bHang) return;
	if (S.Cast == CBlades) { Fx->Dart(S.P, D, 240.f, 9.f, S.Beat & 2 ? PalFire : S.Beat & 1 ? PalVolt : PalLight); for (FShot& O : Shots) if (&O != &S && !O.bDead && O.Team != S.Team && O.Cast == CBolt && FVector::Dist(On(O.P, S.P, S.P + S.V*Dt), O.P) < 130.f) { O.bDead = true; Fx->End(O.Trail); Fx->End(O.Trail2); Fx->Say(TEXT("BladeHit"), O.P, .8f, 1.2f); Fx->Sparks(O.P, Up, 18, 600, 520, PalLight, 1.3f, .4f); Fx->Bloom(PalLight, O.P, 110, .24f, 8, 6, .1f, .6f); } } else { Fx->Dart(S.P, D, 330.f, 14.f, PalGold); if (R.FRand() < Dt*60.f) Fx->Sparks(S.P, -D, 1, 300, 60, PalGold, 1.1f, .4f); }
}

// ---------------------------------------------------------------- what stays
void AHeroMagic::WrathZone(FZone& Z, float Dt, float k, float Left)
{
	Z.HitT = FMath::Max(0.f, Z.HitT - Dt*3.f); AHeroCharacter* By = Z.By; const FVector D = Z.D, Sd = Up ^ D;
	switch (Z.Cast)
	{
	case CBlades: { AHeroCharacter* W = Z.In.Num() ? Z.In[0] : nullptr; if (!W || !IsValid(W) || W->bDown || Z.Body < 0) { Z.Life = Z.Age; break; } const FTransform T = W->GetActorTransform(); FFxSolid& B = Fx->At(Z.Body); B.P = T.TransformPosition(Z.V); B.Q = Along(T.TransformVectorNoScale(D)); Set(B, TEXT("T"), Sm(.35f, 0.f, Left)); if (Left < .05f) Fx->Sparks(B.P, Up, 10, 260, 200, PalLight, 1.f, .4f); break; }
	case CChariot:
	{
		// out of the floor, over his head, and away
		constexpr float Big = 1.75f; const float Sp = 2600.f*(.45f + .55f*Sm(0.f, .5f, Z.Age)); if (!Z.bPop) Z.Next2 += Sp*Dt; const float s = Z.Next2; const FVector Q0 = Z.P; auto Hi = [](float x) { return x < 0 ? -200.f : x < 1300.f ? 360.f*FMath::Sin(PI*FMath::Pow(FMath::Clamp(x/1300.f, 0.f, 1.f), .85f)) + FMath::Min(0.f, x*.9f - 200.f) : 0.f; }; if (Z.N == 0) { Z.Hp = float(Z.P.X); Z.Froze0 = Z.P; Z.N = 1; } const FVector St = Z.Froze0; const float Bob = s > 1300.f ? 14.f*FMath::Abs(FMath::Sin(s*.0075f)) : 0.f; Z.P = Floor(St + D*double(s)); const float h = Hi(s) + Bob + (Z.St == 9 ? 900.f*FMath::Square(1.f - Left/1.f) : 0.f), Pt = s < 1300.f ? FMath::Atan2(Hi(s + 40.f) - Hi(s - 40.f), 80.f) : .03f*FMath::Sin(s*.0150f), Ap = 1.f - Out(Z.Age/.30f, 1.8f), Gn = Z.bPop ? 1.f - FMath::Clamp(Left/.45f, 0.f, 1.f) : 0.f; const FQuat Q = FQuat(Sd, -Pt)*Along(D); const FVector C0 = Z.P + Up*(h + 55.f*Big); auto At_ = [&](const FVector& l) { return C0 + Q.RotateVector(l*Big*100.); };
		if (Z.Got.Num() >= 5) { const float Tt = FMath::Max(Ap, Gn); FFxSolid& Ch = Fx->At(Z.Got[0]); Ch.P = At_(FVector(0, 0, 0)); Ch.Q = Q; Ch.S0 = Ch.S1 = FVector(Big); for (int i = 0; i < 2; i++) { FFxSolid& W = Fx->At(Z.Got[1 + i]); W.P = At_(FVector(0, i ? .62 : -.62, 0)); W.Q = FQuat(Q.GetAxisY(), s/(55.f*Big))*Q; W.S0 = W.S1 = FVector(Big); FFxSolid& H = Fx->At(Z.Got[3 + i]); const float Ph = FMath::Frac(s/760.f + i*.17f); H.P = At_(FVector(3.05, i ? .52 : -.52, -.55)) + Up*double(8.f*FMath::Sin(Ph*6.28f)); H.Q = Q; H.S0 = H.S1 = FVector(Big*1.05f); Set(H, TEXT("Run"), Ph); }
			for (int32 g : Z.Got) { Set(Fx->At(g), TEXT("T"), Tt); Set(Fx->At(g), TEXT("Gain"), 1.f + .5f*Ap); } for (int i = 0; i < 2; i++) { TArray<FVector> L; TArray<float> W; const FVector a = At_(FVector(.25, i ? .2 : -.2, 1.05)), b = At_(FVector(3.9, i ? .52 : -.52, .95)); for (int j = 0; j <= 12; j++) { const float u = j/12.f; L.Add(FMath::Lerp(a, b, u) - Up*(26.*FMath::Sin(u*PI) - 6.*FMath::Sin(Clock*28.f + u*7.f))); W.Add(2.2f); } if (Tt < .5f) Fx->Line(L, W, PalGold, 1.f, .1f); } }
		Fx->Follow(Z.Mark, C0 - D*90.); Fx->Follow(int32(Z.V.X), At_(FVector(3.8, -.52, .9))); Fx->Follow(int32(Z.V.Y), At_(FVector(3.8, .52, .9))); if (Z.Loop.IsValid()) Z.Loop->SetWorldLocation(C0); if (Z.bPop) { if (Left < .1f) { Fx->End(Z.Mark); Fx->End(int32(Z.V.X)); Fx->End(int32(Z.V.Y)); } break; }
		if (s > 1300.f && Z.N == 1) { Z.N = 2; Fx->Mark(GCrack, PalLight, Z.P, 520, 4.f, .05f); Fx->Mark(GWave, PalSand, Z.P, 900, .6f); Fx->Dust(Z.P, 130, 22, 1300, 170, PalSand, 1.6f, 120); Upheave(Z.P, 230, 8, .9f, .8f, 1.8f); Fx->Shake(Z.P, .8f, 3200); }
		if (Z.N >= 2 && (Z.Next -= Dt) <= 0) { Z.Next = .075f; Z.StT = .5f; const FVector Hf = Z.P + D*(290.*Big) + Sd*R.FRandRange(-120.f, 120.f); Fx->Dust(Hf, 40, 4, 420, 120, PalSand, 1.2f, 160); Fx->Dust(Z.P - D*60., 130, 4, 300, 170, PalSand, 1.6f, 120); Fx->Sparks(Hf, -D + Up*.6, 7, 900, 260, PalLight, 1.5f, .6f); Fx->Sparks(Z.P + Sd*105., -D + Up*.4, 4, 1200, 120, PalGold, 1.4f, .5f); Fx->Sparks(Z.P - Sd*105., -D + Up*.4, 4, 1200, 120, PalGold, 1.4f, .5f); if (Z.N++ % 2 == 0) { Fx->Shake(Z.P, .22f, 2300); Fx->Mark(GCrack, PalLight, Hf, 120, 3.f, .04f); for (AHeroCharacter* O : All) if (O && O->Here() && FVector::Dist(O->GetActorLocation(), Z.P) < 1500) O->KickCam(9.f); } Fx->Lamp(C0 + Up*60., PalLight, 80, .12f, 1500); Fx->Mark(GScorch, PalLight, Z.P + Sd*105., 40, 3.f, .03f); Fx->Mark(GScorch, PalLight, Z.P - Sd*105., 40, 3.f, .03f); }
		const FVector Fr = Z.P + D*double(300.f*Big); for (FZone& Y : Zones) if (&Y != &Z && !Y.bPop) { if (Y.Cast == CFlame && FVector::Dist2D(Y.P, Fr) < 330) { Y.bPop = true; Y.Life = FMath::Min(Y.Life, Y.Age + .15f); Fx->Dust(Y.P, 60, 4, 300, 90, PalStone, 1.f, 100); } else if (Y.Cast == CSmoke && FVector::Dist2D(Y.P, Z.P) < Y.R + 260.f) Y.V = D*2300.; else if (Y.Cast == CWall && Z.N >= 2 && FMath::Abs(float((Y.P - Fr)|Sd)) < 330.f && FMath::Abs(float((Y.P - Fr)|D)) < 190.f) Crumble(Y, D, By, 1700.f); else if (Y.Cast == CFlip && Y.Age < 1.3f && FVector::Dist2D(Y.P, Z.P) < Y.R && Z.N >= 2) { Z.St = 9; Z.StT = 9.f; Z.bPop = true; Z.Life = Z.Age + 1.f; } }
		if (By && Z.N >= 2) for (AHeroCharacter* O : TArray<AHeroCharacter*>(All)) if (O && O->Team != Z.Team && !O->bDown && !Z.In.Contains(O)) { const FVector d = O->GetActorLocation() - Z.P; const float x = float(d|D), y = float(d|Sd); if (x < -190.f || x > 430.f*Big || FMath::Abs(y) > 262.f || d.Z > 520.) continue; FHeroHit Q_; Q_.Damage = 42; Q_.From = O->GetActorLocation() - D*150.; Q_.Push = D*2050. + Sd*(y >= 0 ? 380. : -380.) + Up*640.; Q_.bHeavy = true; Q_.ShieldCost = 100; Q_.Stun = .4f; Q_.Cast = CChariot; Q_.By = By; Q_.Pal = PalLight; if (!Strike(O, Q_)) continue; Z.In.Add(O); const FVector c = O->GetActorLocation(); Fx->Say(TEXT("ChariotHit"), c, 1.f); Fx->Bloom(PalLight, c, 560, .5f, 18, 22, .2f, .6f, D, .8f); Fx->Shell(Ball, PalLight, c, FVector(.4f), FVector(3.6f), .26f); Fx->Sparks(c, D + Up*.3, 70, 2100, 800, PalLight, 2.f, .7f); Fx->Lamp(c, PalLight, 260, .3f, 2200); Fx->Shake(c, .9f, 3600); O->Shock(c, 1.4f); O->Ln.Twist = .5f; HitStop(.09f); if (O->Here()) O->InkFlash(.12f); else if (By->Here()) By->InkFlash(.12f); }
		if (Z.P.Size2D() > Wall - 760 || s > 7080.f) { Z.bPop = true; Z.Life = Z.Age + .45f; const FVector E = Fr; Fx->Bloom(PalLight, E + Up*120., 760, .7f, 20, 26, .6f, .5f, D); Fx->Sparks(E + Up*120., D, 80, 1700, 900, PalLight, 2.f, 1.f); Fx->Dust(E, 160, 18, 900, 180, PalSand, 1.6f, 160); Fx->Shake(E, .5f, 3000); if (Z.Loop.IsValid()) Z.Loop->FadeOut(.5f, 0.f); }
		(void)Q0; break;
	}
	case CWave:
	{
		const float Rs = Out(Z.Age/.42f, 2.2f)*(1.f + .08f*FMath::Sin(FMath::Min(Z.Age/.7f, 1.f)*PI)), End_ = Z.St == 2 ? 0.f : Sm(.55f, 0.f, Left), Hh = 520.f*Rs*(1.f - .45f*End_); const float Lft = Z.St == 2 ? 0.f : 1.f; Z.V *= Z.St == 2 ? 0. : 1.; const FVector Old = Z.P; if (!Z.bPop) Z.P = Floor(Z.P + Z.V*Dt); if (Z.Body >= 0) { FFxSolid& B = Fx->At(Z.Body); B.P = Z.P - Up*18.; B.Q = Along(D); B.S0 = B.S1 = FVector(5.4f*(.6f + .4f*Rs), WaveHalf*2.f*.01f, Hh*.01f); Set(B, TEXT("T"), Z.St == 2 ? Sm(.5f, 0.f, Left) : End_); Set(B, TEXT("Gain"), 1.f + .25f*Z.HitT); } if (Z.Loop.IsValid()) Z.Loop->SetWorldLocation(Z.P); if (Z.St == 2) break;
		for (Z.Next -= Dt; Z.Next <= 0; Z.Next += .011f) { const float y = R.FRandRange(-WaveHalf, WaveHalf); const FVector Cr = Z.P + Sd*double(y) + Up*double(Hh*R.FRandRange(.80f, 1.02f)) + D*60.; if (R.FRand() < .6f) { FFxBit& b = Fx->Bit(0, R.FRand() < .6f ? PalLight : PalBlue, Cr, D*R.FRandRange(900.f, 1900.f) + Up*R.FRandRange(60.f, 420.f) + Sd*R.FRandRange(-160.f, 160.f), R.FRandRange(.5f, .9f), R.FRandRange(4.f, 11.f), 1); b.Drag = .6f; b.Lift = -1100.f; } else { FFxBit& b = Fx->Bit(2, PalIce, Z.P + Sd*double(y) + D*R.FRandRange(60.f, 220.f) + Up*30., D*R.FRandRange(900.f, 1400.f) + Up*R.FRandRange(40.f, 220.f), .7f, 60, 190); b.Drag = 1.4f; b.Fade = .25f; } }
		if ((Z.Next2 -= Dt) <= 0) { Z.Next2 = .10f; Fx->Shake(Z.P, .20f, 2100); Fx->Lamp(Z.P + Up*200., PalBlue, 60, .16f, 1600); for (int i = -2; i <= 2; i++) { const FVector a = Z.P + Sd*(i*300.) - D*60.; Fx->Mark(GWave, PalBlue, a, 190, .9f); } const FVector q = Z.P; After(0.f, [this, q, Sd, By] { if (IsValid(By)) for (int i = -1; i <= 1; i++) React(KWater, By, q + Sd*(i*480.), 260); }); }
		for (FZone& Y : Zones) if (Y.Cast == CWall && !Y.bPop && Y.Team != Z.Team && FMath::Abs(float((Y.P - Z.P)|Sd)) < WaveHalf && FMath::Abs(float((Y.P - Z.P)|D) - 120.f) < 120.f) Crumble(Y, D, By, 1100.f);
		if (By) for (AHeroCharacter* O : TArray<AHeroCharacter*>(All)) if (O && O->Team != Z.Team && !O->bDown && !O->IsDashing() && O->CageT <= 0)
		{
			const FVector c = O->GetActorLocation(), d = c - Z.P; const float x = float(d|D), y = float(d|Sd); const bool bHad = Z.In.Contains(O); if (FMath::Abs(y) > WaveHalf + 30.f || x < (bHad ? -260.f : -120.f) || x > 330.f || d.Z > Hh + 120.f || Left < .35f) continue;
			if (!bHad) { FHeroHit Q; Q.Damage = 12; Q.From = c - D*150.; Q.Push = D*1500. + Up*290.; Q.Stun = .35f; Q.ShieldCost = 100; Q.Cast = CWave; Q.By = By; Q.Pal = PalBlue; if (!Strike(O, Q)) continue; Z.In.Add(O); Fx->Say(TEXT("WaveHit"), c, 1.f); O->Ln.Wet = 1.f; O->BurnT = 0; O->Shock(c, .8f); Fx->Dust(c, 40, 10, 520, 130, PalIce, .9f, 260); Fx->Sparks(c, D + Up*.7, 30, 900, 520, PalLight, 1.7f, .6f); }
			O->Ln.Wet = FMath::Max(O->Ln.Wet, .8f); O->Tip(D, .10f); if (!O->Far()) { UCharacterMovementComponent* M = O->GetCharacterMovement(); if (M->MovementMode != MOVE_Falling) M->SetMovementMode(MOVE_Falling); const float Gx = 130.f - x; M->Velocity = D*double(1450.f + Gx*4.f) + FVector(0, 0, FMath::Clamp((G(c) + 190.f + 40.f*FMath::Sin(Clock*8.f + y) - c.Z)*7.f, -500.f, 700.f)); O->Stun = FMath::Max(O->Stun, .12f); }
			if (c.Size2D() > Wall - 190.f && Z.N < 99) { Z.N = 99; FHeroHit Q; Q.Damage = 28; Q.From = c - D*100.; Q.bNoBlock = Q.bHeavy = true; Q.Stun = .5f; Q.Push = -D*420. + Up*300.; Q.Cast = CWave; Q.By = By; Q.Pal = PalBlue; Strike(O, Q); Fx->Say(TEXT("WaveSlam"), c, 1.f); Fx->Bloom(PalLight, c, 620, .6f, 18, 24, .5f, .4f, -D); Fx->Dust(c, 120, 22, 900, 200, PalIce, 1.4f, 500); Fx->Shake(c, .9f, 3200); O->Shock(c, 1.3f); HitStop(.08f); Z.Life = FMath::Min(Z.Life, Z.Age + .5f); }
		}
		if (Z.P.Size2D() > Wall - 160.f && Left > .5f) { Z.Life = Z.Age + .5f; Fx->Say(TEXT("WaveSlam"), Z.P, .8f, 1.1f); Fx->Dust(Z.P, 500, 30, 500, 220, PalIce, 1.5f, 700); Fx->Shake(Z.P, .6f, 2600); } if (Left < .5f && Z.Hp == 0.f) { Z.Hp = 1.f; Fx->Say(TEXT("WaveEnd"), Z.P, .8f); if (Z.Loop.IsValid()) Z.Loop->FadeOut(.5f, 0.f); Fx->Dust(Z.P + D*150., 600, 26, 420, 180, PalIce, 1.2f, 60); } (void)Lft; (void)Old; break;
	}
	case CBrand:
	{
		// a sun on his chest that grows a ray for every blow, and a ring round it that runs out
		AHeroCharacter* W = Z.In.Num() ? Z.In[0] : nullptr; if (!W || !IsValid(W) || W->bDown) { Z.Life = Z.Age; break; } if (Z.bPop) break; const FVector c = W->GetActorLocation() + Up*24., E = (Fx->Viewer() - c).GetSafeNormal(), X = (Up ^ E).GetSafeNormal(1e-3, FVector::RightVector), Y = E ^ X; const float Hot = FMath::Clamp(Z.Hp*.7f/45.f, 0.f, 1.f), Fl = 1.f + .5f*Z.HitT + .06f*FMath::Sin(Clock*23.f), Me_ = W->Here() ? .62f : 1.f, R0 = (25.f + 25.f*Hot)*Fl*Me_; const FVector q = c + E*44.; Z.P = c; const int32 Ry = 6 + FMath::Min(Z.N, 12); for (int i = 0; i < Ry; i++) { const float a = i*6.2832f/Ry + Clock*.8f, L = R0*(i%2 ? 1.9f : 2.5f)*(1.f + .15f*FMath::Sin(Clock*17.f + i*2.f)); const FVector O = X*FMath::Cos(a) + Y*FMath::Sin(a), T = Y*FMath::Cos(a) - X*FMath::Sin(a); Fx->Line({ q + O*R0*1.15, q + O*(R0 + L)*.6 + T*3., q + O*L*1.25 }, { 4.6f*Fl, 3.2f*Fl, .3f }, i%2 ? PalFire : PalLight, .75f, .06f); }
		{
			// behind him a wheel of long flames, wider with every blow, and a thread of it straight up into the sky, so the whole arena knows who it is
			const FVector b = c - E*50.; const int32 Wn = 10 + FMath::Min(Z.N, 14); const float In_ = Out(Z.Age/.35f, 2.4f), Rw = (105.f + 150.f*Hot)*Fl*In_; for (int i = 0; i < Wn; i++) { const float a = i*6.2832f/Wn - Clock*(.45f + .8f*Hot), g = 1.f + .28f*FMath::Sin(Clock*9.f + i*2.4f); const FVector O = X*FMath::Cos(a) + Y*FMath::Sin(a), T = Y*FMath::Cos(a) - X*FMath::Sin(a); Fx->Line({ b + O*Rw*.62, b + O*Rw*(.62 + .30*g) + T*double(Rw*.07f), b + O*Rw*(.62 + .72*g) - T*double(Rw*.05f) }, { Rw*.085f, Rw*.060f, .4f }, i%3 ? PalFire : PalLight, .55f, .07f); }
			const float Hi = (500.f + 1900.f*Hot)*In_; Fx->Line({ c + Up*105., c + Up*double(105.f + Hi*.4f), c + Up*double(105.f + Hi) }, { (7.f + 12.f*Hot)*Fl, (4.f + 8.f*Hot)*Fl, .3f }, PalFire, .6f, .06f); Fx->Line({ c + Up*105., c + Up*double(105.f + Hi*.8f) }, { (2.5f + 5.f*Hot)*Fl, .3f }, PalLight, .8f, .06f);
			if (Z.HitT > .85f) { Fx->Bloom(PalFire, b, 210.f + 190.f*Hot, .32f, 12, 6, .1f, .4f, E, .3f); }
		}
		TArray<FVector> L, L2; TArray<float> V, V2; for (int i = 0; i <= 28; i++) { const float a = i/28.f*6.2832f; L.Add(q + (X*FMath::Cos(a) + Y*FMath::Sin(a))*R0*.55); V.Add(R0*.52f); } Fx->Line(L, V, Hot > .5f ? PalLight : PalFire, .75f, .05f); const float Rem = FMath::Clamp(Left/4.f, 0.f, 1.f); for (int i = 0; i <= 36; i++) { const float a = PI*.5f + i/36.f*6.2832f*Rem; L2.Add(q + (X*FMath::Cos(a) + Y*FMath::Sin(a))*(R0*2.9 + 6.)); V2.Add(1.8f + 1.4f*Hot); } if (Rem > .03f) Fx->Line(L2, V2, PalLight, .75f, .05f);
		if ((Z.Next -= Dt) <= 0) { Z.Next = .08f; Fx->Sparks(c, Up, 1 + int32(3*Hot), 180, 150, PalFire, 1.1f, .6f); Fx->Lamp(c + E*40., PalFire, 8 + 40*Hot, .12f, 700); if (Hot > .3f) W->Skin(PalFire, .30f*Hot, .10f); } if (Left < .17f && Z.St == 0) { Z.St = 3; Z.StT = 9.f; Fx->Say(TEXT("BrandBurst"), c, 1.f, 1.f); } if (Left <= Dt*1.5f) { Z.bPop = true; Burst(Z); } break;
	}
	case CStatue:
	{
		// he gets up behind the wall, lifts it, leans over the whole arena, and lets it come down
		if (Z.Got.Num() < 3) break; if (const AHeroCharacter* O = Locked_(Z.By); O && Z.Age < FallAt - .35f) { FCaster Q; Q.H = Z.By; Q.Cast = CStatue; Q.Spot = Floor(O->GetActorLocation()); FVector A1, D1; float L1; StatueLine(Q, A1, D1, L1); Z.D = FMath::VInterpNormalRotationTo(Z.D, D1, Dt, 45.f); const FVector P1 = Z.By->GetActorLocation(); Z.P = FMath::VInterpTo(Z.P, A1, Dt, 9.f); Z.V = Floor(P1 + Z.D*Edge(P1, Z.D, GodR)); Z.Q = Along(-Z.D)*FQuat(Up, -.92f); Z.Hp = 0.f; } const float a = Z.Age, Rs = Out(a/1.0f, 2.2f), Sw = a < FallAt ? FMath::Pow(FMath::Clamp((a - 1.36f)/(FallAt - 1.36f), 0.f, 1.f), 2.7f) : 1.f, Lift = Sm(.25f, 1.05f, a), Back_ = Sm(1.0f, 1.36f, a)*(1.f - Sw), Tt = FMath::Max(1.f - Out(a/.85f, 1.3f), Sm(1.0f, 0.f, Left)); const FVector Xb = -D, Yb = Up ^ Xb; const float Ln1 = FMath::Lerp(18.f, 62.f, FMath::Clamp((float(FVector::Dist2D(Z.V, Z.P)) - 4500.f)/7500.f, 0.f, 1.f)); auto Dir_ = [&](float Dg) { const float r = FMath::DegreesToRadians(Dg); return Up*FMath::Cos(r) + Xb*FMath::Sin(r); }; const float Lean = FMath::DegreesToRadians(-2.f*Lift - 7.f*Back_ + Ln1*Sw); const FQuat Qb = FQuat(Yb, Lean)*Z.Q; auto Foot = [&](const FQuat& q) { return Z.V + Up*GodH - q.RotateVector(FVector(0, 0, GodW*100.*GodS)); }; const FVector Ft = Foot(Qb) - Up*(13500.f*(1.f - Rs)); FFxSolid& Bd = Fx->At(Z.Got[0]); Bd.P = Ft; Bd.Q = Qb; Bd.S0 = Bd.S1 = FVector(GodS);
		const FVector Sh = Ft + Qb.RotateVector(FVector(-2.35, -.95, 10.25)*100.*GodS), Rest0 = Z.Q.RotateVector(FVector(-4.75, .55, 1.2)).GetSafeNormal(); const float Ad = FMath::Lerp(FMath::Lerp(-75.f, -14.f, Lift) - 14.f*Back_, 163.f, Sw); const FVector Ar = Dir_(Ad); FFxSolid& Am = Fx->At(Z.Got[1]); Am.P = Sh; { const FVector Fl = (Rest0 - Yb*(Rest0|Yb)).GetSafeNormal(); const double r0 = FMath::Atan2(Fl|Xb, Fl|Up); Am.Q = FQuat(Yb, FMath::DegreesToRadians(double(Ad)) - r0)*FQuat::FindBetweenNormals(Rest0, Fl)*Z.Q; } Am.S0 = Am.S1 = FVector(GodS); const FVector Hd = Sh + Ar*double(4.93f*100.f*GodS);
		// where the hand ends up decides how long the blade must be to reach the near end of the shadow
		if (Z.Hp <= 0.f) { const float Lr = FMath::DegreesToRadians(Ln1); const FVector S1 = Foot(FQuat(Yb, Lr)*Z.Q) + (FQuat(Yb, Lr)*Z.Q).RotateVector(FVector(-2.35, -.95, 10.25)*100.*GodS), H1 = S1 + Dir_(163.f)*double(4.93f*100.f*GodS), T1 = Z.P - Up*420.; Z.Hp = float(FVector::Dist(H1, T1)); const FVector d = (T1 - H1).GetSafeNormal(); Z.Froze0 = FVector(FMath::RadiansToDegrees(FMath::Atan2(float(d|Xb), float(d.Z))), FMath::RadiansToDegrees(FMath::Atan2(float(d|Yb), float(d|Xb))), 0); }
		const float Bg = FMath::Lerp(FMath::Lerp(20.f, 4.f, Lift) - 20.f*Back_, float(Z.Froze0.X), Sw); FVector Bl = Dir_(Bg); Bl = (Bl + Yb*double(FMath::Tan(FMath::DegreesToRadians(float(Z.Froze0.Y)))*Sw*FMath::Abs(float(Bl|Xb)))).GetSafeNormal(); FFxSolid& Sd_ = Fx->At(Z.Got[2]); Sd_.P = Hd; Sd_.Q = FRotationMatrix::MakeFromXY(Bl, (Bl ^ Yb).GetSafeNormal()).ToQuat(); const float Gr = Out((a - .3f)/.7f, 2.f); Sd_.S0 = Sd_.S1 = FVector(Z.Hp*.01f*FMath::Max(Gr, .01f)*(.80f + .20f*Sm(1.36f, 1.92f, a)), 125.f, 100.f); for (int32 g : Z.Got) Set(Fx->At(g), TEXT("T"), Tt); { const float dk = Sm(.2f, .8f, a)*(1.f - Sm(2.f, 2.5f, a)); for (int32 g : Z.Got) Set(Fx->At(g), TEXT("Gain"), 1.f + .35f*dk); Set(Sd_, TEXT("Gain"), 1.f + 1.3f*dk + .6f*Sw*Sm(1.2f, 0.f, a - FallAt)); }
		const float L = FMath::Min(float(FVector::Dist2D(Z.V, Z.P)), Edge(Z.P, D, Wall - 60.f)); if (a < FallAt) Lane(Z.P, D, L, StatueHalf, Side(Z.Team) ? PalFoe : PalGold, 1.f); if (a < FallAt) { if (Z.N*.018f < a - .10f && Z.N*330.f < L) { for (int i = 0; i < 3 && Z.N*330.f < L; i++, Z.N++) { const int32 m = Fx->Mark(GShade, PalAsh, Z.P + D*(Z.N*330.), 520, FallAt - a + .12f, .35f); (void)m; } } if ((Z.Next -= Dt) <= 0) { Z.Next = .05f; Fx->Shake(Z.P, .06f + .25f*Sm(1.2f, 2.f, a), 30000); for (int i = 0; i < 3; i++) Fx->Dust(FVector(Z.V.X, Z.V.Y, 0).GetSafeNormal()*12500. + Sd*R.FRandRange(-2800.f, 2800.f) + Up*R.FRandRange(4700.f, 5300.f), 560, 2, 700, 1300, PalSand, 1.9f, -900); Fx->Sparks(FMath::Lerp(Hd, Hd + Bl*double(Z.Hp), R.FRandRange(.1f, 1.f)), -Up, 3, 500, 400, PalGold, 9.f, 1.2f); } if (Sw > .02f) { TArray<FVector> S; TArray<float> W; for (int i = 0; i <= 18; i++) { const float s = i/18.f; S.Add(Hd + Bl*double(Z.Hp*(.25f + .77f*s))); W.Add(520.f*FMath::Sin(PI*s)*Sw); } for (int j = 0; j < 4; j++) After(j*.018f, [this, S, W, j] { TArray<float> V = W; for (float& v : V) v *= 1.f - .22f*j; Fx->Line(S, V, j%2 ? PalLight : PalGold, .5f*(j%2), .15f + .2f*j); }); } }
		else if (Z.St == 0) { Z.St = 1; Z.StT = 9.f; StatueFall(Z); } break;
	}
	default: break;
	}
}

// ---------------------------------------------------------------- and what everything else does to it
void AHeroMagic::WrathReact(FZone& Z, uint8 K, AHeroCharacter* By, const FVector& P, float Rad)
{
	const FVector Q = Z.P; auto End = [&](float s = .3f) { Z.bPop = true; Z.Life = FMath::Min(Z.Life, Z.Age + s); }; const uint8 Tm = By ? By->Team : 9;
	switch (Z.Cast)
	{
	// water over what was there before
	case CFlame: End(.2f); Steam(Q, Z.R); Fx->Wipe(Z.Mark, .6f); break; case CSmoke: Z.V = Flat(Q - P)*1500.; End(.5f); break; case CPrints: if (Z.Team != Tm) Z.StT = .6f; break; case CSanc: Z.HitT = .001f; break;
	case CWall: if (Z.St == 1) { Steam(Q + Up*120., 140); Crumble(Z, Flat(Q - P), By, 500.f); } break; case CIce: Z.Life = FMath::Max(Z.Life, Z.Age + 3.f); Z.R = FMath::Min(Z.R*1.05f, 760.f); break;
	case CWave:
		if (K == KFrost && Z.St != 2 && Z.Life - Z.Age > .5f)
		{
			// it stops with its claws in the air, and now it is a wall
			Z.St = 2; Z.StT = 9.f; Z.Life = Z.Age + 5.f; Z.V = FVector::ZeroVector; Set(Fx->At(Z.Body), TEXT("Ice"), 1.f); if (Z.Loop.IsValid()) Z.Loop->FadeOut(.1f, 0.f); Fx->Say(TEXT("IceHold"), Q, 1.f, .7f); Fx->Sparks(Q + Up*250., Up, 70, 500, 1500, PalIce, 1.8f, .9f); Fx->Bloom(PalIce, Q + Up*60., 800, .6f, 18, 18, .8f, .3f); const FVector Sd = Up ^ Z.D; for (int i = 0; i < 13; i++) { const int32 s = Fx->Solid(Ice1 + i%3, PalIce, Q + Sd*((i - 6)*115.) + Z.D*R.FRandRange(60.f, 210.f), FVector(1.5f, 1.5f, R.FRandRange(1.6f, 3.4f)), 4.9f, 2); Fx->At(s).Delay = .02f*FMath::Abs(i - 6); }
			const FVector D = Z.D; AHeroCharacter* Own_ = Z.By; After(0.f, [this, Q, Sd, D, Own_] { if (!IsValid(Own_)) return; for (int i = -4; i <= 4; i++) { const int32 n = Zones.Num(); Raise(Own_, Q + Sd*(i*150.) + D*60., D, i + 4); if (Zones.Num() > n) { FZone& W = Zones.Last(); Fx->Drop(W.Body); W.Body = -1; W.Life = 5.f; W.St = 2; W.StT = 9.f; W.Hp = 5.f; } } }); for (AHeroCharacter* O : Z.In) if (IsValid(O) && By) { FHeroHit H; H.Damage = 4; H.From = O->GetActorLocation() + Up*50.; H.Freeze = 1.3f; H.bNoBlock = true; H.Cast = CIce; H.By = Own_; H.Pal = PalIce; Strike(O, H); }
		}
		else if (K == KStorm && Z.StT <= 0) { Z.St = 5; Z.StT = .8f; const FVector Sd = Up ^ Z.D; for (int i = 0; i < 8; i++) Fx->Zap(Q + Sd*R.FRandRange(-700.f, 700.f) + Up*R.FRandRange(60.f, 480.f), Q + Sd*R.FRandRange(-700.f, 700.f) + Up*R.FRandRange(20.f, 400.f), 11.f, .20f, PalVolt, 3, .12f); Fx->Say(TEXT("ChainJump"), Q, 1.f, .7f); Fx->Lamp(Q + Up*200., PalVolt, 200, .25f, 2200); for (AHeroCharacter* O : TArray<AHeroCharacter*>(Z.In)) if (IsValid(O) && !O->bDown && Z.By && FVector::Dist2D(O->GetActorLocation(), Q) < 900) { FHeroHit H; H.Damage = 10; H.From = Q; H.Stun = .5f; H.bNoBlock = true; H.Cast = CChain; H.By = Z.By; H.Pal = PalVolt; Strike(O, H); } }
		else if (K == KFire && Rad > 300.f) { Steam(Q + Up*120., 500); Z.Life = FMath::Min(Z.Life, Z.Age + .5f); } break;
	case CBrand: if (K != KNone && K != KWater) { static const uint8 Pl[16] = { 0, PalFire, PalIce, PalVolt, PalStone, PalSand, PalLight, PalAsh, PalFoe, PalGold, PalFire, PalSea, PalBlue, PalBlue, PalGold, PalBlue }; Z.Mark |= 1 << Pl[K & 15]; Z.HitT = FMath::Max(Z.HitT, .6f); } else if (K == KWater && Z.Team != Tm) Z.Life = FMath::Min(Z.Life, Z.Age + .05f); break;
	default: break;
	}
}
/** the same for spells still in somebody's hands, and for what is in the air */
void AHeroMagic::WrathTouch(uint8 K, AHeroCharacter* By, const FVector& P, float Rad)
{
	const uint8 Tm = By ? By->Team : 9; for (FCaster& C : Men)
	{
		if (C.Cast <= CStill || C.Stage != 1 || !C.H) continue; const float d = float(FVector::Dist2D(C.Cast == CBlades ? C.H->GetActorLocation() : C.Spot, P)); if (d > Rad + 200.f) continue;
		if (C.Cast == CBlades && Tm == C.H->Team) { if (K == KStorm && !(C.Mask & 1)) { C.Mask |= 1; Fx->Say(TEXT("ChainJump"), C.H->GetActorLocation(), .8f, 1.3f); } if (K == KFire) C.Mask |= 2; }
		if (C.Cast == CStar && !C.bShot) { if (K == KFrost) { C.Len = FMath::Max(0.f, C.Len - .4f); Steam(C.Spot, 180); } else if (K == KStorm && C.T > .3f && !C.H->Far()) { C.H->Tell(DClick, 0); C.bClick = true; } } if (C.Cast == CSerpent && !C.bShot && d < Rad + 60.f) { if (K == KWater) { Fx->Dust(C.Spot, 90, 14, 500, 160, PalStone, 1.5f, 120); C.T = 99.f; } else if (K == KFire) C.Mask |= 2; } if (C.Cast == CHands && !C.bShot && K == KUp && d < Rad) C.T = 99.f;
	}
	if (K == KStorm || K == KFire) for (FShot& S : Shots) if (S.Cast == CBlades && !S.bDead && S.Team == Tm && FVector::Dist(S.P, P) < Rad + 120.f) S.Beat |= K == KStorm ? 1 : 2;
}
