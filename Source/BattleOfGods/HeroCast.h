// The sixteen casts. Every one runs the same way: his symbol shows over his head while it winds up, it goes, he recovers.
#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "HeroFx.h"
#include "HeroMap.h"
#include "HeroCast.generated.h"

class AHeroCharacter;
enum ECast : int32 { CFlame, CSnap, CQuake, CFist, CIce, CTether, CChain, CVolley, CHeaven, CJudge, CSeek, CComet, CSmoke, CSwap, CSanc, COracle, CArrow, CMend, CLight, CRenew, CSteal, CWall, CBronze, CMirror, CPrints, CEye, CCry, CBorrow, CCage, CFlip, CStill, CBlades, CLash, CRecall, CThunder, CChariot, CSerpent, CWave, CBrand, CHands, CStar, CStatue, CastN, CBolt = 99 };
/** what a spell is made of. Everything that stays in the arena answers to each of these in its own way */
enum EForce : uint8 { KNone, KFire, KFrost, KStorm, KStone, KAir, KLight, KAsh, KBlood, KRope, KCry, KSight, KUp, KStill, KOrder, KWater };

/** one blow. From is where it comes from, which is what a shield cares about */
struct FHeroHit { float Damage = 0; FVector From = FVector::ZeroVector, Push = FVector::ZeroVector; float ShieldCost = 10, Freeze = 0, Stun = 0, Burn = 0; bool bNoBlock = false, bHeavy = false, bCast = true; int32 Cast = CBolt; AHeroCharacter* By = nullptr; uint8 Pal = 0; };
struct FSpell { float Wind, Hold, Rest, Speed; uint8 Pal; const TCHAR* Say; };
struct FAimAt { FVector P = FVector::ZeroVector; AHeroCharacter* Who = nullptr; };

