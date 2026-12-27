#include "HeroFire.h"
#include "HeroRules.h"
#include "HeroCharacter.h"
#include "HeroMap.h"
#include "HeroFx.h"
#include "HeroCast.h"
#include "Components/AudioComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "InputCoreTypes.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Sound/SoundBase.h"
#include "ProfilingDebugging/CsvProfiler.h"
CSV_DECLARE_CATEGORY_EXTERN(Hero);

// ---- the rules, on the host
int32 AHeroState::SiteBy(const FVector& P, float Rad) const
{
	int32 b = -1; float Bd = Rad > 0.f ? Rad : 1e9f; for (int i = 0; i < 2; i++) { const FVector S = FBarrow::Statue(i); const float d = float(FVector::Dist2D(P, S)); if (d < Bd && (Rad <= 0.f || FMath::Abs(P.Z - 90. - S.Z) < 260.)) { Bd = d; b = i; } } return b;
}
int32 AHeroState::UpN(int32 Side) const { int32 n = 0; for (TActorIterator<AHeroCharacter> I(GetWorld()); I; ++I) n += !I->bAway && !I->bWait && !I->bPosed && !I->bDown && (I->Team ? 1 : 0) == Side; return n; }
int32 AHeroState::Job(const AHeroCharacter* H) const
{
	if (!H || !FBarrow::bOn || !Rules.Flame() || Stage != SFight || FireEnd || H->bDown || H->bAway || H->bWait) return 0;
	if (!Lit()) return Bearer == H && SiteBy(H->GetActorLocation(), Hearth) >= 0 ? 1 : 0;
	return !Attacks(H->Team) && SiteBy(H->GetActorLocation(), Hearth) == LitAt ? 2 : 0;
}
int32 AHeroCharacter::Working() const
{
	if (!bUse && !KeyDown(EKeys::F)) return 0; const AHeroState* S = AHeroState::Get(this); if (!S || !Able() || GetCharacterMovement()->IsFalling()) return 0; return S->Job(this);
}
/** fire feeds it, ice holds it back, from as far as a spell can fly. Never twice in the same breath */
void AHeroState::Fan(uint8 K, const FVector& P, float Rad)
{
	if (!HasAuthority() || !Lit() || FireEnd || Stage != SFight || (K != KFire && K != KFrost)) return; const float N = float(GetServerWorldTimeSeconds()); if (N - FanAt < 3.5f || BurnLeft() < 2.f || FVector::Dist(P, FBarrow::Statue(LitAt) + FVector(0, 0, 200)) > Rad + 230.f) return;
	const bool bIce = K == KFrost; FanAt = N; Fanned++; if (((Fanned & 1) != 0) != bIce) Fanned++; BurnBy = bIce ? FMath::Min(BurnBy + 2.5f, N + BurnSecs) : FMath::Max(BurnBy - 2.5f, N + 1.5f); Till = BurnBy; ForceNetUpdate(); UE_LOG(LogTemp, Display, TEXT("HERO fire: %s, %.0f s left"), bIce ? TEXT("held back") : TEXT("fed"), BurnLeft());
}
/** one of the side that attacks gets the flame */
void AHeroState::Snatch()
{
	if (!HasAuthority() || !Rules.Flame() || !FBarrow::bOn) return; TArray<AHeroCharacter*> L; for (TActorIterator<AHeroCharacter> I(GetWorld()); I; ++I) if (!I->bAway && !I->bWait && !I->bPosed && !I->bDown && Attacks(I->Team)) L.Add(*I); if (!L.Num()) return;
	Bearer = L[FMath::RandRange(0, L.Num() - 1)]; if (FMath::FRand() < .6f) { TArray<AHeroCharacter*> Pl; for (AHeroCharacter* H : L) if (H->IsPlayerControlled()) Pl.Add(H); if (Pl.Num()) Bearer = Pl[FMath::RandRange(0, Pl.Num() - 1)]; } static const bool bMe = FParse::Param(FCommandLine::Get(), TEXT("MyFlame")); if (bMe) for (AHeroCharacter* H : L) if (H->IsPlayerControlled() || H->ActorHasTag(TEXT("Demo"))) Bearer = H; FlameAt = Bearer->GetActorLocation(); ForceNetUpdate(); UE_LOG(LogTemp, Display, TEXT("HERO fire: round %d, side %d attacks, %s carries it"), Round, Atk, *Bearer->Called());
}
/** true when the round is over */
bool AHeroState::Flames(float Dt, const int32 (&Up)[2])
{
	const float N = float(GetServerWorldTimeSeconds()); const int32 A = Atk, D = 1 - Atk; LockT[0] = FMath::Max(0.f, LockT[0] - Dt);
	auto Over = [&](int32 W, const TCHAR* Why) { UE_LOG(LogTemp, Display, TEXT("HERO fire: round %d won by side %d (%s), %s, %d to %d up, after %.0f s"), Round, W, W == A ? TEXT("attack") : TEXT("defence"), Why, Up[0], Up[1], Lit() ? N - LitT : Rules.Limit() - Left()); Work = 0.f; WorkBy = nullptr; End(uint8(W)); return true; };
	// the flame: carried, or lying where it fell until one of them walks over it
	if (!Lit())
	{
		if (Bearer && (!IsValid(Bearer) || Bearer->bDown || Bearer->bAway || Bearer->bWait)) { if (IsValid(Bearer)) LetGo(Bearer); Bearer = nullptr; ForceNetUpdate(); }
		if (Bearer) FlameAt = Bearer->GetActorLocation(); else if (LockT[0] <= 0.f) { AHeroCharacter* W = nullptr; float Bd = 165.f; for (TActorIterator<AHeroCharacter> I(GetWorld()); I; ++I) if (!I->bAway && !I->bWait && !I->bDown && Attacks(I->Team)) { const FVector P = I->GetActorLocation(); const float d = float(FVector::Dist2D(P, FlameAt)); if (d < Bd && FMath::Abs(P.Z - 90. - FlameAt.Z) < 230.) { Bd = d; W = *I; } } if (W) { Bearer = W; ForceNetUpdate(); UE_LOG(LogTemp, Display, TEXT("HERO fire: %s picks it up"), *W->Called()); } }
	}
	// a pair of hands at a bowl. Letting go loses all of it, except the first half of putting it out
	{
		AHeroCharacter* W = WorkBy; const int32 Want = Lit() ? 2 : 1; if (!IsValid(W) || W->Working() != Want) { W = nullptr; for (TActorIterator<AHeroCharacter> I(GetWorld()); I && !W; ++I) if (I->Working() == Want) W = *I; if (W != WorkBy) { if (W) UE_LOG(LogTemp, Display, TEXT("HERO fire: %s starts %s"), *W->Called(), Lit() ? TEXT("putting it out") : TEXT("lighting it")); WorkBy = W; Work = Lit() && bHalf ? .5f : 0.f; ForceNetUpdate(); } } if (W) Work += Dt/(Lit() ? DouseSecs : LightSecs); else Work = Lit() && bHalf ? .5f : 0.f;
		if (W && Lit() && Work >= .5f && !bHalf) { bHalf = true; ForceNetUpdate(); }
		if (W && Work >= 1.f)
		{
			W->Took++; if (!Lit()) { LitAt = int8(SiteBy(W->GetActorLocation())); LitT = N; BurnBy = Till = N + BurnSecs; Bearer = nullptr; Work = 0.f; WorkBy = nullptr; bHalf = false; FanAt = N; UE_LOG(LogTemp, Display, TEXT("HERO fire: lit at %s by %s, %d to %d up"), LitAt ? TEXT("B") : TEXT("A"), *W->Called(), Up[0], Up[1]); ForceNetUpdate(); return false; }
			FireEnd = 2; UE_LOG(LogTemp, Display, TEXT("HERO fire: put out by %s with %.1f s left"), *W->Called(), BurnLeft()); return Over(D, TEXT("put out"));
		}
	}
	if (Lit() && N >= BurnBy)
	{
		FireEnd = 1; ForceNetUpdate(); const FVector C = FBarrow::Statue(LitAt) + FVector(0, 0, 200); for (TActorIterator<AHeroCharacter> I(GetWorld()); I; ++I) if (!I->bAway && !I->bWait && !I->bDown) { const FVector P = I->GetActorLocation(); const float d = float(FVector::Dist(P, C)); if (d > 1500.f) continue; FHeroHit H; H.Damage = 500.f; H.bHeavy = H.bNoBlock = true; H.Pal = PalFire; H.Cast = CSun; H.bCast = false; H.From = C; H.Push = (P - C).GetSafeNormal2D()*1500. + FVector(0, 0, 700); I->Resolve(H); } return Over(A, TEXT("burned down"));
	}
	const bool bTime = !Lit() && Till > 0.f && N >= Till; if (bTime) return Over(D, TEXT("never lit"));
	// once it burns, a side with nobody left to defend has lost; one with nobody left to attack has not
	const bool bOut = !Up[D] || (!Up[A] && !Lit()); if (bOut) { if ((Fell += Dt) > .8f) return Over(!Up[D] ? (Up[A] || Lit() ? A : D) : D, TEXT("nobody left")); } else Fell = 0.f; return false;
}

