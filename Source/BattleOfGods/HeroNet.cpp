// Playing together: how one player's hero lives on everybody else's machine, and how the host settles blows.
#include "HeroCharacter.h"
#include "HeroRules.h"
#include "HeroCape.h"
#include "HeroCast.h"
#include "HeroDash.h"
#include "HeroFoe.h"
#include "HeroHUD.h"
#include "HeroOnline.h"
#include "Components/CapsuleComponent.h"
#include "Engine/NetDriver.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/GameSession.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/PlayerState.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "Net/UnrealNetwork.h"
#include "UnrealClient.h"

namespace
{
	uint32 Ms() { return uint32((FPlatformTime::Seconds() - GStartTime)*1000.); }
	FHeroHit Open(const FHeroBlow& B) { FHeroHit H; H.From = B.From; H.Push = B.Push; H.Damage = B.Damage; H.Freeze = B.Freeze; H.Stun = B.Stun; H.Burn = B.Burn; H.Cast = B.Cast; H.Pal = B.Pal; H.bNoBlock = B.Bits & 1; H.bHeavy = B.Bits & 2; H.bCast = B.Bits & 4; H.By = B.By; return H; }
	FHeroBlow Shut(const FHeroHit& H) { FHeroBlow B; B.From = H.From; B.Push = H.Push; B.Damage = H.Damage; B.Freeze = H.Freeze; B.Stun = H.Stun; B.Burn = H.Burn; B.Cast = uint8(H.Cast); B.Pal = H.Pal; B.Bits = (H.bNoBlock ? 1 : 0) | (H.bHeavy ? 2 : 0) | (H.bCast ? 4 : 0); B.By = H.By; return B; }
	FRotator Turn(uint16 Yaw, uint16 Pitch) { return FRotator(FRotator::DecompressAxisFromShort(Pitch), FRotator::DecompressAxisFromShort(Yaw), 0); }
}
void UHeroMove::TickComponent(float Dt, ELevelTick Kind, FActorComponentTickFunction* F) { if (const AHeroCharacter* H = Cast<AHeroCharacter>(CharacterOwner)) if (H->Far()) { ConsumeInputVector(); return; } Super::TickComponent(Dt, Kind, F); }
void AHeroCharacter::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const { Super::GetLifetimeReplicatedProps(OutLifetimeProps); DOREPLIFETIME(AHeroCharacter, Health); DOREPLIFETIME(AHeroCharacter, Team); DOREPLIFETIME(AHeroCharacter, Downs); DOREPLIFETIME(AHeroCharacter, bWait); DOREPLIFETIME(AHeroCharacter, Code); DOREPLIFETIME(AHeroCharacter, Outs); DOREPLIFETIME(AHeroCharacter, Dealt); DOREPLIFETIME(AHeroCharacter, Took); DOREPLIFETIME(AHeroCharacter, Nick); DOREPLIFETIME(AHeroCharacter, bStill); DOREPLIFETIME_CONDITION(AHeroCharacter, Sync, COND_SkipOwner); }
void AHeroCharacter::EndPlay(const EEndPlayReason::Type Why) { if (Why == EEndPlayReason::Destroyed) { if (IsValid(Magic)) Magic->Forget(this); if (IsValid(Dash)) Dash->Destroy(); if (IsValid(Cape)) Cape->Destroy(); } Super::EndPlay(Why); }
FString AHeroCharacter::Called() const { if (Here()) return TEXT("You"); if (bPuppet) return Nick; const APlayerState* P = GetPlayerState(); return P ? P->GetPlayerName() : FString(TEXT("Player")); }

