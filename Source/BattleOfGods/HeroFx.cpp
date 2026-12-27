#include "HeroFx.h"
#include "HeroMap.h"
#include "HeroCharacter.h"
#include "AssetRegistry/AssetRegistryModule.h"
#include "Components/AudioComponent.h"
#include "Engine/AssetManager.h"
#include "Engine/StreamableManager.h"
#include "Components/PointLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Kismet/GameplayStatics.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "ProfilingDebugging/CsvProfiler.h"
#include "Sound/SoundAttenuation.h"
#include "Sound/SoundBase.h"
CSV_DECLARE_CATEGORY_EXTERN(Hero);

namespace
{
	float Sm(float A, float B, float X) { const float T = FMath::Clamp((X - A)/(B - A), 0.f, 1.f); return T*T*(3.f - 2.f*T); }
	float Out(float t, float k = 3.f) { return 1.f - FMath::Pow(1.f - FMath::Clamp(t, 0.f, 1.f), k); }        // fast at once, then easing to a stop: the dash's own timing
	const TCHAR* PieceName[PieceN] = { TEXT("Rock1"), TEXT("Rock2"), TEXT("Rock3"), TEXT("Slab1"), TEXT("Slab2"), TEXT("Slab3"), TEXT("Ice1"), TEXT("Ice2"), TEXT("Ice3"), TEXT("IceShard"), TEXT("Fist"), TEXT("Lance"), TEXT("Eye"), TEXT("Ball"), TEXT("Tube"), TEXT("BowLimb"), TEXT("BowSun"), TEXT("GodArrow"), TEXT("Bit1"), TEXT("Bit2"), TEXT("Bit3"), TEXT("Bit4"), TEXT("Bit5"), TEXT("Bit6"), TEXT("Bit7"), TEXT("Bit8"), TEXT("Shield"), TEXT("Shield"), TEXT("Sword"), TEXT("Wheel"), TEXT("Chariot"), TEXT("Horse"), TEXT("SnakeBody"), TEXT("SnakeHead"), TEXT("SnakeJaw"), TEXT("Wave"), TEXT("HandR"), TEXT("HandL"), TEXT("StatueBody"), TEXT("StatueArm"), TEXT("Spear") };
	void Frame(const FVector& Ax, FVector& X, FVector& Y) { X = FMath::Abs(Ax.Z) > .9 ? FVector(1, 0, 0) : (FVector::UpVector ^ Ax).GetSafeNormal(); Y = (Ax ^ X).GetSafeNormal(); X = (Y ^ Ax).GetSafeNormal(); }
}
FLinearColor AHeroFx::Tint(uint8 P) { static const FLinearColor C[11] = { { 1.f, .60f, .20f }, { 1.f, .36f, .08f }, { .45f, .78f, 1.f }, { .40f, .62f, 1.f }, { 1.f, .72f, .45f }, { 1.f, .84f, .58f }, { .30f, 1.f, .75f }, { .35f, .62f, 1.f }, { 1.f, .78f, .5f }, { 1.f, .2f, .1f }, { .62f, .60f, .66f } }; return C[FMath::Min<int32>(P, 10)]; }

AHeroFx::AHeroFx()
{
	PrimaryActorTick.bCanEverTick = false; RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root")); static const TCHAR* N[4] = { TEXT("Floor"), TEXT("Smoke"), TEXT("Fire"), TEXT("Silk") };
	for (int i = 0; i < 4; i++) { UHeroSheet* S = CreateDefaultSubobject<UHeroSheet>(N[i]); S->SetupAttachment(RootComponent); S->SetCastShadow(false); S->SetCollisionEnabled(ECollisionEnabled::NoCollision); S->bNeverHidden = true; S->SetTranslucentSortPriority(i + 1); Sheet.Add(S); }
	for (int i = 0; i < 8; i++) { UPointLightComponent* L = CreateDefaultSubobject<UPointLightComponent>(*FString::Printf(TEXT("Lamp%d"), i)); L->SetupAttachment(RootComponent); L->SetCastShadows(false); L->SetIntensityUnits(ELightUnits::Candelas); L->SetIntensity(0.f); L->SetAttenuationRadius(900.f); Lamps.Add(L); }
}
AHeroFx* AHeroFx::Get(UWorld* W) { if (!W) return nullptr; for (TActorIterator<AHeroFx> I(W); I; ++I) return *I; return W->SpawnActor<AHeroFx>(); }
void AHeroFx::BeginPlay()
{
	Super::BeginPlay(); Fetch(); auto M = [](const TCHAR* N) { return LoadObject<UMaterialInterface>(nullptr, *FString::Printf(TEXT("/Game/Colosseum/Materials/%s.%s"), N, N)); }; for (const TCHAR* N : { TEXT("M_FxGround"), TEXT("M_FxPuff"), TEXT("M_FxFire"), TEXT("M_FxSilk") }) Mats.Add(M(N)); RockM = M(TEXT("M_FxRock")); IceM = M(TEXT("M_FxIce")); GodM = M(TEXT("M_FxGod")); SpiritM = M(TEXT("M_FxSpirit")); SteelM = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Characters/Hero/MI_HeroShield.MI_HeroShield")); IrisM = M(TEXT("M_FxIris")); ShellM = M(TEXT("M_FxShell")); HorseM = M(TEXT("M_FxHorse")); WaveMat = M(TEXT("M_FxWave"));
	for (const TCHAR* N : PieceName) Meshes.Add(LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("/Game/Colosseum/Meshes/SM_%s.SM_%s"), N, N))); Range = LoadObject<USoundAttenuation>(nullptr, TEXT("/Game/Casts/ATT_Cast.ATT_Cast")); for (UMaterialInterface* X : Mats) if (!X) Missing++; for (UStaticMesh* X : Meshes) if (!X) Missing++;
	Bits.Reserve(900);
}
FString AHeroFx::Report() const { int32 S = 0; for (const FFxSolid& X : Solids) S += X.bOn; int32 T = 0; for (const FFxTrail& X : Trails) T += X.bUsed; return FString::Printf(TEXT("bits %d trails %d swirls %d solids %d/%d missing %d"), Bits.Num(), T, Swirls.Num(), S, Solids.Num(), Missing); }

