// Everything drawn over the game: health, casts, round clock, warnings, banners, and the menus. Art comes from Art/scripts/ui_*.py, placed in 1080p units.
#pragma once
#include "CoreMinimal.h"
#include "GameFramework/HUD.h"
#include "HeroRules.h"
#include "HeroHUD.generated.h"

class UTexture2D; class USoundBase; class AHeroCharacter; class UFont;

enum class EGodScreen : uint8 { None, Pause, Settings, Controls, Casts, Score, Home, Lobby, Solo, Online, Setup, Over };
enum class EGodPhase : uint8 { Fight, Waking, Rising };

/** One cast as the player reads it. */
struct FCastInfo { const TCHAR* Icon; const TCHAR* Name; const TCHAR* Job; const TCHAR* Says; float Cooldown; FLinearColor Tint; };

struct FFeed { FString By, Out; int32 Cast = 0; bool bOurs = false; float T = 0.f; }; struct FBan { FString Art, Line, Icon; float T = 0.f, Len = 0.f; };

UCLASS()
class BATTLEOFGODS_API AHeroHUD : public AHUD
{
	GENERATED_BODY()
public:
	virtual void BeginPlay() override;
	virtual void DrawHUD() override; virtual void EndPlay(const EEndPlayReason::Type Why) override;
	/** playing with other people: open this arena, or walk into someone else's */
	bool Host(bool bNow = false, bool bQ = false); void Join(const FString& To); void Seek(const FString& Code); void Start(); void Copy(); void CodeBox(float R, float Y, bool bL); void Near(float R, float Y, bool bL); void NetTick(); FString Told() const { return Note; }

