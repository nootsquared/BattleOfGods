// The golden dash: his body burns to gold, streaks to a new spot as a twist of light, and is put back together there.
#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "HeroDash.generated.h"

class UProceduralMeshComponent; class UStaticMeshComponent; class UPointLightComponent; class UMaterialInstanceDynamic;

UCLASS()
class BATTLEOFGODS_API AHeroDash : public AActor
{
	GENERATED_BODY()
public:
	AHeroDash();
	virtual void BeginPlay() override;
	/** Feet is the ground under him, Mid the middle of his body */
	void Launch(const FVector& Mid, const FVector& Dir, float Ground);
	void Warm(const FVector& At);
	void Follow(const FVector& Mid);
	void Arrive(const FVector& Mid, float Ground);
	/** once a frame, after the camera has moved */
	void Draw(float Dt, const FVector& Eye);
	bool Busy() const { return Path.Num() > 0 || Sparks.Num() > 0 || RingT[0] < 9.f || RingT[1] < 9.f; }
private:
	struct FPoint { FVector P, F; float T, S; };
	struct FSpark { FVector P, V; float Age, Life, Size, Seed; };
	struct FQuad { TArray<FVector> V, N; TArray<int32> I; TArray<FVector2D> A; TArray<FLinearColor> C; void Clear(); void Strip(const TArray<FVector>& P, const TArray<float>& W, const TArray<FLinearColor>& Col, const TArray<float>& U, const FVector& Eye, const TArray<FVector>* Lie = nullptr); };
	void Add(const FVector& P); void Burst(const FVector& At, const FVector& Way, int32 N, float Speed, float Wide);
	UPROPERTY() TObjectPtr<UProceduralMeshComponent> Trail; UPROPERTY() TObjectPtr<UStaticMeshComponent> Ring[2]; UPROPERTY() TObjectPtr<UPointLightComponent> Lamp; UPROPERTY() TObjectPtr<UMaterialInstanceDynamic> RingM[2]; UPROPERTY() TObjectPtr<UMaterialInterface> TrailMat;
	TArray<FPoint> Path; TArray<FSpark> Sparks; FQuad Q; float Clock = 0.f, Spin = 0.f, RingT[2] = { 9.f, 9.f }, Heat = 0.f, Len = 0.f, EndT = 0.f, Seed = 0.f; FVector Head = FVector::ZeroVector, Fwd = FVector::ForwardVector; bool bGo = false, bShown = false; FRandomStream R{ 11 };
};
