#include "HeroFoe.h"
#include "HeroRules.h"
#include "HeroMap.h"
#include "HeroCape.h"
#include "HeroCast.h"
#include "HeroHUD.h"
#include "Components/CapsuleComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Kismet/GameplayStatics.h"
#include "ProfilingDebugging/CsvProfiler.h"
CSV_DECLARE_CATEGORY_EXTERN(Hero);

const TCHAR* AHeroFoe::Name(int32 Side, int32 i) { static const TCHAR* N[2][5] = { { TEXT("Iris"), TEXT("Ajax"), TEXT("Leto"), TEXT("Dion"), TEXT("Evander") }, { TEXT("Talos"), TEXT("Nyx"), TEXT("Kyros"), TEXT("Thea"), TEXT("Orion") } }; return N[Side ? 1 : 0][FMath::Clamp(i, 0, 4)]; }

namespace
{
	// how each one is used: how close, how far, and how much he likes to use it when nothing special is going on
	struct FUse { float Near, Far, Like; };
	FUse UseOf(int32 C)
	{
		switch (C) { case CSnap: return { 0, 1100, .55f }; case CQuake: return { 0, 820, .9f }; case CFist: return { 0, 1250, .85f }; case CIce: return { 0, 1500, .9f }; case CTether: return { 350, 1800, .7f }; case CChain: return { 0, 1600, .8f }; case CVolley: return { 500, 3400, .9f }; case CSeek: return { 400, 3400, .9f }; case CSteal: return { 150, 2000, .9f }; case CCage: return { 200, 2000, .5f }; case CFlip: return { 200, 2000, .7f }; case CStill: return { 300, 1500, .35f }; case CSmoke: return { 300, 1400, .30f }; case CFlame: return { 0, 1250, 1.f }; case CBlades: return { 200, 3600, .95f }; case CLash: return { 520, 1120, 1.15f }; case CRecall: return { 300, 3600, .95f }; case CThunder: return { 200, 1650, .9f }; case CChariot: return { 500, 3800, .9f }; case CSerpent: return { 500, 3600, .8f }; case CWave: return { 200, 2400, .9f }; case CBrand: return { 0, 2300, .85f }; case CHands: return { 200, 2500, .85f }; case CStar: return { 200, 1500, .85f }; case CStatue: return { 900, 9000, .8f }; case CHeaven: return { 900, 9000, .95f }; case CJudge: return { 500, 4200, .85f }; case CComet: return { 500, 6000, .85f }; default: return { 0, 0, 0 }; }
	}
	bool Heavy(int32 C) { return C == CVolley || C == CFist || C == CFlame || C == CChain || C == CSeek || C == CQuake || C == CIce || C == CLash || C == CChariot || C == CHands || C == CStatue || C == CStar || C == CSerpent || C == CWave; }
	const int32 Kits[16][5] = { { CFlame, CWall, CRenew, CCage, CThunder }, { CVolley, CMirror, CSteal, CSnap, CIce }, { CChain, CSanc, CIce, CLight, CThunder }, { CFist, CBronze, CTether, CSteal, CSnap }, { CSeek, CStill, CRenew, CQuake, CSanc }, { CHeaven, CFlip, CRenew, CBronze, CSteal }, { CFist, CMirror, CSmoke, CSteal, CIce }, { CChain, CWall, CSnap, CCry, CRenew }, { CBlades, CSanc, CThunder, CRenew, CSnap }, { CLash, CWall, CSteal, CCage, CFlip }, { CRecall, CMirror, CIce, CBrand, CSteal }, { CChariot, CTether, CRenew, CComet, CSanc }, { CSerpent, CWall, CSteal, CSnap, CChain }, { CWave, CIce, CBronze, CRenew, CThunder }, { CHands, CFlip, CMirror, CJudge, CSteal }, { CStar, CCage, CSanc, CStatue, CIce } };
	const float Late[4] = { .46f, .29f, .17f, .11f }, Sees[4] = { .45f, .78f, .95f, 1.f }, Off[4] = { 95.f, 48.f, 20.f, 9.f }, Slow[4] = { 1.7f, 1.15f, 1.f, .78f };
}
AHeroFoe::AHeroFoe() { bPuppet = true; Team = 1; AutoPossessAI = EAutoPossessAI::Disabled; GetCapsuleComponent()->SetCollisionResponseToChannel(ECC_Camera, ECR_Ignore); }
void AHeroFoe::BeginPlay() { Super::BeginPlay(); if (!HasAuthority()) return; if (AHeroBrain* B = GetWorld()->SpawnActor<AHeroBrain>()) B->Possess(this); if (Cape && Team) Cape->Dye(FLinearColor(.07f, 2.6f, 7.f)); R.Initialize(int32(FPlatformTime::Cycles()) ^ int32(GetUniqueID())); }
AHeroFoe* AHeroFoe::Put(AHeroCharacter* P, const FVector& At, float Yaw, int32 Sd, const TCHAR* Name)
{
	FVector A = At; if (A.Size2D() > 11300) { const double z = A.Z; A = A.GetSafeNormal2D()*11300.; A.Z = z; } const FTransform X(FRotator(0, Yaw, 0), A); AHeroFoe* F = P->GetWorld()->SpawnActorDeferred<AHeroFoe>(AHeroFoe::StaticClass(), X, nullptr, nullptr, ESpawnActorCollisionHandlingMethod::AlwaysSpawn); if (!F) return nullptr;
	F->Team = uint8(Sd); F->Nick = Name; F->FinishSpawning(X); F->Home = A; F->HomeYaw = Yaw; return F;
}
void AHeroFoe::Dismiss(UWorld* W) { TArray<AActor*> Gone; for (TActorIterator<AHeroFoe> I(W); I; ++I) Gone.Add(*I); for (TActorIterator<AHeroBrain> I(W); I; ++I) Gone.Add(*I); for (AActor* A : Gone) A->Destroy(); }
/** clears the arena and lets the next moment of play fill it again */
void AHeroFoe::Deal(AHeroCharacter* P)
{
	if (!P || P->Net()) return; Dismiss(P->GetWorld());
	P->bFoes = false; P->DemoFoe = nullptr; P->Downs = P->Outs = 0; P->Dealt = 0.f; if (AHeroState* St = AHeroState::Get(P)) St->Off(); if (P->bAway) { P->bAway = P->bWatch = false; P->GetCharacterMovement()->SetMovementMode(MOVE_Falling); P->SetActorLocation(P->Home, false, nullptr, ETeleportType::TeleportPhysics); P->bCam = false; }
}
void AHeroFoe::Fill(AHeroCharacter* P, bool bTest)
{
	FString D; if (bTest) { FParse::Value(FCommandLine::Get(), TEXT("HeroDemo="), D); if (D.StartsWith(TEXT("air"))) { if (AHeroFoe* X = Put(P, FVector(500, 0, P->GetActorLocation().Z), 180.f, 1, TEXT("Dummy"))) { X->bStatue = X->bStill = true; P->DemoFoe = X; } return; } if (D == TEXT("brawl") || D.StartsWith(TEXT("duel"))) bTest = false; else if (!(D.Len() == 3 && FChar::IsDigit(D[1])) && !(D.Len() == 5 && D[0] == 'x')) return; } const float Yw = bTest ? 12.f : P->GetControlRotation().Yaw; const FVector O = bTest ? FVector(-2500, 0, P->GetActorLocation().Z) : P->GetActorLocation(), F = FRotator(0, Yw, 0).Vector(), S(-F.Y, F.X, 0);
	if (bTest)
	{
		const int32 Id = D[0] == 'x' ? (FCString::Atoi(*D.Mid(1, 2)) > CStill || FCString::Atoi(*D.Mid(3, 2)) > CStill ? int32(CWave) : int32(CStill)) : FCString::Atoi(*D.Mid(1)); static const float Ds[CastN] = { 1000, 700, 700, 1050, 900, 1000, 900, 1300, 2600, 2000, 1500, 2300, 800, 900, 700, 1300, 2100, 1100, 520, 700, 1000, 1000, 800, 1100, 1300, 1800, 1500, 1500, 900, 1000, 900, 1500, 1090, 1700, 1000, 2300, 1900, 1500, 1300, 1300, 1000, 2600, 1100, 1300, 1600, 1200 }; const float N0 = Id < CastN && (Id != CArrow || D[0] == 'g') ? Ds[Id] : 800.f;
		for (int i = 0; i < 3; i++) if (AHeroFoe* X = Put(P, O + F*(i ? N0 + 330.f : N0) + S*(i == 1 ? -380. : i == 2 ? 400. : 0.), Yw + 180.f, i == 0 && (Id == CMend || Id == CLight) ? 0 : 1, TEXT("Dummy"))) { X->bStatue = X->bStill = true; if (!X->Team) { X->bHurtFriend = true; X->Health = 35.f; } X->bPaces = Id == CPrints || (Id == CStill && D[0] != 'x'); if (!i) P->DemoFoe = X; } return;
	}
	// both sides of the match, from its options
	const FHeroRules& Ru = AHeroState::Of(P); const bool bWatch_ = Ru[RYou] == 1; const int32 Nm = Ru.SoloMates(), Nf = Ru[RFoes], Most = FMath::Max(Nm + (bWatch_ ? 0 : 1), Nf); const float Z = P->GetActorLocation().Z;
	for (int s = 0; s < 2; s++) for (int i = 0; i < (s ? Nf : Nm); i++) if (AHeroFoe* X = Enlist(P, s, i, AHeroState::Seat(s, s || bWatch_ ? i : i + 1, Most, Z))) if (s && !i) P->DemoFoe = X;
	if (bWatch_) { P->bAway = true; P->WatchM = FVector(0, 0, Z); P->WatchA = 90.f; }
}
AHeroFoe* AHeroFoe::Enlist(AHeroCharacter* P, int32 s, int32 i, const FVector& At)
{
	const FHeroRules& Ru = AHeroState::Of(P); AHeroFoe* X = Put(P, At, s ? 180.f : 0.f, s, Name(s, i)); if (!X) return nullptr; X->Skill = FMath::Clamp(Ru[s ? RFoeSkill : RMateSkill], 0, 3); if (Ru[RUltStart] && Ru[RUlt]) X->Ult = 1.f;
	// standing still: one plain, one behind his shield, one who paces, and a hurt friend to practise heals on
	if (Ru.Still()) { X->bStatue = X->bStill = true; X->bAlwaysGuard = s && i%3 == 1; X->bPaces = s && i%3 == 2; if (!s) { X->bHurtFriend = true; X->Health = 35.f; } } else X->Learn(); return X;
}
void AHeroFoe::Learn()
{
	static int32 Deal_ = -1; if (Deal_ < 0) { Deal_ = R.RandRange(0, 15); FParse::Value(FCommandLine::Get(), TEXT("Kit="), Deal_); } else Deal_ = (Deal_ + 1 + R.RandRange(0, 4))%16; for (int i = 0; i < 5; i++) { Kit[i] = Kits[Deal_][i]; Cool[i] = 1.f + i*.8f; } const FHeroRules& Rl = Ru(); int32 Pals = 0; for (TActorIterator<AHeroCharacter> I(GetWorld()); I; ++I) Pals += I->Team == Team && !I->bAway; if (Pals > 1) for (int i = 0; i < 5; i++) if (Kit[i] == CRenew && R.FRand() < .5f) Kit[i] = CMend;
	if (Rl.Air()) { auto Any = [&](int32 k) { for (int j = 0; j < 400; j++) { const int32 c = Kits[R.RandRange(0, 15)][R.RandRange(0, 4)]; bool bHas = false; for (int32 q : Kit) bHas |= q == c; if (!bHas && !Rl.Bans(c) && c != CWall && FHeroRules::KindOf(c) != 3 && (k < 0 || FHeroRules::KindOf(c) == k)) return c; } return -1; }; const int32 k0 = Deal_; for (int32& q : Kit) q = -1; Kit[0] = FHeroRules::KindOf(Kits[k0][0]) == 0 ? Kits[k0][0] : Any(0); Kit[1] = Any(1); Kit[2] = Any(-1); Kit[3] = Any(-1); NextDash = T + R.FRandRange(1.f, 3.f); Minds.Reset(); return; }
	// what the match leaves out he swaps for something it allows
	for (int i = 0; i < 5; i++) if (Rl.Bans(Kit[i])) { Kit[i] = -1; const int32 a = R.RandRange(0, 79); for (int j = 0; j < 80 && Kit[i] < 0; j++) { const int32 c = Kits[(a + j)%80/5][(a + j)%5]; bool bHas = false; for (int32 k : Kit) bHas |= k == c; if (!bHas && !Rl.Bans(c)) Kit[i] = c; } }
	Fair = Kit[0] == CFlame || Kit[0] == CFist ? 900.f : Kit[0] == CLash ? 1000.f : Kit[0] == CChain || Kit[0] == CStar ? 1100.f : 1500.f; if (Rl.Spear()) { Fair = R.FRandRange(750.f, 1900.f); NextElem = T + .5f; }
}
bool AHeroFoe::Use(int32 C, float Miss)
{
	const int32 i = Has(C); if (i < 0 || Act >= 0 || !Able()) return false; bGuard = false; if (!Invoke(C)) return false; Cool[i] = AHeroHUD::Wait(C, Ru())*Slow[Skill]*Ru().Wait()*R.FRandRange(1.f, 1.2f); NextSpell = T + R.FRandRange(1.3f, 2.6f)*Slow[Skill]*FMath::Clamp(FMath::Sqrt(Ru().Wait()), .35f, 1.2f); if (Miss > 0) Sway = R.VRand()*Off[Skill]*Miss; Answers++; return true;
}
AHeroCharacter* AHeroFoe::Nearest()
{
	AHeroCharacter* B = nullptr; float Bs = 1e9f; if (Magic) for (AHeroCharacter* O : Magic->All) if (O && O->Team != Team && !O->bDown && !O->bAway && !O->bPosed && !O->bWait && (Net() || !O->bMenu)) { const float s = float(FVector::Dist2D(O->GetActorLocation(), GetActorLocation()))*(O == Foe ? .75f : 1.f)*(.6f + .4f*O->Health/100.f) + (FBarrow::bOn && FBarrow::Ray(GetActorLocation() + FVector(0, 0, 50), O->GetActorLocation() + FVector(0, 0, 40), nullptr, nullptr, nullptr, true) ? 9000.f : 0.f); if (s < Bs) { Bs = s; B = O; } } return B;
}
FVector AHeroFoe::Lead(float Sp) const { if (!Foe) return Last; const FVector P = Foe->GetActorLocation() + FVector(0, 0, 18); const float t = FMath::Min(.7f, float(FVector::Dist(P, GetActorLocation()))/Sp); FVector V = Foe->GetVelocity(); V.Z *= .4; return P + V*t*(Skill == 0 ? .35f : Skill == 1 ? .75f : 1.f); }

