// The playable hero: movement, camera, controls. Hold right mouse to raise the shield, left mouse for the basic cast.
#pragma once
#include "CoreMinimal.h"
#include "Engine/NetSerialization.h"
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/GameModeBase.h"
#include "HeroCharacter.generated.h"

class UCameraComponent; class USoundBase; class USoundAttenuation; class UAnimSequence; class UTexture2D;

// ---- playing together. Each player's own machine moves their hero and says what they do; everyone else plays that back a blink later.
// Whoever throws a spell says whom it hit, and the host decides what the hit does.
/** where a hero is and where he looks, sent about 60 times a second */
USTRUCT() struct FHeroSync
{
	GENERATED_BODY()
	UPROPERTY() FVector_NetQuantize10 Feet = FVector::ZeroVector; UPROPERTY() FVector_NetQuantize10 Vel = FVector::ZeroVector; UPROPERTY() FVector_NetQuantize10 Eye = FVector::ZeroVector; UPROPERTY() FVector_NetQuantize Mark = FVector::ZeroVector; UPROPERTY() uint16 Yaw = 0; UPROPERTY() uint16 Pitch = 0; UPROPERTY() uint32 At = 0; UPROPERTY() uint16 Keys = 0; UPROPERTY() uint8 Mode = 1;
};
/** what is being done to the picture itself. The upper row are blows that fade by themselves, the lower ones last as long as their cause */
struct FHeroLens { float Twist = 0, Crack = 0, Slice = 0, Echo = 0, EchoT = 9, Beat = 0, Blink = 0, Wash = 0;  float Gild = 0, GildK = 1, Drain = 0, Still = 0, Orb = 0, Press = 0, Grit = 0, Lids = 0, Roll = 0;  float Wet = 0, Vise = 0, Sear = 0, Neg = 0, Sand = 0, Gloom = 0, Pull = 0; FVector PullP = FVector::ZeroVector; };
enum EDeed : uint8 { DJab, DBolt, DSpell, DClick, DDash, DRope, DHot, DToss, DLock, DPunch, DParry, DLift };
/** something he did, at a moment on his own clock */
USTRUCT() struct FHeroDeed
{
	GENERATED_BODY()
	UPROPERTY() uint8 Kind = 0; UPROPERTY() uint8 Arg = 0; UPROPERTY() uint32 At = 0; UPROPERTY() FVector_NetQuantize10 Eye = FVector::ZeroVector; UPROPERTY() FVector_NetQuantizeNormal Way = FVector::ZeroVector; UPROPERTY() uint16 Yaw = 0; UPROPERTY() uint16 Pitch = 0; UPROPERTY() TObjectPtr<AHeroCharacter> Who = nullptr;
};
/** FHeroHit, packed to travel */
USTRUCT() struct FHeroBlow
{
	GENERATED_BODY()
	UPROPERTY() FVector_NetQuantize10 From = FVector::ZeroVector; UPROPERTY() FVector_NetQuantize Push = FVector::ZeroVector; UPROPERTY() float Damage = 0; UPROPERTY() float Freeze = 0; UPROPERTY() float Stun = 0; UPROPERTY() float Burn = 0; UPROPERTY() uint8 Cast = 99; UPROPERTY() uint8 Pal = 0; UPROPERTY() uint8 Bits = 0; UPROPERTY() float Loss = 0; UPROPERTY() TObjectPtr<AHeroCharacter> By = nullptr;
};
/** walks like any other, except that nobody corrects him from afar and a hero played on another machine is only placed, never simulated */
UCLASS() class BATTLEOFGODS_API UHeroMove : public UCharacterMovementComponent
{
	GENERATED_BODY()
public:
	virtual void TickComponent(float Dt, ELevelTick Kind, FActorComponentTickFunction* F) override; virtual void ReplicateMoveToServer(float Dt, const FVector& Accel) override { PerformMovement(Dt); } virtual bool ForcePositionUpdate(float Dt) override { return true; } /** what the golden wall adds to his own steps */ FVector Carry = FVector::ZeroVector, CarryWas = FVector::ZeroVector; virtual void CalcVelocity(float Dt, float Fric, bool bFluid, float Brake) override;
};

