#include "HeroRules.h"
#include "HeroTotem.h"
#include "HeroFire.h"
#include "HeroCast.h"
#include "HeroCharacter.h"
#include "HeroFoe.h"
#include "HeroMap.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Net/UnrealNetwork.h"
#include "ProfilingDebugging/CsvProfiler.h"
CSV_DECLARE_CATEGORY_EXTERN(Hero);

#define T_(x) TEXT(x)
const FRuleInfo& FHeroRules::Info(int32 i)
{
	static const FRuleInfo L[RuleN] = {
		{ T_("Map"), 2, 1, { T_("Under the Floor"), T_("Colosseum") } },
		{ T_("Bots on your side"), PerSide + 1, 1, { T_("None"), T_("1"), T_("2") } },
		{ T_("Bots against you"), PerSide + 1, PerSide, { T_("None"), T_("1"), T_("2") } },
		{ T_("Your bots are"), 4, 1, { T_("Easy"), T_("Normal"), T_("Hard"), T_("Brutal") } },
		{ T_("Their bots are"), 4, 1, { T_("Easy"), T_("Normal"), T_("Hard"), T_("Brutal") } },
		{ T_("Bots"), 2, 0, { T_("Fight"), T_("Stand still") } },
		{ T_("You"), 2, 0, { T_("Fight"), T_("Watch") } },
		{ T_("Even up the sides"), 2, 1, { T_("Off"), T_("With bots") } },
		{ T_("When someone goes down"), 4, 0, { T_("Out for the round"), T_("Back in 3 s"), T_("Back in 6 s"), T_("Back in 10 s") } },
		{ T_("Play to"), 8, 3, { T_("No end"), T_("1 point"), T_("3 points"), T_("5 points"), T_("7 points"), T_("10 points"), T_("15 points"), T_("25 points") } },
		{ T_("Time limit"), 6, 4, { T_("None"), T_("1 minute"), T_("2 minutes"), T_("3 minutes"), T_("5 minutes"), T_("10 minutes") } },
		{ T_("Change spells"), 2, 0, { T_("Between rounds"), T_("Any time") } },
		{ T_("Your side's health"), 6, 2, { T_("50"), T_("75"), T_("100"), T_("150"), T_("200"), T_("300") } },
		{ T_("Their side's health"), 6, 2, { T_("50"), T_("75"), T_("100"), T_("150"), T_("200"), T_("300") } },
		{ T_("Damage"), 6, 2, { T_("50%"), T_("75%"), T_("100%"), T_("125%"), T_("150%"), T_("200%") } },
		{ T_("Healing"), 5, 2, { T_("None"), T_("50%"), T_("100%"), T_("150%"), T_("200%") } },
		{ T_("Knockback"), 5, 2, { T_("None"), T_("50%"), T_("100%"), T_("150%"), T_("200%") } },
		{ T_("Spear overheats"), 5, 2, { T_("Never"), T_("After 1 combo"), T_("After 2 combos"), T_("After 3 combos"), T_("After 4 combos") } },
		{ T_("Spear cools down in"), 4, 1, { T_("2 seconds"), T_("3 seconds"), T_("4 seconds"), T_("6 seconds") } },
		{ T_("Shields"), 2, 1, { T_("Off"), T_("On") } },
		{ T_("Broken shield is back in"), 4, 1, { T_("2 seconds"), T_("5 seconds"), T_("8 seconds"), T_("12 seconds") } },
		{ T_("Spell cooldowns"), 5, 1, { T_("Twice as long"), T_("Normal"), T_("Half"), T_("A third"), T_("Almost none") } },
		{ T_("Everyone plays with"), 2, 0, { T_("Their own four"), T_("Random spells") } },
		{ T_("Damage spells"), 2, 1, { T_("Off"), T_("On") } }, { T_("Control spells"), 2, 1, { T_("Off"), T_("On") } }, { T_("Shield spells"), 2, 1, { T_("Off"), T_("On") } }, { T_("Recon spells"), 1, 0, { T_("Off"), T_("On") } }, { T_("Heal spells"), 2, 1, { T_("Off"), T_("On") } },
		{ T_("Ultimate"), 1, 0, { T_("Off"), T_("On") } },
		{ T_("Ultimate needs"), 6, 3, { T_("1 enemy's health"), T_("2 enemies' health"), T_("3 enemies' health"), T_("4 enemies' health"), T_("5 enemies' health"), T_("6 enemies' health") } },
		{ T_("Ultimate starts full"), 2, 0, { T_("Off"), T_("On") } },
		{ T_("Dashes"), 4, 1, { T_("None"), T_("One"), T_("Two"), T_("Endless") } },
		{ T_("A dash is back in"), 4, 3, { T_("1 second"), T_("2 seconds"), T_("3 seconds"), T_("5 seconds") } },
		{ T_("Gravity"), 2, 0, { T_("Normal"), T_("Low") } },
		{ T_("A round is won by"), 1, 0, { T_("Last side standing") } },
		{ T_("Time before a round"), 5, 0, { T_("3 seconds"), T_("10 seconds"), T_("20 seconds"), T_("40 seconds"), T_("60 seconds") } },
		/* one way to play. The other two stay in the code but nothing can choose them */ { T_("Game feel"), 1, 0, { T_("1: Fast"), T_("2: Read and answer"), T_("3: Tap and hold") } }, { T_("Spells each"), 1, 0, { T_("Four"), T_("Four"), T_("Five") } }, { T_(""), 1, 0, { T_("") } } };
	return L[FMath::Clamp(i, 0, RuleN - 1)];
}
#undef T_
const FCut& FHeroRules::Cut(int32 C)
{
	// found with the simulated fights in Art/balance, then rounded by hand
	static const FCut L[CastN] = {
		{ 0.40f, 9, 1.21f, 1 }, { 0, 13, 1, 1 }, { 0.45f, 13, 0.85f, 1 }, { 0.50f, 11, 1.24f, 1 }, { 0.50f, 14, 0.85f, 1 }, { 0, 9, 1.45f, 1 }, { 0.45f, 10, 1, 1 },        // Flame Snap Quake Godfist Ice Tether Chain
		{ 0.35f, 16, 0.80f, 1 }, { 0.40f, 19, 0.84f, 1 }, { 0.40f, 17, 1.15f, 1 }, { 0.35f, 14, 0.85f, 1 }, { 0.45f, 15, 1.38f, 1 }, { 0, 9, 1, 1 }, { 0, 16, 1, 1 },        // Volley Heaven Judgment Seeker Comet Ash -
		{ 0, 24, 1, 1 }, { 0, 18, 1, 1 }, { 0, 0, 1, 1 }, { 0, 12, 1, 1.05f }, { 0, 10, 1, 1.20f }, { 0, 22, 1, 0.75f }, { 0, 14, 0.85f, 0.80f },        // Sanctuary - Arrow Mend Light Renew Steal
		{ 0, 18, 1, 1 }, { 0, 19, 1, 1 }, { 0, 18, 1, 1 }, { 0, 13, 1, 1 }, { 0, 11, 1, 1 }, { 0, 10, 1, 1 }, { 0, 10, 1, 1 },        // Wall Bronze Mirror Prints Eye Cry Borrow
		{ 0, 21, 1, 1 }, { 0, 13, 1.30f, 1 }, { 0, 19, 1, 1 }, { 0.35f, 12, 1.15f, 1 }, { 0.35f, 10, 0.95f, 1 }, { 0.30f, 13, 0.80f, 1 }, { 0.40f, 14, 0.85f, 1 },        // Hold Flip Still Blades Sunlash Recall Thunder
		{ 0.45f, 16, 0.92f, 1 }, { 0.40f, 11, 1.50f, 1 }, { 0.50f, 12, 1.25f, 1 }, { 0.30f, 17, 0.90f, 1 }, { 0.45f, 15, 0.95f, 1 }, { 0.50f, 12, 1.60f, 1 }, { 0.50f, 18, 1.20f, 1 }, { 0, 4.5f, 1, 1 }, { 0, 5.5f, 1, 1 }, { 0, 4.5f, 1, 1 }, { 0, 6.5f, 1, 1 } };        // Chariot Serpent Wave Brand Hands Star Statue
	static const FCut None{ 0, 0, 1, 1 }; return C >= 0 && C < CastN ? L[C] : None;
}
FHeroRules::FHeroRules() { V.SetNum(RuleN); for (int i = 0; i < RuleN; i++) V[i] = uint8(Info(i).Base);  static const int32 Fl = [] { int32 f = -1; FParse::Value(FCommandLine::Get(), TEXT("Feel="), f); return f; }(); if (Fl >= 0) Set(RFeel, Fl); static const int32 Gm = [] { int32 f = -1; FParse::Value(FCommandLine::Get(), TEXT("-Game="), f); return f; }(); if (Gm >= 0) Set(RGame, Gm); }
void FHeroRules::Set(int32 i, int32 v) { if (V.IsValidIndex(i)) V[i] = uint8(FMath::Clamp(v, 0, Info(i).N - 1)); }
// two choices flip, longer lists stop at their ends
void FHeroRules::Step(int32 i, int32 d) { const int32 n = Info(i).N; Set(i, n == 2 ? 1 - (*this)[i] : (*this)[i] + d); }
FString FHeroRules::Write() const { FString S; for (int i = 0; i < RuleN; i++) S += TCHAR('a' + (*this)[i]); return S; }
void FHeroRules::Read(const FString& S) { if (S.Len() < RGame || S.Len() > RuleN) return; for (int i = 0; i < S.Len(); i++) Set(i, S[i] - 'a'); if (S.Len() <= RGame) Set(RMap, 1); if (S.Len() <= RNew) for (int32 i : { int32(RTime), int32(RUlt), int32(RDash), int32(RDashBack), int32(RKind3) }) Set(i, Info(i).Base); if (S.Len() <= RGap && (*this)[RUltCost] == 1) Set(RUltCost, Info(RUltCost).Base); }        // what was saved before there were this many options still counts
namespace { template<int32 N> float Of_(const float (&L)[N], int32 i) { return L[FMath::Clamp(i, 0, N - 1)]; } }
float FHeroRules::Hp(int32 Team) const { static const float L[] = { .5f, .75f, 1.f, 1.5f, 2.f, 3.f }; return Of_(L, (*this)[Team == 1 ? RHpB : RHpA]); }
float FHeroRules::Dmg() const { static const float L[] = { .5f, .75f, 1.f, 1.25f, 1.5f, 2.f }; return Of_(L, (*this)[RDmg]); }
float FHeroRules::Heal() const { static const float L[] = { 0.f, .5f, 1.f, 1.5f, 2.f }; return Of_(L, (*this)[RHeal]); }
float FHeroRules::Push() const { static const float L[] = { 0.f, .5f, 1.f, 1.5f, 2.f }; return Of_(L, (*this)[RPush]); }
float FHeroRules::Wait() const { static const float L[] = { 2.f, 1.f, .5f, .33f, .06f }; return Of_(L, (*this)[RWait]); }
float FHeroRules::HeatSecs() const { static const float L[] = { 2.f, 3.f, 4.f, 6.f }; return Of_(L, (*this)[RHeatSecs]); }
float FHeroRules::ShieldSecs() const { static const float L[] = { 2.f, 5.f, 8.f, 12.f }; return Of_(L, (*this)[RShieldBack]); }
float FHeroRules::DashSecs() const { static const float L[] = { 1.f, 2.f, 3.f, 5.f }; return (*this)[RDash] == 3 ? .1f : Of_(L, (*this)[RDashBack])*(Slow() ? 1.25f : 1.f); }
float FHeroRules::Limit() const { static const float L[] = { 0.f, 60.f, 120.f, 180.f, 300.f, 600.f }; if (Flame() && Plain(RTime)) return AHeroState::FireRound; if (Totems() && !(*this)[RTime]) return 300.f; return Of_(L, (*this)[RTime]); }
float FHeroRules::Gap() const { static const float Dev = [] { float q = -1.f; FParse::Value(FCommandLine::Get(), TEXT("Gap="), q); return q; }(); static const float L[] = { 3.4f, 10.f, 20.f, 40.f, 60.f }; return Dev > 0.f ? Dev : Flame() && Plain(RGap) ? 30.f : Of_(L, (*this)[RGap]); }
int32 FHeroRules::Goal() const { static const int32 L[] = { 0, 1, 3, 5, 7, 10, 15, 25 }; return L[FMath::Clamp((*this)[RTo], 0, 7)]; }
float FHeroRules::Back() const { static const float L[] = { 0.f, 3.f, 6.f, 10.f }; return Of_(L, (*this)[RBack]); }
int32 FHeroRules::KindOf(int32 C)
{
	switch (C) { case CIce: case CQuake: case CSnap: case CTether: case CSmoke: case CCage: case CFlip: case CStill: return 1; case CSanc: case CWall: case CBronze: case CMirror: return 2; case CPrints: case CEye: case CCry: case CBorrow: return 3; case CMend: case CLight: case CRenew: case CSteal: return 4; case CArrow: return -1; default: return C >= 0 && C < CastN ? 0 : -1; }
}
bool FHeroRules::Bans(int32 C) const { const int32 k = KindOf(C); if (k == 0 && Spear() && C <= CStatue) return true; return k >= 0 && !(*this)[RKind0 + k]; }