// ---------------------------------------------------------------- where he is
uint16 AHeroCharacter::KeyBits() const { return (Sliding() ? 64 : 0) | (Walling() ? 128 : 0) | (KeyDown(EKeys::F) ? 256 : 0) | (bRun ? 512 : 0) | (KeyDown(EKeys::W) ? 1 : 0) | (KeyDown(EKeys::S) ? 2 : 0) | (KeyDown(EKeys::A) ? 4 : 0) | (KeyDown(EKeys::D) ? 8 : 0) | (KeyDown(EKeys::RightMouseButton) ? 16 : 0) | (KeyDown(EKeys::LeftControl) || KeyDown(EKeys::C) ? 32 : 0); }
void AHeroCharacter::SendSync()
{
	const double N = FPlatformTime::Seconds(); if (N - SentAt < 1./62.) return; SentAt = N; const FRotator R = GetControlRotation(); FHeroSync S; S.Feet = Spot(4); S.Vel = GetVelocity(); S.Eye = AimEye; S.Mark = Magic ? Magic->MarkOf(this) : FVector::ZeroVector; S.Yaw = FRotator::CompressAxisToShort(R.Yaw); S.Pitch = FRotator::CompressAxisToShort(R.Pitch); S.At = Ms(); S.Keys = KeyBits(); S.Mode = uint8(GetCharacterMovement()->MovementMode);
	if (HasAuthority()) Sync = S; else ServerSync(S);
}
void AHeroCharacter::ServerSync_Implementation(const FHeroSync& S) { Sync = S; Heard(S); }
void AHeroCharacter::Heard(const FHeroSync& S)
{
	if (S.At == 0 || Here()) return; const double N = FPlatformTime::Seconds(), O = S.At*.001 - N; if (N < DeafTill && FVector::Dist(S.Feet, Home) > 700.) return; if (Snaps.Num() && int32(S.At - Snaps.Last().At) <= 0) return;
	// his clock against ours: the quickest message is the truest one, and how late the others come sets how far behind we play him
	if (!bHeard || O > SyOff || FMath::Abs(O - SyOff) > .6) SyOff = O; else SyOff += (O - SyOff)*.002; bHeard = true; SyJit += (FMath::Min(SyOff - O, .2) - SyJit)*.05; SyDelay += (FMath::Clamp(.030 + 2.4*SyJit, .040, .160) - SyDelay)*.03; Snaps.Add(S); if (Snaps.Num() > 40) Snaps.RemoveAt(0);
}
void AHeroCharacter::SyncStep(float Dt)
{
	if (bWait) { Deeds.Reset(); if (!WaitAt.IsZero()) { SetActorLocation(WaitAt + FVector(0, 0, GetCapsuleComponent()->GetScaledCapsuleHalfHeight() + 2.), false, nullptr, ETeleportType::TeleportPhysics); GetCharacterMovement()->Velocity = FVector::ZeroVector; FarRot = FRotator(0, PoseYaw, 0); FarKeys = 0; } return; }
	if (!Snaps.Num()) return; const double Now = FPlatformTime::Seconds(), T = (Now + SyOff - SyDelay)*1000.; int32 i = Snaps.Num() - 1; while (i > 0 && double(Snaps[i].At) > T) i--; const FHeroSync& A = Snaps[i]; const FHeroSync& B = Snaps[FMath::Min(i + 1, Snaps.Num() - 1)]; const float Gap = float(B.At) - float(A.At), u = Gap > .5f ? FMath::Clamp(float(T - A.At)/Gap, 0.f, 1.f) : 0.f; const bool bJump = FVector::Dist(A.Feet, B.Feet) > 900.; const FHeroSync& L = u > .5f || bJump ? B : A;
	FVector P = bJump ? FVector(B.Feet) : FMath::Lerp(FVector(A.Feet), FVector(B.Feet), double(u)), V = FMath::Lerp(FVector(A.Vel), FVector(B.Vel), double(u)); if (Gap <= .5f && T > A.At) P += V*FMath::Min((T - A.At)*.001, .10); if (FBarrow::bOn) P.Z = FMath::Max(P.Z, double(FBarrow::Ground(P)) - 12.); else if (Fx && Fx->Ground != 0.f) P.Z = FMath::Max(P.Z, double(Fx->Ground));
	SetActorLocation(P + FVector(0, 0, GetCapsuleComponent()->GetScaledCapsuleHalfHeight()), false, nullptr, ETeleportType::TeleportPhysics); UCharacterMovementComponent* M = GetCharacterMovement(); M->Velocity = V;
	if (Now > HoldTill) { FarRot = FQuat::Slerp(Turn(A.Yaw, A.Pitch).Quaternion(), Turn(B.Yaw, B.Pitch).Quaternion(), u).Rotator(); AimEye = FMath::Lerp(FVector(A.Eye), FVector(B.Eye), double(u)); } FarMark = L.Mark; FarKeys = L.Keys;
	if (L.Mode != FarMode) { if (FarMode == MOVE_Falling && L.Mode == MOVE_Walking) LandFx(FMath::Max(0.f, -float(LastVel.Z)), P); if (FarMode == MOVE_Walking && L.Mode == MOVE_Falling && V.Z > 150) JumpCount++; FarMode = L.Mode; } if (M->MovementMode != EMovementMode(L.Mode)) M->SetMovementMode(EMovementMode(L.Mode)); if (Snaps.Num() > 12 && i > 6) Snaps.RemoveAt(0, i - 6);
	while (Deeds.Num() && (double(Deeds[0].At) <= T || double(Deeds[0].At) > T + 1000.)) { const FHeroDeed D = Deeds[0]; Deeds.RemoveAt(0); Run(D); }
}