UCLASS()
class BATTLEOFGODS_API AHeroMagic : public AActor
{
	GENERATED_BODY()
public:
	AHeroMagic(); static AHeroMagic* Get(UWorld* W); static const FSpell& Spell(int32 Cast);
	bool Begin(AHeroCharacter* H, int32 Cast); bool Busy(const AHeroCharacter* H) const; void Stop(AHeroCharacter* H);
	/** true while a cast is waiting for a mouse button */
	bool Takes(const AHeroCharacter* H) const; void Click(AHeroCharacter* H, bool bRight); void Bolt(AHeroCharacter* H, int32 Beat = 0); static uint8 Force(int32 Cast);
	/** a friend under the crosshair, or failing that the one in view who needs it most */
	AHeroCharacter* Mate(const AHeroCharacter* H, float Range) const; void Heal(AHeroCharacter* By, AHeroCharacter* Who, float Amt); void React(uint8 K, AHeroCharacter* By, const FVector& P, float Rad); bool Walled(const FVector& A, const FVector& B, float* T = nullptr, int32* Which = nullptr) const;
	/** what the person at this screen should see because of the spells around and on them */
	void Screens(const AHeroCharacter* Me, struct FHeroLens& L) const; bool InZone(int32 Cast, const FVector& P, int32 NotTeam = -1, float Grow = 0.f) const; const AHeroCharacter* Eyes(const AHeroCharacter* H) const; int32 Coming(const AHeroCharacter* H, float Secs, bool* bBig = nullptr) const; void Broke(AHeroCharacter* H, const FVector& Way); void Mended(AHeroCharacter* H); FTransform ShieldAt(const AHeroCharacter* H, bool bHand = true) const;
	void Earn(AHeroCharacter* By, float Loss); void Wipe(); void Update(float Dt); int32 Strike(AHeroCharacter* Who, FHeroHit H); bool Hidden(const FVector& A, const FVector& B) const;
	/** Judgment looks down on the arena while a spot is picked */
	bool Above(const AHeroCharacter* H, FVector& Eye, FRotator& Rot, float& Fov) const; float Scope(const AHeroCharacter* H) const;
	FAimAt Aim(const AHeroCharacter* H, float Range, float Help = 40.f, bool bFloor = false) const; FString Report() const; TArray<AHeroCharacter*> All;
	/** the ultimate: the view while it gathers, and how much farther back the camera stands. Night is how far the sun has gone out */
	bool Cine(const AHeroCharacter* H, FVector& Eye, FRotator& Rot, float& Fov, float& W) const; float Broad(const AHeroCharacter* H) const; float Night = 0.f;
	/** 1 for the other side, as the person at this screen sees it */
	uint8 Side(uint8 Team) const { return Team != Mine; } uint8 Mine = 0; bool bNet = false; void Forget(AHeroCharacter* H); FVector MarkOf(const AHeroCharacter* H) const { const FCaster* C = Man(H); return C && C->Cast >= 0 && C->Stage == 1 && (C->Cast == CJudge || C->Cast == CComet || C->Cast == CEye || C->Cast == CSerpent || C->Cast == CStar) ? C->Spot : FVector::ZeroVector; }
	void Shown(AHeroCharacter* Who, const FHeroHit& H, int32 Res, const FVector& Way);
private:
	struct FCaster { AHeroCharacter* H = nullptr; int32 Cast = -1, Stage = 0, N = 0; float T = 0, Next = 0, Next2 = 0; bool bClick = false, bRight = false, bShot = false; TArray<int32> Got; TArray<FVector> Pts; TArray<FVector> Dirs; TArray<float> Ts; FVector Spot = FVector::ZeroVector, From = FVector::ZeroVector; AHeroCharacter* Prey = nullptr; float Len = 0, Vib = 0; int32 Zn = 0; TWeakObjectPtr<UAudioComponent> Loop; TArray<int32> Ids; int32 Mask = 0; FVector Nock = FVector::ZeroVector, Dir = FVector::ForwardVector, Head = FVector::ZeroVector; TArray<AHeroCharacter*> Had; };
	struct FFlight { AHeroCharacter* By = nullptr; uint8 Team = 0; FVector From, D; float Len = 0, S = 0, Age = 0, NextRing = 420, NextSlab = 330, RiftA = 0, RiftB = 1; int32 Body = -1, Rift = -1, NRing = 0, Tr[5] = { -1, -1, -1, -1, -1 }; TArray<int32> Gates; TArray<float> GateAt; TArray<AHeroCharacter*> Had; bool bBy = false; };
	struct FShot { int32 Cast = CBolt; AHeroCharacter* By = nullptr; uint8 Team = 0; FVector P, V, To; float Age = 0, Life = 2, Rad = 20, Dmg = 5, Grav = 0, Seed = 0, Wait = 0; int32 Trail = -1, Body = -1; AHeroCharacter* Prey = nullptr; bool bDead = false, bHang = false, bBack = false; int32 Beat = 0, Trail2 = -1; float Side = 0, Froze = 0; FVector X = FVector::ZeroVector; };
	struct FZone { int32 Cast = 0; AHeroCharacter* By = nullptr; uint8 Team = 0; FVector P; float R = 100, Age = 0, Life = 4, Next = 0, Next2 = 0, HitT = 0; int32 Mark = -1, Body = -1, N = 0, Id = 0, Box = -1; bool bPop = false; float Hp = 0, StT = 0; uint8 St = 0; FVector D = FVector::ForwardVector, V = FVector::ZeroVector; FQuat Q = FQuat::Identity; TArray<int32> Got; TArray<AHeroCharacter*> In; FVector Froze0 = FVector::ZeroVector; TWeakObjectPtr<UAudioComponent> Loop; };        // St: what the last force left it in, for StT seconds
	struct FLater { float T; TFunction<void()> Do; }; struct FBeam { TArray<FVector> P; float Age, Life, Wide; uint8 Pal; };
	TArray<FCaster> Men; TArray<FShot> Shots; TArray<FZone> Zones; TArray<FLater> Todo; TArray<FBeam> Beams; UPROPERTY() TObjectPtr<AHeroFx> Fx; float Clock = 0, StopT = 0; FRandomStream R{ 5 };
	FCaster* Man(const AHeroCharacter* H); const FCaster* Man(const AHeroCharacter* H) const; void After(float T, TFunction<void()> F) { Todo.Add({ T, MoveTemp(F) }); } template<class F> void Near(const FVector& P, float Rad, uint8 Team, F Fn);
	bool Spent(FCaster& C, float Limit); void WindStart(FCaster& C); void Winding(FCaster& C, float Dt); void Go(FCaster& C); bool Holding(FCaster& C, float Dt); void Done(FCaster& C);
	FShot& Shoot(int32 Cast, AHeroCharacter* By, const FVector& P, const FVector& V, float Rad, float Dmg, float Life); void MoveShots(float Dt); void Land(FShot& S, AHeroCharacter* Who, const FVector& N); void RunZones(float Dt); FZone& Zone(int32 Cast, AHeroCharacter* By, const FVector& P, float Rad, float Life); void Pop(FZone& Z); FZone* ZoneOf(int32 Id) { return Id ? Zones.FindByPredicate([Id](const FZone& Z) { return Z.Id == Id; }) : nullptr; } const FZone* ZoneOf(int32 Id) const { return const_cast<AHeroMagic*>(this)->ZoneOf(Id); }
	// ---- HeroBoons.cpp: heals, shields, recon and control
	int32 NextZone = 1; UPROPERTY() TArray<TObjectPtr<class UBoxComponent>> Boxes; struct FFoot { FVector P; float T, Yaw; bool bLeft; }; TMap<TWeakObjectPtr<AHeroCharacter>, TArray<FFoot>> Feet; float FeetT = 0.f, SteamAt = -9.f;
	void BoonWind(FCaster& C); void BoonWinding(FCaster& C, float Dt, float t, bool bTick); void BoonGo(FCaster& C); bool BoonHold(FCaster& C, float Dt); void BoonDone(FCaster& C); void BoonZone(FZone& Z, float Dt, float k, float Left); void ZoneEnd(FZone& Z); void Walks(float Dt); void Raise(AHeroCharacter* By, const FVector& P, const FVector& N, int32 i); bool Chip(FZone& Z, float Dmg, const FVector& From, const FVector& Way, int32 Cast, AHeroCharacter* By); void Crumble(FZone& Z, const FVector& Way, AHeroCharacter* By, float Fly); void Ignite(const FVector& P, float Rad, AHeroCharacter* By, float Wait); void Steam(const FVector& P, float Rad); void Blood(AHeroCharacter* From, AHeroCharacter* To, float Amt); bool Turned(AHeroCharacter* Who, const FHeroHit& H); void Finish(AHeroCharacter* H, const FVector& P); void Clash(FShot& A, FShot& B); void Loose(FCaster& C); void HitGo(FShot& S, const FVector& P, const FVector& N, int32 q, uint8 Pal);
	// ---- HeroWrath.cpp: the eleven that only hurt
	void WrathTouch(uint8 K, AHeroCharacter* By, const FVector& P, float Rad); void WrathWind(FCaster& C); void WrathWinding(FCaster& C, float Dt, float t, bool bTick); void WrathGo(FCaster& C); bool WrathHold(FCaster& C, float Dt); void WrathDone(FCaster& C); void WrathZone(FZone& Z, float Dt, float k, float Left); void WrathReact(FZone& Z, uint8 K, AHeroCharacter* By, const FVector& P, float Rad); bool WrathLand(FShot& S, AHeroCharacter* Who, const FVector& N); void WrathShot(FShot& S, float Dt); void Snake(FCaster& C, float Dt, float Fade); void Whip(FCaster& C, float Dt); void Burst(FZone& Z); void Clap(AHeroCharacter* By, const FVector& P, const FVector& Sd); void Supernova(AHeroCharacter* By, const FVector& P, float Fed); void StatueFall(FZone& Z); void Chunks(const FVector& P, int32 N, float Rad, float Fast, float High, float Big, float Heat, uint8 Pal = PalStone); void Upheave(const FVector& P, float Rad, int32 N, float Big, float Lean, float Life = 2.6f); void Knock(const FVector& P, float Rad, uint8 Team, const FHeroHit& Q, TArray<AHeroCharacter*>* Had = nullptr);
public:
	/** somebody has really been hurt: a brand on him drinks it */
	void Fed(AHeroCharacter* Who, float D, int32 Cast, uint8 Pal, AHeroCharacter* By); bool Armed(const AHeroCharacter* H) const;
	/** a huge thing about to come down on this spot, and how soon. Opponents ask, too */
	bool SpearOf(const AHeroCharacter* H, FVector& P) const { const FCaster* C = Man(H); if (!C || C->Stage != 1) return false; P = C->Spot; return true; }
	bool Doom(const AHeroCharacter* H, float& In, FVector& Away) const;
private:
	void IceBurst(AHeroCharacter* By, const FVector& P); void Pillar(AHeroCharacter* By, const FVector& P); void Crash(FCaster& C); void Stream(FCaster& C, float Dt); void Lasso(FCaster& C, float Dt); void Arc(AHeroCharacter* By, FVector From, AHeroCharacter* To, const FVector& Miss, int32 Hop, TArray<AHeroCharacter*> Had); void Burn(AHeroCharacter* By, const FVector& P, float Rad, float Life); public: void HitStop(float S) { if (!bNet) StopT = FMath::Max(StopT, S); } private: float G(const FVector& P) const { return FBarrow::Ground(P, Fx->Ground); } void Struck(int32 Wi, float Dmg, const FVector& At, const FVector& Way, int32 Cast, AHeroCharacter* By, float Fly = 0.f);
	struct FStar { FVector P; float Age, Seed; }; TArray<FStar> Stars; TArray<FFlight> Flights; int32 Falls = 0; float NightGoal = 0.f, Glow = 0.f, SunI = 0.f, Cheer = 0.f; bool bSky = false; UPROPERTY() TObjectPtr<class ULightComponent> Sun; UPROPERTY() TObjectPtr<class UMaterialInstanceDynamic> InkM; UPROPERTY() TObjectPtr<class UMaterialInstanceDynamic> DomeM; UPROPERTY() TObjectPtr<class UMaterialParameterCollection> Crowd;
	void Sky(float Dt); void ArrowStart(FCaster& C); void HangBow(FCaster& C, float Open, float Pull, float Fade, float Dt); void ArrowWind(FCaster& C, float Dt); void ArrowLoose(FCaster& C); void ArrowRest(FCaster& C, float Dt); void ArrowDone(FCaster& C); void Fly(float Dt); void SkyFall(AHeroCharacter* By, const FVector& P); void RainHit(FShot& S, AHeroCharacter* Who); FVector Ear(const FVector& P) const;
	bool Clear(const FVector& P, float Rad); FVector Floor(const FVector& P) const { return FVector(P.X, P.Y, FBarrow::Ground(P, Fx->Ground)); }
};
