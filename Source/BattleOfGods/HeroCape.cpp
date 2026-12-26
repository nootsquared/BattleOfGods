#include "HeroCape.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Misc/CommandLine.h"
#include "GameFramework/PlayerController.h"
#include "Camera/PlayerCameraManager.h"
#include "GameFramework/Pawn.h"
#include "Engine/World.h"
#include "ProfilingDebugging/CsvProfiler.h"
CSV_DECLARE_CATEGORY_EXTERN(Hero);

namespace
{
	float Sm(float A, float B, float X) { const float T = FMath::Clamp((X - A)/(B - A), 0.f, 1.f); return T*T*(3.f - 2.f*T); }
	constexpr float Long = 113.f; constexpr int32 NU = 19, NV = 26, FU = (NU - 1)*2 + 1, FV = (NV - 1)*2 + 1;
	float Half(float v) { return FMath::Lerp(25.f, 41.f, FMath::Pow(v, .85f)); }        // half the width of the cloth itself; it is gathered narrower at the collar, and that is what makes the folds
	// still air is never still: slow swells standing in the world, so running through them ripples the cloth
	FVector Gust(const FVector& X, float T)
	{
		const FVector Q = X*.021; return FVector(FMath::Sin(Q.Y*1.7 + Q.Z*1.1 + T*1.3) + .6*FMath::Sin(Q.X*2.9 - Q.Z*2.3 + T*2.1), FMath::Sin(Q.X*1.5 - Q.Z*1.3 + T*1.1 + 2.) + .6*FMath::Sin(Q.Y*3.1 + Q.Z*2.1 - T*1.9), .5*FMath::Sin(Q.X*2.1 + Q.Y*1.9 + T*1.7));
	}
}
AHeroCape::AHeroCape()
{
	PrimaryActorTick.bCanEverTick = true; PrimaryActorTick.TickGroup = TG_PostUpdateWork; Cloth = CreateDefaultSubobject<UHeroSheet>(TEXT("Cloth")); RootComponent = Cloth; Cloth->SetCollisionEnabled(ECollisionEnabled::NoCollision); Cloth->SetCastShadow(true); Cloth->SetMobility(EComponentMobility::Movable); Cloth->SetRenderCustomDepth(true); Cloth->SetCustomDepthStencilValue(2); Cloth->BoundsScale = 1.5f;
}
void AHeroCape::Side(bool bFoe) { if (!Mat) return; if (!bOwn) { bOwn = true; Mat->GetVectorParameterValue(FMaterialParameterInfo(TEXT("Tint")), Own); } Dye(bFoe ? FLinearColor(.07f, 2.6f, 7.f) : Own); }
void AHeroCape::Dye(const FLinearColor& C) { if (Mat) Mat->SetVectorParameterValue(TEXT("Tint"), C); }
void AHeroCape::Wear(USkeletalMeshComponent* Body) { Man = Body; AddTickPrerequisiteComponent(Body); Mat = UMaterialInstanceDynamic::Create(LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Characters/Hero/MI_HeroCloth.MI_HeroCloth")), this); }
void AHeroCape::Stream(const FVector& Dir) { bStream = true; Sent = Dir; Heat = 1.f; }
int32 AHeroCape::Find(const TCHAR* N) const { return FMath::Max(Man->GetSkeletalMeshAsset()->GetRefSkeleton().FindBoneIndex(N), 0); }
FTransform AHeroCape::Now(int32 B) const { return Man->GetBoneTransform(B); }
void AHeroCape::Setup()
{
	const FReferenceSkeleton& S = Man->GetSkeletalMeshAsset()->GetRefSkeleton(); Ref.SetNum(S.GetNum()); for (int i = 0; i < S.GetNum(); i++) { const int32 p = S.GetParentIndex(i); Ref[i] = p < 0 ? S.GetRefBonePose()[i] : S.GetRefBonePose()[i]*Ref[p]; }
	iChest = Find(TEXT("spine_05")); iHip = Find(TEXT("pelvis")); iClav[0] = Find(TEXT("clavicle_l")); iClav[1] = Find(TEXT("clavicle_r"));
	// the old cape's bones remember where the collar runs and how far the armour stands off his back
	FVector Top[6]; for (int c = 0; c < 6; c++) Top[c] = Ref[Find(*FString::Printf(TEXT("cape_%d_0"), c))].GetLocation(); if (Top[0].X > Top[5].X) for (int c = 0; c < 3; c++) Swap(Top[c], Top[5 - c]);
	for (int r = 0; r < 6; r++) { FVector m(0); for (int c = 2; c < 4; c++) m += Ref[Find(*FString::Printf(TEXT("cape_%d_%d"), c, r))].GetLocation()*.5; Back.Add(FVector2D(m.Z, -m.Y)); }
	PinRef.SetNum(NU); for (int i = 0; i < NU; i++) { const float u = float(i)/(NU - 1), f = u*5.f; const int k = FMath::Min(int(f), 4); FVector p = FMath::Lerp(Top[k], Top[k + 1], double(f - k)); const float e = FMath::Abs(u*2 - 1); p.X *= .86; p.Z += 2.0*Sm(.35f, .8f, e) + 3.; p.Y += 1.4 - 1.4*(.5 - .5*FMath::Cos((u*2 - 1)*PI*4.5f)); PinRef[i] = p; }
	auto Id = [](int i, int j) { return j*NU + i; }; TArray<FVector> R; R.SetNum(NU*NV); for (int j = 0; j < NV; j++) for (int i = 0; i < NU; i++) { const float v = float(j)/(NV - 1), u = float(i)/(NU - 1)*2 - 1; R[Id(i, j)] = FVector(u*Half(v), -(1.6f + 5.f*v)*FMath::Cos(u*PI*4.5f), -v*Long + 5.f*v*u*u); }
	auto Link = [&](int a, int b, float K) { Links.Add({ a, b, float((R[a] - R[b]).Size()), K }); };
	for (int j = 0; j < NV; j++) for (int i = 0; i < NU; i++) { if (j + 1 < NV) Link(Id(i, j), Id(i, j + 1), 1.f); if (i + 1 < NU && j) Link(Id(i, j), Id(i + 1, j), .85f); if (i + 1 < NU && j + 1 < NV) { Link(Id(i, j), Id(i + 1, j + 1), .22f); Link(Id(i + 1, j), Id(i, j + 1), .22f); } if (j + 2 < NV) Link(Id(i, j), Id(i, j + 2), .20f); if (j + 4 < NV) Link(Id(i, j), Id(i, j + 4), .05f); if (i + 2 < NU && j) Link(Id(i, j), Id(i + 2, j), .16f); if (i + 4 < NU && j) Link(Id(i, j), Id(i + 4, j), .09f); }
	Tether.SetNum(NU*NV); for (int j = 0; j < NV; j++) for (int i = 0; i < NU; i++) Tether[Id(i, j)] = Long*float(j)/(NV - 1)*1.015f;
	for (int j = 0; j < FV - 1; j++) for (int i = 0; i < FU - 1; i++) { const int a = j*FU + i; Tris.Append({ a, a + 1, a + FU, a + FU, a + 1, a + FU + 1 }); } bSet = true;
}
void AHeroCape::Pose()
{
	Comp = Man->GetComponentTransform(); ChestQ = Ref[iChest].Inverse()*Now(iChest); HipQ = Ref[iHip].Inverse()*Now(iHip); const FVector F = ChestQ.TransformVectorNoScale(FVector(0, -1, 0)); Behind = FVector(F.X, F.Y, 0).GetSafeNormal(1e-4, -Comp.GetUnitAxis(EAxis::Y)); Ground = Comp.GetLocation().Z;
	const FTransform Cl[2] = { Ref[iClav[0]].Inverse()*Now(iClav[0]), Ref[iClav[1]].Inverse()*Now(iClav[1]) }; Pin1.SetNum(NU); for (int i = 0; i < NU; i++) { const FVector& p = PinRef[i]; Pin1[i] = FMath::Lerp(ChestQ.TransformPosition(p), Cl[p.X > 0 ? 0 : 1].TransformPosition(p), .35*Sm(6.f, 22.f, FMath::Abs(float(p.X)))); }
	Bars.Reset(); auto At = [&](const TCHAR* N) { return Now(Find(N)).GetLocation(); }; for (int s = 0; s < 2; s++) { auto B = [&](const TCHAR* L, const TCHAR* R) { return At(s ? R : L); };
		const FVector Ua = B(TEXT("upperarm_l"), TEXT("upperarm_r")), La = B(TEXT("lowerarm_l"), TEXT("lowerarm_r")), Ha = B(TEXT("hand_l"), TEXT("hand_r")), Th = B(TEXT("thigh_l"), TEXT("thigh_r")), Ca = B(TEXT("calf_l"), TEXT("calf_r")), Fo = B(TEXT("foot_l"), TEXT("foot_r")), Bl = B(TEXT("ball_l"), TEXT("ball_r"));
		Bars.Add({ Ua, La, 9.5f }); Bars.Add({ La, Ha, 8.5f }); Bars.Add({ Th, Ca, 12.5f }); Bars.Add({ Ca, Fo, 10.f }); Bars.Add({ Fo, Bl, 8.f }); }
}
void AHeroCape::Reset()
{
	P.SetNum(NU*NV); V.SetNumZeroed(NU*NV); Pin0 = Pin1; const FVector Sd = (FVector::UpVector ^ Behind); for (int j = 0; j < NV; j++) for (int i = 0; i < NU; i++) { const float v = float(j)/(NV - 1), u = float(i)/(NU - 1)*2 - 1; P[j*NU + i] = Pin1[i] - FVector(0, 0, v*Long*.97f) + Behind*(v*9.f + 2.5f*FMath::Sin(u*11.f)*v) + Sd*0.; V[j*NU + i] = BodyV; } Clear(P); bReady = true;
}
// The sheet always lies behind him: whatever part of him is in the way pushes it straight back, never sideways, so it cannot wedge or tangle.
void AHeroCape::Clear(TArray<FVector>& X) const
{
	for (int32 k = NU; k < X.Num(); k++)
	{
		FVector& p = X[k]; float Up = 0.f; const FVector c = ChestQ.InverseTransformPosition(p), h = HipQ.InverseTransformPosition(p); const float w = Sm(98.f, 122.f, float(c.Z)); const FVector q = FMath::Lerp(h, c, double(w));
		if (q.Z > 72. && q.Z < 152.) { float B = float(Back[5].Y); for (int r = 0; r < 5; r++) if (q.Z <= Back[r].X && q.Z > Back[r + 1].X) { B = FMath::Lerp(float(Back[r].Y), float(Back[r + 1].Y), float((Back[r].X - q.Z)/(Back[r].X - Back[r + 1].X))); break; } if (q.Z > Back[0].X) B = Back[0].Y; const float x = FMath::Abs(float(q.X)), Need = (FMath::Min(B, 24.f) - 1.f)*(1.f - .75f*Sm(15.f, 27.f, x))*Sm(72.f, 82.f, float(q.Z)); if (x < 27.f) Up = FMath::Max(Up, Need + float(q.Y)); }
		for (const FBar& b : Bars) { const FVector a = b.A - Behind*(b.A|Behind), d = (b.B - Behind*(b.B|Behind)) - a, r = p - Behind*(p|Behind) - a; const double L2 = d.SizeSquared(); const double t = L2 > 1. ? FMath::Clamp((r|d)/L2, 0., 1.) : .5; const double e2 = (r - d*t).SizeSquared(), R2 = b.R*b.R; if (e2 >= R2) continue; Up = FMath::Max(Up, float(((b.A + (b.B - b.A)*t - p)|Behind) + FMath::Sqrt(R2 - e2))); }
		if (Up > 0.f) p += Behind*Up; if (p.Z < Ground + 2.) p.Z = Ground + 2.;
	}
}
void AHeroCape::Step(float H, float T01)
{
	const int32 N = P.Num(); TArray<FVector>& O = O_; O = P; const float Sp = BodyV.Size(); const FVector Fl(BodyV.X, BodyV.Y, 0); const FVector Tr = (Behind*140. - Fl).GetSafeNormal(1e-4, Behind), Across = FVector::UpVector ^ Tr;        // the way it trails, and across that
	const float Amp = 34.f + .07f*FMath::Min(Sp, 900.f);
	for (int j = 1; j < NV; j++) for (int i = 0; i < NU; i++)
	{
		const int32 k = j*NU + i; const FVector a = P[j*NU + FMath::Min(i + 1, NU - 1)] - P[j*NU + FMath::Max(i - 1, 0)], b = P[FMath::Min(j + 1, NV - 1)*NU + i] - P[(j - 1)*NU + i], n = (a ^ b).GetSafeNormal(); const FVector Air = Gust(P[k], Clock)*Amp, r = Air - V[k]; const float v = float(j)/(NV - 1);
		FVector F = n*((n|r)*.60) + r*.30; F.Z -= 820.; V[k] += F*H; V[k] += (BodyV - V[k])*(1. - FMath::Exp(-double(FMath::Lerp(5.f, 1.5f, Sm(0.f, .6f, v)))*H)); { const double sv = (V[k] - BodyV)|Across, sx = (P[k] - Pin1[i])|Across; V[k] -= Across*(sv*(1. - FMath::Exp(-7.*H)) + sx*26.*v*H); } const FVector Rl = V[k] - BodyV; const double S = Rl.Size(); { const FVector d = P[k] - Pin1[i]; const double Ov = d.Z + .72*d.Size2D(); if (Ov > 0.) V[k].Z -= FMath::Min(Ov*110., 4200.)*H; } if (S > 1500.) V[k] = BodyV + Rl*(1500./S); P[k] += V[k]*H;
	}
	for (int i = 0; i < NU; i++) P[i] = FMath::Lerp(Pin0[i], Pin1[i], double(T01)); const FVector Dn = ChestQ.TransformVectorNoScale(FVector(0, -.10, -1.))*(Long/(NV - 1));
	const FVector Flat(BodyV.X, BodyV.Y, 0); const double Seg = Long/(NV - 1); const FVector Fall = (FVector(0, 0, -1) - Flat.GetClampedToMaxSize(900.)/900. + Behind*.12).GetSafeNormal();
	for (int It = 0; It < 5; It++)
	{
		for (const FLink& L : Links) { FVector D = P[L.B] - P[L.A]; const double d = D.Size(); if (d < 1e-4) continue; const double wA = L.A < NU ? 0. : 1., wB = L.B < NU ? 0. : 1., w = wA + wB; if (w == 0.) continue; const double K = L.K*(L.K > .8f && d < L.L ? .35 : 1.); D *= (d - L.L)/d*K/w; P[L.A] += D*wA; P[L.B] -= D*wB; }
		// every thread hangs from the one above: it may stream out level behind him but never fold back up over itself, and it does not stretch
		for (int32 k = NU; k < N; k++) { FVector D = P[k] - P[k - NU]; const double lo = .22*Seg, g = D|Fall; if (g < lo) D += Fall*(lo - g); const double d = D.Size(), mx = Seg*1.035; if (d > mx) D *= mx/d; P[k] = P[k - NU] + D; }
		for (int32 k = NU; k < N; k++) { const FVector& q = P[k % NU]; const FVector D = P[k] - q; const double d = D.Size(); if (d > Tether[k]) P[k] = q + D*(Tether[k]/d); }
		// sewn flat under the collar for a hand's width, free from there on
		static const double Sew[4] = { 0., .75, .45, .18 }; for (int j = 1; j < 4; j++) for (int i = 0; i < NU; i++) { FVector& p = P[j*NU + i]; p += (P[i] + Dn*double(j) - p)*Sew[j]; }
		if (It == 2 || It == 4) Clear(P);
	}
	const double Ih = 1./H; for (int32 k = NU; k < N; k++) { V[k] = (P[k] - O[k])*Ih; if (P[k].Z < Ground + 2.5) { V[k].X *= .9; V[k].Y *= .9; } }
	// neighbours calm each other: takes out the buzz, leaves the wave
	TArray<FVector>& S = S_; S = V; for (int j = 1; j < NV; j++) for (int i = 0; i < NU; i++) { const int32 k = j*NU + i; const FVector m = (S[j*NU + FMath::Max(i - 1, 0)] + S[j*NU + FMath::Min(i + 1, NU - 1)] + S[(j - 1)*NU + i] + S[FMath::Min(j + 1, NV - 1)*NU + i])*.25; V[k] += (m - S[k])*FMath::Min(1., 38.*H); }
}
void AHeroCape::Tick(float Dt)
{ CSV_SCOPED_TIMING_STAT(Hero, Cape);
	Super::Tick(Dt); if (bJob) { Job.Wait(); bJob = false; } const double T0 = FPlatformTime::Seconds(); if (!Man || !Man->GetSkeletalMeshAsset() || Dt < 1e-5f) return; if (!bSet) Setup(); Clock = FMath::Fmod(Clock + Dt, 6000.f); Heat *= FMath::Exp(-5.f*Dt); Pose();
	const bool bSee = Man->IsVisible() && !Man->bOwnerNoSee; if (Cloth->IsVisible() != bSee) Cloth->SetVisibility(bSee); const FVector B = Comp.GetLocation(), Mv = B - Body0; Body0 = B; if (!bReady || (Mv.Size() > 250.f && !bStream)) { BodyV = FVector::ZeroVector; Reset(); } else BodyV = (Mv/double(Dt)).GetClampedToMaxSize(1400.f);
	if (!Man->IsVisible()) { for (int32 k = 0; k < P.Num(); k++) { P[k] += Mv; V[k] = BodyV*.3; } Pin0 = Pin1; return; }
	if (bStream) { bStream = false; BodyV = Sent*600.; const FVector Sd = (FVector::UpVector ^ Sent).GetSafeNormal(); for (int j = 0; j < NV; j++) for (int i = 0; i < NU; i++) { const float v = float(j)/(NV - 1), u = float(i)/(NU - 1)*2 - 1; P[j*NU + i] = Pin1[i] - Sent*(v*Long*.93f) + FVector(0, 0, -v*22.f + 9.f*FMath::Sin(v*7.f + u*1.5f)*v) + Sd*(u*v*10.f); V[j*NU + i] = BodyV*.75 + FVector(0, 0, 60.*FMath::Sin(v*9.f)); } Pin0 = Pin1; }
	// his own cape is always worked out in full; one that is far off or behind the camera takes longer strides
	float Sp = .0043f; const APawn* Me_ = Cast<APawn>(GetAttachParentActor() ? GetAttachParentActor() : Man->GetOwner()); if (!Me_ || !Me_->IsLocallyControlled() || !Me_->IsPlayerControlled()) { const APlayerController* PC = GetWorld()->GetFirstPlayerController(); const double Ds_ = PC && PC->PlayerCameraManager ? FVector::Dist(PC->PlayerCameraManager->GetCameraLocation(), B) : 0.; if (!Cloth->WasRecentlyRendered(.3f)) Sp = .0090f; else if (Ds_ > 2500.) Sp = .0066f; }
	const float D = FMath::Min(Dt, .066f); const int32 N = FMath::Clamp(FMath::CeilToInt(D/Sp), 1, 16); bJob = true; Net = Cloth->Fresh(); Job = UE::Tasks::Launch(TEXT("Cape"), [this, D, N, W = Net] { for (int s = 0; s < N; s++) Step(D/N, float(s + 1)/N); Pin0 = Pin1; Weave(*W); }, UE::Tasks::ETaskPriority::High);
	static const bool bLog = FString(FCommandLine::Get()).Contains(TEXT("HeroDemo=")) && !FParse::Param(FCommandLine::Get(), TEXT("Quiet")); if (bLog && int(Clock*12.f) != int((Clock - Dt)*12.f)) UE_LOG(LogTemp, Display, TEXT("HERO cape ms %.2f t %.2f speed %.0f %s"), (FPlatformTime::Seconds() - T0)*1000., Clock, BodyV.Size(), *(Job.Wait(), Report()));
}
void AHeroCape::BeginPlay() { Super::BeginPlay(); Done = FWorldDelegates::OnWorldPostActorTick.AddWeakLambda(this, [this](UWorld* W, ELevelTick, float) { if (W == GetWorld()) Lay(); }); }
void AHeroCape::EndPlay(const EEndPlayReason::Type R) { if (bJob) { Job.Wait(); bJob = false; } FWorldDelegates::OnWorldPostActorTick.Remove(Done); Super::EndPlay(R); }
void AHeroCape::Lay()
{
	if (!bJob || !Net) return; CSV_SCOPED_TIMING_STAT(Hero, CapeLay); Cloth->SetWorldTransform(Comp); if (!bMade) { Cloth->SetMaterial(0, Mat); bMade = true; }
	// the sums may still be running: the drawing side waits for them, and until then it is enough to know that no thread reaches further from the collar than the cloth is long
	FBox Bx(ForceInit); for (int i = 0; i < NU; i += NU - 1) Bx += Comp.InverseTransformPosition(Pin1[i]); Cloth->Give(Net, FBox::BuildAABB(Bx.GetCenter(), FVector((Bx.GetExtent().Size() + Long*1.05)/Cloth->BoundsScale)), Job); Net.Reset();
}
void AHeroCape::Weave(FSheetData& D)
{
	// drawn on a finer net than it is worked out on, through smooth curves
	TArray<FVector>& S = Ds; TArray<FVector>& X = Xs; S.SetNum(P.Num()); X.SetNum(FU*FV); Nm.SetNum(FU*FV); D.Size(FU*FV); if (D.I.Num() != Tris.Num()) { D.I.SetNumUninitialized(Tris.Num()); for (int32 k = 0; k < Tris.Num(); k++) D.I[k] = uint32(Tris[k]); }
	for (int j = 0; j < NV; j++) for (int i = 0; i < NU; i++) { const int32 k = j*NU + i; FVector q = P[k]; if (j) { const int a = FMath::Max(i - 1, 0), b = FMath::Min(i + 1, NU - 1); q = (i && i < NU - 1) ? P[k]*.5 + (P[j*NU + a] + P[j*NU + b])*.25 : q; if (j + 1 < NV) q = q*.7 + (P[k - NU] + P[k + NU])*.15; } S[k] = q; }
	auto Cr = [](const FVector& a, const FVector& b, const FVector& c, const FVector& d) { return (b + c)*.5625 - (a + d)*.0625; }; auto G = [&](int i, int j) -> const FVector& { return S[FMath::Clamp(j, 0, NV - 1)*NU + FMath::Clamp(i, 0, NU - 1)]; };
	for (int j = 0; j < FV; j++) for (int i = 0; i < FU; i++) { const int a = i/2, b = j/2; auto Row = [&](int r) { return i % 2 ? Cr(G(a - 1, r), G(a, r), G(a + 1, r), G(a + 2, r)) : G(a, r); }; X[j*FU + i] = Comp.InverseTransformPosition(j % 2 ? Cr(Row(b - 1), Row(b), Row(b + 1), Row(b + 2)) : Row(b)); }
	const float Pace = FMath::Clamp(float(BodyV.Size())/600.f, 0.f, 1.f); FVector Out = Comp.InverseTransformVectorNoScale(Behind); for (int j = 0; j < FV; j++) for (int i = 0; i < FU; i++) { const int32 k = j*FU + i; const FVector a = X[j*FU + FMath::Min(i + 1, FU - 1)] - X[j*FU + FMath::Max(i - 1, 0)], b = X[FMath::Min(j + 1, FV - 1)*FU + i] - X[FMath::Max(j - 1, 0)*FU + i]; Nm[k] = (b ^ a).GetSafeNormal(); }
	{ double s = 0; for (int32 k = FU*4; k < FU*12; k++) s += Nm[k]|Out; if (s < 0) for (FVector& n : Nm) n = -n; }
	for (int j = 0; j < FV; j++) for (int i = 0; i < FU; i++) { const int32 k = j*FU + i; const int w = 3; const FVector m = (X[j*FU + FMath::Max(i - w, 0)] + X[j*FU + FMath::Min(i + w, FU - 1)])*.5 - X[k]; const float Dp = (i < w || i >= FU - w) ? 0.f : float(m|Nm[k]); { const FVector tu = (X[j*FU + FMath::Min(i + 1, FU - 1)] - X[j*FU + FMath::Max(i - 1, 0)]).GetSafeNormal(); D.Put(k, X[k], Nm[k], FVector2f(FVector2D(.0050 + .4760*(1. - double(i)/(FU - 1)), .0060 + .6690*double(j)/(FV - 1))), FVector2f(0, 0), FLinearColor(FMath::Clamp(.80f - Dp*.30f, .0f, 1.f), 0.f, .5f, 0.f).ToFColor(false)); D.T[k*2] = FPackedNormal(-tu); } }        // how deep in a fold
}
FString AHeroCape::Report() const
{
	float St = 0.f; for (const FLink& L : Links) if (L.K > .9f && L.A >= NU*2) St = FMath::Max(St, float((P[L.A] - P[L.B]).Size())/L.L); TArray<FVector> Y = P; Clear(Y); float Dp = 0.f; for (int32 k = 0; k < P.Num(); k++) Dp = FMath::Max(Dp, float((Y[k] - P[k]).Size())); FVector h(0); for (int i = 0; i < NU; i++) h += P[(NV - 1)*NU + i]/double(NU); return FString::Printf(TEXT("stretch %.3f sunk %.2f hem %.1f %.1f %.1f"), St, Dp, (h - Body0)|Behind, (h - Body0)|(FVector::UpVector ^ Behind), h.Z - Ground);
}