// ------------------------------------------------------------------ the match itself
AHeroState::AHeroState() { PrimaryActorTick.bCanEverTick = true; SetNetUpdateFrequency(30.f); Grab[0] = Grab[1] = 0.f; TotAt[0] = TotAt[1] = FVector::ZeroVector; LiftT[0] = LiftT[1] = -99.f; Points[0] = Points[1] = 0; }
void AHeroState::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const { Super::GetLifetimeReplicatedProps(OutLifetimeProps); DOREPLIFETIME(AHeroState, Rules); DOREPLIFETIME(AHeroState, Points); DOREPLIFETIME(AHeroState, Round); DOREPLIFETIME(AHeroState, Turn); DOREPLIFETIME(AHeroState, Stage); DOREPLIFETIME(AHeroState, Began); DOREPLIFETIME(AHeroState, Lasted); DOREPLIFETIME(AHeroState, Won); DOREPLIFETIME(AHeroState, Till); DOREPLIFETIME(AHeroState, Shut); DOREPLIFETIME(AHeroState, Atk); DOREPLIFETIME(AHeroState, Area); DOREPLIFETIME(AHeroState, bQuick); DOREPLIFETIME(AHeroState, StartBy); DOREPLIFETIME(AHeroState, Held); DOREPLIFETIME(AHeroState, TotAt); DOREPLIFETIME(AHeroState, Grab); DOREPLIFETIME(AHeroState, GrabBy); DOREPLIFETIME(AHeroState, OverAt); DOREPLIFETIME(AHeroState, LiftUp); DOREPLIFETIME(AHeroState, LiftT); DOREPLIFETIME(AHeroState, Felled); DOREPLIFETIME(AHeroState, FellT); DOREPLIFETIME(AHeroState, ReadyN); DOREPLIFETIME(AHeroState, PeopleN); DOREPLIFETIME(AHeroState, Bearer); DOREPLIFETIME(AHeroState, FlameAt); DOREPLIFETIME(AHeroState, LitAt); DOREPLIFETIME(AHeroState, LitT); DOREPLIFETIME(AHeroState, BurnBy); DOREPLIFETIME(AHeroState, Work); DOREPLIFETIME(AHeroState, WorkBy); DOREPLIFETIME(AHeroState, bHalf); DOREPLIFETIME(AHeroState, FireEnd); DOREPLIFETIME(AHeroState, Fanned); DOREPLIFETIME(AHeroState, FanAt); }
AHeroState* AHeroState::Get(const UObject* O) { const UWorld* W = O ? O->GetWorld() : nullptr; return W ? W->GetGameState<AHeroState>() : nullptr; }
const FHeroRules& AHeroState::Of(const UObject* O) { static const FHeroRules Usual; const AHeroState* S = Get(O); return S ? S->Rules : Usual; }
// two sides looking at each other across the sand, farther apart the more of them there are
FVector AHeroState::Seat(int32 Side, int32 k, int32 Most, float Z) { if (FBarrow::bOn) return FBarrow::Spawn(Side, k) + FVector(0, 0, 94); return FVector((Side ? 1. : -1.)*(Most <= 1 ? 1100. : Most == 2 ? 1400. : 2000.), ((k + 1)/2)*(k%2 ? 320. : -320.), Z); }
void AHeroState::Bots(const int32 (&People)[2], int32 (&Out)[2]) const
{
	for (int s = 0; s < 2; s++) Out[s] = FMath::Clamp(Rules[s ? RFoes : RMates], 0, FMath::Max(0, PerSide - People[s])); if (!Rules[RFill]) return; const int32 a = People[0] + Out[0], b = People[1] + Out[1], s = a < b ? 0 : 1; Out[s] += FMath::Max(0, FMath::Min(FMath::Abs(a - b), PerSide - People[s] - Out[s]));
}
void AHeroState::Go(uint8 S, float Secs) { Stage = S; static const float Soon = [] { float q = 0.f; FParse::Value(FCommandLine::Get(), TEXT("OverAfter="), q); return q; }(); if (S == SFight && Soon > 0.f && Secs > 0.f) Secs = Soon; Till = Secs > 0.f ? float(GetServerWorldTimeSeconds()) + Secs : 0.f; Turn++; Fell = 0.f; ForceNetUpdate(); UE_LOG(LogTemp, Display, TEXT("HERO match: stage %d round %d points %d to %d won %d"), S, Round, Points[0], Points[1], Won); }
// ---- what stands and moves in Barrow
void AHeroState::Harm(int32 i, float Dmg, const FVector& At, const FVector& Way)
{
	if (AHeroMap* M = AHeroMap::Get(GetWorld())) M->Struck(i, At, Way); if (i == FBarrow::Pillar && HasAuthority() && !Felled && Stage == SFight) { PostHp -= FMath::Min(Dmg, 16.f); if (PostHp <= 0.f) { Felled = Way.X >= 0. ? 1 : 2; FellT = float(GetServerWorldTimeSeconds()); bCrushed = false; ForceNetUpdate(); UE_LOG(LogTemp, Display, TEXT("HERO map: the Pillar falls %d"), Felled); } return; } if (!HasAuthority() || i < 0 || i > 3 || !(Shut & (1 << i))) return; ThingHp[i] -= Dmg; if (ThingHp[i] <= 0.f) { Shut &= ~(1 << i); PullAt[i] = 1e9f; ForceNetUpdate(); UE_LOG(LogTemp, Display, TEXT("HERO map: thing %d broken"), i); }
}
void AHeroState::Pull(int32 i)
{
	// a chain drops its gate or lifts it; a broken gate stays broken until the next round
	const float N = float(GetServerWorldTimeSeconds()); if (!HasAuthority() || i < 2 || i > 3 || N - PullAt[i] < 1.2f) return; PullAt[i] = N; Shut ^= 1 << i; ForceNetUpdate();
}
float AHeroState::Hold() { static const float S = [] { float q = HoldSecs; FParse::Value(FCommandLine::Get(), TEXT("Hold="), q); return q; }(); return S; }
float AHeroState::Ring() const { if (OverAt == 0.f || Area >= FBarrow::Parts) return RingFrom; const float R = FBarrow::Part(Area).R*100.f; return Rules.Rounds() ? FMath::Lerp(R, RingEnd, FMath::Clamp((Ago(OverAt) - PourSecs - Hold())/CloseSecs, 0.f, 1.f)) : R; }
/** who starts where: the two starts change hands every round */
void AHeroState::Seats()
{
	if (!FBarrow::bOn) return; Atk = uint8(FMath::Max(Round, 1)%2); // everybody looks the way he would walk to the others
	float Yw[2] = { 0.f, 180.f }; if (FBarrow::Reg >= 0) for (int s = 0; s < 2; s++) { const FVector A = FBarrow::Spawn(s, 0), B = FBarrow::Spawn(1 - s, 0); FVector To = FBarrow::RegC; TArray<FVector> Pt; TArray<uint8> Gp; if (FBarrow::Path(A + FVector(0, 0, 90), B + FVector(0, 0, 90), Pt, Gp)) for (const FVector& q : Pt) if (FVector::Dist2D(q, A) > 500.) { To = q; break; } Yw[s] = float((To - A).Rotation().Yaw); }
	 int32 k[2] = {}; for (TActorIterator<AHeroCharacter> I(GetWorld()); I; ++I) if (!I->bAway && !I->bWait && !I->bPosed) { const int32 t = I->Team ? 1 : 0, s = t == Atk ? 0 : 1; I->Home = FBarrow::Spawn(s, k[t]++) + FVector(0, 0, 94); I->HomeYaw = Yw[s]; }
}
int32 AHeroState::Has(int32 Side) const { int32 n = 0; for (int i = 0; i < 2; i++) if (const AHeroCharacter* H = Held[i]) if (!H->bDown && !H->bAway && (H->Team ? 1 : 0) == Side) n++; return n; }
/** he puts down what he carries, or it falls from him */
void AHeroState::LetGo(AHeroCharacter* Who)
{
	if (!HasAuthority() || !Who) return; if (Bearer == Who) { Bearer = nullptr; LockT[0] = Who->bDown ? .25f : 1.1f; FVector P = Who->GetActorLocation(); if (!FBarrow::Walk(P) || FBarrow::Pit(P)) P = FBarrow::Near(P); P.Z = FBarrow::Ground(P); FlameAt = P; ForceNetUpdate(); UE_LOG(LogTemp, Display, TEXT("HERO fire: dropped by %s"), *Who->Called()); } int32 n = 0; for (int i = 0; i < 2; i++) if (Held[i] == Who) { Held[i] = nullptr; GrabBy[i] = nullptr; Grab[i] = 0.f; LockT[i] = .9f; FVector P = Who->GetActorLocation() + (n++ ? FVector(130, 0, 0) : FVector::ZeroVector); if (!FBarrow::Walk(P) || FBarrow::Pit(P)) P = FBarrow::Near(P); P.Z = FBarrow::Ground(P); TotAt[i] = P; UE_LOG(LogTemp, Display, TEXT("HERO totem: %s dropped by %s"), i ? TEXT("B") : TEXT("A"), *Who->Called()); } if (n) ForceNetUpdate();
}
/** true when the round is over because of them */
bool AHeroState::Totems(float Dt, const int32 (&Up)[2])
{
	const float N = float(GetServerWorldTimeSeconds());
	static const bool bZoneTest = FParse::Param(FCommandLine::Get(), TEXT("ZoneTest")), bFoeTotem = FParse::Param(FCommandLine::Get(), TEXT("FoeTotem"));
	if (bFoeTotem && Held[0]) { FString Fs; TArray<FString> V; if (FParse::Value(FCommandLine::Get(), TEXT("FoeAt="), Fs, false) && Fs.ParseIntoArray(V, TEXT("/")) == 2) { const FVector q = FBarrow::W(FCString::Atod(*V[0]), FCString::Atod(*V[1])); Held[0]->SetActorLocation(FVector(q.X, q.Y, FBarrow::Ground(q) + 93.), false, nullptr, ETeleportType::TeleportPhysics); } }
	if (bFoeTotem && !Held[0]) for (TActorIterator<AHeroCharacter> I(GetWorld()); I; ++I) if (I->Team && !I->bDown && !I->bWait && !I->bAway) { Held[0] = *I; break; }
	if (bZoneTest && OverAt != 0.f)      // nobody may stand inside a wall of the map or beyond the golden one, and no totem either
	{
		static int32 In = 0, Bad = 0, Past = 0, Tossed = 0, Lost = 0; static float Say = 0.f; static double Deep = 0; const float r = Ring(); const bool bGo = Ago(OverAt) > PourSecs;
		static int32 Put = 0; if (bGo && Ago(OverAt) > 8.f + 4.f*Put && Put < 4) { int32 k = 0; for (TActorIterator<AHeroCharacter> I(GetWorld()); I; ++I) if (!I->bAway && !I->bDown && I->TossT < 0.f && k++ == 2 + Put) { I->SetActorLocation(Put%2 ? I->GetActorLocation() - FVector(0, 0, 2500) : FBarrow::W(41, -8) + FVector(0, 0, 93), false, nullptr, ETeleportType::TeleportPhysics); UE_LOG(LogTemp, Display, TEXT("HERO zonetest: put %s %s"), *I->GetName(), Put%2 ? TEXT("under the floor") : TEXT("into the stone")); break; } Put++; }
		if (bGo) for (TActorIterator<AHeroCharacter> I(GetWorld()); I; ++I) if (!I->bAway && !I->bWait && !I->bDown) { const FVector P = I->GetActorLocation(); if (I->TossT >= 0.f) { Tossed++; continue; } In++; const double x = P.Size2D() - r; Deep = FMath::Max(Deep, x); if (x > 90.) Past++; bool bOut = !FBarrow::Walk(P); for (int k = 0; k < 8 && bOut; k++) bOut = !FBarrow::Walk(P + FRotator(0, k*45.f, 0).Vector()*45.); if (bOut && P.Z < FBarrow::Ground(P) + 60.) { if (Bad++ < 12) UE_LOG(LogTemp, Display, TEXT("HERO zonetest: %s in a wall at %.1f %.1f z %.0f"), *I->GetName(), P.Y/100, P.X/100, P.Z); } }
		if (bGo) for (int i = 0; i < 2; i++) if (!Held[i] && (TotAt[i].Size2D() > r || !FBarrow::Walk(TotAt[i]))) Lost++;
		if ((Say -= Dt) < 0.f) { Say = 15.f; UE_LOG(LogTemp, Display, TEXT("HERO zonetest: ring %.0f, %d looks, in a wall %d, past the golden wall %d (deepest %.0f), over a wall %d, totem outside %d, totems at %.0f %.0f"), r, In, Bad, Past, Deep, Tossed, Lost, TotAt[0].Size2D(), TotAt[1].Size2D()); }
	}
	for (int i = 0; i < 2; i++)
	{
		if (Held[i]) { if (!IsValid(Held[i]) || Held[i]->bAway || Held[i]->bDown) { if (IsValid(Held[i])) LetGo(Held[i]); else { Held[i] = nullptr; TotAt[i] = FBarrow::Near(TotAt[i]); TotAt[i].Z = FBarrow::Ground(TotAt[i]); } ForceNetUpdate(); } else TotAt[i] = Held[i]->GetActorLocation(); continue; }
		// the wall sweeps a totem nobody has taken along with it
		if (OverAt != 0.f && Ago(OverAt) > PourSecs) { const float r = Ring(); if (TotAt[i].Size2D() > r - 180.f) { FVector q = FBarrow::Near(TotAt[i].GetSafeNormal2D()*FMath::Max(420.f, r - 700.f) + FVector(0, 0, FBarrow::Z0)); if (q.Size2D() > r - 200.f) q = FBarrow::Near(TotAt[i].GetSafeNormal2D()*FMath::Max(420.f, r - 1600.f) + FVector(0, 0, FBarrow::Z0)); q.Z = FBarrow::Ground(q); TotAt[i] = q; Grab[i] = 0.f; } }
		LockT[i] = FMath::Max(0.f, LockT[i] - Dt); AHeroCharacter* W = nullptr; float Bd = Reach; bool bS[2] = {}; for (TActorIterator<AHeroCharacter> I(GetWorld()); I; ++I) if (!I->bAway && !I->bWait && !I->bDown && I->TossT < 0.f) { const FVector P = I->GetActorLocation(); const float d = float(FVector::Dist2D(P, TotAt[i])); if (d > Reach || FMath::Abs(P.Z - 90. - TotAt[i].Z) > 230.) continue; bS[I->Team ? 1 : 0] = true; if (*I == GrabBy[i] ? d - 60.f < Bd : d < Bd) { Bd = d; W = *I; } }
		static const bool bNoGrab = FParse::Param(FCommandLine::Get(), TEXT("NoGrab")); if (!W || LockT[i] > 0.f || bNoGrab) { GrabBy[i] = nullptr; Grab[i] = FMath::Max(0.f, Grab[i] - Dt*3.f); continue; } if (bS[0] && bS[1]) { Grab[i] = FMath::Max(0.f, Grab[i] - Dt*.4f); continue; } if (GrabBy[i] != W) { GrabBy[i] = W; Grab[i] = 0.f; }
		const bool bHome = FVector::Dist2D(TotAt[i], FBarrow::Statue(i)) < 60.f; Grab[i] += Dt/(bHome ? .85f : .40f); if (Grab[i] >= 1.f) { Grab[i] = 0.f; GrabBy[i] = nullptr; Held[i] = W; W->Took++; ForceNetUpdate(); UE_LOG(LogTemp, Display, TEXT("HERO totem: %s taken by %s of side %d, round %d"), i ? TEXT("B") : TEXT("A"), *W->Called(), W->Team, Round); }
	}
	// nobody left on one side: over, whatever anyone is carrying
	if (!Up[0] || !Up[1]) { if ((Fell += Dt) > .8f) { UE_LOG(LogTemp, Display, TEXT("HERO round: %d over by fall, %d to %d up"), Round, Up[0], Up[1]); End(Up[0] ? 0 : Up[1] ? 1 : 2); return true; } } else Fell = 0.f;
	const int32 a = Has(0), b = Has(1); if (OverAt != 0.f) { if (a >= 2 || b >= 2) { UE_LOG(LogTemp, Display, TEXT("HERO round: %d over by two totems after %.0f s of overtime"), Round, Ago(OverAt)); End(a >= 2 ? 0 : 1); return true; } if (Till > 0.f && N >= Till) { UE_LOG(LogTemp, Display, TEXT("HERO round: %d a draw after overtime, %d to %d totems"), Round, a, b); End(2); return true; } }
	else if (Till > 0.f && N >= Till && Up[0] && Up[1]) { if (a != b) { UE_LOG(LogTemp, Display, TEXT("HERO round: %d over by the clock, %d to %d totems"), Round, a, b); End(a > b ? 0 : 1); return true; } static const bool bSoon = FParse::Param(FCommandLine::Get(), TEXT("RingNow")); OverAt = bSoon ? N - PourSecs - CloseSecs : N; Till = N + OverSecs(); ForceNetUpdate(); UE_LOG(LogTemp, Display, TEXT("HERO round: %d overtime at %d to %d totems"), Round, a, b); }
	return false;
}
/** the lifts and the Pillar */
void AHeroState::Machines(float Dt)
{
	const float N = float(GetServerWorldTimeSeconds());
	// a lift waits at the bottom. It carries up whoever steps on it, stays while they stay, and comes back down by itself once it is empty
	for (int i = 0; i < 2; i++)
	{
		if (N - LiftT[i] < 1.7f) continue; const bool bUp = (LiftUp >> i) & 1; const FVector L = FBarrow::LiftAt(i) + FVector(0, 0, bUp ? 450. : 0.); const double Wd = bUp ? 385. : 285.; bool b = false; for (TActorIterator<AHeroCharacter> I(GetWorld()); I; ++I) if (!I->bAway && !I->bDown && !I->bWait) { const FVector P = I->GetActorLocation() - L; if (FMath::Abs(P.X) < Wd && FMath::Abs(P.Y) < Wd && P.Z < (bUp ? 420. : 190.) && P.Z > -40.) b = true; }
		StandT[i] = b ? StandT[i] + Dt : 0.f; LeftT[i] = b ? 0.f : LeftT[i] + Dt; if (bUp ? LeftT[i] > 2.5f : StandT[i] > .35f) { StandT[i] = LeftT[i] = 0.f; LiftUp ^= uint8(1 << i); LiftT[i] = N; ForceNetUpdate(); }
	}
	// -MapTest: ride a lift, work the gates, break the cracks and fell the Pillar, and say what happened
	static const bool bTry = FParse::Param(FCommandLine::Get(), TEXT("MapTest")); if (bTry && Stage == SFight) { static float Tt = 0.f; static int32 St_ = 0; const float Was = Tt; Tt += Dt; AHeroCharacter* M_ = nullptr; for (TActorIterator<AHeroCharacter> I(GetWorld()); I; ++I) if (I->IsPlayerControlled()) M_ = *I; auto At_ = [&](float t) { return Was < t && Tt >= t; }; auto Say_ = [&](const TCHAR* W) { UE_LOG(LogTemp, Display, TEXT("HERO try: %s, lift %d, shut %d, felled %d, me at %.0f"), W, LiftUp, Shut, Felled, M_ ? float(M_->GetActorLocation().Z) : 0.f); };
		if (M_ && At_(1.f)) { M_->SetActorLocation(FBarrow::LiftAt(0) + FVector(0, 0, 96)); Say_(TEXT("on the low lift")); } if (At_(1.3f)) Say_(TEXT("standing")); if (At_(4.f)) Say_(TEXT("after the ride")); if (At_(5.f)) { Pull(2); Pull(3); Say_(TEXT("both chains pulled")); } for (int k = 0; k < 2; k++) if (M_ && At_(20.f + 3.f*k)) { M_->SetActorLocation(FBarrow::Statue(k) + FVector(k ? -150 : 150, 0, 100)); Say_(k ? TEXT("at totem B") : TEXT("at totem A")); } if (M_ && At_(26.f)) UE_LOG(LogTemp, Display, TEXT("HERO try: holding A %d, B %d"), Held[0] == M_, Held[1] == M_); if (M_ && At_(7.2f)) { M_->SetActorLocation(FBarrow::W(-8, 5.5) + FVector(0, 0, 100)); Say_(TEXT("stepped off")); } if (At_(12.4f)) Say_(TEXT("lift left alone")); if (At_(8.f)) { Pull(2); Pull(3); Say_(TEXT("pulled again")); } for (int k = 0; k < 4; k++) if (At_(10.f + k)) { Harm(k, 20.f, FBarrow::Mid(k), FVector(1, 0, 0)); Say_(TEXT("struck")); } if (Tt > 15.f && !Felled && int(Tt*4.f) != int(Was*4.f)) { Harm(FBarrow::Pillar, 16.f, FBarrow::LiftAt(0), FVector(1, 0, 0)); Say_(TEXT("struck the Pillar")); } }
	if (Felled && !bCrushed && N - FellT > 1.72f) { bCrushed = true; const double s = Felled == 1 ? 1. : -1.; for (TActorIterator<AHeroCharacter> I(GetWorld()); I; ++I) if (!I->bAway && !I->bDown) { const FVector P = I->GetActorLocation(); const double y = P.X*s; if (y > 150. && y < 2400. && FMath::Abs(P.Y) < 430. && P.Z < FBarrow::Z0 + 700.) { FHeroHit H; H.Damage = FMath::Abs(P.Y) < 260. ? 60.f : 22.f; H.bHeavy = H.bNoBlock = true; H.Pal = PalStone; H.Cast = CQuake; H.From = FVector(P.X, 0, P.Z); H.Push = FVector(0, P.Y >= 0 ? 1150. : -1150., 520.); I->Resolve(H); } } }
}
void AHeroState::Fresh() { if (HasAuthority()) { const float N = float(GetServerWorldTimeSeconds()); for (int i = 0; i < 2; i++) { Held[i] = GrabBy[i] = nullptr; Grab[i] = LockT[i] = 0.f; TotAt[i] = FBarrow::Statue(i); } OverAt = 0.f; Bearer = WorkBy = nullptr; LitAt = -1; LitT = BurnBy = Work = 0.f; bHalf = false; FireEnd = 0; Fanned = 0; FanAt = -99.f; Felled = 0; FellT = -99.f; PostHp = 40.f; LiftUp = 0; LiftT[0] = LiftT[1] = N - 99.f; Shut = 3; ThingHp[0] = ThingHp[1] = 9.f; ThingHp[2] = ThingHp[3] = 16.f; for (float& p : PullAt) p = -9.f; ForceNetUpdate(); } }
/** every machine lays the map out for itself, as soon as it knows which one it is */
void AHeroState::Lay()
{
	const bool bWant = Stage != SOff && Rules[RMap] == 0; FBarrow::Fence(bWant && Area < FBarrow::Parts ? int32(Area) : -1, Ring()); if (bWant != bLaid) { bLaid = bWant; if (AHeroMap* M = AHeroMap::Get(GetWorld(), bWant)) M->Show(bWant); Seen = Shut; if (AHeroMap* M = AHeroMap::Get(GetWorld())) for (int i = 0; i < 4; i++) M->Set(i, (Shut >> i) & 1, true);
		// on a friend's machine he may have been put in his place before the map was there, at the wrong height: once more, now that it is
		if (bWant && GetNetMode() == NM_Client && (Stage == SReady || Stage == SFight)) for (TActorIterator<AHeroCharacter> I(GetWorld()); I; ++I) if (I->IsLocallyControlled() && !I->bDown && !I->bAway && !I->Home.IsNearlyZero()) { I->PlaceAt(I->Home, I->HomeYaw); if (Stage == SReady) I->Rise(); UE_LOG(LogTemp, Display, TEXT("HERO net: the map came after him, placed again at %.0f"), I->GetActorLocation().Z*.01); } }
	if (AHeroTotems* A = AHeroTotems::Get(GetWorld(), bLaid)) A->Show(bLaid && FBarrow::bOn && !Rules.Flame());
	if (AHeroFires* A = AHeroFires::Get(GetWorld(), bLaid && Rules.Flame())) A->Show(bLaid && FBarrow::bOn && Rules.Flame());
	if (bLaid) if (AHeroMap* M = AHeroMap::Get(GetWorld())) { for (int i = 0; i < 2; i++) M->Wake(i, Rules.Totems() && !Held[i] && FVector::Dist2D(TotAt[i], FBarrow::Statue(i)) < 60.f ? 1.f : 0.f, false); { float a[2]; for (int i = 0; i < 2; i++) { const float k = FMath::SmoothStep(0.f, 1.f, FMath::Clamp(Ago(LiftT[i])/1.5f, 0.f, 1.f)); a[i] = (LiftUp >> i) & 1 ? k : 1.f - k; } M->Raise(a[0], a[1]); } M->Fell(Felled, Ago(FellT)); { static const bool bPn = FParse::Param(FCommandLine::Get(), TEXT("PenTest")); M->Pen(true, true); (void)bPn; } for (int i = 0; i < 2; i++) if (LiftT[i] != LiftWas[i]) { LiftWas[i] = LiftT[i]; if (Ago(LiftT[i]) < 1.f) M->Play(TEXT("LiftRun"), FBarrow::LiftAt(i), 1.f, i ? 1.f : .94f, 70.f); } }
	if (bLaid && Seen != Shut) { if (AHeroMap* M = AHeroMap::Get(GetWorld())) for (int i = 0; i < 4; i++) if ((Seen ^ Shut) & (1 << i)) M->Set(i, (Shut >> i) & 1, false); Seen = Shut; }
}
void AHeroState::Off() { if (Stage != SOff) Go(SOff, 0.f); }
void AHeroState::Begin(AHeroCharacter* P)
{
	if (!P || !HasAuthority()) return; Stage = SReady; Lay(); const int32 Most = FMath::Max(Rules.SoloMates() + (Rules[RYou] ? 0 : 1), Rules[RFoes]); P->PlaceAt(Seat(0, 0, Most, P->GetActorLocation().Z), 0.f); AHeroFoe::Fill(P, false); Points[0] = Points[1] = 0; { int32 v = 0; if (FParse::Value(FCommandLine::Get(), TEXT("PointsAt="), v)) Points[0] = Points[1] = v; } Round = 0; Won = 2; Began = float(GetServerWorldTimeSeconds()); Next();
}
void AHeroState::Open() { Began = float(GetServerWorldTimeSeconds()); Stage = SReady; Lay(); static const int32 At_ = [] { int32 v = 0; FParse::Value(FCommandLine::Get(), TEXT("PointsAt="), v); return v; }(); Points[0] = Points[1] = At_; Round = 0; Won = 2; Next(); }
void AHeroState::Again() { for (TActorIterator<AHeroCharacter> I(GetWorld()); I; ++I) { I->Downs = I->Outs = I->Dealt = I->Took = 0; }
	// the podium moved everybody: back to the two sides
	if (Rules[RMap] != 0) { TArray<AHeroCharacter*> Sd[2]; for (TActorIterator<AHeroCharacter> I(GetWorld()); I; ++I) if (!I->bAway && !I->bWait && !I->bPosed) Sd[I->Team ? 1 : 0].Add(*I); const int32 Most = FMath::Max(Sd[0].Num(), Sd[1].Num()); for (int s = 0; s < 2; s++) for (int32 k = 0; k < Sd[s].Num(); k++) { Sd[s][k]->Home = Seat(s, k, Most, Sd[s][k]->GetActorLocation().Z); Sd[s][k]->HomeYaw = s ? 180.f : 0.f; } }
	Open();
}
// everybody comes down out of the light again, whole, on his own side
void AHeroState::Next()
{
	Fresh(); Round++;
	// another part of the map every round, all of them once before one comes back
	if (Rules.Fenced()) { static const int32 Only = [] { int32 q = -1; FParse::Value(FCommandLine::Get(), TEXT("Area="), q); return q; }(); if (!Bag.Num()) { for (int32 i = 0; i < FBarrow::Parts; i++) Bag.Insert(i, FMath::RandRange(0, Bag.Num())); if (Bag.Last() == AreaWas) Bag.Swap(0, Bag.Num() - 1); } AreaWas = Only >= 0 ? Only : Bag.Pop(); Area = uint8(AreaWas); OverAt = float(GetServerWorldTimeSeconds()); FBarrow::Fence(Area, Ring()); UE_LOG(LogTemp, Display, TEXT("HERO round: %d is fought in %s"), Round, FBarrow::Part(Area).Name); } else Area = 255;
	Seats(); for (TActorIterator<AHeroCharacter> I(GetWorld()); I; ++I) { AHeroCharacter* H = *I; if (H->bAway || H->bWait || H->bPosed) continue; if (H->Net()) H->MultiRise(H->Home, H->HomeYaw); else { H->PlaceAt(H->Home, H->HomeYaw); H->Rise(); if (AHeroFoe* F = Cast<AHeroFoe>(H)) F->Fresh(); } } Snatch(); Up_.Reset(); ReadyN = 0; Go(SReady, !Rules.Rounds() ? FMath::Min(3.4f, Rules.Gap()) : Round <= 1 ? FMath::Min(20.f, Rules.Gap()) : Rules.Gap());
}
void AHeroState::Podium(FVector& C, float& Yaw) { if (FBarrow::bOn) { C = FBarrow::W(-66, 3, 0); C.Z = FBarrow::Ground(C); Yaw = 90.f; } else { C = FVector(0, 0, 0); Yaw = 0.f; } }
// the match is over: the winners come down out of the light once more, side by side, in front of everybody; the others out of sight
void AHeroState::Final()
{
	Lasted = float(GetServerWorldTimeSeconds()) - Began; for (int i = 0; i < 2; i++) { Held[i] = GrabBy[i] = nullptr; Grab[i] = 0.f; TotAt[i] = FBarrow::Statue(i); } OverAt = 0.f; Area = 255; FBarrow::Fence(-1, 0.f); FVector C; float Yw; Podium(C, Yw); const FVector F = FRotator(0, Yw, 0).Vector(), S(-F.Y, F.X, 0); TArray<AHeroCharacter*> In; int32 Lo = 0;
	for (TActorIterator<AHeroCharacter> I(GetWorld()); I; ++I) if (!I->bAway && !I->bWait && !I->bPosed && (Won == 2 || (I->Team ? 1 : 0) == Won)) In.Add(*I); In.Sort([](const AHeroCharacter& a, const AHeroCharacter& b) { return a.Took*60.f + a.Downs*70.f + a.Dealt > b.Took*60.f + b.Downs*70.f + b.Dealt; });
	auto Put = [&](AHeroCharacter* H, FVector P) { P.Z = H->GetActorLocation().Z; if (FBarrow::bOn) P.Z = FBarrow::Ground(P) + 94.; if (H->Net()) H->MultiRise(P, Yw); else { H->PlaceAt(P, Yw); H->Rise(); if (AHeroFoe* B = Cast<AHeroFoe>(H)) B->Fresh(); } };
	for (int32 k = 0; k < In.Num(); k++) { const int32 j = k%5, r = k/5; const float x = ((j + 1)/2)*(j%2 ? -1.f : 1.f)*205.f, b = ((j + 1)/2)*48.f + r*230.f; Put(In[k], C + S*x - F*b); }
	for (TActorIterator<AHeroCharacter> I(GetWorld()); I; ++I) if (!I->bAway && !I->bWait && !I->bPosed && !In.Contains(*I)) Put(*I, C - F*(FBarrow::bOn ? -12500. : 5200.) + S*(Lo++*220. - 440.)); Go(SEnd, 0.f);
}
// a round nobody wins gives both sides the point, so the match always moves on
void AHeroState::End(uint8 W) { Won = W; if (W < 2) Points[W]++; else { Points[0]++; Points[1]++; } Go(SOver, 3.8f); }
/** somebody has the points they play to, and is ahead */
bool AHeroState::Settled() const { return Rules.Goal() && FMath::Max(Points[0], Points[1]) >= Rules.Goal() && Points[0] != Points[1]; }
float AHeroState::OverSecs() { static float S = -1.f; if (S < 0.f) { S = 180.f; FParse::Value(FCommandLine::Get(), TEXT("OverSecs="), S); } return S; }
void AHeroState::Downed(AHeroCharacter* Who) { LetGo(Who); if (HasAuthority() && Who && Stage == SFight && !Rules.Rounds()) { Points[Who->Team ? 0 : 1]++; ForceNetUpdate(); } }
void AHeroState::Tick(float Dt)
{ CSV_SCOPED_TIMING_STAT(Hero, Rules);
	Super::Tick(Dt); Lay(); if (!HasAuthority() || Stage == SOff) return; const float N = float(GetServerWorldTimeSeconds());
	// alone, a menu stops the clock
	if (GetNetMode() == NM_Standalone) if (const APlayerController* PC = GetWorld()->GetFirstPlayerController()) if (const AHeroCharacter* P = Cast<AHeroCharacter>(PC->GetPawn())) { if (P->bPosed) { Off(); return; } if (P->bMenu && Stage != SEnd) { if (Till > 0.f) Till += Dt; if (OverAt != 0.f) OverAt += Dt; return; } }
	int32 In[2] = {}, Up[2] = {}; float Hp[2] = {}; for (TActorIterator<AHeroCharacter> I(GetWorld()); I; ++I) if (!I->bAway && !I->bWait) { const int32 t = I->Team ? 1 : 0; In[t]++; if (!I->bDown) { Up[t]++; Hp[t] += I->Health; } }
	auto More = [](float a, float b) { return uint8(a > b ? 0 : b > a ? 1 : 2); };
	if (Stage == SReady)
	{
		// once every person says so there is nothing to wait for
		int32 n = 0, r = 0; for (TActorIterator<AHeroCharacter> I(GetWorld()); I; ++I) if (!I->bPuppet && !I->bAway && !I->bWait) { n++; r += Up_.Contains(*I); } PeopleN = uint8(n); ReadyN = uint8(r); if (n > 0 && r >= n && Till - N > 3.4f) { Till = N + 3.4f; ForceNetUpdate(); } if (N >= Till) { if (OverAt != 0.f) OverAt = N - PourSecs; Go(SFight, Rules.Limit()); }
	}
	else if (Stage == SFight)
	{
		// -FenceTest: is anybody past the wall, inside a stone, or lost
		static const bool bFt = FParse::Param(FCommandLine::Get(), TEXT("FenceTest")); if (bFt && FBarrow::Reg >= 0) { static int32 Lk = 0, Past = 0, Stone = 0, Over = 0; static double Deep = 0.; static float Sy = 5.f; static float Met = -1.f; static int32 Rw = 0; if (Rw != Round) { Rw = Round; Met = -1.f; } for (TActorIterator<AHeroCharacter> I(GetWorld()); I; ++I) if (!I->bAway && !I->bWait && !I->bDown) { const FVector P = I->GetActorLocation(); Lk++; if (I->TossT >= 0.f) { Over++; continue; } const double x = -FBarrow::Edge(P); Deep = FMath::Max(Deep, x); if (x > 90.) Past++; if (FBarrow::Solid(P) && P.Z < FBarrow::Ground(P) + 40.) Stone++; if (Met < 0.f && I->Health < 99.f) { Met = Ago(OverAt) - PourSecs; UE_LOG(LogTemp, Display, TEXT("HERO fence: first blow in %s after %.0f s"), FBarrow::Part(FBarrow::Reg).Name, Met); } } if ((Sy -= Dt) < 0.f) { Sy = 15.f; UE_LOG(LogTemp, Display, TEXT("HERO fence: %s ring %.0f, %d looks, past %d (deepest %.0f), in stone %d, lifted %d"), FBarrow::Part(FBarrow::Reg).Name, Ring(), Lk, Past, Deep, Stone, Over); } }
		const bool bTime = Till > 0.f && N >= Till; if (FBarrow::bOn) Machines(Dt); if (Rules.Totems() && FBarrow::bOn) { const int32 Uq[2] = { In[0] ? Up[0] : 1, In[1] ? Up[1] : 1 }; Totems(Dt, Uq); } else if (Rules.Flame() && FBarrow::bOn) { const int32 Uq[2] = { In[0] ? Up[0] : 1, In[1] ? Up[1] : 1 }; Flames(Dt, Uq); }
		else if (Rules.Rounds())
		{
			// a breath after the last one falls, in case both go down together
			if (In[0] && In[1] && (!Up[0] || !Up[1])) { if ((Fell += Dt) > .8f) End(Up[0] ? 0 : Up[1] ? 1 : 2); } else { Fell = 0.f; if (bTime) End(Up[0] != Up[1] ? More(float(Up[0]), float(Up[1])) : More(Hp[0], Hp[1])); }
		}
		else if (bTime || (Rules.Goal() && FMath::Max(Points[0], Points[1]) >= Rules.Goal())) { Won = More(float(Points[0]), float(Points[1])); Final(); }
	}
	else if (Stage == SOver && N >= Till) { if (Settled()) { Won = More(float(Points[0]), float(Points[1])); Final(); } else Next(); }
}