// ---------------------------------------------------------------- parts
FFxBit& AHeroFx::Bit(uint8 K, uint8 Pal, const FVector& P, const FVector& V, float Life, float S0, float S1) { if (Bits.Num() > 1400) Bits.RemoveAtSwap(R.RandRange(0, 200)); FFxBit& B = Bits.AddDefaulted_GetRef(); B.Kind = K; B.Pal = Pal; B.P = P; B.V = V; B.Life = Life; B.S0 = S0; B.S1 = S1; B.Seed = R.FRand(); B.Turn = R.FRand()*6.28f; return B; }
void AHeroFx::Sparks(const FVector& P, const FVector& Way, int32 N, float Speed, float Wide, uint8 Pal, float Size, float Life) { for (int i = 0; i < N; i++) { const FVector J(R.FRandRange(-1.f, 1.f), R.FRandRange(-1.f, 1.f), R.FRandRange(-.6f, 1.f)); FFxBit& B = Bit(0, Pal, P + J*6.f*Size, Way*double(Speed)*R.FRandRange(.25f, 1.f) + J*Wide, Life*R.FRandRange(.5f, 1.3f), R.FRandRange(1.1f, 3.f)*Size, 0); B.Drag = 3.2f; B.Lift = -340.f; } }
void AHeroFx::Dust(const FVector& P, float Rad, int32 N, float Speed, float Size, uint8 Pal, float Life, float Up)
{
	for (int i = 0; i < N; i++) { const float a = (i + R.FRand()*.8f)/N*2.f*PI; const FVector D(FMath::Cos(a), FMath::Sin(a), 0); FFxBit& B = Bit(2, Pal, P + D*Rad*R.FRandRange(.6f, 1.05f) + FVector(0, 0, Size*.30f), D*Speed*R.FRandRange(.6f, 1.25f) + FVector(0, 0, Up*R.FRandRange(.3f, 1.4f)), Life*R.FRandRange(.7f, 1.35f), Size*R.FRandRange(.35f, .6f), Size*R.FRandRange(1.1f, 1.8f)); B.Drag = 3.4f; B.Lift = 16.f; B.TurnV = R.FRandRange(-.5f, .5f); B.F0 = R.FRandRange(0.f, 14.f); B.F1 = B.F0 + 34.f; B.Var = R.RandRange(0, 1); B.Fade = .35f; }
}
void AHeroFx::Fire(const FVector& P, float Size, float Life, uint8 Pal)
{
	FFxBit& B = Bit(1, Pal, P, FVector(0, 0, Size*.25f), Life, Size*.75f, Size*1.55f); B.Var = 2; B.F0 = 1.f; B.F1 = 46.f; B.Turn = R.FRandRange(-.5f, .5f); B.Drag = 1.5f; B.Fade = .75f; for (int i = 0; i < 7; i++) { const float a = i/7.f*6.28f + R.FRand(); const FVector D(FMath::Cos(a), FMath::Sin(a), R.FRandRange(.05f, .8f)); FFxBit& b = Bit(1, Pal, P + D*Size*.18f, D*Size*2.6f, Life*R.FRandRange(.55f, .95f), Size*.24f, Size*R.FRandRange(.5f, .8f)); b.Var = R.RandRange(0, 1); b.F1 = 36.f; b.Drag = 4.2f; b.bAlong = true; b.Lift = 120.f; }
}
int32 AHeroFx::Trail(uint8 Pal, float Size, float Life, int32 Rich, const FVector& P, const FVector& Fwd) { int32 i = Trails.IndexOfByPredicate([](const FFxTrail& T) { return !T.bUsed; }); if (i < 0) i = Trails.AddDefaulted(); FFxTrail& T = Trails[i]; T = FFxTrail(); T.bUsed = T.bGo = true; T.Pal = Pal; T.Size = Size; T.Life = Life; T.Rich = Rich; T.Spin = R.FRand()*6.28f; T.Seed = R.FRand()*40.f; T.Head = P; T.Fwd = Fwd.GetSafeNormal(1e-4, FVector::ForwardVector); T.Path.Add({ P, T.Fwd, Clock, 0.f }); return i; }
void AHeroFx::Follow(int32 Id, const FVector& P)
{
	if (!Trails.IsValidIndex(Id) || !Trails[Id].bGo) return; FFxTrail& T = Trails[Id]; T.Head = P; const float Step = FMath::Max(7.f, 13.f*T.Size); const FFxTrail::FPt L = T.Path.Num() ? T.Path.Last() : FFxTrail::FPt{ P, T.Fwd, Clock, 0.f }; const float D = float(FVector::Dist(L.P, P)); const int32 n = FMath::Min(FMath::FloorToInt(D/Step), 60); if (n < 1) return; const FVector Dn = (P - L.P)/D; T.Fwd = Dn; const float St = D/Step > 60 ? D/60.f : Step;
	for (int i = 1; i <= n; i++) { const float t = i*St/D; T.Path.Add({ FMath::Lerp(L.P, P, t), Dn, FMath::Lerp(L.T, Clock, t), L.S + i*St }); }
}
void AHeroFx::End(int32 Id) { if (Trails.IsValidIndex(Id) && Trails[Id].bGo) { Trails[Id].bGo = false; Trails[Id].EndT = Clock; } }
FFxSwirl& AHeroFx::Swirl(uint8 Pal, const FVector& C, float R0, float R1, float H0, float H1, float Life, int32 N, float Turns, float Wide, const FVector& Ax) { FFxSwirl& S = Swirls.AddDefaulted_GetRef(); S.Pal = Pal; S.C = C; S.Ax = Ax.GetSafeNormal(); S.R0 = R0; S.R1 = R1; S.H0 = H0; S.H1 = H1; S.Life = Life; S.N = N; S.Turns = Turns; S.Wide = Wide; S.Seed = R.FRand()*50.f; return S; }
void AHeroFx::Bloom(uint8 Pal, const FVector& C, float Rad, float Life, int32 N, float Wide, float Up, float Curl, const FVector& Ax, float Cone) { FFxBloom& B = Blooms.AddDefaulted_GetRef(); B.Pal = Pal; B.C = C; B.R = Rad; B.Life = Life; B.N = N; B.Wide = Wide; B.Up = Up; B.Curl = Curl; B.Ax = Ax.GetSafeNormal(); B.Cone = Cone; B.Seed = R.FRand()*50.f; }
int32 AHeroFx::Mark(uint8 K, uint8 Pal, const FVector& P, float Rad, float Life, float In) { FFxMark& M = Marks.AddDefaulted_GetRef(); M.Kind = K; M.Pal = Pal; M.P = FVector(P.X, P.Y, FBarrow::Ground(P, Ground)); M.R = Rad; M.N = FBarrow::bOn ? FBarrow::Normal(P) : FVector::UpVector; M.Life = Life; M.In = In; M.Yaw = R.FRand()*6.28f; M.Seed = R.FRand(); M.Id = NextMark++; return M.Id; }
int32 AHeroFx::Sigil(uint8 K, uint8 Pal, const FVector& P, const FVector& N, float Rad, float Life, float In) { const int32 Id = Mark(K, Pal, P, Rad, Life, In); FFxMark& M = Marks.Last(); M.P = P; M.bFree = true; Frame(N, M.X, M.Y); return Id; }
FFxMark* AHeroFx::MarkAt(int32 Id) { return Marks.FindByPredicate([Id](const FFxMark& M) { return M.Id == Id; }); }
void AHeroFx::Wipe(int32 Id, float Over) { if (FFxMark* M = MarkAt(Id)) { M->bHold = false; const bool bZ = M->Kind == GTarget || (M->Kind >= GSigil && M->Kind != GFoot); if (M->Kind >= GSigil && M->Fill < 0.f) M->Fill = FMath::Min(M->Age/FMath::Max(M->In, .01f), 1.f); M->Life = bZ ? Over : M->Age + Over; if (bZ) M->Age = 0.f; } }
void AHeroFx::Zap(const FVector& A, const FVector& B, float Wide, float Life, uint8 Pal, int32 Forks, float Jag)
{
	// split and shove the middle, again and again: the way real lightning is drawn
	auto Make = [&](const FVector& a, const FVector& b, float J, int32 Deep) { TArray<FVector> P = { a, b }; float Of = float((b - a).Size())*J; for (int k = 0; k < Deep; k++) { TArray<FVector> N; for (int i = 0; i + 1 < P.Num(); i++) { N.Add(P[i]); const FVector D = (P[i + 1] - P[i]).GetSafeNormal(); FVector X, Y; Frame(D, X, Y); const float g = R.FRand()*6.28f; N.Add((P[i] + P[i + 1])*.5 + (X*FMath::Cos(g) + Y*FMath::Sin(g))*Of*R.FRandRange(.4f, 1.f)); } N.Add(P.Last()); P = MoveTemp(N); Of *= .52f; } return P; };
	FFxZap Z; Z.P = Make(A, B, Jag, 5); Z.Wide = Wide; Z.Life = Life; Z.Pal = Pal; Z.Seed = R.FRand(); const TArray<FVector> Main = Z.P; Zaps.Add(Z); const float Ln = float((B - A).Size()); for (int f = 0; f < Forks; f++) { const int32 i = R.RandRange(3, Main.Num() - 5); const FVector D = ((Main[i + 1] - Main[i]).GetSafeNormal() + R.VRand()*.9).GetSafeNormal(); FFxZap F; F.P = Make(Main[i], Main[i] + D*Ln*R.FRandRange(.10f, .28f), .16f, 4); F.Wide = Wide*.42f; F.Life = Life*.7f; F.Pal = Pal; F.Seed = R.FRand(); Zaps.Add(F); }
}
int32 AHeroFx::Make(uint8 Mesh)
{
	const int32 i = Solids.AddDefaulted(); FFxSolid& S = Solids[i]; S.Mesh = Mesh; UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this); C->SetupAttachment(RootComponent); C->SetUsingAbsoluteLocation(true); C->SetUsingAbsoluteRotation(true); C->SetUsingAbsoluteScale(true); C->SetStaticMesh(Meshes[Mesh]); C->SetCollisionEnabled(ECollisionEnabled::NoCollision); C->SetGenerateOverlapEvents(false); C->BoundsScale = 1.3f; const bool bShell = Mesh == Ball || Mesh == Tube, bStoneM = (Mesh >= SnakeBody && Mesh <= SnakeJaw) || Mesh == HandR || Mesh == HandL, bLit = Mesh <= IceShard || bStoneM || Mesh == StatueBody || Mesh == StatueArm; if (Mesh >= BowLimb) { C->SetRenderCustomDepth(true); C->SetCustomDepthStencilValue(2); } C->SetCastShadow(bLit); if (bLit) { C->SetRenderCustomDepth(true); C->SetCustomDepthStencilValue(2); } if (bShell) C->SetTranslucentSortPriority(2); C->RegisterComponent(); Bodies.Add(C); S.C = C;
	UMaterialInterface* M = bShell ? ShellM : Mesh <= Slab3 || bStoneM ? RockM : Mesh == EPiece::Horse ? HorseM : Mesh == EPiece::WaveM ? WaveMat : Mesh <= IceShard ? IceM : Mesh == EPiece::Fist || Mesh == Ghost ? SpiritM : Mesh >= Bit1 && Mesh <= Bit8 ? SteelM : GodM; if (M) { S.M = UMaterialInstanceDynamic::Create(M, this); Mids.Add(S.M); for (int k = 0; k < FMath::Max(1, C->GetNumMaterials()); k++) C->SetMaterial(k, S.M); if (Mesh == EPiece::Eye) for (int k = 0; k < C->GetNumMaterials(); k++) { const FName N = C->GetMaterialSlotNames()[k]; if (N == "Iris") { UMaterialInstanceDynamic* X = UMaterialInstanceDynamic::Create(IrisM, this); Mids.Add(X); C->SetMaterial(k, X); } else if (N == "White") { UMaterialInstanceDynamic* X = UMaterialInstanceDynamic::Create(GodM, this); X->SetScalarParameterValue(TEXT("Pal"), PalLight); Mids.Add(X); C->SetMaterial(k, X); } } } S.C->SetVisibility(false); return i;
}
// loose stone and ice lie ready before the first fight, a few made each frame: a wall, a quake and a shield bursting at once then cost nothing extra
void AHeroFx::Stock()
{
	struct FNeed { uint8 M; int32 N; }; static const FNeed L[] = { { Rock1, 90 }, { Rock2, 80 }, { Rock3, 80 }, { Slab1, 45 }, { Slab2, 45 }, { Slab3, 40 }, { Ice1, 24 }, { Ice2, 20 }, { Ice3, 24 }, { IceShard, 40 }, { SnakeBody, 15 }, { Ball, 6 }, { Tube, 4 }, { BowLimb, 6 }, { HeroSpear, 8 } };
	for (int k = 0; k < 4 && StockAt < int32(UE_ARRAY_COUNT(L)); k++) { int32 n = 0; for (const FFxSolid& S : Solids) n += S.Mesh == L[StockAt].M; if (n >= L[StockAt].N) StockAt++; else Make(L[StockAt].M); }
}
int32 AHeroFx::Solid(uint8 Mesh, uint8 Pal, const FVector& P, const FVector& Scale, float Life, int32 Mode)
{
	int32 i = Solids.IndexOfByPredicate([Mesh](const FFxSolid& S) { return !S.bOn && S.Mesh == Mesh; });
	if (i < 0)
	{
		i = Make(Mesh);
	}
	FFxSolid& S = Solids[i]; UStaticMeshComponent* C = S.C; UMaterialInstanceDynamic* M = S.M; S = FFxSolid(); S.C = C; S.M = M; S.Mesh = Mesh; S.Pal = Pal; S.bOn = true; S.P = P; S.S0 = S.S1 = Scale; S.Life = Life; S.Mode = Mode; S.Seed = R.FRand(); S.Q = FQuat(FVector::UpVector, R.FRand()*6.28f); if (M) { M->SetScalarParameterValue(TEXT("Pal"), Pal == PalStone ? PalFire : Pal); M->SetScalarParameterValue(TEXT("Seed"), S.Seed*9.f); M->SetScalarParameterValue(TEXT("T"), 0.f); M->SetScalarParameterValue(TEXT("Heat"), 0.f); M->SetScalarParameterValue(TEXT("Flash"), 0.f); M->SetScalarParameterValue(TEXT("Gain"), 1.f); } C->SetVisibility(false); return i;
}
void AHeroFx::Drop(int32 i) { if (Solids.IsValidIndex(i) && Solids[i].bOn) { Solids[i].bOn = false; Solids[i].C->SetVisibility(false); } }
int32 AHeroFx::Shell(uint8 Mesh, uint8 Pal, const FVector& P, const FVector& S0, const FVector& S1, float Life, float Kind) { const int32 i = Solid(Mesh, Pal, P, S0, Life, 4); FFxSolid& S = Solids[i]; S.S1 = S1; S.Q = FQuat::Identity; if (S.M) { S.M->SetScalarParameterValue(TEXT("Kind"), Kind); S.M->SetScalarParameterValue(TEXT("In"), 1.f); S.M->SetScalarParameterValue(TEXT("Lit"), 0.f); S.M->SetScalarParameterValue(TEXT("HitT"), 0.f); S.M->SetScalarParameterValue(TEXT("Len"), float(S1.Z)/100.f); } return i; }
void AHeroFx::Lamp(const FVector& P, uint8 Pal, float Power, float Life, float Reach) { UPointLightComponent* L = Lamps[NextLamp]; LampS[NextLamp] = { 0.f, Life, Power }; NextLamp = (NextLamp + 1)%8; L->SetWorldLocation(P); L->SetLightColor(Tint(Pal)); L->SetAttenuationRadius(Reach); L->SetIntensity(Power); }
void AHeroFx::Shake(const FVector& P, float Amt, float Reach) { for (TActorIterator<AHeroCharacter> I(GetWorld()); I; ++I) if (I->Here()) { const float D = float(FVector::Dist(I->GetActorLocation(), P)); I->Jolt(FMath::Pow(FMath::Min(Amt, 1.f), .7f)*AHeroCharacter::MostShake*(1.f - Sm(Reach*.35f, Reach, D))); } }
// every sound and picture is brought in quietly at the start, so nothing is ever read from the disk in the middle of a fight
void AHeroFx::Fetch()
{
	IAssetRegistry& Reg = FModuleManager::LoadModuleChecked<FAssetRegistryModule>(TEXT("AssetRegistry")).Get(); const TArray<FString> At = { TEXT("/Game/Casts"), TEXT("/Game/Under/Sound"), TEXT("/Game/UI"), TEXT("/Game/Colosseum/Sound"), TEXT("/Game/Barrow/Sound") }; Reg.ScanPathsSynchronous(At); TArray<FAssetData> L; for (const FString& D : At) Reg.GetAssetsByPath(FName(*D), L, true); TArray<FSoftObjectPath> P; for (const FAssetData& A : L) P.Add(A.GetSoftObjectPath()); if (!P.Num()) return;
	Held = UAssetManager::GetStreamableManager().RequestAsyncLoad(P, FStreamableDelegate::CreateWeakLambda(this, [this, P] { for (const FSoftObjectPath& A : P) if (A.GetLongPackageName().StartsWith(TEXT("/Game/Casts/"))) if (USoundBase* S = Cast<USoundBase>(A.ResolveObject())) Sounds.Add(FName(*A.GetAssetName()), S); bAll = Sounds.Num() > 0; UE_LOG(LogTemp, Display, TEXT("HERO fetched %d things, %d sounds"), P.Num(), Sounds.Num()); }));
}
UAudioComponent* AHeroFx::Say(const TCHAR* Name, const FVector& P, float Vol, float Pitch, USceneComponent* On, float Wait)
{
	// a heap of falling stones is one rumble, not eighty clicks: small sounds of the same kind keep a little apart
	if (!On) { static const TMap<FName, float> Apart = { { TEXT("RockLand"), .085f }, { TEXT("PrintStep"), .07f }, { TEXT("RockHit"), .05f }, { TEXT("WallSlab"), .05f }, { TEXT("WallFall"), .12f }, { TEXT("WallHit"), .06f } }; if (const float* Ap = Apart.Find(Name)) { static TMap<FName, double> Lt; double& l = Lt.FindOrAdd(Name, -9.); const double N = GetWorld()->GetTimeSeconds() + Wait; if (N >= l && N - l < *Ap) return nullptr; l = N; } }
	// up to three takes of each sound; never the same one twice running
	TArray<USoundBase*, TInlineAllocator<4>> L; for (int k = 0; k < 4; k++) { const FString N = k ? FString::Printf(TEXT("S_%s_%d"), Name, k) : FString::Printf(TEXT("S_%s"), Name); const FName K(*N); TObjectPtr<USoundBase>* F = Sounds.Find(K); if (!F && bAll) continue; if (!F) { F = &Sounds.Add(K, LoadObject<USoundBase>(nullptr, *FString::Printf(TEXT("/Game/Casts/%s.%s"), *N, *N), nullptr, LOAD_NoWarn | LOAD_Quiet)); } if (*F) L.Add(F->Get()); }
	if (!L.Num()) { static TSet<FName> Told; if (!Told.Contains(Name)) { Told.Add(Name); UE_LOG(LogTemp, Display, TEXT("HERO no sound %s"), Name); } return nullptr; } int32& La = LastSay.FindOrAdd(Name, -1); int32 i = R.RandRange(0, L.Num() - 1); if (i == La) i = (i + 1)%L.Num(); La = i; const float Pi = Pitch*R.FRandRange(.97f, 1.03f);
	static const bool bNote = FString(FCommandLine::Get()).Contains(TEXT("FilmFps=")); if (bNote) UE_LOG(LogTemp, Display, TEXT("HERO heard %s %.3f vol %.2f pitch %.3f far %.0f wait %.2f"), *L[i]->GetName(), GetWorld()->GetTimeSeconds(), Vol, Pi, FVector::Dist(Eye, P), Wait);
	if (On) return UGameplayStatics::SpawnSoundAttached(L[i], On, NAME_None, FVector::ZeroVector, EAttachLocation::KeepRelativeOffset, true, Vol, Pi, Wait, Range); return UGameplayStatics::SpawnSoundAtLocation(this, L[i], P, FRotator::ZeroRotator, Vol, Pi, Wait, Range);
}

