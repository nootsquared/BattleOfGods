// What a match is: every option there is to change, whose point it is, and how one round follows another. The host's copy is the real one, everyone else reads it.
#pragma once
#include "CoreMinimal.h"
#include "GameFramework/GameStateBase.h"
#include "HeroRules.generated.h"

class AHeroCharacter;
enum ERule : int32 { RMap, RMates, RFoes, RMateSkill, RFoeSkill, RAct, RYou, RFill, RBack, RTo, RTime, RSwap, RHpA, RHpB, RDmg, RHeal, RPush, RHeat, RHeatSecs, RShield, RShieldBack, RWait, RPick, RKind0, RKind1, RKind2, RKind3, RKind4, RUlt, RUltCost, RUltStart, RDash, RDashBack, RFloat, RGame, RuleN };
/** one option as the player reads it */
struct FRuleInfo { const TCHAR* Name; int32 N, Base; const TCHAR* Say[8]; };

USTRUCT() struct BATTLEOFGODS_API FHeroRules
{
	GENERATED_BODY()
	UPROPERTY() TArray<uint8> V; FHeroRules(); int32 operator[](int32 i) const { return V.IsValidIndex(i) ? V[i] : 0; }
	static const FRuleInfo& Info(int32 i); void Set(int32 i, int32 v); void Step(int32 i, int32 d); bool Plain(int32 i) const { return (*this)[i] == Info(i).Base; } FString Write() const; void Read(const FString& S);
	// ---- what the choices mean
	/** a side's health as a multiple of the usual 100 */
	float Hp(int32 Team) const; float Dmg() const; float Heal() const; float Push() const; float Wait() const; /** blows in a row before the spear is too hot, 0 never */ int32 Blows() const { return (*this)[RHeat]*4; } float HeatSecs() const; float ShieldSecs() const; float DashSecs() const; float Limit() const; int32 Goal() const;
	/** seconds until somebody who is down comes back; 0: not before the round is over */
	float Back() const; /** Barrow's own game: attackers wake a statue, defenders stop them */ bool Wakes() const { return (*this)[RMap] == 0 && (*this)[RGame] == 0 && !Still() && Rounds(); } bool Still() const { return (*this)[RAct] == 1; } bool Rounds() const { return Back() <= 0.f; } float UltCost() const { return 100.f*((*this)[RUltCost] + 1); } bool Bans(int32 Cast) const; static int32 KindOf(int32 Cast);
};

enum EStage : uint8 { SOff, SReady, SFight, SOver, SEnd };

UCLASS()
class BATTLEOFGODS_API AHeroState : public AGameStateBase
{
	GENERATED_BODY()
public:
	AHeroState(); virtual void Tick(float Dt) override; virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& Out) const override;
	static AHeroState* Get(const UObject* O); static const FHeroRules& Of(const UObject* O);
	UPROPERTY(Replicated) FHeroRules Rules; UPROPERTY(Replicated) int32 Points[2]; UPROPERTY(Replicated) int32 Round = 0; /** goes up with every change of stage, so each screen notices */ UPROPERTY(Replicated) int32 Turn = 0; UPROPERTY(Replicated) uint8 Stage = SOff; /** 0 or 1 the side that won, 2 nobody */ UPROPERTY(Replicated) uint8 Won = 2; UPROPERTY(Replicated) float Till = 0.f;
	float Left() const { return Till > 0.f ? FMath::Max(0.f, Till - float(GetServerWorldTimeSeconds())) : 0.f; }
	/** nobody may act yet, or any more */
	bool Calm() const { return Stage == SReady || Stage == SEnd; } bool Hurts() const { return Stage == SOff || Stage == SFight; } bool Rises() const { return Stage == SOff || (Stage == SFight && !Rules.Rounds()); }
	/** solo: puts the player and the bots down and starts the first round */
	void Begin(AHeroCharacter* P); /** online: everybody is here already */ void Open(); void Off(); void Downed(AHeroCharacter* Who); void Again();
	/** the side that attacks, how far each statue is woken 0..1, which one stands up (-1 none) and until when; how far it has been put back to sleep */ UPROPERTY(Replicated) uint8 Atk = 0; UPROPERTY(Replicated) float Woken[2]; UPROPERTY(Replicated) int8 Risen = -1; UPROPERTY(Replicated) float RiseAt = 0.f; UPROPERTY(Replicated) float Lulled = 0.f; UPROPERTY(Replicated) uint8 Fought = 0; static constexpr float WakeSecs = 5.f; static constexpr float RiseSecs = 40.f; static constexpr float LullSecs = 5.f; static constexpr float Reach = 450.f;
	/** the roots and gates of Barrow: which stand (a bit each), and what happens when they are hit. The host decides */ UPROPERTY(Replicated) uint8 Shut = 3; void Harm(int32 Thing, float Dmg, const FVector& At, const FVector& Way); void Pull(int32 Gate); void Fresh(); static FVector Seat(int32 Side, int32 k, int32 Most, float Z); /** how many bots each side gets when these people are in: the ones asked for, and enough to make it even */ void Bots(const int32 (&People)[2], int32 (&Out)[2]) const;
private:
	float ThingHp[4] = { 9, 9, 14, 14 }, PullAt[4] = { -9, -9, -9, -9 }; uint8 Seen = 3; bool bLaid = false; void Lay(); void Seats(); bool Statues(float Dt, const int32 (&Up)[2]);
	void Go(uint8 S, float Secs); void End(uint8 W); void Next(); float Fell = 0.f;
};
