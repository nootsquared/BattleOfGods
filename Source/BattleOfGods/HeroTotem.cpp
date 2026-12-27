#include "HeroTotem.h"
#include "HeroCharacter.h"
#include "HeroRules.h"
#include "HeroMap.h"
#include "HeroFx.h"
#include "HeroCape.h"
#include "HeroCast.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/AudioComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/KismetMaterialLibrary.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialParameterCollection.h"
#include "ProfilingDebugging/CsvProfiler.h"
CSV_DECLARE_CATEGORY_EXTERN(Hero);

namespace
{
	UStaticMesh* UMesh(const TCHAR* N) { return LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("/Game/Under/Meshes/%s.%s"), N, N), nullptr, LOAD_NoWarn | LOAD_Quiet); }
	float Damp(float A, float B, float S, float Dt) { return A + (B - A)*(1.f - FMath::Exp(-S*Dt)); }
}
AHeroTotems::AHeroTotems()
{
	PrimaryActorTick.bCanEverTick = true; PrimaryActorTick.TickGroup = TG_PostPhysics; USceneComponent* Rt = CreateDefaultSubobject<USceneComponent>(TEXT("Root")); SetRootComponent(Rt); Rt->SetMobility(EComponentMobility::Movable);
}
AHeroTotems* AHeroTotems::Get(UWorld* W, bool bMake) { if (!W) return nullptr; for (TActorIterator<AHeroTotems> I(W); I; ++I) return *I; return bMake ? W->SpawnActor<AHeroTotems>() : nullptr; }
void AHeroTotems::Show(bool b)
{
	if (b == bShown) return; bShown = b; SetActorHiddenInGame(!b); if (!b) { for (UAudioComponent* A : Snd) if (A) A->Stop(); return; } for (FOne& o : T) o = FOne(); Live = LoadObject<UMaterialParameterCollection>(nullptr, TEXT("/Game/Under/Materials/MPC_Under.MPC_Under"));
	if (Body.Num()) return; auto One = [&](UStaticMesh* M, bool bMid) { UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this); C->SetMobility(EComponentMobility::Movable); C->SetStaticMesh(M); C->SetCollisionEnabled(ECollisionEnabled::NoCollision); C->SetCastShadow(bMid); C->SetupAttachment(RootComponent); C->SetUsingAbsoluteLocation(true); C->SetUsingAbsoluteRotation(true); C->RegisterComponent(); if (bMid) Mid.Add(C->CreateDynamicMaterialInstance(0)); return C; };
	for (int i = 0; i < 2; i++) { for (const TCHAR* N : { TEXT("SM_U_Totem"), TEXT("SM_U_TotemRingA"), TEXT("SM_U_TotemRingB") }) { Body.Add(One(UMesh(N), true)); if (Mid.Last()) Mid.Last()->SetScalarParameterValue(TEXT("Seed"), i*.37f); } UPointLightComponent* L = NewObject<UPointLightComponent>(this); L->SetMobility(EComponentMobility::Movable); L->SetupAttachment(RootComponent); L->SetUsingAbsoluteLocation(true); L->SetLightColor(FLinearColor(1.f, .62f, .20f)); L->SetAttenuationRadius(900.f); L->SetIntensityUnits(ELightUnits::Candelas); L->SetIntensity(40.f); L->SetCastShadows(false); L->RegisterComponent(); Lamp.Add(L); }
	Wall = One(UMesh(TEXT("SM_U_Field")), false); Wall->SetWorldLocationAndRotation(FBarrow::W(0, 0, 0), FRotator(0, 90, 0)); Wall->SetVisibility(false); Wall->SetTranslucentSortPriority(-2);
	Crown = One(UMesh(TEXT("SM_U_Crown")), false); Crown->SetWorldLocationAndRotation(FBarrow::W(0, 0, 0), FRotator(0, 90, 0));
}
UAudioComponent* AHeroTotems::Loop(int32 k, const TCHAR* Name, float Range)
{
	if (Snd.Num() <= k) Snd.SetNum(k + 1); if (!Snd[k]) if (AHeroMap* M = AHeroMap::Get(GetWorld())) if (UAudioComponent* C = M->Hold(Name, Range)) { C->SetUsingAbsoluteLocation(true); Snd[k] = C; } return Snd[k];
}
void AHeroTotems::Tick(float Dt)
{ CSV_SCOPED_TIMING_STAT(Hero, Totems);
	Super::Tick(Dt); const AHeroState* S = AHeroState::Get(this); if (!bShown || !S) return; Clock += Dt; AHeroFx* Fx = AHeroFx::Get(GetWorld()); const bool bTot = S->Rules.Totems(); for (UStaticMeshComponent* C : Body) if (C && C->IsVisible() != bTot) C->SetVisibility(bTot); for (UPointLightComponent* L : Lamp) if (L && L->IsVisible() != bTot) L->SetVisibility(bTot); if (bTot) for (int i = 0; i < 2; i++) Draw(i, Dt, S, Fx); Zone(Dt, S, Fx);
}
void AHeroTotems::Draw(int32 i, float Dt, const AHeroState* S, AHeroFx* Fx)
{
	FOne& o = T[i]; AHeroMap* M = AHeroMap::Get(GetWorld()); AHeroCharacter* H = S->Held[i]; if (H && (H->bAway || H->bPosed)) H = nullptr; const bool bHome = !H && FVector::Dist2D(S->TotAt[i], FBarrow::Statue(i)) < 60.f; const float G = H ? 0.f : S->Grab[i];
	// where it wants to be: over its seat, over the spot it was dropped on, or behind the left shoulder of whoever has it
	FVector To; float Sz; if (H) { const FRotator Y(0, H->GetActorRotation().Yaw, 0); const float Bob = FMath::Sin(Clock*2.3f + i*2.f)*7.f; To = H->GetActorLocation() - Y.Vector()*62. - FRotationMatrix(Y).GetUnitAxis(EAxis::Y)*(i ? 74. : 98.) + FVector(0, 0, (i ? 128. : 84.) + Bob); if (S->Held[1 - i] == H && !i) To += Y.Vector()*(-22.); Sz = .36f; }
	else { const float h = bHome ? 232.f : 165.f; To = S->TotAt[i] + FVector(0, 0, h + 11.f*FMath::Sin(Clock*1.15f + i*2.f) + 4.f*FMath::Sin(Clock*2.7f)); Sz = bHome ? 1.f : .72f; }
	const bool bFin = S->Stage == SEnd && S->Rules.Totems(); if (bFin) { FVector C; float Yw; AHeroState::Podium(C, Yw); const float a = Clock*1.05f + i*PI; To = C + FVector(FMath::Cos(a)*250., FMath::Sin(a)*250., 395. + 26.*FMath::Sin(Clock*1.4f + i*2.f)); Sz = .62f; }
	if (!o.bSet || S->Fresh_) { o.bSet = true; o.P = To; o.V = FVector::ZeroVector; o.S = Sz; o.Was = H; }
	// changes hands: it leaps
	if (o.Was.Get() != H || (o.Was.IsStale() && !H))
	{
		AHeroCharacter* W = o.Was.Get(); o.Was = H; o.Since = 0.f; const uint8 Pal = PalGold; if (H) { if (Fx) { Fx->Bloom(Pal, o.P, 420, .55f, 18, 13, .5f, 1.f); Fx->Sparks(o.P, FVector::UpVector, 54, 900, 620, Pal, 1.7f, .9f); FFxSwirl& s = Fx->Swirl(PalGold, H->GetActorLocation(), 230, 34, -90, 150, .75f, 7, 1.7f, 11.f); s.On = H; s.Len = .6f; Fx->Shake(o.P, .38f, 1700); Fx->Lamp(o.P, PalGold, 180, .4f, 1500); } o.V = FVector(0, 0, 520); H->Skin(PalGold, 1.1f, .35f); if (H->Here()) { H->InkFlash(.10f); H->Rush = FMath::Max(H->Rush, .8f); H->KickCam(-46); } if (M) M->Play(TEXT("TotemTake"), o.P, 1.f, i ? 1.06f : 1.f, 150.f); }
		else { if (Fx && !bHome) { Fx->Bloom(Pal, o.P, 260, .5f, 12, 10, .5f, .8f); Fx->Sparks(o.P, FVector::UpVector, 30, 620, 420, Pal, 1.5f, .8f); } o.V = FVector(0, 0, 380); if (M && !bHome) M->Play(TEXT("TotemDrop"), S->TotAt[i], 1.f, 1.f, 120.f); } if (o.Trail >= 0 && Fx) { Fx->End(o.Trail); o.Trail = -1; }
	}
	o.Since += Dt; const float Kp = H ? 110.f : 34.f, Kd = H ? 15.f : 8.2f; FVector A = (To - o.P)*Kp - o.V*Kd; o.V += A*Dt; o.P += o.V*Dt; if (FVector::DistSquared(o.P, To) > FMath::Square(3500.)) { o.P = To; o.V = FVector::ZeroVector; } { const float Fs = (Sz - o.S)*90.f - o.SV*11.f; o.SV += Fs*Dt; o.S = FMath::Max(.05f, o.S + o.SV*Dt); }
	// it feels hands reaching for it
	o.Hot = Damp(o.Hot, FMath::Max(G, FMath::Exp(-o.Since*3.f)*(o.Since < 5.f ? 1.f : 0.f)), 9.f, Dt); o.Spin = Damp(o.Spin, H ? 70.f : 26.f + 620.f*G*G, 5.f, Dt); o.Yaw = FMath::Fmod(o.Yaw + o.Spin*Dt, 360.f); FVector L = FVector::ZeroVector; if (G > 0.f && S->GrabBy[i]) L = (S->GrabBy[i]->GetActorLocation() - o.P).GetSafeNormal2D()*.30*G; else if (H) L = (o.V - H->GetVelocity()*.0)*(-.00042); L = L.GetClampedToMaxSize(.42); o.Lean += (L - o.Lean)*(1.f - FMath::Exp(-7.f*Dt)); const FVector Sh = G > 0.f ? R.VRand()*3.5*G : FVector::ZeroVector;
	const FQuat Tilt = FQuat::FindBetweenNormals(FVector::UpVector, (FVector::UpVector + o.Lean).GetSafeNormal()); const float a = Clock*.55f + i, k = 1.f - .30f*G; for (int j = 0; j < 3; j++) { UStaticMeshComponent* C = Body[i*3 + j]; if (!C) continue; const float ys = j == 0 ? o.Yaw : j == 1 ? -o.Yaw*1.35f : o.Yaw*.8f; const FQuat Q = Tilt*(j == 0 ? FQuat::Identity : FQuat(FVector(FMath::Cos(a*(j == 1 ? 1.f : -.7f)), FMath::Sin(a*(j == 1 ? 1.f : -.7f)), 0), j == 1 ? .34f : -.46f))*FQuat(FVector::UpVector, FMath::DegreesToRadians(ys)); C->SetWorldLocationAndRotation(o.P + Sh, Q); C->SetWorldScale3D(FVector(o.S*(j ? k : 1.f))); if (Mid.IsValidIndex(i*3 + j) && Mid[i*3 + j]) Mid[i*3 + j]->SetScalarParameterValue(TEXT("Hot"), o.Hot); }
	if (Lamp.IsValidIndex(i) && Lamp[i]) { Lamp[i]->SetWorldLocation(o.P); Lamp[i]->SetIntensity((H ? 14.f : 34.f)*(1.f + 2.4f*o.Hot + .12f*FMath::Sin(Clock*3.1f))); }
	if (UAudioComponent* C = Loop(i, TEXT("TotemHum"), 26.f)) { C->SetWorldLocation(o.P); if (!C->IsPlaying()) C->Play(i*3.f); C->SetVolumeMultiplier((H ? .35f : .8f) + .5f*G); C->SetPitchMultiplier(1.f + .55f*G + (i ? .03f : 0.f)); }
	if (!Fx) return;
	// silk of light: drawn in while someone takes it, a long tail while someone runs with it, a slow turn round it otherwise
	o.Next -= Dt; if (G > 0.f && S->GrabBy[i]) { if (o.Next < 0.f) { o.Next = .085f; const FVector Hn = S->GrabBy[i]->Spot(2); FFxSwirl& s = Fx->Swirl(PalGold, o.P, 210.f*(1.f - .4f*G), 26, -110, 130, .42f, 4, 1.2f, 7.f + 4.f*G); s.Len = .5f; Fx->Sparks(o.P, (Hn - o.P).GetSafeNormal(), 5, 700, 160, PalGold, 1.1f, .45f); } }
	else if (H || bFin) { const FVector Vl = H ? H->GetVelocity() : o.V; const float V = float(Vl.Size()); if (o.Trail < 0 && V > 250.f && o.Since > .35f) o.Trail = Fx->Trail(PalGold, .42f, .55f, 5, o.P, Vl.GetSafeNormal()); else if (o.Trail >= 0) { if (V < 120.f) { Fx->End(o.Trail); o.Trail = -1; } else Fx->Follow(o.Trail, o.P); } if (o.Next < 0.f) { o.Next = .5f; Fx->Sparks(o.P, FVector::UpVector, 2, 90, 80, PalGold, .9f, .8f); } }
	else if (o.Next < 0.f) { o.Next = 1.05f; FFxSwirl& s = Fx->Swirl(PalGold, S->TotAt[i] + FVector(0, 0, 40), 178.f*o.S, 96.f*o.S, -20, 330.f*o.S, 2.3f, 3, .85f, 6.5f); s.Len = .42f; Fx->Sparks(o.P - FVector(0, 0, 100), FVector::UpVector, 4, 130, 120, PalGold, 1.f, 1.5f); }
}
void AHeroTotems::Zone(float Dt, const AHeroState* S, AHeroFx* Fx)
{
	const bool b = S->OverAt != 0.f && S->Stage != SOff; const float t = b ? S->Ago(S->OverAt) : 0.f; if (Wall) Wall->SetVisibility(b); AHeroMap* M = AHeroMap::Get(GetWorld()); if (!b) { OverWas = 0.f; bStopped = bPoured = false; for (int32 k = 2; k < Snd.Num(); k++) if (Snd[k] && Snd[k]->IsPlaying()) Snd[k]->FadeOut(.6f, 0.f); if (Live) { UKismetMaterialLibrary::SetScalarParameterValue(this, Live, TEXT("FieldDrop"), 0.f); UKismetMaterialLibrary::SetScalarParameterValue(this, Live, TEXT("FieldR"), 121.f); } return; }
	if (RoundWas != float(S->Round)) { RoundWas = float(S->Round); OverWas = 0.f; bStopped = bPoured = false; } const FVector Mid_ = FBarrow::RegC; const float Rd = S->Ring(), Dp = FMath::Clamp(t/AHeroState::PourSecs, 0.f, 1.f), Mv = S->Closing() && Rd > AHeroState::RingEnd + 1.f ? 1.f : 0.f; if (Live) { UKismetMaterialLibrary::SetVectorParameterValue(this, Live, TEXT("FieldC"), FLinearColor(float(Mid_.X), float(Mid_.Y), 0.f, 0.f)); auto P = [&](const TCHAR* N, float v) { UKismetMaterialLibrary::SetScalarParameterValue(this, Live, N, v); }; P(TEXT("FieldR"), Rd*.01f); P(TEXT("FieldDrop"), Dp*Dp*(1.6f - .6f*Dp)); P(TEXT("Surge"), Mv); /* while it only stands there it is thin enough to look past */ Amt = FMath::FInterpTo(Amt, Mv > 0.f || Dp < 1.f ? 1.f : .34f, Dt, 1.6f); P(TEXT("FieldAmt"), Amt); }
	const APlayerController* PC = GetWorld()->GetFirstPlayerController(); if (!PC || !PC->PlayerCameraManager) return; const FVector E = PC->PlayerCameraManager->GetCameraLocation(); AHeroCharacter* H = Cast<AHeroCharacter>(PC->GetPawn()); const FVector Out = (E - Mid_).GetSafeNormal2D(1e-3, FVector::ForwardVector); FVector Nr = Mid_ + Out*Rd; Nr.Z = FBarrow::Ground(FVector(Nr.X, Nr.Y, 0)); const float D = Rd - float(FVector::Dist2D(E, Mid_));
	if (OverWas <= 0.f && t < 2.f && M) { M->Flat(TEXT("ZonePour"), .6f); } OverWas = 1.f; if (Dp >= 1.f && !bPoured) { bPoured = true; if (Fx && t < 6.f) Fx->Shake(E, .15f, 9000); if (M && t < 6.f) M->Flat(TEXT("ZoneLand"), .6f); } if (Dp >= 1.f && !Mv && !bStopped && S->Closing()) { bStopped = true; if (M) M->Flat(TEXT("ZoneStop"), .9f); if (Fx) Fx->Shake(E, .35f, 9000); }
	// one deep voice that everybody hears a little, one close one that shakes the chest of whoever stands by it
	if (UAudioComponent* C = Loop(2, TEXT("ZoneFar"), 260.f)) { if (!C->IsPlaying()) { C->SetVolumeMultiplier(1.f); C->FadeIn(2.f, 1.f); } C->SetWorldLocation(FVector(Nr.X, Nr.Y, E.Z)); C->SetPitchMultiplier(1.f + .12f*Mv); C->SetVolumeMultiplier(Mv > 0.f ? 1.f : .22f); }
	if (UAudioComponent* C = Loop(3, TEXT("ZoneNear"), 34.f)) { if (!C->IsPlaying()) C->Play(); C->SetWorldLocation(FVector(Nr.X, Nr.Y, E.Z)); const float n = FMath::Clamp(1.f - D/2600.f, 0.f, 1.f); C->SetVolumeMultiplier(FMath::Max(.01f, n*(.35f + .65f*Mv)*Dp)); C->SetPitchMultiplier(.92f + .16f*n); }
	if (H && Dp >= 1.f && !H->bPosed) { const float n = FMath::Clamp(1.f - D/900.f, 0.f, 1.f); H->Trauma = FMath::Max(H->Trauma, .12f*n*Mv); H->Heat = FMath::Max(H->Heat, .0f); }
	// sand and sparks thrown up along its foot, on the stretch he can see
	if (Fx && Dp > .9f && (KickT -= Dt) < 0.f && D < 5200.f) { KickT = Mv > 0 ? .045f : .13f; const float A0 = float(FMath::Atan2(Out.Y, Out.X)), Sp = FMath::Min(1.35f, 2600.f/FMath::Max(Rd, 600.f)); for (int n = 0; n < 2; n++) { const float a = A0 + R.FRandRange(-1.f, 1.f)*R.FRand()*Sp; FVector P(Mid_.X + FMath::Cos(a)*Rd, Mid_.Y + FMath::Sin(a)*Rd, 0); if (!FBarrow::Walk(P)) continue; P.Z = FBarrow::Ground(P) + 8.f; const FVector In(-FMath::Cos(a), -FMath::Sin(a), 0); if (n == 0) Fx->Dust(P + In*40., 60, 2, 230, 130, PalSand, 1.2f, 130); else Fx->Sparks(P + In*25., (In*.5 + FVector::UpVector).GetSafeNormal(), 5, 620, 200, PalGold, 1.3f, .8f); } }
}

