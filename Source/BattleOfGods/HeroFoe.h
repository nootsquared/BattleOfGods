// The other gods of the arena: practice dummies, and opponents who read what is coming at them, answer it, and press when you are open.
#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Controller.h"
#include "HeroCharacter.h"
#include "HeroRules.h"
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
	int32 Kit[5] = { -1, -1, -1, -1, -1 }; float Cool[5] = {}; void Learn(); int32 Has(int32 C) const { for (int i = 0; i < Ru().Slots(); i++) if (Kit[i] == C && Cool[i] <= 0) return i; return -1; } bool Use(int32 C, float Miss = 0.f);
	// finding his way through Barrow: the corners still ahead of him, where to, and which way he likes best this round
	TArray<FVector> Corner; TArray<uint8> Leap; int32 At_ = 0; FVector Goal = FVector::ZeroVector, WasAt = FVector::ZeroVector, Post = FVector::ZeroVector; float PathAsk = -9.f, LostPath = -9.f, PathT = 0.f, StuckT = 0.f, PostT = 0.f; int32 RoundSeen = -1, Site = 0; uint32 Taste = 0; FVector Head = FVector::ZeroVector; int32 Block = -1; bool bGoing = false; void Steer(const FVector& Way); bool Walk(const FVector& To, float Near); FVector Plan(bool bSee, bool& bStay);
	// the new way of fighting: elements from the spear, a shield raised at the last moment, running and sliding, and the round of the great fire
	void Brace(); bool Hurl(float Ds, bool bSee, bool bOpen, float Aimed); void Legs(); FVector Hearth_(const AHeroState* S, bool bSee, bool& bStay); bool Tend(const AHeroState* S, bool bSee); void Gather(int32 e, bool bLong); int32 ElemE = -1; float ElemTill = 0.f, NextElem = 1.f, PerfT = 0.f, SlideTill = -1.f, JobT = 0.f, FeedT = 0.f, StartT = 0.f; float FoldT = -9.f; bool bPerf = false, bJob = false, bSawHim = false, bHaste = false; TWeakObjectPtr<AHeroCharacter> BeamSeen;
	// thrown apart and back together (HeroFoeAir.cpp)
	void ThinkAir(float Dt); bool Pull(float Ds, int32 Kind); struct FMind { TWeakObjectPtr<AHeroCharacter> By; int32 Cast = -1; float Born = 0.f, Due = 0.f, At = 0.f; }; TArray<FMind> Minds; float LookAt = 0.f, NextDash = 2.f, FreeAt = 0.f, InAt = -9.f, HitAt = -1.f, HopTill = -1.f; bool bFist = true;
	void Think(float Dt); /** behind the gates, before a round */ void Stand_(); int32 Stuck_ = 0; float FreeT = -9.f; FVector FreeW = FVector::ForwardVector; float LogAt = 0.f, WalkedM = 0.f, NetM = 0.f; FVector LogP = FVector::ZeroVector, StepP = FVector::ZeroVector; void Answer(float Dt); AHeroCharacter* Nearest(); FVector Lead(float Speed) const;
	UPROPERTY() TObjectPtr<AHeroCharacter> Foe;
	float T = 0.f, SideAt = 0.f, PickAt = 0.f, NextSpell = 2.5f, NextBolt = 1.f, GuardTill = -1.f, GuardFrom = 9e9f, DodgeAt = -1.f, HopAt = 5.f, SwayAt = 0.f, LostAt = -9.f, FullFor = 0.f, Fair = 1200.f; int32 SideKey = 0, Burst_ = 0, SawAct = -1, SawBy = 0, Answers = 0; bool bSawShots = false, bWasDown = true, bDoom = false, bBlind = false; float DoomSee = 0.f, DoomT = 0.f, ClickAt = 0.f, UltAt = 0.f; FVector DoomWay = FVector::ZeroVector; FVector Sway = FVector::ZeroVector, SwayTo = FVector::ZeroVector, Last = FVector::ZeroVector; FRandomStream R{ 3 };
};
