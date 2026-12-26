// The other gods of the arena: practice dummies, and opponents who read what is coming at them, answer it, and press when you are open.
#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Controller.h"
#include "HeroCharacter.h"
#include "HeroFoe.generated.h"

UCLASS() class BATTLEOFGODS_API AHeroBrain : public AController { GENERATED_BODY() };

UCLASS()
class BATTLEOFGODS_API AHeroFoe : public AHeroCharacter
{
	GENERATED_BODY()
public:
	AHeroFoe(); virtual void BeginPlay() override; virtual void Tick(float Dt) override;
	/** stands still and takes it */
	bool bStatue = false; bool bAlwaysGuard = false, bPaces = false, bHurtFriend = false;
	/** 0 easy to 3 brutal, set for each side in the match options */
	int32 Skill = 1; static const TCHAR* Name(int32 Side, int32 i); /** a bot for this side, playing by the options of the match */ static AHeroFoe* Enlist(AHeroCharacter* P, int32 Side, int32 i, const FVector& At); static void Dismiss(UWorld* W);
	static void Fill(AHeroCharacter* Player, bool bDemo); static void Deal(AHeroCharacter* Player); FString Doing() const; /** a new round: a new set of spells, all of them ready */ void Fresh() { if (!bStatue) Learn(); }
	static AHeroFoe* Put(AHeroCharacter* P, const FVector& At, float Yaw, int32 Side, const TCHAR* Name);
private:
	int32 Kit[4] = { -1, -1, -1, -1 }; float Cool[4] = {}; void Learn(); int32 Has(int32 C) const { for (int i = 0; i < 4; i++) if (Kit[i] == C && Cool[i] <= 0) return i; return -1; } bool Use(int32 C, float Miss = 0.f);
	// finding his way through Barrow: the corners still ahead of him, where to, and which way he likes best this round
	TArray<FVector> Corner; TArray<uint8> Leap; int32 At_ = 0; FVector Goal = FVector::ZeroVector, WasAt = FVector::ZeroVector, Post = FVector::ZeroVector; float PathAsk = -9.f, LostPath = -9.f, PathT = 0.f, StuckT = 0.f, PostT = 0.f; int32 RoundSeen = -1, Site = 0; uint32 Taste = 0; FVector Head = FVector::ZeroVector; int32 Block = -1; bool bGoing = false; void Steer(const FVector& Way); bool Walk(const FVector& To, float Near); FVector Plan(bool bSee, bool& bStay);
	void Think(float Dt); void Answer(float Dt); AHeroCharacter* Nearest(); FVector Lead(float Speed) const;
	UPROPERTY() TObjectPtr<AHeroCharacter> Foe;
	float T = 0.f, SideAt = 0.f, PickAt = 0.f, NextSpell = 2.5f, NextBolt = 1.f, GuardTill = -1.f, GuardFrom = 9e9f, DodgeAt = -1.f, HopAt = 5.f, SwayAt = 0.f, LostAt = -9.f, FullFor = 0.f, Fair = 1200.f; int32 SideKey = 0, Burst_ = 0, SawAct = -1, SawBy = 0, Answers = 0; bool bSawShots = false, bWasDown = true, bDoom = false, bBlind = false; float DoomSee = 0.f, DoomT = 0.f, ClickAt = 0.f, UltAt = 0.f; FVector DoomWay = FVector::ZeroVector; FVector Sway = FVector::ZeroVector, SwayTo = FVector::ZeroVector, Last = FVector::ZeroVector; FRandomStream R{ 3 };
};
