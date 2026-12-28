// How people fight: every blow throws them apart, and whoever wants back in has one dash for it.
// Whatever is on its way to somebody shows on the ring over his head, and Q in the green turns it away. The numbers come from Art/balance/air.py.
#include "HeroCharacter.h"
#include "HeroRules.h"
#include "HeroCast.h"
#include "HeroDash.h"
#include "HeroHUD.h"
#include "HeroMap.h"
#include "Components/CapsuleComponent.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"

namespace
{
	const FVector Up = FVector::UpVector;
	constexpr float HangMost = 2.5f, HangG = .12f, SecondJump = 1050.f, ShotLift = 620.f, ShotFade = .55f, DropV = -3000.f, Brake = .35f;
	constexpr float DashReach = 4500.f, DashLeast = .45f, DashMost = .80f, Beside = 165.f, PunchWind = .30f, PunchOpen = .80f;
	FVector Flat(const FVector& V) { return FVector(V.X, V.Y, 0).GetSafeNormal(1e-4, FVector::ForwardVector); }
	/** how far a spell can be aimed at somebody, and how long after the button it reaches him: so much, and so much more for every metre */
	struct FReach { float Far, Base, PerM; };
	FReach ReachOf(int32 C)
	{
		switch (C)
		{
		case CFlame: return { 1600, 0.58f, 0.037f }; case CSnap: return { 1500, 0.45f, 0.000f }; case CQuake: return { 1500, 0.52f, 0.000f }; case CFist: return { 1550, 0.55f, 0.027f }; case CIce: return { 1600, 0.42f, 0.038f };
		case CTether: return { 2000, 0.55f, 0.000f }; case CChain: return { 1700, 0.42f, 0.000f }; case CVolley: return { 5200, 1.03f, 0.022f }; case CHeaven: return { 9000, 1.12f, 0.000f }; case CJudge: return { 6000, 1.93f, 0.000f };
		case CSeek: return { 4500, 0.80f, 0.045f }; case CComet: return { 6000, 1.72f, 0.000f }; case CCage: return { 2000, 0.42f, 0.000f }; case CFlip: return { 2000, 0.78f, 0.000f }; case CSmoke: return { 1400, .60f, 0 }; case CSteal: return { 3000, 0.36f, 0.030f };
		case CBlades: return { 3600, 1.07f, 0.015f }; case CLash: return { 1300, 0.72f, 0.000f }; case CRecall: return { 3600, 0.34f, 0.014f }; case CThunder: return { 1700, 0.37f, 0.000f }; case CChariot: return { 3600, 1.02f, 0.042f }; case CSerpent: return { 3600, 0.68f, 0.055f };
		case CWave: return { 2600, 0.28f, 0.067f }; case CBrand: return { 2400, 0.52f, 0.000f }; case CHands: return { 2600, 1.48f, 0.000f }; case CStar: return { 1900, 1.82f, 0.000f }; case CStatue: return { 9000, 2.80f, 0.000f }; default: return { 3000, .60f, .02f };
		}
	}
}
/** what runs along the floor cannot reach somebody up in the air */
bool AHeroCharacter::Grounded(int32 C) { return C == CWave || C == CChariot || C == CStar; }
static bool Low(int32 C) { return C == CWave || C == CChariot || C == CStar; }
static bool High(const AHeroCharacter* O, const AHeroFx* Fx) { return O->GetActorLocation().Z > FBarrow::Ground(O->GetActorLocation(), Fx ? Fx->Ground : 0.f) + 600.f; }
bool AHeroCharacter::Aimed(int32 C) { const int32 k = FHeroRules::KindOf(C); return k == 0 || C == CSteal || (k == 1 && C != CStill); }

