// The Divine Arrow, the ultimate. The sun goes out, he is lifted off the floor, his spear becomes an arrow as long as a wagon and the god's own bow opens in his hand.
// It flies through everyone in its way, tears the floor open behind it, sticks, holds its breath, and the sky comes down where it stands.
#include "HeroCast.h"
#include "HeroCharacter.h"
#include "HeroHUD.h"
#include "Components/AudioComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/LightComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/DirectionalLight.h"
#include "HeroMap.h"
#include "Engine/PostProcessVolume.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Kismet/GameplayStatics.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialParameterCollection.h"
#include "Materials/MaterialParameterCollectionInstance.h"

namespace Bow
{
	const FVector Up = FVector::UpVector; constexpr float Wall = 12150.f, Rise = 235.f, BowSz = 2.75f, TakeAt = .62f, OpenAt = .74f, PullAt = 1.20f, FullAt = 1.82f; constexpr float GateAt[3] = { 1.18f, 1.34f, 1.50f }, GateD[3] = { 640.f, 1240.f, 2050.f }, GateR[3] = { 215.f, 330.f, 480.f };
	float Sm(float A, float B, float X) { const float T = FMath::Clamp((X - A)/(B - A), 0.f, 1.f); return T*T*(3.f - 2.f*T); }
	float Out(float t, float k = 3.f) { return 1.f - FMath::Pow(1.f - FMath::Clamp(t, 0.f, 1.f), k); }
	/** opens past its mark and settles */
	float Spring(float t, float F = 9.f, float D = 5.5f) { return t <= 0 ? 0.f : 1.f - FMath::Exp(-D*t)*FMath::Cos(F*t); }
	FVector Flat(const FVector& V) { return FVector(V.X, V.Y, 0).GetSafeNormal(1e-4, FVector::ForwardVector); }
	/** how far along a line until the floor or the wall */
	float Reach(const FVector& P, const FVector& D, float Ground) { float L = 40000.f; if (D.Z < -1e-4f && !FBarrow::bOn) L = FMath::Min(L, float((Ground - P.Z)/D.Z)); const float a = D.X*D.X + D.Y*D.Y, b = P.X*D.X + P.Y*D.Y, c = P.X*P.X + P.Y*P.Y - Wall*Wall; if (a > 1e-5f && b*b > a*c) L = FMath::Min(L, (-b + FMath::Sqrt(b*b - a*c))/a); if (FBarrow::bOn) { float t = 1.f; L = FMath::Min(L, 30000.f); if (FBarrow::Ray(P, P + D*L, &t)) L *= t; } return FMath::Max(L, 60.f); }
}
using namespace Bow;

// ---------------------------------------------------------------- the light of the whole arena
void AHeroMagic::Sky(float Dt)
{
	if (!bSky)
	{
		bSky = true; UWorld* W = GetWorld(); for (TActorIterator<ADirectionalLight> I(W); I; ++I) { Sun = I->GetLightComponent(); SunI = Sun ? Sun->Intensity : 0.f; break; }
		for (TActorIterator<APostProcessVolume> I(W); I; ++I) for (FWeightedBlendable& B : I->Settings.WeightedBlendables.Array) if (UMaterialInterface* M = Cast<UMaterialInterface>(B.Object)) if (M->GetName().StartsWith(TEXT("PP_Ink"))) { InkM = UMaterialInstanceDynamic::Create(M, this); B.Object = InkM; }
		for (TActorIterator<AStaticMeshActor> I(W); I; ++I) if (UMaterialInterface* M = I->GetStaticMeshComponent()->GetMaterial(0)) if (M->GetName() == TEXT("M_Sky")) { DomeM = UMaterialInstanceDynamic::Create(M, this); I->GetStaticMeshComponent()->SetMaterial(0, DomeM); }
		Crowd = LoadObject<UMaterialParameterCollection>(nullptr, TEXT("/Game/Colosseum/Materials/MPC_Crowd.MPC_Crowd")); UE_LOG(LogTemp, Display, TEXT("HERO sky: sun %d ink %d dome %d crowd %d"), Sun != nullptr, InkM != nullptr, DomeM != nullptr, Crowd != nullptr);
	}
	if (Cheer > 0.f) { Cheer = FMath::Max(0.f, Cheer - Dt*.24f); if (Crowd) if (UMaterialParameterCollectionInstance* K = GetWorld()->GetParameterCollectionInstance(Crowd)) K->SetScalarParameterValue(TEXT("Roar"), Sm(0.f, .5f, Cheer)); }
	const float Old = Night; Night += (NightGoal - Night)*(1.f - FMath::Exp(-(NightGoal > Night ? 5.5f : 1.5f)*Dt)); if (NightGoal <= 0.f && Night < .004f) Night = 0.f; const float OldG = Glow; Glow *= FMath::Exp(-(Glow > .02f ? 1.25f : 9.f)*Dt); if (Glow < .003f) Glow = 0.f; const float Hush = FBarrow::bOn ? .80f : 1.f; static float WasHush = 1.f; if (Night == Old && Glow == OldG && Hush == WasHush) return; WasHush = Hush; const float n = Night*(1.f - .80f*Glow);        // the pillar lights the whole arena for a moment
	if (Sun) Sun->SetIntensity(SunI*Hush*(1.f - .90f*n)); if (DomeM) DomeM->SetScalarParameterValue(TEXT("Gain"), FMath::Lerp(1.f, .085f, n)); if (InkM) { auto S = [&](const TCHAR* N, float A, float B) { InkM->SetScalarParameterValue(N, FMath::Lerp(A, B, n)); }; S(TEXT("AmbS"), .70f, .40f); S(TEXT("BounceS"), .95f, .30f); S(TEXT("HazeD"), 1500.f, 9000.f); S(TEXT("BeamD"), 300.f, 6000.f); }
}