// ---------------------------------------------------------------- drawing
FSheetData& AHeroFx::On(int32 i) { if (!Q[i]) { Q[i] = Sheet[i]->Fresh(); Q[i]->Clear(); } return *Q[i]; }
void AHeroFx::Strip(const TArray<FVector>& P, const TArray<float>& W, const TArray<FLinearColor>& Cl, const TArray<float>& U, float Alpha, const TArray<FVector>* Lie)
{
	const int32 n = P.Num(); if (n < 2) return; FSheetData& q = On(3); const int32 B = q.More(n*2); FVector Ls = FVector::ZeroVector;
	for (int32 i = 0; i < n; i++) { const FVector T = (P[FMath::Min(i + 1, n - 1)] - P[FMath::Max(i - 1, 0)]).GetSafeNormal(), E = (Eye - P[i]).GetSafeNormal(); FVector S = (T ^ E).GetSafeNormal(1e-4, Ls); if (Lie) { const FVector l = (*Lie)[i]; S = (S*(.55f*float(S|l)) + l).GetSafeNormal(); } else if ((S|Ls) < 0) S = -S; Ls = S; const FColor c = Cl[i].ToFColor(false); for (int k = 0; k < 2; k++) q.Put(B + i*2 + k, P[i] + S*(k ? W[i] : -W[i]), E, FVector2f(U[i], float(k)), FVector2f(Alpha, 0), c); }
	for (int32 i = 0; i < n - 1; i++) { const int32 a = B + i*2; q.Quad(a, a + 1, a + 2, a + 3); }
}
/** feels the floor under a mark. Where it goes on without a break, up or down, the mark goes with it; behind a wall or past an edge it stays as high as where it left off */
void AHeroFx::Lay(FFxMark& M, const FVector& X, const FVector& Y, float Rad)
{
	constexpr int32 n = LayN + 1; const float Cell = 2.f*Rad/LayN, Most = 28.f + Cell*.95f; M.LaidAt = M.P; float h[n*n]; bool b[n*n] = {}; M.H.SetNumUninitialized(n*n); const double z = M.P.Z;
	for (int j = 0; j < n; j++) for (int i = 0; i < n; i++) { const FVector p = M.P + X*double(i*Cell - Rad) + Y*double(j*Cell - Rad); float g = float(FBarrow::Ground(p, Ground) - z); const float q = FMath::Min(Cell*.30f, 24.f); for (const FVector& o : { X*double(q), X*double(-q), Y*double(q), Y*double(-q) }) { const float k = float(FBarrow::Ground(p + o, Ground) - z); if (k > g && k - g < 45.f) g = k; } h[j*n + i] = g; }
	TArray<int32, TInlineAllocator<n*n>> Todo_; const int32 m = (n*n)/2; h[m] = FMath::Clamp(h[m], -5.f, 40.f); b[m] = true; Todo_.Add(m); auto Side_ = [&](int32 k, auto Fn) { const int32 i = k%n, j = k/n; if (i > 0) Fn(k - 1); if (i < n - 1) Fn(k + 1); if (j > 0) Fn(k - n); if (j < n - 1) Fn(k + n); };
	for (int32 a = 0; a < Todo_.Num(); a++) { const int32 k = Todo_[a]; Side_(k, [&](int32 o) { if (!b[o] && FMath::Abs(h[o] - h[k]) < Most) { b[o] = true; Todo_.Add(o); } }); }
	for (int32 a = 0; a < Todo_.Num(); a++) { const int32 k = Todo_[a]; Side_(k, [&](int32 o) { if (!b[o]) { b[o] = true; h[o] = h[k]; Todo_.Add(o); } }); }
	float Off = 0.f; const float Cx = float(X|M.N), Cy = float(Y|M.N), Cz = FMath::Max(float(M.N.Z), .3f); for (int32 k = 0; k < n*n; k++) { M.H[k] = h[k]; const float x = (k%n)*Cell - Rad, y = (k/n)*Cell - Rad; if (x*x + y*y < Rad*Rad*.7f) Off = FMath::Max(Off, FMath::Abs(h[k] + (x*Cx + y*Cy)/Cz)); } M.bFlat = Off < 5.f;
}
void AHeroFx::Rug(const FFxMark& M, const FVector& X, const FVector& Y, float Rr, const FLinearColor& C, const FVector2D& Bu)
{
	constexpr int32 n = LayN + 1; FSheetData& q = On(0); const int32 B = q.More(n*n); const FColor c = C.ToFColor(false); const FVector2f Bf(Bu); const FVector N = (Eye - M.P).GetSafeNormal(); const float S = FMath::Min(Rr/(M.R*1.25f), 1.f), Lift = 13.f + .12f*(M.Id%9);
	for (int j = 0; j < n; j++) for (int i = 0; i < n; i++) { const float u = float(i)/LayN, v = float(j)/LayN, a = ((u*2 - 1)*S*.5f + .5f)*LayN, b = ((v*2 - 1)*S*.5f + .5f)*LayN; const int32 x = FMath::Clamp(int32(a), 0, LayN - 1), y = FMath::Clamp(int32(b), 0, LayN - 1); const float h = FMath::BiLerp(M.H[y*n + x], M.H[y*n + x + 1], M.H[(y + 1)*n + x], M.H[(y + 1)*n + x + 1], a - x, b - y); q.Put(B + j*n + i, M.P + X*double((u*2 - 1)*Rr) + Y*double((v*2 - 1)*Rr) + FVector(0, 0, h + Lift), N, FVector2f(u, 1.f - v), Bf, c); }
	for (int j = 0; j < n - 1; j++) for (int i = 0; i < n - 1; i++) { const int32 k = B + j*n + i; q.Quad(k + n, k + n + 1, k, k + 1); }
}
void AHeroFx::Card(int32 S, const FVector& P, const FVector& X, const FVector& Y, const FLinearColor& C, const FVector2D& Bu)
{
	FSheetData& q = On(S); const int32 B = q.More(4); int32 j = B; const FColor c = C.ToFColor(false); const FVector2f Bf(Bu); const FVector N = (Eye - P).GetSafeNormal(); static const FVector2D K[4] = { { 0, 1 }, { 1, 1 }, { 0, 0 }, { 1, 0 } }; for (const FVector2D& k : K) q.Put(j++, P + X*(k.X*2 - 1) + Y*(1 - k.Y*2), N, FVector2f(k), Bf, c); q.Quad(B, B + 1, B + 2, B + 3);
}
void AHeroFx::Line(const TArray<FVector>& P, const TArray<float>& W, uint8 Pal, float Kind, float Age, float Alpha) { TArray<FLinearColor> C; TArray<float> U; float s = 0; for (int i = 0; i < P.Num(); i++) { if (i) s += float((P[i] - P[i - 1]).Size())*.01f; U.Add(s); C.Add(Col(Age, Kind, .31f, Pal)); } Strip(P, W, C, U, Alpha); }
void AHeroFx::Horn(TFunctionRef<FVector(float)> Ln, float Len, float R0, float R1, float Hot, float Alpha, uint8 Pal, TFunctionRef<void(FVector&)> Push)
{
	FSheetData& q = On(3); constexpr int32 M = 26, K = 22; const int32 B = q.More((M + 1)*(K + 1)); FVector X = FVector::RightVector, Y = FVector::UpVector;
	for (int i = 0; i <= M; i++)
	{
		const float s = float(i)/M, d = Len*s; const FVector C = Ln(d), D = (Ln(d + 12.f) - Ln(FMath::Max(d - 12.f, 0.f))).GetSafeNormal(1e-4, FVector::ForwardVector); Frame(D, X, Y); const float Rd = FMath::Lerp(R0, R1, FMath::Pow(s, .85f))*(1.f + .10f*FMath::Sin(d*.021f - Clock*24.f + Hot*3.f));
		for (int k = 0; k <= K; k++) { const float a = (float(k)/K - .25f)*2.f*PI; const FVector N = X*FMath::Cos(a) + Y*FMath::Sin(a); FVector V = C + N*Rd*(1.f + .16f*FMath::Sin(a*3.f + d*.016f - Clock*15.f)) + FVector(0, 0, 22.f*s*s); if (const float Gd = FBarrow::Ground(V, Ground); V.Z < Gd + 5.f && V.Z > Gd - 150.f) V.Z = Gd + 5.f + FMath::Frac(k*.37f)*5.f; Push(V); q.Put(B + i*(K + 1) + k, V, N, FVector2f(d*.01f, float(k)/K), FVector2f(Alpha, s), Col(s, .35f, Hot, Pal).ToFColor(false)); }
	}
	for (int i = 0; i < M; i++) for (int k = 0; k < K; k++) { const int32 a = B + i*(K + 1) + k, b = a + K + 1; q.Quad(a, a + 1, b, b + 1); }
}
// a bright drop of light, pointed behind and blunt in front
void AHeroFx::Dart(const FVector& P, const FVector& D, float Len, float Wide, uint8 Pal) { TArray<FVector> L; TArray<float> Wd; for (int i = 0; i <= 14; i++) { const float s = i/14.f; L.Add(P + D*double((s - .78f)*Len)); Wd.Add(Wide*FMath::Pow(1e-4f + FMath::Abs(FMath::Sin(FMath::Pow(s, 1.9f)*PI)), .8f)); } Line(L, Wd, Pal, .75f, .05f); }
// three cords laid round each other
void AHeroFx::Rope(const TArray<FVector>& P, float Wide, uint8 Pal, float Twist)
{
	const int32 n = P.Num(); if (n < 3) return; for (int r = 0; r < 5; r++) { TP.Reset(); TW.Reset(); float s = 0; for (int i = 0; i < n; i++) { if (i) s += float((P[i] - P[i - 1]).Size()); const FVector D = (P[FMath::Min(i + 1, n - 1)] - P[FMath::Max(i - 1, 0)]).GetSafeNormal(); FVector X, Y; Frame(D, X, Y); const float a = r*2.0944f + s*(r < 3 ? .075f : -.035f) + Twist, k = r < 3 ? Wide*.55f : Wide*(1.5f + .7f*FMath::Sin(s*.02f + r + Twist*.4f)), e = FMath::Min(1.f, FMath::Min(i, n - 1 - i)/3.f); TP.Add(P[i] + (X*FMath::Cos(a) + Y*FMath::Sin(a))*k*e); TW.Add(r < 3 ? Wide*.50f : Wide*.16f); } Line(TP, TW, Pal, r < 3 ? 1.f : 1.f, r < 3 ? .12f*r : .5f); }
}
// torn silk along a flight path: the dash's own drawing, at any size and in any colour
void AHeroFx::DrawTrail(FFxTrail& T)
{
	int32 Cut = 0; while (Cut < T.Path.Num() && Clock - T.Path[Cut].T > T.Life) Cut++; if (Cut) T.Path.RemoveAt(0, Cut); const int32 n = T.Path.Num(); if (n < 3) { if (!T.bGo) T.bUsed = false; return; } const float z = T.Size, LifeK = T.Life/.5f; const FVector Up = FVector::UpVector; TP.SetNum(n); TW.SetNum(n); TU.SetNum(n); TC.SetNum(n);
	struct FSheet { float Rad, Wide, Turn, Tail, Hz, Kind; }; static const FSheet Sh[] = { { 8, 46, .0042f, .32f, 2, 0.f }, { 21, 32, .0058f, .44f, 24, .5f }, { 30, 3.0f, .0100f, .50f, 6, 1.f }, { 18, 38, .0066f, .40f, -14, 0.f }, { 41, 2.2f, .0088f, .50f, -6, 1.f }, { 14, 24, -.0050f, .30f, 6, .5f }, { 36, 1.6f, -.0095f, .44f, 14, 1.f }, { 30, 20, .0085f, .48f, 0, .5f }, { 52, 1.5f, .0075f, .50f, 4, 1.f } };
	for (int r = 0; r < FMath::Min(T.Rich, int32(UE_ARRAY_COUNT(Sh))); r++)
	{
		const FSheet& h = Sh[r]; TS.SetNum(n); for (int i = 0; i < n; i++)
		{
			const FFxTrail::FPt& p = T.Path[i]; const FVector Sd = (Up ^ p.F).GetSafeNormal(1e-4, FVector::RightVector), Vp = (p.F ^ Sd).GetSafeNormal(); const float a = FMath::Max(Clock - p.T, 0.f), u = FMath::Clamp(a/(h.Tail*LifeK), 0.f, 1.f), ps = p.S/z, Dh = float(FVector::Dist(T.Head, p.P))/z, Gather = Sm(-30.f, 170.f, Dh), Start = Sm(-10.f, 150.f, ps), An = T.Spin + r*2.399f + ps*h.Turn*1.35f + a*(h.Turn > 0 ? 3.2f : -2.6f);
			const FVector Rn = Sd*FMath::Cos(An) + Vp*FMath::Sin(An)*1.15f, Tn = Vp*FMath::Cos(An) - Sd*FMath::Sin(An); const float Rd = h.Rad*(.15f + .85f*Gather)*(.4f + .6f*Start)*(1.f + 1.1f*u);
			TP[i] = p.P + (Rn*Rd + Vp*(h.Hz*Gather) + Up*(a*a*(60.f + 14.f*r)) + (Sd*FMath::Sin(ps*.013f + r*1.7f + T.Seed) + Vp*FMath::Sin(ps*.017f + r*2.9f))*9.f*u)*z; TS[i] = Tn; TW[i] = z*h.Wide*FMath::Pow(Sm(-4.f, h.Kind > .9f ? 90.f : 120.f, Dh), .8f)*Sm(0.f, h.Kind > .9f ? 160.f : 70.f, ps + 6.f)*(1.f - .45f*u)*(1.f + .25f*FMath::Sin(ps*.011f + r*2.1f + T.Seed)); if (h.Kind > .9f) TW[i] *= 1.f - u; TU[i] = ps*.01f + r*3.7f + T.Seed; TC[i] = Col(u, h.Kind, r*.317f + T.Seed, T.Pal);
		}
		Strip(TP, TW, TC, TU, 1.f, h.Kind > .9f ? nullptr : &TS);
	}
}
void AHeroFx::DrawSwirl(FFxSwirl& S)
{
	if (const AHeroCharacter* H = S.On.Get()) S.C = H->Spot(S.Where);
	const float e = S.Age/S.Life, g = Out(e, 2.4f); FVector X, Y; Frame(S.Ax, X, Y); constexpr int32 m = 30; TP.SetNum(m); TW.SetNum(m); TU.SetNum(m); TC.SetNum(m); TS.SetNum(m); const bool bIn = S.R1 < S.R0;
	for (int r = 0; r < S.N; r++)
	{
		const float Kd = r%3 == 0 ? 0.f : r%3 == 1 ? 1.f : .5f, Ph = S.Seed + r*2.399f, La = FMath::Clamp(e*1.25f - .20f*FMath::Frac(r*.618f), 0.f, 1.f), Tail = S.Len*FMath::Sin(FMath::Min(La*1.1f, 1.f)*PI*.62f); const float Dir = (r%4 == 3) ? -1.f : 1.f;
		for (int i = 0; i < m; i++)
		{
			const float s = float(i)/(m - 1), q = FMath::Clamp(Out(La, 2.2f) - Tail*(1.f - s), 0.f, 1.f), An = Ph + Dir*q*S.Turns*2.f*PI, Rd = FMath::Lerp(S.R0, S.R1, bIn ? FMath::Pow(q, 1.3f) : q)*(1.f + .13f*FMath::Sin(q*9.f + r)), Hh = FMath::Lerp(S.H0, S.H1, q) + 10.f*FMath::Sin(q*6.f + r*1.9f);
			const FVector Rn = X*FMath::Cos(An) + Y*FMath::Sin(An); TP[i] = S.C + Rn*Rd + S.Ax*Hh; TS[i] = (S.Ax*.8 + Rn*(Kd < .3f ? .5 : -.4)).GetSafeNormal(); TW[i] = S.Wide*(Kd > .9f ? .16f : Kd > .3f ? .75f : 1.1f)*FMath::Pow(1e-4f + FMath::Abs(FMath::Sin(s*PI)), .7f)*(1.f - (bIn ? .3f : .85f)*e*e)*(bIn ? Sm(1.f, .8f, e) : 1.f); TU[i] = s*2.2f*FMath::Max(S.R0, S.R1)*.012f + r*3.1f + S.Seed; TC[i] = Col(bIn ? .16f + .3f*(1.f - s) : FMath::Clamp(e*.85f + (1.f - s)*.3f, 0.f, 1.f), Kd, r*.317f + S.Seed, S.Pal);
		}
		Strip(TP, TW, TC, TU, 1.f, Kd > .9f ? nullptr : &TS);
	}
}
void AHeroFx::DrawBloom(FFxBloom& B)
{
	const float e = B.Age/B.Life; FVector X, Y; Frame(B.Ax, X, Y); constexpr int32 m = 24; TP.SetNum(m); TW.SetNum(m); TU.SetNum(m); TC.SetNum(m); TS.SetNum(m);
	for (int r = 0; r < B.N; r++)
	{
		const float h1 = FMath::Frac(FMath::Sin(r*12.99f + B.Seed)*4375.5f), h2 = FMath::Frac(FMath::Sin(r*78.23f + B.Seed)*1571.7f), Kd = r%3 == 1 ? 1.f : r%3 == 2 ? .5f : 0.f, A0 = (r + h1*.6f)/B.N*2.f*PI, Ln = B.R*(.62f + .5f*h2)*(Kd > .9f ? 1.18f : 1.f), Hd = Out(e*1.15f, 3.4f), Tl = Hd*FMath::Lerp(.92f, .12f, Sm(.10f, 1.f, e)*.0f) - Out(FMath::Max(e - .16f, 0.f)*1.05f, 2.f)*.86f, Sg = h1 > .3f ? 1.f : -1.f;
		for (int i = 0; i < m; i++)
		{
			const float s = float(i)/(m - 1), q = FMath::Lerp(FMath::Max(Hd - Tl*.9f, 0.f), Hd, s), An = A0 + Sg*B.Curl*q*(1.2f + .5f*h2), Lf = B.Up*(.35f + h2)*(FMath::Sin(q*PI*.62f)); const FVector Rn = X*FMath::Cos(An) + Y*FMath::Sin(An), T = (Y*FMath::Cos(An) - X*FMath::Sin(An));
			TP[i] = B.C + Rn*(Ln*q*B.Cone) + B.Ax*(Ln*(Lf + (1.f - B.Cone)*q)) + (T*FMath::Sin(q*7.f + r*1.9f) + B.Ax*FMath::Sin(q*5.f + r))*Ln*.035f; TS[i] = (B.Ax*(.75) + T*(.65*Sg)).GetSafeNormal(); TW[i] = B.Wide*(Kd > .9f ? .11f : Kd > .3f ? .7f : 1.1f)*FMath::Pow(1e-4f + FMath::Abs(FMath::Sin(FMath::Min(s*1.02f, 1.f)*PI)), .75f)*(.35f + .9f*q)*(1.f - FMath::Pow(e, 3.f)); TU[i] = q*Ln*.012f + r*3.1f + B.Seed; TC[i] = Col(FMath::Clamp(e*.95f + (1.f - s)*.22f, 0.f, 1.f), Kd, r*.317f + B.Seed, B.Pal);
		}
		Strip(TP, TW, TC, TU, 1.f, Kd > .9f ? nullptr : &TS);
	}
}
void AHeroFx::DrawZap(FFxZap& Z)
{
	const float e = Z.Age/Z.Life; const int32 n = Z.P.Num(); TP.SetNum(n); TW.SetNum(n); TU.SetNum(n); TC.SetNum(n); const float Fl = FMath::Frac(FMath::Sin(FMath::FloorToFloat(Clock*30.f)*12.9f + Z.Seed*70.f)*437.5f); const float Wd = Z.Wide*(1.f - e*e)*(.55f + .75f*Fl); for (int i = 0; i < n; i++) { const float s = float(i)/(n - 1); TP[i] = Z.P[i] + FVector(FMath::Sin(i*2.3f + Clock*41.f), FMath::Sin(i*3.1f + Clock*37.f), FMath::Sin(i*1.7f + Clock*45.f))*Z.Wide*.55f*e; TW[i] = Wd*FMath::Min(1.f, FMath::Min(s, 1.f - s)*9.f + .15f); TU[i] = s; TC[i] = Col(e, .75f, Z.Seed, Z.Pal); } Strip(TP, TW, TC, TU, 1.f);
}
void AHeroFx::MoveSolids(float Dt)
{
	for (FFxSolid& S : Solids)
	{
		if (!S.bOn) continue; if (S.Delay > 0.f) { S.Delay -= Dt; continue; } const bool bNew = S.Age == 0.f; S.Age += Dt; const float t = S.Age/S.Life; if (t >= 1.f && S.Mode != 3) { if (S.Mode == 2) { for (int i = 0; i < 5; i++) { const FVector J(R.FRandRange(-1.f, 1.f), R.FRandRange(-1.f, 1.f), R.FRandRange(.2f, 1.f)); FFxBit& b = Bit(0, PalIce, S.P + FVector(0, 0, S.S0.Z*50.*R.FRand()), J*260.f, .5f, R.FRandRange(2.f, 5.f), 0); b.Lift = -700.f; } } S.bOn = false; S.C->SetVisibility(false); continue; }
		FVector P = S.P, Sc = S.S0; FQuat Qr = S.Q; const float Rad = float(S.S0.GetMin())*36.f;
		if (S.Mode == 0)
		{
			S.V.Z -= 980.f*1.35f*Dt; { const FVector Np = S.P + S.V*Dt; if (FBarrow::bOn && FBarrow::Ground(Np) > S.P.Z + 45.) { S.V.X *= -.35; S.V.Y *= -.35; S.P.Z += S.V.Z*Dt; } else S.P = Np; } const float Gd = FBarrow::Ground(S.P, Ground); const float w = float(S.W.Size()); if (w > .01f) S.Q = FQuat(S.W/w, w*Dt)*S.Q; const float Fl = Gd + Rad*.72f; if (S.P.Z < Fl && S.V.Z < 0) { if (S.V.Z < -260.f) { if (S.bDust) Dust(FVector(S.P.X, S.P.Y, Gd), Rad*.7f, 3, 110.f, Rad*2.f, PalSand, .8f, 40.f); if (!S.bRang && S.S0.X > .28f) { S.bRang = true; Say(TEXT("RockLand"), S.P, .55f*FMath::Min(1.f, float(S.S0.X)*1.4f), 1.25f - float(S.S0.X)*.35f); } } S.P.Z = Fl; S.V.Z *= -.28f; S.V.X *= .55f; S.V.Y *= .55f; S.W *= .5f; if (FMath::Abs(S.V.Z) < 50.f) { S.V = FVector::ZeroVector; S.W = FVector::ZeroVector; } } P = S.P; Qr = S.Q; Sc = S.S0*(1.f - Sm(.78f, 1.f, t));
		}
		else if (S.Mode == 1) { const float Up = Out(FMath::Min(S.Age/.13f, 1.f), 2.6f), Dn = Sm(.42f, 1.f, t); const float Gd = FBarrow::Ground(P, Ground); P.Z = Gd - S.S0.Z*62.f + (S.High + S.S0.Z*36.f)*(Up*(1.f + .10f*FMath::Sin(FMath::Min(S.Age/.3f, 1.f)*PI)) - Dn); Qr = FQuat(S.W.GetSafeNormal(), S.W.Size()*Up)*S.Q; if (bNew) { Dust(FVector(P.X, P.Y, Gd), 24.f, 2, 90.f, 60.f, PalSand, .9f, 90.f); } }
		else if (S.Mode == 2) { const float g = FMath::Min(S.Age/.15f, 1.f), k = Out(g, 3.f)*(1.f + .16f*FMath::Sin(g*PI)); Sc = FVector(S.S0.X*(.45f + .55f*k), S.S0.Y*(.45f + .55f*k), S.S0.Z*k); if (S.M) S.M->SetScalarParameterValue(TEXT("Flash"), FMath::Exp(-S.Age*7.f) + Sm(.90f, 1.f, t)*.8f); }
		else if (S.Mode == 4) { const float k = Out(t, 3.2f); Sc = FMath::Lerp(S.S0, S.S1, k); if (S.M) { S.M->SetScalarParameterValue(TEXT("T"), t); } }
		else if (S.Mode == 5) { if (S.M) { S.M->SetScalarParameterValue(TEXT("T"), Sm(.72f, 1.f, t)); S.M->SetScalarParameterValue(TEXT("Gain"), 1.f + .6f*FMath::Exp(-S.Age*4.f)); } P += FVector(FMath::Sin(S.Age*58.f), FMath::Cos(S.Age*51.f), 0)*4.f*FMath::Exp(-S.Age*6.f); }
		if (S.M && S.Heat > 0.f && S.Mode < 3) { S.M->SetScalarParameterValue(TEXT("Heat"), S.Heat*(1.f - Sm(.1f, .8f, t))); }
		if (S.Mode < 2) { const float n = float(FVector::Dist(Eye, P) - Sc.GetMax()*(S.C->GetStaticMesh() ? S.C->GetStaticMesh()->GetBounds().SphereRadius*.8 : 50.)); if (n < 260.f) Sc *= FMath::Max(.001f, Sm(40.f, 260.f, n)); }        // nothing loose is ever in front of the lens
		S.C->SetWorldTransform(FTransform(Qr, P, S.Mesh == Fist || S.Mesh == HandR || S.Mesh == HandL ? Sc*100. : Sc)); if (!S.C->IsVisible()) S.C->SetVisibility(true);
	}
}
void AHeroFx::Warm()
{
	// each shader is prepared the first time it is seen: show one of everything under the floor while the screen is still dark
	const float G0 = Ground; Ground = -900.f; const FVector P = Eye + FVector(0, 0, 0); FVector U(P.X, P.Y, -700.f); for (int i = 0; i < PieceN; i++) { const int32 s = i == Ball || i == Tube ? Shell(i, PalGold, U, FVector(20), FVector(30), .4f) : Solid(i, i >= Ice1 && i <= IceShard ? PalIce : PalGold, U, FVector(.3f), .4f, 0); (void)s; } Sparks(U, FVector::UpVector, 4, 50, 50, PalGold); Dust(U, 30, 3, 20, 60); Fire(U, 60); Mark(GSun, PalGold, U, 60, .5f); Sigil(GSigil, PalGold, U, FVector::UpVector, 60, .5f, .1f); Bloom(PalFire, U, 100, .4f, 5, 8, .3f, .5f); Zap(U, U + FVector(100, 0, 0), 4, .3f); Lamp(U, PalGold, .1f, .3f, 100.f); Ground = G0;
}
void AHeroFx::Draw(float Dt, const FVector& E)
{
	Eye = E; Clock += Dt; if (WarmN < 3 && Clock > .3f + WarmN*.5f) { WarmN++; Warm(); } if (WarmN) Stock(); MoveSolids(Dt); for (int i = 0; i < 8; i++) { FLampS& L = LampS[i]; if (L.Age < L.Life) { L.Age += Dt; const float t = FMath::Min(L.Age/L.Life, 1.f); Lamps[i]->SetIntensity(L.Power*(1.f - t)*(1.f - t)); } }
	// floor
	for (int i = Marks.Num() - 1; i >= 0; i--) { FFxMark& M = Marks[i]; M.Age += Dt; { static const bool bOld = FParse::Param(FCommandLine::Get(), TEXT("FxOld")); if (bOld && M.bHold && M.Age > 14.f && M.Age - Dt <= 14.f) UE_LOG(LogTemp, Display, TEXT("HERO fx old mark, kind %d colour %d at %s"), int32(M.Kind), int32(M.Pal), *M.P.ToCompactString()); } if ((!M.bHold && M.Age >= M.Life) || M.Age > 45.f) { Marks.RemoveAt(i); continue; } const float g = Out(M.Age/FMath::Max(M.In, .01f), 2.6f), t = M.Age/M.Life; FVector X(FMath::Cos(M.Yaw), FMath::Sin(M.Yaw), 0), Y(-X.Y, X.X, 0); if (FBarrow::bOn && !M.bFree && M.R > 60.f && FVector::DistSquared(M.P, M.LaidAt) > 1.) Lay(M, X, Y, M.R*1.25f); if (M.bFlat && M.N.Z < .9995) { X = (X - M.N*(X|M.N)).GetSafeNormal(); Y = M.N ^ X; } float Rr = M.R, Ag = 0.f, Rev = 1.f; const bool bRing = M.Kind == GSun || M.Kind == GWave; if (bRing) { Rr = M.R*(.25f + .75f*Out(t, 3.2f)); Ag = t; } else if (M.Kind == GTarget) { Ag = M.bHold ? 0.f : t; Rev = FMath::Max(M.Fill, 0.f); Rr = M.R*(1.f + .25f*(1.f - g)); } else { Rev = g; Ag = Sm(.55f, 1.f, t); if (M.Kind == GCrack || M.Kind == GScorch) Ag = t; } if (M.Kind >= GSigil) { Rev = M.Fill >= 0.f ? M.Fill : FMath::Min(M.Age/FMath::Max(M.In, .01f), 1.f); Ag = M.bHold ? 0.f : t; } if (M.bFree) { Card(0, M.P, M.X*Rr, M.Y*(M.Kind == GRift ? 230.f : Rr), Col(Ag, M.Kind*.1f, M.Seed, M.Pal), FVector2D(Rr, Rev)); continue; } if (!M.bFlat) { Rug(M, X, Y, Rr, Col(Ag, M.Kind*.1f, M.Seed, M.Pal), FVector2D(Rr, Rev)); continue; } Card(0, M.P + M.N*((M.N.Z < .9995 ? 5.f : 2.6f) + .12f*(M.Id%9)), X*Rr, Y*Rr, Col(Ag, M.Kind*.1f, M.Seed, M.Pal), FVector2D(Rr, Rev)); }
	// fire, dust, sparks: moved in small steps, drawn far to near
	const FVector Up = FVector::UpVector; for (int32 i = Bits.Num() - 1; i >= 0; i--) { FFxBit& b = Bits[i]; b.Age += Dt; if (b.Age >= b.Life) { Bits.RemoveAtSwap(i); continue; } b.V *= FMath::Exp(-b.Drag*Dt); b.V.Z += b.Lift*Dt; b.P += b.V*Dt; b.Turn += b.TurnV*Dt; if (b.Team != 255 && Bend) Bend(b.P, b.V, b.Team, FMath::Lerp(b.S0, b.S1, b.Age/b.Life)); if (const float Gd = FBarrow::Ground(b.P, Ground); b.P.Z < Gd + 4.f && (FBarrow::bOn ? b.P.Z > Gd - 60.f : b.P.Z > -600.f)) { b.P.Z = Gd + 4.f; b.V.Z = b.Kind == 0 ? -b.V.Z*.35f : FMath::Abs(b.V.Z)*.12f; } }
	TArray<TPair<float, int32>> Or; Or.Reserve(Bits.Num()); for (int32 i = 0; i < Bits.Num(); i++) if (Bits[i].Kind) Or.Add({ float(FVector::DistSquared(Eye, Bits[i].P)), i }); Or.Sort([](const TPair<float, int32>& A, const TPair<float, int32>& B) { return A.Key > B.Key; });
	for (const TPair<float, int32>& o : Or) { const FFxBit& b = Bits[o.Value]; const float t = b.Age/b.Life, S = FMath::Lerp(b.S0, b.S1, b.Kind == 1 ? Out(t, 1.8f) : Out(t, 2.2f)); const FVector N = (Eye - b.P).GetSafeNormal(); FVector X = (Up ^ N).GetSafeNormal(1e-4, FVector::RightVector), Y = N ^ X; if (b.bAlong) { const FVector A = b.V - N*(b.V|N); if (A.SizeSquared() > 100.) { Y = FMath::Lerp(Y, A.GetSafeNormal(), FMath::Min(1., A.Size()/160.)).GetSafeNormal(1e-4, Y); X = (Y ^ N).GetSafeNormal(); } } else { const float c = FMath::Cos(b.Turn), s = FMath::Sin(b.Turn); const FVector X1 = X*c + Y*s; Y = Y*c - X*s; X = X1; } const float Str = b.bAlong ? 1.f + FMath::Min(.7f, float(b.V.Size())*.0006f) : 1.f; Card(b.Kind == 1 ? 2 : 1, b.P, X*S*.5f, Y*S*.5f*Str, Col(Sm(b.Fade, 1.f, t)*.95f, b.Heat*(1.f - t), b.Seed, b.Pal), FVector2D(FMath::Lerp(b.F0, b.F1, t), b.Var)); }
	for (FFxTrail& T : Trails) if (T.bUsed) DrawTrail(T); for (int i = Swirls.Num() - 1; i >= 0; i--) { Swirls[i].Age += Dt; if (Swirls[i].Age >= Swirls[i].Life) Swirls.RemoveAt(i); else DrawSwirl(Swirls[i]); } for (int i = Blooms.Num() - 1; i >= 0; i--) { Blooms[i].Age += Dt; if (Blooms[i].Age >= Blooms[i].Life) Blooms.RemoveAt(i); else DrawBloom(Blooms[i]); } for (int i = Zaps.Num() - 1; i >= 0; i--) { Zaps[i].Age += Dt; if (Zaps[i].Age >= Zaps[i].Life) Zaps.RemoveAt(i); else DrawZap(Zaps[i]); }
	TP.SetNum(3); TW.SetNum(3); TU = { 0.f, .5f, 1.f }; TC.SetNum(3); for (const FFxBit& s : Bits) if (!s.Kind) { const float u = s.Age/s.Life, Sz = s.S0*(1.f - u*u); const FVector T = s.V.GetSafeNormal(1e-3, Up)*(Sz*(1.4f + FMath::Min(float(s.V.Size())*.006f, 9.f))); TP = { s.P - T, s.P, s.P + T }; TW = { 0.f, Sz*.62f, 0.f }; TC[0] = TC[1] = TC[2] = Col(u, .25f, s.Seed, s.Pal); Strip(TP, TW, TC, TU, 1.f); }
	{ static const bool bCount = FParse::Param(FCommandLine::Get(), TEXT("CountParts")); static float Lw = 0; if (bCount && Clock - Lw > 5.f) { Lw = Clock; int32 K[PieceN] = {}; for (const FFxSolid& s : Solids) K[s.Mesh]++; FString o; for (int i = 0; i < PieceN; i++) o += FString::Printf(TEXT("%s:%d "), PieceName[i], K[i]); UE_LOG(LogTemp, Display, TEXT("HERO parts %d: %s"), Solids.Num(), *o); } } CSV_SCOPED_TIMING_STAT(Hero, FxSend); for (int i = 0; i < 4; i++) { const bool bOn = Q[i] && Q[i]->I.Num() > 0; if (bOn || bShown[i]) { if (Sheet[i]->GetMaterial(0) != Mats[i]) Sheet[i]->SetMaterial(0, Mats[i]); On(i); Sheet[i]->Give(Q[i]); Q[i].Reset(); } bShown[i] = bOn; }
}