// ---------------------------------------------------------------- what he does
void AHeroCharacter::Tell(uint8 Kind, uint8 Arg, const FVector& Way, AHeroCharacter* Who)
{
	if (!Net() || !Owns()) return; const FRotator R = GetControlRotation(); FHeroDeed D; D.Kind = Kind; D.Arg = Arg; D.At = Ms(); D.Eye = AimEye; D.Way = Way; D.Yaw = FRotator::CompressAxisToShort(R.Yaw); D.Pitch = FRotator::CompressAxisToShort(R.Pitch); D.Who = Who; if (HasAuthority()) MultiDeed(D); else ServerDeed(D);
}
void AHeroCharacter::ServerDeed_Implementation(const FHeroDeed& D) { MultiDeed(D); }
void AHeroCharacter::MultiDeed_Implementation(const FHeroDeed& D) { if (Far()) Deeds.Add(D); }
void AHeroCharacter::Run(const FHeroDeed& D)
{
	if (bDown) return; FarRot = Turn(D.Yaw, D.Pitch); AimEye = D.Eye; HoldTill = FPlatformTime::Seconds() + .03;
	switch (D.Kind) { case DJab: DoCast(FMath::Min(int32(D.Arg), 3)); bBoltDue = false; break; case DBolt: BoltWho = D.Who; if (Magic) Magic->Bolt(this, FMath::Min(int32(D.Arg), 3)); break; case DSpell: AimWho = D.Who; Invoke(D.Arg); break; case DLock: if (D.Who) GoLock(D.Who, D.Arg); break; case DPunch: if (D.Who) GoPunch(D.Who, D.Arg); break; case DParry: if (D.Who) Turn_(D.Who, D.Arg); break; case DLift: JumpCount++; LiftFx(); break; case DClick: if (Magic) Magic->WayOf(this, D.Way); if (Magic) { if (D.Arg == 2) Magic->Drop(this); else Magic->Click(this, D.Arg > 0); } break; case DDash: GoDash(D.Way); break; case DRope: TetherWho = D.Who; break; case DHot: Overheat(); break; case DToss: TossFx(); break; }
}