UCLASS()
class BATTLEOFGODS_API AHeroCharacter : public ACharacter
{
	GENERATED_BODY()
public:
	AHeroCharacter(const FObjectInitializer& O = FObjectInitializer::Get());
	virtual void EndPlay(const EEndPlayReason::Type Why) override; virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const override;
	/** Net: there are other people. Here: the hero of the person at this screen. Far: played on another machine. Rules: this machine decides what blows do */
	bool Net() const { return GetNetMode() != NM_Standalone; } bool Here() const { return !bPuppet && IsLocallyControlled(); } bool Far() const { return Net() && (bPuppet ? !HasAuthority() : !IsLocallyControlled()); } /** this machine plays him: the person sitting at it, or on the host a bot */ bool Owns() const { return bPuppet ? !Far() : IsLocallyControlled(); } bool Rules() const { return !Net() || HasAuthority(); }
	FRotator GetControlRotation() const { return Far() ? FarRot : Super::GetControlRotation(); } FVector FarMark = FVector::ZeroVector; void Tell(uint8 Kind, uint8 Arg = 0, const FVector& Way = FVector::ZeroVector, AHeroCharacter* Who = nullptr); FString Called() const; UPROPERTY(Replicated) FString Nick = TEXT("Dummy"); UPROPERTY(Replicated) int32 Downs = 0; /** still in the lobby: he stands where each screen puts him, and nothing he does counts */ FVector SafeAt = FVector::ZeroVector; UPROPERTY(Replicated) bool bWait = false; UPROPERTY(Replicated) FString Code; FVector WaitAt = FVector::ZeroVector; UPROPERTY(Replicated) int32 Outs = 0; /** health he has taken from others */ UPROPERTY(Replicated) float Dealt = 0.f; /** totems he has picked up */ UPROPERTY(Replicated) int32 Took = 0; UFUNCTION(Server, Reliable) void ServerLetGo(); /** he does not need the rest of the wait */ UFUNCTION(Server, Reliable) void ServerReady(); /** dazed: never in the middle of a spell, never twice in a row */ void Daze(float Secs); float GritTill = -9.f, DazeAt = -9.f, FrostTill = -9.f; /** the camera shakes by the hardest knock, never by all of them added up */ static constexpr float MostShake = .46f; void Jolt(float A) { Trauma = FMath::Max(Trauma, FMath::Min(A, MostShake)); } /** in the air over a wall the golden one pushed him against: how long, from where to where */ float TossT = -1.f; void Toss(const FVector& To); void TossFx(); void Zoned(float Dt);
	UFUNCTION(Server, Unreliable) void ServerSync(const FHeroSync& S); UFUNCTION(Server, Reliable) void ServerDeed(const FHeroDeed& D); UFUNCTION(NetMulticast, Reliable) void MultiDeed(const FHeroDeed& D);
	UFUNCTION(Server, Reliable) void ServerHit(AHeroCharacter* Who, const FHeroBlow& B); void SendHit(AHeroCharacter* Who, const struct FHeroHit& H); void Resolve(const struct FHeroHit& H); UFUNCTION(NetMulticast, Reliable) void MultiHurt(const FHeroBlow& B, uint8 Res, float Hp, float Sh, float Gone, bool bFell); UFUNCTION(NetMulticast, Reliable) void MultiFall(); UFUNCTION(NetMulticast, Reliable) void MultiRise(FVector_NetQuantize At, float Yaw); UFUNCTION(Client, Reliable) void ClientPlace(FVector_NetQuantize At, float Yaw); void PlaceAt(const FVector& At, float Yaw);
	virtual void BeginPlay() override;
	virtual void Tick(float Dt) override;
	virtual void Landed(const FHitResult& Hit) override;
	virtual void OnJumped_Implementation() override;