/** for the tests: what happens in a fight, one line each */
static void Note(const AHeroCharacter* H, const TCHAR* What, float V = 0.f) { static const bool b = FParse::Param(FCommandLine::Get(), TEXT("Tally")); if (b) UE_LOG(LogTemp, Display, TEXT("HERO air %.2f %s %s %.1f"), H->GetWorld()->GetTimeSeconds(), *H->Called().Replace(TEXT(" "), TEXT("_")), What, V); }
// ---------------------------------------------------------------- in the air
bool AHeroCharacter::Helpless() const { return KnockT >= 0.f && KnockT < .50f && (KnockT < .28f || GetVelocity().Size() > 2600.); }
void AHeroCharacter::Hang(float Secs) { HangT = FMath::Max(HangT, Secs); }
/** thrown: helpless while he is at his fastest, then it is up to him */
void AHeroCharacter::KnockTo(const FVector& V)
{
	if (Far() || bDown) return; Note(this, TEXT("thrown"), float(V.Size())*.01f); UCharacterMovementComponent* M = GetCharacterMovement(); if (IsDashing()) EndDash(); DashTo = nullptr; ArriveAt = PunchAt = -9.f; if (bIsCrouched) UnCrouch(); KnockT = 0.f; HangT = 0.f; bSlam = V.Z < -1500.; SlamV = float(-V.Z); M->SetMovementMode(MOVE_Falling); M->Velocity = V; Rush = FMath::Max(Rush, FMath::Clamp(float(V.Size())/3500.f, .2f, 1.f)); Tip(V, FMath::Clamp(float(V.Size())/1900.f, .25f, 1.25f));
}
/** everything he throws pushes him the other way. In the air it also holds him up; straight down it lifts him */
void AHeroCharacter::Recoil(float A)
{
	if (Far() || bDown || Frozen > 0.f) return; UCharacterMovementComponent* M = GetCharacterMovement(); const FVector D = GetControlRotation().Vector(); const bool bAir = M->IsFalling();
	if (KnockT >= 0.f) { M->Velocity *= Brake; KnockT = -1.f; if (Fx) Fx->Dust(GetActorLocation(), 30, 8, 500, 90, PalSand, .8f, 0); }        // a blast against the way he is flying stops most of it
	if (!bAir && D.Z > -.55) { M->Velocity += FVector(-D.X, -D.Y, 0)*A; return; }
	FVector V = M->Velocity; if (bAir) { V.X *= .55; V.Y *= .55; } V += FVector(-D.X, -D.Y, 0)*A;
	if (D.Z < -.55) { V.Z = FMath::Max(V.Z, 0.) + ShotLift*FMath::Pow(ShotFade, float(AirShots))*float(-D.Z); AirShots++; if (Fx) { const FVector F = Spot(4); Fx->Dust(F, 20, 8, 620, 90, PalSand, .9f, 0); } } else V.Z = FMath::Max(V.Z*.3, -60.);
	if (!bAir) { M->SetMovementMode(MOVE_Falling); JumpCount++; } M->Velocity = V; Hang(.95f);
}
void AHeroCharacter::AirStep(float Dt, APlayerController* PC, const FVector& Wish)
{
	// what is on its way to him runs out by itself, on every screen
	for (int32 i = Threats.Num() - 1; i >= 0; i--) if (Clock > Threats[i].Due + (Threats[i].St == 1 ? 2.5f : .45f) || !Threats[i].By.IsValid() || (Threats[i].St == 0 && Low(Threats[i].Cast) && High(this, Fx))) Threats.RemoveAt(i);
	for (int32 i = 0; i < Threats.Num(); i++) { const FThreat Q = Threats[i]; if (Q.St == 1 && !Q.bBroke && (Clock >= Q.Due + .02f || (Q.Cast == KRush && Q.By.IsValid() && FVector::Dist(Q.By->GetActorLocation(), GetActorLocation()) < 480.))) Break(Q.By.Get(), Q.Cast); }
	ParryT += Dt; if (Far()) return; UCharacterMovementComponent* M = GetCharacterMovement(); const bool bAir = M->IsFalling(), bKeys = PC && !bDemo && !bMenu;
	if (!bAir && M->MovementMode == MOVE_Walking) { HangLeft = HangMost; HangT = 0.f; AirJumps = AirShots = 0; bDrop = false; if (KnockT > .12f) KnockT = -1.f; }
	if (KnockT >= 0.f) { KnockT += Dt; const float k = FMath::Exp(-1.15f*Dt); M->Velocity.X *= k; M->Velocity.Y *= k; if (KnockT > 1.6f) KnockT = -1.f; }
	// a spell he is gathering in the air stops him there: he is the one in control up here
	const bool bCasts = Act >= 0 && !ActEnd; if (bAir && bCasts && !Helpless()) { if (KnockT >= 0.f) { M->Velocity *= Brake; KnockT = -1.f; } const float k = FMath::Exp(-5.f*Dt); M->Velocity *= k; Hang(.25f); }
	if (Act >= 0 && ActGo >= 0.f && KickedAct != Act) { KickedAct = Act; Recoil(560.f); } if (Act < 0) KickedAct = -1;
	if (bKeys && bAir && (PC->WasInputKeyJustPressed(EKeys::LeftControl) || PC->WasInputKeyJustPressed(EKeys::C)) && !Helpless() && M->MovementMode == MOVE_Falling) { bDrop = true; HangT = 0.f; KnockT = -1.f; M->Velocity = FVector(M->Velocity.X*.4, M->Velocity.Y*.4, DropV); }
	if (bAir && bKeys && PC->WasInputKeyJustPressed(EKeys::SpaceBar) && Clock - GroundAt > .10f) AirJump(Wish);
	float g = 1.28f; if (M->Velocity.Z < 260.) HangT = FMath::Max(0.f, HangT - Dt); if (bAir && !bDrop) { if (HangT > 0.f && HangLeft > 0.f && M->Velocity.Z < 260.) { HangLeft -= Dt; g *= HangG; if (M->Velocity.Z < 0.) M->Velocity.Z *= FMath::Exp(-4.f*Dt); } else if (KnockT >= 0.f && KnockT < .9f && !bSlam) g *= .55f; } M->GravityScale = Ru()[RFloat] ? g*.45f : g;
	if (GetActorLocation().Z > (Fx ? Fx->Ground : 0.f) + 2600.f && M->Velocity.Z > 0.) M->Velocity.Z *= FMath::Exp(-7.f*Dt);        // there is a top to it, and it is soft
	if (bKeys && PC->WasInputKeyJustPressed(EKeys::Q)) Parry();
	if (PunchAt > 0.f && Clock >= PunchAt) PunchLand(); if (Magic && FMath::FloorToInt(Clock) != FMath::FloorToInt(Clock - Dt)) { float B = 1e9f; for (const AHeroCharacter* O : Magic->All) if (O && O->Team != Team && !O->bDown && !O->bAway) B = FMath::Min(B, float(FVector::Dist(O->GetActorLocation(), GetActorLocation()))); if (B < 1e8f && !bAway && !bDown) { Note(this, TEXT("far"), B*.01f); Note(this, TEXT("high"), bAir ? float(GetActorLocation().Z - (Fx ? Fx->Ground : 0.f))*.01f - .9f : 0.f); Note(this, TEXT("hp"), Health); } }
}
bool AHeroCharacter::AirJump(const FVector& Wish)
{
	UCharacterMovementComponent* M = GetCharacterMovement(); if (AirJumps > 0 || !Able() || Helpless() || IsDashing() || M->MovementMode != MOVE_Falling) return false; AirJumps++; bDrop = false; if (KnockT >= 0.f) { M->Velocity *= Brake; KnockT = -1.f; } M->Velocity = FVector(M->Velocity.X, M->Velocity.Y, 0)*.9 + Wish*260. + Up*SecondJump; JumpCount++; JumpWant = -10.f; CamDipV -= 70.f; Tell(DLift);
	LiftFx(); return true;
}
void AHeroCharacter::LiftFx() { if (!Fx) return; const FVector F = Spot(4); Fx->Bloom(PalGold, F, 210, .32f, 11, 11, .2f, .9f, Up, .8f); Fx->Dust(F, 22, 10, 700, 100, PalSand, 1.f, 0); Fx->Sparks(F, -Up, 18, 620, 260, PalGold, 1.1f, .4f); Fx->Say(TEXT("J2"), F, .55f, .75f); }