// ---------------------------------------------------------------- the bow in his hand
void AHeroMagic::ArrowStart(FCaster& C)
{
	AHeroCharacter* H = C.H; const FVector P = H->GetActorLocation(), Ft = Floor(P); C.From = FVector(P.X, P.Y, G(P) + 92.f); NightGoal = 1.f; H->UnCrouch(); UCharacterMovementComponent* M = H->GetCharacterMovement(); M->StopMovementImmediately(); M->SetMovementMode(MOVE_Flying); M->MaxFlySpeed = 4000;
	H->InkFlash(.13f); H->Trauma = FMath::Max(H->Trauma, .35f); C.Ids.Add(Fx->Sigil(GSigil, PalGold, Ft + Up*14., Up, 560, 9.f, .85f)); if (FFxMark* K = Fx->MarkAt(C.Ids[0])) K->bHold = true; Fx->Mark(GWave, PalSand, Ft, 900, .8f); Fx->Dust(Ft, 90, 22, 1500, 130, PalSand, 1.5f, 60); Fx->Bloom(PalGold, Ft + Up*10., 520, .6f, 16, 20, .25f, .8f);
	for (int i = 0; i < 3; i++) { FFxSwirl& s = Fx->Swirl(i%2 ? PalLight : PalGold, P, 420.f - i*90.f, 46.f, -80.f, 160.f + i*70.f, 1.1f + i*.28f, 8, 1.3f + .2f*i, 17); s.On = H; s.Where = 0; s.Len = .6f; }
	// long ribbons come in from all over the arena
	for (int i = 0; i < 12; i++) { const float a = i*2.399f, r = 1500.f + 160.f*(i%5), T0 = i*.05f, Td = .62f + .05f*(i%3), Cw = i%2 ? 1.f : -1.f, h = 40.f + 130.f*(i%4); const uint8 Pal = i%3 == 1 ? PalLight : i%3 == 2 ? PalFire : PalGold; const int32 K = 22; TSharedRef<int32> Id = MakeShared<int32>(-1); TWeakObjectPtr<AHeroCharacter> W = H; for (int k = 0; k <= K; k++) After(T0 + Td*FMath::Pow(float(k)/K, .75f), [this, W, a, r, h, Cw, k, K, Id, Pal] { if (!W.IsValid() || W->Act != CArrow) { Fx->End(*Id); return; } const float u = float(k)/K, an = a + Cw*2.6f*u*u, q = r*(1.f - Out(u, 1.5f)) + 14.f; const FVector X = W->GetActorLocation() + FVector(FMath::Cos(an)*q, FMath::Sin(an)*q, 0) + Up*FMath::Lerp(h - 80.f, 45.f, u); if (!k) *Id = Fx->Trail(Pal, .55f, .50f, 6, X, FVector(-FMath::Cos(a), -FMath::Sin(a), 0)); else Fx->Follow(*Id, X); if (k == K) { Fx->End(*Id); Fx->Sparks(X, Up, 5, 300, 200, Pal, 1.2f, .5f); } }); }
	for (int i = 0; i < 6; i++) { const int32 b = Fx->Solid(i < 4 ? BowLimb : i == 4 ? BowSun : GodArrow, PalLight, P, FVector(.01f), 99, 3); C.Got.Add(b); if (Fx->At(b).M) { Fx->At(b).M->SetScalarParameterValue(TEXT("T"), 1.f); Fx->At(b).M->SetScalarParameterValue(TEXT("Pal"), i == 5 || (i & 1 && i < 4) ? PalLight : PalGold); } Fx->At(b).Q = FQuat::Identity; }
}
void AHeroMagic::HangBow(FCaster& C, float Open, float Pull, float Fade, float Dt)
{
	AHeroCharacter* H = C.H; if (C.Got.Num() < 5) return; const FVector A = H->GetControlRotation().Vector(), Sd = (Up ^ A).GetSafeNormal(), V = A ^ Sd; const float Ct = .30f; const FVector Bu = (V*FMath::Cos(Ct) + Sd*FMath::Sin(Ct)).GetSafeNormal(), Gp = H->Spot(3) + A*9.; C.Spot = Gp; C.Vib *= FMath::Exp(-7.f*Dt); const float Ring = C.Vib*FMath::Sin(Clock*74.f), Sz = BowSz*FMath::Max(.02f, Open), Bend = .05f + .27f*Pull + .10f*Ring + (1.f - FMath::Min(Open, 1.f))*1.7f; FVector Tip[2];
	for (int k = 0; k < 4; k++) { const int32 i = k/2; const float Sp_ = (k%2 ? -1.f : 1.f)*(.30f + .52f*FMath::Min(Open, 1.f) - .12f*Pull); /* two feathered blades a side, spread like wings, so it reads from behind as well as from the side */ const FVector L = i ? -Bu : Bu; const FQuat Q = FQuat((L ^ -A).GetSafeNormal(), Bend)*FRotationMatrix::MakeFromXZ(A, L).ToQuat()*FQuat(FVector(0, 0, 1), Sp_); FFxSolid& B = Fx->At(C.Got[k]); B.P = Gp; B.Q = Q; B.S0 = B.S1 = FVector(Sz); if (B.M) B.M->SetScalarParameterValue(TEXT("T"), Fade); Tip[i] = Gp + Q.RotateVector(FVector(-4.5, 0, 105))*Sz; }
	{ FFxSolid& B = Fx->At(C.Got[4]); B.P = Gp; B.Q = FQuat(A, Clock*(1.1f + 3.f*Pull))*FRotationMatrix::MakeFromXZ(A, Bu).ToQuat(); B.S0 = B.S1 = FVector(Sz*(1.f + .12f*Pull)); if (B.M) B.M->SetScalarParameterValue(TEXT("T"), Fade); }
	const FVector Mid = (Tip[0] + Tip[1])*.5; const float Back = FMath::Lerp(float((Gp - Mid)|A), FMath::Max(float((Gp - H->Spot(2))|A), 40.f), Pull); const FVector Nk = Gp - A*Back; C.Nock = Nk; C.Dir = A;
	if (Open > .5f && Fade < .6f) { const FVector N1 = Nk + Sd*(12.f*Ring); const float w = 1.f - Fade; Fx->Line({ Tip[0], FMath::Lerp(Tip[0], N1, .5), N1, FMath::Lerp(Tip[1], N1, .5), Tip[1] }, { 1.6f*w, 2.4f*w, 2.8f*w, 2.4f*w, 1.6f*w }, PalLight, .75f, .05f); for (int s = 0; s < 2; s++) { TArray<FVector> L; TArray<float> Wd; for (int i = 0; i <= 26; i++) { const float u = i/26.f, a = u*17.f + Clock*(s ? -9.f : 11.f) + s*3.f, e = FMath::Sin(u*PI)*(5.f + 7.f*Pull); const FVector B = u < .5f ? FMath::Lerp(Tip[0], N1, u*2) : FMath::Lerp(N1, Tip[1], u*2 - 1); L.Add(B + (Sd*FMath::Cos(a) + A*FMath::Sin(a))*e); Wd.Add(1.7f*FMath::Sin(u*PI)*w + .1f); } Fx->Line(L, Wd, PalGold, 1.f, .25f); } }
}
void AHeroMagic::ArrowWind(FCaster& C, float Dt)
{
	AHeroCharacter* H = C.H; const float t = H->ActT; const FVector P = H->GetActorLocation(), Ft = Floor(P); UCharacterMovementComponent* M = H->GetCharacterMovement(); const bool bHold = C.Stage == 1; C.Next -= Dt; C.Next2 -= Dt; const bool bTick = C.Next <= 0; if (bTick) C.Next = .05f;
	{ const float z = float(C.From.Z) + Rise*Sm(.10f, 1.15f, t) + 9.f*FMath::Sin(t*2.1f)*Sm(1.f, 1.5f, t); M->Velocity = FVector((C.From.X - P.X)*4., (C.From.Y - P.Y)*4., FMath::Clamp((z - float(P.Z))/FMath::Max(Dt, .004f), -900.f, 1400.f)); }
	const float Open = Spring((t - OpenAt)/.55f, 6.5f, 4.6f), Pull = Sm(PullAt, FullAt, t); if (t > .25f) H->Skin(PalLight, .30f + .22f*Sm(.3f, 1.8f, t), .12f); H->Shiver = .5f*Pull;
	HangBow(C, Open, Pull, 1.f - Out((t - OpenAt)/.40f, 1.6f), Dt); const FVector A = C.Dir, Sd = (Up ^ A).GetSafeNormal();
	// the spear goes up, comes apart in light, and what comes down is the arrow
	if (t > TakeAt && !(C.Mask & 1)) { C.Mask |= 1; const FVector X = H->Spot(1); Fx->Bloom(PalLight, X, 420, .55f, 20, 19, .5f, 1.1f); Fx->Shell(Ball, PalLight, X, FVector(.2f), FVector(2.6f), .34f); Fx->Sparks(X, Up, 46, 900, 620, PalLight, 1.7f, .8f); Fx->Lamp(X, PalLight, 260, .5f, 2600); Fx->Mark(GWave, PalGold, Ft, 760, .7f); H->Trauma = FMath::Max(H->Trauma, .45f); }
	if (t > OpenAt && !(C.Mask & 2)) { C.Mask |= 2; Fx->Sparks(H->Spot(3), Up, 26, 420, 320, PalGold, 1.5f, .6f); Fx->Say(TEXT("ArrowOpen"), P, 1.f, 1.f, H->GetRootComponent()); Fx->Bloom(PalGold, C.Spot, 360, .5f, 16, 17, .1f, 1.3f, A, 1.f); Fx->Lamp(C.Spot, PalGold, 190, .45f, 2200); H->Rush = .7f; }
	{ const float u = Sm(TakeAt + .20f, PullAt + .12f, t), g = Out((t - TakeAt)/.42f, 2.2f); FFxSolid& B = Fx->At(C.Got[5]); const FVector Hi = H->Spot(2) + Up*(130.f + 60.f*g), N0 = C.Nock + A*200.*.98; const FVector Dv = FMath::Lerp(Up, A, u).GetSafeNormal(1e-3, A); B.P = FMath::Lerp(Hi, N0, u) + (Sd*50. + Up*60.)*FMath::Sin(u*PI); B.Q = FQuat(Dv, (1.f - u)*9.f + Clock*.9f)*FRotationMatrix::MakeFromZX(Dv, Sd).ToQuat(); B.S0 = B.S1 = FVector(.98f*FMath::Max(.02f, g)*(1.f + .015f*Pull*FMath::Sin(Clock*31.f))); if (B.M) { B.M->SetScalarParameterValue(TEXT("T"), 1.f - g); B.M->SetScalarParameterValue(TEXT("Gain"), 1.f + .5f*Pull + (bHold ? .25f*FMath::Sin(Clock*19.f) : 0.f)); } C.Head = B.P + Dv*196.; }
	// gates of light open one behind the other along the shot
	for (int i = 0; i < 3; i++) { if (t > GateAt[i] && C.Ids.Num() <= i + 1) { C.Ids.Add(Fx->Sigil(GGate, i == 1 ? PalLight : PalGold, C.Spot + A*GateD[i], A, GateR[i], 9.f, .42f)); if (FFxMark* K = Fx->MarkAt(C.Ids.Last())) K->bHold = true; Fx->Say(TEXT("ArrowGate"), P, .85f, 1.f + .14f*i, H->GetRootComponent()); Fx->Swirl(PalGold, C.Spot + A*GateD[i], GateR[i]*1.7f, GateR[i], -40, 0, .5f, 6, .5f, 13, A).Len = .5f; } if (C.Ids.Num() > i + 1) if (FFxMark* K = Fx->MarkAt(C.Ids[i + 1])) { K->P = C.Spot + A*GateD[i]; K->X = Sd; K->Y = A ^ Sd; K->R = GateR[i]*(1.f + .03f*FMath::Sin(Clock*5.f + i*2.f)); } }
	if (bTick)
	{
		// the floor gives up its light: slow sparks all round him, dragged upward
		for (int i = 0; i < 4; i++) { const float a = R.FRand()*6.28f, r = FMath::Sqrt(R.FRand())*880.f; FFxBit& b = Fx->Bit(0, i%2 ? PalGold : PalLight, Ft + FVector(FMath::Cos(a)*r, FMath::Sin(a)*r, 6), Up*R.FRandRange(60.f, 260.f), R.FRandRange(.7f, 1.5f), R.FRandRange(1.6f, 3.8f), 0); b.Lift = R.FRandRange(160.f, 420.f); b.Drag = .6f; }
		if (t < .7f) { Fx->Sparks(H->Spot(1), Up, 3, 420, 120, PalLight, 1.2f, .45f); Fx->Lamp(H->Spot(1), PalLight, 30 + 90*t, .1f, 1300); } else if ((C.Mask ^= 4) & 4) Fx->Lamp(C.Head - A*120., PalLight, 55 + 70*Pull, .24f, 1900); else Fx->Lamp(P - A*150. + Up*150. + Sd*110., PalLight, 34, .24f, 460);        // the second one is behind him, so his back is never just a black shape
		if (Pull > .3f) { Fx->Sparks(C.Head + R.VRand()*70., -A, 2, 240, 90, PalLight, 1.1f, .35f); Fx->Sparks(FMath::Lerp(C.Nock, C.Head, R.FRand()), A, 1, 700, 60, PalGold, 1.f, .3f); }
		if (Pull > .9f && R.FRand() < .34f) { const FVector X = C.Head - A*R.FRandRange(0.f, 260.f); Fx->Zap(X, X + (R.VRand() - A*.4)*R.FRandRange(120.f, 260.f), 3.2f, .10f, PalLight, 2, .16f); }
	}
	if (C.Next2 <= 0 && t > PullAt) { C.Next2 = .16f; FFxSwirl& W = Fx->Swirl(R.FRand() < .5f ? PalGold : PalLight, C.Nock, 62, 7, 0, 385, .50f, 4, 1.6f, 7.f, A); W.Len = .55f; FFxSwirl& w = Fx->Swirl(PalGold, Ft, 240, 90, 6, 250, .8f, 3, .7f, 8); w.Len = .5f; }
	if (H->Here()) H->Trauma = FMath::Max(H->Trauma, .06f + .12f*Pull);
}
void AHeroMagic::ArrowLoose(FCaster& C)
{
	AHeroCharacter* H = C.H; const FVector M0 = C.Spot; const FAimAt T = Aim(H, ArrowFar, 30); const FVector D = (T.P - M0).GetSafeNormal(1e-3, C.Dir); FFlight F; F.By = H; F.Team = H->Team; F.From = M0; F.D = D; F.Len = FMath::Min(Reach(M0, D, G(M0) + 20.f), ArrowFar); F.Body = C.Got[5]; C.Got.SetNum(5); if (F.Body >= 0) { FFxSolid& B = Fx->At(F.Body); if (B.M) { B.M->SetScalarParameterValue(TEXT("T"), 0.f); B.M->SetScalarParameterValue(TEXT("Gain"), 1.35f); } }
	F.Tr[0] = Fx->Trail(PalGold, 4.2f, .95f, 9, M0, D); F.Tr[1] = Fx->Trail(PalLight, 2.1f, .60f, 9, M0, D); for (int i = 2; i < 5; i++) F.Tr[i] = Fx->Trail(i == 3 ? PalFire : PalGold, .95f, .85f, 4, M0, D);
	{ const FVector Fd = Flat(D); const float Fl = float(FVector2D(D.X, D.Y).Size())*F.Len, L0 = 260.f; if (Fl > L0 + 200.f) { F.RiftA = L0; F.RiftB = Fl; const FVector Md = Floor(M0) + Fd*(L0 + Fl)*.5; F.Rift = Fx->Sigil(GRift, PalLight, Md + Up*3., Up, (Fl - L0)*.5f, 8.5f, .1f); if (FFxMark* K = Fx->MarkAt(F.Rift)) { K->X = Fd; K->Y = Up ^ Fd; K->Fill = 0.f; } } }
	for (int i = 1; i < C.Ids.Num(); i++) { F.Gates.Add(C.Ids[i]); F.GateAt.Add(GateD[i - 1]); } if (C.Ids.Num()) Fx->Wipe(C.Ids[0], .5f); C.Ids.Reset(); Flights.Add(F);
	if (C.Loop.IsValid()) C.Loop->FadeOut(.04f, 0.f); Fx->Say(TEXT("ArrowLoose"), M0 + D*200., 1.f); H->InkFlash(.17f); HitStop(.10f); H->Shock(M0 + D*300., 1.5f); H->Rush = 1.f; H->KickCam(-190); C.Vib = 1.f; H->ActGo = .3f; H->GetCharacterMovement()->Velocity = -Flat(D)*380.; Fx->Shake(M0, 1.f, 3000);
	Fx->Bloom(PalLight, M0, 620, .55f, 24, 26, .1f, 1.2f, D, .85f); Fx->Bloom(PalGold, M0 - D*30., 520, .65f, 18, 30, .1f, .7f, D, 1.f); Fx->Swirl(PalGold, M0, 40, 330, 0, 1500, .6f, 10, 1.3f, 26, D).Len = .5f; Fx->Sparks(M0, D, 60, 2600, 520, PalLight, 2.f, .7f); Fx->Lamp(M0 + D*120., PalLight, 520, .45f, 4200);
	for (int i = 0; i < 3; i++) Fx->Sigil(GWave, i == 1 ? PalLight : PalSand, M0 + D*(80.f + 260.f*i), D, 420.f + 150.f*i, .55f + .1f*i, .1f); const FVector Ft = Floor(M0); Fx->Mark(GWave, PalSand, Ft, 1300, .9f); Fx->Dust(Ft, 120, 34, 2700, 190, PalSand, 1.9f, 90); Fx->Dust(Ft + D*200., 60, 12, 1500, 210, PalSand, 1.6f, 260);
}
void AHeroMagic::ArrowRest(FCaster& C, float Dt)
{
	AHeroCharacter* H = C.H; UCharacterMovementComponent* M = H->GetCharacterMovement(); HangBow(C, 1.f, 0.f, Sm(.16f, .62f, C.T), Dt); if (C.T > .16f && C.T < .8f && R.FRand() < Dt*60.f && C.Got.Num()) { const FVector X = C.Spot + Fx->At(C.Got[R.RandRange(0, 3)]).Q.RotateVector(FVector(0, 0, R.FRandRange(20.f, 190.f))); FFxBit& b = Fx->Bit(0, R.FRand() < .5f ? PalGold : PalLight, X, R.VRand()*60., R.FRandRange(.6f, 1.2f), R.FRandRange(2.f, 4.f), 0); b.Lift = -60; b.Drag = 1.5f; }
	if (M->MovementMode == MOVE_Flying) { M->Velocity *= FMath::Exp(-3.2f*Dt); if (C.T > .62f) M->SetMovementMode(MOVE_Falling); }
}
void AHeroMagic::ArrowDone(FCaster& C) { for (int32 g : C.Got) Fx->Drop(g); C.Got.Reset(); for (int32 i : C.Ids) Fx->Wipe(i, .3f); C.Ids.Reset(); if (!Flights.Num() && !Falls) NightGoal = 0.f; UCharacterMovementComponent* M = C.H->GetCharacterMovement(); if (M->MovementMode == MOVE_Flying) M->SetMovementMode(MOVE_Falling); }