/** what is coming at him, and the best answer he has to it, a moment later */
void AHeroFoe::Answer(float Dt)
{
	const FVector P = GetActorLocation(); bool bBig = false; const int32 n = Magic->Coming(this, .75f, &bBig);
	// the symbol over somebody's head
	AHeroCharacter* W = nullptr; for (AHeroCharacter* O : Magic->All) if (O && O->Team != Team && O->Act >= 0 && O->ActGo < 0 && !O->bDown && FVector::Dist(O->GetActorLocation(), P) < (O->Act == CArrow ? 9000.f : 2600.f)) if (!W || Heavy(O->Act)) W = O;
	const int32 Id = W ? W->Act : -1; if (Id < 0) SawAct = -1;
	if (Id >= 0 && SawAct != Id)
	{
		SawAct = Id; if (R.FRand() < Sees[Skill])
		{
			const float Lt = Late[Skill]*R.FRandRange(.85f, 1.25f), Ds = float(FVector::Dist2D(W->GetActorLocation(), P)); const bool bAtMe = float(W->GetControlRotation().Vector()|(P - W->GetActorLocation()).GetSafeNormal()) > .82f; float Go = -1.f; const float Wd = FMath::Max(W->ActWind + W->DrawL - W->DrawT, Lt + .05f);
			switch (Id)
			{
			case CQuake: if (Ds < 1150) { Go = Wd - .08f; HopAt = 9e9f; } break;                       // the floor: be somewhere else
			case CCage: case CTether: case CFlip: if (bAtMe) Go = Wd - .02f; break;                      // a shield is no use: step out of the way as it leaves the hand
			case CIce: case CJudge: if (bAtMe || Ds < 900) Go = Wd + .02f; break;
			case CSnap: if (Ds < 900) Go = Wd - .16f; break;
			case CRenew: case CMend: case CLight: NextSpell = FMath::Min(NextSpell, T + Lt); NextBolt = FMath::Min(NextBolt, T + Lt); break;       // he heals: this is the moment
			case CBronze: NextBolt = T + 1.2f; break; case CThunder: case CWave: if (bAtMe || Ds < 1100) Go = Wd + (Id == CWave ? FMath::Clamp(Ds/1450.f - .15f, .05f, 1.2f) : -.04f); break; case CLash: if (bAtMe && Ds > 600 && Ds < 1250) Go = Wd + .10f; break; default: if (bAtMe && (Id < CSmoke || Id == CBlades || Id == CRecall || Id == CBrand)) { GuardFrom = T + FMath::Max(Lt, Wd - .22f); GuardTill = GuardFrom + (Id == CFlame ? 1.6f : Id == CHeaven || Id == CBlades ? 1.3f : .75f); } break;
			}
			if (Go >= 0) DodgeAt = T + FMath::Max(Lt, Go);
			// a spell of his own for it, if he has one ready
			if (bAtMe && Ds < 3200 && Act < 0 && (Id == CVolley || Id == CHeaven || Id == CSeek || Id == CSteal || Id == CComet || Id == CArrow || Id == CFist || Id == CFlame || Id == CChain || Id == CRecall || Id == CBlades || Id == CLash) && R.FRand() < .30f + .25f*Skill)
			{
				if (Id != CArrow && Id != CFlame && Has(CMirror) >= 0) SawBy = CMirror; else if (Has(CSanc) >= 0) SawBy = CSanc; else if (Ds > 500 && Has(CWall) >= 0) SawBy = CWall; else if ((Id == CVolley || Id == CSeek) && Has(CStill) >= 0) SawBy = CStill; else if (ShieldOut <= 0 && Has(CBronze) >= 0) SawBy = CBronze; else SawBy = -1; if (SawBy >= 0) { const float Dl = SawBy == CMirror ? FMath::Max(Lt, Wd - .20f) : Lt; NextSpell = 9e9f; PickAt = T + Dl; }
			}
		}
	}
	if (SawBy >= 0 && T > PickAt) { const int32 c = SawBy; SawBy = -1; NextSpell = T + .6f; if (Act < 0 && Use(c)) { GuardFrom = 9e9f; GuardTill = -1; } }
	// shots already in the air
	if (n > 0 && !bSawShots) { bSawShots = true; if (R.FRand() < Sees[Skill]) { if (ShieldOut <= 0 && ShieldHp > 24.f && Act < 0 && (bBig || R.FRand() < .55f)) { GuardFrom = FMath::Min(GuardFrom, T + Late[Skill]*.75f); GuardTill = FMath::Max(GuardTill, T + (bBig ? .95f : .60f)); } else if (bBig || ShieldOut > 0) DodgeAt = T + Late[Skill]*.7f; else { SideKey = R.FRand() < .5f ? -1 : 1; SideAt = T + .8f; } } } if (!n) bSawShots = false;
	// the big ones he can see for a second or two: walk out from under, and dash only when it is nearly too late
	{ float In = 0; FVector Aw; if (Magic->Doom(this, In, Aw) && (Skill || In < .7f)) { if (!bDoom) { bDoom = true; DoomSee = T + Late[Skill]*R.FRandRange(1.f, 2.2f); bBlind = R.FRand() > Sees[Skill]*1.05f; } if (T > DoomSee && !bBlind) { DoomWay = Aw; DoomT = T + .15f; if (In < .38f && (Act < 0 || ActEnd) && Able()) { GuardFrom = 9e9f; TryDash(Aw); } } } else bDoom = false; }
	if (DodgeAt > 0 && T > DodgeAt) { DodgeAt = -1.f; if (HopAt > 1e8f) HopAt = T + 5.f; if (Act < 0 || ActEnd) { const FVector To = W ? (P - W->GetActorLocation()).GetSafeNormal2D() : -GetActorForwardVector(), Sd = FVector(-To.Y, To.X, 0)*(R.FRand() < .5f ? 1. : -1.); FVector Wy = (Sd + To*(Id == CQuake || Id == CSnap ? 1.6 : .35)).GetSafeNormal(); if (FBarrow::Edge(P + Wy*600.) < (FBarrow::Reg >= 0 ? 120. : 800.)) Wy = (FBarrow::RegC - P).GetSafeNormal2D(); GuardFrom = 9e9f; TryDash(Wy); } }
}
/** presses the keys that take him that way, wherever he looks */
void AHeroFoe::Steer(const FVector& Way) { const FRotationMatrix Mx(FRotator(0, GetControlRotation().Yaw, 0)); const FVector D = Way.GetSafeNormal2D(); const float f = float(D|Mx.GetUnitAxis(EAxis::X)), r = float(D|Mx.GetUnitAxis(EAxis::Y)); for (const FKey& k : { EKeys::W, EKeys::S, EKeys::A, EKeys::D }) Held.Remove(k); if (FMath::Abs(f) > .38f) Held.Add(f > 0 ? EKeys::W : EKeys::S); if (FMath::Abs(r) > .38f) Held.Add(r > 0 ? EKeys::D : EKeys::A); }
/** one step on the way there; true when he has arrived */
bool AHeroFoe::Walk(const FVector& To, float Near)
{
	const FVector P = GetActorLocation(); bGoing = false; Block = -1; if (FVector::Dist2D(P, To) < Near && FMath::Abs(P.Z - To.Z - 92.) < 260.) { Corner.Reset(); return true; }
	// stuck on something: hop, and look for another way
	if (T > StuckT) { if (!WasAt.IsZero() && FVector::Dist2D(P, WasAt) < 60.) { JumpWant = Clock; if (++Stuck_ > 2) { FreeT = T + .7f; FreeW = FRotator(0, R.FRandRange(0.f, 360.f), 0).Vector(); } Taste = R.RandRange(1, 9999); Corner.Reset(); } else Stuck_ = 0; WasAt = P; StuckT = T + .9f; } if (T < FreeT) { Steer(FreeW); return false; }
	// one route is looked for in any one frame; whoever still has one keeps to it until it is his turn
	static uint64 Asked = 0; const bool bLost = !Corner.Num() || At_ >= Corner.Num(), bTurn = Asked != GFrameCounter; if (bLost && T < LostPath) { Steer(To - P); return false; }
	if (bLost ? bTurn : bTurn && (T > PathT || (FVector::Dist2D(To, Goal) > 300. && T > PathAsk + .45f))) { Asked = GFrameCounter; PathAsk = T; Goal = To; PathT = T + R.FRandRange(2.2f, 3.4f); At_ = 0; if (!FBarrow::Path(P, To, Corner, Leap, Taste)) { Corner.Reset(); LostPath = T + .4f; Steer(To - P); return false; } }
	if (!Corner.Num() || At_ >= Corner.Num()) { Steer(To - P); return false; }
	while (At_ < Corner.Num() - 1 && FVector::Dist2D(P, Corner[At_]) < 75. && !Leap[At_ + 1]) At_++; if (At_ < Corner.Num() - 1 && Leap[At_ + 1] && FVector::Dist2D(P, Corner[At_]) < 60.) At_++; if (At_ >= Corner.Num()) return true;
	const FVector N = Corner[At_]; Head = N; bGoing = true; if (Leap[At_] && !IsDashing()) { if (!GetCharacterMovement()->IsFalling()) { if (TryDash((N - P).GetSafeNormal2D())) { PathT = T + 1.f; return false; } if (DashWait[0] > .1f && DashWait[1] > .1f) return false; if (FVector::Dist2D(P, N) > 720.) return false; } }
	{ int32 w = -1; float t = 0; if (FBarrow::Ray(P, P + (N - P).GetClampedToMaxSize(420.) + FVector(0, 0, 30), &t, nullptr, &w) && w >= 0) Block = w; } Steer(N - P); return false;
}
/** where he ought to be: at a totem nobody of his has, after whoever took one, or well away with his own */
FVector AHeroFoe::Plan(bool bSee, bool& bStay)
{
	bStay = false; const AHeroState* S = AHeroState::Get(this); const FVector P = GetActorLocation(); if (!S) return P; int32 Me = 0; for (AHeroCharacter* O : Magic->All) if (O && O->Team == Team && O != this && O->GetUniqueID() < GetUniqueID()) Me++;
	if (RoundSeen != S->Round) { RoundSeen = S->Round; Taste = R.RandRange(1, 9999); Corner.Reset(); Post = FVector::ZeroVector; FRandomStream Q(S->Round*7919 + Team*31 + 5); const int32 a = Q.RandRange(0, 1); Site = (a + (Me%5 == 0 ? 0 : Me%5 == 1 ? 1 : Me%5 == 3 ? 1 : 0))%2; Last = FVector::ZeroVector; LostAt = -99.f; }
	if (S->Rules.Flame()) return Hearth_(S, bSee, bStay);
	if (!S->Rules.Totems()) { if (FBarrow::Edge(P) < 160.) return FBarrow::Inside(P, 700.); if (T - LostAt < 6.f && !Last.IsZero()) return FBarrow::Inside(Last, 300.); if (Post.IsZero() || T > PostT || FVector::Dist2D(P, Post) < 250.) { PostT = T + 22.f; AHeroCharacter* B = nullptr; float Bd = 1e9f; for (AHeroCharacter* O : Magic->All) if (O && O->Team != Team && !O->bDown && !O->bAway) { const float d = float(FVector::Dist2D(O->GetActorLocation(), P)); if (d < Bd) { Bd = d; B = O; } } Post = FBarrow::Inside(FBarrow::Near((B ? B->GetActorLocation() : FBarrow::RegC) + FVector(R.FRandRange(-900.f, 900.f), R.FRandRange(-900.f, 900.f), 0)), 300.); } return FBarrow::Inside(Post, 300.); }
	const float N = float(S->GetServerWorldTimeSeconds()), Rg = S->Ring(); const bool bOver = S->OverAt != 0.f; const int32 My = Team ? 1 : 0, Mine = S->Has(My), Theirs = S->Has(1 - My); auto Ours = [&](int i) { return S->Held[i] && S->Held[i]->Team == Team; }; auto In = [&](FVector q) { if (bOver && q.Size2D() > Rg - 350.f) q = FBarrow::Near(q.GetSafeNormal2D()*FMath::Max(450.f, Rg - 600.f) + FVector(0, 0, FBarrow::Z0)); return q; };
	// he has one himself: with the lead, keep out of sight on his own side; level, stay behind the others
	if (S->Carries(this) && !(bOver && Mine < 2))
	{
		const bool bLead = Mine > Theirs; if (Post.IsZero() || T > PostT || (bSee && Foe && FVector::Dist2D(Foe->GetActorLocation(), P) < 1500. && T > PostT - 5.f)) { PostT = T + R.FRandRange(7.f, 12.f); const FVector Hm = Home.GetSafeNormal2D()*(bLead ? 6800. : 4200.); float Bs = -1e9f; for (int k = 0; k < 12; k++) { const FVector q = FBarrow::Near(Hm + FVector(R.FRandRange(-2600.f, 2600.f), R.FRandRange(-5200.f, 5200.f), 0)); float s = 0; for (AHeroCharacter* O : Magic->All) if (O && O->Team != Team && !O->bDown && !O->bAway) s += FMath::Min(float(FVector::Dist2D(O->GetActorLocation(), q)), 5000.f); s -= float(FVector::Dist2D(q, P))*.35f; if (s > Bs) { Bs = s; Post = q; } } }
		bStay = bLead; return In(Post);
	}
	// what is there to take: the one he was sent for, else the other one
	int32 Want = -1; for (int k = 0; k < 2; k++) { const int32 i = (Site + k)%2; if (!Ours(i)) { Want = i; break; } } if (Want < 0) { AHeroCharacter* C = S->Held[Me%2] ? S->Held[Me%2] : S->Held[1 - Me%2]; if (C && C != this) { if (Post.IsZero() || T > PostT || FVector::Dist2D(Post, C->GetActorLocation()) > 1600.) { PostT = T + R.FRandRange(4.f, 8.f); Post = FBarrow::Near(C->GetActorLocation() + FVector(R.FRandRange(-900.f, 900.f), R.FRandRange(-900.f, 900.f), 0)); } return In(Post); } return In(Post.IsZero() ? P : Post); }
	if (AHeroCharacter* C = S->Held[Want]) return In(C->GetActorLocation() - FVector(0, 0, 90));
	// one of them goes for it with his hands, the others hold the ground round it
	const FVector St = S->TotAt[Want]; int32 First = 0; for (AHeroCharacter* O : Magic->All) if (O && O->Team == Team && O != this && !O->bDown && !O->bAway && FVector::Dist2D(O->GetActorLocation(), St) < FVector::Dist2D(P, St) - 40.) First++; if (First == 0 || bOver) { bStay = true; return St; }
	if (Post.IsZero() || T > PostT || FVector::Dist2D(Post, St) > 1900.) { PostT = T + R.FRandRange(5.f, 11.f); for (int k = 0; k < 14; k++) { const float a = R.FRand()*6.283f, d = R.FRandRange(500.f, 1500.f); const FVector q = St + FVector(FMath::Cos(a)*d, FMath::Sin(a)*d, 0); if (FBarrow::Walk(q) && FMath::Abs(FBarrow::Ground(q) - St.Z) < 200.f) { Post = FBarrow::Near(q); break; } } } return In(Post.IsZero() ? St : Post);
}
/** the round of the great fire: where he ought to be. All of them go for one of the two, and now and then one goes for the other */
FVector AHeroFoe::Hearth_(const AHeroState* S, bool bSee, bool& bStay)
{
	const FVector P = GetActorLocation(); const bool bAtk = S->Attacks(Team); static const int32 Luck = int32(FPlatformTime::Cycles() & 0xffffff); FRandomStream Q(S->Round*7919 + 31 + Luck); int32 Main = Q.RandRange(0, 1), Me = 0, Pals = 0; for (AHeroCharacter* O : Magic->All) if (O && O != this && O->Team == Team && !O->bDown && !O->bAway) { Pals++; if (O->GetUniqueID() < GetUniqueID()) Me++; } bHaste = false;
	auto Round_ = [&](const FVector& C, float A, float B, float Secs) { if (Post.IsZero() || T > PostT || FVector::Dist2D(Post, C) > B + 500.f) { PostT = T + R.FRandRange(Secs*.6f, Secs*1.4f); for (int k = 0; k < 16; k++) { const float a = R.FRand()*6.283f, d = R.FRandRange(A, B); const FVector q = C + FVector(FMath::Cos(a)*d, FMath::Sin(a)*d, 0); if (FBarrow::Walk(q) && FMath::Abs(FBarrow::Ground(q) - C.Z) < 260.f) { Post = FBarrow::Near(q); break; } } } return Post.IsZero() ? C : Post; };
	auto Beside = [&](int32 i) { const FVector C = FBarrow::Statue(i); FVector D = (P - C).GetSafeNormal2D(); if (D.IsNearlyZero()) D = FVector::ForwardVector; for (int k = 0; k < 8; k++) { const FVector q = C + D.RotateAngleAxis(k*45.*(k%2 ? 1. : -1.), FVector::UpVector)*255.; if (FBarrow::Walk(q) && FMath::Abs(FBarrow::Ground(q) - C.Z) < 120.f) return FBarrow::Near(q); } return FBarrow::Near(C + D*255.); };
	auto First = [&](const FVector& C) { for (AHeroCharacter* O : Magic->All) if (O && O->Team == Team && O != this && !O->bDown && !O->bAway && FVector::Dist2D(O->GetActorLocation(), C) < FVector::Dist2D(P, C) - 60.) return false; return true; };
	if (bAtk)
	{
		// a player on his side with the flame decides where they all go
		if (S->Bearer && S->Bearer != this && S->Bearer->IsPlayerControlled()) { const int32 b = S->SiteBy(S->Bearer->GetActorLocation(), 5200.f); if (b >= 0) Main = b; }
		if (S->Lit()) return Round_(FBarrow::Statue(S->LitAt), 420.f, 1500.f, 9.f);
		if (S->Bearer == this) { const float d = float(FVector::Dist2D(P, FBarrow::Statue(Main))); int32 Ahead = 0; for (AHeroCharacter* O : Magic->All) if (O && O != this && O->Team == Team && !O->bDown && !O->bAway) Ahead += FVector::Dist2D(O->GetActorLocation(), FBarrow::Statue(Main)) < d - 150.; bHaste = S->Left() < 24.f; if (!bHaste && Pals && !Ahead && d < 4200.f && d > 1500.f && S->Left() > 52.f) return P; bStay = true; return Beside(Main); }
		if (!S->Bearer && First(S->FlameAt)) { bStay = bHaste = true; return S->FlameAt; } const float Sp = Q.FRand(); const int32 Go = (Sp < .40f && Me >= 3) || (Sp >= .40f && Sp < .70f && Me == 3) ? 1 - Main : Main; return Round_(!S->Bearer ? S->FlameAt : FBarrow::Statue(Go), 350.f, 1500.f, 7.f);
	}
	if (S->Lit())
	{
		const FVector C = FBarrow::Statue(S->LitAt); const float Need = (S->bHalf ? .5f : 1.f)*AHeroState::DouseSecs, d = float(FVector::Dist2D(P, C)); if (S->WorkBy != this && S->BurnLeft() < Need + FMath::Max(0.f, d - 350.f)/700.f - .3f) { PostT = -1.f; bHaste = true; return FBarrow::Near(C + (P - C).GetSafeNormal2D()*FMath::Max(2400., double(d))); }
		{ int32 By = 0, On_ = 0; for (AHeroCharacter* O : Magic->All) if (O && O != this && !O->bDown && !O->bAway) { if (O->Team == Team) By += FVector::Dist2D(O->GetActorLocation(), P) < 1500.; else On_ += FVector::Dist2D(O->GetActorLocation(), C) < 2600.; } if (Skill && Pals && By < FMath::Min(Pals, On_ - 1) && d > 1900.f && d < 4200.f && S->BurnLeft() > Need + 21.f && !S->WorkBy) return P; }
		if (First(C) || S->BurnLeft() < Need + 6.f) { bStay = true; bHaste = S->BurnLeft() < 22.f; return Beside(S->LitAt); } bHaste = S->BurnLeft() < 26.f && d > 1500.f; return Round_(C, 350.f, 1200.f, 5.f);
	}
	// nothing burns yet: half of them at each. They come over when somebody lights one, or when they see more than one at the other
	bool bCome = false; const bool bMid = Skill && Me >= 2 && Pals >= 3 && Q.FRand() < .2f; int32 At = (Me + Q.RandRange(0, 1))%2; if (S->WorkBy && S->Attacks(S->WorkBy->Team)) { const int32 b = S->SiteBy(S->WorkBy->GetActorLocation()); if (b >= 0 && (Skill || FVector::Dist2D(P, FBarrow::Statue(b)) < 3500.)) { At = b; bHaste = true; } } else if (Skill) { int32 Sn[2] = {}; for (AHeroCharacter* O : Magic->All) if (O && O->Team != Team && !O->bDown && !O->bAway) for (AHeroCharacter* M : Magic->All) if (M && M->Team == Team && !M->bDown && !M->bAway && FVector::Dist2D(M->GetActorLocation(), O->GetActorLocation()) < 3000. && !Magic->Hidden(M->GetActorLocation() + FVector(0, 0, 50), O->GetActorLocation() + FVector(0, 0, 40))) { const int32 b = S->SiteBy(O->GetActorLocation(), 4200.f); if (b >= 0) Sn[b]++; break; } if (Sn[1 - At] >= (Skill > 1 ? 1 : 2) && Sn[At] == 0) { At = 1 - At; bCome = true; } else if (bMid && Sn[At]) bCome = true; }
	// two against five is not a stand: they give up the ground, meet the others halfway and come back together
	if (Skill && Pals && !S->WorkBy) { int32 En = 0, By = 1; AHeroCharacter* Mt = nullptr; double Bd = 1e18; for (AHeroCharacter* O : Magic->All) if (O && O != this && !O->bDown && !O->bAway) { const double d = FVector::Dist2D(O->GetActorLocation(), P); if (O->Team != Team) En += d < 3600. && !Magic->Hidden(P + FVector(0, 0, 50), O->GetActorLocation() + FVector(0, 0, 40)); else if (d < 1900.) By++; else if (d < Bd) { Bd = d; Mt = O; } } if (Mt && En >= By + 2) FoldT = T + 5.f; if (Mt && T < FoldT) { PostT = -1.f; bHaste = true; return Mt->GetActorLocation(); } }
	bHaste = (bCome && FVector::Dist2D(P, FBarrow::Statue(At)) > 2200.) || bHaste || S->Lead() > 0.f || S->Left() > S->Rules.Limit() - AHeroState::LeadSecs - 3.f; if (bMid && !bCome && !S->WorkBy) return Round_((FBarrow::Statue(0) + FBarrow::Statue(1))*.5, 300.f, 2200.f, 12.f); return Round_(FBarrow::Statue(At), 380.f, 1300.f, 14.f);
}
/** hands on the bowl: when nobody is looking, when a friend stands watch, or when there is no time left to be careful */
bool AHeroFoe::Tend(const AHeroState* S, bool bSee)
{
	const int32 J = S && S->Rules.Flame() ? S->Job(this) : 0; if (!J || (S->WorkBy && S->WorkBy != this && S->WorkBy->Team == Team)) { bJob = false; return false; }
	const bool bMine = S->WorkBy == this; const float Need = J == 1 ? AHeroState::LightSecs*(1.f - (bMine ? S->Work : 0.f)) : AHeroState::DouseSecs*(1.f - (bMine ? S->Work : S->bHalf ? .5f : 0.f)), Left = J == 1 ? S->Left() : S->BurnLeft();
	if (T > JobT) { JobT = T + R.FRandRange(.6f, 1.3f); int32 By = 0; for (AHeroCharacter* O : Magic->All) By += O && O != this && O->Team == Team && !O->bDown && !O->bAway && FVector::Dist2D(O->GetActorLocation(), GetActorLocation()) < 1700.; const bool bQuiet = !bSee && T - LostAt > 1.2f; bJob = Left < Need + 3.f || bQuiet || (By && R.FRand() < (bMine ? (J == 2 ? .88f : .75f) : J == 2 ? .62f : .34f)) || (bMine && Need < 1.4f) || (!bSee && R.FRand() < .5f); if (J == 2 && Left < Need - .1f) bJob = false; }
	if (!bJob) return false; if (Act >= 0 || bGuard) return true; Held.Reset(); Held.Add(EKeys::F); return true;
}
/** he presses the trigger now and lets go a moment later, or once it has gathered into a beam */
void AHeroFoe::Gather(int32 e, bool bLong) { static const float Full[4] = { .95f, .90f, .85f, 1.05f }; if (!Wield(e)) return; Elem = e; ElemE = e; ElemTill = T + (bLong ? Full[e] + R.FRandRange(.06f, .45f)*Slow[Skill] : .05f); Answers++; }
/** somebody is gathering a beam at him; and the shield that comes up at the very last moment */
void AHeroFoe::Brace()
{
	const FVector P = GetActorLocation(); AHeroCharacter* W = nullptr; float g = .3f; for (AHeroCharacter* O : Magic->All) if (O && O->Team != Team && !O->bDown) { const float c = Magic->Charge(O), d = float(FVector::Dist(O->GetActorLocation(), P)); if (c > g && d < (O->Act == CSun ? 2000.f : 5600.f) && float(O->GetControlRotation().Vector()|(P - O->GetActorLocation()).GetSafeNormal()) > .93f && !Magic->Hidden(P + FVector(0, 0, 50), O->GetActorLocation() + FVector(0, 0, 40))) { g = c; W = O; } }
	if (!W) { if (BeamSeen.IsValid() && BeamSeen->Act < 0) BeamSeen = nullptr; }
	else if (BeamSeen.Get() != W)
	{
		BeamSeen = W; const float Rm = (1.f - g)*.95f, Lt = Late[Skill]*R.FRandRange(.85f, 1.3f), q = R.FRand(); if (R.FRand() < Sees[Skill])
		{
			int32 e = -1; const float d = float(FVector::Dist(W->GetActorLocation(), P)); for (int32 k : { 0, 1, 2 }) if (ElemCd[k] <= 0.f && (k || d < 1650.f) && (e < 0 || R.FRand() < .5f)) e = k;
			if (e >= 0 && Act < 0 && Foe == W && q < .16f + .12f*Skill) { Gather(e, true); NextElem = T + 2.f; } else if (q < .74f) DodgeAt = T + FMath::Max(Lt, Rm + .04f); else if (ShieldOut <= 0.f && ShieldHp > 30.f) { GuardFrom = T + FMath::Max(Lt, Rm - .05f); GuardTill = GuardFrom + 1.35f; }
		}
	}
	if (T > PerfT && Magic->Coming(this, .55f) > 0) { static const float Ch[4] = { .02f, .07f, .20f, .42f }; PerfT = T + 1.1f; bPerf = ShieldOut <= 0.f && R.FRand() < Ch[Skill]; } if (bPerf) { if (T > PerfT) bPerf = false; else if (Magic->Coming(this, .12f) > 0) { bPerf = false; GuardFrom = T; GuardTill = T + .4f; } else GuardFrom = 9e9f; }
}
/** which of the four, and whether to let it gather */
bool AHeroFoe::Hurl(float Ds, bool bSee, bool bOpen, float Aimed)
{
	if (T < NextElem || !bSee || !Foe) return false; static const float Nr[4] = { 0.f, 0.f, 200.f, 240.f }, Fr[4] = { 3300.f, 3000.f, 5600.f, 3300.f }, Bf[4] = { 1600.f, 4200.f, 5600.f, 4300.f }; float Best = .30f; int32 Pick = -1; bool bLong = false; const bool bHim = float(Foe->GetControlRotation().Vector()|(GetActorLocation() - Foe->GetActorLocation()).GetSafeNormal()) > .9f;
	for (int32 e = 0; e < 4; e++) if (ElemCd[e] <= 0.f) { if (Ds > Nr[e] && Ds < Fr[e]) { const float s = R.FRandRange(.40f, 1.f) + (Foe->bThrown ? .4f : 0.f) + (e == 0 && Ds < 1300.f ? .12f : 0.f); if (s > Best) { Best = s; Pick = e; bLong = false; } } if (Ds > 380.f && Ds < Bf[e]) { const float s = R.FRandRange(.20f, .86f) + (bOpen ? .40f : 0.f) + (!bHim ? .18f : 0.f) + (Foe->IsGuarding() ? .1f : 0.f) + .03f*Skill - (Health < 45.f ? .2f : 0.f); if (s > Best) { Best = s; Pick = e; bLong = true; } } }
	if (Pick < 0) { NextElem = T + .25f; return false; } if (Aimed < (bLong ? .90f : .965f)) return false; Gather(Pick, bLong); if (Act < 0) { NextElem = T + .2f; return false; } NextElem = T + (bLong ? 1.6f : 0.f) + R.FRandRange(.55f, 1.6f)*Slow[Skill]; if (NextBolt < T + .5f) NextBolt = T + .5f; Sway = R.VRand()*Off[Skill]*.6f; return true;
}
/** runs whenever nobody is there to fight, and comes round a corner on one hip */
void AHeroFoe::Legs()
{
	const bool bSee = Foe && T - LostAt < .1f; const float Ds = float(FVector::Dist2D(Last, GetActorLocation())); if (T < SlideTill) { Held.Remove(EKeys::LeftShift); Held.Add(EKeys::C); return; } const bool bJust = bSee && !bSawHim; bSawHim = bSee;
	if (bJust && GetVelocity().Size2D() > 600.f && !GetCharacterMovement()->IsFalling() && R.FRand() < .12f + .16f*Skill) { SlideTill = T + R.FRandRange(.45f, .8f); Held.Remove(EKeys::LeftShift); Held.Add(EKeys::C); return; }
	if (Held.Contains(EKeys::W) && Act < 0 && !bGuard && !Held.Contains(EKeys::RightMouseButton) && (!bSee || Ds > 3000.f || (bHaste && Ds > 900.f))) Held.Add(EKeys::LeftShift);
}
void AHeroFoe::Stand_()
{
	// up to the doors, each in his own spot, looking out; now and then a step to the side
	const FVector P = GetActorLocation(); if (!FBarrow::bOn) return; if (FBarrow::Reg >= 0) { Controller->SetControlRotation(FMath::RInterpTo(Controller->GetControlRotation(), FRotator(0, HomeYaw + 14.f*FMath::Sin(T*.7f + GetUniqueID()%7), 0), .016f, 5.f)); Post = FVector::ZeroVector; Corner.Reset(); LostAt = -99.f; NextSpell = T + .8f; NextBolt = T + .5f; return; } const int32 g = Home.X > 0. ? 1 : 0; int32 Me = 0; for (AHeroCharacter* O : Magic->All) if (O && O->Team == Team && O != this && O->GetUniqueID() < GetUniqueID()) Me++; const float s = g ? 1.f : -1.f; static const float Xs[5] = { -7.9f, 7.9f, 0.f, -5.f, 5.f }; const FVector To = FBarrow::W(Xs[Me%5] + .7f*FMath::Sin(T*.31f + Me*2.f), FBarrow::GateAt[g] + s*(Me%5 > 2 ? 6.6f : 3.4f), FBarrow::GateFoot); if (FVector::Dist2D(P, To) > 90.) Steer(To - P); const FVector Lk = FVector(-s, .22f*FMath::Sin(T*.5f + Me*1.7f), 0); Controller->SetControlRotation(FMath::RInterpTo(Controller->GetControlRotation(), Lk.Rotation(), .016f, 5.f)); Post = FVector::ZeroVector; Corner.Reset(); LostAt = -99.f; NextSpell = T + .8f; NextBolt = T + .5f;
}
void AHeroFoe::Think(float Dt)
{
	if (const AHeroState* Sw = AHeroState::Get(this); Sw && Sw->Pent(Team)) { Stand_(); return; } if (Ru().Air()) { ThinkAir(Dt); return; }
	// how much of his walking gets him anywhere: said in tests
	{ static const bool bTally = FParse::Param(FCommandLine::Get(), TEXT("Paces")); if (bTally) { const FVector q = GetActorLocation(); if (!StepP.IsZero()) WalkedM += FMath::Min(200.f, float(FVector::Dist2D(q, StepP))); StepP = q; if (T > LogAt) { if (!LogP.IsZero()) UE_LOG(LogTemp, Display, TEXT("HERO paces %s walked %.0f got %.0f see %d ds %.0f at %.0f %.0f"), *Nick, WalkedM*.01f, FVector::Dist2D(q, LogP)*.01, Foe ? 1 : 0, FVector::Dist2D(Last, q)*.01, q.Y*.01, q.X*.01); LogAt = T + 6.f; LogP = q; WalkedM = 0.f; } } }
	const FVector P = GetActorLocation(); for (float& c : Cool) c = FMath::Max(0.f, c - Dt); Foe = Nearest(); Answer(Dt); const bool bSpr = Ru().Spear(); if (bSpr) Brace(); const bool bFree = Act < 0 && !IsDashing();
	const bool bSee = Foe && (!Magic->Hidden(P + FVector(0, 0, 50), Foe->GetActorLocation() + FVector(0, 0, 40)) || Foe->Seen > 0); if (bSee) { Last = Foe->GetActorLocation(); LostAt = T; } const float Ds = float(FVector::Dist2D(Last, P));
	// ---- where he looks: at you, a little off, never perfectly still
	if (T > SwayAt) { SwayAt = T + R.FRandRange(.35f, .8f); SwayTo = R.VRand()*Off[Skill]; } Sway += (SwayTo - Sway)*(1.f - FMath::Exp(-5.f*Dt)); const FVector Eye = P + FVector(0, 0, 62), At = (Act == CSteal || Act == CVolley || Act < 0 || (Act > CStatue && ActGo < 0.f && ElemTill < T + .1f) ? Lead(Act == CSun ? 3500.f : Act == CWinter ? 5000.f : Act == CTitan ? 3000.f : Act == CZeus ? 40000.f : Act == CSerpent ? 3600.f : Act == CVolley ? 2600.f : Act == CSteal ? 3100.f : 3600.f) : Foe ? Foe->GetActorLocation() : Last) + Sway; if (Foe || !Last.IsZero()) { AHeroCharacter* M = Act == CMend ? TetherWho : nullptr; Controller->SetControlRotation(FMath::RInterpTo(Controller->GetControlRotation(), ((M ? M->GetActorLocation() : At) - Eye).Rotation(), Dt, 7.f + 4.f*Skill)); }
	if (bSpr && Magic->Gathers(this)) { const float Am = float(GetControlRotation().Vector()|(At - Eye).GetSafeNormal()); if (T > ElemTill && (Am > .985f || T > ElemTill + .45f)) Magic->Click(this, false); else if (ElemTill - T > .3f && !bSee && T - LostAt > .7f) Magic->Drop(this); }
	if (bSpr && FBarrow::bOn && bFree) { const AHeroState* Sf = AHeroState::Get(this); if (Sf && Tend(Sf, bSee)) { if (Act < 0) return; } else if (Sf && Sf->Lit() && !bSee && T > FeedT && Sf->Rules.Flame() && !Sf->FireEnd) { const bool bA = Sf->Attacks(Team); const int32 e = bA ? 0 : 1; const FVector Q = FBarrow::Statue(Sf->LitAt) + FVector(0, 0, 300); if (ElemCd[e] <= 0.f && FVector::Dist2D(P, Q) < 2600. && !FBarrow::RayMap(Eye, Q, nullptr, nullptr, nullptr, false) && Clock - CastAt > .4f && Able()) { Controller->SetControlRotation((Q - Eye).Rotation()); FeedT = T + R.FRandRange(11.f, 26.f)*Slow[Skill]; Gather(e, false); if (Act >= 0) { NextElem = T + 1.f; return; } } } }
	const bool bMap = FBarrow::bOn; bool bStay = false, bPathed = false; FVector Go_ = FVector::ZeroVector; if (bMap) { Go_ = Plan(bSee, bStay); const AHeroState* S = AHeroState::Get(this); const bool bHurry = S && S->Rules.Totems() && ((S->Till > 0.f && S->Left() < 32.f && S->Has(Team ? 1 : 0) <= S->Has(Team ? 0 : 1)) || S->OverAt != 0.f) || bHaste; // can he simply walk up to him? no wall, no drop, no ledge between them
	bool bOpenWay = true; if (bSee && Foe && Ds > 500.f) { const FVector A = P - FVector(0, 0, 90), B = Foe->GetActorLocation() - FVector(0, 0, 90); const int32 n = FMath::Clamp(int32(Ds/90.f), 2, 40); float g0 = FBarrow::Ground(A); for (int i = 1; i < n && bOpenWay; i++) { FVector q = FMath::Lerp(A, B, double(i)/n); q.Z = g0; const float g = FBarrow::Ground(q); bOpenWay = FBarrow::Walk(q) && !FBarrow::Pit(q) && FMath::Abs(g - g0) < 75.f; g0 = g; } }
	const bool bFarOff = bSee && Foe && Ds > 3300.f, bRound = bSee && Foe && !bFarOff && !bOpenWay && Ds > FMath::Max(700.f, Fair*.8f); if (bRound && !bStay && !bHurry) Go_ = FBarrow::Near(Foe->GetActorLocation());
	if (!bSee || !Foe || bFarOff || bRound || (bStay && Ds > 700) || (bHurry && Ds > 900))
	{
		bPathed = true; const bool bThere = Walk(Go_, bStay ? 130.f : 170.f); const bool bBusyLook = bSee || T - LostAt < 1.6f; if (!bBusyLook && Act < 0) { FVector Lk = bThere ? FVector::ZeroVector : Head - P; if (bThere) { static const float Tn[4] = { 0.f, 95.f, 200.f, 290.f }; Lk = FRotator(0, Tn[int32(T*.55f + GetUniqueID())%4] + 40.f*FMath::Sin(T*.9f), 0).Vector(); } Lk.Z = 0; Controller->SetControlRotation(FMath::RInterpTo(Controller->GetControlRotation(), (Lk.GetSafeNormal() + FVector(0, 0, .02)).Rotation(), Dt, 6.f)); }
		if (Block >= 0 && Act < 0) { const FVector B = FBarrow::Mid(Block) + FVector(0, 0, 150); Controller->SetControlRotation((B - Eye).Rotation()); if (FVector::Dist2D(P, B) < 900. && Clock - CastAt >= Rest_ && GloveLock <= 0.f && Able()) Bolt(); }
		if (!bThere && !bSee && bGoing && Corner.Num() > At_ + 2 && FVector::Dist2D(P, Head) > 1100. && DashWait[0] <= 0.f && DashWait[1] <= 0.f && R.FRand() < Dt*.5f && Health > 40.f) TryDash((Head - P).GetSafeNormal2D());
		if (!bSee || !Foe) { if (Act < 0 && Health < 60.f && Able() && T > NextSpell && (Use(CRenew) || Use(CLight))) return; return; }
	} }
	if (!Foe) { if (T > SideAt) { SideAt = T + R.FRandRange(1.f, 2.f); SideKey = R.RandRange(-1, 1); } if (FBarrow::Reg < 0 && P.Size2D() > 9000) Held.Add(EKeys::W); return; }
	const bool bOpen = Foe->Stun > .15f || Foe->Frozen > .2f || Foe->ShieldOut > .5f || Foe->Act == CRenew || Foe->Act == CLight || Foe->Act == CEye || Foe->Act == CBorrow || Foe->Held_ || Foe->GloveLock > .8f, bHurt = Health < 48.f, bBare = ShieldOut > 0.f;
	// ---- where he stands
	const bool bBurns = Magic->InZone(CFlame, P, -1, 40) || (Magic->InZone(CIce, P, Team, 0) && Skill), bAsh = Magic->InZone(CSmoke, P, Team, 0); float Want = Fair; if (bHurt || bBare || GloveLock > 1.f) Want = FMath::Max(Want, 1700.f); else if (bOpen) Want = FMath::Min(Want, 760.f);
	if (T > SideAt) { SideAt = T + R.FRandRange(1.0f, 2.6f); const int32 Old = SideKey; SideKey = R.FRand() < .12f ? 0 : R.FRand() < .5f ? -1 : 1; if (!Old && !SideKey) SideKey = 1; } if (FBarrow::Edge(P) < (FBarrow::Reg >= 0 ? 380. : 1500.)) { const FVector In = (FBarrow::RegC - P).GetSafeNormal2D(), Rt = FRotationMatrix(FRotator(0, GetControlRotation().Yaw, 0)).GetUnitAxis(EAxis::Y); SideKey = float(In|Rt) > 0 ? 1 : -1; }
	if (T < DoomT) { const FRotationMatrix Mx(FRotator(0, GetControlRotation().Yaw, 0)); const float f = float(DoomWay|Mx.GetUnitAxis(EAxis::X)), r = float(DoomWay|Mx.GetUnitAxis(EAxis::Y)); if (FMath::Abs(f) > .35f) Held.Add(f > 0 ? EKeys::W : EKeys::S); if (FMath::Abs(r) > .35f) Held.Add(r > 0 ? EKeys::D : EKeys::A); if (Act < 0) return; }
	// the ones that need his hands while they last
	if (Act >= 0 && ActGo >= 0 && !ActEnd && Foe) { if (Act == CBlades && T > ClickAt && bSee) { ClickAt = T + R.FRandRange(.24f, .60f)*Slow[Skill]; if (Held_ == false && float(GetControlRotation().Vector()|(Foe->GetActorLocation() - Eye).GetSafeNormal()) > .97f) Magic->Click(this, bOpen && R.FRand() < .5f); } if (Act == CRecall && ActGo > .55f && T > ClickAt) { ClickAt = T + .2f; FVector Sp; if (Magic->SpearOf(this, Sp)) { const FVector c = Foe->GetActorLocation(), a = P, d = Sp - a; const float u = FMath::Clamp(float((c - a)|d)/FMath::Max(float(d.SizeSquared()), 1.f), 0.f, 1.f); if (float(FVector::Dist(a + d*u, c)) < 170.f || ActGo > 2.6f) Magic->Click(this, true); } } if (Act == CHeaven && ActGo > .50f && bSee && T > ClickAt) { ClickAt = T + .05f; const FVector d = Foe->GetActorLocation() - Eye; if (float(FVector::CrossProduct(GetControlRotation().Vector(), d).Size()) < 95.f && float(GetControlRotation().Vector()|d) > 0) Magic->Click(this, false); } if ((Act == CJudge && ActGo > .25f && T > ClickAt) || (Act == CComet && ActGo > .95f && T > ClickAt)) { ClickAt = T + .2f; Magic->Click(this, false); } if (Act == CSerpent && T > ClickAt) { ClickAt = T + .15f; FVector Sp; if (Magic->SpearOf(this, Sp) && FVector::Dist2D(Sp, Foe->GetActorLocation()) < 620) Magic->Click(this, false); } if (Act == CStar && ActGo > .8f && T > ClickAt) { ClickAt = T + .15f; FVector Sp; if (Magic->SpearOf(this, Sp) && (FVector::Dist(Sp, Foe->GetActorLocation()) < 330 || (FVector::Dist2D(Sp, Foe->GetActorLocation()) < 520 && ActGo > 2.f))) Magic->Click(this, true); } }
	if (bPathed) bGoing = false; else { if (SideKey) Held.Add(SideKey > 0 ? EKeys::D : EKeys::A); if (!bSee || Ds > Want + 260.f || bAsh) Held.Add(EKeys::W); else if (Ds < Want - 260.f) Held.Add(EKeys::S); }
	// never sideways over an edge
	if (bMap && SideKey && !bPathed) { const FVector Rt = FRotationMatrix(FRotator(0, GetControlRotation().Yaw, 0)).GetUnitAxis(EAxis::Y)*double(SideKey); const FVector q = P + Rt*130.; if (FBarrow::Pit(q) || !FBarrow::Walk(P + Rt*80.)) { SideKey = -SideKey; SideAt = T + .7f; Held.Remove(EKeys::A); Held.Remove(EKeys::D); } }
	if (bBurns && bFree) { Held.Add(EKeys::S); if (R.FRand() < Dt*2.5f) TryDash(FVector(-GetActorForwardVector().Y, GetActorForwardVector().X, 0)*(SideKey ? SideKey : 1)); }
	if (bFree && Skill && bOpen && Ds > 1300 && Fair < 1000 && !bHurt && R.FRand() < Dt*1.6f) TryDash((Last - P).GetSafeNormal2D()); if (T > HopAt) { HopAt = T + R.FRandRange(3.5f, 9.f); JumpWant = Clock; }
	// ---- the shield
	const bool bG = T > GuardFrom && T < GuardTill && Act < 0 && ShieldOut <= 0; if (T > GuardTill && GuardTill > 0) { GuardTill = -1; GuardFrom = 9e9f; } if (bG) { Held.Add(EKeys::RightMouseButton); return; } if (!bFree || !Able() || BrokeT < .95f) return;
	const float Aimed = float(GetControlRotation().Vector()|(Last + FVector(0, 0, 20) - Eye).GetSafeNormal());
	// ---- the arrow, once he has earned it: from far enough away, at somebody he can see
	if (Ult >= 1.f && Skill && bSee && Ds > 900 && Ds < AHeroMagic::ArrowFar - 300.f && Foe->Health > 22.f && T > UltAt && Aimed > .95f) { UltAt = T + .7f; if (R.FRand() < .5f && Invoke(CArrow)) { Ult = 0.f; Answers++; return; } }
	// ---- his own spells, the urgent ones first
	if (T > NextSpell && Clock - CastAt > .45f)
	{
		AHeroCharacter* Mt = nullptr; for (AHeroCharacter* O : Magic->All) if (O && O != this && O->Team == Team && !O->bDown && !O->bAway && O->Health < 62.f && FVector::Dist(O->GetActorLocation(), P) < 2300) Mt = O;
		if (Mt && Has(CMend) >= 0) { Controller->SetControlRotation((Mt->GetActorLocation() - Eye).Rotation()); if (Use(CMend)) return; }
		if (bHurt) { if (Ds > 420 && Has(CRenew) >= 0) { if (Has(CWall) >= 0 && Use(CWall)) { NextSpell = T + .1f; return; } if ((Ds > 900 || bOpen || Skill == 0 || !bSee) && Use(CRenew)) return; } if (Health < 65 && Use(CLight)) return; if (Ds < 1000 && Use(CSnap)) return; if (Ds > 500 && Use(CWall)) return; if (Use(CSanc)) return; if (Use(CBronze)) return; if (Has(CSmoke) >= 0 && Ds < 1400 && Use(CSmoke)) return; }
		if (Mt && Use(CLight)) return; if (!bSee && T - LostAt > .8f) { if (Use(CCry) || Use(CEye)) return; }
		if (Foe->IsGuarding() && Aimed > .9f) { if (Ds < 800 && Use(CFist)) return; if (Ds < 850 && Use(CQuake)) return; if (Ds < 1900 && (Use(CFlip) || Use(CTether, .3f) || Use(CCage, .3f))) return; }
		float Best = R.FRand()*.45f; int32 Pick = -1; for (int i = 0; i < Ru().Slots(); i++) if (Cool[i] <= 0 && Kit[i] >= 0) { const FUse U = UseOf(Kit[i]); if (U.Like <= 0 || Ds < U.Near || Ds > U.Far || !bSee) continue; float s = U.Like*R.FRandRange(.5f, 1.1f); if (bOpen && Heavy(Kit[i])) s += .6f; if (Kit[i] == CSteal && Health < 80) s += .5f; if (Kit[i] == CIce && Foe->Frozen > 0) s = 0; if (Kit[i] == CSnap && Ds < 500) s += .4f; if (s > Best) { Best = s; Pick = Kit[i]; } }
		if (Pick >= 0 && Aimed > .93f && Use(Pick, .6f)) return; if (Pick < 0) NextSpell = T + .3f;
	}
	if (bSpr && Clock - CastAt > .3f && GloveLock <= 0.f && Hurl(Ds, bSee, bOpen, Aimed)) return;
	// ---- the four blows, in runs, longer when it is going well
	if (bSee && Ds < 4200 && T > NextBolt && GloveLock <= 0.f && Clock - CastAt >= Rest_ && Aimed > .975f)
	{
		if (Burst_ <= 0) Burst_ = R.RandRange(2, 4) + (bOpen ? 3 : 0) + Skill; Bolt(); if (--Burst_ <= 0) NextBolt = T + R.FRandRange(.5f, 1.5f)*Slow[Skill]; else NextBolt = T + Rest_ + .02f;
	}
}
FString AHeroFoe::Doing() const { return FString::Printf(TEXT("%s hp %.0f sh %.0f/%.1f act %d used %d"), *Nick, Health, ShieldHp, ShieldOut, Act, Answers); }
void AHeroFoe::Tick(float Dt)
{ CSV_SCOPED_TIMING_STAT(Hero, Bots);
	if (Far()) { Super::Tick(Dt); return; }        // a friend's machine only shows him
	T += Dt; AHeroCharacter* P = ::Cast<AHeroCharacter>(UGameplayStatics::GetPlayerPawn(this, 0)); Held.Reset(); bAway = !Net() && P && P->bPosed;
	if (P && Controller && !bAway && !bDown)
	{
		if (bStatue)
		{
			const FVector To = (P->bAway ? FVector::ZeroVector : P->GetActorLocation()) - GetActorLocation(); FRotator Want = (To - FVector(0, 0, 47)).Rotation(); if (Frozen <= 0) Controller->SetControlRotation(FMath::RInterpTo(Controller->GetControlRotation(), Want, Dt, 9.f)); if (bAlwaysGuard) Held.Add(EKeys::RightMouseButton); if (bPaces && Able()) { Held.Add(FMath::Fmod(T, 3.6f) < 1.8f ? EKeys::D : EKeys::A); } else if (!bAlwaysGuard && Able() && FVector::Dist2D(GetActorLocation(), Home) > 160 && !P->bDemo) { const FVector B = (Home - GetActorLocation()).GetSafeNormal2D(), F = FRotator(0, Want.Yaw, 0).Vector(), S(-F.Y, F.X, 0); if ((B|F) > .4) Held.Add(EKeys::W); if ((B|F) < -.4) Held.Add(EKeys::S); if ((B|S) > .4) Held.Add(EKeys::D); if ((B|S) < -.4) Held.Add(EKeys::A); }
			if (bHurtFriend) { FullFor = Health > 88.f ? FullFor + Dt : 0.f; if (FullFor > 3.f) { Health = 35.f; FullFor = 0.f; } }
		}
		else { if (bWasDown) { bWasDown = false; NextSpell = T + R.FRandRange(1.2f, 2.2f); NextBolt = T + R.FRandRange(.8f, 1.4f); SawBy = -1; GuardFrom = 9e9f; GuardTill = DodgeAt = -1.f; } if (Magic && (Net() || !P->bMenu) && RiseT > 1.2f) { Think(Dt); if (Ru().Spear()) Legs(); } }
	}
	else if (bDown && !bWasDown) { bWasDown = true; Foe = nullptr; if (!bStatue) Learn(); }
	Super::Tick(Dt);
}