// ------------------------------------------------------------------ what the wall does to a hero: it carries him, and if stone holds him back it lifts him over
void UHeroMove::CalcVelocity(float Dt, float Fric, bool bFluid, float Brake)
{
	const FVector C0 = Carry; Velocity -= CarryWas; Super::CalcVelocity(Dt, Fric, bFluid, Brake); if (!C0.IsZero()) { const FVector Out = (GetActorLocation() - FBarrow::RegC).GetSafeNormal2D(); const double o = Velocity|Out; if (o > 0.) Velocity -= Out*o; } Velocity += C0; CarryWas = C0;
}
void AHeroCharacter::Toss(const FVector& To)
{
	const FVector P = GetActorLocation(); TossA = P; TossB = To + FVector(0, 0, 94); TossT = 0.f; const float L = float(FVector::Dist2D(TossA, TossB)); TossL = FMath::Clamp(.52f + L/2600.f, .60f, .95f); const bool bOver = FBarrow::bOn && !FBarrow::Through(P, TossB); TossH = bOver ? FMath::Max(260.f, 190.f - float((TossA.Z + TossB.Z)*.5)) : 200.f; if (Magic && Act >= 0 && ActGo < 0.f) Magic->Stop(this); Tell(DToss, 0, (TossB - TossA).GetSafeNormal()); TossFx();
}
void AHeroCharacter::TossFx()
{
	if (Far()) { TossT = 0.f; TossL = .8f; } const FVector P = GetActorLocation(); Skin(PalGold, 1.25f, .5f); if (!Fx) return; TossTr = Fx->Trail(PalGold, 1.15f, .5f, 11, P, FVector::UpVector); Fx->Bloom(PalGold, P, 300, .45f, 16, 14, .6f, .9f); Fx->Sparks(P, FVector::UpVector, 34, 900, 420, PalGold, 1.6f, .8f); Fx->Dust(P - FVector(0, 0, 85), 90, 9, 460, 120, PalSand, 1.1f, 120); if (AHeroMap* M = AHeroMap::Get(GetWorld())) M->Play(TEXT("ZoneToss"), P, 1.f, FMath::FRandRange(.95f, 1.05f), 70.f); if (Here()) { Rush = 1.f; KickV -= 60.f; }
}
void AHeroCharacter::Unhand()
{
	if (Fx && TossTr >= 0) Fx->End(TossTr); TossTr = -1; PinT = StallT = 0.f; if (UHeroMove* M = Cast<UHeroMove>(GetCharacterMovement())) { M->Carry = M->CarryWas = FVector::ZeroVector; if (TossT >= 0.f && !Far()) M->SetMovementMode(MOVE_Walking); } TossT = -1.f;
}
void AHeroCharacter::Shroud(bool b)
{
	if (b == bShroud) return; bShroud = b; if (b) { Veiled.Reset(); ForEachComponent<UPrimitiveComponent>(false, [this](UPrimitiveComponent* C) { if (!C->bHiddenInGame) { Veiled.Add(C); C->SetHiddenInGame(true); } }); } else { for (const TWeakObjectPtr<UPrimitiveComponent>& C : Veiled) if (C.IsValid()) C->SetHiddenInGame(false); Veiled.Reset(); }        // his capsule is never drawn, and has to stay that way if (Cape) Cape->SetActorHiddenInGame(b);
	GetMesh()->SetCastHiddenShadow(!b);      // nor the shadow, which gives him away just as well
}
// a crowd can press a man a hand deep into a wall, and from there a dash takes him on into it. The moment he is in the stone, or under the floor, he is back where he last stood
void AHeroCharacter::Firm()
{
	if (!FBarrow::bOn || Far() || TossT >= 0.f || bAway || bWait || bPosed) { FirmAt = FVector::ZeroVector; return; }
	const FVector P = GetActorLocation(); auto Stone = [](const FVector& q) { return FBarrow::Solid(q) && q.Z < FBarrow::Ground(q) + 40.; }; bool bIn = Stone(P); for (int32 k = 0; k < 4 && bIn; k++) bIn = Stone(P + FRotator(0, k*90.f, 0).Vector()*14.);
	const bool bUnder = P.Z < FBarrow::Z0 - 900.f && !FBarrow::Pit(P);
	if (!bIn && !bUnder) { if (!FBarrow::Solid(P) && !FBarrow::Pit(P) && FMath::Abs(P.Z - FBarrow::Ground(P) - 92.) < 45. && !FBarrow::Solid(P + (P - FirmAt).GetSafeNormal2D()*30.)) FirmAt = P; return; }
	if (FirmAt.IsZero()) return; UE_LOG(LogTemp, Display, TEXT("HERO firm: %s out of the %s at %.1f %.1f, back %.0f cm"), *GetName(), bIn ? TEXT("stone") : TEXT("deep"), P.Y/100, P.X/100, FVector::Dist2D(P, FirmAt));
	SetActorLocation(FirmAt, false, nullptr, ETeleportType::TeleportPhysics); GetCharacterMovement()->Velocity = FVector::ZeroVector;
}
void AHeroCharacter::Zoned(float Dt)
{
	UHeroMove* M = Cast<UHeroMove>(GetCharacterMovement()); if (!M) return; M->Carry = FVector::ZeroVector;
	if (TossT >= 0.f)
	{
		TossT += Dt; if (Fx && TossTr >= 0) Fx->Follow(TossTr, GetActorLocation()); Skin(PalGold, 1.1f, .12f); const bool bEnd = TossT >= TossL;
		if (!Far()) { const float u = FMath::Clamp(TossT/TossL, 0.f, 1.f), e = FMath::SmoothStep(0.f, 1.f, u)*.45f + u*.55f, q = FMath::Abs(2.f*u - 1.f); FVector P = FMath::Lerp(TossA, TossB, double(e)); P.Z += TossH*(1.f - q*q*q); M->SetMovementMode(MOVE_Flying); M->Velocity = (P - GetActorLocation())/FMath::Max(Dt, .001f); if (M->Velocity.Size() > 3200) M->Velocity = M->Velocity.GetSafeNormal()*3200; const FVector Vk = M->Velocity; SetActorLocation(P, false, nullptr, ETeleportType::TeleportPhysics); M->Velocity = FVector::ZeroVector; if (bEnd) { SetActorLocation(TossB, false, nullptr, ETeleportType::TeleportPhysics); M->SetMovementMode(MOVE_Walking); M->Velocity = FVector(Vk.X, Vk.Y, 0).GetClampedToMaxSize(420.); LandFx(700.f, TossB - FVector(0, 0, 92)); } }
		if (bEnd) { if (Fx) { if (TossTr >= 0) Fx->End(TossTr); const FVector F = GetActorLocation() - FVector(0, 0, 88); Fx->Bloom(PalGold, F, 260, .4f, 14, 12, .15f, .7f); Fx->Dust(F, 80, 10, 480, 120, PalSand, 1.f, 70); } TossTr = -1; TossT = -1.f; PinT = 0.f; } return;
	}
	const AHeroState* S = AHeroState::Get(this); if (Far() || !S || S->OverAt == 0.f || bDown || bAway || bPosed || bWait || !FBarrow::bOn || (S->Stage != SFight && S->Stage != SOver)) { PinT = StallT = 0.f; return; }
	const float Rd = S->Ring(); const FVector P = GetActorLocation(), Rc = FBarrow::RegC, Ot = (P - Rc).GetSafeNormal2D(); auto Core = [&](const FVector& q) { FVector c = Rc + (q - Rc).GetSafeNormal2D()*FMath::Min(420.f, Rd*.5f); c.Z = FBarrow::Ground(c) + 90.; return FBarrow::Near(c); }; const float x = float(FVector::Dist2D(P, Rc)) - (Rd - 85.f); if (x <= 0.f || S->Ago(S->OverAt) < AHeroState::PourSecs*.8f) { PinT = StallT = 0.f; PinP = P; return; }
	// along the way he would walk, never into a wall
	if ((PushT -= Dt) < 0.f) { PushT = .12f; FVector N; bool bGap = false; const FVector Mid_ = Core(P); bPushOk = FBarrow::Way(P - FVector(0, 0, 90), Mid_, N, bGap) && !bGap; PushD = bPushOk ? (N - P).GetSafeNormal2D() : -Ot; if (bPushOk && (PushD|-Ot) < -.25) bPushOk = false; }
	const float Sp = 150.f + FMath::Clamp(x, 0.f, 300.f)*1.9f; if (!IsDashing()) M->Carry = PushD*Sp; if (M->MovementMode == MOVE_Flying && Act < 0 && !IsDashing()) AddActorWorldOffset(PushD*Sp*Dt, true);
	if (Fx && (PushS -= Dt) < 0.f) { PushS = .09f; const FVector O = Ot; FFxSwirl& s = Fx->Swirl(PalGold, P + O*60. - FVector(0, 0, 30), 85, 40, -60, 110, .34f, 2, .7f, 7.f, -O); s.Len = .5f; Fx->Sparks(P + O*50., -O, 3, 520, 160, PalGold, 1.f, .4f); }
	// it is solid: a dash or a run at it ends there
	if (x > 45.f) AddActorWorldOffset(-Ot*FMath::Min(double(x - 45.f), 1600.*Dt), true);
	// stone, a pit or a spell is holding him: he goes over it while he is still inside, never through to the far side of the wall
	{ const float In_ = float((PinP - P).Size2D())/FMath::Max(Dt, .001f); StallT = In_ < 70.f ? StallT + Dt : FMath::Max(0.f, StallT - Dt*2.f); PinP = P; }
	PinT = x > 70.f || (x > 12.f && StallT > .12f) || (!bPushOk && x > 25.f) ? PinT + Dt : FMath::Max(0.f, PinT - Dt*2.f); if (PinT > .10f || x > 160.f)
	{
		FVector Best = FVector::ZeroVector; float Bd = 1e9f; const float A0 = float(FMath::Atan2(Ot.Y, Ot.X)); for (int k = 0; k < 90; k++) { const float r = FMath::Max(380.f, Rd - 260.f - (k%9)*110.f), a = A0 + ((k/9)%2 ? 1.f : -1.f)*((k/9 + 1)/2)*170.f/FMath::Max(r, 200.f); const FVector q(Rc.X + FMath::Cos(a)*r, Rc.Y + FMath::Sin(a)*r, 0); if (!FBarrow::Walk(q) || FBarrow::Pit(q)) continue; FVector g = q; g.Z = FBarrow::Ground(q); if (FBarrow::Water(g)) continue; const float d = float(FVector::Dist(g, P)); if (d > Bd || d < 170.f) continue; FVector N; bool bG = false; float Lf = 0; if (r > 900.f && !FBarrow::Way(g, Core(g), N, bG, &Lf)) continue; Bd = d; Best = g; }
		if (Bd < 1e8f) { PinT = StallT = 0.f; Toss(Best); UE_LOG(LogTemp, Display, TEXT("HERO zone: %s lifted %.0f cm, %.0f past the wall"), *Called(), Bd, x); }
	}
}
// ---------------------------------------------------------------- when it has been won
/** a round: whoever is left of the winners lifts his spear. The match: they stand together in front of the stands, the totems circle over them, and the camera comes down to them */
// what goes with it: gold is drawn in round his feet, runs up him like the dash does, and breaks at the point of the spear; then the foot of the spear comes down on the stone
void AHeroCharacter::Triumph(AHeroCharacter* O, float Dt)
{
	if (!Fx || !O) return; const float w = O->WinT, w0 = w - Dt; auto At = [&](float s) { return w >= s && w0 < s; }; const FVector G = O->GetActorLocation() - FVector(0, 0, 88), U(0, 0, 1); const bool bMain = O->WinPose == 90;
	if (At(.02f)) for (int i = 0; i < 4; i++) Fx->Swirl(i%2 ? PalLight : PalGold, G + U*10., 270 - 26*i, 58, 6 + 8*i, 70 + 16*i, .48f, 4, 1.1f, 10).Len = .5f;
	if (At(.44f)) { for (int i = 0; i < 6; i++) Fx->Swirl(i%3 == 2 ? PalLight : PalGold, G, 86 + 5*i, 30 + 9*i, 6, 330 + 46*i, .72f + .06f*i, 5, 1.7f, 12).Len = .6f; O->Skin(PalGold, 1.1f, .55f); Fx->Dust(G, 60, bMain ? 22 : 9, 760, 110, PalSand, 1.3f, 60); Fx->Mark(GWave, PalSand, G, bMain ? 620 : 300, .6f); Fx->Mark(GSun, PalGold, G, bMain ? 420 : 220, 1.1f); if (bMain) Fx->Shake(G, .35f, 4000); if (O->Cape) O->Cape->Stream(O->GetActorForwardVector()); }
	if (At(.68f)) { const FVector P = O->Spot(1); if (bMain) { Fx->Bloom(PalGold, P, 560, .7f, 22, 18, .5f, 1.f); Fx->Sparks(P, U, 80, 1300, 760, PalGold, 1.9f, 1.4f); Fx->Lamp(P, PalLight, 240, .7f, 2400); Fx->Shake(P, .55f, 4000); } else { Fx->Bloom(PalGold, P, 220, .45f, 12, 9, .4f, .7f); Fx->Sparks(P, U, 26, 800, 420, PalGold, 1.4f, 1.f); } }
	const float Pl = bMain ? 3.37f : O->WinPose == 91 ? 1.62f : 1e6f; if (At(Pl)) { const FVector P = G + O->GetActorRightVector()*40. + O->GetActorForwardVector()*18.; Fx->Dust(P, 10, 9, 420, 60, PalSand, 1.f, 40); Fx->Sparks(P, U, bMain ? 26 : 10, 420, 200, PalGold, 1.1f, .5f); Fx->Mark(GWave, PalGold, P, bMain ? 360 : 180, .45f); if (bMain) Fx->Shake(P, .3f, 3000); }
}
void AHeroCharacter::Finale(float Dt)
{
	const AHeroState* S = AHeroState::Get(this); const bool bEnd = S && S->Stage == SEnd && !bPosed, bWon = S && S->Stage == SOver && S->Won < 2; if (!bEnd && FinT >= 0.f) { FinT = -1.f; bWatch = false; bCam = false; }
	if (!S || !Magic) return; if (!bEnd) { for (AHeroCharacter* O : Magic->All) if (O) { const bool b = bWon && (O->Team ? 1 : 0) == S->Won && !O->bDown && !O->bAway && O->Act < 0 && !O->bGuard && O->GetVelocity().Size2D() < 90.f && (O != this || O->Clock - O->CastAt > .7f); if (!b) { O->WinPose = -1; O->WinT = 0.f; } else { if (O->WinPose < 0) O->WinPose = 90 + O->GetUniqueID()%2; O->WinT += Dt; } } return; }
	FVector C; float Yw; AHeroState::Podium(C, Yw); if (!FBarrow::bOn) C.Z = Fx ? Fx->Ground : GetActorLocation().Z - 92.; const FVector F = FRotator(0, Yw, 0).Vector(), Sd(-F.Y, F.X, 0), U(0, 0, 1); const float Was = FMath::Max(FinT, 0.f); FinT = Was + Dt; const float t = FinT; auto E = [](float a, float b, float x) { x = FMath::Clamp((x - a)/(b - a), 0.f, 1.f); return x*x*x*(x*(x*6.f - 15.f) + 10.f); };
	for (AHeroCharacter* O : Magic->All) if (O) O->Rim(2);    // no coloured lines round the winners
	int32 n = 0; for (AHeroCharacter* O : Magic->All) if (O && !O->bAway && FVector::Dist2D(O->Home, C) < 1000.) { const float st = 1.62f + .13f*n; if (t > st) { if (O->WinPose < 0) { O->WinPose = 90; O->WinT = 0.f; const float x = float((O->Home - C)|Sd); if (FMath::Abs(x) > 40.f) O->WinPose = FMath::Abs(x) > 300.f ? 92 : x > 0 ? 91 : 92; } O->WinT += Dt; Triumph(O, Dt); } n++; }
	// leaves of gold come down over them for as long as they stand there
	if (Fx && t > 2.1f && FMath::FloorToInt(t/.09f) != FMath::FloorToInt(Was/.09f)) { FRandomStream& R = Fx->R; for (int i = 0; i < 2; i++) Fx->Sparks(C + Sd*R.FRandRange(-900.f, 900.f) - F*R.FRandRange(-260.f, 700.f) + U*R.FRandRange(620.f, 900.f), -U, 2, 120, 160, R.FRand() < .25f ? PalLight : PalGold, 1.5f, 3.2f); }
	// the camera: far off while they come down, then in low under the raised spear, then slowly round them behind the list
	const float a = E(.55f, 1.95f, t), b = E(3.9f, 7.2f, t), Dr = FMath::Sin((t - 4.f)*.16f)*b; const FVector P0 = C + F*1350. - Sd*520. + U*330., L0 = C + U*330., P1 = C + F*405. + Sd*95. + U*62., L1 = C + U*158., P2 = C + F*(690. - 40.*b) + Sd*(330.*Dr) + U*120., L2 = C + U*150.;
	const FVector Pp = FMath::Lerp(FMath::Lerp(P0, P1, a), P2, b) + FVector(FMath::Sin(t*1.1f), FMath::Sin(t*.9f + 2.f), FMath::Sin(t*1.3f + 1.f))*1.6; const FVector Ll = FMath::Lerp(FMath::Lerp(L0, L1, a), L2, b); const float Hit = t > 2.06f ? FMath::Exp(-(t - 2.06f)*5.f) : 0.f; bWatch = true; WatchAt = Pp; WatchRot = (Ll - Pp).Rotation(); WatchFov = FMath::Lerp(FMath::Lerp(70.f, 64.f, a), 58.f, b) + 7.f*Hit;
}