// ---------------------------------------------------------------- blows. Only the host ever settles one
void AHeroCharacter::ServerHit_Implementation(AHeroCharacter* Who, const FHeroBlow& B) { if (!Who || Who == this || Who->Team == Team || Who->bWait || bWait) return; FHeroHit H = Open(B); H.By = this; H.Damage = FMath::Clamp(H.Damage, 0.f, 90.f); Who->Resolve(H); }
void AHeroCharacter::SendHit(AHeroCharacter* Who, const FHeroHit& H) { if (HasAuthority()) Who->Resolve(H); else ServerHit(Who, Shut(H)); }
void AHeroCharacter::Resolve(const FHeroHit& H)
{
	const FVector Way = (H.From - GetActorLocation()).GetSafeNormal(); const int32 r = Judge(H, Way); if (!r) return; Take(H, Way, r); FHeroBlow B = Shut(H); B.Loss = LossT; MultiHurt(B, uint8(r), Health, ShieldHp, ShieldOut, bDown);
}
void AHeroCharacter::MultiHurt_Implementation(const FHeroBlow& B, uint8 Res, float Hp, float Sh, float Gone, bool bFell)
{
	const FHeroHit H = Open(B); const FVector Way = (H.From - GetActorLocation()).GetSafeNormal(); if (!HasAuthority() && !bDown) { Take(H, Way, Res); Health = Hp; ShieldHp = Sh; ShieldOut = Gone; if (bFell) Fall(); } LossT = B.Loss; if (Magic) Magic->Shown(this, H, Res, Way);
}
void AHeroCharacter::MultiFall_Implementation() { if (!bDown) Fall(); }
void AHeroCharacter::PlaceAt(const FVector& At, float Yaw)
{
	Unhand(); FirmAt = FVector::ZeroVector; Home = At; HomeYaw = Yaw; Snaps.Reset(); Deeds.Reset(); DeafTill = FPlatformTime::Seconds() + .7; SetActorLocationAndRotation(FVector(At.X, At.Y, (FBarrow::bOn ? FBarrow::Ground(At) + 94. : Fx && Fx->Ground != 0.f ? Fx->Ground + 92. : At.Z)), FRotator(0, Yaw, 0), false, nullptr, ETeleportType::TeleportPhysics); FarRot = FRotator(0, Yaw, 0); if (!Far()) { GetCharacterMovement()->StopMovementImmediately(); bCam = false; if (Controller) Controller->SetControlRotation(FRotator(0, Yaw, 0)); }
}
void AHeroCharacter::MultiRise_Implementation(FVector_NetQuantize At, float Yaw) { PlaceAt(At, Yaw); Rise(); }
void AHeroCharacter::ClientPlace_Implementation(FVector_NetQuantize At, float Yaw) { PlaceAt(At, Yaw); }