// ---------------------------------------------------------------- who he has in front of his crosshair
AHeroCharacter* AHeroCharacter::LockOn(float Range) const
{
	if (!Magic) return nullptr; const FVector E = AimEye, D = GetControlRotation().Vector(), Me = GetActorLocation(); AHeroCharacter* B = nullptr; float Best = 1.f;
	for (AHeroCharacter* O : Magic->All) if (O && O != this && O->Team != Team && !O->bDown && !O->bAway && !O->bWait)
	{
		const FVector C = O->GetActorLocation(); const float Ds = float(FVector::Dist(C, Me)), t = float((C - E)|D); if (Ds > Range || t < 60.f) continue; const FVector q = E + D*t; const float Side = float(FVector::Dist2D(q, C)), High = FMath::Max(0.f, float(FMath::Abs(q.Z - C.Z)) - 95.f), Room = 60.f + t*.030f, s = FMath::Sqrt(Side*Side + High*High)/Room; if (s >= Best || Magic->Hidden(Me + Up*50., C + Up*30.)) continue; Best = s; B = O;
	}
	return B;
}
bool AHeroCharacter::Locks(int32 C) { if (bPuppet) return true; if (!Aimed(C)) { AimWho = nullptr; return true; } AimWho = LockOn(ReachOf(C).Far); if (AimWho.IsValid() && Low(C) && High(AimWho.Get(), Fx)) AimWho = nullptr; return AimWho.IsValid(); }
float AHeroCharacter::Reach(int32 C) { return ReachOf(C).Far; }
/** everybody's machine works out for itself when it will get there, so the ring needs nothing sent */
void AHeroCharacter::Aims(int32 C)
{
	if (Owns()) Note(this, TEXT("spell"), float(C)); AHeroCharacter* O = AimWho.Get(); if (!O || !Aimed(C)) return; const FReach Q = ReachOf(C); const float Ds = float(FVector::Dist(O->GetActorLocation(), GetActorLocation())); O->Threat(this, C, C == CQuake && Ds > 980.f ? 1.10f : Q.Base + Q.PerM*Ds*.01f);
}

