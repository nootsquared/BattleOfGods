// The red cape: a real sheet of cloth. Air, speed, gravity and his own body move it; nothing is keyed.
#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "HeroCape.generated.h"

class UProceduralMeshComponent; class USkeletalMeshComponent; class UMaterialInstanceDynamic;

UCLASS()
class BATTLEOFGODS_API AHeroCape : public AActor
{
	GENERATED_BODY()
public:
	AHeroCape();
	void Wear(USkeletalMeshComponent* Body);
	/** thrown out behind him, as he comes out of a dash */
	void Stream(const FVector& Dir); void Dye(const FLinearColor& C); void Side(bool bFoe); FLinearColor Own = FLinearColor::White; bool bOwn = false;
	virtual void Tick(float Dt) override;
	/** for the tests: how far the hem hangs from rest, the longest stretched thread, how deep it sinks into him */
	FString Report() const;
private:
	struct FLink { int32 A, B; float L, K; };
	struct FBar { FVector A, B; float R; };
	void Setup(); void Pose(); void Reset(); void Step(float H, float T01); void Clear(TArray<FVector>& X) const; void Draw(float Dt);
	UPROPERTY() TObjectPtr<UProceduralMeshComponent> Cloth; UPROPERTY() TObjectPtr<USkeletalMeshComponent> Man; UPROPERTY() TObjectPtr<UMaterialInstanceDynamic> Mat;
	TArray<FVector> P, V, Pin0, Pin1, PinRef; TArray<FLink> Links; TArray<float> Tether; TArray<FBar> Bars; TArray<FTransform> Ref; TArray<FVector2D> Back;        // Back: height, how far behind him the armour reaches
	FTransform ChestQ, HipQ, Comp; FVector Behind = FVector::ForwardVector, Body0 = FVector::ZeroVector, BodyV = FVector::ZeroVector, Sent = FVector::ZeroVector; float Clock = 0.f, Heat = 0.f, Ground = 0.f, Worst = 0.f; bool bSet = false, bReady = false, bStream = false, bMade = false; TArray<int32> Tris; int32 iChest = 0, iHip = 0, iClav[2] = {};
	FTransform Now(int32 B) const; int32 Find(const TCHAR* N) const;
};
