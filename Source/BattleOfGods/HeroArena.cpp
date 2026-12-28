#include "HeroArena.h"
#include "HeroMap.h"
#include "Components/BoxComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Materials/MaterialInterface.h"

namespace
{
	enum EKind : int32 { Pillar, Stump, Fallen, Rib, RibB, Gate, Ruin, Low, Block, God, Bust, Bowl, Crates, Trophy, Giant, KindN };
	struct FLook { const TCHAR* Name; const TCHAR* Floor; const TCHAR* Wall; const TCHAR* Stone; int32 Big[3]; int32 Small[4]; int32 Mid; int32 Pairs, Rest; FLinearColor Tint; };
	const FLook L[AHeroArena::Looks] = {
		{ TEXT("Rotunda"),      TEXT("Rotunda"), nullptr,       TEXT("Marble"), { Pillar, Pillar, God },   { Stump, Bowl, Fallen, Bowl },      -1,    5, 4, FLinearColor(.30f, .20f, .15f) },
		{ TEXT("Green Arches"), TEXT("Green"),   TEXT("Green"),  TEXT("Green"),  { Rib, RibB, Stump },      { Stump, Stump, Low, Bowl },        -1,    3, 4, FLinearColor(.06f, .13f, .10f) },
		{ TEXT("Great Hall"),   TEXT("Hall"),    TEXT("Red"),    TEXT("Red"),    { Stump, Pillar, Gate },   { Stump, Bust, Bowl, Fallen },      -1,    4, 4, FLinearColor(.20f, .06f, .06f) },
		{ TEXT("Gallery"),      TEXT("Gallery"), TEXT("Marble"), TEXT("Black"),  { Bust, Bust, God },       { Block, Bowl, Trophy, Bust },      -1,    5, 4, FLinearColor(.26f, .23f, .21f) },
		{ TEXT("Street"),       TEXT("Street"),  TEXT("Brick"),  TEXT("Trav"),   { Gate, Ruin, Low },       { Crates, Low, Crates, Bowl },      -1,    4, 5, FLinearColor(.28f, .20f, .13f) },
		{ TEXT("Cages"),        TEXT("Cages"),   TEXT("Brick"),  TEXT("Brick"),  { Ruin, Low, Block },      { Crates, Trophy, Crates, Low },    -1,    4, 5, FLinearColor(.26f, .11f, .06f) },
		{ TEXT("Court"),        TEXT("Court"),   nullptr,       TEXT("Black"),  { Gate, Stump, Gate },     { Trophy, Low, Stump, Bowl },       -1,    4, 4, FLinearColor(.09f, .07f, .10f) },
		{ TEXT("Columns"),      TEXT("Columns"), TEXT("Trav"),   TEXT("Marble"), { Pillar, Pillar, Stump }, { Fallen, Stump, Fallen, Block },   -1,    7, 4, FLinearColor(.36f, .24f, .13f) },
		{ TEXT("Chequers"),     TEXT("Steps"),   TEXT("Green"),  TEXT("Marble"), { Stump, Block, God },     { Stump, Bowl, Block, Fallen },     -1,    4, 4, FLinearColor(.13f, .18f, .15f) },
		{ TEXT("Pillar"),       TEXT("Pillar"),  TEXT("Red"),    TEXT("Marble"), { Stump, Ruin, Fallen },   { Fallen, Stump, Ruin, Bowl },      Giant, 3, 4, FLinearColor(.10f, .06f, .08f) },
		{ TEXT("Gold"),         TEXT("Gold"),    TEXT("Black"),  TEXT("Black"),  { God, Pillar, God },      { Bowl, Bust, Stump, Bowl },        -1,    4, 4, FLinearColor(.30f, .17f, .03f) },
		{ TEXT("Terrace"),      TEXT("Terrace"), TEXT("Trav"),   TEXT("Brick"),  { Gate, Block, Ruin },     { Block, Low, Stump, Crates },      -1,    4, 5, FLinearColor(.30f, .17f, .09f) } };
	/** how much room each wants round its middle, metres */
	constexpr float Wide[KindN] = { 2.5f, 3.5f, 7.f, 17.f, 17.f, 6.f, 6.5f, 5.f, 5.f, 5.f, 3.f, 2.f, 3.5f, 3.f, 5.f };
	const TCHAR* const Gods[4] = { TEXT("SM_God_Zeus"), TEXT("SM_God_Neptune"), TEXT("SM_God_Apollo"), TEXT("SM_God_Hermanubis") };
	FString Path(const TCHAR* N) { const FString S(N); const TCHAR* D = S.StartsWith(TEXT("SM_A_")) ? TEXT("Arena") : S.StartsWith(TEXT("SM_U_")) ? TEXT("Under/Meshes") : TEXT("Colosseum/Meshes"); if (S.StartsWith(TEXT("SM_A_"))) D = TEXT("Arena/Meshes"); return FString::Printf(TEXT("/Game/%s/%s.%s"), D, N, N); }
	UMaterialInterface* Mat(const TCHAR* Pre, const TCHAR* N) { return N ? LoadObject<UMaterialInterface>(nullptr, *FString::Printf(TEXT("/Game/Arena/MI_%s_%s.MI_%s_%s"), Pre, N, Pre, N)) : nullptr; }
}
AHeroArena::AHeroArena() { PrimaryActorTick.bCanEverTick = false; RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root")); RootComponent->SetMobility(EComponentMobility::Movable); }
AHeroArena* AHeroArena::Get(UWorld* W, bool bMake) { for (TActorIterator<AHeroArena> I(W); I; ++I) return *I; return bMake ? W->SpawnActor<AHeroArena>() : nullptr; }
const TCHAR* AHeroArena::Name(int32 C) { return L[FMath::Max(C, 0)%Looks].Name; }
FLinearColor AHeroArena::Tint(int32 C) { return L[FMath::Max(C, 0)%Looks].Tint; }
void AHeroArena::Warm()
{
	if (Kept.Num()) return; for (const FLook& l : L) for (UObject* O : { (UObject*)Mat(TEXT("F"), l.Floor), (UObject*)Mat(TEXT("AW"), l.Wall), (UObject*)Mat(TEXT("A"), l.Stone) }) if (O) Kept.AddUnique(O);
	for (const TCHAR* N : { TEXT("SM_Column"), TEXT("SM_U_Drum1"), TEXT("SM_U_Drum2"), TEXT("SM_U_Drum3"), TEXT("SM_A_Rib"), TEXT("SM_A_RibB"), TEXT("SM_A_Gate"), TEXT("SM_A_Wall"), TEXT("SM_A_WallB"), TEXT("SM_A_Block"), TEXT("SM_U_Bust1"), TEXT("SM_U_Bust2"), TEXT("SM_U_Bust3"), TEXT("SM_U_Brazier"), TEXT("SM_U_Coals"), TEXT("SM_U_Crate"), TEXT("SM_U_Trophy"), TEXT("SM_Quad"), Gods[0], Gods[1], Gods[2], Gods[3] }) if (UObject* M = LoadObject<UStaticMesh>(nullptr, *Path(N))) Kept.Add(M); else UE_LOG(LogTemp, Error, TEXT("HERO arena: no %s"), N);
}
/** the floor and the wall of the arena as they stand in the level, and what they wore */
void AHeroArena::Find()
{
	if (bFound) return; bFound = true;
	for (TActorIterator<AActor> I(GetWorld()); I; ++I)
	{
		UStaticMeshComponent* C = *I == this ? nullptr : I->FindComponentByClass<UStaticMeshComponent>(); if (!C || !C->GetStaticMesh()) continue; const FString N = C->GetStaticMesh()->GetName();
		if (N == TEXT("SM_Floor")) { Floor.Add(C); OldFloor = C->GetMaterial(0); } else if (N.StartsWith(TEXT("SM_Rubble")) || N.StartsWith(TEXT("SM_Paving")) || N.StartsWith(TEXT("SM_Pebbles")) || N.StartsWith(TEXT("SM_Stones")) || N.StartsWith(TEXT("SM_Heap"))) Loose.Add(*I);
		else if (N.StartsWith(TEXT("SM_Wall_")) || N.StartsWith(TEXT("SM_Pilaster")) || N.StartsWith(TEXT("SM_Face_"))) for (int32 k = 0; k < C->GetNumMaterials(); k++) if (UMaterialInterface* M = C->GetMaterial(k); M && M->GetName().StartsWith(TEXT("MI_Basalt"))) { Slots.Add({ Wall.Num(), k }); Wall.Add(C); Old.Add(M); }
	}
}
UStaticMeshComponent* AHeroArena::Put(const TCHAR* Mesh, const FTransform& X, UMaterialInterface* Stone, bool bSolid)
{
	UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, *Path(Mesh)); if (!M) return nullptr; UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this); C->SetMobility(EComponentMobility::Movable); C->SetStaticMesh(M); if (Stone) C->SetMaterial(0, Stone); if (bSolid) C->SetCollisionProfileName(TEXT("BlockAll")); C->SetCollisionEnabled(bSolid ? ECollisionEnabled::QueryAndPhysics : ECollisionEnabled::NoCollision); C->SetupAttachment(RootComponent); C->SetWorldTransform(X); C->RegisterComponent(); Pieces.Add(C); return C;
}
/** a hidden box stops bodies; the plan stops spells and tells the bots */
void AHeroArena::Solid(const FTransform& X, const FVector& Half)
{
	UBoxComponent* b = NewObject<UBoxComponent>(this); b->SetMobility(EComponentMobility::Movable); b->SetupAttachment(RootComponent); b->SetWorldTransform(FTransform(X.GetRotation(), X.TransformPositionNoScale(FVector(0, 0, Half.Z)))); b->SetBoxExtent(Half); b->SetCollisionProfileName(TEXT("BlockAll")); b->SetHiddenInGame(true); b->RegisterComponent(); Boxes.Add(b);
}
/** where things stand: always two by two, one across the middle from the other, so neither side has the better half */
TArray<AHeroArena::FThing> AHeroArena::Plan(int32 C) const
{
	TArray<FThing> Out; const FLook& K = L[C%Looks]; const int32 Way = C/Looks; if (Way >= Ways - 1) return Out; FRandomStream R(C*7919 + 13); if (K.Mid >= 0) Out.Add({ K.Mid, FVector::ZeroVector, 0.f, Wide[K.Mid] });
	auto Fits = [&](const FVector& P, float Room) { if (P.Size2D() + Room*100.f > 11200.f || P.Size2D() < 700.f + Room*100.f) return false; for (double s : { -1., 1. }) for (double y : { -320., 0., 320. }) if (FVector::Dist2D(P, FVector(s*1400., y, 0)) < Room*100.f + 420.f) return false; for (const FThing& t : Out) if (FVector::Dist2D(P, t.P) < (Room + t.Room)*100.f + 520.f) return false; return FVector::Dist2D(P, -P) > Room*200.f + 520.f; };
	auto Two = [&](int32 Kind, const FVector& P, float Yaw) { if (!Fits(P, Wide[Kind])) return false; Out.Add({ Kind, P, Yaw, Wide[Kind] }); Out.Add({ Kind, FVector(-P.X, -P.Y, 0), Yaw + 180.f, Wide[Kind] }); return true; };
	const int32 Form = Way%5; const float Turn = R.FRandRange(0.f, 180.f), Rad = R.FRandRange(27.f, 38.f)*100.f; int32 n = 0;
	for (int32 i = 0; i < 40 && n < K.Pairs; i++)
	{
		const int32 Kind = K.Big[(n + Way)%3]; FVector P; float Yaw = 0.f;
		if (Form == 0) { const float a = FMath::DegreesToRadians(Turn + 180.f*n/K.Pairs + (i > K.Pairs*2 ? R.FRandRange(-40.f, 40.f) : 0.f)); const float r = Rad + (i > K.Pairs ? 1100.f*(i - K.Pairs)*.4f : 0.f); P = FVector(FMath::Cos(a)*r, FMath::Sin(a)*r, 0); Yaw = FMath::RadiansToDegrees(a) + 90.f; }        // a ring
		else if (Form == 1) { const float x = (i%8 - 3.5f)*2100.f, y = 2300.f + 1500.f*(i/8); P = FVector(x, y, 0); Yaw = 0.f; }        // an avenue down the middle
		else if (Form == 2) { const float a = FMath::DegreesToRadians(Turn + 137.5f*i), r = 2400.f + 620.f*i; P = FVector(FMath::Cos(a)*r, FMath::Sin(a)*r, 0); Yaw = FMath::RadiansToDegrees(a); }        // wound out like a shell
		else if (Form == 3) { const float a = FMath::DegreesToRadians(45.f + 90.f*(i%2) + (i > 9 ? R.FRandRange(-25.f, 25.f) : 0.f)), r = 2300.f + 1900.f*(i/2%5); P = FVector(FMath::Cos(a)*r, FMath::Sin(a)*r, 0); Yaw = FMath::RadiansToDegrees(a) + 90.f; }        // a cross
		else { const float a = R.FRandRange(0.f, 2.f*PI), r = FMath::Sqrt(R.FRandRange(.05f, .72f))*11000.f; P = FVector(FMath::Cos(a)*r, FMath::Sin(a)*r, 0); Yaw = R.RandRange(0, 11)*30.f; }        // as they fell
		if (Two(Kind, P, Yaw)) n++;
	}
	n = 0; for (int32 i = 0; i < 90 && n < K.Rest; i++) { const float a = R.FRandRange(0.f, 2.f*PI), r = FMath::Sqrt(R.FRandRange(.02f, .90f))*11000.f; if (Two(K.Small[n%4], FVector(FMath::Cos(a)*r, FMath::Sin(a)*r, 0), R.RandRange(0, 23)*15.f)) n++; }
	return Out;
}
void AHeroArena::Stand(const FThing& T, int32 Look, FRandomStream& R)
{
	UMaterialInterface* St = Mat(TEXT("A"), L[Look].Stone); const FTransform B(FRotator(0, T.Yaw, 0), FVector(T.P.X, T.P.Y, 0)); auto At = [&](const FVector& P, const FRotator& Q, double S) { return FTransform(FQuat(FRotator(0, T.Yaw, 0))*FQuat(Q), B.TransformPosition(P), FVector(S)); }; TArray<FBarrow::FPost>& Ps = FBarrow::Posts;
	auto Post = [&](double x, double y, double hx, double hy, double h, bool bBox = true) { const FVector P = B.TransformPosition(FVector(x, y, 0)); Ps.Add({ P, float(hx), float(hy), T.Yaw, float(h) }); if (bBox) Solid(FTransform(FRotator(0, T.Yaw, 0), P), FVector(hx, hy, h*.5)); };
	switch (T.Kind)
	{
	case Pillar: Put(TEXT("SM_Column"), At(FVector(0, 0, -4), FRotator::ZeroRotator, 1.75), Look == 7 || Look == 0 ? nullptr : St); Post(0, 0, 140, 140, 1560); break;
	case Giant: Put(TEXT("SM_Column"), At(FVector(0, 0, -6), FRotator::ZeroRotator, 3.6), nullptr); Post(0, 0, 290, 290, 3200); break;
	case Stump: { const int32 k = R.RandRange(1, 3); const double s = 2.3; Put(*FString::Printf(TEXT("SM_U_Drum%d"), k), At(FVector::ZeroVector, FRotator(0, R.FRandRange(0.f, 90.f), 0), s), St); Post(0, 0, 235, 235, (k == 1 ? 215 : k == 2 ? 265 : 180)*s); break; }
	case Fallen: Put(TEXT("SM_Column"), At(FVector(-760, 0, 128), FRotator(-90, 0, 0), 1.7), Look == 7 ? nullptr : St); Post(0, 0, 765, 130, 268); break;
	case Rib: case RibB: Put(T.Kind == Rib ? TEXT("SM_A_Rib") : TEXT("SM_A_RibB"), B, St, true); for (double s : { -1., 1. }) Post(s*1390., 0, 150, 150, 480, false); break;
	case Gate: Put(TEXT("SM_A_Gate"), B, St, true); for (double s : { -1., 1. }) Post(s*450., 0, 55, 130, 1150, false); break;
	case Ruin: Put(TEXT("SM_A_Wall"), B, St, true); Post(0, 0, 550, 112, 330, false); break;
	case Low: Put(TEXT("SM_A_WallB"), B, St, true); Post(0, 0, 412, 122, 355, false); break;
	case Block: Put(TEXT("SM_A_Block"), B, St, true); Post(0, 0, 352, 352, 275, false); break;
	case God: Put(TEXT("SM_A_Block"), B, St, true); Post(0, 0, 352, 352, 275, false); Put(Gods[R.RandRange(0, 3)], At(FVector(0, 0, 268), FRotator(0, 180, 0), .8), nullptr); Solid(FTransform(FVector(T.P.X, T.P.Y, 270)), FVector(130, 130, 420)); break;
	case Bust: Put(*FString::Printf(TEXT("SM_U_Bust%d"), R.RandRange(1, 3)), At(FVector::ZeroVector, FRotator::ZeroRotator, 2.1), nullptr); Post(0, 0, 200, 135, 900); break;
	case Bowl: Put(TEXT("SM_U_Brazier"), At(FVector::ZeroVector, FRotator::ZeroRotator, 1.25), nullptr); Put(TEXT("SM_U_Coals"), At(FVector::ZeroVector, FRotator::ZeroRotator, 1.25), nullptr); if (UStaticMeshComponent* F = Put(TEXT("SM_Quad"), At(FVector(0, 0, 500), FRotator::ZeroRotator, 1.), LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Under/Materials/MI_UFlameGreat.MI_UFlameGreat")))) { F->SetCastShadow(false); F->SetBoundsScale(8.f); } Post(0, 0, 110, 110, 380); break;
	case Crates: { const double s = 1.05; Put(TEXT("SM_U_Crate"), At(FVector(-150, 0, 0), FRotator(0, 4, 0), s), nullptr); Put(TEXT("SM_U_Crate"), At(FVector(150, 40, 0), FRotator(0, -9, 0), s), nullptr); Put(TEXT("SM_U_Crate"), At(FVector(-30, 15, 250), FRotator(0, 17, 0), s), nullptr); Post(0, 20, 292, 160, 250); Solid(FTransform(FRotator(0, T.Yaw, 0), B.TransformPosition(FVector(-30, 15, 250))), FVector(135, 135, 125)); break; }
	case Trophy: Put(TEXT("SM_U_Trophy"), At(FVector::ZeroVector, FRotator::ZeroRotator, 1.6), nullptr); Post(0, 0, 120, 85, 650); break;
	}
}
void AHeroArena::Show(int32 C)
{
	if (C == Now) return; const double T0 = FPlatformTime::Seconds(); Find(); Warm(); Now = C; for (auto& P : Pieces) if (P) P->DestroyComponent(); Pieces.Reset(); for (auto& P : Boxes) if (P) P->DestroyComponent(); Boxes.Reset(); FBarrow::Posts.Reset(); const bool b = C >= 0; const int32 Look = b ? C%Looks : 0;
	UMaterialInterface* F = b ? Mat(TEXT("F"), L[Look].Floor) : nullptr; for (auto& c : Floor) if (c) c->SetMaterial(0, F ? F : OldFloor.Get()); for (auto& A : Loose) if (A) { A->SetActorHiddenInGame(b); A->SetActorEnableCollision(!b); } UMaterialInterface* Wm = b ? Mat(TEXT("AW"), L[Look].Wall) : nullptr; for (int32 i = 0; i < Wall.Num(); i++) if (Wall[i]) Wall[i]->SetMaterial(Slots[i].Value, Wm ? Wm : Old[i].Get());
	if (b) { FRandomStream R(C*31 + 5); for (const FThing& T : Plan(C)) Stand(T, Look, R); } FBarrow::Flatten(b); UE_LOG(LogTemp, Display, TEXT("HERO arena: %d %s, %d things, %d posts, floor %d, wall %d, %.0f ms"), C, b ? Name(C) : TEXT("off"), Pieces.Num(), FBarrow::Posts.Num(), Floor.Num(), Wall.Num(), (FPlatformTime::Seconds() - T0)*1000.);
}
