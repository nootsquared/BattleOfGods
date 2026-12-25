// The title screen and the lobby are one place: the title hangs behind the hero, then lifts away, the camera swings level with him, and a shield and spear drop into the sand for every friend who could still come.
#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "HeroLobby.generated.h"

class UStaticMeshComponent; class UPointLightComponent; class UMaterialInstanceDynamic; class USpotLightComponent;

UCLASS()
class BATTLEOFGODS_API AHeroLobby : public AActor
{
	GENERATED_BODY()
public:
	AHeroLobby();
	enum { Spots = 9 };
	/** 0 away, 1 title, 2 solo, 3 the ways to play online, 4 the lobby for ten. Ground is the height of the sand. Going between 1 and 2 is one unbroken move unless bCut */
	void Show(int32 NewMode, float Ground, bool bCut);
	/** where the hero's feet go */
	FVector Feet() const;
	/** camera for this screen; Drift -1..1 is the mouse, for a little depth */
	void View(float Aspect, const FVector2D& Drift, FVector& At, FRotator& Rot, float& Fov) const;
	FVector Friend(int32 i, float Up) const;
	/** 0 title, 1 lobby, eased */
	float Turned() const { const float b = Blend; return b*b*b*(b*(b*6.f - 15.f) + 10.f); }
	/** 0 until the gear of an open spot stands in the sand */
	float Down(int32 i) const { return Down_[i]; }
	/** 0 resting, 1 pointed at; Full: somebody stands there */
	float Lit[Spots] = {}, Full[Spots] = {}, Flash = 0.f, Age = 0.f, Cover = 0.f; int32 Mode = 0; /** how many spots show their gear */ int32 Seats = 0;
	virtual void Tick(float Dt) override;
private:
	void Plates(); void Gear(float Dt);
	UPROPERTY() TObjectPtr<UStaticMeshComponent> Title; UPROPERTY() TObjectPtr<UStaticMeshComponent> Shade; UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Shield; UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Spear; UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Heap; UPROPERTY() TArray<TObjectPtr<UPointLightComponent>> Lamps; UPROPERTY() TArray<TObjectPtr<UMaterialInstanceDynamic>> Skin; UPROPERTY() TArray<TObjectPtr<UMaterialInstanceDynamic>> Blade; UPROPERTY() TObjectPtr<UMaterialInstanceDynamic> TitleM; UPROPERTY() TObjectPtr<UMaterialInstanceDynamic> ShadeM; UPROPERTY() TObjectPtr<USpotLightComponent> Key; float G = 0.f, Blend = 0.f, Aside = 0.f, Wide = 0.f, LitS[Spots] = {}, FullS[Spots] = {}, Drop[Spots] = {}, Hop[Spots] = {}, HopV[Spots] = {}, Down_[Spots] = {}; bool bDown[Spots] = {};
};