// ---- what everybody sees and hears of it
namespace { UStaticMesh* FMesh(const TCHAR* P) { return LoadObject<UStaticMesh>(nullptr, P, nullptr, LOAD_NoWarn | LOAD_Quiet); } float Ease_(float A, float B, float S, float Dt) { return A + (B - A)*(1.f - FMath::Exp(-S*Dt)); } }
AHeroFires::AHeroFires()
{
	PrimaryActorTick.bCanEverTick = true; PrimaryActorTick.TickGroup = TG_PostPhysics; USceneComponent* Rt = CreateDefaultSubobject<USceneComponent>(TEXT("Root")); SetRootComponent(Rt); Rt->SetMobility(EComponentMobility::Movable);
}
AHeroFires* AHeroFires::Get(UWorld* W, bool bMake) { if (!W) return nullptr; for (TActorIterator<AHeroFires> I(W); I; ++I) return *I; return bMake ? W->SpawnActor<AHeroFires>() : nullptr; }
FVector AHeroFires::Bed(int32 i) { return FBarrow::Statue(i) + FVector(0, 0, 248); }
void AHeroFires::Show(bool b)
{ FBarrow::bBowls = b;
	if (b == bShown) return; bShown = b; SetActorHiddenInGame(!b); for (UCapsuleComponent* C : Block) if (C) C->SetCollisionEnabled(b ? ECollisionEnabled::QueryAndPhysics : ECollisionEnabled::NoCollision); if (!b) { for (UAudioComponent* A : Snd) if (A) A->Stop(); if (Trail >= 0) { if (AHeroFx* Fx = AHeroFx::Get(GetWorld())) Fx->End(Trail); Trail = -1; } return; } bSet = false; if (Body.Num()) return;
	auto Part = [&](UStaticMesh* M, bool bShade) { UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this); C->SetMobility(EComponentMobility::Movable); C->SetStaticMesh(M); C->SetCollisionEnabled(ECollisionEnabled::NoCollision); C->SetCastShadow(bShade); C->SetupAttachment(RootComponent); C->SetUsingAbsoluteLocation(true); C->SetUsingAbsoluteRotation(true); C->RegisterComponent(); return C; };
	UStaticMesh* Q = FMesh(TEXT("/Game/Colosseum/Meshes/SM_Quad.SM_Quad")); UMaterialInterface* Mg = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Under/Materials/MI_UFlameGreat.MI_UFlameGreat"));
	for (int i = 0; i < 2; i++)
	{
		const FVector S = FBarrow::Statue(i); for (const TCHAR* N : { TEXT("/Game/Under/Meshes/SM_U_Brazier.SM_U_Brazier"), TEXT("/Game/Under/Meshes/SM_U_Coals.SM_U_Coals") }) { UStaticMeshComponent* C = Part(FMesh(N), true); C->SetWorldLocationAndRotation(S, FRotator(0, i ? 35.f : 90.f, 0)); C->SetRenderCustomDepth(true); C->SetCustomDepthStencilValue(2); Body.Add(C); }
		UCapsuleComponent* K = NewObject<UCapsuleComponent>(this); K->SetupAttachment(RootComponent); K->SetUsingAbsoluteLocation(true); K->InitCapsuleSize(88.f, 150.f); K->SetCollisionObjectType(ECC_WorldDynamic); K->SetCollisionResponseToAllChannels(ECR_Ignore); K->SetCollisionResponseToChannel(ECC_Pawn, ECR_Block); K->SetCanEverAffectNavigation(false); K->CanCharacterStepUpOn = ECB_No; K->RegisterComponent(); K->SetWorldLocation(S + FVector(0, 0, 150)); K->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics); Block.Add(K);
	}
	for (int c = 0; c < Cards*2 + 3; c++) { UStaticMeshComponent* C = Part(Q, false); if (Mg) C->SetMaterial(0, Mg); C->BoundsScale = 14.f; UMaterialInstanceDynamic* M = C->CreateDynamicMaterialInstance(0); if (M) M->SetScalarParameterValue(TEXT("Seed"), 3.f + c*1.7f); C->SetVisibility(false); Card.Add(C); Mid.Add(M); }
	for (int i = 0; i < 3; i++) { UPointLightComponent* L = NewObject<UPointLightComponent>(this); L->SetMobility(EComponentMobility::Movable); L->SetupAttachment(RootComponent); L->SetUsingAbsoluteLocation(true); L->SetLightColor(FLinearColor(1.f, .46f, .13f)); L->SetAttenuationRadius(i < 2 ? 3000.f : 900.f); L->SetIntensityUnits(ELightUnits::Candelas); L->SetIntensity(0.f); L->SetCastShadows(false); L->SetVisibility(false); L->RegisterComponent(); Lamp.Add(L); }
}
UAudioComponent* AHeroFires::Loop(int32 k, float Range)
{
	if (Snd.Num() <= k) Snd.SetNum(k + 1); if (!Snd[k]) if (AHeroMap* M = AHeroMap::Get(GetWorld())) if (UAudioComponent* C = M->Hold(TEXT("TotemHum"), Range)) { if (USoundBase* F = LoadObject<USoundBase>(nullptr, TEXT("/Game/Colosseum/Sound/S_Fire.S_Fire"), nullptr, LOAD_NoWarn | LOAD_Quiet)) C->SetSound(F); C->SetUsingAbsoluteLocation(true); Snd[k] = C; } return Snd[k];
}
void AHeroFires::Put(int32 c, const FVector& P, float Wd, float H)
{
	UStaticMeshComponent* C = Card.IsValidIndex(c) ? Card[c].Get() : nullptr; if (!C) return; const bool b = H > 6.f; if (C->IsVisible() != b) C->SetVisibility(b); if (!b) return; C->SetWorldLocation(P); if (Mid[c]) { Mid[c]->SetScalarParameterValue(TEXT("W"), Wd); Mid[c]->SetScalarParameterValue(TEXT("H"), H); }
}
void AHeroFires::Tick(float Dt)
{ CSV_SCOPED_TIMING_STAT(Hero, Fires);
	Super::Tick(Dt); const AHeroState* S = AHeroState::Get(this); if (!bShown || !S) return; Clock += Dt; AHeroFx* Fx = AHeroFx::Get(GetWorld()); if (!bSet || S->Stage == SReady) { bSet = true; LitWas = S->LitAt; EndWas = S->FireEnd; FanWas = S->Fanned; bHalfWas = S->bHalf; bSuck = false; Was = S->Bearer; } for (int i = 0; i < 2; i++) Bowl(i, Dt, S, Fx); Flame(Dt, S, Fx);
}
/** one of the two bowls: cold, or burning higher and faster until it is over */
void AHeroFires::Bowl(int32 i, float Dt, const AHeroState* S, AHeroFx* Fx)
{
	const FVector B = Bed(i); AHeroMap* M = AHeroMap::Get(GetWorld()); const bool bLit = S->LitAt == i, bLive = bLit && !S->FireEnd; const float Left = S->BurnLeft(), g = bLit ? 1.f - FMath::Clamp(Left/AHeroState::BurnSecs, 0.f, 1.f) : 0.f; float Want = 0.f;
	if (bLit && LitWas != i)
	{
		// it takes
		LitWas = i; Beat = .8f; TallV[i] = 9.f; if (Fx) { Fx->Say(TEXT("FlameGo"), B, 1.f, .62f); Fx->Say(TEXT("StarBurst"), B, .8f, .8f); Fx->Bloom(PalFire, B, 620, .7f, 24, 26, .3f, 1.3f); Fx->Bloom(PalLight, B, 330, .35f, 12, 12, .3f, .8f); Fx->Sparks(B, FVector::UpVector, 90, 1500, 900, PalFire, 1.9f, 1.2f); Fx->Swirl(PalFire, B, 60, 260, -60, 900, 1.1f, 12, 2.4f, 30.f); Fx->Mark(GWave, PalFire, FBarrow::Statue(i) + FVector(0, 0, 2), 1100, .7f); Fx->Dust(FBarrow::Statue(i), 200, 18, 1400, 160, PalSand, 1.3f, 60); Fx->Shake(B, .6f, 4500); Fx->Lamp(B, PalFire, 420, .6f, 3000); }
	}
	if (bLive)
	{
		// a heart in it, that beats faster and faster. By ear alone he can tell how long there is
		Want = (1.f + 1.55f*g*g + .35f*g)*(S->WorkBy ? 1.f - .62f*FMath::Clamp(S->Work, 0.f, 1.f) : 1.f); const float Gap = FMath::Lerp(.17f, 1.30f, FMath::Pow(FMath::Clamp(Left/AHeroState::BurnSecs, 0.f, 1.f), .75f)); Pulse = FMath::Max(0.f, Pulse - Dt*(3.2f + 5.f*g)); if ((Beat -= Dt) <= 0.f && Left > .9f) { Beat = Gap; Pulse = 1.f; TallV[i] += 1.5f + 1.2f*g; if (M) M->Play(TEXT("Heart"), B, .9f + .3f*g, .95f + .55f*g, 85.f); if (Fx) { Fx->Say(TEXT("BlockFire"), B, .22f + .28f*g, .62f + .4f*g); if (g > .78f) Fx->Mark(GWave, PalFire, FBarrow::Statue(i) + FVector(0, 0, 2), 420.f + 700.f*g, .5f); if (g > .55f) Fx->Shake(B, .10f + .22f*g, 2600); } }
		if (Left < 1.05f) { Want = .05f; if (!bSuck) { bSuck = true; if (Fx) { Fx->Say(TEXT("ArrowSuck"), B, 1.f, .8f); Fx->Swirl(PalFire, B, 1500, 60, -200, 60, 1.0f, 22, 1.7f, 34.f); Fx->Swirl(PalLight, B, 1100, 40, 420, 30, 1.0f, 14, -2.2f, 16.f); } } } else bSuck = false;
	}
	// how it goes out: up, or away
	if (bLit && S->FireEnd != EndWas) { EndWas = S->FireEnd; if (Fx) { if (EndWas == 1) Dawn(B, Fx); else Out(B, Fx); } } if (bLit && S->FireEnd == 1) Want = 3.4f*FMath::Exp(-FMath::Max(0.f, S->Ago(S->BurnBy) - .4f)*1.1f);
	if (bLit && S->Fanned != FanWas) { FanWas = S->Fanned; const bool bIce = FanWas & 1; if (Fx) { if (bIce) { Fx->Say(TEXT("Steam"), B, 1.f, .8f); Fx->Dust(B, 110, 16, 420, 210, PalIce, 1.6f, 420); Fx->Bloom(PalIce, B, 380, .5f, 14, 16, .3f, .9f); } else { Fx->Say(TEXT("FlameGo"), B, 1.f, .8f); Fx->Fire(B + FVector(0, 0, 160), 260, 1.f); Fx->Bloom(PalFire, B, 480, .5f, 16, 22, .3f, 1.2f); Fx->Sparks(B, FVector::UpVector, 50, 1500, 700, PalFire, 1.7f, 1.f); } } TallV[i] += bIce ? -7.f : 8.f; }
	if (bLit && S->bHalf != bHalfWas) { bHalfWas = S->bHalf; if (bHalfWas && Fx) { Fx->Say(TEXT("Steam"), B, 1.f, 1.1f); Fx->Dust(B, 130, 22, 620, 240, PalLight, 1.8f, 380); Fx->Mark(GWave, PalIce, FBarrow::Statue(i) + FVector(0, 0, 2), 620, .5f); } } if (!bLit && LitWas == i) LitWas = -1;
	// lighting it: the flame climbs down the spear into the coals
	const bool bCatch = !bLit && S->WorkBy && S->LitAt < 0 && S->SiteBy(S->WorkBy->GetActorLocation(), AHeroState::Hearth + 60.f) == i; if (bCatch) Want = .10f + .42f*S->Work*S->Work;
	TallV[i] += ((Want - Tall[i])*46.f - TallV[i]*9.f)*Dt; Tall[i] = FMath::Max(0.f, Tall[i] + TallV[i]*Dt); const float t = Tall[i];
	for (int k = 0; k < Cards; k++) { const float a = k*1.0472f + i, w = k ? .66f + .20f*FMath::Sin(Clock*(2.1f + .3f*k) + k*2.f) : 1.f, r = k ? 84.f : 0.f; Put(i*Cards + k, B + FVector(FMath::Cos(a)*r, FMath::Sin(a)*r, -34.), (k ? 210.f : 330.f)*FMath::Min(1.25f, .40f + .52f*t), 470.f*t*w); }
	if (UPointLightComponent* L = Lamp[i]) { const bool b = t > .02f; if (L->IsVisible() != b) L->SetVisibility(b); if (b) { L->SetWorldLocation(B + FVector(0, 0, 90.f + 120.f*t)); L->SetIntensity(FMath::Min(t, 2.6f)*(120.f + 110.f*Pulse + 12.f*FMath::Sin(Clock*13.f) + 9.f*FMath::Sin(Clock*21.7f))); } }
	if (UAudioComponent* C = t > .04f || Snd.IsValidIndex(i) ? Loop(i, 60.f) : nullptr) { if (t > .04f) { C->SetWorldLocation(B); if (!C->IsPlaying()) C->Play(i*2.f); C->SetVolumeMultiplier(FMath::Min(1.5f, .5f + .55f*t)); C->SetPitchMultiplier(.72f + .22f*g); } else if (C->IsPlaying()) C->Stop(); }
	if (!Fx) return; Next[i] -= Dt; if (Next[i] > 0.f) return; Next[i] = .10f;
	if (bCatch) { const FVector T = S->WorkBy->Spot(1); Fx->Sparks(T, (B - T).GetSafeNormal() + FVector(0, 0, .5), 7, 420, 260, PalFire, 1.2f, .6f); if (R.FRand() < .35f) Fx->Swirl(PalFire, B - FVector(0, 0, 20), 130, 60, -10, 160.f + 260.f*S->Work, .5f, 4, 1.3f, 12.f); if (R.FRand() < .25f) Fx->Say(TEXT("BrandTick"), B, .35f + .5f*S->Work, .7f + .4f*S->Work); }
	if (t > .3f) { Fx->Sparks(B + FVector(0, 0, 120.f*t), FVector::UpVector, 3 + int32(6*g), 520.f + 500.f*g, 260, PalFire, 1.3f, 1.5f); if (R.FRand() < .5f) Fx->Dust(B + FVector(0, 0, 330.f*t), 90, 1, 60, 170, PalAsh, 2.6f, 330); }
	if (bLive && S->WorkBy) { const FVector Hn = S->WorkBy->Spot(3), D = (B - Hn).GetSafeNormal(); Fx->Sparks(Hn + D*40., D, 9, 900, 170, PalIce, 1.2f, .4f); Fx->Dust(FMath::Lerp(Hn, B, .7), 40, 2, 160, 110, PalLight, .9f, 260); if (R.FRand() < .22f) Fx->Say(TEXT("Steam"), B, .35f + .4f*S->Work, .9f + .3f*S->Work); if (R.FRand() < .5f) Fx->Bloom(PalIce, Hn + D*70., 110, .25f, 6, 7, .2f, .6f, D, .5f); }
}
/** the flame somebody carries, on the point of his spear; or lying where he fell */
void AHeroFires::Flame(float Dt, const AHeroState* S, AHeroFx* Fx)
{
	AHeroCharacter* H = S->Bearer; const bool bOn = (S->Stage == SFight || S->Stage == SReady) && !S->Lit(), bLie = bOn && !H; Since += Dt; AHeroMap* M = AHeroMap::Get(GetWorld()); if (H != Was.Get()) { Was = H; Since = 0.f; if (Trail >= 0 && Fx) { Fx->End(Trail); Trail = -1; } if (bOn && Fx) { const FVector P = H ? H->GetActorLocation() : S->FlameAt + FVector(0, 0, 40); Fx->Bloom(PalFire, P, 330, .5f, 14, 14, .5f, 1.f); Fx->Sparks(P, FVector::UpVector, 40, 900, 600, PalFire, 1.6f, .9f); Fx->Say(TEXT("FlameGo"), P, .8f, H ? 1.05f : .85f); if (H) { FFxSwirl& s = Fx->Swirl(PalFire, H->GetActorLocation(), 170, 34, -90, 150, .7f, 7, 1.7f, 12.f); s.On = H; s.Len = .6f; H->Skin(PalFire, .9f, .3f); } } }
	TipK = Ease_(TipK, bOn ? 1.f : 0.f, 9.f, Dt); const int32 c0 = Cards*2; UPointLightComponent* L = Lamp[2]; if (L->IsVisible() != bOn) L->SetVisibility(bOn); if (!bOn) { for (int k = 0; k < 3; k++) Put(c0 + k, FVector::ZeroVector, 0.f, 0.f); if (Trail >= 0 && Fx) { Fx->End(Trail); Trail = -1; } if (Snd.IsValidIndex(2) && Snd[2] && Snd[2]->IsPlaying()) Snd[2]->Stop(); return; }
	const FVector P = H ? H->Spot(1) + FVector(0, 0, 4) : S->FlameAt + FVector(0, 0, 6), V = H ? H->GetVelocity() : FVector::ZeroVector; const float Pop_ = 1.f + .9f*FMath::Exp(-Since*4.f), w = 1.f + .12f*FMath::Sin(Clock*9.f);
	for (int k = 0; k < 3; k++) { const FVector O = H ? -V*(.010*k) + FVector(0, 0, -5.*k) : FVector(FMath::Cos(k*2.1f)*26.f*(k > 0), FMath::Sin(k*2.1f)*26.f*(k > 0), 0); Put(c0 + k, P + O, (H ? 58.f - 10.f*k : 120.f - 24.f*k)*TipK*Pop_, (H ? 96.f - 16.f*k : 235.f - 60.f*k)*TipK*Pop_*w); }
	L->SetWorldLocation(P + FVector(0, 0, H ? 24 : 110)); L->SetIntensity((H ? 11.f : 34.f)*(1.f + .16f*FMath::Sin(Clock*14.f) + .10f*FMath::Sin(Clock*23.f))*Pop_); if (UAudioComponent* C = Loop(2, 16.f)) { C->SetWorldLocation(P); if (!C->IsPlaying()) C->Play(1.f); C->SetVolumeMultiplier(H ? .45f : .9f); C->SetPitchMultiplier(H ? 1.25f : 1.f); }
	if (!Fx) return; if (H && V.Size() > 420.) { if (Trail < 0) Trail = Fx->Trail(PalFire, .30f, .42f, 5, P, V.GetSafeNormal()); else Fx->Follow(Trail, P); } else if (Trail >= 0) { Fx->End(Trail); Trail = -1; } if ((Next[2] -= Dt) <= 0.f) { Next[2] = .11f; Fx->Sparks(P + FVector(0, 0, H ? 30 : 90), FVector::UpVector - V.GetSafeNormal()*.6, 2, 260, 120, PalFire, .9f, .8f); if (bLie && R.FRand() < .12f) Fx->Swirl(PalFire, P, 120, 40, 0, 260, .8f, 4, 1.2f, 9.f); }
}
/** it has burned down: a sun comes up in the middle of the place */
void AHeroFires::Dawn(const FVector& P, AHeroFx* Fx)
{
	const FVector G = FBarrow::Statue(FMath::Max<int32>(0, AHeroState::Get(this)->LitAt)) + FVector(0, 0, 3); Fx->Say(TEXT("CometHit"), P, 1.f, .7f); Fx->Say(TEXT("StarBurst"), P, 1.f, .6f); Fx->Say(TEXT("ThunderGo"), P, 1.f, .7f, nullptr, .12f); if (AHeroMap* M = AHeroMap::Get(GetWorld())) M->Play(TEXT("PillarFall"), P, 1.f, .9f, 200.f); if (AHeroMagic* Mg = AHeroMagic::Get(GetWorld())) { Mg->Nova(nullptr, 9, P, nullptr, 2.4f); TWeakObjectPtr<AHeroFx> F(Fx); for (int i = 0; i < 4; i++) Mg->After(.10f + i*.12f, [F, P, G, i] { if (AHeroFx* X = F.Get()) { X->Mark(GWave, i%2 ? PalLight : PalFire, G, 1500.f + 450.f*i, .8f); X->Bloom(i%2 ? PalLight : PalFire, P + FVector(0, 0, 160.f*i), 900.f + 260.f*i, .7f, 26, 44, .4f, 1.4f); X->Fire(P + FVector(0, 0, 220.f + 260.f*i), 420.f - 40.f*i, 1.3f); X->Lamp(P + FVector(0, 0, 200.f + 200.f*i), PalFire, 600, .5f, 3400); X->Shake(P, .9f, 9000); } }); }
	Fx->Shell(Ball, PalLight, P, FVector(.4f), FVector(9.f), .26f); Fx->Shell(Ball, PalFire, P, FVector(.5f), FVector(10.f), .45f); Fx->Sparks(P, FVector::UpVector, 160, 3200, 2200, PalFire, 2.4f, 1.6f); Fx->Dust(G, 200, 30, 3000, 260, PalSand, 1.9f, 160); Fx->Mark(GCrack, PalFire, G, 1200, 9.f, .08f); Fx->Mark(GScorch, PalFire, G, 900, 10.f, .06f); Fx->Mark(GSun, PalFire, G, 1300, 1.8f);
	for (TActorIterator<AHeroCharacter> I(GetWorld()); I; ++I) if (I->Here()) { const float d = float(FVector::Dist(I->GetActorLocation(), P)); if (d < 4500.f) { I->InkFlash(.066f); I->Shock(P, FMath::Clamp(1.6f - d/3200.f, .2f, 1.4f)); I->Heat = FMath::Max(I->Heat, .8f*FMath::Clamp(1.3f - d/3000.f, 0.f, 1.f)); } }
}
/** put out: all of its heat at once, as steam */
void AHeroFires::Out(const FVector& P, AHeroFx* Fx)
{
	Fx->Say(TEXT("Steam"), P, 1.f, .75f); Fx->Say(TEXT("IceBreak"), P, 1.f, .7f); Fx->Say(TEXT("WaveSlam"), P, .7f, .9f); Fx->Dust(P, 170, 44, 900, 330, PalLight, 2.6f, 520); Fx->Dust(FBarrow::Statue(AHeroState::Get(this)->LitAt), 220, 22, 1500, 220, PalIce, 1.8f, 60); Fx->Bloom(PalIce, P, 780, .7f, 24, 26, .4f, 1.2f); Fx->Shell(Ball, PalIce, P, FVector(.4f), FVector(6.f), .4f); Fx->Sparks(P, FVector::UpVector, 80, 1700, 1000, PalIce, 1.8f, 1.1f); Fx->Mark(GFrost, PalIce, FBarrow::Statue(AHeroState::Get(this)->LitAt) + FVector(0, 0, 3), 620, 6.f, .3f); Fx->Mark(GWave, PalIce, FBarrow::Statue(AHeroState::Get(this)->LitAt) + FVector(0, 0, 3), 1400, .8f); Fx->Shake(P, .6f, 4000); Fx->Lamp(P, PalIce, 360, .5f, 2600);
}
