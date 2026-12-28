// The hero's body. Motion-captured steps drive the legs; everything above the hips is held by springs,
// so any action can flow into any other from wherever the body happens to be.
#pragma once
#include "CoreMinimal.h"
#include "Animation/AnimInstance.h"
#include "Animation/AnimInstanceProxy.h"
#include "HeroAnim.generated.h"

class UAnimSequence;

/** What the body needs to know each frame. Written by the character, read by the animation thread. */
struct FHeroInput
{
	FVector Velocity = FVector::ZeroVector;      // world, cm/s
	FVector Accel = FVector::ZeroVector;         // world, cm/s2, measured
	float AimPitch = 0.f;                        // degrees, up is positive
	float AimYaw = 0.f;                          // where he looks, relative to his body; right is positive
	bool bCombat = false;                        // shield up or casting: the chest squares up to the target
	float YawRate = 0.f;                         // degrees per second
	float LandSpeed = 0.f;                       // downward speed of the last landing
	int32 LandCount = 0, CastCount = 0, JumpCount = 0, DashCount = 0; FVector DashDir = FVector::ForwardVector; bool bDash = false;
	bool bFalling = false, bCrouch = false, bGuard = false;
	int32 Style = 0;                             // which way of running (HeroStyle.h)
	int32 Beat = 0; int32 Act = -1, FlinchN = 0; float ActT = 0.f, ActGo = -1.f, ActWind = .5f, Shiver = 0.f, FlinchD = 0.f; bool bActEnd = false, bPlunge = false, bFrozen = false;        // which cast he is in the middle of
	bool bRun = false, bBeam = false; float Slide = 0.f, Wall = 0.f, Hover = 0.f;        // running flat out; sliding on one hip; along a wall (which side); how far off the floor he hangs
	bool bSquare = false;                        // shield button held: he keeps facing the shield's way and side-steps
};

/** Spring with speed (rad/s) and damping ratio. Never pops: only its goal changes. */
template<typename T> struct TSpring
{
	T X, V;
	TSpring() : X(ForceInit), V(ForceInit) {}
	void Step(const T& Goal, float W, float Z, float H)
	{
		const float F = 1.f + 2.f*H*Z*W, HOO = H*W*W, HHOO = H*HOO, D = 1.f/(F + HHOO);
		const T X0 = X; X = (X*F + V*H + Goal*HHOO)*D; V = (V + (Goal - X0)*HOO)*D;
	}
};
struct FFloatSpring
{
	float X = 0, V = 0;
	void Step(float Goal, float W, float Z, float H)
	{
		const float F = 1.f + 2.f*H*Z*W, HOO = H*W*W, HHOO = H*HOO, D = 1.f/(F + HHOO), X0 = X;
		X = (F*X + H*V + HHOO*Goal)*D; V = (V + HOO*(Goal - X0))*D;
	}
};

/** One arm described the way an animator would: where the hand is, where the elbow points, how the fingers lie. */
struct FArmPose
{
	FVector Hand = FVector::ZeroVector;     // outward, forward, up from the top of the chest (cm)
	FVector Pole = FVector(1, -.4, -1);     // elbow direction, same axes
	FVector Fingers = FVector(0, 1, 0);     // way the fingers point
	FVector Back = FVector(1, 0, 0);        // way the back of the hand faces
	FVector Clav = FVector::ZeroVector;     // shoulder shift (cm)
	float Curl[5] = { .3f,.3f,.35f,.4f,.45f }; // thumb to little finger, radians per joint
	static FArmPose Lerp(const FArmPose& A, const FArmPose& B, float T);
};
struct FArmSpring { TSpring<FVector> Hand, Pole, Fingers, Back, Clav; FFloatSpring Curl[5]; void Step(const FArmPose& G, float W, float Z, float H); void Snap(const FArmPose& G); };

struct FFootPlant { FVector Pos = FVector::ZeroVector, From = FVector::ZeroVector, To = FVector::ZeroVector; bool bSwing = false; float Yaw = 0, FromYaw = 0, T = 1.f, Dur = .2f; bool bLocked = false; FVector Ball = FVector::ZeroVector, Off = FVector::ZeroVector, Last = FVector::ZeroVector; bool bDown = false; };

/** Hanging cloth, moved like an animator would: every column follows the same few damped swings, so folds can never cross, knot or cling. */
struct FClothSheet
{
	int32 Cols = 0, Rows = 0, Anchor = 0; bool bRing = false, bCape = false, bReady = false; TArray<int32> Bones; TArray<FVector> Rest, RestLocal, Out, P; TArray<float> Len, Tol, Push, Tuck, Ang, AngV;
	FFloatSpring Back[8], Side[8];
};

