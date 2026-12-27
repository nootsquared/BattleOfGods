// The great fire: one side carries a flame to one of two bronze bowls and lights it, the other has to put it out before it has burned down. The rules live in AHeroState; this draws and sounds them on every machine.
#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "HeroFire.generated.h"

class UStaticMeshComponent; class UMaterialInstanceDynamic; class UPointLightComponent; class UAudioComponent; class AHeroCharacter; class AHeroState; class AHeroFx;

UCLASS()
class BATTLEOFGODS_API AHeroFires : public AActor
{
	GENERATED_BODY()
public:
	AHeroFires(); virtual void Tick(float Dt) override; static AHeroFires* Get(UWorld* W, bool bMake = false); void Show(bool b);
	/** the middle of the coals of bowl i */
	static FVector Bed(int32 i);
private:
	static constexpr int32 Cards = 7; void Bowl(int32 i, float Dt, const AHeroState* S, AHeroFx* Fx); void Flame(float Dt, const AHeroState* S, AHeroFx* Fx); void Dawn(const FVector& P, AHeroFx* Fx); void Out(const FVector& P, AHeroFx* Fx); void Put(int32 c, const FVector& P, float W, float H); UAudioComponent* Loop(int32 k, float Range);
	UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Body; UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Card; UPROPERTY() TArray<TObjectPtr<UMaterialInstanceDynamic>> Mid; UPROPERTY() TArray<TObjectPtr<UPointLightComponent>> Lamp; UPROPERTY() TArray<TObjectPtr<UAudioComponent>> Snd; UPROPERTY() TArray<TObjectPtr<class UCapsuleComponent>> Block;
	float Clock = 0.f, Tall[2] = {}, TallV[2] = {}, Beat = 0.f, Pulse = 0.f, Next[3] = {}, TipK = 0.f, Since = 9.f; int32 Trail = -1; int32 LitWas = -1; uint8 EndWas = 0, FanWas = 0; bool bShown = false, bHalfWas = false, bSuck = false, bSet = false; TWeakObjectPtr<AHeroCharacter> Was; FRandomStream R{ 41 };
};
