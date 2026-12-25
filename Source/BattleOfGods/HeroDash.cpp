#include "HeroDash.h"
#include "Components/PointLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "ProceduralMeshComponent.h"

namespace { float Sm(float A, float B, float X) { const float T = FMath::Clamp((X - A)/(B - A), 0.f, 1.f); return T*T*(3.f - 2.f*T); } constexpr float Life = .50f, Step = 12.f; }

AHeroDash::AHeroDash()
{
	PrimaryActorTick.bCanEverTick = false; RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	Trail = CreateDefaultSubobject<UProceduralMeshComponent>(TEXT("Trail")); Trail->SetupAttachment(RootComponent); Trail->SetCastShadow(false); Trail->SetCollisionEnabled(ECollisionEnabled::NoCollision); Trail->bUseAsyncCooking = true; Trail->SetTranslucentSortPriority(3);
	for (int i = 0; i < 2; i++) { Ring[i] = CreateDefaultSubobject<UStaticMeshComponent>(*FString::Printf(TEXT("Ring%d"), i)); Ring[i]->SetupAttachment(RootComponent); Ring[i]->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Plane.Plane"))); Ring[i]->SetCastShadow(false); Ring[i]->SetCollisionEnabled(ECollisionEnabled::NoCollision); Ring[i]->SetVisibility(false); }
	Lamp = CreateDefaultSubobject<UPointLightComponent>(TEXT("Lamp")); Lamp->SetupAttachment(RootComponent); Lamp->SetCastShadows(false); Lamp->SetLightColor(FLinearColor(1.f, .60f, .20f)); Lamp->SetAttenuationRadius(620.f); Lamp->SetIntensityUnits(ELightUnits::Candelas); Lamp->SetIntensity(0.f);
}
void AHeroDash::BeginPlay()
{
	Super::BeginPlay(); TrailMat = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Colosseum/Materials/M_DashTrail.M_DashTrail")); UMaterialInterface* Rm = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Colosseum/Materials/M_DashSun.M_DashSun")); for (int i = 0; i < 2; i++) RingM[i] = Ring[i]->CreateDynamicMaterialInstance(0, Rm);
}
void AHeroDash::FQuad::Clear() { V.Reset(); N.Reset(); I.Reset(); A.Reset(); C.Reset(); }
// a band that always turns its flat side to the eye
void AHeroDash::FQuad::Strip(const TArray<FVector>& P, const TArray<float>& W, const TArray<FLinearColor>& Col, const TArray<float>& U, const FVector& Eye, const TArray<FVector>* Lie)
{
	const int32 n = P.Num(); if (n < 2) return; const int32 B = V.Num(); FVector Ls = FVector::ZeroVector;
	for (int32 i = 0; i < n; i++) { const FVector T = (P[FMath::Min(i + 1, n - 1)] - P[FMath::Max(i - 1, 0)]).GetSafeNormal(), E = (Eye - P[i]).GetSafeNormal(); FVector S = (T ^ E).GetSafeNormal(1e-4, Ls); if (Lie) { const FVector q = (*Lie)[i]; S = (S*(.55f*float(S|q)) + q).GetSafeNormal(); } else if ((S|Ls) < 0) S = -S; Ls = S; for (int k = 0; k < 2; k++) { V.Add(P[i] + S*(k ? W[i] : -W[i])); N.Add(E); A.Add(FVector2D(double(U[i]), double(k))); C.Add(Col[i]); } }
	for (int32 i = 0; i < n - 1; i++) { const int32 a = B + i*2; I.Append({ a, a + 1, a + 2, a + 2, a + 1, a + 3 }); }
}
void AHeroDash::Add(const FVector& P)
{
	// evenly spaced whatever the frame rate, each point stamped with the moment he passed it
	if (!Path.Num()) { Path.Add(FPoint{ P, Fwd, Clock, 0.f }); return; } const FPoint L = Path.Last(); const float D = float(FVector::Dist(L.P, P)); const int32 n = FMath::FloorToInt(D/Step); if (n < 1) return; const float T0 = L.T; const FVector Dn = (P - L.P)/D;
	for (int i = 1; i <= n; i++) { const float t = i*Step/D; Path.Add({ FMath::Lerp(L.P, P, t), Dn, FMath::Lerp(T0, Clock, t), L.S + i*Step }); } Len = Path.Last().S;
}
void AHeroDash::Burst(const FVector& At, const FVector& Way, int32 N, float Speed, float Wide)
{
	for (int i = 0; i < N; i++) { const FVector J(R.FRandRange(-1.f, 1.f), R.FRandRange(-1.f, 1.f), R.FRandRange(-.5f, 1.f)); Sparks.Add(FSpark{ At + J*FVector(20, 20, 55), Way*double(Speed)*R.FRandRange(.3f, 1.f) + J*Wide, 0.f, float(R.FRandRange(.28f, .75f)), float(R.FRandRange(1.1f, 3.f)), float(R.FRand()) }); }
}
void AHeroDash::Launch(const FVector& Mid, const FVector& Dir, float Ground)
{
	Path.Reset(); Fwd = Dir; Head = Mid; bGo = true; Spin = R.FRand()*6.28f; Seed = R.FRand()*40.f; Add(Mid); Burst(Mid, -Dir, 16, 260.f, 190.f);
	Ring[0]->SetWorldLocationAndRotation(FVector(Mid.X, Mid.Y, Ground + 2.5f), FRotator(0, Dir.Rotation().Yaw, 0)); RingT[0] = 0.f;
}
// the engine prepares each material the first time it is shown; do that under the floor while the screen is still black, or the first dash would have no trail
void AHeroDash::Warm(const FVector& At)
{
	Launch(At, FVector::ForwardVector, At.Z); for (int i = 1; i < 9; i++) { Clock += .01f; Follow(At + FVector(i*40.f, 0, 0)); } Arrive(At + FVector(360.f, 0, 0), At.Z);
}
void AHeroDash::Follow(const FVector& Mid) { if (!bGo) return; Head = Mid; Add(Mid); if (R.FRand() < .8f) Burst(Mid, -Fwd, 1, 320.f, 90.f); }
void AHeroDash::Arrive(const FVector& Mid, float Ground)
{
	if (!bGo) return; Head = Mid; Add(Mid); bGo = false; EndT = Clock; Burst(Mid, Fwd, 22, 420.f, 210.f); Ring[1]->SetWorldLocationAndRotation(FVector(Mid.X, Mid.Y, Ground + 2.7f), FRotator(0, Fwd.Rotation().Yaw + 11.f, 0)); RingT[1] = 0.f;
}
void AHeroDash::Draw(float Dt, const FVector& Eye)
{
	Clock += Dt; Heat += ((bGo ? 1.f : 0.f) - Heat)*(1.f - FMath::Exp(-(bGo ? 40.f : 9.f)*Dt)); Lamp->SetIntensity(Heat > .01f ? 9.f*Heat : 0.f); Lamp->SetWorldLocation(Head + FVector(0, 0, 45)); if (!Busy()) { if (bShown) { Trail->ClearAllMeshSections(); bShown = false; } return; }
	for (int i = 0; i < 2; i++) { RingT[i] += Dt; const float t = RingT[i]/(i ? .55f : .48f); Ring[i]->SetVisibility(t < 1.f); if (t < 1.f && RingM[i]) { const float S = (i ? 2.7f : 3.3f)*(1.f - FMath::Pow(1.f - t, 3.2f))*.72f + .9f; Ring[i]->SetWorldScale3D(FVector(S, S, 1)); RingM[i]->SetScalarParameterValue(TEXT("T"), t); } else RingT[i] = 9.f; }
	int32 Cut = 0; while (Cut < Path.Num() && Clock - Path[Cut].T > Life) Cut++; if (Cut) Path.RemoveAt(0, Cut); if (Path.Num() < 2 && !bGo) Path.Reset(); Q.Clear();
	const int32 n = Path.Num(); const FVector Up = FVector::UpVector, Sd = (Up ^ Fwd).GetSafeNormal(1e-4, FVector::RightVector);
	if (n >= 3)
	{
		TArray<FVector> P; TArray<float> W, U; TArray<FLinearColor> Cl; TArray<FVector> Side; P.SetNum(n); W.SetNum(n); U.SetNum(n); Cl.SetNum(n);
		// sheets of torn golden silk, lying along the way he went and slowly turning round it: gathered to a point in front, opening and lifting behind
		struct FSheet { float Rad, Wide, Turn, Tail, Hz, Kind; }; static const FSheet Sh[] = { { 8, 46, .0042f, .32f, 2, 0.f }, { 18, 38, .0066f, .40f, -14, 0.f }, { 21, 32, .0058f, .44f, 24, .5f }, { 14, 24, -.0050f, .30f, 6, .5f }, { 30, 20, .0085f, .48f, 0, .5f }, { 30, 3.0f, .0100f, .50f, 6, 1.f }, { 41, 2.2f, .0088f, .50f, -6, 1.f }, { 36, 1.6f, -.0095f, .44f, 14, 1.f }, { 52, 1.5f, .0075f, .50f, 4, 1.f } };
		for (int r = 0; r < UE_ARRAY_COUNT(Sh); r++)
		{
			const FSheet& h = Sh[r]; Side.SetNum(n); for (int i = 0; i < n; i++)
			{
				const FPoint& p = Path[i]; const float a = FMath::Max(Clock - p.T, 0.f), u = FMath::Clamp(a/h.Tail, 0.f, 1.f), Dh = float(FVector::Dist(Head, p.P)), Gather = Sm(-30.f, 170.f, Dh), Start = Sm(-10.f, 150.f, p.S), An = Spin + r*2.399f + p.S*h.Turn*1.35f + a*(h.Turn > 0 ? 3.2f : -2.6f);
				const FVector Rn = Sd*FMath::Cos(An) + Up*FMath::Sin(An)*1.25f, Tn = Up*FMath::Cos(An) - Sd*FMath::Sin(An); const float Rd = h.Rad*(.15f + .85f*Gather)*(.4f + .6f*Start)*(1.f + 1.1f*u);
				P[i] = p.P + Rn*Rd + Up*(h.Hz*Gather + a*a*(60.f + 14.f*r)) + (Sd*FMath::Sin(p.S*.013f + r*1.7f + Seed) + Up*FMath::Sin(p.S*.017f + r*2.9f))*9.f*u; Side[i] = Tn; W[i] = h.Wide*FMath::Pow(Sm(-4.f, h.Kind > .9f ? 90.f : 120.f, Dh), .8f)*Sm(0.f, h.Kind > .9f ? 160.f : 70.f, p.S + 6.f)*(1.f - .45f*u)*(1.f + .25f*FMath::Sin(p.S*.011f + r*2.1f + Seed)); if (h.Kind > .9f) W[i] *= 1.f - u; U[i] = p.S*.01f + r*3.7f + Seed; Cl[i] = FLinearColor(u, h.Kind, FMath::Frac(r*.317f + Seed), 1.f);
			}
			Q.Strip(P, W, Cl, U, Eye, h.Kind > .9f ? nullptr : &Side);
		}
		// the last ribbons wind once round him as he comes back
		if (!bGo && Clock - EndT < .42f) for (int r = 0; r < 3; r++)
		{
			const float e = (Clock - EndT)/.42f; const int32 m = 26; TArray<FVector> Pa; TArray<float> Wa, Ua; TArray<FLinearColor> Ca; for (int i = 0; i < m; i++) { const float s = float(i)/(m - 1), An = Spin + r*2.09f + (e*1.35f + s*.62f)*2.f*PI*.8f, Rd = FMath::Lerp(30.f, 62.f, FMath::Sqrt(e)); Pa.Add(Head + (Sd*FMath::Cos(An) + Fwd*FMath::Sin(An))*Rd + Up*(-70.f + r*34.f + (e*.9f + s*.5f)*88.f)); Wa.Add((2.6f - r*.5f)*FMath::Sin(s*PI)*(1.f - e*e)); Ua.Add(s*2.f + r + Seed); Ca.Add(FLinearColor(e, 1.f, r*.3f, 1.f)); }
			Q.Strip(Pa, Wa, Ca, Ua, Eye);
		}
	}
	for (int32 i = Sparks.Num() - 1; i >= 0; i--)
	{
		FSpark& s = Sparks[i]; s.Age += Dt; if (s.Age > s.Life) { Sparks.RemoveAtSwap(i); continue; } s.V *= FMath::Exp(-3.4f*Dt); s.V.Z -= 210.f*Dt; s.P += s.V*Dt; const float u = s.Age/s.Life, Sz = s.Size*(1.f - u*u); const FVector T = s.V.GetSafeNormal(1e-3, Up)*(Sz*(1.4f + float(s.V.Size())*.006f));
		Q.Strip({ s.P - T, s.P, s.P + T }, { 0.f, Sz*.62f, 0.f }, { FLinearColor(u, .25f, s.Seed, 1), FLinearColor(u, .25f, s.Seed, 1), FLinearColor(u, .25f, s.Seed, 1) }, { 0.f, .5f, 1.f }, Eye);
	}
	if (Q.I.Num()) { Trail->CreateMeshSection_LinearColor(0, Q.V, Q.I, Q.N, Q.A, Q.C, TArray<FProcMeshTangent>(), false); Trail->SetMaterial(0, TrailMat); bShown = true; } else if (bShown) { Trail->ClearAllMeshSections(); bShown = false; }
}