// ---------------------------------------------------------------- the ring, and Q
void AHeroCharacter::Threat(AHeroCharacter* By, int32 C, float In)
{
	Threats.RemoveAll([&](const FThreat& Q) { return Q.By == By && Q.Cast == C; }); FThreat Q; Q.By = By; Q.Cast = C; Q.Born = Clock; Q.Due = Clock + In; Threats.Add(Q); Threats.Sort([](const FThreat& A, const FThreat& B) { return A.Due < B.Due; });
}
bool AHeroCharacter::Turned(const AHeroCharacter* By, int32 C) const { return Threats.ContainsByPredicate([&](const FThreat& Q) { return Q.By == By && Q.Cast == C && Q.St == 1; }); }
/** in the green it is turned away. Too early and that chance is gone; with nothing coming he only has to catch his breath */
bool AHeroCharacter::Parry()
{
	if (bDown || bAway || bCalm || Frozen > 0.f || ParryT < ParryRest) return false; FThreat* Q = Threats.FindByPredicate([&](const FThreat& A) { return A.St == 0 && Clock >= A.Due - GreenFor && Clock <= A.Due + GreenLate; });
	if (Q) { Note(this, TEXT("parry"), float(Q->Cast)); ParryT = 0.f; ParryRest = .10f; const int32 C = Q->Cast; AHeroCharacter* By = Q->By.Get(); Tell(DParry, uint8(C), FVector::ZeroVector, By); Turn_(By, C); return true; }
	FThreat* E = Threats.FindByPredicate([](const FThreat& A) { return A.St == 0; }); if (E) { E->St = 2; E->Shut = Clock; Note(this, TEXT("early"), float(E->Cast)); } ParryT = 0.f; ParryRest = E ? .16f : .55f; if (Fx && Here()) Fx->Say(TEXT("S_UI_No"), GetActorLocation(), .5f); return false;
}
void AHeroCharacter::Landed_(const AHeroCharacter* By, int32 C) { for (FThreat& Q : Threats) if (Q.By == By && Q.Cast == C && Q.St != 1) { Q.St = 3; Q.Shut = Clock; } }
/** pressed in the green, on every screen: his body answers at once, in the way that suits what is coming */
void AHeroCharacter::Turn_(AHeroCharacter* By, int32 C)
{
	if (!By) return; if (FThreat* Q = Threats.FindByPredicate([&](const FThreat& A) { return A.By == By && A.Cast == C; })) { Q->St = 1; Q->Shut = Clock; } else { Threat(By, C, .2f); Threats[Threats.IndexOfByPredicate([&](const FThreat& A) { return A.By == By && A.Cast == C; })].St = 1; }
	const int32 k = C == KRush ? KStone : C == KPunch ? KLight : AHeroMagic::Force(C); Combo = k == KStone ? 3 : k == KFire || k == KWater ? 1 : k == KStorm || k == KRope ? 2 : 0; CastCount++; CastAt = Clock; if (k == KFire || k == KWater || k == KFrost) { Whirl = k == KFrost ? 0 : 1; WhirlT = 0.f; }
	if (Fx) { Fx->Say(TEXT("BlockWarp"), GetActorLocation(), .8f, 1.15f); Fx->Swirl(PalLight, Spot(2), 40, 190, -20, 20, .20f, 7, 1.f, 9).On = this; } if (Here()) KickCam(-14.f); if (Owns()) { KnockT = -1.f; Stun = 0.f; Hang(.6f); }
}
void AHeroCharacter::Break(AHeroCharacter* By, int32 C)
{
	FThreat* Q = Threats.FindByPredicate([&](const FThreat& A) { return A.By == By && A.Cast == C && A.St == 1; }); if (!By || !Q || Q->bBroke) return; Q->bBroke = true;
	const FVector P = GetActorLocation(), To = By->GetActorLocation() - P, D = To.GetSafeNormal(1e-4, GetActorForwardVector()); const bool bNear = To.Size() < 900.; if (Magic) Magic->Parried(this, By, C, D);
	By->PunchAt = By->ArriveAt = -9.f; if (By->Owns()) { if (By->IsDashing()) By->EndDash(); By->DashTo = nullptr; if (bNear) By->KnockTo(Flat(D)*1700. + Up*620.); } if (Owns()) { KnockT = -1.f; Stun = 0.f; Hang(.8f); UCharacterMovementComponent* M = GetCharacterMovement(); if (M->IsFalling()) M->Velocity *= .3; }
	if (Here()) { KickCam(-34.f); InkFlash(.07f); Shock(P + D*90., .7f); } if (By->Here()) { By->KickCam(30.f); By->Jolt(.3f); }
}