struct FHeroProxy : public FAnimInstanceProxy
{
	FHeroProxy() {}
	FHeroProxy(UAnimInstance* I) : FAnimInstanceProxy(I) {}
	virtual void PreUpdate(UAnimInstance* I, float Dt) override;
	virtual void Update(float Dt) override { Pending = In.bFrozen ? 0.f : FMath::Min(Pending + Dt, .1f); }
	virtual bool Evaluate(FPoseContext& Out) override;

	// shared with the game thread
	FHeroInput In; float BlinkOut = 0.f, StepPhase = 0.f, MoveAmount = 0.f; FVector HandR = FVector::ZeroVector;

private:
	struct FClip { UAnimSequence* S = nullptr; float Len = 1.f, Stride = 100.f; };
	FClip Walk[8], Jog[8], AWalk[8], AJog[8], Runs[8], Idle, Jump, Fall; bool bClips = false; float Pending = 0.f, Time = 0.f;
	TArray<FTransform> L, C, RefL, RefC; TArray<int32> Par; int32 NB = 0; bool bBones = false; uint16 Serial = 0;
	int32 Bone(FName N) const; int32 b_root, b_pelvis, b_spine[5], b_neck[2], b_head, b_shield, b_eye[2];
	int32 b_clav[2], b_ua[2], b_ut[2][2], b_la[2], b_lt[2][2], b_hand[2], b_fing[2][5][3], b_th[2], b_tt[2][2], b_calf[2], b_foot[2], b_ball[2];
	void Cache(const FBoneContainer& BC); void LoadClips(UAnimInstance* I); void Refresh(int32 From); void SetRot(int32 B, const FQuat& Q); void Turn(int32 B, const FQuat& D); void Place(int32 B, const FTransform& T);
	void AddClip(const FClip& K, float T, float W, const FBoneContainer& BC, FCompactPose& Acc, float& Sum);
	void Arm(int32 S, const FVector& Origin, const FQuat& Aim, float H); void Leg(int32 S, const FVector& Foot, const FQuat& FootRot, const FVector& Pole); void Fingers(int32 S);
	void SheetInit(FClothSheet& S, const TCHAR* Name, int32 Cols, int32 Rows, FName Anchor, bool bCape, const TArray<FVector>& Ends); void SheetStep(FClothSheet& S, float Dt, const FVector& VL, const FVector& AL); void SkirtStep(FClothSheet& S, float Dt, const FVector& VL, const FVector& AL); FVector KeepOut(const FVector& P, float R) const;

	// state
	float WSty[8] = {}, WDir[8] = {}, WRun = 0.f, FightW = 0.f, IdleW = 1.f, Phase = 0.f, IdleT = 0.f, JumpT = 0.f, FallT = 0.f; int32 SeenLand = 0, SeenCast = 0, SeenJump = 0; bool bWasDash = false, bGoing = false; FVector HipMid = FVector::ZeroVector; bool bHip = false; float CastT = 10.f, CastFrom = 0.f; int32 CastSide = 0;
	FFloatSpring Spr, ActW, ActC, ActP, Knee, SlideW, FloatW; int32 SeenFlinch = 0; FFloatSpring Air, Crouch, GuardS, Dip, Twist, LeanF, LeanS, Pitch, HeadLag, Sway, MoveS, RootYaw, Lunge, AimW, HeadY, AimT, SquareS; float StepP = 0.f; bool bStepping = false; FArmSpring A[2]; TSpring<FVector> Inert; FFootPlant Foot[2]; bool bInit = false; float LastYaw = 0.f, HipYaw = 0.f; FVector LastLoc = FVector::ZeroVector;
	float NextBlink = 2.f, BlinkT = 9.f, NextLook = 1.f; FVector2D Look = FVector2D::ZeroVector; TSpring<FVector> EyeS; FRandomStream Rnd{ 7 }; float FlexT = 9.f, NextFlex = 5.f;
	FClothSheet Cape, Skirt; float WaveT = 0.f, WaveS = 0.f; FVector VelSm = FVector::ZeroVector;
};

UCLASS()
class BATTLEOFGODS_API UHeroAnim : public UAnimInstance
{
	GENERATED_BODY()
public:
	FHeroInput Input; float Blink = 0.f, StepPhase = 0.f, MoveAmount = 0.f;
	/** walk x8, jog x8 (forward, then clockwise), idle, jump, fall */
	UPROPERTY() TArray<TObjectPtr<UAnimSequence>> Clips;
	virtual FAnimInstanceProxy* CreateAnimInstanceProxy() override { return new FHeroProxy(this); }
	virtual void DestroyAnimInstanceProxy(FAnimInstanceProxy* P) override { delete P; }
	virtual void NativePostEvaluateAnimation() override;
};
