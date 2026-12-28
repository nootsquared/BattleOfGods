// Barrow, the garden over the sleeping giant: how high the ground is, what stands in the way, how to walk from here to there, and everything that is placed in it.
#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "HeroMap.generated.h"

class UInstancedStaticMeshComponent; class UStaticMeshComponent; class UStaticMesh; class UAudioComponent; class UMaterialParameterCollection; class UMaterialInstanceDynamic; class AHeroCharacter; class UPointLightComponent; class USoundAttenuation;

/** the plan of the map, read once from Content/Barrow/Data/barrow.bin. All world positions are centimetres; the plan's east is the world's Y, its north the world's X */
struct BATTLEOFGODS_API FBarrow
{
	enum EThing : int32 { RootsB, RootsS, GateJ, GateL, ThingN, Pillar = 4 }; static FVector LiftAt(int32 i); /** one of the full arenas: flat from wall to wall, with these standing on it */ struct FPost { FVector P; float Hx, Hy, Yaw, H; }; static inline TArray<FPost> Posts; static inline bool bFlat = false; static void Flatten(bool b);        // two walls of roots, two gates
	static constexpr float Z0 = -880.f; static bool bOn;                  // on while people fight in it
	static constexpr float GateAt[2] = { -86.25f, 78.6f }; static constexpr float GateFoot = 3.36f; /** the doors of both starts are down */ static bool bPen[2]; /** up in his own start, behind the doors */ static bool Inside(const FVector& P) { return FMath::Abs(P.Y) < 1350. && (P.X < GateAt[0]*100. - 20. || P.X > GateAt[1]*100. + 20.); } static bool Load(); static FVector W(double E, double N, double Z = 0) { return FVector(N*100., E*100., Z*100. + Z0); }
	/** the ground under a point; Flat when we are in the open arena */
	static float Ground(const FVector& P, float Flat = 0.f); static bool Walk(const FVector& P); /** wall of the map, as high as Ground says there */ static bool Solid(const FVector& P); static bool Pit(const FVector& P); static bool Water(const FVector& P); static float Roof(const FVector& P);
	static int32 Zone(const FVector& P); static const FString& Name(int32 Zone); static int32 Find(const TCHAR* Name);
	/** does something stop a blow, or with bSight a look, on the way from A to B. What: -1 stone and earth, otherwise which of the things that break */
	static bool Ray(const FVector& A, const FVector& B, float* T = nullptr, FVector* N = nullptr, int32* What = nullptr, bool bSight = false); static bool RayMap(const FVector& A, const FVector& B, float* T, FVector* N, int32* What, bool bSight); /** the two bronze bowls stand on the map */ static inline bool bBowls = false;
	static bool Through(const FVector& A, const FVector& B) { return !bOn || !Ray(A, B); }
	/** which of the four are in the way right now, one bit each */
	static uint8 Shut; static FBox2D Foot(int32 Thing); static FVector Mid(int32 Thing);
	/** the next point to walk to on the shortest way, over the gaps too if he can dash. False: no way there. bGap: the next stretch has to be dashed. Safe: leave more room to these places */
	static bool Way(const FVector& From, const FVector& To, FVector& Next, bool& bGap, float* Left = nullptr, uint32 Taste = 0); static FVector Near(const FVector& P);
	/** the whole way as corners to walk to; bit g of Gap: the stretch that ends in corner g has to be dashed */
	static bool Path(const FVector& From, const FVector& To, TArray<FVector>& Out, TArray<uint8>& Gap, uint32 Taste = 0); static const TArray<FVector>& Middles(); static int32 Zones();
	/** a round is fought in one part of the map: its name, the middle and the radius in metres, and where the two sides start */
	struct FPart { const TCHAR* Name; float E, N, R, Ae, An, Be, Bn; }; static constexpr int32 Parts = 8; static const FPart& Part(int32 i); /** what a place is called on the screen */ static FString Called(int32 Zone); /** which part is fenced in now (-1 none), its middle, and how far the fence stands from it */ static inline int32 Reg = -1; static inline FVector RegC = FVector::ZeroVector; static inline float RegR = 12100.f; static void Fence(int32 i, float R);
	/** how far somebody still is from the edge of where he may be, in cm */ static double Edge(const FVector& P) { return RegR - FVector::Dist2D(P, RegC); } /** the same place, or the nearest one that is well inside */ static FVector Inside(const FVector& P, double Room);
	static FVector Spawn(int32 Side, int32 k); static FVector Normal(const FVector& P); /** how far somebody sent flying low over the ground gets before a wall, a cover or a high step stops him; gaps do not */ static float March(const FVector& P, const FVector& D, float L); static FVector Statue(int32 i); static const TArray<FVector>& Gaps();
};

