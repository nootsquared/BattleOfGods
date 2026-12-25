#include "HeroLobby.h"
#include "HeroFx.h"
#include "Kismet/GameplayStatics.h"
#include "Sound/SoundBase.h"
#include "Components/PointLightComponent.h"
#include "Components/SpotLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInstanceDynamic.h"

namespace { const FVector Spot(-2500.f, 0.f, 0.f); constexpr float MoveSecs = 1.45f; const FVector2D Side[AHeroLobby::Spots] = { { -40, -138 }, { -40, 138 }, { -105, -262 }, { -105, 262 }, { -330, -89 }, { -330, 89 }, { -345, -254 }, { -345, 254 }, { -360, -420 } };
	float Soft(float b) { return b*b*b*(b*(b*6.f - 15.f) + 10.f); } }

AHeroLobby::AHeroLobby()
{
	PrimaryActorTick.bCanEverTick = true; RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root")); auto Mesh = [&](const TCHAR* N, const TCHAR* Path) { UStaticMeshComponent* C = CreateDefaultSubobject<UStaticMeshComponent>(N); C->SetupAttachment(RootComponent); C->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, Path)); C->SetCastShadow(false); C->SetCollisionEnabled(ECollisionEnabled::NoCollision); C->SetVisibility(false); return C; };
	const TCHAR* Pl = TEXT("/Engine/BasicShapes/Plane.Plane"); Shade = Mesh(TEXT("Shade"), Pl); Title = Mesh(TEXT("Title"), Pl); Title->SetTranslucentSortPriority(5);
	for (int i = 0; i < Spots; i++)
	{
		auto Prop = [&](const TCHAR* N, const TCHAR* Path, bool bInk) { UStaticMeshComponent* C = Mesh(*FString::Printf(TEXT("%s%d"), N, i), Path); C->SetCastShadow(true); C->bCastShadowAsTwoSided = true; if (bInk) { C->SetRenderCustomDepth(true); C->SetCustomDepthStencilValue(2); } return C; };
		Shield.Add(Prop(TEXT("Shield"), TEXT("/Game/Colosseum/Meshes/SM_Shield.SM_Shield"), true)); Spear.Add(Prop(TEXT("Spear"), TEXT("/Game/Colosseum/Meshes/SM_Spear.SM_Spear"), true)); Heap.Add(Prop(TEXT("Heap"), TEXT("/Game/Colosseum/Meshes/SM_Heap.SM_Heap"), false));
		UPointLightComponent* L = CreateDefaultSubobject<UPointLightComponent>(*FString::Printf(TEXT("Lamp%d"), i)); L->SetupAttachment(RootComponent); L->SetCastShadows(false); L->SetLightColor(FLinearColor(1.f, .55f, .18f)); L->SetAttenuationRadius(210.f); L->SetIntensityUnits(ELightUnits::Candelas); L->SetIntensity(0.f); Lamps.Add(L);
	}
	Key = CreateDefaultSubobject<USpotLightComponent>(TEXT("Key")); Key->SetupAttachment(RootComponent); Key->SetIntensityUnits(ELightUnits::Candelas); Key->SetIntensity(0.f); Key->SetLightColor(FLinearColor(1.f, .74f, .46f)); Key->SetAttenuationRadius(1400.f); Key->SetOuterConeAngle(24.f); Key->SetInnerConeAngle(10.f); Key->SetCastShadows(false);
}
FVector AHeroLobby::Feet() const { return Spot + FVector(0, 0, G); }
FVector AHeroLobby::Friend(int32 i, float Up) const { return Spot + FVector(Side[i].X, Side[i].Y, G + Up); }
void AHeroLobby::View(float Aspect, const FVector2D& Drift, FVector& At, FRotator& Rot, float& Fov) const
{
	// the title looks up at him from the sand; pressing play pulls back and swings level, never cutting. Only the mouse moves it after that
	const float s = FMath::Exp(-Age*1.6f)*(Mode == 1 ? 1.f : 0.f), u = Turned(); const FVector A0 = Spot + FVector(270.f + s*45.f, 23.f + Drift.X*7.f, G + 40.f + Drift.Y*4.f), Am = Spot + FVector(455.f, Drift.X*13.f, G + 74.f + Drift.Y*6.f), Aa = Spot + FVector(700.f, 148.f + Drift.X*13.f, G + 118.f + Drift.Y*6.f), Aw = Spot + FVector(735.f, Drift.X*16.f, G + 196.f + Drift.Y*7.f); const FRotator R0(12.4f - Drift.Y*.35f, 180.f + Drift.X*.75f, 0.f), Rm = (Spot + FVector(0, 0, G + 104.f) - Am).Rotation(), Ra(-1.2f - Drift.Y*.4f, 180.f + Drift.X*.6f, 0.f), Rw = (Spot + FVector(-120.f, 0, G + 138.f) - Aw).Rotation(); const float sa = Soft(Aside), sw = Soft(Wide); const FVector A1 = Am + (Aa - Am)*sa + (Aw - Am)*sw; const FRotator R1(Rm.Pitch + (Ra.Pitch - Rm.Pitch)*sa + (Rw.Pitch - Rm.Pitch)*sw, 180.f + FMath::Lerp(FRotator::NormalizeAxis(Rm.Yaw - 180.f), Drift.X*.6f, sa), 0.f);
	const float a = FMath::Sin(u*PI); At = FMath::Lerp(A0, A1, u) + FVector(26.f*a, -34.f*a, 0); Rot = FQuat::Slerp(R0.Quaternion(), R1.Quaternion(), u).Rotator(); Rot.Roll = 0.f; Fov = FMath::Lerp(71.8f, 64.f, u);
	Fov = FMath::RadiansToDegrees(2.f*FMath::Atan(FMath::Tan(FMath::DegreesToRadians(Fov*.5f))*Aspect*9.f/16.f));
}
void AHeroLobby::Show(int32 NewMode, float Ground, bool bCut)
{
	const int32 Old = Mode; Mode = NewMode; G = Ground; if (bCut || !Old || !NewMode) { Blend = NewMode > 1 ? 1.f : 0.f; Aside = NewMode == 2 || NewMode == 3 ? 1.f : 0.f; Wide = NewMode == 4 ? 1.f : 0.f; Age = 0.f; } else if (NewMode == 1) Age = 9.f; Flash = 0.f; const bool bOn = Mode != 0; auto Mid = [&](UStaticMeshComponent* C, const TCHAR* P) { return C->CreateDynamicMaterialInstance(0, LoadObject<UMaterialInterface>(nullptr, P)); };
	if (!TitleM) { TitleM = Mid(Title, TEXT("/Game/Colosseum/Materials/M_Title.M_Title")); ShadeM = Mid(Shade, TEXT("/Game/Colosseum/Materials/M_Shade.M_Shade")); for (int i = 0; i < Spots; i++) { Skin.Add(Shield[i]->CreateDynamicMaterialInstance(0)); const int32 Lt = Spear[i]->GetMaterialIndex(TEXT("Lit")); Blade.Add(Lt >= 0 ? Spear[i]->CreateDynamicMaterialInstance(Lt) : nullptr); } }
	Title->SetVisibility(bOn); Shade->SetVisibility(bOn); for (int i = 0; i < Spots; i++) { Lamps[i]->SetWorldLocation(Friend(i, 96.f) + FVector(74, 0, 0)); Lamps[i]->SetVisibility(bOn); Lamps[i]->SetIntensity(0.f); if (!Old || !bOn) { Lit[i] = LitS[i] = Full[i] = FullS[i] = Drop[i] = Hop[i] = HopV[i] = Down_[i] = 0.f; bDown[i] = false; for (UStaticMeshComponent* C : { Shield[i].Get(), Spear[i].Get(), Heap[i].Get() }) C->SetVisibility(false); } }
	Key->SetVisibility(bOn); Key->SetWorldLocationAndRotation(Spot + FVector(520, -330, G + 420), (FVector(0, 0, 130) - FVector(520, -330, 420)).Rotation()); if (bOn) Plates();
}
// the letters and the dark behind him face the resting camera squarely, so nothing is ever bent. The letters stay where they hang and lift out of the picture
void AHeroLobby::Plates()
{
	const float u = Turned(); auto Put = [&](UStaticMeshComponent* C, float b, float D, float Px, float Py, float Wd, float Hd) { const float Ka = Age, Kb = Blend; Age = 99.f; Blend = b; FVector At; FRotator R; float F; View(16.f/9.f, FVector2D::ZeroVector, At, R, F); Age = Ka; Blend = Kb; const FRotationMatrix Mx(R); const FVector X = Mx.GetUnitAxis(EAxis::X), Y = Mx.GetUnitAxis(EAxis::Y), Z = Mx.GetUnitAxis(EAxis::Z); const float q = 2.f*D*FMath::Tan(FMath::DegreesToRadians(F*.5f))/1920.f; C->SetWorldLocationAndRotation(At + X*D + Y*((Px - 960.f)*q) + Z*((540.f - Py)*q), FRotationMatrix::MakeFromXZ(Y, -X).Rotator()); C->SetWorldScale3D(FVector(Wd*q/100.f, Hd*q/100.f, 1.f)); };
	const float Up = FMath::Square(FMath::Clamp(Blend/.62f, 0.f, 1.f)); Put(Title, 0.f, 700.f, 960.f, 200.f - 620.f*Up, 1920.f, 400.f); Put(Shade, Blend, FMath::Lerp(760.f, FMath::Lerp(1000.f, 1480.f, Soft(FMath::Max(Wide, .5f*Aside))), u), 960.f, 540.f, 5200.f, 1120.f); ShadeM->SetScalarParameterValue(TEXT("Amt"), FMath::Lerp(1.f, .92f, u));
	TitleM->SetScalarParameterValue(TEXT("Amt"), (Mode == 1 ? FMath::SmoothStep(.15f, 1.0f, Age) : 1.f)*FMath::Square(1.f - Cover)*(1.f - FMath::SmoothStep(.55f, 1.f, Up)));        // steps aside while a menu is open over it, so the letters are never smeared
}
void AHeroLobby::Tick(float Dt)
{
	Super::Tick(Dt); if (!Mode) return; Age += Dt; Flash = FMath::Max(0.f, Flash - Dt*.9f); auto Move = [&](float& b, bool bOn, float Secs) { const float To = bOn ? 1.f : 0.f; b = FMath::Clamp(b + FMath::Sign(To - b)*Dt/Secs, FMath::Min(b, To), FMath::Max(b, To)); }; Move(Blend, Mode > 1, MoveSecs); if (Mode > 1 || Blend <= 0.f) { Move(Aside, Mode == 2 || Mode == 3, Blend > .05f ? 1.1f : .01f); Move(Wide, Mode == 4, Blend > .05f ? 1.1f : .01f); } Plates(); Key->SetIntensity(30.f*Turned());
	Gear(Dt);
}
// an open spot is a hero's shield and spear, driven into the sand and waiting for whoever comes. They fall in one after the other as the camera settles, and are taken up when a friend arrives
void AHeroLobby::Gear(float Dt)
{
	static const float Turn[Spots] = { 13.f, -10.f, 22.f, -19.f, 6.f, -8.f, 15.f, -17.f, 24.f }, Tilt[Spots] = { -7.f, 8.f, 5.f, -9.f, 7.f, -5.f, -8.f, 6.f, 9.f }; AHeroFx* Fx = AHeroFx::Get(GetWorld());
	for (int i = 0; i < Spots; i++)
	{
		const float k = 1.f - FMath::Exp(-11.f*Dt); LitS[i] += (Lit[i] - LitS[i])*k; FullS[i] += (Full[i] - FullS[i])*k; const bool bWant = (Mode == 2 || Mode == 4) && i < Seats && Blend > .66f + .035f*i && (Mode == 4 ? Wide : Aside) > .45f + .05f*i && Full[i] < .5f; Drop[i] = FMath::Clamp(Drop[i] + Dt/(bWant ? .24f : -.16f), 0.f, 1.f); const float d = Drop[i]; const FVector P = Friend(i, 0.f);
		if (bWant && d >= 1.f && !bDown[i]) { bDown[i] = true; HopV[i] = 95.f; if (Fx) { Fx->Dust(P + FVector(6, 0, 4), 34, 12, 210, 46, PalSand, .9f, 40); } if (USoundBase* S = LoadObject<USoundBase>(nullptr, *FString::Printf(TEXT("/Game/Casts/S_RockLand_%d.S_RockLand_%d"), i%3 + 1, i%3 + 1))) UGameplayStatics::PlaySound2D(this, S, .16f, 1.25f + .07f*i); }
		if (!bWant && bDown[i]) { bDown[i] = false; if (Full[i] > .5f && Fx) { Fx->Dust(P + FVector(0, 0, 6), 46, 16, 260, 60, PalSand, 1.f, 70); Fx->Bloom(PalGold, P + FVector(0, 0, 70), 120, .45f, 12, 7, .5f, 1.f); } }
		Down_[i] += ((bDown[i] ? 1.f : 0.f) - Down_[i])*k;
		// the shaft quivers after it lands, and stirs when it is pointed at
		const int32 N = FMath::Clamp(FMath::CeilToInt(Dt/.004f), 1, 24); for (int32 q = 0; q < N; q++) { HopV[i] += (-Hop[i]*900.f - HopV[i]*9.f)*Dt/N; Hop[i] += HopV[i]*Dt/N; } const bool bSee = d > .001f; for (UStaticMeshComponent* C : { Shield[i].Get(), Spear[i].Get() }) C->SetVisibility(bSee); Heap[i]->SetVisibility(d > .97f);
		const float Up = bWant || !Full[i] ? 460.f*(1.f - d*d) : -130.f*(1.f - d), Ls = LitS[i], s = i & 1 ? 1.f : -1.f; const FQuat Face(FRotator(0, Turn[i], 0)); auto At = [&](const FVector& L) { return P + Face.RotateVector(L) + FVector(0, 0, Up); };
		Shield[i]->SetWorldLocationAndRotation(At(FVector(8, 0, -9.f + 5.f*Ls)), Face*FQuat(FVector::YAxisVector, FMath::DegreesToRadians(-9.f + 4.f*Ls + Hop[i]*.35f))*FQuat(FVector::XAxisVector, FMath::DegreesToRadians(Tilt[i]*(1.f - .6f*Ls)))*FQuat(FRotator(0, -90, 0)));
		const FQuat Sq = Face*FQuat(FVector::XAxisVector, FMath::DegreesToRadians(-s*(23.f - 6.f*Ls) + Hop[i]))*FQuat(FVector::YAxisVector, FMath::DegreesToRadians(-6.f)); Spear[i]->SetWorldLocationAndRotation(At(FVector(-9, -s*6.f, -10.f)) + Sq.RotateVector(FVector(0, 0, 52.f*1.12f + 4.f*Ls)), Sq*FQuat(FRotator(0, 90, 0))); Spear[i]->SetWorldScale3D(FVector(1.12f));
		// asleep until pointed at: dull metal, no light in it, so the hero in the middle stays the brightest thing
		const float Wk = FMath::Clamp(Ls + 1.2f*Flash, 0.f, 1.f); Skin[i]->SetVectorParameterValue(TEXT("Tint"), FMath::Lerp(FLinearColor(.40f, .37f, .41f), FLinearColor::White, Wk)); Skin[i]->SetScalarParameterValue(TEXT("Glow"), FMath::Lerp(.55f, 17.f, Wk)); if (Blade[i]) Blade[i]->SetScalarParameterValue(TEXT("Glow"), FMath::Lerp(.8f, 14.f, Wk));
		Heap[i]->SetWorldLocationAndRotation(P + FVector(11, 0, -.5f), FRotator(0, 86.f + i*180.f, 0)); Heap[i]->SetWorldScale3D(FVector(78.f, 104.f, 190.f)); Lamps[i]->SetIntensity((.8f*d*(1.f - FullS[i]) + 5.f*Ls*d + 9.f*Flash*d + 1.5f*FullS[i]));
	}
}