// ---------------------------------------------------------------- the host's side of people coming in
void AHeroCharacter::ServerSide_Implementation(AHeroCharacter* Who) { if (Who && bWait && Who->bWait && (Who == this || IsLocallyControlled())) { int32 n = 0; for (TActorIterator<AHeroCharacter> I(GetWorld()); I; ++I) n += !I->bPuppet && I->bWait && (I->Team & 1) != (Who->Team & 1); if (n >= PerSide) return; Who->Team ^= 1; Who->ForceNetUpdate(); } }
void AHeroMode::PostLogin(APlayerController* C) { Count++; ChangeName(C, FString::Printf(TEXT("Player %d"), Count), false); Super::PostLogin(C); }
// somebody leaves in the middle of a match: a bot takes his place, if the sides are to be kept even
void AHeroMode::Logout(AController* C)
{
	AHeroCharacter* H = C ? Cast<AHeroCharacter>(C->GetPawn()) : nullptr; const APlayerController* Me = GetWorld()->GetFirstPlayerController(); AHeroCharacter* P = Me && Me != C ? Cast<AHeroCharacter>(Me->GetPawn()) : nullptr; const AHeroState* St = GetGameState<AHeroState>(); if (H && P && St && !bWaiting && GetNetMode() == NM_ListenServer && !GetWorld()->bIsTearingDown && St->Rules[RFill] && St->Stage != SOff) { int32 n = 0; for (TActorIterator<AHeroFoe> I(GetWorld()); I; ++I) n += I->Team == H->Team; AHeroFoe::Enlist(P, H->Team & 1, n, H->Home); UE_LOG(LogTemp, Display, TEXT("HERO net: a bot takes over on side %d"), H->Team); } Super::Logout(C);
}
void AHeroMode::RestartPlayer(AController* C) { Super::RestartPlayer(C); if (GetNetMode() != NM_Standalone && C) if (AHeroCharacter* H = Cast<AHeroCharacter>(C->GetPawn())) Seat(H, true); }
// two sides, forty metres apart, looking at each other
void AHeroMode::Seat(AHeroCharacter* H, bool bNew)
{
	int32 N[2] = {}; for (TActorIterator<AHeroCharacter> I(GetWorld()); I; ++I) if (*I != H && !I->bPuppet) N[I->Team & 1]++; H->Code = Code; if (bNew) H->Team = N[1] < N[0] ? 1 : 0; if (bWaiting && bNew) { H->bWait = true; UE_LOG(LogTemp, Display, TEXT("HERO net: %s waits in the lobby, side %d"), *H->GetName(), H->Team); return; } FVector At = AHeroState::Seat(H->Team ? 1 : 0, N[H->Team & 1], PerSide, H->GetActorLocation().Z); if (AHeroState::Of(this)[RFill]) for (TActorIterator<AHeroFoe> I(GetWorld()); I; ++I) if (I->Team == H->Team) { At = I->Home; AHeroFoe* X = *I; if (X->GetController()) X->GetController()->Destroy(); X->Destroy(); break; }        // a bot was keeping his place
	H->PlaceAt(At, H->Team ? 180.f : 0.f); H->ClientPlace(At, H->Team ? 180.f : 0.f); UE_LOG(LogTemp, Display, TEXT("HERO net: %s joins side %d"), *H->GetName(), H->Team);
}
// everybody out of the lobby and into the arena at once
void AHeroMode::Go()
{
	if (!bWaiting) return; bWaiting = false; TArray<AHeroCharacter*> All; for (TActorIterator<AHeroCharacter> I(GetWorld()); I; ++I) if (!I->bPuppet) All.Add(*I); int32 Nt[2] = {}; for (AHeroCharacter* H : All) { Nt[H->Team & 1]++; H->bWait = H->bPosed = false; H->WaitAt = FVector::ZeroVector; H->Health = 100.f; H->Downs = H->Outs = H->Dealt = 0; }
	int32 In[2] = {}, Nb[2] = {}; AHeroState* St = GetGameState<AHeroState>(); if (St) St->Bots(Nt, Nb); const int32 Most = FMath::Max(Nt[0] + Nb[0], Nt[1] + Nb[1]); for (AHeroCharacter* H : All) { const FVector At = AHeroState::Seat(H->Team & 1, In[H->Team & 1]++, Most, H->GetActorLocation().Z); H->Home = At; H->HomeYaw = H->Team ? 180.f : 0.f; H->ForceNetUpdate(); } if (All.Num()) for (int s = 0; s < 2; s++) for (int i = 0; i < Nb[s]; i++) AHeroFoe::Enlist(All[0], s, i, AHeroState::Seat(s, In[s]++, Most, All[0]->GetActorLocation().Z)); if (St) St->Open(); UE_LOG(LogTemp, Display, TEXT("HERO net: the fight starts, %d in"), All.Num());
}
void AHeroMode::Regroup()
{
	if (GetNetMode() == NM_Standalone || bWaiting) return; bWaiting = true; if (AHeroState* St = GetGameState<AHeroState>()) St->Off(); AHeroFoe::Dismiss(GetWorld()); for (TActorIterator<AHeroCharacter> I(GetWorld()); I; ++I) if (!I->bPuppet) { if (I->bDown) I->MultiRise(I->Home, I->HomeYaw); I->bWait = true; I->ForceNetUpdate(); }
}
bool AHeroMode::OpenArena(const FString& NewCode, bool bLobby)
{
	UWorld* W = GetWorld(); if (GetNetMode() != NM_Standalone) return true; FURL U = W->URL; U.Port = Port; U.AddOption(TEXT("listen")); if (!FHeroOnline::Get().Ready()) U.AddOption(TEXT("bUseIPSockets")); Code = NewCode; bWaiting = bLobby; if (!W->Listen(U)) return false; if (GameSession) { int32 Mx = PerSide*2; FParse::Value(FCommandLine::Get(), TEXT("MaxIn="), Mx); GameSession->MaxPlayers = Mx; }
	AHeroFoe::Dismiss(W); if (const APlayerController* PC = W->GetFirstPlayerController()) if (AHeroCharacter* H = Cast<AHeroCharacter>(PC->GetPawn())) { H->Health = 100.f; H->bFoes = true; Seat(H, true); if (!bLobby) if (AHeroState* St = GetGameState<AHeroState>()) St->Open(); } UE_LOG(LogTemp, Display, TEXT("HERO net: arena open on port %d"), W->URL.Port); return true;
}

