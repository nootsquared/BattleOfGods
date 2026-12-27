// Draws everything a cast throws into the world: fire, dust, torn silk, sparks, marks on the ground, stones, ice, light and sound.
// One look for all of it, the dash's: ribbons that gather to a point, open, weave round each other and tear.
#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "HeroSheet.h"
#include "HeroFx.generated.h"

class UHeroSheet; class UStaticMeshComponent; class UStaticMesh; class UPointLightComponent; class UMaterialInstanceDynamic; class UMaterialInterface; class USoundBase; class USoundAttenuation; class UAudioComponent;

/** colour tables in M_Fx*: rim, dark, mid, bright, core */
enum EPal : uint8 { PalGold, PalFire, PalIce, PalVolt, PalStone, PalLight, PalSea, PalBlue, PalSand, PalFoe, PalAsh };
enum EPiece : uint8 { Rock1, Rock2, Rock3, Slab1, Slab2, Slab3, Ice1, Ice2, Ice3, IceShard, Fist, Lance, Eye, Ball, Tube, BowLimb, BowSun, GodArrow, Bit1, Bit2, Bit3, Bit4, Bit5, Bit6, Bit7, Bit8, Plate, Ghost, Sword, Wheel, Chariot, Horse, SnakeBody, SnakeHead, SnakeJaw, WaveM, HandR, HandL, StatueBody, StatueArm, HeroSpear, PieceN };
enum EGroundMark : uint8 { GSun, GCrack, GFrost, GScorch, GTarget, GWave, GShade, GSigil, GRift, GGate, GFoot };

struct FFxBit { FVector P, V; float Age = 0, Life = 1, S0 = 20, S1 = 60, Drag = 2, Lift = 0, Seed = 0, Turn = 0, TurnV = 0, F0 = 0, F1 = 40, Heat = 0, Fade = .5f; uint8 Kind = 0, Var = 0, Pal = 0, Team = 255; bool bAlong = false, bFloor = false; };        // Kind: 0 spark, 1 fire, 2 dust and smoke
struct FFxTrail { struct FPt { FVector P, F; float T, S; }; TArray<FPt> Path; FVector Head = FVector::ZeroVector, Fwd = FVector::ForwardVector; float Life = .5f, Size = 1.f, Spin = 0.f, Seed = 0.f, EndT = 0.f; int32 Rich = 9; uint8 Pal = 0; bool bGo = false, bUsed = false; };
/** ribbons winding round a line: inward for gathering power, outward for letting it go */
struct FFxSwirl { FVector C, Ax; float Age = 0, Life = .5f, R0 = 100, R1 = 10, H0 = 0, H1 = 100, Turns = 1, Wide = 8, Seed = 0, Len = .5f; int32 N = 5; uint8 Pal = 0; TWeakObjectPtr<class AHeroCharacter> On; uint8 Where = 0; };        // Where: 0 middle, 1 spear point, 2 right hand, 3 left hand, 4 feet, 5 over his head
/** ribbons flung out from a point along curved paths */
struct FFxBloom { FVector C, Ax; float Age = 0, Life = .5f, R = 300, Wide = 14, Up = .4f, Curl = .6f, Seed = 0, Cone = 1.f; int32 N = 10; uint8 Pal = 0; };
struct FFxMark { FVector N = FVector::UpVector; FVector P; float R = 100, Age = 0, Life = 1, Yaw = 0, Seed = 0, In = .15f; uint8 Kind = 0, Pal = 0; bool bHold = false; float Fill = -1.f; int32 Id = 0; bool bFree = false; FVector X = FVector::ForwardVector, Y = FVector::RightVector; TArray<float> H; FVector LaidAt = FVector(1e9); bool bFlat = true; };        // H: how far the floor under it is above or below its middle. bFree: hangs in the air facing any way
struct FFxZap { TArray<FVector> P; float Age = 0, Life = .3f, Wide = 6, Seed = 0; uint8 Pal = PalVolt; };