	// ---- what the rest of the game tells the screen
	float Health = 100.f, ShieldLeft = 100.f, UltCharge = 0.f; void Earned(float A); void TooHot();        // the ultimate fills with the health you take from people, and with nothing else
	EGodPhase Phase = EGodPhase::Fight; float Clock = 100.f, Waking = 0.f; int32 RoundsUs = 3, RoundsThem = 2, UpUs = 5, UpThem = 5; bool bAttack = true, bChosen = false;
	/** what the left button does now: -1 his plain attack, or the slot of a spell */ int32 Picked() const { return Pick; } /** the left button with a spell in hand. False: not yet, ask again */ bool Press(AHeroCharacter* H); bool Throw(AHeroCharacter* H, int32 s, AHeroCharacter* Who); void NoDash(AHeroCharacter* H);
	/** for the tests: this one on key five, ready */ void Cure_(int32 C) { Load[3] = C; Cd[3] = 0.f; } void TakeHit(float Damage); /** where the last blows came from, and how much they took together */ void HurtBy(const FVector& From, float D); struct FHurt { FVector P; float T, D; }; TArray<FHurt> Hurts; FVector2D RingP = FVector2D(960, 300); float LostSum = 0.f, LostT = 9.f; void Struck(AHeroCharacter* Who, float Damage, bool bBlocked, bool bKill); void Refund(int32 Cast); void Healed(AHeroCharacter* Who, float Amt); void Tell(const TCHAR* S); /** that element is still cooling: its square shakes its head */ void NotYet(int32 e); void Sooner(int32 Cast, float Secs); static float Wait(int32 Cast, const FHeroRules& R); const FHeroRules& My() const; int32 Ns() const { return My().Slots(); } static constexpr int32 UltSlot = 9; bool Locked() const; void Steps(AHeroCharacter* H); bool bPast = false; FString Hint; float HintT = 0.f, HealT = 0.f; void People(AHeroCharacter* H); float SampleT = 0.f, StruckT = 0.f; bool bStruckKill = false, bStruckBlock = false; struct FNum { FVector P; float V, T; bool bBlock; bool bHeal = false; const AHeroCharacter* Who = nullptr; }; TArray<FNum> Nums; void Sets(int32 N);
	/** gold: raise your shield. red: it can't be blocked, get out of the way */
	void Warn(bool bRed, float Seconds);
	void Feed(const FString& By, int32 Cast, const FString& Out, bool bOurs);
	void Banner(const TCHAR* Title, const FString& Line, float Seconds, const TCHAR* Icon = nullptr);
	void Lock(const FVector& Where, float Seconds) { LockAt = Where; LockT = Seconds; }
	bool TrySlot(int32 Slot);
	void Open(EGodScreen S);
	EGodScreen Screen() const { return Now; }
	/** walks through sample match moments, since there is no match to play yet */
	void Sample(int32 N);
	/** title and lobby live outside a match: Root is Home or Lobby there, None in a match */
	void Enter(EGodScreen S); void Cut(EGodScreen S) { if (!bCut) { bCut = true; CutTo = S; } } void DemoGo(int32 N); void Begin(); void Ready(); int32 Warm = 0; bool bReady = false;
	virtual void Tick(float D) override; uint64 ClickAt = 0; int32 Draws = 0;
	void DemoAt(float X, float Y, bool bReal = false) { bDemoMouse = true; bLive = bReal; DemoM = FVector2D(X, Y); }
	FString Report() const;

private:
	// drawing
	float K = 1.f, W = 1920.f, Al = 1.f, Dt = 0.f, T = 0.f; FVector2D Sh = FVector2D::ZeroVector;
	UTexture2D* Art(const TCHAR* N); void Pic(const TCHAR* N, float X, float Y, float Wd = 0.f, float Hd = 0.f, FLinearColor C = FLinearColor::White, float U0 = 0.f, float U1 = 1.f, float Rot = 0.f);
	float Text(const FString& S, float X, float Y, float Size, FLinearColor C, float Align = 0.f, int32 Face = 0, float Ink = 1.f); float Wide(const FString& S, float Size, int32 Face = 0); float Para(const FString& S, float X, float Y, float Wd, float Size, FLinearColor C);
	void Sweep(float X, float Y, float S, float Part, FLinearColor C, bool bRound = false); void Arc(float X, float Y, float R0, float R1, float A0, float A1, FLinearColor C); void Key(const FString& S, float X, float Y, float Scale = 1.f);
	void Box(float X, float Y, float Wd, float Hd, FLinearColor C); void Stone(float X, float Y, float Wd, float Hd, FLinearColor C); void Line(float X, float Y, float Len, float Th, FLinearColor C, bool bDown = false); void Frame(float X, float Y, float Wd, float Hd, FLinearColor C, float Th); void Panel(float X, float Y, float Wd, float Hd, float A); void Ringed(const TCHAR* N, float X, float Y, float S, float A0, float A1, FLinearColor C);
	void Slot(int32 Cast, float X, float Y, float S, bool bLit, float Cd = 0.f, float CdMax = 1.f, bool bFrame = true);
	UPROPERTY(Transient) TMap<FName, TObjectPtr<UTexture2D>> Arts; UPROPERTY(Transient) TMap<FName, TObjectPtr<USoundBase>> Sounds; UPROPERTY(Transient) TObjectPtr<UFont> Faces[4]; void Say(const TCHAR* N, float Vol = 1.f, float Pitch = 1.f); UAudioComponent* Score(const TCHAR* N, float Vol = 1.f, float Late = 0.f); TWeakObjectPtr<UAudioComponent> Tune, KillSay; int32 KillN = 0; float KillAt = -99.f; TMap<FName, int32> TakeWas;
	// parts of the screen
	bool Finds(AHeroCharacter* H, int32 s); float LockIn = 0.f, LockG = 0.f, GreenG = 0.f; TWeakObjectPtr<AHeroCharacter> LockSeen; void Reticle(AHeroCharacter* H); void Hinted(const TCHAR* Kk, const FString& S, float X, float Y, FLinearColor C); void Threats_(AHeroCharacter* H); void Vitals(); void CastBar(); void Top(); void FeedList(); void Warnings(AHeroCharacter* H); void Halo(float X, float Y, float S, float Part, float A); float WarnL = 1.f; void Waiting(); bool bSaidReady = false; void Banners(); void Objective(); void Aim(AHeroCharacter* H); void Keys(AHeroCharacter* H);
	void HomeMenu(); void SoloMenu(); void OnlineMenu(); void SetupMenu(); void OverMenu(); void Board(float X, float Y); void MatchTick(AHeroCharacter* H); void CountIn();
	/** the options being looked at: solo's, your own lobby's, or on a friend's machine the host's */
	FHeroRules SoloR, CustomR; bool Custom() const; bool MayEdit() const; const FHeroRules& Ed() const; void Change(int32 Rule, int32 d); void Spread(); bool Opt(int32 Rule, float X, float Vx, float L, float Y, float Size = 30.f, const TCHAR* Nm = nullptr); const TCHAR* RuleName(int32 Rule) const; TArray<int32> Changed(const FHeroRules& R) const; void Vein(float Y);
	/** Barrow: the map in the corner, the same large while M is held, and how the statues stand */
	void Chart(AHeroCharacter* H, float X, float Y, float S, bool bBig); void Barrow(AHeroCharacter* H); /** the great fire: who carries it, where it burns, what there is to do about it */ void Hearths(AHeroCharacter* H, const class AHeroState* St, const AHeroCharacter* Who, float A0); TWeakObjectPtr<AHeroCharacter> BearSeen; int32 LitSeen = -1; uint8 FanSeen = 0; bool bHalfSeen = false; float LeadWas = 0.f; int32 LeadN = 0; FVector2D FlameP = FVector2D::ZeroVector; void Mark_(const FVector& P, FVector2D& At, const TCHAR* Txt, const TCHAR* Icon, FLinearColor C, float A0, float Far = 0.f); TMap<TWeakObjectPtr<AHeroCharacter>, FVector4> Spotted; float SpotT = 0.f, BigIn = 0.f, PlaceT = 0.f; int32 PlaceSeen = -1, TickN = 99; TWeakObjectPtr<AHeroCharacter> HeldSeen[2]; TWeakObjectPtr<const AHeroCharacter> PingW[2]; FVector PingP[2] = { FVector::ZeroVector, FVector::ZeroVector }; int32 PingN[2] = { -1, -1 }; FString SayS; FLinearColor SayC; float SayT = 9.f, TotX[2] = { -17.f, 17.f }; FVector2D MarkP[2] = { FVector2D::ZeroVector, FVector2D::ZeroVector }; bool bOverSeen = false;
	int32 SetTab = 0, TurnSeen = -1, CountN = 0, Own[5] = { -1, -1, -1, -1, -1 }; float CountP = 0.f, OverT = 0.f, HotPop = 0.f, HotSaid = -9.f, SorryT = 0.f, UltGlow = 0.f; FString SorryS; bool bRandom = false, bRedeal = false, bBackLobby = false; void Shuffle(); void Unshuffle(); void Roar();
	void LobbyMenu(); void Side(); bool Word(int32 Id, const TCHAR* N, float X, float Y, float Size, bool bOn = false, float Align = 0.f); void Blur(float A); EGodScreen Up() const;
	UPROPERTY(Transient) TObjectPtr<class AHeroLobby> Lobby; EGodScreen Root = EGodScreen::None, CutTo = EGodScreen::None; int32 Pick = 0; float PickIn[5] = { 1.f, 0.f, 0.f, 0.f, 0.f }; bool bCarved = false, bCut = false, bStarted = false, bSpin = false; float Veil = 0.f, ReadyT = 0.f, NoteT = 0.f, SpinV = 0.f, SpinX = 0.f, VeinY = -1.f, VeinIn = 0.f, Blurred = 0.f; FVector2D Drift = FVector2D::ZeroVector; FVector HomeAt = FVector::ZeroVector; FRotator HomeRot = FRotator::ZeroRotator;
	void PauseMenu(); void SettingsMenu(); void ControlsMenu(); void CastMenu(); void ScoreMenu(); void Slab(const TCHAR* Title);
	bool Hot(float X, float Y, float Wd, float Hd) const { return M.X >= X && M.X < X + Wd && M.Y >= Y && M.Y < Y + Hd; } bool Item(int32 Id, const FString& S, float X, float Y, float Size, float Wd = 400.f); FVector2D M, DemoM; bool bClick = false, bHeld = false, bDemoMouse = false, bLive = false; int32 HotId = -1, HotNow = -1, Drag = -1; TMap<int32, float> Heat;
	bool Slider(int32 Id, const TCHAR* Name, float Y, float& V, float Lo, float Hi, const FString& Shown); int32 Choice(int32 Id, const TCHAR* Name, float Y, const TCHAR* Shown); bool Toggle(int32 Id, const TCHAR* Name, float Y, bool& V);
	// state behind the drawing
	EGodScreen Now = EGodScreen::None, Was = EGodScreen::None; float In = 0.f, HudIn = 0.f, HpShown = 100.f, HpLag = 100.f, HpHold = 0.f, ShShown = 100.f, Hurt = 0.f, Jolt = 0.f, WarnT = 0.f, WarnIn = 0.f, LockT = 0.f, LeaveT = 0.f, ChosenIn = 0.f, SetupT = 20.f; bool bWarnRed = false, bVideo = false; FVector LockAt = FVector::ZeroVector; int32 SampleN = 0, Seen = 0;
	TSharedPtr<class FHeroBeacon> Beacon; FString Typed, Joining; static FString Note; static FString Wanted; double SeekAt = 0.; /** since when a quick match is looked for, 0 not; the addresses that did not answer */ double QuickAt = 0., QuickAsk = 0.; static TArray<FString> Avoid; /** what to open once the title is back after a join that failed: 1 the lobby with the reason, 2 the search again */ static int32 After; static double AfterAt; int32 QuickN = 0; bool Quick() const; void QuickTick(double N); int32 Nook = 0, People_ = 0; float NookIn[2] = {}, CopiedT = 0.f; bool bAsked = false, bNoFar = false, bWaited = false, bGo = false; double JoinAt = 0.; bool bApplied = false, bNet = false; FDelegateHandle Lost[2];
	/** the third feel has four spells of its own, none of them for damage: the choice made for it is kept apart */ int32 LoadB[5] = { -1, -1, -1, -1, -1 }; bool bKitB = false; void KitFor(bool bSpear); void Elements(AHeroCharacter* H); float ElIn[5] = {}, ElNo[5] = {}, ChargeIn = 0.f;
	int32 Load[5] = { -1, -1, -1, -1, -1 }; float Cd[5] = {}, Pop[5] = {}; float UltPop = 0.f, DashPop[2] = {}, PutIn[5] = {}; bool bDashOut[2] = {}; int32 Sel = 0; void Put(int32 S, int32 C); /** one spell for damage, one for control, one shield, and a fourth of any kind */ void Fit(); bool Fits(int32 S, int32 C) const;
	TArray<FFeed> Feeds; FBan Ban;
	// the aiming circle
	UPROPERTY(Transient) TObjectPtr<UTexture2D> Ring; UPROPERTY(Transient) TObjectPtr<UTexture2D> Dot; int32 Made = 0; float Wide_ = 0.f, WideV = 0.f, Glow = 0.f, Fade = 1.f; void Make(int32 H);
	// settings, kept between sessions
	float Shaking = .7f, Mouse = 1.f, View = 80.f, Circle = 1.f, Volume = 1.f, Stands = .4f; /** how loud the stands really are: the middle of the slider is fine work, 40% is a tenth of the loudest */ static constexpr float StandsPow = 2.5129f; UPROPERTY() TArray<TObjectPtr<class USoundWave>> CrowdSnd; bool bInvert = false, bInkLines = true, bBlueWarn = false; int32 Quality = 3, Window = 1, Cap = 0; void LoadSettings(); void SaveSettings(); void Apply(); void ApplyVideo();
};
