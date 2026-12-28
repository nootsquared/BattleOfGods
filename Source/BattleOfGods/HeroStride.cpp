// The third feel, on his feet: he runs flat out, goes down on one hip and slides, runs along walls and kicks off them, and his own spear can throw him into the air.
// Everything he does keeps the speed he had, so somebody who strings these together is always faster than somebody who does not.
#include "HeroCharacter.h"
#include "HeroRules.h"
#include "HeroCast.h"
#include "HeroHUD.h"
#include "HeroMap.h"
#include "HeroStyle.h"
#include "Components/CapsuleComponent.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"

namespace
{
	const FVector Up = FVector::UpVector; constexpr float Jog = 500.f, Flat_ = 770.f, SlideLeast = 330.f, WallSecs = 1.45f, KickOut = 560.f, KickUp = 560.f;
	float To(float X, float G, float R, float Dt) { return X + (G - X)*(1.f - FMath::Exp(-R*Dt)); }
}
float AHeroCharacter::Pace() const { return Ru().Air() ? (bRun ? 920.f : 700.f) : !Ru().Spear() ? RunSpeed : bRun ? Flat_ : Jog; }
/** is there a wall that way, near enough to touch, and how does it face */
bool AHeroCharacter::WallBy(const FVector& Way, float L, FVector& N, float High) const
{
	FHitResult Ht; FCollisionQueryParams Q(SCENE_QUERY_STAT(HeroWallRun), false, this); const FVector A = GetActorLocation() + Up*High; if (!GetWorld()->SweepSingleByChannel(Ht, A, A + Way*L, FQuat::Identity, ECC_Pawn, FCollisionShape::MakeSphere(12.f), Q)) return false; if (Ht.bStartPenetrating || Cast<APawn>(Ht.GetActor()) || FMath::Abs(Ht.ImpactNormal.Z) > .32) return false; N = Ht.ImpactNormal.GetSafeNormal2D(); return !N.IsNearlyZero();
}
void AHeroCharacter::Stride(float Dt, const FVector& Wish, float Fw, bool bCr)
{
	UCharacterMovementComponent* M = GetCharacterMovement(); const bool bAir = M->IsFalling(), bWalk = M->MovementMode == MOVE_Walking, bOk = Able() && !IsDashing() && !Working(); const FVector P = GetActorLocation(), V = M->Velocity; const float Sp = float(V.Size2D()); const uint8 Dirt = PalSand; StrideFx -= Dt;
	if (bWalk) { Lifts = 0; WallLast = FVector::ZeroVector; if (bThrown && Clock - ThrownAt > .25f) bThrown = false; } for (int i = 0; i < 4; i++) { ElemPop[i] = To(ElemPop[i], 0.f, 7.f, Dt); if (ElemCd[i] > 0.f && (ElemCd[i] -= Dt) <= 0.f) { ElemCd[i] = 0.f; ElemPop[i] = 1.f; } }
	// ---- down on one hip. It carries the speed he had and a little more, steers a little, and gains on the way down a ramp
	if (Sliding())
	{
		SlideT += Dt; const FVector Fn = M->CurrentFloor.HitResult.ImpactNormal; const float Down = bWalk ? float(FVector(Fn.X, Fn.Y, 0)|SlideD) : 0.f; SlideV = FMath::Min(SlideV + ((SlideT < .20f ? -120.f : -640.f) + Down*2600.f)*Dt, 1150.f); if (!Wish.IsNearlyZero()) SlideD = (SlideD + Wish*(Dt*1.5f)).GetSafeNormal2D(); const float Got = Sp/FMath::Max(SlideV, 1.f); SlideHit = SlideT > .08f && Got < .45f ? SlideHit + 1 : 0;
		if (!bOk || !bCr || SlideV < SlideLeast || SlideHit > 3) EndSlide(); else { if (!bAir) { M->Velocity.X = SlideD.X*SlideV; M->Velocity.Y = SlideD.Y*SlideV; } if (StrideFx <= 0.f && Fx && !bAir) { StrideFx = .035f; const FVector F = Spot(4) + SlideD*34.; Fx->Dust(F, 16, 2, 150, 60, Dirt, .8f, 46); Fx->Sparks(F, -SlideD + Up*.35, 3, 420, 130, PalGold, 1.f, .35f); } }
	}
	else if (bCr && !bCrWas && bWalk && bOk && !bGuard && Sp > 545.f)
	{
		const bool bBoost = Clock - SlideAt > .75f; SlideT = 0.f; SlideHit = 0; SlideD = V.GetSafeNormal2D(); SlideV = bBoost ? FMath::Clamp(Sp*1.28f, 930.f, 1080.f) : Sp; SlideAt = Clock; StrideFx = 0.f; M->Velocity = SlideD*SlideV; M->MaxWalkSpeedCrouched = SlideV; CamDipV -= 90.f; if (Fx) { Fx->Say(TEXT("WallSlab"), P, .42f, 1.55f, GetRootComponent()); Fx->Dust(Spot(4), 30, 7, 420, 80, Dirt, .9f, 60); Fx->Bloom(PalSand, Spot(4) + Up*12., 130, .3f, 8, 9, .15f, .6f, SlideD, .7f); }
	}
	else if (bCr && bAir && bCrWas && Sp > 545.f) bCr = false;        // held on the way down: he slides the moment he lands
	bCrWas = bCr;
	// ---- along a wall, for as long as his speed holds him up. Once for each wall until he touches the floor
	if (Walling())
	{
		WallT += Dt; FVector N; const float Rc = WallT < .3f ? 132.f : 92.f; const bool bOn = WallBy(-WallN, Rc, N) || WallBy(-WallN, Rc, N, 46.f); if (bOn) WallN = (WallN + (N - WallN)*FMath::Min(1.f, Dt*18.f)).GetSafeNormal2D(); WallD = (WallD - WallN*(WallD|WallN)).GetSafeNormal2D(); WallV = To(WallV, 820.f, 3.f, Dt); FVector Nf; const bool bFront = WallBy(WallD, 74.f, Nf) && (Nf|WallD) < -.6;
		if (Clock - JumpWant < .13f) { JumpWant = -10.f; EndWall(true); } else if (!bOn || !bAir || !bOk || bCr || Fw <= 0.f || WallT > WallSecs || bFront) EndWall(false); else
		{
			M->GravityScale = 0.f; const float u = WallT/WallSecs, Vz = FMath::Lerp(250.f, -230.f, FMath::SmoothStep(0.f, 1.f, u)); M->Velocity = WallD*WallV - WallN*(WallT < .3f ? 260. : 70.) + Up*Vz; if (Fx && StrideFx <= 0.f) { StrideFx = .11f; const FVector F = P - WallN*30. - Up*62.; Fx->Dust(F, 8, 2, 130, 46, Dirt, .7f, 20); Fx->Sparks(F, WallN - WallD*.8, 4, 360, 150, PalGold, 1.f, .3f); }
		}
	}
	else if (bAir && bOk && Fw > 0.f && !bGuard && Sp > 380.f && V.Z > -820. && Clock - WallAt > .24f && Clock - GroundAt > .07f && !(Act >= 0 && !ActEnd && Act <= CStatue) && !(Combo == 3 && WhirlT < .5f))
	{
		const FVector D = V.GetSafeNormal2D(), R = Up ^ D; for (int s = 1; s >= -1; s -= 2) { FVector N, N2; if (!WallBy((R*double(s) + D*.35).GetSafeNormal(), 112.f, N) || !WallBy(-N, 128.f, N2, 70.f)) continue; const double In = -(D|N); if (In > .80 || In < -.10 || (!WallLast.IsZero() && (N|WallLast) > .80)) continue; WallN = N; WallD = (D - N*(D|N)).GetSafeNormal2D(); if ((WallD|FRotator(0, GetControlRotation().Yaw, 0).Vector()) < .15) continue; WallS = ((Up ^ WallD)|(-N)) > 0. ? 1.f : -1.f; WallT = 0.f; WallV = FMath::Max(Sp, 700.f); WallLast = N; StrideFx = 0.f; Lifts = 0; if (Fx) { Fx->Say(TEXT("RockLand"), P, .38f, 1.5f, GetRootComponent()); Fx->Dust(P - N*34. - Up*50., 16, 5, 240, 70, Dirt, .9f, 40); } break; }
	}
	SlideX = To(SlideX, Sliding() ? 1.f : 0.f, 15.f, Dt); WallX = To(WallX, Walling() ? WallS : 0.f, 12.f, Dt); WallRoll = To(WallRoll, Walling() ? -WallS*10.f : Sliding() ? 2.4f : 0.f, 9.f, Dt); Hover = To(Hover, HoverG, HoverG > Hover ? 4.5f : 9.f, Dt);
}
void AHeroCharacter::EndSlide() { SlideT = -1.f; SlideAt = Clock; UCharacterMovementComponent* M = GetCharacterMovement(); if (!Far()) M->MaxWalkSpeed = FMath::Max(Pace(), float(M->Velocity.Size2D())); }
void AHeroCharacter::EndWall(bool bKick)
{
	WallT = -1.f; WallAt = Clock; if (Far()) return; UCharacterMovementComponent* M = GetCharacterMovement(); if (!bKick) { M->Velocity = WallD*WallV*.94 + WallN*60. + Up*FMath::Min(M->Velocity.Z, 60.); return; }
	M->Velocity = WallD*WallV*.86 + WallN*KickOut + Up*KickUp; JumpCount++; CamDipV -= 60.f; if (Fx) { const FVector F = GetActorLocation() - WallN*34. - Up*50.; Fx->Bloom(PalGold, F, 150, .28f, 9, 9, .2f, .9f, WallN, .8f); Fx->Dust(F, 14, 7, 420, 80, PalSand, .9f, 40); Fx->Sparks(F, WallN + Up*.4, 14, 620, 260, PalGold, 1.1f, .4f); Fx->Say(TEXT("J2"), F, .5f, .8f); }
}
/** somebody else's hero on this screen: only what his own machine says he is doing */
void AHeroCharacter::FarStride(float Dt)
{
	if (!Ru().Spear()) return; const bool bSl = FarKeys & 64, bWl = FarKeys & 128; const FVector V = GetVelocity(); if (bThrown && GetCharacterMovement()->MovementMode == MOVE_Walking && Clock - ThrownAt > .25f) bThrown = false; if (bSl) { if (!Sliding()) { SlideT = 0.f; if (Fx) Fx->Say(TEXT("WallSlab"), GetActorLocation(), .42f, 1.55f, GetRootComponent()); } SlideT += Dt; if (V.Size2D() > 60.) SlideD = V.GetSafeNormal2D(); } else SlideT = -1.f;
	if (bWl) { if (!Walling()) { WallT = 0.f; WallS = 0.f; } WallT += Dt; if (V.Size2D() > 60.) WallD = V.GetSafeNormal2D(); if (WallS == 0.f) for (int s = 1; s >= -1; s -= 2) { FVector N; if (WallBy((Up ^ WallD)*double(s), 95.f, N)) { WallS = float(s); break; } } } else WallT = -1.f;
	if ((StrideFx -= Dt) <= 0.f && Fx && (bSl || bWl)) { StrideFx = .06f; const FVector F = Spot(4) + (bWl ? (Up ^ WallD)*double(WallS*30.f) : SlideD*34.); Fx->Dust(F, 12, 2, 150, 56, PalSand, .8f, 40); Fx->Sparks(F, -V.GetSafeNormal() + Up*.3, 3, 400, 140, PalGold, 1.f, .3f); }
	SlideX = To(SlideX, bSl ? 1.f : 0.f, 15.f, Dt); WallX = To(WallX, bWl ? WallS : 0.f, 12.f, Dt); Hover = To(Hover, HoverG, HoverG > Hover ? 4.5f : 9.f, Dt);
}
/** his own spear throws him: the plain blow into the floor by his feet, or into a wall beside him */
void AHeroCharacter::Launch(const FVector& V)
{
	if (Far() || bDown || IsDashing() || Lifts > 0) return; Lifts++; UCharacterMovementComponent* M = GetCharacterMovement(); if (Sliding()) EndSlide(); if (Walling()) EndWall(false); if (bIsCrouched) UnCrouch(); const FVector H(M->Velocity.X, M->Velocity.Y, 0); FVector Nw = H*.85 + FVector(V.X, V.Y, 0); if (Nw.Size() > 1050.) Nw = Nw.GetSafeNormal()*1050.; M->SetMovementMode(MOVE_Falling); M->Velocity = Nw + Up*V.Z; JumpCount++; CamDipV -= 60.f; Rush = FMath::Max(Rush, .12f);
}