struct FFxSolid
{
	UStaticMeshComponent* C = nullptr; UMaterialInstanceDynamic* M = nullptr; uint8 Mesh = 0, Pal = 0; bool bOn = false; int32 Mode = 0;        // 0 thrown, 1 heaved up out of the floor, 2 grown (ice), 3 moved by hand, 4 shell, 5 stuck in something, goes out at the end
	FVector P = FVector::ZeroVector, V = FVector::ZeroVector, W = FVector::ZeroVector, S0 = FVector::OneVector, S1 = FVector::OneVector; FQuat Q = FQuat::Identity; float Age = 0, Life = 1, Delay = 0, Seed = 0, High = 0, Heat = 0; bool bDust = true, bRang = false;
};

UCLASS()
class BATTLEOFGODS_API AHeroFx : public AActor
{
	GENERATED_BODY()
public:
	AHeroFx();
	virtual void BeginPlay() override;
	static AHeroFx* Get(UWorld* W);
	/** once a frame, after the camera has moved */
	void Draw(float Dt, const FVector& Eye);
	float Ground = 0.f, Clock = 0.f; bool bFloor = false; FRandomStream R{ 23 };
	TFunction<bool(FVector& P, FVector& V, uint8 Team, float Size)> Bend;        // raised shields push fire aside