UCLASS()
class BATTLEOFGODS_API AHeroMap : public AActor
{
	GENERATED_BODY()
public:
	AHeroMap(); virtual void Tick(float Dt) override; static AHeroMap* Get(UWorld* W, bool bMake = false);
	/** puts the garden into the arena or takes it out again */
	void Show(bool bOn); bool Ready() const { return bBuilt; } static void Preload(); void Build();
	/** the parts that move. Down 1: shut or grown, 0: open or gone */
	/** a blow against roots or a gate: splinters, sparks, sound */ void Struck(int32 Thing, const FVector& At, const FVector& Way); static const TArray<FVector>& Chains(); void Set(int32 Thing, bool bShut, bool bSudden); void Wake(int32 i, float K, bool bAwake); static TArray<int32> LiftCells[2]; void Raise(float West, float East); /** the doors of the two starts, down while people wait */ void Pen(bool bSouth, bool bNorth); float PenK[2] = {}, PenV[2] = {}; UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Doors; UPROPERTY() TArray<TObjectPtr<class UBoxComponent>> DoorBox; void Fell(uint8 Way, float Since); void HitField(const FVector& P, float Power);
	UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Things; UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Lifts; UPROPERTY() TArray<TObjectPtr<class UBoxComponent>> LiftBox; UPROPERTY() TArray<TObjectPtr<class UBoxComponent>> PostBox; UPROPERTY() TObjectPtr<UStaticMeshComponent> Column; float LiftK[2] = { -1, -1 }; uint8 PostWay = 0; bool bLanded = false; TArray<TPair<int32, uint8>> PostWas;
private:
	struct FBit { FVector V; FRotator W; float T = 0.f, S = 1.f; }; TArray<FBit> BitM; UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Bits; void Throw(const FString& Mesh, const FVector& At, const FVector& V, float Size); public: void Play(const FString& Name, const FVector& P, float Vol, float Pitch, float Range = 60.f); /** what a foot sounds like there */ void Step(const FVector& P, float Vol, bool bLand = false); void Flat(const TCHAR* Name, float Vol, float Pitch = 1.f); /** a looping voice somebody else moves about */ UAudioComponent* Hold(const TCHAR* Name, float Range); private:
	struct FVoice { FString Name; FVector P; float V, R; int32 On = -1; }; TArray<FVoice> Voices, Shots; struct FBed { FString Name; float V, Now = 0.f; TSet<int32> Z; }; TArray<FBed> Beds; TMap<int32, TPair<FString, int32>> Feet; UPROPERTY() TArray<TObjectPtr<UAudioComponent>> BedC; UPROPERTY() TArray<TObjectPtr<UPointLightComponent>> Lamps; UPROPERTY() TMap<FString, TObjectPtr<USoundBase>> Known; USoundBase* Heard(const FString& N); UPROPERTY() TMap<int32, TObjectPtr<USoundAttenuation>> Ranges; UPROPERTY() TArray<TObjectPtr<UAudioComponent>> Deed;
	USoundAttenuation* Range(float M); void Life(); void Hear(float Dt); float HearT = 0.f, FishT = 9.f, StirT = 100.f, HeartT = 0.f, Was[3] = {}; int32 Beat = -1, RisenWas = -1, Tick_ = -1; bool bRising[3] = {};
	UPROPERTY() TArray<TObjectPtr<UInstancedStaticMeshComponent>> Many; UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Whole; UPROPERTY() TObjectPtr<UStaticMeshComponent> Hull; UPROPERTY() TObjectPtr<UMaterialParameterCollection> Live; UPROPERTY() TArray<TObjectPtr<UAudioComponent>> Loops; UPROPERTY() TArray<TObjectPtr<AActor>> Sand; UPROPERTY() TArray<TObjectPtr<class UBoxComponent>> Blocks;
	bool bBuilt = false, bShown = false; float Clock = 0.f, HitW = 0.f; float Down[4] = { 1, 1, 0, 0 }, Vel[4] = {}, WakeK[2] = {}, WakeTo[2] = {}; float Shiver[4] = {}; FVector HitP = FVector::ZeroVector; UStaticMeshComponent* One(const TCHAR* Mesh, const FVector& At, float Yaw);
};