// ---------------------------------------------------------------- the flight
void AHeroMagic::Fly(float Dt)
{
	// the burst itself: blades of light thrown out of the ground in every direction, long and then thin
	for (int32 i = Stars.Num() - 1; i >= 0; i--) { FStar& S = Stars[i]; S.Age += Dt; const float t = S.Age/1.05f; if (t >= 1.f) { Stars.RemoveAt(i); continue; } for (int k = 0; k < 34; k++) { const float a = k*2.399f + S.Seed, h = FMath::Frac(k*.618f + S.Seed), e = FMath::Lerp(.05f, 1.15f, h*h), q = Out(t/FMath::Lerp(.35f, .9f, FMath::Frac(k*.37f)), 3.f), Ln = FMath::Lerp(1300.f, 3300.f, FMath::Frac(k*.271f + S.Seed))*q; const FVector D(FMath::Cos(a)*FMath::Cos(e), FMath::Sin(a)*FMath::Cos(e), FMath::Sin(e)); Fx->Dart(S.P + D*(Ln*(.55f + .55f*t)), D, Ln*(1.f - .55f*t), 62.f*FMath::Pow(1.f - t, 1.4f)*(.5f + .8f*FMath::Frac(k*.73f)), k%3 ? PalGold : PalLight); } }
	for (int32 i = 0; i < Flights.Num(); i++)
	{
		FFlight& F = Flights[i]; const float Old = F.S; F.Age += Dt; F.S = FMath::Min(F.Len, F.S + 15500.f*Dt*(.35f + .65f*Sm(0.f, .06f, F.Age))); const FVector D = F.D, P = F.From + D*F.S; FVector X = (Up ^ D).GetSafeNormal(1e-3, FVector::RightVector); const FVector Y = D ^ X, Fd = Flat(D); const float Grow = 1.f + 1.75f*Out(F.Age/.22f, 2.f);
		if (F.Body >= 0) { FFxSolid& B = Fx->At(F.Body); B.P = P - D*(150.f*Grow); B.Q = FQuat(D, F.Age*13.f)*FRotationMatrix::MakeFromZX(D, X).ToQuat(); B.S0 = B.S1 = FVector(Grow); }
		for (int k = 0; k < 2; k++) Fx->Follow(F.Tr[k], P - D*(k ? 40.f : 210.f)); for (int k = 2; k < 5; k++) { const int32 n = 4; for (int q = 1; q <= n; q++) { const float s = FMath::Lerp(Old, F.S, float(q)/n), a = s*.0046f + (k - 2)*2.094f, r = 60.f + 125.f*Out(s/1500.f, 2.f); Fx->Follow(F.Tr[k], F.From + D*(s - 120.f) + (X*FMath::Cos(a) + Y*FMath::Sin(a))*r); } }
		for (int32 g = F.Gates.Num() - 1; g >= 0; g--) if (F.S > F.GateAt[g]) { if (FFxMark* K = Fx->MarkAt(F.Gates[g])) { const FVector Q = K->P; Fx->Bloom(PalGold, Q, K->R*2.3f, .55f, 18, 24, .1f, .9f, D, 1.f); Fx->Sigil(GWave, PalLight, Q, D, K->R*2.6f, .5f, .1f); Fx->Sparks(Q, D, 22, 1800, 900, PalLight, 1.8f, .6f); } Fx->Wipe(F.Gates[g], .30f); F.Gates.RemoveAt(g); F.GateAt.RemoveAt(g); }
		if (FFxMark* K = Fx->MarkAt(F.Rift)) { const float s = F.S*float(FVector2D(D.X, D.Y).Size()); K->Fill = FMath::Clamp((s - F.RiftA)/(F.RiftB - F.RiftA), 0.f, 1.f); }
		while (F.NextRing < F.S) { const FVector Q = F.From + D*F.NextRing; Fx->Sigil(GWave, F.NRing%2 ? PalGold : PalLight, Q, D, 300.f + 60.f*(F.NRing%3), .62f, .1f); if (F.NRing%2 == 0) Fx->Swirl(PalGold, Q, 70, 360, -200, 320, .55f, 5, .6f, 17, D).Len = .5f; Fx->Lamp(Q, PalLight, 210, .35f, 2600); F.NRing++; F.NextRing += F.Len > 6000 ? 1150.f : 800.f; }
		// the floor splits open under it and folds outward
		const float Stp = FMath::Max(270.f, F.Len/26.f); while (F.NextSlab < F.S) { const FVector Q = Floor(F.From + D*F.NextSlab), Sd = Up ^ Fd; const float h = float(F.From.Z + D.Z*F.NextSlab) - G(Q), k = 1.f - Sm(420.f, 950.f, h); if (k > .05f && Q.Size2D() < Wall - 60) for (int s = -1; s <= 1; s += 2) { const float z = R.FRandRange(.65f, 1.25f)*k; const int32 b = Fx->Solid(Slab1 + R.RandRange(0, 2), PalLight, Q + Sd*(s*R.FRandRange(120.f, 200.f)), FVector(z, z, z*1.05f), 2.5f + R.FRand()*.8f, 1); FFxSolid& B = Fx->At(b); B.High = R.FRandRange(5.f, 50.f); B.Q = FQuat(Up, FMath::Atan2(Fd.Y, Fd.X) + R.FRandRange(-.3f, .3f)); B.W = Fd*(s*-1.f)*R.FRandRange(.45f, .85f); B.Heat = 1.f; Fx->Dust(Q + Sd*(s*150.), 40, 3, 520, 170*k, PalSand, 1.7f, 210); } if (k > .05f) Fx->Sparks(Q, Up + D*.4, 9, 1100, 420, PalLight, 1.5f, .8f); F.NextSlab += Stp; }
		for (AHeroCharacter* O : TArray<AHeroCharacter*>(All)) if (O && O->Team != F.Team && !O->bDown && !F.Had.Contains(O)) { const float s = FMath::Clamp(float((O->GetActorLocation() - F.From)|D), Old - 60.f, F.S); const FVector q = F.From + D*s, c = O->GetActorLocation(); const float h = O->GetCapsuleComponent()->GetScaledCapsuleHalfHeight(); const FVector B(c.X, c.Y, FMath::Clamp(q.Z, c.Z - h, c.Z + h)); if (s > 40.f && FVector::Dist(q, B) < 145.f) { F.Had.Add(O); FHeroHit K; K.Damage = 50; K.From = q - D*120.; K.Push = Fd*1500. + Up*520.; K.bNoBlock = K.bHeavy = true; K.Stun = .8f; K.Cast = CArrow; K.By = F.By; K.Pal = PalLight; Strike(O, K); Fx->Bloom(PalLight, c, 520, .55f, 20, 22, .1f, 1.1f, D, .9f); Fx->Sparks(c, D, 60, 2200, 700, PalLight, 2.f, .7f); Fx->Say(TEXT("HeavenHit"), c, 1.f); } }
		if (!F.bBy && F.S > F.Len*.35f) { F.bBy = true; Fx->Say(TEXT("ArrowPass"), P, 1.f); }
		if (F.S < F.Len) continue;
		UE_LOG(LogTemp, Display, TEXT("HERO arrow struck %.0f away, way %s, went through %d"), F.Len, *D.ToCompactString(), F.Had.Num());
		// it sticks. A breath of nothing, everything drawn inward, then the sky
		const FVector E = P, Rim = E.Size2D() > Wall - 380 ? FVector(E.GetSafeNormal2D()*(Wall - 380)) : E, Pt = Floor(Rim); AHeroCharacter* By = F.By; for (int32 k : F.Tr) Fx->End(k); for (int32 g : F.Gates) Fx->Wipe(g, .30f); F.Gates.Reset(); Fx->Wipe(F.Rift, .9f); const int32 Body = F.Body; if (Body >= 0) { FFxSolid& B = Fx->At(Body); B.Mode = 5; B.Age = 0; B.Life = 7.f; B.P = E - D*(90.f*Grow); }
		Fx->Bloom(PalLight, E, 720, .5f, 22, 26, .4f, .8f, -D); Fx->Sparks(E, -D + Up*.5, 60, 1700, 900, PalLight, 1.9f, .8f); Fx->Dust(Pt, 80, 18, 1500, 210, PalSand, 1.7f, 200); Fx->Mark(GCrack, PalLight, Pt, 620, 7.f, .12f); Fx->Mark(GWave, PalSand, Pt, 900, .7f); Fx->Lamp(E - D*150., PalLight, 420, .5f, 4200); Fx->Shake(Pt, .7f, 9000); HitStop(.05f); Falls++;
		const FVector Near_ = Ear(Pt); Fx->Say(TEXT("ArrowStick"), Near_, 1.f); Fx->Say(TEXT("ArrowSuck"), Near_, 1.f, 1.f, nullptr, .06f);
		for (int k = 0; k < 4; k++) { FFxSwirl& W = Fx->Swirl(k%2 ? PalLight : PalGold, Pt + Up*30., 1700.f - 240.f*k, 30.f, 20.f + 90.f*k, 60.f, .60f, 9, .75f + .1f*k, 34); W.Len = .5f; } Fx->Dust(Pt, 1300, 30, -1900, 170, PalSand, .9f, 40);
		const int32 Sg = Fx->Sigil(GSigil, PalLight, Pt + Up*5400., Up, 3600, 5.2f, .60f), S2 = Fx->Sigil(GSigil, PalGold, Pt + Up*2600., Up, 1500, 4.6f, .55f), S3 = Fx->Sigil(GSigil, PalGold, Pt + Up*4., Up, 1500, 5.5f, .50f); (void)Sg; (void)S2; (void)S3;
		for (AHeroCharacter* O : All) if (O && O->Team != F.Team && FVector::Dist2D(O->GetActorLocation(), Pt) < 1500) if (AHeroHUD* U = O->Here() ? Cast<AHeroHUD>(Cast<APlayerController>(O->GetController())->GetHUD()) : nullptr) U->Warn(true, .8f);
		After(.62f, [this, By, Pt] { SkyFall(By, Pt); }); Flights.RemoveAt(i--);
	}
}
/** far away things this big are still heard close */
FVector AHeroMagic::Ear(const FVector& P) const { for (AHeroCharacter* H : All) if (H && H->Here()) { const FVector d = P - H->GetActorLocation(); return H->GetActorLocation() + d.GetClampedToMaxSize(900); } return P; }
void AHeroMagic::SkyFall(AHeroCharacter* By, const FVector& P)
{
	const uint8 Tm = By ? By->Team : 9; for (AHeroCharacter* H : All) if (H->Here()) { H->InkFlash(.19f); H->Shock(P + Up*250., 1.8f); H->Rush = 1.f; } HitStop(.09f); Fx->Shake(P, 1.f, 26000); Fx->Say(TEXT("ArrowFall"), Ear(P), 1.f); for (int k = 0; k < 2; k++) After(.5f + .8f*k, [this, k] { static const TCHAR* N[2] = { TEXT("/Game/Colosseum/Sound/S_Roar_1.S_Roar_1"), TEXT("/Game/Colosseum/Sound/S_Roar_4.S_Roar_4") }; if (USoundBase* S = LoadObject<USoundBase>(nullptr, N[k])) { UE_LOG(LogTemp, Display, TEXT("HERO heard %s %.3f vol %.2f pitch 1.000 far 0 wait 0.00"), *S->GetName(), GetWorld()->GetTimeSeconds(), k ? .8f : 1.1f); UGameplayStatics::PlaySound2D(this, S, k ? .8f : 1.1f, k ? .97f : 1.f); } }); Glow = 1.f; Cheer = 1.f;
	// the pillar, many skins deep, thick then thin
	for (int i = 0; i < 6; i++) After(i*.17f, [this, P, i] { const float w = 10.5f - i*1.05f; Fx->Shell(Tube, PalLight, P - Up*30., FVector(w*.45f, w*.45f, 95), FVector(w, w, 95), 1.15f, 2.f); if (i < 4) Fx->Shell(Tube, PalGold, P - Up*30., FVector(w*.7f, w*.7f, 95), FVector(w*1.25f, w*1.25f, 95), .85f, 2.f); FFxSwirl& A = Fx->Swirl(i%2 ? PalGold : PalLight, P, 720, 900 + 60*i, 20, 4600, 1.5f, 6, 1.7f, 46); A.Len = .55f; Fx->Lamp(P + Up*500., PalLight, 1500.f - 200.f*i, .55f, 9000); });
	Fx->Shell(Ball, PalLight, P, FVector(1.f), FVector(30, 30, 20), .55f); Fx->Shell(Ball, PalGold, P, FVector(1.f), FVector(44, 44, 27), .85f); Fx->Shell(Ball, PalSand, P, FVector(1.f), FVector(62, 62, 13), 1.25f);
	Stars.Add({ P, 0.f, R.FRand()*50.f });
	Fx->Mark(GSun, PalLight, P, 3300, 1.3f); Fx->Mark(GSun, PalGold, P, 2200, 1.7f); Fx->Mark(GCrack, PalLight, P, 1750, 9.f, .22f); Fx->Mark(GScorch, PalGold, P, 980, 11.f, .15f); for (int i = 0; i < 4; i++) After(i*.13f, [this, P, i] { Fx->Mark(GWave, i%2 ? PalGold : PalSand, P, 2600.f + 500.f*i, 1.1f); });
	Fx->Bloom(PalLight, P + Up*40., 2300, .95f, 30, 74, .55f, .55f); Fx->Bloom(PalGold, P + Up*40., 2900, 1.25f, 26, 92, .30f, .8f); Fx->Bloom(PalFire, P + Up*20., 1700, .8f, 20, 60, .9f, .4f); Fx->Sparks(P + Up*90., Up, 130, 4200, 2200, PalLight, 3.4f, 1.7f);
	Fx->Dust(P, 700, 26, 4600, 290, PalSand, 1.7f, 120); Fx->Dust(P, 260, 7, 1700, 260, PalSand, 1.5f, 700); After(.12f, [this, P] { Fx->Dust(P, 1500, 24, 2300, 230, PalSand, 2.0f, 80); });
	for (int i = 0; i < 6; i++) After(.05f + i*.08f, [this, P, i] { Fx->Sigil(GWave, i%2 ? PalGold : PalLight, P + Up*(4600.f - i*820.f), Up, 1500, .8f, .1f); });
	for (int r = 0; r < 4; r++) { const int32 n = 7 + r*4; const float d = 420.f + r*330.f; for (int i = 0; i < n; i++) { const float a = (i + R.FRandRange(-.3f, .3f))/n*6.283f + r; const FVector O(FMath::Cos(a), FMath::Sin(a), 0), Q = P + O*(d*R.FRandRange(.9f, 1.1f)); if (Q.Size2D() > Wall - 80) continue; const float s = R.FRandRange(1.0f, 2.1f)*(1.f - .13f*r); const int32 k = Fx->Solid(Slab1 + R.RandRange(0, 2), PalLight, Q, FVector(s, s, s*1.15f), 3.4f + R.FRand(), 1); FFxSolid& B = Fx->At(k); B.Delay = .02f + d/5200.f; B.High = R.FRandRange(10.f, 90.f); B.Q = FQuat(Up, a + PI*.5f + R.FRandRange(-.35f, .35f)); B.W = FVector(-O.Y, O.X, 0)*R.FRandRange(.35f, .8f); B.Heat = 1.f; } }
	for (int i = 0; i < 20; i++) { const float a = R.FRand()*6.28f; const int32 k = Fx->Solid(i%3, PalLight, P + FVector(FMath::Cos(a), FMath::Sin(a), .3)*300., FVector(R.FRandRange(.25f, .85f)), R.FRandRange(2.6f, 3.8f), 0); FFxSolid& B = Fx->At(k); const float v = R.FRandRange(500.f, 1700.f); B.V = FVector(FMath::Cos(a)*v, FMath::Sin(a)*v, R.FRandRange(1100.f, 2300.f)); B.W = R.VRand()*9.f; B.Heat = 1.f; }
	Clear(P, 1600); for (AHeroCharacter* H : TArray<AHeroCharacter*>(All)) if (H && H->Team != Tm && !H->bDown && FVector::Dist(H->GetActorLocation(), P) < 1290) { const float d = float(FVector::Dist2D(H->GetActorLocation(), P)), k = 1.f - Sm(420.f, 1250.f, d); FHeroHit Q; Q.Damage = 18.f + 34.f*k; Q.From = P + Up*60.; Q.bNoBlock = k > .85f; Q.bHeavy = true; Q.ShieldCost = 100; Q.Push = Flat(H->GetActorLocation() - P)*(700. + 700.*k) + Up*(420. + 460.*k); Q.Stun = .5f; Q.Cast = CArrow; Q.By = By; Q.Pal = PalLight; const int32 Rs = int32(Strike(H, Q)); UE_LOG(LogTemp, Display, TEXT("HERO arrow blast hit at %.0f for %.0f -> %d, left %.0f"), d, Q.Damage, Rs, H->Health); }
	// arrows rain out of the ring in the clouds, stay standing in the sand and go out one by one
	for (int i = 0; i < 30; i++) After(.55f + i*.062f, [this, By, P, i] { const float a = i*2.399f + R.FRandRange(-.3f, .3f), r = 260.f + 1300.f*FMath::Sqrt((i + .5f)/30.f); FVector To = P + FVector(FMath::Cos(a)*r, FMath::Sin(a)*r, 0); if (To.Size2D() > Wall - 120) return; const FVector S0 = P + FVector(FMath::Cos(a + .5f), FMath::Sin(a + .5f), 0)*r*.55 + Up*3900.; const FVector D = (To - S0).GetSafeNormal(); FShot& S = Shoot(CArrow, By, S0, D*9500., 26, 5, 1.6f); S.Trail = Fx->Trail(i%3 ? PalGold : PalLight, 1.05f, .32f, 6, S0, D); S.Body = Fx->Solid(GodArrow, PalLight, S0, FVector(.62f), 9, 3); });
	for (int i = 0; i < 90; i++) After(.3f + i*.055f, [this, P, i] { for (int k = 0; k < 3; k++) { const float a = R.FRand()*6.28f, r = FMath::Sqrt(R.FRand())*1300.f; FFxBit& b = Fx->Bit(0, k ? PalGold : PalLight, P + FVector(FMath::Cos(a)*r, FMath::Sin(a)*r, 8), FVector(0, 0, R.FRandRange(60.f, 240.f)) + R.VRand()*70., R.FRandRange(1.2f, 2.6f), R.FRandRange(2.f, 5.f), 0); b.Lift = R.FRandRange(60.f, 260.f); b.Drag = .7f; } if (i%6 == 0) Fx->Lamp(P + Up*160., PalGold, 260.f*(1.f - i/90.f), .5f, 3000); });
	After(3.1f, [this] { Falls = FMath::Max(0, Falls - 1); if (!Falls && !Flights.Num() && !All.ContainsByPredicate([](const AHeroCharacter* H) { return H && H->Act == CArrow && !H->ActEnd; })) NightGoal = 0.f; });
}
/** one of the small ones lands */
void AHeroMagic::RainHit(FShot& S, AHeroCharacter* Who)
{
	const FVector P = S.P, D = S.V.GetSafeNormal(); FHeroHit H; H.Damage = S.Dmg; H.From = P - D*60.; H.ShieldCost = 14; H.Push = Up*120.; H.Cast = CArrow; H.By = S.By; H.Pal = PalLight; if (Who) Strike(Who, H); Fx->Bloom(PalLight, P, 230, .36f, 11, 13, .7f, .7f); Fx->Sparks(P, Up, 14, 800, 380, PalLight, 1.5f, .55f); Fx->Mark(GWave, PalGold, P, 260, .42f); Fx->Mark(GCrack, PalLight, P, 150, 3.f, .08f); Fx->Dust(Floor(P), 16, 4, 420, 95, PalSand, 1.f, 110); Fx->Lamp(P + Up*60., PalLight, 90, .22f, 1100); Fx->Shake(P, .10f, 2400); if (S.Seed < 20.f) Fx->Say(TEXT("ArrowRain"), P, .75f);
	const int32 b = Fx->Solid(GodArrow, PalLight, P - D*100., FVector(.62f), 2.6f + R.FRand()*1.8f, 5); Fx->At(b).Q = FRotationMatrix::MakeFromZ(D).ToQuat();
}

