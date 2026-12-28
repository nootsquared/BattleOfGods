// What a match is: every option there is to change, whose point it is, and how one round follows another. The host's copy is the real one, everyone else reads it.
#pragma once
#include "CoreMinimal.h"
#include "GameFramework/GameStateBase.h"
#include "HeroRules.generated.h"

class AHeroCharacter;
enum ERule : int32 { RMap, RMates, RFoes, RMateSkill, RFoeSkill, RAct, RYou, RFill, RBack, RTo, RTime, RSwap, RHpA, RHpB, RDmg, RHeal, RPush, RHeat, RHeatSecs, RShield, RShieldBack, RWait, RPick, RKind0, RKind1, RKind2, RKind3, RKind4, RUlt, RUltCost, RUltStart, RDash, RDashBack, RFloat, RGame, RGap, RFeel, RSlots, RNew, RuleN };
/** the second feel, spell by spell: seconds he gathers it before the wind-up, seconds until it is back, and its damage and healing against the first feel */
struct FCut { float Draw, Cool, Dmg, Heal; };
/** one option as the player reads it */
/** how many fight on each side */ constexpr int32 PerSide = 2;
struct FRuleInfo { const TCHAR* Name; int32 N, Base; const TCHAR* Say[8]; };

USTRUCT() struct BATTLEOFGODS_API FHeroRules
{
	GENERATED_BODY()
	UPROPERTY() TArray<uint8> V; FHeroRules(); int32 operator[](int32 i) const { return V.IsValidIndex(i) ? V[i] : 0; }
	static const FRuleInfo& Info(int32 i); void Set(int32 i, int32 v); void Step(int32 i, int32 d); /** alone he takes one of the places himself */ int32 SoloMates() const { return FMath::Min<int32>((*this)[RMates], PerSide - ((*this)[RYou] ? 0 : 1)); } bool Plain(int32 i) const { return (*this)[i] == Info(i).Base; } FString Write() const; void Read(const FString& S);
	// ---- what the choices mean
	/** a side's health as a multiple of the usual 100 */
	float Hp(int32 Team) const; float Dmg() const; float Heal() const; float Push() const; float Wait() const; /** blows in a row before the spear is too hot, 0 never */ int32 Blows() const { return (*this)[RHeat]*(Slow() ? 8 : 4); } /** the second feel: spells are drawn before they are thrown, and the spear is only what fills the gaps */ bool Slow() const { return (*this)[RFeel] == 1; } /** thrown apart and back together (HeroAir.cpp): the way the game is played now */ bool Air() const { return (*this)[RFeel] == 0; } /** the third feel: every spell that hurts comes out of the spear itself. Tap for a blast, hold for a beam; run, slide and run along walls */ bool Spear() const { return (*this)[RFeel] == 2; } int32 Slots() const { const int32 s = (*this)[RSlots]; return s ? s + 3 : Slow() ? 5 : 4; } static const FCut& Cut(int32 Cast); float Draw(int32 C) const { return Slow() ? Cut(C).Draw : 0.f; } float Part(int32 C) const { return Slow() ? Cut(C).Dmg : Air() ? (C == 99 ? .14f : C == 97 ? .60f : .27f) : 1.f; } float Mend(int32 C) const { return Slow() ? Cut(C).Heal : Air() ? .45f : 1.f; } /** seconds between two blows of the spear, against the first feel */ float Beat() const { return Slow() ? 1.82f : 1.f; } float HeatSecs() const; float ShieldSecs() const; float DashSecs() const; float Limit() const; /** the wait before every round */ float Gap() const; int32 Goal() const;
	/** seconds until somebody who is down comes back; 0: not before the round is over */
	float Back() const; /** the great fire and the totems belong to the time of five against five: nothing chooses them any more */ bool Flame() const { return false; } bool Totems() const { return false; } /** the map under the floor: every round in another part of it */ bool Fenced() const { return false; } /** another arena every round, each the whole Colosseum */ bool Many() const { return (*this)[RMap] == 0; } bool Still() const { return (*this)[RAct] == 1; } bool Rounds() const { return Back() <= 0.f; } float UltCost() const { return 100.f*((*this)[RUltCost] + 1); } bool Bans(int32 Cast) const; static int32 KindOf(int32 Cast);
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
	bool Calm() const { return Stage == SEnd; } /** everybody is shut in at his own start */ bool Waiting() const { return Stage == SReady; } /** in the round of the great fire those who defend are let out first, to choose their ground */ static constexpr float LeadSecs = 8.f; float Lead() const { return Stage == SFight && Rules.Flame() && LitAt < 0 && Till > 0.f && !FireEnd ? FMath::Max(0.f, Left() - (Rules.Limit() - LeadSecs)) : 0.f; } bool Pent(int32 Team) const { return Waiting() || ((Team ? 1 : 0) == Atk && Lead() > 0.f); } UPROPERTY(Replicated) uint8 ReadyN = 0; UPROPERTY(Replicated) uint8 PeopleN = 0; TSet<TWeakObjectPtr<AHeroCharacter>> Up_; void Set_(AHeroCharacter* Who) { if (Stage == SReady) Up_.Add(Who); } bool Hurts() const { return Stage == SOff || Stage == SFight; } bool Rises() const { return Stage == SOff || (Stage == SFight && !Rules.Rounds()); }
	bool Settled() const; static float OverSecs(); /** everybody is shown where a totem is carried, for this long, this often */ static constexpr float PingEach = 5.f; static constexpr float PingFor = 1.3f; float PingAgo() const { return FMath::Fmod(float(GetServerWorldTimeSeconds()), PingEach); } void Final(); /** where the winners stand when a match is over, and the way they face */ static void Podium(FVector& C, float& Yaw); UPROPERTY(Replicated) float Began = 0.f; UPROPERTY(Replicated) float Lasted = 0.f;
	/** solo: puts the player and the bots down and starts the first round */
	void Begin(AHeroCharacter* P); /** online: everybody is here already */ void Open(); void Off(); void Downed(AHeroCharacter* Who); void Again();
	/** the side that starts in the south this half; who carries each totem, where it hangs when nobody does, how far somebody has got with taking it and who */ /** a quick match: the usual rules, and it starts by itself at this time on the server's clock */ UPROPERTY(Replicated) bool bQuick = false; UPROPERTY(Replicated) float StartBy = 0.f; UPROPERTY(Replicated) uint8 Atk = 0; UPROPERTY(Replicated) TObjectPtr<AHeroCharacter> Held[2]; UPROPERTY(Replicated) FVector TotAt[2]; UPROPERTY(Replicated) float Grab[2]; UPROPERTY(Replicated) TObjectPtr<AHeroCharacter> GrabBy[2]; /** when the golden wall started down, 0 while it hangs where it always does */ UPROPERTY(Replicated) float OverAt = 0.f; bool Fresh_ = false;
	static constexpr float PourSecs = 3.4f; /** the wall stands round the part they fight in; after this long it comes in */ static constexpr float HoldSecs = 60.f; static constexpr float CloseSecs = 45.f; static constexpr float RingFrom = 12100.f; static constexpr float RingEnd = 800.f; /** which part of the map this round is fought in, 255 none */ UPROPERTY(Replicated) uint8 Area = 255; static float Hold(); /** the wall is on its way in */ bool Closing() const { return OverAt != 0.f && Stage == SFight && Rules.Rounds() && Ago(OverAt) > PourSecs + Hold(); } static constexpr float Reach = 240.f; float Ago(float When) const { return float(GetServerWorldTimeSeconds()) - When; }
	/** how far from the middle the wall stands now, in cm */ float Ring() const; /** how many totems a side is carrying */ int32 Has(int32 Side) const; void LetGo(AHeroCharacter* Who); int32 Carries(const AHeroCharacter* Who) const { return (Held[0] == Who ? 1 : 0) + (Held[1] == Who ? 1 : 0); }
	// ---- the great fire. Who carries the flame, where it lies when nobody does; which brazier burns, since when, and when it has burned down; how far somebody is with lighting it or putting it out
	UPROPERTY(Replicated) TObjectPtr<AHeroCharacter> Bearer; UPROPERTY(Replicated) FVector FlameAt = FVector::ZeroVector; UPROPERTY(Replicated) int8 LitAt = -1; UPROPERTY(Replicated) float LitT = 0.f; UPROPERTY(Replicated) float BurnBy = 0.f; UPROPERTY(Replicated) float Work = 0.f; UPROPERTY(Replicated) TObjectPtr<AHeroCharacter> WorkBy; UPROPERTY(Replicated) bool bHalf = false; /** how it ended: 0 not yet, 1 burned down, 2 put out */ UPROPERTY(Replicated) uint8 FireEnd = 0; /** goes up each time a spell feeds it (even) or holds it back (odd) */ UPROPERTY(Replicated) uint8 Fanned = 0; UPROPERTY(Replicated) float FanAt = -99.f;
	static constexpr float LightSecs = 4.f; static constexpr float DouseSecs = 7.f; static constexpr float BurnSecs = 45.f; static constexpr float FireRound = 108.f; static constexpr float Hearth = 390.f; bool Lit() const { return LitAt >= 0; } float BurnLeft() const { return LitAt < 0 ? 0.f : FMath::Max(0.f, BurnBy - float(GetServerWorldTimeSeconds())); } bool Attacks(int32 Team) const { return (Team ? 1 : 0) == Atk; } int32 SiteBy(const FVector& P, float Rad = 0.f) const; /** how many of a side are on their feet */ int32 UpN(int32 Side) const; void Fan(uint8 Force, const FVector& P, float Rad); /** 0 nothing to do here, 1 light it, 2 put it out */ int32 Job(const AHeroCharacter* H) const;
	/** which lifts are up (a bit each), since when; which way the Pillar has fallen, since when */ UPROPERTY(Replicated) uint8 LiftUp = 0; UPROPERTY(Replicated) float LiftT[2]; UPROPERTY(Replicated) uint8 Felled = 0; UPROPERTY(Replicated) float FellT = -99.f;
	/** the roots and gates of Barrow: which stand (a bit each), and what happens when they are hit. The host decides */ UPROPERTY(Replicated) uint8 Shut = 3; void Harm(int32 Thing, float Dmg, const FVector& At, const FVector& Way); void Pull(int32 Gate); void Fresh(); static FVector Seat(int32 Side, int32 k, int32 Most, float Z); /** how many bots each side gets when these people are in: the ones asked for, and enough to make it even */ void Bots(const int32 (&People)[2], int32 (&Out)[2]) const;
private:
	float ThingHp[4] = { 9, 9, 16, 16 }, PullAt[4] = { -9, -9, -9, -9 }; uint8 Seen = 3; int32 Shown = -1; void Lay(); void Seats(); bool Totems(float Dt, const int32 (&Up)[2]); bool Flames(float Dt, const int32 (&Up)[2]); void Snatch(); void Machines(float Dt); float LockT[2] = {}, StandT[2] = {}, LeftT[2] = {}, PostHp = 40.f; bool bCrushed = false;
	TArray<int32> Bag; int32 AreaWas = -1; float LiftWas[2] = { -99.f, -99.f }; void Go(uint8 S, float Secs); void End(uint8 W); void Next(); float Fell = 0.f;
};
