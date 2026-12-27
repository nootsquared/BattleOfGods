// The two totems people steal from each other, and the golden wall that comes in when neither side has more of them. The rules live in AHeroState; this draws and sounds them on every machine.
#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "HeroTotem.generated.h"

class UStaticMeshComponent; class UMaterialInstanceDynamic; class UPointLightComponent; class UAudioComponent; class AHeroCharacter; class AHeroState; class AHeroFx;

UCLASS()
class BATTLEOFGODS_API AHeroTotems : public AActor
{
	GENERATED_BODY()
public:
	AHeroTotems(); virtual void Tick(float Dt) override; static AHeroTotems* Get(UWorld* W, bool bMake = false);
	/** where totem i hangs right now, as drawn */
	FVector At(int32 i) const { return T[FMath::Clamp(i, 0, 1)].P; } void Show(bool b);
private:
	struct FOne { FVector P = FVector::ZeroVector, V = FVector::ZeroVector, Lean = FVector::ZeroVector; float S = 1.f, SV = 0.f, Yaw = 0.f, Hot = 0.f, Spin = 0.f, Next = 0.f, Since = 9.f; int32 Trail = -1; TWeakObjectPtr<AHeroCharacter> Was; bool bSet = false, bWasHome = true; };
	FOne T[2]; void Draw(int32 i, float Dt, const AHeroState* S, AHeroFx* Fx); void Zone(float Dt, const AHeroState* S, AHeroFx* Fx); UAudioComponent* Loop(int32 k, const TCHAR* Name, float Range);
	UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Body; UPROPERTY() TArray<TObjectPtr<UMaterialInstanceDynamic>> Mid; UPROPERTY() TArray<TObjectPtr<UPointLightComponent>> Lamp; UPROPERTY() TArray<TObjectPtr<UAudioComponent>> Snd; UPROPERTY() TObjectPtr<UStaticMeshComponent> Wall; UPROPERTY() TObjectPtr<UStaticMeshComponent> Crown; UPROPERTY() TObjectPtr<class UMaterialParameterCollection> Live;
	float Clock = 0.f, KickT = 0.f, OverWas = 0.f, RoundWas = 0.f, Amt = 1.f; bool bShown = false, bStopped = false, bPoured = false; FRandomStream R{ 77 };
};