// ---------------------------------------------------------------- what the player sees while it gathers: his face, then round his shoulder as the bow opens
bool AHeroMagic::Cine(const AHeroCharacter* H, FVector& E, FRotator& Ro, float& Fv, float& W) const
{
	const FCaster* C = Man(H); W = 0.f; if (C && H->Here() && C->Stage == 1 && C->Cast == CEye) { Ro = H->GetControlRotation(); E = C->Spot + Ro.Vector()*95.; Fv = 92.f; W = Sm(0.f, .30f, C->T); return W > 0.f; }
	if (C && H->Here() && C->Cast == CSerpent && C->Stage > 0)
	{
		Ro = H->GetControlRotation(); Ro.Pitch = FMath::Clamp(FRotator::NormalizeAxis(Ro.Pitch) - 10.f, -38.f, 12.f); const FVector q(C->Spot.X, C->Spot.Y, FMath::Lerp(C->Spot.Z, double(G(C->Spot) + 130.f), .72)); { const float s = Sm(.02f, .35f, C->T)*(1.f - Sm(.95f, 1.75f, C->T)); E = q - Ro.Vector()*(620. + 160.*s) + Up*(170. + 190.*s) + (Up ^ Flat(Ro.Vector()))*(430.*s); } E.Z = FMath::Max(E.Z, double(G(C->Spot) + 120.f)); if (E.Size2D() > Wall - 60) { const FVector2D g = FVector2D(E.X, E.Y).GetSafeNormal()*(Wall - 60); E.X = g.X; E.Y = g.Y; } Fv = 86.f; W = C->Stage == 1 ? Sm(.05f, .55f, C->T) : 1.f - Sm(0.f, .38f, C->T); return W > 0.f;
	}
	if (C && H->Here() && C->Cast == CStatue && C->Stage > 0)
	{
		// he looks up at what he has called, and back down with the blade
		Ro = H->GetControlRotation(); const float u = Sm(.10f, .75f, C->T)*(1.f - Sm(1.70f, 2.0f, C->T)); Ro.Pitch = FRotator::NormalizeAxis(Ro.Pitch) + 23.f*u; E = H->GetActorLocation() - Ro.Vector()*(620. - 90.*u) + Up*(150. - 20.*u) + (Up ^ Flat(Ro.Vector()))*110.; E.Z = FMath::Max(E.Z, double(G(E) + 40.f)); { const FVector Hd = H->GetActorLocation() + Up*70.; FHitResult Ht; FCollisionQueryParams Qp(NAME_None, false, H); for (float Rd : { 24.f, 6.f }) if (!H->GetWorld()->SweepSingleByChannel(Ht, Hd, E, FQuat::Identity, ECC_Camera, FCollisionShape::MakeSphere(Rd), Qp)) break; else if (!Ht.bStartPenetrating) { E = Ht.Location; break; } }        // never from behind a wall or a cart
		 if (E.Size2D() > Wall - 60) { const FVector2D g = FVector2D(E.X, E.Y).GetSafeNormal()*(Wall - 60); E.X = g.X; E.Y = g.Y; } Fv = 92.f - 11.f*u; W = C->Stage == 1 ? Sm(.02f, .60f, C->T) : 1.f - Sm(0.f, .6f, C->T); return W > 0.f;
	}
	if (C && H->Here() && C->Stage == 1 && C->Cast == CBorrow && C->Prey && C->T > .10f) { const AHeroCharacter* O = C->Prey; Ro = O->GetControlRotation(); E = O->GetMesh()->GetSocketLocation(TEXT("head")) + Ro.Vector()*34. + Up*10.; Fv = 78.f; W = 1.f; return true; }
	if (!C || C->Cast != CArrow || C->Stage > 0 || !H->Here()) return false; const float t = H->ActT; W = 1.f - Sm(1.18f, 1.72f, t); if (W <= 0.f) return false;
	const float Yw = H->GetControlRotation().Yaw, u = Sm(.62f, 1.64f, t), Az = FMath::Lerp(18.f + 26.f*t, 176.f, u), Ds = FMath::Lerp(FMath::Lerp(330.f, 262.f, Out(t/.75f, 2.f)), 760.f, u); const FVector Pv = H->GetActorLocation() + Up*FMath::Lerp(38.f, 40.f, u), O = FRotator(0, Yw - Az, 0).Vector(); E = Pv + O*Ds + Up*FMath::Lerp(-62.f, 60.f, u); E.Z = FMath::Max(E.Z, double(G(E) + 24.f)); if (E.Size2D() > Wall - 60) { const FVector2D q = FVector2D(E.X, E.Y).GetSafeNormal()*(Wall - 60); E.X = q.X; E.Y = q.Y; }
	const FQuat A = (Pv + Up*26. - E).ToOrientationQuat(), B = H->GetControlRotation().Quaternion(); Ro = FQuat::Slerp(A, B, Sm(.80f, 1.f, u)).Rotator(); Fv = FMath::Lerp(66.f, 84.f, u); return true;
}
float AHeroMagic::Broad(const AHeroCharacter* H) const { const FCaster* C = Man(H); if (C && C->Cast > CStatue) return C->Stage == 0 ? .36f*FMath::SmoothStep(.26f, .75f, C->T) : C->bBeam && C->Stage == 1 ? .48f : 0.f; if (C && C->Cast > CStill) { const float k = C->Cast == CChariot ? .75f : C->Cast == CStatue ? (C->Stage > 0 ? 1.f : .3f) : C->Cast == CStar ? .55f : C->Cast == CWave || C->Cast == CHands ? .45f : 0.f; return C->Stage == 1 || (C->Stage == 0 && C->T > C->H->ActWind*.5f) ? k : 0.f; } return C && C->Cast == CArrow && H->ActT > 1.f ? (C->Stage < 2 ? 1.f : .6f) : 0.f; }