// ---------------------------------------------------------------- for the tests: plays by itself and writes down what it sees
void AHeroCharacter::Bot(float Dt)
{
	static float T = 0.f, Nl = 0.f, Ns = 3.f, Np = 0.f; static int32 Sp = 0, Pn = 0, Dn = 0; static float SpAt = 5.f; static bool bCk = false; T += Dt; Held.Reset(); const bool bHost = HasAuthority(); AHeroCharacter* O = nullptr; if (Magic) for (AHeroCharacter* H : Magic->All) if (H != this && H->Team != Team && !H->bDown) O = H; const float t = T + (bHost ? 0.f : 1.3f);
	if (T > Np) { Np = T + .05f; for (TActorIterator<AHeroCharacter> I(GetWorld()); I; ++I) { const FVector P = I->Spot(4); UE_LOG(LogTemp, Display, TEXT("NETPOS %lld %s %d %.1f %.1f %.1f %.0f"), FDateTime::UtcNow().GetTicks()/10000 % 100000000, *I->Called(), I->Team, P.X, P.Y, P.Z, I->GetVelocity().Size()); } }
	if (T > Nl) { Nl = T + 1.f; for (TActorIterator<AHeroCharacter> I(GetWorld()); I; ++I) UE_LOG(LogTemp, Display, TEXT("NETSTATE %lld %s side %d health %.1f shield %.0f out %.1f guard %d act %d down %d frozen %.1f downs %d outs %d delay %.0fms"), FDateTime::UtcNow().GetTicks()/10000 % 100000000, *I->Called(), I->Team, I->Health, I->ShieldHp, I->ShieldOut, I->bGuard, I->Act, I->bDown, I->Frozen, I->Downs, I->Outs, I->SyDelay*1000.); }
	if (T > Ns && Pn < 60) { Ns = T + 1.1f; FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("C:/BattleOfGods/Saved/Hero/net%s_%02d.png"), bHost ? TEXT("h") : TEXT("c"), Pn++), false, false); }
	float Lim = 60.f; FParse::Value(FCommandLine::Get(), TEXT("BotSecs="), Lim); if (T > Lim) FPlatformMisc::RequestExit(false); if (!O || !Controller || bWait) return;
	const FVector D = O->GetActorLocation() + FVector(0, 0, 10) - AimEye; Controller->SetControlRotation(FMath::RInterpTo(Controller->GetControlRotation(), D.Rotation(), Dt, 14.f)); const float Ds = float(FVector::Dist2D(O->GetActorLocation(), GetActorLocation())); if (Ds > 800) Held.Add(EKeys::W); else if (Ds < 350) Held.Add(EKeys::S); Held.Add(FMath::Fmod(t, 3.f) < 1.5f ? EKeys::A : EKeys::D);
	if (Ru().Air())
	{
		// the real moves, as the keys give them: dash, punch on arrival, parry in the green, a spell at whoever is under the crosshair
		static float DsAt = 0.f, LogT = 0.f; Punch(); if (T > DsAt && FVector::Dist(O->GetActorLocation(), GetActorLocation()) > 700. && TryDash(FVector::ZeroVector)) DsAt = T + 2.f;
		for (const FThreat& Q : Threats) if (Q.St == 0 && Clock > Q.Due - .14f && Clock < Q.Due) { Parry(); break; }
		if (T > SpAt && !IsBusy() && Act < 0) { static const int32 L[] = { CFist, CIce, CChain, CTether, CFlame, CVolley, CSeek, CSerpent, CBlades, CThunder, CSnap, CHeaven }; const int32 C = L[(Sp + (bHost ? 0 : 5))%12]; if (Locks(C) && (!Aimed(C) || AimWho.IsValid()) && Invoke(C)) { Sp++; SpAt = T + 2.6f; } }
		if (T > LogT) { LogT = T + 1.f; FString S_; if (Magic) for (AHeroCharacter* H : Magic->All) if (H) S_ += FString::Printf(TEXT(" %s %.0f,%.0f,%.0f %.0f"), *H->Called(), H->GetActorLocation().X*.01, H->GetActorLocation().Y*.01, H->GetActorLocation().Z*.01, H->Health); UE_LOG(LogTemp, Display, TEXT("NETAIR %.2f%s"), GetWorld()->GetGameState() ? GetWorld()->GetGameState()->GetServerWorldTimeSeconds() : 0., *S_); } return;
	}
	const float c = FMath::Fmod(t, 6.f); if (c > 4.4f && c < 5.4f && Act < 0) Held.Add(EKeys::RightMouseButton); if (int32(t/4.f) != Dn) { Dn = int32(t/4.f); DashWant = Clock; } if (FMath::Fmod(t, 7.f) < .03f) JumpWant = Clock;
	if (const AHeroState* Gs = AHeroState::Get(this); Gs && Gs->Rules.Spear())
	{
		// the new way: each of the four in turn, first tapped and then held; and the host lights a fire once, so that both screens can be compared
		static int32 Es = 0, Fs = 0; static float Up_ = 0.f; if (Magic && Magic->Gathers(this)) { if (T > Up_) Magic->Click(this, false); else Held.Add(EKeys::LeftMouseButton); } else if (T > SpAt && Act < 0) { for (float& w : ElemCd) w = 0.f; if (Wield(Es%4)) { Held.Add(EKeys::LeftMouseButton); Up_ = T + (Es/4%2 ? .05f : 1.25f); UE_LOG(LogTemp, Display, TEXT("NETCAST %s %d %s"), *Called(), Es%4, Es/4%2 ? TEXT("tapped") : TEXT("held")); Es++; SpAt = T + 3.4f; } } else if (Act < 0 && T < SpAt - 1.2f) Bolt();
		if (bHost && Gs->Rules.Flame() && Gs->Stage == SFight && Gs->Lead() <= 0.f && !Fs && T > 34.f) { Fs = 1; AHeroState* G2 = const_cast<AHeroState*>(Gs); const float n = float(G2->GetServerWorldTimeSeconds()); G2->Bearer = nullptr; G2->LitAt = 0; G2->LitT = n; G2->BurnBy = G2->Till = n + 25.f; }
		static int32 L0 = -9, E0 = -9; if (Gs->LitAt != L0 || Gs->FireEnd != E0) { L0 = Gs->LitAt; E0 = Gs->FireEnd; UE_LOG(LogTemp, Display, TEXT("NETFIRE lit at %d, %.1f s left, end %d, stage %d, points %d to %d"), L0, Gs->BurnLeft(), E0, int32(Gs->Stage), Gs->Points[0], Gs->Points[1]); }
		static TMap<FString, int32> A0; if (Magic) for (AHeroCharacter* H : Magic->All) if (H && H != this) { int32& a = A0.FindOrAdd(H->Called(), -1); const int32 b = H->Act*10 + (H->bBeam ? 1 : 0); if (a != b) { a = b; if (H->Act >= CSun) UE_LOG(LogTemp, Display, TEXT("NETSEES %s %d %s"), *H->Called(), H->Act - CSun, H->bBeam ? TEXT("beam") : TEXT("-")); } }
		return;
	}
	if (T > SpAt && !IsBusy() && Act < 0) { static const int32 L[33] = { CFlame, CIce, CWall, CSnap, CVolley, CTether, CSteal, CBronze, CStill, CFist, CFlip, CSanc, CEye, CSmoke, CRenew, CCry, CCage, CMirror, CLight, CArrow, CQuake, CPrints, CBlades, CLash, CRecall, CThunder, CChariot, CSerpent, CWave, CBrand, CHands, CStar, CStatue }; int32 One = -1; FParse::Value(FCommandLine::Get(), TEXT("BotSpell="), One); if (Invoke(One >= 0 ? One : L[(Sp + (bHost ? 0 : 7))%33])) { Sp++; SpAt = T + 3.6f; bCk = false; } } else if (Act >= 0 && ActGo > 1.0f && !bCk && Magic) { bCk = true; Magic->Click(this, Act == CTether || Act == CRecall || Act == CBlades); } else if (Act < 0 && c < 3.8f) Bolt();
}
void AHeroCharacter::ServerReady_Implementation() { if (AHeroState* S = AHeroState::Get(this)) S->Set_(this); }
void AHeroCharacter::ServerLetGo_Implementation() { if (AHeroState* S = AHeroState::Get(this)) S->LetGo(this); }