// ---------------------------------------------------------------- the trigger: down gathers, up lets go
bool AHeroCharacter::Wield(int32 e) { if (e < 0 || e > 3 || ElemCd[e] > 0.f || !Able() || IsDashing() || bGuard || Working() || (Magic && Magic->Busy(this)) || Clock - CastAt < .16f) return false; if (bRun) bRun = false; return Invoke(CSun + e); }
void AHeroCharacter::Trigger(APlayerController* PC)
{
	if (!Magic) return; const bool bDn = (bBot ? Held.Contains(EKeys::LeftMouseButton) : PC->IsInputKeyDown(EKeys::LeftMouseButton)), bJust = PC->WasInputKeyJustPressed(EKeys::LeftMouseButton);
	if (Magic->Gathers(this)) { if (bMenu || PC->WasInputKeyJustPressed(EKeys::RightMouseButton)) { Magic->Drop(this); bHoldFire = true; } else if (!bDn) Magic->Click(this, false); return; }
	if (bMenu || bHoldFire || Elem < 0 || Magic->Takes(this)) { WantAt = -9.f; return; } if (bJust) { WantAt = Clock; if (ElemCd[Elem] > .22f) { WantAt = -9.f; if (AHeroHUD* U = Cast<AHeroHUD>(PC->GetHUD())) U->NotYet(Elem); } } if (Clock - WantAt < .24f && Wield(Elem)) WantAt = -9.f;
}
/** what a blast costs, and what a beam costs. Long waits on purpose: whoever wants to keep hurting people has to keep changing what he throws */
void AHeroCharacter::Cool(int32 e, bool bLong) { static const float Tap[4] = { 4.5f, 5.f, 4.5f, 6.f }, Beam[4] = { 10.f, 11.f, 10.f, 13.f }; if (e < 0 || e > 3) return; ElemMax[e] = FMath::Max(.05f, (bLong ? Beam[e] : Tap[e])*Ru().Wait()); ElemCd[e] = ElemMax[e]; }