// ---------------------------------------------------------------- the one dash that brings him back in
bool AHeroCharacter::LockDash(AHeroCharacter* O)
{
	if (!O || !O->Magic) return false; if (bIsCrouched) UnCrouch(); const FVector C = O->GetActorLocation(), E = AimEye, D = GetControlRotation().Vector(); const float High = float((E + D*((C - E)|D)).Z - C.Z); const int32 Side = High > 70.f ? 1 : High < -70.f ? 2 : 0; Note(this, TEXT("dash"), float(C.Z - GetActorLocation().Z)); Tell(DLock, uint8(Side), FVector::ZeroVector, O); GoLock(O, Side); return true;
}
void AHeroCharacter::GoLock(AHeroCharacter* O, int32 Side)
{
	const float Ds = float(FVector::Dist(O->GetActorLocation(), GetActorLocation())); if (Act >= 0 && Magic) Magic->Stop(this); GoDash((O->GetActorLocation() - GetActorLocation()).GetSafeNormal()); KnockT = -1.f; DashTo = O; DashSide = Side; DashFor = FMath::Clamp(.12f + Ds/7000.f, DashLeast, DashMost); bPunchDue = false; ArriveAt = -9.f; O->Threat(this, KRush, DashFor);
}
/** still held to him: somebody a dash is locked on cannot simply dash off, he has to turn it away */
bool AHeroCharacter::Hunted() const { return Threats.ContainsByPredicate([&](const FThreat& Q) { return Q.Cast == KRush && Q.St != 1 && Q.By.IsValid() && Q.By->IsDashing(); }); }
void AHeroCharacter::LockStep(float Dt)
{
	AHeroCharacter* O = DashTo.Get(); if (!O || O->bDown) { EndDash(); DashTo = nullptr; return; } const FVector C = O->GetActorLocation(), Me = GetActorLocation(); FVector Off = -Flat(C - Me)*Beside; if (DashSide == 1) Off = Off*.45 + Up*150.; else if (DashSide == 2) Off = Off*.6 - Up*(O->GetCharacterMovement()->IsFalling() ? 130. : 0.);
	const FVector To = C + Off - Me; DashT += Dt; DashDir = To.GetSafeNormal(1e-4, DashDir); const float Left = FMath::Max(DashFor - DashT, Dt); GetCharacterMovement()->Velocity = (To/Left).GetClampedToMaxSize(9500.); DashAsk = 0.f; if (Dash) Dash->Follow(Me + FVector(0, 0, 4));
	if (O->Turned(this, KRush) && FVector::Dist(C, Me) < 520.) { GetCharacterMovement()->Velocity = FVector::ZeroVector; return; }
	if (To.Size() < 70. || DashT > DashFor + .25f)
	{
		const bool bThere = FVector::Dist(C, Me) < 420.; EndDash(); DashTo = nullptr; UCharacterMovementComponent* M = GetCharacterMovement(); M->Velocity = FVector::ZeroVector; if (FBarrow::Ground(Me, Fx ? Fx->Ground : 0.f) + 130.f < Me.Z) { M->SetMovementMode(MOVE_Falling); HangLeft = FMath::Max(HangLeft, 1.2f); Hang(PunchOpen); }
		if (bThere) { ArriveAt = Clock; Prey_ = O; if (bPunchDue) Punch(); } bPunchDue = false;
	}
}
bool AHeroCharacter::Punch()
{
	if (IsDashing() && DashTo.IsValid()) { bPunchDue = true; return true; } AHeroCharacter* O = Prey_.Get(); if (Clock - ArriveAt > PunchOpen || !O || O->bDown || FVector::Dist(O->GetActorLocation(), GetActorLocation()) > 620. || PunchAt > 0.f) return false;
	Note(this, TEXT("punch")); ArriveAt = -9.f; Tell(DPunch, uint8(DashSide), FVector::ZeroVector, O); GoPunch(O, DashSide); return true;
}
void AHeroCharacter::GoPunch(AHeroCharacter* O, int32 Side)
{
	Prey_ = O; DashSide = Side; PunchAt = Clock + PunchWind; O->Threat(this, KPunch, PunchWind); Combo = 2; CastCount++; CastAt = Clock; Rest_ = .55f; if (Fx) { Fx->Swirl(PalGold, Spot(2), 120, 8, -20, 20, PunchWind, 8, 1.3f, 10).On = this; Fx->Say(TEXT("FistWind"), GetActorLocation(), .8f, 1.3f, GetRootComponent()); }
}
void AHeroCharacter::PunchLand()
{
	PunchAt = -9.f; AHeroCharacter* O = Prey_.Get(); if (!O || !Magic || O->bDown || O->Turned(this, KPunch) || FVector::Dist(O->GetActorLocation(), GetActorLocation()) > 760.) return; const FVector D = Flat(O->GetActorLocation() - GetActorLocation()); const bool bUp = O->GetCharacterMovement()->IsFalling();
	FHeroHit Q; Q.By = this; Q.Cast = KPunch; Q.Pal = PalGold; Q.From = GetActorLocation(); Q.bHeavy = Q.bNoBlock = true; Q.bCast = false; Q.Damage = 9.f; Q.Push = DashSide == 1 && bUp ? D*700. - Up*3600. : DashSide == 2 ? D*1300. + Up*2100. : D*4000. + Up*900.; Magic->Strike(O, Q); Magic->Boom(this, O, Q.Push.GetSafeNormal()); UCharacterMovementComponent* M = GetCharacterMovement(); M->Velocity = -D*480. + Up*(M->IsFalling() ? 160. : 0.); Hang(.9f);
}
