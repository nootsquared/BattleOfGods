// The Colosseum in many coats: the same huge round floor every time, laid in another stone, with other walls and other things standing on it.
#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "HeroArena.generated.h"

class UStaticMesh; class UStaticMeshComponent; class UMaterialInterface;

UCLASS()
class BATTLEOFGODS_API AHeroArena : public AActor
{
	GENERATED_BODY()
public:
	/** a round's arena is one number: which stone it is laid in, and how the things on it stand. The last way of standing is nothing at all */
	static constexpr int32 Looks = 12; static constexpr int32 Ways = 21; static int32 Code(int32 Look, int32 Way) { return Look + Looks*Way; }
	AHeroArena(); static AHeroArena* Get(UWorld* W, bool bMake = false); void Show(int32 Code); static const TCHAR* Name(int32 Code); /** what the small map paints it with */ static FLinearColor Tint(int32 Code);
	/** everything all of them need, asked for early so that no round starts with a hitch */ void Warm();
private:
	struct FThing { int32 Kind; FVector P; float Yaw, Room; }; TArray<FThing> Plan(int32 Code) const; void Stand(const FThing& T, int32 Look, FRandomStream& R); UStaticMeshComponent* Put(const TCHAR* Mesh, const FTransform& X, UMaterialInterface* Stone, bool bSolid = false); void Solid(const FTransform& X, const FVector& Half);
	UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Pieces; UPROPERTY() TArray<TObjectPtr<class UBoxComponent>> Boxes; UPROPERTY() TArray<TObjectPtr<UObject>> Kept; UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Floor; UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Wall; UPROPERTY() TArray<TObjectPtr<AActor>> Loose; TArray<TPair<int32, int32>> Slots; UPROPERTY() TArray<TObjectPtr<UMaterialInterface>> Old; UPROPERTY() TObjectPtr<UMaterialInterface> OldFloor; int32 Now = -1; bool bFound = false; void Find();
};
