#include "HeroRules.h"
#include "HeroCast.h"
#include "HeroCharacter.h"
#include "HeroFoe.h"
#include "HeroMap.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Net/UnrealNetwork.h"

#define T_(x) TEXT(x)
const FRuleInfo& FHeroRules::Info(int32 i)
{
	static const FRuleInfo L[RuleN] = {
		{ T_("Map"), 2, 1, { T_("Barrow"), T_("Colosseum") } },
		{ T_("Bots on your side"), 5, 0, { T_("None"), T_("1"), T_("2"), T_("3"), T_("4") } },
		{ T_("Bots against you"), 6, 1, { T_("None"), T_("1"), T_("2"), T_("3"), T_("4"), T_("5") } },
		{ T_("Your bots are"), 4, 1, { T_("Easy"), T_("Normal"), T_("Hard"), T_("Brutal") } },
		{ T_("Their bots are"), 4, 1, { T_("Easy"), T_("Normal"), T_("Hard"), T_("Brutal") } },
		{ T_("Bots"), 2, 0, { T_("Fight"), T_("Stand still") } },
		{ T_("You"), 2, 0, { T_("Fight"), T_("Watch") } },
		{ T_("Even up the sides"), 2, 1, { T_("Off"), T_("With bots") } },
		{ T_("When someone goes down"), 4, 0, { T_("Out for the round"), T_("Back in 3 s"), T_("Back in 6 s"), T_("Back in 10 s") } },
		{ T_("Play to"), 8, 0, { T_("No end"), T_("1 point"), T_("3 points"), T_("5 points"), T_("7 points"), T_("10 points"), T_("15 points"), T_("25 points") } },
		{ T_("Time limit"), 6, 0, { T_("None"), T_("1 minute"), T_("2 minutes"), T_("3 minutes"), T_("5 minutes"), T_("10 minutes") } },
		{ T_("Change spells"), 2, 0, { T_("Any time"), T_("Between rounds") } },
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
		{ T_("Damage spells"), 2, 1, { T_("Off"), T_("On") } }, { T_("Control spells"), 2, 1, { T_("Off"), T_("On") } }, { T_("Shield spells"), 2, 1, { T_("Off"), T_("On") } }, { T_("Recon spells"), 2, 1, { T_("Off"), T_("On") } }, { T_("Heal spells"), 2, 1, { T_("Off"), T_("On") } },
		{ T_("Ultimate"), 2, 1, { T_("Off"), T_("On") } },
		{ T_("Ultimate needs"), 4, 1, { T_("1 enemy's health"), T_("2 enemies' health"), T_("3 enemies' health"), T_("4 enemies' health") } },
		{ T_("Ultimate starts full"), 2, 0, { T_("Off"), T_("On") } },
		{ T_("Dashes"), 4, 2, { T_("None"), T_("One"), T_("Two"), T_("Endless") } },
		{ T_("A dash is back in"), 4, 1, { T_("1 second"), T_("2 seconds"), T_("3 seconds"), T_("5 seconds") } },
		{ T_("Gravity"), 2, 0, { T_("Normal"), T_("Low") } },
		{ T_("A round is won by"), 2, 0, { T_("Waking a statue"), T_("Last side standing") } } };
	return L[FMath::Clamp(i, 0, RuleN - 1)];
}
#undef T_
FHeroRules::FHeroRules() { V.SetNum(RuleN); for (int i = 0; i < RuleN; i++) V[i] = uint8(Info(i).Base); }
void FHeroRules::Set(int32 i, int32 v) { if (V.IsValidIndex(i)) V[i] = uint8(FMath::Clamp(v, 0, Info(i).N - 1)); }
// two choices flip, longer lists stop at their ends
void FHeroRules::Step(int32 i, int32 d) { const int32 n = Info(i).N; Set(i, n == 2 ? 1 - (*this)[i] : (*this)[i] + d); }
FString FHeroRules::Write() const { FString S; for (int i = 0; i < RuleN; i++) S += TCHAR('a' + (*this)[i]); return S; }
void FHeroRules::Read(const FString& S) { if (S.Len() == RuleN || S.Len() == RuleN - 1) { for (int i = 0; i < S.Len(); i++) Set(i, S[i] - 'a'); if (S.Len() < RuleN) Set(RMap, 1); } }
namespace { template<int32 N> float Of_(const float (&L)[N], int32 i) { return L[FMath::Clamp(i, 0, N - 1)]; } }
float FHeroRules::Hp(int32 Team) const { static const float L[] = { .5f, .75f, 1.f, 1.5f, 2.f, 3.f }; return Of_(L, (*this)[Team == 1 ? RHpB : RHpA]); }
float FHeroRules::Dmg() const { static const float L[] = { .5f, .75f, 1.f, 1.25f, 1.5f, 2.f }; return Of_(L, (*this)[RDmg]); }
float FHeroRules::Heal() const { static const float L[] = { 0.f, .5f, 1.f, 1.5f, 2.f }; return Of_(L, (*this)[RHeal]); }
float FHeroRules::Push() const { static const float L[] = { 0.f, .5f, 1.f, 1.5f, 2.f }; return Of_(L, (*this)[RPush]); }
float FHeroRules::Wait() const { static const float L[] = { 2.f, 1.f, .5f, .33f, .06f }; return Of_(L, (*this)[RWait]); }
float FHeroRules::HeatSecs() const { static const float L[] = { 2.f, 3.f, 4.f, 6.f }; return Of_(L, (*this)[RHeatSecs]); }
float FHeroRules::ShieldSecs() const { static const float L[] = { 2.f, 5.f, 8.f, 12.f }; return Of_(L, (*this)[RShieldBack]); }
float FHeroRules::DashSecs() const { static const float L[] = { 1.f, 2.f, 3.f, 5.f }; return (*this)[RDash] == 3 ? .1f : Of_(L, (*this)[RDashBack]); }
float FHeroRules::Limit() const { static const float L[] = { 0.f, 60.f, 120.f, 180.f, 300.f, 600.f }; if (Wakes() && Rounds() && !(*this)[RTime]) return 105.f; return Of_(L, (*this)[RTime]); }
int32 FHeroRules::Goal() const { static const int32 L[] = { 0, 1, 3, 5, 7, 10, 15, 25 }; return L[FMath::Clamp((*this)[RTo], 0, 7)]; }
float FHeroRules::Back() const { static const float L[] = { 0.f, 3.f, 6.f, 10.f }; return Of_(L, (*this)[RBack]); }
int32 FHeroRules::KindOf(int32 C)
{
	switch (C) { case CIce: case CQuake: case CSnap: case CTether: case CSmoke: case CCage: case CFlip: case CStill: return 1; case CSanc: case CWall: case CBronze: case CMirror: return 2; case CPrints: case CEye: case CCry: case CBorrow: return 3; case CMend: case CLight: case CRenew: case CSteal: return 4; case CArrow: return -1; default: return C >= 0 && C < CastN ? 0 : -1; }
}
bool FHeroRules::Bans(int32 C) const { const int32 k = KindOf(C); return k >= 0 && !(*this)[RKind0 + k]; }