	// ---- parts
	FFxBit& Bit(uint8 Kind, uint8 Pal, const FVector& P, const FVector& V, float Life, float S0, float S1);
	void Sparks(const FVector& P, const FVector& Way, int32 N, float Speed, float Wide, uint8 Pal, float Size = 1.f, float Life = .6f);
	void Dust(const FVector& P, float Rad, int32 N, float Speed, float Size, uint8 Pal = PalSand, float Life = 1.3f, float Up = 60.f);
	void Fire(const FVector& P, float Size, float Life = .9f, uint8 Pal = PalFire);        // one rolling blast
	int32 Trail(uint8 Pal, float Size, float Life, int32 Rich, const FVector& P, const FVector& Fwd); void Follow(int32 Id, const FVector& P); void End(int32 Id);
	FFxSwirl& Swirl(uint8 Pal, const FVector& C, float R0, float R1, float H0, float H1, float Life, int32 N, float Turns, float Wide, const FVector& Ax = FVector::UpVector);
	void Bloom(uint8 Pal, const FVector& C, float Rad, float Life, int32 N, float Wide, float Up, float Curl, const FVector& Ax = FVector::UpVector, float Cone = 1.f);
	int32 Mark(uint8 Kind, uint8 Pal, const FVector& P, float Rad, float Life, float In = .15f); int32 Sigil(uint8 Kind, uint8 Pal, const FVector& P, const FVector& Facing, float Rad, float Life, float In); FFxMark* MarkAt(int32 Id); void Wipe(int32 Id, float Over = .3f);
	void Zap(const FVector& A, const FVector& B, float Wide, float Life, uint8 Pal = PalVolt, int32 Forks = 3, float Jag = .10f);
	/** a rope for this frame only */
	void Rope(const TArray<FVector>& P, float Wide, uint8 Pal, float Twist); void Line(const TArray<FVector>& P, const TArray<float>& W, uint8 Pal, float Kind, float Age, float Alpha = 1.f);
	void Dart(const FVector& P, const FVector& Way, float Len, float Wide, uint8 Pal);
	/** the body of a flamethrower: a horn of flame round a bent line, open at the far end */
	void Horn(TFunctionRef<FVector(float)> Line, float Len, float R0, float R1, float Hot, float Alpha, uint8 Pal, TFunctionRef<void(FVector&)> Push);
	int32 Solid(uint8 Mesh, uint8 Pal, const FVector& P, const FVector& Scale, float Life, int32 Mode); FFxSolid& At(int32 i) { return Solids[i]; } void Drop(int32 i);
	int32 Shell(uint8 Mesh, uint8 Pal, const FVector& P, const FVector& S0, const FVector& S1, float Life, float Kind = 0.f);
	void Lamp(const FVector& P, uint8 Pal, float Power, float Life, float Reach = 900.f);
	void Shake(const FVector& P, float Amt, float Reach);
	UAudioComponent* Say(const TCHAR* Name, const FVector& P, float Vol = 1.f, float Pitch = 1.f, USceneComponent* On = nullptr, float Wait = 0.f);
	const FVector& Viewer() const { return Eye; } void Warm(); TArray<FFxBit>* All() { return &Bits; } int32 Count() const { return Bits.Num(); } FString Report() const;
	static FLinearColor Tint(uint8 Pal);
private:
	TSharedPtr<struct FStreamableHandle> Held; bool bAll = false; void Fetch(); int32 Make(uint8 Mesh); void Stock(); int32 StockAt = 0; FSheetRef Q[4]; FSheetData& On(int32 i);
	void Strip(const TArray<FVector>& P, const TArray<float>& W, const TArray<FLinearColor>& Col, const TArray<float>& U, float Alpha, const TArray<FVector>* Lie = nullptr);
	void Card(int32 Sec, const FVector& P, const FVector& X, const FVector& Y, const FLinearColor& C, const FVector2D& B);
	static constexpr int32 LayN = 12; void Lay(FFxMark& M, const FVector& X, const FVector& Y, float R); void Rug(const FFxMark& M, const FVector& X, const FVector& Y, float Rr, const FLinearColor& C, const FVector2D& B);
	void DrawTrail(FFxTrail& T); void DrawSwirl(FFxSwirl& S); void DrawBloom(FFxBloom& B); void DrawZap(FFxZap& Z); void MoveSolids(float Dt);
	static FLinearColor Col(float Age, float Kind, float Seed, uint8 Pal) { return FLinearColor(FMath::Clamp(Age, 0.f, 1.f), Kind, FMath::Frac(Seed), (Pal + .5f)/16.f); }
	UPROPERTY() TArray<TObjectPtr<UHeroSheet>> Sheet; UPROPERTY() TArray<TObjectPtr<UMaterialInterface>> Mats; UPROPERTY() TArray<TObjectPtr<UStaticMesh>> Meshes; UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Bodies; UPROPERTY() TArray<TObjectPtr<UMaterialInstanceDynamic>> Mids; UPROPERTY() TArray<TObjectPtr<UPointLightComponent>> Lamps; UPROPERTY() TMap<FName, TObjectPtr<USoundBase>> Sounds; UPROPERTY() TObjectPtr<USoundAttenuation> Range;
	UPROPERTY() TObjectPtr<UMaterialInterface> RockM; UPROPERTY() TObjectPtr<UMaterialInterface> IceM; UPROPERTY() TObjectPtr<UMaterialInterface> GodM; UPROPERTY() TObjectPtr<UMaterialInterface> SpiritM; UPROPERTY() TObjectPtr<UMaterialInterface> SteelM; UPROPERTY() TObjectPtr<UMaterialInterface> IrisM; UPROPERTY() TObjectPtr<UMaterialInterface> ShellM; UPROPERTY() TObjectPtr<UMaterialInterface> HorseM; UPROPERTY() TObjectPtr<UMaterialInterface> WaveMat;
	struct FLampS { float Age = 9, Life = 1, Power = 0; }; FLampS LampS[8]; int32 NextLamp = 0, NextMark = 1; TMap<FName, int32> LastSay;
	TArray<FFxBit> Bits; TArray<FFxTrail> Trails; TArray<FFxSwirl> Swirls; TArray<FFxBloom> Blooms; TArray<FFxMark> Marks; TArray<FFxZap> Zaps; TArray<FFxSolid> Solids; FVector Eye = FVector::ZeroVector; bool bShown[4] = {}; int32 WarmN = 0; int32 Missing = 0;
	TArray<FVector> TP, TS; TArray<float> TW, TU; TArray<FLinearColor> TC;
};