	UPROPERTY(VisibleAnywhere, Category = Hero) TObjectPtr<UCameraComponent> Camera;
	UPROPERTY(EditAnywhere, Category = "Hero|Speed") float RunSpeed = 600.f;
	UPROPERTY(EditAnywhere, Category = "Hero|Speed") float FightSpeed = 480.f;
	/** the golden dash: how far, how long, and how soon again */
	UPROPERTY(EditAnywhere, Category = "Hero|Dash") float DashLength = 900.f;
	UPROPERTY(EditAnywhere, Category = "Hero|Dash") float DashTime = .30f;
	UPROPERTY(EditAnywhere, Category = "Hero|Dash") float DashRest = .10f;
	/** two dashes; each one comes back by itself this long after it was used */
	UPROPERTY(EditAnywhere, Category = "Hero|Dash") float DashBack = 2.f; float DashWait[2] = { 0.f, 0.f };
	UPROPERTY(EditAnywhere, Category = "Hero|Speed") float GuardSpeed = 280.f;
	UPROPERTY(EditAnywhere, Category = "Hero|Speed") float GuardSideSpeed = 220.f;
	UPROPERTY(EditAnywhere, Category = "Hero|Speed") float CrouchSpeed = 270.f;
	UPROPERTY(EditAnywhere, Category = "Hero|Cast") float CastInterval = .34f;
	/** right, back, up from the hero's centre */
	UPROPERTY(EditAnywhere, Category = "Hero|Camera") FVector CameraOffset = FVector(60.f, 440.f, 74.f);
	UPROPERTY(EditAnywhere, Category = "Hero|Camera") float LookSpeed = 1.f;
	UPROPERTY() TArray<TObjectPtr<UAnimSequence>> Clips;
	UPROPERTY() TArray<TObjectPtr<USoundBase>> Steps; UPROPERTY() TArray<TObjectPtr<USoundBase>> ShieldUp; UPROPERTY() TArray<TObjectPtr<USoundBase>> ShieldDown; UPROPERTY(Transient) TObjectPtr<class UAudioComponent> ShieldSay; bool bGuardWas = false; float GuardSince = 0.f; int32 ShieldLast = -1; void ShieldSound();
	UPROPERTY() TObjectPtr<USoundAttenuation> StepRange;
	UPROPERTY() TArray<TObjectPtr<USoundBase>> DashSounds; UPROPERTY(Transient) TObjectPtr<class AHeroDash> Dash; UPROPERTY(Transient) TObjectPtr<class AHeroCape> Cape; UPROPERTY(Transient) TObjectPtr<class UMaterialInstanceDynamic> GoldSkin; bool IsDashing() const { return DashT >= 0.f; } bool IsBusy() const;
	void DoCast(int32 Beat = -1); void Bolt(); /** which of the four comes next */ int32 NextBeat() const; /** two full runs back to back and the spear is too hot to use until it has cooled right down */ void Overheat(); float HotAt = -9.f, HotOf = 3.f, SteamDue = 0.f;
	/** what the last blow took off him, in hundredths of his full health; how full the ultimate of a bot is; the pause before a round */ float LossT = 0.f, Ult = 0.f; bool bCalm = false; const struct FHeroRules& Ru() const;
	/** out for the round: seeing it through a teammate instead */ TWeakObjectPtr<AHeroCharacter> Spec; int32 SpecN = 0; bool bSpec = false; FVector SpP = FVector::ZeroVector; FRotator SpR = FRotator::ZeroRotator; void Spectate(float Dt); /** changes sides in the lobby; the host may move anybody */ UFUNCTION(Server, Reliable) void ServerSide(AHeroCharacter* Who); /** the four blows in a row. The fourth only comes when one of the three before it touched somebody */ int32 Combo = 0, Whirl = 0; bool bTouched = false; float WhirlT = 9.f, Rest_ = .34f, UpsideX = 0.f; void Touch() { bTouched = true; } FHeroLens Ln, LnTo; float CrackN = 1.f; void Echo(float A) { Ln.Echo = A; Ln.EchoT = 0.f; }
	/** seconds since: his shield was broken, he fell, he came back */
	float BrokeT = 9.f, DownT = 9.f, RiseT = 9.f, Bronze = 0.f, CageT = 0.f, FlipT = 0.f, Yell = 0.f; int32 BronzeHp = 0; uint8 DownPal = PalStoneC; FVector DownV = FVector::ZeroVector; bool bBurst = false, bShieldOff = false; static constexpr uint8 PalStoneC = 4; static constexpr float HangFor = .92f; void Burst(); UFUNCTION(Server, Reliable) void ServerMend(AHeroCharacter* Who, float Amt); void GetWell(float Amt);
	/** watching two others fight: he is not there, only his eyes are */
	void Watching(float Dt); int32 WatchWho = 0; float WatchA = 0.f, WatchD = 1400.f; FVector WatchM = FVector::ZeroVector;
	// ---- magic. Written by AHeroMagic, read by the body, the camera and the screen
	int32 Act = -1; float ActT = 0.f, ActGo = -1.f, ActWind = .5f; /** gathering it, before the wind-up: how far along, and how long */ float DrawT = 0.f, DrawL = 0.f; bool ActEnd = false; bool Invoke(int32 Id);
	UPROPERTY(Replicated) float Health = 100.f; float ShieldHp = 100.f, ShieldOut = 0.f, ShieldRest = 0.f, Frozen = 0.f, Stun = 0.f, BurnT = 0.f, Seen = 0.f, SinceBlock = 9.f, SinceHurt = 99.f, Floaty = 0.f; UPROPERTY(Replicated) bool bStill = false; bool bDown = false, Held_ = false, bPuppet = false, bAway = false; UPROPERTY(Replicated) uint8 Team = 0;
	/** takes a blow: 0 it missed, 1 the shield took it, 2 it hurt */
	int32 Suffer(const struct FHeroHit& H, const FVector& Way); int32 Judge(const struct FHeroHit& H, const FVector& Way) const; void Take(const struct FHeroHit& H, const FVector& Way, int32 Res); void Fall(); void Rise(); void Thaw(bool bShatter); bool Able() const { return !Helpless() && !bDown && !bCalm && Frozen <= 0.f && Stun <= 0.f && !Held_ && !bAway; }
	/** 0 middle, 1 spear point, 2 right hand, 3 left hand, 4 feet, 5 over his head, 6 shield */
	FVector Spot(int32 N) const; FVector AimEye = FVector::ZeroVector; FVector2D LookD = FVector2D::ZeroVector; bool LookDown = false; UPROPERTY(Transient) TObjectPtr<AHeroCharacter> TetherWho; UPROPERTY(Transient) TObjectPtr<class AHeroMagic> Magic; UPROPERTY(Transient) TObjectPtr<class AHeroFx> Fx;
	float Trauma = 0.f, Rush = 0.f, Heat = 0.f, Volt = 0.f, FrostS = 0.f, Shiver = 0.f; void KickCam(float V) { KickV = FMath::Clamp(KickV + V, -80.f, 45.f); } void Shock(const FVector& P, float A); void Flash(const FLinearColor& C, float A) { FlashC = C; FlashA = A; } /** two drawn frames in black, white and gold, for the very biggest blows */ void InkFlash(float Secs) { InkT = 0.f; InkL = Secs; InkN = FMath::FRand()*90.f; } float CineW = 0.f; bool bNoShield = false; void Skin(uint8 Pal, float Cover, float Secs); void Blink(const FVector& To); void Tip(const FVector& Way, float Amt); FVector Home = FVector::ZeroVector; float HomeYaw = 0.f; bool bFoes = false;
	// ---- thrown apart and back together (HeroAir.cpp)
	/** something on its way to him: whose, what, when it gets there. St 0 coming, 1 turned away, 2 he pressed too early */
	struct FThreat { TWeakObjectPtr<AHeroCharacter> By; int32 Cast = -1; float Born = 0.f, Due = 0.f, Shut = 0.f; uint8 St = 0; bool bBroke = false; }; TArray<FThreat> Threats; static constexpr int32 KRush = 98; static constexpr int32 KPunch = 97; static constexpr float GreenFor = .24f; static constexpr float GreenLate = .08f; /** dead on: both dashes come back */ static constexpr float FineFor = .07f; float BadAt = -9.f, FineAt = -9.f, LandAt = -9.f; /** what went wrong with the last parry: 0 nothing was coming, 1 too early, 2 too late */ uint8 BadHow = 0; /** how far away somebody can be and still be locked on */ static constexpr float LockFar = 7500.f; mutable TWeakObjectPtr<AHeroCharacter> LastLock; TWeakObjectPtr<AHeroCharacter> BoltWho; /** pressed a moment too early: it still counts */ float FireWant = -9.f, FollowT = -9.f; /** the slot of the spell he throws as the dash gets there */ int32 SpellDue = -1; bool CanDash() const; /** stops what is left of a throw and holds him up for a moment */ void Catch(); bool Arrived() const; bool FireAir(); void Face(const AHeroCharacter* O, float Dt, float Rate);
	TWeakObjectPtr<AHeroCharacter> AimWho, DashTo, Prey_; int32 DashSide = 0, AirJumps = 0, AirShots = 0, KickedAct = -1; float KnockAt = -9.f, DashFor = .5f, ArriveAt = -9.f, PunchAt = -9.f, KnockT = -1.f, HangT = 0.f, HangLeft = 2.5f, SlamV = 0.f, ParryT = 9.f, ParryRest = 0.f; bool bPunchDue = false, bSlam = false, bDrop = false;
	static bool Aimed(int32 Cast); static bool Grounded(int32 Cast); static float Reach(int32 Cast); bool Locks(int32 Cast); void Aims(int32 Cast); AHeroCharacter* LockOn(float Range) const; bool Helpless() const; void Hang(float Secs); void KnockTo(const FVector& V); void Recoil(float A); void AirStep(float Dt, APlayerController* PC, const FVector& Wish); bool AirJump(const FVector& Wish); void LiftFx(); void Threat(AHeroCharacter* By, int32 Cast, float In); bool Turned(const AHeroCharacter* By, int32 Cast) const; bool Parry(); void Turn_(AHeroCharacter* By, int32 Cast); /** it gets there, and breaks on him */ void Break(AHeroCharacter* By, int32 Cast); void Landed_(const AHeroCharacter* By, int32 Cast); bool LockDash(AHeroCharacter* O); void GoLock(AHeroCharacter* O, int32 Side); bool Hunted() const; void LockStep(float Dt); bool Punch(); void GoPunch(AHeroCharacter* O, int32 Side); void PunchLand(); float Now_() const { return Clock; }
	/** set by the menus: no walking or casting while one is open. The glove heats with every bolt and locks when it is full. */
	/** standing for a picture on the title and lobby screens: own camera, turned by the mouse */
	bool bPosed = false; float PoseYaw = 0.f; FVector PoseAt = FVector::ZeroVector; FRotator PoseRot = FRotator::ZeroRotator; float PoseFov = 60.f; void Stand(const FVector& Feet, float Yaw);
	// ---- the third feel (HeroStride.cpp, HeroSpear.cpp): he runs, slides and runs along walls, and the spear carries four elements
	/** what the spear carries: -1 nothing, 0 the sun, 1 winter, 2 lightning, 3 stone; how long each still has to wait, and out of how long */
	int32 Elem = -1; float ElemCd[4] = {}, ElemMax[4] = { 1.f, 1.f, 1.f, 1.f }, ElemPop[4] = {}; /** it was held long enough: a beam, not a blast */ bool bBeam = false; float WantAt = -9.f; bool Wield(int32 e); void Trigger(APlayerController* PC); void Cool(int32 e, bool bLong); /** he floats a hand above the floor while he gathers something huge */ float Hover = 0.f, HoverG = 0.f;
	/** thrown into the air by the other side: until he stands again everything hurts him twice as much */
	bool bThrown = false, bDoubled = false, bPerfect = false; float ThrownAt = -9.f, PopAt = -9.f, PerfectAt = -9.f; int32 Lifts = 0; /** cold in his legs: he cannot run, and walks slowly */ float ChillAt = -9.f, ChillT = 0.f; int32 Throw_ = 0; void Touch_(int32 i) { Throw_ = i; } float Clock_() const { return Clock; } /** thrown up by his own spear */ void Launch(const FVector& V);
	bool bRun = false, bUse = false; float SlideT = -1.f, WallT = -1.f, WallS = 0.f, SlideX = 0.f, WallX = 0.f, WallRoll = 0.f; bool Sliding() const { return SlideT >= 0.f; } bool Walling() const { return WallT >= 0.f; } float Pace() const; /** he is lighting the great fire or putting it out: 0 no, 1, 2 */ int32 Working() const;
	bool bHoldFire = false, bMenu = false, bInvertLook = false; float BaseView = 80.f, ShakeAmt = 1.f, GloveHeat = 0.f, GloveLock = 0.f;
	/** ways of running to choose between; N steps through them */
	int32 Style = 0; float StyleSince = -9.f; void SetStyle(int32 S); const TCHAR* StyleName() const; float SinceStyle() const { return Clock - StyleSince; }
	UPROPERTY(VisibleAnywhere, Category = Hero) TObjectPtr<class UStaticMeshComponent> Spear; UPROPERTY(Transient) TObjectPtr<class UMaterialInstanceDynamic> SpearLit; UPROPERTY() TArray<TObjectPtr<class UStaticMeshComponent>> Jab;
	/** what the aiming circle shows: seconds since the last cast, shield up, running flat out, hidden in test shots */
	float SinceCast() const { return Clock - CastAt; } int32 ByLast() const { return ByCast; } float Tired() const { return Rest_; } bool IsGuarding() const { return bGuard; } void Unwatch() { bWatch = false; } bool HideAim() const { return bWatch && !bAway; }
protected:
	float SkinHave = 0.f, SkinWant = 0.f, SkinTill = 0.f, FlashA = 0.f, ShockT = 1.f, ShockA = 0.f, AboveW = 0.f, ScopeW = 0.f, InkT = 9.f, InkL = 1.f, InkN = 0.f, BroadW = 0.f, CineF = 80.f, RiseAt = 0.f, Slide = 0.f; uint8 SkinPal = 0; FLinearColor FlashC = FLinearColor::White; FVector ShockP = FVector::ZeroVector; FVector2D TipX = FVector2D::ZeroVector, TipV = FVector2D::ZeroVector; int32 FlinchN = 0; float FlinchD = 0.f, AirMix = 0.f, HeatS = 0.f; bool bTipped = false, bBoltDue = false; TArray<int32> IceK; FTransform SpearRel; FVector AboveE = FVector::ZeroVector; FRotator AboveR = FRotator::ZeroRotator; UPROPERTY(Transient) TObjectPtr<class UMaterialInstanceDynamic> SkinM; UPROPERTY(Transient) TObjectPtr<class UMaterialInstanceDynamic> Lens; void Wounds(float Dt); void LensStep(float Dt); FVector TossA = FVector::ZeroVector, TossB = FVector::ZeroVector, PushD = FVector::ZeroVector; float TossL = .8f, TossH = 0.f, PinT = 0.f, PushT = 0.f, PushS = 0.f; int32 TossTr = -1; bool bPushOk = true;
	void Stride(float Dt, const FVector& Wish, float Fw, bool bCr); void FarStride(float Dt); void EndSlide(); void EndWall(bool bKick); bool WallBy(const FVector& Way, float L, FVector& N, float High = 0.f) const; FVector SlideD = FVector::ForwardVector, WallN = FVector::RightVector, WallD = FVector::ForwardVector, WallLast = FVector::ZeroVector; float SlideV = 0.f, SlideAt = -9.f, WallAt = -9.f, WallV = 0.f, StrideFx = 0.f, WallPh = 0.f; int32 SlideHit = 0; bool bCrWas = false;
	friend class AHeroFoe; bool TryDash(const FVector& Way); void GoDash(const FVector& Way); void LandFx(float Speed, const FVector& At); void Own();
	UPROPERTY(ReplicatedUsing = OnRep_Sync) FHeroSync Sync; UFUNCTION() void OnRep_Sync() { Heard(Sync); } void Heard(const FHeroSync& S); void SendSync(); void SyncStep(float Dt); void Run(const FHeroDeed& D); void Bot(float Dt); uint16 KeyBits() const; TArray<FHeroSync> Snaps; TArray<FHeroDeed> Deeds; FRotator FarRot = FRotator::ZeroRotator; uint16 FarKeys = 0; uint8 FarMode = 1; double SyOff = 0., SyDelay = .06, SyJit = .01, SentAt = 0., HoldTill = 0., DeafTill = 0.; bool bHeard = false, bOwned = false, bBot = false; int32 Dyed = -1; TWeakObjectPtr<AHeroCharacter> LastBy; int32 ByCast = 99; FVector LastPush = FVector::ZeroVector; float RollS = 0.f; void DashStep(float Dt); void EndDash(); FVector DashDir = FVector::ForwardVector, DashFrom = FVector::ZeroVector, Lag = FVector::ZeroVector; float DashT = -1.f, DashAt = -10.f, DashWant = -10.f, BackT = 9.f, FovKick = 0.f; int32 DashCount = 0, DashSay = -1, WarmN = 0; bool bAirDash = false;
	void Demo(float Dt); void InjectKeys(APlayerController* PC); bool bInject = false; void MoveCamera(float Dt); void TurnBody(float Dt, const FVector& Wish); bool bTurning = false, bBackpedal = false, bSteer = false; float MoveYaw = 0.f, MoveYawV = 0.f; void HoldSpear();
	int32 CastCount = 0, LandCount = 0, JumpCount = 0; float LandSpeed = 0.f, CastAt = -10.f, JumpWant = -10.f, GroundAt = 0.f, LastYaw = 0.f, YawRate = 0.f, StepAt = 0.f, Clock = 0.f; bool bGuard = false, bCastQueued = false; FVector LastVel = FVector::ZeroVector, AccSm = FVector::ZeroVector;
	FVector DashLast = FVector::ZeroVector, CamLast = FVector::ZeroVector; float DashAsk = 0.f, DashGo = 1.f; int32 DashHits = 0; float SideFit = 60.f, SideFree = 1.f, BackFree = 1.f; uint8 RimV = 0; void StuckTest(float Dt); bool bInvul = false; public: void Rim(uint8 V); void Unhand(); /** nobody is ever inside the stone, whatever threw him at it */ void Firm(); FVector FirmAt = FVector::ZeroVector; /** not drawn on this screen, for as long as he looks down from the sky */ void Shroud(bool b); void Triumph(AHeroCharacter* O, float Dt); bool Shrouded() const { return bShroud; } private: bool bShroud = false; TArray<TWeakObjectPtr<UPrimitiveComponent>> Veiled; float ShroudT = 0.f; FVector PinP = FVector::ZeroVector; float StallT = 0.f;
	FVector CamP = FVector::ZeroVector, CamV = FVector::ZeroVector; float CamBack = 440.f, CamSide = 60.f, CamUp = 74.f, Fov = 80.f, CamFit = 440.f, BodyV = 0.f; 
	float CamDip = 0.f, CamDipV = 0.f, Kick = 0.f, KickV = 0.f; bool bCam = false;
	// scripted test run
	bool bDemo = false; int32 DemoShot = 0; FString DemoName; TSet<FKey> Held; class AHeroFoe* DemoFoe = nullptr; bool KeyDown(const FKey& K) const; /** the pose of a winner, and how long he has held it; the camera of the last scene */ int32 WinPose = -1; float WinT = 0.f, FinT = -1.f; void Finale(float Dt); bool bWatch = false; FVector WatchAt = FVector::ZeroVector; FRotator WatchRot = FRotator::ZeroRotator; float WatchFov = 40.f;
};

UCLASS()
class BATTLEOFGODS_API AHeroMode : public AGameModeBase
{
	GENERATED_BODY()
public:
	AHeroMode();
	virtual void RestartPlayer(AController* C) override; virtual void PostLogin(APlayerController* C) override; virtual void Logout(AController* C) override;
	/** opens this arena to other people; false if the port can't be had */
	bool OpenArena(const FString& NewCode, bool bLobby); void Go(); /** everybody back into the lobby, with the same code */ void Regroup(); FString Code; bool bWaiting = false; void Seat(AHeroCharacter* H, bool bNew); static constexpr int32 Port = 7777; int32 Count = 0;
};