// ------------------------------------------------------------------ the match itself
AHeroState::AHeroState() { PrimaryActorTick.bCanEverTick = true; SetNetUpdateFrequency(30.f); Woken[0] = Woken[1] = 0.f; Points[0] = Points[1] = 0; }
void AHeroState::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const { Super::GetLifetimeReplicatedProps(OutLifetimeProps); DOREPLIFETIME(AHeroState, Rules); DOREPLIFETIME(AHeroState, Points); DOREPLIFETIME(AHeroState, Round); DOREPLIFETIME(AHeroState, Turn); DOREPLIFETIME(AHeroState, Stage); DOREPLIFETIME(AHeroState, Won); DOREPLIFETIME(AHeroState, Till); DOREPLIFETIME(AHeroState, Shut); DOREPLIFETIME(AHeroState, Atk); DOREPLIFETIME(AHeroState, Woken); DOREPLIFETIME(AHeroState, Risen); DOREPLIFETIME(AHeroState, RiseAt); DOREPLIFETIME(AHeroState, Lulled); DOREPLIFETIME(AHeroState, Fought); }
AHeroState* AHeroState::Get(const UObject* O) { const UWorld* W = O ? O->GetWorld() : nullptr; return W ? W->GetGameState<AHeroState>() : nullptr; }
const FHeroRules& AHeroState::Of(const UObject* O) { static const FHeroRules Usual; const AHeroState* S = Get(O); return S ? S->Rules : Usual; }
// two sides looking at each other across the sand, farther apart the more of them there are
FVector AHeroState::Seat(int32 Side, int32 k, int32 Most, float Z) { if (FBarrow::bOn) return FBarrow::Spawn(Side, k) + FVector(0, 0, 94); return FVector((Side ? 1. : -1.)*(Most <= 1 ? 1100. : Most == 2 ? 1400. : 2000.), ((k + 1)/2)*(k%2 ? 320. : -320.), Z); }
void AHeroState::Bots(const int32 (&People)[2], int32 (&Out)[2]) const
{
	for (int s = 0; s < 2; s++) Out[s] = FMath::Clamp(Rules[s ? RFoes : RMates], 0, FMath::Max(0, 5 - People[s])); if (!Rules[RFill]) return; const int32 a = People[0] + Out[0], b = People[1] + Out[1], s = a < b ? 0 : 1; Out[s] += FMath::Max(0, FMath::Min(FMath::Abs(a - b), 5 - People[s] - Out[s]));
}
void AHeroState::Go(uint8 S, float Secs) { Stage = S; Till = Secs > 0.f ? float(GetServerWorldTimeSeconds()) + Secs : 0.f; Turn++; Fell = 0.f; ForceNetUpdate(); UE_LOG(LogTemp, Display, TEXT("HERO match: stage %d round %d points %d to %d won %d"), S, Round, Points[0], Points[1], Won); }
// ---- what stands and moves in Barrow
void AHeroState::Harm(int32 i, float Dmg, const FVector& At, const FVector& Way)
{
	if (AHeroMap* M = AHeroMap::Get(GetWorld())) M->Struck(i, At, Way); if (!HasAuthority() || i < 0 || i > 3 || !(Shut & (1 << i))) return; ThingHp[i] -= Dmg; if (ThingHp[i] <= 0.f) { Shut &= ~(1 << i); PullAt[i] = 1e9f; ForceNetUpdate(); UE_LOG(LogTemp, Display, TEXT("HERO map: thing %d broken"), i); }
}
void AHeroState::Pull(int32 i)
{
	// a chain drops its gate or lifts it; a broken gate stays broken until the next round
	const float N = float(GetServerWorldTimeSeconds()); if (!HasAuthority() || i < 2 || i > 3 || N - PullAt[i] < 1.2f) return; PullAt[i] = N; Shut ^= 1 << i; ForceNetUpdate();
}
/** who starts where: attackers at the ship, defenders at the cairn; the sides change over halfway */
void AHeroState::Seats()
{
	if (!FBarrow::bOn) return; const int32 G = Rules.Goal(), Half = G > 1 ? G - 1 : 3; Atk = Rules.Wakes() ? uint8((FMath::Max(Round, 1) - 1)/Half%2) : 0; int32 k[2] = {}; for (TActorIterator<AHeroCharacter> I(GetWorld()); I; ++I) if (!I->bAway && !I->bWait && !I->bPosed) { const int32 t = I->Team ? 1 : 0, s = t == Atk ? 0 : 1; I->Home = FBarrow::Spawn(s, k[t]++) + FVector(0, 0, 94); I->HomeYaw = s ? 180.f : 0.f; }
}
/** true when the round is over because of them */
bool AHeroState::Statues(float Dt, const int32 (&Up)[2])
{
	const float N = float(GetServerWorldTimeSeconds()); const int32 D = 1 - Atk; int32 By[2][2] = {}; for (TActorIterator<AHeroCharacter> I(GetWorld()); I; ++I) if (!I->bAway && !I->bWait && !I->bDown) for (int i = 0; i < 2; i++) { const FVector S = FBarrow::Statue(i), P = I->GetActorLocation(); if (FVector::Dist2D(S, P) < Reach && FMath::Abs(P.Z - S.Z) < 320.) By[i][I->Team ? 1 : 0]++; } Fought = 0;
	if (Risen < 0)
	{
		for (int i = 0; i < 2; i++) { const bool a = By[i][Atk] > 0, d = By[i][D] > 0; if (a && d) { Fought |= 1 << i; continue; } Woken[i] = FMath::Clamp(Woken[i] + (a ? Dt/WakeSecs : -Dt/(WakeSecs*3.f)), 0.f, 1.f); if (Woken[i] >= 1.f) { Risen = int8(i); RiseAt = N + RiseSecs; Lulled = 0.f; Till = 0.f; ForceNetUpdate(); UE_LOG(LogTemp, Display, TEXT("HERO statue: %d awake, round %d"), i, Round); return false; } }
		if (!Up[Atk] || (Till > 0.f && N >= Till && Woken[0] <= 0.f && Woken[1] <= 0.f)) { UE_LOG(LogTemp, Display, TEXT("HERO statue: held, attackers up %d"), Up[Atk]); End(uint8(D)); return true; } if (!Up[D]) { if ((Fell += Dt) > .8f) { End(Atk); return true; } } else Fell = 0.f; return false;
	}
	// it is getting up: nothing but the defenders' hands on it, or its own time, ends this now
	{ const bool a = By[Risen][Atk] > 0, d = By[Risen][D] > 0; if (a && d) Fought |= 1 << Risen; else Lulled = FMath::Clamp(Lulled + (d ? Dt/LullSecs : -Dt/(LullSecs*2.f)), 0.f, 1.f); }
	if (Lulled >= 1.f) { UE_LOG(LogTemp, Display, TEXT("HERO statue: put back to sleep")); End(uint8(D)); return true; } if (N >= RiseAt || !Up[D]) { UE_LOG(LogTemp, Display, TEXT("HERO statue: risen, defenders up %d"), Up[D]); End(Atk); return true; } return false;
}
void AHeroState::Fresh() { if (HasAuthority()) { Woken[0] = Woken[1] = 0.f; Risen = -1; RiseAt = Lulled = 0.f; Fought = 0; Shut = 3; ThingHp[0] = ThingHp[1] = 9.f; ThingHp[2] = ThingHp[3] = 14.f; for (float& p : PullAt) p = -9.f; ForceNetUpdate(); } }
/** every machine lays the map out for itself, as soon as it knows which one it is */
void AHeroState::Lay()
{
	const bool bWant = Stage != SOff && Rules[RMap] == 0; if (bWant != bLaid) { bLaid = bWant; if (AHeroMap* M = AHeroMap::Get(GetWorld(), bWant)) M->Show(bWant); Seen = Shut; if (AHeroMap* M = AHeroMap::Get(GetWorld())) for (int i = 0; i < 4; i++) M->Set(i, (Shut >> i) & 1, true); }
	if (bLaid) if (AHeroMap* M = AHeroMap::Get(GetWorld())) for (int i = 0; i < 2; i++) M->Wake(i, Risen == i ? .35f + .65f*FMath::Clamp(1.f - (RiseAt - float(GetServerWorldTimeSeconds()))/RiseSecs, 0.f, 1.f) : Woken[i]*.35f, Risen == i);
	if (bLaid && Seen != Shut) { if (AHeroMap* M = AHeroMap::Get(GetWorld())) for (int i = 0; i < 4; i++) if ((Seen ^ Shut) & (1 << i)) M->Set(i, (Shut >> i) & 1, false); Seen = Shut; }
}
void AHeroState::Off() { if (Stage != SOff) Go(SOff, 0.f); }
void AHeroState::Begin(AHeroCharacter* P)
{
	if (!P || !HasAuthority()) return; Stage = SReady; Lay(); const int32 Most = FMath::Max(Rules[RMates] + (Rules[RYou] ? 0 : 1), Rules[RFoes]); P->PlaceAt(Seat(0, 0, Most, P->GetActorLocation().Z), 0.f); AHeroFoe::Fill(P, false); Points[0] = Points[1] = 0; Round = 0; Won = 2; Next();
}
void AHeroState::Open() { Stage = SReady; Lay(); Points[0] = Points[1] = 0; Round = 0; Won = 2; Next(); }
void AHeroState::Again() { for (TActorIterator<AHeroCharacter> I(GetWorld()); I; ++I) { I->Downs = I->Outs = I->Dealt = 0; } Open(); }
// everybody comes down out of the light again, whole, on his own side
void AHeroState::Next()
{
	Fresh(); Round++; Seats(); for (TActorIterator<AHeroCharacter> I(GetWorld()); I; ++I) { AHeroCharacter* H = *I; if (H->bAway || H->bWait || H->bPosed) continue; if (H->Net()) H->MultiRise(H->Home, H->HomeYaw); else { H->PlaceAt(H->Home, H->HomeYaw); H->Rise(); if (AHeroFoe* F = Cast<AHeroFoe>(H)) F->Fresh(); } } Go(SReady, 3.4f);
}
void AHeroState::End(uint8 W) { Won = W; if (W < 2) Points[W]++; Go(SOver, 3.8f); }
void AHeroState::Downed(AHeroCharacter* Who) { if (HasAuthority() && Who && Stage == SFight && !Rules.Rounds()) { Points[Who->Team ? 0 : 1]++; ForceNetUpdate(); } }
void AHeroState::Tick(float Dt)
{
	Super::Tick(Dt); Lay(); if (!HasAuthority() || Stage == SOff) return; const float N = float(GetServerWorldTimeSeconds());
	// alone, a menu stops the clock
	if (GetNetMode() == NM_Standalone) if (const APlayerController* PC = GetWorld()->GetFirstPlayerController()) if (const AHeroCharacter* P = Cast<AHeroCharacter>(PC->GetPawn())) { if (P->bPosed) { Off(); return; } if (P->bMenu && Stage != SEnd) { if (Till > 0.f) Till += Dt; return; } }
	int32 In[2] = {}, Up[2] = {}; float Hp[2] = {}; for (TActorIterator<AHeroCharacter> I(GetWorld()); I; ++I) if (!I->bAway && !I->bWait) { const int32 t = I->Team ? 1 : 0; In[t]++; if (!I->bDown) { Up[t]++; Hp[t] += I->Health; } }
	auto More = [](float a, float b) { return uint8(a > b ? 0 : b > a ? 1 : 2); };
	if (Stage == SReady) { if (N >= Till) Go(SFight, Rules.Limit()); }
	else if (Stage == SFight)
	{
		const bool bTime = Till > 0.f && N >= Till; if (Rules.Wakes() && FBarrow::bOn && Rules.Rounds()) { if (In[0] && In[1]) Statues(Dt, Up); }
		else if (Rules.Rounds())
		{
			// a breath after the last one falls, in case both go down together
			if (In[0] && In[1] && (!Up[0] || !Up[1])) { if ((Fell += Dt) > .8f) End(Up[0] ? 0 : Up[1] ? 1 : 2); } else { Fell = 0.f; if (bTime) End(Up[0] != Up[1] ? More(float(Up[0]), float(Up[1])) : More(Hp[0], Hp[1])); }
		}
		else if (bTime || (Rules.Goal() && FMath::Max(Points[0], Points[1]) >= Rules.Goal())) { Won = More(float(Points[0]), float(Points[1])); Go(SEnd, 0.f); }
	}
	else if (Stage == SOver && N >= Till) { if (Rules.Goal() && FMath::Max(Points[0], Points[1]) >= Rules.Goal()) { Won = More(float(Points[0]), float(Points[1])); Go(SEnd, 0.f); } else Next(); }
}
