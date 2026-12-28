// Heals, shields, recon and control, the four blows of the basic attack, and what every spell does to every other one.
// Nothing here is a circle of light on the floor: thread, poured light, slabs, bronze, footprints, a cage of ribs, and an arena that holds its breath.
#include "HeroCast.h"
#include "HeroMap.h"
#include "HeroRules.h"
#include "HeroCharacter.h"
#include "HeroHUD.h"
#include "Components/AudioComponent.h"
#include "Components/BoxComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"
#include "Materials/MaterialInstanceDynamic.h"

namespace
{
	const FVector Up = FVector::UpVector; constexpr float Wall = 12150.f, SlabW = 72.f, SlabT = 30.f, SlabH = 318.f;
	float Sm(float A, float B, float X) { const float T = FMath::Clamp((X - A)/(B - A), 0.f, 1.f); return T*T*(3.f - 2.f*T); }
	float Out(float t, float k = 3.f) { return 1.f - FMath::Pow(1.f - FMath::Clamp(t, 0.f, 1.f), k); }
	FVector Flat(const FVector& V) { return FVector(V.X, V.Y, 0).GetSafeNormal(1e-4, FVector::ForwardVector); }
	FVector Core(const AHeroCharacter* H, const FVector& P) { const float h = H->GetCapsuleComponent()->GetScaledCapsuleHalfHeight() - 30.f; const FVector C = H->GetActorLocation(); return FVector(C.X, C.Y, FMath::Clamp(P.Z, C.Z - h, C.Z + h)); }
	float Gap(const AHeroCharacter* H, const FVector& P) { return float(FVector::Dist(Core(H, P), P)) - 30.f; }
	AHeroHUD* Screen(const AHeroCharacter* H) { const APlayerController* PC = H ? Cast<APlayerController>(H->GetController()) : nullptr; return PC ? Cast<AHeroHUD>(PC->GetHUD()) : nullptr; }
	uint8 PalOf(int32 C) { return C >= 0 && C < CastN ? AHeroMagic::Spell(C).Pal : uint8(PalGold); }
	FVector Ring(float a) { return FVector(FMath::Cos(a), FMath::Sin(a), 0); }
	/** where each piece of the broken shield belongs, from its middle: to the side, outward, up */
	const FVector BitAt[8] = { { -15.8, -2.6, 34.5 }, { 16.0, -2.6, 32.6 }, { -19.4, -2.6, 3.9 }, { 3.9, 1.9, 12.1 }, { 18.1, -3.4, .2 }, { -11.2, -2.2, -21.6 }, { 14.6, -3.2, -28.5 }, { -1.5, -1.1, -44.5 } };
}
#include "HeroNear.h"

// ---------------------------------------------------------------- small tools
uint8 AHeroMagic::Force(int32 C)
{
	static const uint8 L[CastN] = { KFire, KAir, KStone, KStone, KFrost, KRope, KStorm, KStone, KLight, KLight, KLight, KFire, KAsh, KNone, KOrder, KSight, KLight, KRope, KLight, KLight, KBlood, KStone, KOrder, KOrder, KSight, KSight, KCry, KSight, KOrder, KUp, KStill, KLight, KFire, KStone, KStorm, KLight, KStone, KWater, KFire, KStone, KFire, KStone, KFire, KFrost, KStorm, KStone }; return C >= 0 && C < CastN ? L[C] : KNone;
}
bool AHeroMagic::InZone(int32 Cast, const FVector& P, int32 NotTeam, float Grow) const { for (const FZone& Z : Zones) if (Z.Cast == Cast && !Z.bPop && Z.Team != NotTeam && FVector::Dist2D(Z.P, P) < Z.R + Grow) return true; return false; }
/** how many blows are on their way to him within this time, and whether one of them is a real spell */
int32 AHeroMagic::Coming(const AHeroCharacter* H, float Secs, bool* bBig) const
{
	int32 n = 0; const FVector P = H->GetActorLocation(); for (const FShot& S : Shots) if (S.Team != H->Team && !S.bDead && !S.bHang && S.Wait < .3f) { const FVector D = P - S.P; const float Sp = float(S.V.Size()), t = float(D|S.V)/FMath::Max(Sp*Sp, 1.f); if (t < 0 || t > Secs) continue; if (FVector::Dist(S.P + S.V*t, P) < (S.Prey == H ? 900.f : 170.f)) { n++; if (bBig && S.Cast != CBolt) *bBig = true; } } return n;
}
AHeroCharacter* AHeroMagic::Mate(const AHeroCharacter* H, float Range) const
{
	const FVector E = H->AimEye, D = H->GetControlRotation().Vector(), P = H->GetActorLocation(); AHeroCharacter* B = nullptr; float Bs = -1e9f; for (AHeroCharacter* O : All) if (O && O != H && O->Team == H->Team && !O->bDown) { const FVector v = O->GetActorLocation() - E; if (FVector::Dist(O->GetActorLocation(), P) > Range) continue; const float dt = float(v.GetSafeNormal()|D); if (dt < .25f) continue; const float s = dt*2.2f + (100.f - O->Health)*.012f + (dt > .985f ? 2.f : 0.f); if (s > Bs) { Bs = s; B = O; } } return B;
}
void AHeroMagic::Heal(AHeroCharacter* By, AHeroCharacter* Who, float Amt)
{
	if (!Who || Who->bDown || Amt <= 0.f) return; if (By) Amt *= By->Ru().Mend(By->Act >= 0 ? By->Act : CSteal); const float Room = 100.f - Who->Health; if (!Who->Net()) Who->GetWell(Amt); else if (By && By->Owns()) { if (By->HasAuthority()) Who->GetWell(Amt); else By->ServerMend(Who, Amt); }
	if (Room > .5f) { if (AHeroHUD* U = Screen(By)) U->Healed(Who, FMath::Min(Amt, Room)); if (Who != By) if (AHeroHUD* U = Screen(Who)) U->Healed(Who, FMath::Min(Amt, Room)); }
}
void AHeroMagic::Cure(AHeroCharacter* H, int32 Cast)
{
	const FVector P = H->GetActorLocation(); const float k = 1.f/FMath::Max(H->Ru().Mend(Cast), .01f); if (H->Owns()) H->Catch();
	auto Shine_ = [&](AHeroCharacter* O, uint8 Pal, float Big) { const FVector Q = O->GetActorLocation(); for (int32 i = 0; i < 3; i++) { FFxSwirl& s = Fx->Swirl(i == 1 ? uint8(PalLight) : Pal, Q, (120.f + 40.f*i)*Big, 26.f, -90.f + 20.f*i, 95.f, .42f + .08f*i, 5, 1.5f, 10.f); s.On = O; } Fx->Sparks(Q - Up*50., Up, int32(26*Big), 620, 200, PalLight, 1.3f, .7f); Fx->Lamp(Q, Pal, 70, .35f, 1100); O->Skin(PalLight, .85f, .20f); O->Ln.Beat = 1.f; };
	if (Cast == CRenew) { Heal(H, H, 15.f*k); Shine_(H, PalGold, 1.3f); Fx->Say(TEXT("RenewEnd"), P, 1.f, 1.f, H->GetRootComponent()); if (H->Here()) H->Flash(FLinearColor(1.f, .86f, .5f), .16f); return; }
	if (Cast == CLight) { Fx->Bloom(PalLight, P, 420, .5f, 18, 14, .3f, .9f); Fx->Mark(GWave, PalLight, Floor(P), 1500, .7f); React(KLight, H, P, 1500.f); for (AHeroCharacter* O : TArray<AHeroCharacter*>(All)) if (O && O->Team == H->Team && !O->bDown && !O->bAway && FVector::Dist(O->GetActorLocation(), P) < 2500.) { Heal(H, O, 9.f*k); Shine_(O, PalLight, 1.f); } Fx->Say(TEXT("MendEnd"), P, 1.f, .9f, H->GetRootComponent()); return; }
	// the friend who needs it most, wherever he is. Nobody there: half of it for himself
	AHeroCharacter* B = nullptr; for (AHeroCharacter* O : All) if (O && O != H && O->Team == H->Team && !O->bDown && !O->bAway && O->Health < 98.f && FVector::Dist(O->GetActorLocation(), P) < 6000. && (!B || O->Health < B->Health)) B = O;
	if (B) { const FVector T = B->GetActorLocation(), D = (T - P).GetSafeNormal(); for (int32 i = 0; i < 6; i++) Fx->Bloom(PalGold, FMath::Lerp(P, T, (i + 1)/7.), 70, .3f + .04f*i, 6, 7, .1f, .9f, D, .7f); Heal(H, B, 18.f*k); Shine_(B, PalGold, 1.2f); Fx->Say(TEXT("MendEnd"), T, 1.f); } else Heal(H, H, 9.f*k); Shine_(H, PalGold, .8f); Fx->Say(TEXT("MendPulse"), P, 1.f, 1.1f, H->GetRootComponent());
}
FTransform AHeroMagic::ShieldAt(const AHeroCharacter* H, bool) const
{
	static FTransform Rel; static bool bHave = false; const USkeletalMeshComponent* M = H->GetMesh(); if (!bHave && M && M->GetSkeletalMeshAsset()) { const FReferenceSkeleton& S = M->GetSkeletalMeshAsset()->GetRefSkeleton(); FTransform T = FTransform::Identity; for (int32 b = S.FindBoneIndex(TEXT("shield")); b >= 0; b = S.GetParentIndex(b)) T = T*S.GetRefBonePose()[b]; const FMatrix Sit(FVector(-.46829, -.64606, .60275), FVector(.68055, .17134, .71238), FVector(-.56352, .74381, .35944), FVector(53.618, 13.566, 120.207)); Rel = FTransform(Sit).GetRelativeTransform(T); bHave = true; }
	FTransform B = M->GetSocketTransform(TEXT("shield")); B.SetScale3D(M->GetComponentScale()); return Rel*B;
}
/** does the way from A to B run into a raised slab, and where */
bool AHeroMagic::Walled(const FVector& A, const FVector& B, float* T, int32* Which) const
{
	float Best = 2.f; for (int32 i = 0; i < Zones.Num(); i++)
	{
		const FZone& Z = Zones[i]; if (Z.Cast != CWall || Z.bPop || Z.Age < .05f || Z.Life - Z.Age < .3f) continue; const FVector a = Z.Q.UnrotateVector(A - Z.P), d = Z.Q.UnrotateVector(B - A), Lo(-SlabW, -SlabT, -50), Hi(SlabW, SlabT, SlabH*Sm(0.f, .14f, Z.Age)); float t0 = 0.f, t1 = 1.f; bool bMiss = false;
		for (int k = 0; k < 3 && !bMiss; k++) { if (FMath::Abs(d[k]) < 1e-4) { bMiss = a[k] < Lo[k] || a[k] > Hi[k]; continue; } float u = float((Lo[k] - a[k])/d[k]), v = float((Hi[k] - a[k])/d[k]); if (u > v) Swap(u, v); t0 = FMath::Max(t0, u); t1 = FMath::Min(t1, v); bMiss = t0 > t1; } if (!bMiss && t0 < Best) { Best = t0; if (Which) *Which = i; }
	}
	{ float t = 0.f; int32 w = -1; if (FBarrow::Ray(A, B, &t, nullptr, &w) && t < Best) { Best = t; if (Which) *Which = w < 0 ? -1 : -10 - w; } }
	if (Best > 1.f) return false; if (T) *T = Best; return true;
}
/** a blow landed on something that stands: a raised slab, a wall of roots, a gate, or plain stone */
void AHeroMagic::Struck(int32 Wi, float Dmg, const FVector& At, const FVector& Way, int32 Cast, AHeroCharacter* By, float Fly)
{
	if (Wi >= 0) { if (Fly > 0.f) Crumble(Zones[Wi], Way, By, Fly); else Chip(Zones[Wi], Dmg, At, Way, Cast, By); return; }
	if (Wi <= -10) { if (AHeroState* St = AHeroState::Get(this)) St->Harm(-10 - Wi, Dmg*(Force(Cast) == KFire && Wi > -12 ? 2.5f : 1.f), At, Way); return; }
	Fx->Sparks(At, -Way, 8, 500, 260, PalFire, 1.f, .35f); Fx->Dust(At, 14, Dmg > 1.f ? 6 : 3, 260, 90, PalSand, 1.f, 40); if (Dmg > 1.f) for (int k = 0; k < 3; k++) { const int32 s = Fx->Solid(k%3, PalStone, At - Way*14., FVector(R.FRandRange(.06f, .16f)), 1.3f, 0); FFxSolid& B = Fx->At(s); B.V = -Way*R.FRandRange(120.f, 380.f) + R.VRand()*200. + Up*180.; B.W = R.VRand()*12.f; B.bDust = false; }
}

// ---------------------------------------------------------------- the four blows
void AHeroMagic::Bolt(AHeroCharacter* H, int32 Beat)
{
	const FVector P = H->Spot(1); const bool bF = H->bPuppet; const uint8 Pal = Side(H->Team) ? PalFoe : PalGold; const float Pt = Pal == PalFoe ? .90f : 1.f;
	if (Beat == 3) { const FAimAt B = Aim(H, 5200.f, 80.f); FVector E = B.Who ? B.Who->GetActorLocation() : B.P; { const FVector S0 = H->GetActorLocation() + Up*30.; float Wt = 0; int32 Wi = -1; if (Walled(S0, E, &Wt, &Wi)) { E = FMath::Lerp(S0, E, double(Wt)); Struck(Wi, 3.f, E, (E - S0).GetSafeNormal(), CBolt, H); } } Finish(H, E); return; }
	FAimAt A = Aim(H, 9000.f, bF ? 0.f : 10.f); AHeroCharacter* Bw = H->Ru().Air() ? H->BoltWho.Get() : nullptr; if (Bw && !Bw->bDown) { A.Who = Bw; A.P = Bw->GetActorLocation() + Up*12. + Bw->GetVelocity()*FMath::Min(.5, FVector::Dist(Bw->GetActorLocation(), P)/5200.); } else Bw = nullptr; const FVector D = (A.P - P).GetSafeNormal(), X = (Up ^ D).GetSafeNormal(1e-4, FVector::RightVector); FShot& S = Shoot(CBolt, H, P, D*(bF ? 3600.f : 5200.f), 16.f + 5.f*Beat, Beat == 2 ? 5.f : 4.5f, bF ? 2.4f : 1.6f); S.Beat = Beat; S.X = X; S.Prey = Bw;
	if (Beat == 0) { S.Trail = Fx->Trail(Pal, .74f, .24f, 9, P, D); Fx->Bloom(Pal, P, 118.f, .22f, 9, 9.5f, .1f, 1.1f, D, .70f); Fx->Swirl(Pal, P + D*8., 7, 26, 0, 62, .17f, 4, .8f, 5.f, D); Fx->Sparks(P, D, 9, 1500, 150, Pal, .75f, .26f); Fx->Lamp(P + D*30., Pal, 26, .13f, 650); Fx->Say(TEXT("J1"), P, bF ? .7f : .9f, Pt); H->KickCam(-6.f); }
	else if (Beat == 1) { S.Trail = Fx->Trail(Pal, 1.05f, .30f, 9, P, D); TArray<FVector> L; TArray<float> W; for (int i = 0; i <= 22; i++) { const float a = -1.5f + 3.f*i/22.f; L.Add(P + D*(20.f + 95.f*FMath::Cos(a)) + X*FMath::Sin(a)*150. + Up*FMath::Sin(a)*-38.); W.Add(15.f*FMath::Sin(PI*i/22.f)); } for (int k = 0; k < 5; k++) After(k*.022f, [this, L, W, Pal, k, D] { TArray<FVector> Q = L; TArray<float> V = W; for (int i = 0; i < Q.Num(); i++) { Q[i] += D*k*34.; V[i] *= 1.f - k*.19f; } Fx->Line(Q, V, Pal, k%2 ? .5f : 0.f, .12f + k*.16f); Fx->Line(Q, V, Pal, 1.f, .1f + k*.14f); }); Fx->Sparks(P, X + D, 16, 1200, 320, Pal, .95f, .32f); Fx->Lamp(P + D*40., Pal, 34, .15f, 800); Fx->Say(TEXT("J2"), P, bF ? .75f : .95f, Pt); H->KickCam(-9.f); }
	else { S.Trail = Fx->Trail(Pal, .80f, .30f, 9, P, D); S.Trail2 = Fx->Trail(Pal == PalFoe ? PalFire : PalLight, .62f, .30f, 9, P, D); Fx->Swirl(Pal, P - D*30., 90, 14, -40, 150, .24f, 8, 1.5f, 9.f, D); Fx->Bloom(Pal, P, 210.f, .28f, 12, 13.f, .5f, 1.5f, D, .75f); Fx->Dust(Floor(H->GetActorLocation()) + D*70., 20, 6, 420, 80, PalSand, .8f, 150); Fx->Sparks(P, D + Up*.4, 20, 1500, 260, Pal, 1.05f, .36f); Fx->Lamp(P + D*30., Pal, 46, .16f, 900); Fx->Say(TEXT("J3"), P, bF ? .8f : 1.f, Pt); H->KickCam(-15.f); if (H->Here()) H->Rush = FMath::Max(H->Rush, .22f); }
}
/** what a landed blow looks and sounds like; each one hits harder than the last */
void AHeroMagic::HitGo(FShot& S, const FVector& P, const FVector& N, int32 q, uint8 Pal)
{
	const FVector D = S.V.GetSafeNormal(); const float k = 1.f + .35f*S.Beat; const int32 Bt = S.Beat;
	Fx->Bloom(Pal, P, (q == 1 ? 80 : 150)*k, .30f + .04f*Bt, 11 + 2*Bt, 11.f*k, .25f, .9f + .3f*Bt, N, .92f); Fx->Sparks(P, Bt == 1 ? (S.X + N).GetSafeNormal() : N, 13 + 7*Bt, 620*k, 330*k, Pal, k, .42f); Fx->Lamp(P + N*25., Pal, 24*k, .15f, 520*k); if (q == 2 && Bt) Fx->Shell(Ball, Pal, P, FVector(.12f), FVector(.62f*k), .16f); if (Bt == 2) { Fx->Swirl(Pal, P, 20, 130, -20, 60, .3f, 7, 1.2f, 8.f, N); Fx->Shake(P, .16f, 1300); }
	if (q != 1) Fx->Say(Bt == 2 ? TEXT("JHit3") : TEXT("JHit1"), P, q ? .95f : .6f, Bt == 1 ? .90f : 1.f); if (!q && N.Z > .5f) { Fx->Dust(P, 10*k, 3 + 2*Bt, 120*k, 46*k, PalSand, .7f, 60*k); if (Bt) Fx->Mark(GScorch, Pal, P, 34*k, 1.6f, .05f); }
}
/** the last one comes down out of the sky */
void AHeroMagic::Finish(AHeroCharacter* H, const FVector& P)
{
	const uint8 Pal = Side(H->Team) ? PalFoe : PalGold, Tm = H->Team; const FVector G0 = Floor(P); const bool bLow = P.Z < G0.Z + 260.f; const FVector Tip = bLow ? G0 : P, Sky = Tip + Up*3400. + FVector(R.FRandRange(-300.f, 300.f), R.FRandRange(-300.f, 300.f), 0); const FVector Sp = H->Spot(1);
	Fx->Zap(Sp, Sp + Up*900., 5.f, .12f, Pal, 2, .12f); Fx->Say(TEXT("J4Go"), Tip, H->bPuppet ? .85f : 1.f, Pal == PalFoe ? .92f : 1.f);
	for (int i = 0; i < 6; i++) After(i*.040f, [this, Sky, Tip, Pal, i] { const FVector J = R.VRand()*(i ? 70. : 0.); Fx->Zap(Sky + J*3., Tip + FVector(J.X, J.Y, 0)*.5, 21.f*(1.f - .13f*i), .13f, i%2 ? PalLight : Pal, i < 2 ? 7 : 3, .055f); if (i < 3) Fx->Lamp(Tip + Up*150., PalLight, 230 - 60*i, .14f, 2400); });
	Fx->Shell(Tube, PalLight, Tip - Up*20., FVector(.55f, .55f, 34), FVector(.05f, .05f, 34), .26f, 2.f); Fx->Shell(Ball, Pal, Tip, FVector(.3f), FVector(3.2f, 3.2f, 2.3f), .26f); Fx->Bloom(Pal, Tip + Up*12., 420, .5f, 20, 22, .55f, .8f); Fx->Sparks(Tip + Up*20., Up, 60, 1900, 780, Pal, 1.7f, .8f);
	if (bLow) { Fx->Mark(GCrack, Pal, Tip, 330, 4.2f, .07f); Fx->Mark(GScorch, Pal, Tip, 190, 5.f, .05f); Fx->Mark(GWave, PalSand, Tip, 520, .5f); Fx->Dust(Tip, 60, 18, 1300, 150, PalSand, 1.5f, 170); for (int i = 0; i < 9; i++) { const FVector O = Ring(R.FRand()*6.28f); const int32 k = Fx->Solid(i%3, PalStone, Tip + O*50. + Up*10., FVector(R.FRandRange(.08f, .30f)), R.FRandRange(1.3f, 2.2f), 0); FFxSolid& B = Fx->At(k); B.V = O*R.FRandRange(260.f, 760.f) + Up*R.FRandRange(420.f, 980.f); B.W = R.VRand()*12.f; B.Heat = 1.f; } for (int i = 0; i < 5; i++) { const float a = i*1.257f + .3f, s = R.FRandRange(.5f, .85f); const int32 k = Fx->Solid(Slab1 + i%3, PalStone, Tip + Ring(a)*105., FVector(s), 1.9f, 1); FFxSolid& B = Fx->At(k); B.High = R.FRandRange(4.f, 30.f); B.Q = FQuat(Up, a + PI*.5f); B.W = FVector(-FMath::Sin(a), FMath::Cos(a), 0)*.6f; B.Heat = 1.f; } }
	Fx->Shake(Tip, .75f, 3000); React(KStorm, H, Tip, 230.f); int32 Hits = 0; Near(Tip + Up*50., 230.f, Tm, [&](AHeroCharacter* O) { FHeroHit Q; Q.Damage = 6.5f; Q.From = H->GetActorLocation() + Up*40.; Q.Push = (Flat(O->GetActorLocation() - Tip)*.5 + Flat(O->GetActorLocation() - H->GetActorLocation())).GetSafeNormal()*640. + Up*430.; Q.ShieldCost = 100; Q.bHeavy = true; Q.bCast = false; Q.Cast = CBolt; Q.By = H; Q.Pal = Pal; if (Strike(O, Q)) { Hits++; O->Ln.Slice = 1.f; O->Ln.Twist = R.FRand() < .5f ? .5f : -.5f; } });
	if (H->Here()) { H->Shock(Tip, Hits ? 1.2f : .7f); H->Rush = .7f; H->KickCam(-60.f); if (Hits) { H->InkFlash(.12f); H->Ln.Slice = .35f; HitStop(.07f); } }
}
/** two spells meeting in the air */
void AHeroMagic::Clash(FShot& A, FShot& B)
{
	const FVector P = (A.P + B.P)*.5; FShot* Wn = nullptr; const uint8 a = Force(A.Cast), b = Force(B.Cast); if (a == KStone && b != KStone) Wn = &A; else if (b == KStone && a != KStone) Wn = &B;        // stone keeps flying, and takes the other one's nature with it
	Fx->Say(a == KFrost || b == KFrost ? TEXT("IceBreak") : TEXT("Clash"), P, 1.f); Fx->Bloom(PalOf(A.Cast), P, 300, .4f, 14, 15, .4f, 1.1f); Fx->Bloom(PalOf(B.Cast), P, 240, .34f, 12, 12, .4f, .8f); Fx->Shell(Ball, PalLight, P, FVector(.2f), FVector(2.4f), .22f); Fx->Sparks(P, Up, 40, 1100, 900, PalOf(A.Cast), 1.5f, .6f); Fx->Lamp(P, PalLight, 130, .25f, 1500); Fx->Shake(P, .35f, 2000);
	for (FShot* S : { &A, &B }) if (S == Wn) { FShot& O = S == &A ? B : A; if (Force(O.Cast) == KFrost) S->Froze = 1.f; else if (Force(O.Cast) == KBlood) S->Dmg *= .6f; } else { S->bDead = true; Fx->End(S->Trail); Fx->End(S->Trail2); if (S->Body >= 0) Fx->Drop(S->Body); }
}

// ---------------------------------------------------------------- the shield: broken, and whole again
void AHeroMagic::Broke(AHeroCharacter* H, const FVector& Way)
{
	const FTransform T = ShieldAt(H); const FVector S = T.GetLocation(), F = Flat(H->GetActorForwardVector()); for (int i = 0; i < 8; i++) { const int32 k = Fx->Solid(Bit1 + i, PalGold, T.TransformPosition(BitAt[i]), T.GetScale3D(), 3.6f, 0); FFxSolid& B = Fx->At(k); B.Q = T.GetRotation(); const FVector O = T.TransformVector(FVector(BitAt[i].X, 0, BitAt[i].Z)).GetSafeNormal(); B.V = O*R.FRandRange(260.f, 520.f) - Flat(Way)*R.FRandRange(120.f, 420.f) + Up*R.FRandRange(260.f, 560.f); B.W = R.VRand()*R.FRandRange(6.f, 15.f); B.bRang = true; }
	Fx->Bloom(PalGold, S, 330, .5f, 18, 18, .2f, 1.f, F); Fx->Bloom(PalLight, S, 190, .26f, 12, 9, .1f, .5f, F); Fx->Shell(Ball, PalGold, S, FVector(.2f), FVector(2.6f), .24f); Fx->Sparks(S, F + Up*.3, 70, 1300, 800, PalGold, 1.7f, .8f); Fx->Lamp(S, PalLight, 130, .28f, 1500); Fx->Shake(S, .6f, 2400); Fx->Say(TEXT("ShieldBreak"), S, 1.f); H->Ln.Crack = 1.f; H->CrackN = R.FRandRange(1.f, 60.f); H->Shock(S, 1.f); if (H->Here()) H->InkFlash(.10f);
}
void AHeroMagic::Mended(AHeroCharacter* H)
{
	// the pieces come home one after another
	Fx->Say(TEXT("ShieldBack"), H->GetActorLocation(), .85f, 1.f, H->GetRootComponent()); TWeakObjectPtr<AHeroCharacter> W = H; for (int i = 0; i < 8; i++) { const int32 k = Fx->Solid(Bit1 + i, PalGold, H->GetActorLocation(), FVector(.01f), 9, 3); const FVector O = R.VRand()*FVector(260, 260, 120) + Up*60.; const FQuat Q0 = FQuat(R.VRand(), 2.6f); for (int n = 0; n <= 34; n++) After(n*.0195f, [this, W, k, O, Q0, i, n] { if (!W.IsValid()) { if (n == 34) Fx->Drop(k); return; } const FTransform T = ShieldAt(W.Get()); const float u = Sm(.02f*i, .52f + .06f*i, n/34.f); FFxSolid& B = Fx->At(k); const FVector To = T.TransformPosition(BitAt[i]); B.P = To + O*FMath::Square(1.f - u); B.Q = FQuat::Slerp(Q0*T.GetRotation(), T.GetRotation(), u); B.S0 = B.S1 = T.GetScale3D()*FMath::Min(1.f, .2f + n*.12f); if (n%4 == 0 && u < .98f) Fx->Sparks(B.P, -O.GetSafeNormal(), 1, 160, 40, PalGold, .9f, .4f); if (n == 34) Fx->Drop(k); }); }
	After(.66f, [this, W] { if (!W.IsValid() || W->bDown) return; const FVector S = ShieldAt(W.Get()).GetLocation(); Fx->Bloom(PalGold, S, 170, .34f, 12, 9, .1f, 1.2f, W->GetActorForwardVector()); Fx->Sparks(S, Up, 18, 420, 300, PalGold, 1.2f, .5f); Fx->Lamp(S, PalGold, 40, .25f, 700); });
}
/** the mirror sends one thing back to where it came from */
bool AHeroMagic::Turned(AHeroCharacter* Who, const FHeroHit& H)
{
	if (Who->Act != CMirror || Who->ActGo < 0 || Who->ActEnd || H.Cast == CCry || H.Cast == CMirror) return false; if (FCaster* C = Man(Who)) C->T = 99.f; const FVector P = Who->GetActorLocation(), S = P + Flat(H.From - P)*70. + Up*20.; Fx->Say(TEXT("MirrorBack"), P, 1.f); Fx->Bloom(PalLight, S, 420, .5f, 18, 18, .1f, 1.3f, Flat(H.From - P)); Fx->Shell(Ball, PalLight, S, FVector(.4f), FVector(3.4f), .28f); Fx->Sparks(S, Flat(H.From - P), 50, 1500, 500, PalLight, 1.6f, .6f); Fx->Lamp(S, PalLight, 160, .3f, 1700); Fx->Shake(S, .5f, 2200); Who->Flash(FLinearColor(.86f, .94f, 1.f), .4f); Who->Shock(S, 1.1f); if (Who->Here()) Who->InkFlash(.10f); if (AHeroHUD* U = Screen(Who)) U->Sooner(CMirror, 8.f);
	if (H.By && H.By != Who && !H.By->bDown) { FHeroHit Q = H; Q.By = Who; Q.Damage = FMath::Max(H.Damage*1.2f, H.Cast == CFlame ? 12.f : 0.f); Q.Push = FVector(-H.Push.X, -H.Push.Y, H.Push.Z); Q.From = P; Q.Pal = H.Pal; AHeroCharacter* To = H.By; const int32 T = Fx->Trail(H.Pal, 1.6f, .4f, 9, S, To->GetActorLocation() - S); for (int i = 1; i <= 12; i++) After(i*.014f, [this, T, S, To, i] { Fx->Follow(T, IsValid(To) ? FMath::Lerp(S, To->GetActorLocation(), i/12.f) : S); if (i == 12) Fx->End(T); }); After(.17f, [this, To, Q] { if (IsValid(To)) { Strike(To, Q); Fx->Bloom(Q.Pal, To->GetActorLocation(), 300, .4f, 14, 15, .3f, 1.f); Fx->Say(TEXT("JHit3"), To->GetActorLocation(), 1.f, .85f); } }); } return true;
}

// ---------------------------------------------------------------- what each force does to what is lying about
void AHeroMagic::Steam(const FVector& P, float Rad)
{
	if (Clock - SteamAt > .25f) { SteamAt = Clock; Fx->Say(TEXT("Steam"), P, .9f); } const int32 n = FMath::Clamp(int32(Rad/16.f), 6, 30); for (int i = 0; i < n; i++) { const FVector O = Ring(R.FRand()*6.28f)*Rad*FMath::Sqrt(R.FRand()); FFxBit& b = Fx->Bit(2, PalLight, P + O + Up*30., O*.4 + Up*R.FRandRange(160.f, 420.f), R.FRandRange(1.1f, 2.1f), 70, 230); b.Fade = .12f; b.Drag = 1.6f; b.Lift = 60; }
}
void AHeroMagic::Ignite(const FVector& P, float Rad, AHeroCharacter* By, float Wait)
{
	After(Wait, [this, P, Rad, By] { const FVector C = P + Up*130.; Fx->Fire(C, Rad*1.0f, 1.f); for (int i = 0; i < 5; i++) Fx->Fire(C + Ring(i*1.257f)*Rad*.55 + Up*R.FRandRange(-60.f, 90.f), Rad*.6f, .9f); Fx->Shell(Ball, PalFire, C, FVector(.5f), FVector(Rad*.0125f), .34f); Fx->Bloom(PalFire, C, Rad*1.9f, .6f, 20, 26, .7f, .6f); Fx->Sparks(C, Up, 60, 1900, 1000, PalFire, 1.9f, 1.f); Fx->Dust(Floor(P), Rad*.4f, 16, 1700, 190, PalStone, 1.7f, 160); Fx->Mark(GScorch, PalFire, P, Rad, 6, .1f); Fx->Mark(GWave, PalFire, P, Rad*1.8f, .5f); Fx->Lamp(C, PalFire, 260, .5f, 2600); Fx->Shake(P, .8f, 4200); Fx->Say(TEXT("AshBlast"), P, 1.f); for (AHeroCharacter* H : All) if (H && H->Here() && FVector::Dist(H->GetActorLocation(), P) < Rad + 500.f) { H->Shock(C, 1.2f); H->Heat = FMath::Max(H->Heat, .8f); }
		if (IsValid(By)) Near(P + Up*80., Rad + 60.f, By->Team, [&](AHeroCharacter* O) { FHeroHit Q; Q.Damage = 12; Q.From = P + Up*40.; Q.Push = Flat(O->GetActorLocation() - P)*820. + Up*420.; Q.bHeavy = true; Q.Burn = 1.6f; Q.Cast = CSmoke; Q.By = By; Q.Pal = PalFire; Strike(O, Q); }); });
}
void AHeroMagic::React(uint8 K, AHeroCharacter* By, const FVector& P, float Rad)
{
	if (K == KNone) return; if (K == KFire || K == KFrost) if (AHeroState* St_ = AHeroState::Get(this)) St_->Fan(K, P, Rad); WrathTouch(K, By, P, Rad); 
	// the stream of Barrow: frost closes it over and holds whoever stands in it, lightning runs along it
	if (FBarrow::bOn && (K == KFrost || K == KStorm)) [&]{
	auto Wet = [](const FVector& Q) { return FBarrow::Water(FVector(Q.X, Q.Y, FBarrow::Z0 - 150.)); }; FVector C = P; bool bHit = Wet(P); for (int i = 0; i < 12 && !bHit; i++) { C = P + Ring(i*.5236f)*FMath::Min(Rad*.7f, 420.f); bHit = Wet(C); } if (!bHit) return; const uint8 Tm = By ? By->Team : 9; const bool bIce = K == KFrost; const float L = bIce ? 700.f : 1700.f; C.Z = FBarrow::Z0 - 172.;
	if (bIce) { int32 n = 0; for (float y = -L; y <= L; y += 135.f) for (float x = -560.f; x <= 560.f; x += 135.f) { const FVector Q = C + FVector(x, y, 0) + FVector(R.FRandRange(-45.f, 45.f), R.FRandRange(-45.f, 45.f), 0); if (!Wet(Q) || n > 46) continue; n++; const float w = float((Q - C).Size2D())*.0006f; const float s = R.FRandRange(.8f, 1.35f); After(w, [this, Q, s, n] { const int32 b = Fx->Solid(Ice1 + n%3, PalIce, Q - Up*16., FVector(s*1.35f, s*1.35f, .20f), 7.5f - .02f*n, 0); (void)b; if (n%4 == 0) Fx->Sparks(Q + Up*20., Up, 5, 260, 300, PalIce, 1.f, .5f); }); } Fx->Say(TEXT("IceHold"), C, 1.f); }
	else { for (int s = -1; s <= 1; s += 2) { FVector A = C + Up*8.; for (int i = 1; i <= 9; i++) { const FVector Q = C + FVector(R.FRandRange(-150.f, 150.f), s*i*L/9.f, 8); if (!Wet(Q)) break; After(.028f*i, [this, A, Q] { Fx->Zap(A, Q, 7.f, .22f, PalVolt, 3, .2f); Fx->Sparks(Q, Up, 4, 420, 260, PalVolt, 1.f, .35f); }); if (i%4 == 0) After(.028f*i, [this, Q] { Fx->Lamp(Q + Up*80., PalVolt, 60, .2f, 1100); }); A = Q; } } }
	for (AHeroCharacter* O : All) { if (!O || !O->Here() || O->Team == Tm || !FBarrow::Water(O->GetActorLocation() - Up*90.)) continue; const float d = float(FVector::Dist2D(O->GetActorLocation(), C)); if (d > L) continue; TWeakObjectPtr<AHeroCharacter> W = O; TWeakObjectPtr<AHeroCharacter> B = By; After(d*(bIce ? .0006f : .00016f), [this, W, B, C, bIce] { if (!W.IsValid()) return; FHeroHit Q; Q.Damage = bIce ? 4 : 9; Q.From = C; Q.ShieldCost = 15; Q.Freeze = bIce ? 1.1f : 0.f; Q.Cast = bIce ? CIce : CThunder; Q.By = B.Get(); Q.Pal = bIce ? PalIce : PalVolt; Strike(W.Get(), Q); }); }
}(); int32 nAsh = 0, nZap = 0; FVector LastF = P; const uint8 Tm = By ? By->Team : 9;
	for (int32 i = 0, n = Zones.Num(); i < n; i++)
	{
		FZone& Z = Zones[i]; if (Z.bPop || Z.Life - Z.Age < .1f) continue; const float d = float(FVector::Dist2D(Z.P, P)); if (d > Rad + Z.R*(Z.Cast == CWall ? 1.f : .6f)) continue; if (K == KWater || Z.Cast > CStill) { WrathReact(Z, K, By, P, Rad); continue; } const FVector Q = Z.P, W = Flat(Q - P); auto End = [&](float s = .3f) { Z.bPop = true; Z.Life = FMath::Min(Z.Life, Z.Age + s); };
		switch (Z.Cast)
		{
		case CFlame:
			if (K == KFrost) { End(.2f); Steam(Q, Z.R); Fx->Wipe(Z.Mark, .8f); } else if (K == KAir) { End(.15f); Fx->Sparks(Q + Up*30., W + Up*.25, 16, 1500, 260, PalFire, 1.5f, .8f); for (int k = 0; k < 3; k++) { FFxBit& b = Fx->Bit(1, PalFire, Q + Up*50., W*R.FRandRange(500.f, 1100.f) + Up*120., .45f, 90, 190); b.Drag = 2.f; b.bAlong = true; } } else if (K == KStone && d < Rad*.8f) { End(.15f); Fx->Dust(Q, Z.R*.6f, 5, 300, 90, PalSand, 1.f, 70); }
			else if (K == KLight) { Z.St = 1; Z.StT = 99.f; Fx->Bloom(PalLight, Q, 130, .4f, 8, 8, 1.f, .4f); } else if (K == KCry && Z.St != 2) { Z.St = 2; Z.StT = 1.6f; Z.R *= 1.25f; Fx->Fire(Q + Up*70., 150, .6f); } else if (K == KUp) { Z.St = 3; Z.StT = 1.7f; Fx->Swirl(PalFire, Q, 60, 130, 0, 900, 1.5f, 8, 2.4f, 22); } else if (K == KStill) { Z.St = 4; Z.StT = 1.f; }
			else if (K == KStorm && Z.StT <= 0 && nZap++ < 7) { Z.StT = .6f; Z.St = 5; const FVector A = LastF + Up*50.; After(.05f*nZap, [this, A, Q] { Fx->Zap(A, Q + Up*50., 7.f, .16f, PalVolt, 3, .12f); Fx->Lamp(Q + Up*60., PalVolt, 50, .15f, 900); }); LastF = Q; if (By) Near(Q + Up*40., Z.R + 60.f, Tm, [&](AHeroCharacter* O) { FHeroHit H; H.Damage = 5; H.From = Q; H.Stun = .15f; H.Cast = CChain; H.bCast = false; H.By = By; H.Pal = PalVolt; Strike(O, H); }); } break;
		case CSmoke:
			if (K == KFire) { End(.35f); Ignite(Q, Z.R, By, .03f + .09f*nAsh++); } else if (K == KStorm) { if (Z.StT <= 0) { Z.St = 5; Z.StT = .8f; for (int k = 0; k < 7; k++) After(.03f + k*.075f, [this, Q, k, Rr = Z.R] { const FVector a = Q + Ring(R.FRand()*6.28f)*Rr*.7 + Up*R.FRandRange(40.f, 330.f), b = Q + Ring(R.FRand()*6.28f)*Rr*.7 + Up*R.FRandRange(20.f, 260.f); Fx->Zap(a, b, 9.f, .12f, PalVolt, 4, .13f); Fx->Lamp((a + b)*.5, PalVolt, 110, .13f, 1500); if (k%3 == 0) Fx->Say(TEXT("ChainJump"), a, .9f, .8f); }); if (By) Near(Q + Up*90., Z.R, Tm, [&](AHeroCharacter* O) { FHeroHit H; H.Damage = 8; H.From = Q + Up*300.; H.Stun = .3f; H.Cast = CChain; H.bNoBlock = true; H.By = By; H.Pal = PalVolt; Strike(O, H); }); } }
			else if (K == KAir) { Z.V = W*2400.; End(.5f); } else if (K == KLight) { End(.8f); Fx->Bloom(PalLight, Q + Up*120., Z.R*1.2f, .6f, 12, 12, .5f, .5f); } else if (K == KCry) { End(.6f); } else if (K == KFrost) { End(.5f); for (int k = 0; k < 24; k++) { FFxBit& b = Fx->Bit(0, PalIce, Q + Ring(R.FRand()*6.28f)*Z.R*R.FRand() + Up*R.FRandRange(120.f, 380.f), FVector(0, 0, -90), .9f, 7, 2); b.Lift = -900; } Fx->Say(TEXT("IceBreak"), Q, .6f, 1.2f); } else if (K == KStone && Rad > 200.f) { Z.V = W*900.; End(.7f); } else if (K == KUp) { Z.V = Up*1500.; End(1.2f); } else if (K == KStill) Z.Life += 2.f; break;
		case CIce:
			if (K == KFire) { End(.2f); Steam(Q, Z.R*.8f); Fx->Wipe(Z.Mark, .7f); FZone& S = Zone(CSmoke, By, Q, 260.f, 3.f); S.St = 7; S.StT = 9.f; return; }        // steam blinds as well, for a moment
			else if (K == KStorm && Z.StT <= 0) { Z.StT = .8f; for (int k = 0; k < 9; k++) { const float a = k*.698f + R.FRand()*.4f; Fx->Zap(Q + Up*8., Q + Ring(a)*Z.R*.95 + Up*8., 6.f, .20f, PalVolt, 3, .16f); } Fx->Say(TEXT("ChainJump"), Q, 1.f, .8f); Fx->Lamp(Q + Up*60., PalVolt, 130, .22f, 1600); if (By) Near(Q + Up*40., Z.R, Tm, [&](AHeroCharacter* O) { if (O->GetCharacterMovement()->IsFalling()) return; FHeroHit H; H.Damage = 9; H.From = Q; H.Stun = .35f; H.Cast = CChain; H.bNoBlock = true; H.By = By; H.Pal = PalVolt; Strike(O, H); }); }
			else if ((K == KStone && Rad > 200.f) || K == KCry || K == KUp) { End(.2f); Fx->Wipe(Z.Mark, .5f); Fx->Say(TEXT("IceBreak"), Q, 1.f, .8f); Fx->Sparks(Q + Up*20., Up, 50, 900, 900, PalIce, 1.7f, .8f); for (int k = 0; k < 16; k++) { const FVector O = Ring(R.FRand()*6.28f); const int32 s = Fx->Solid(IceShard, PalIce, Q + O*Z.R*R.FRand() + Up*12., FVector(R.FRandRange(.3f, .8f)), 1.8f, 0); FFxSolid& B = Fx->At(s); B.V = K == KUp ? Up*R.FRandRange(900.f, 1500.f) : O*R.FRandRange(300.f, 900.f) + Up*R.FRandRange(300.f, 800.f); B.W = R.VRand()*10.f; B.bDust = false; } if (By) Near(Q + Up*40., Z.R, Tm, [&](AHeroCharacter* O) { FHeroHit H; H.Damage = 6; H.From = Q; H.Cast = CIce; H.bCast = false; H.By = By; H.Pal = PalIce; Strike(O, H); }); }
			else if (K == KLight) { End(.4f); Fx->Wipe(Z.Mark, .8f); } else if (K == KFrost) { Z.R = FMath::Min(Z.R*1.15f, 800.f); Z.Life += 1.5f; } break;
		case CWall:
			if (K == KFire) { if (Z.St == 2) { Z.St = 0; Steam(Q + Up*120., 120); Crumble(Z, W, By, 260.f); } else { if (Z.St != 1) Fx->Say(TEXT("BlockFire"), Q + Up*100., .5f); Z.St = 1; Z.StT = 5.f; } } else if (K == KFrost) { if (Z.St == 1) { Steam(Q + Up*120., 140); if (By) { FHeroHit H; H.Damage = 9; H.From = Q; H.Push = W*300. + Up*200.; H.Cast = CWall; H.By = By; H.Pal = PalStone; Near(Q + Up*80., 260, Tm, [&](AHeroCharacter* O) { Strike(O, H); }); } Crumble(Z, W, By, 700.f); } else if (Z.St != 2) { Z.St = 2; Z.StT = 9.f; Z.Hp += 3.f; Fx->Sparks(Q + Up*140., Up, 24, 260, 420, PalIce, 1.5f, .7f); for (int k = 0; k < 3; k++) { const int32 s = Fx->Solid(Ice1 + k, PalIce, Q + Z.Q.RotateVector(FVector((k - 1)*48., k%2 ? 26. : -26., 0)), FVector(.7f, .7f, 1.1f + .3f*k), FMath::Min(Z.Life - Z.Age, 6.f), 2); Fx->At(s).Delay = .04f*k; } } }
			else if (K == KStorm) { for (int k = 0; k < 3; k++) Fx->Zap(Q + Up*300. + R.VRand()*40., Q + Ring(R.FRand()*6.28f)*90., 5.f, .16f, PalVolt, 2, .16f); } else if (K == KStone && Rad > 200.f) Crumble(Z, W, By, 900.f); else if (K == KAir) Crumble(Z, W, By, 1500.f); else if (K == KLight) { Z.Hp = FMath::Max(Z.Hp, 3.f); Z.Life += .5f; Fx->Sparks(Q + Up*120., Up, 8, 120, 260, PalLight, 1.2f, .8f); } else if (K == KUp) Crumble(Z, Up, By, 1300.f); break;
		case CSanc:
			Z.HitT = .001f; if (K == KFrost && Z.St != 2) { Z.St = 2; Z.StT = 9.f; Z.Hp += 1.f; Fx->Sparks(Q + Up*60., Up, 60, 260, 1300, PalIce, 1.5f, .9f); } else if (K == KFire) { for (int k = 0; k < 14; k++) { const FVector O = R.VRand(); Fx->Bit(1, PalFire, Q + FVector(O.X, O.Y, FMath::Abs(O.Z))*Z.R*1.05, Up*150., .6f, 90, 170).Lift = 160; } } else if (K == KStorm) { for (int k = 0; k < 6; k++) { const FVector O = R.VRand(), O2 = (O + R.VRand()*.7).GetSafeNormal(); Fx->Zap(Q + FVector(O.X, O.Y, FMath::Abs(O.Z))*Z.R, Q + FVector(O2.X, O2.Y, FMath::Abs(O2.Z))*Z.R, 5.f, .22f, PalVolt, 2, .12f); } } else if (K == KLight && Z.Hp < 3.f) { Z.Hp += 1.f; Fx->Bloom(PalLight, Q, Z.R, .5f, 12, 10, .8f, .5f); } else if (K == KUp) { Z.V = Up*240.; Z.Life = FMath::Min(Z.Life, Z.Age + 2.2f); } else if (K == KCry && Z.Team != Tm) { Fx->Say(TEXT("SancHit"), Q, 1.f, .8f); for (AHeroCharacter* O : All) if (O && O->Team == Z.Team && FVector::Dist(O->GetActorLocation(), Q) < Z.R) O->Seen = 4.f; } break;
		case CFlip: if (K == KAir || K == KUp) { Z.Age = FMath::Max(Z.Age, 1.30f); } else if (K == KLight || K == KFrost) { Z.St = 2; Z.StT = 9.f; } else if (K == KFire) { Fx->Swirl(PalFire, Q, Z.R*.4f, Z.R*.7f, 0, 1000, 1.1f, 9, 2.2f, 30); if (By) Near(Q + Up*500., Z.R*.8f, Tm, [&](AHeroCharacter* O) { FHeroHit H; H.Damage = 3; H.Burn = 2.f; H.From = Q; H.bNoBlock = true; H.bCast = false; H.Cast = CFlame; H.By = By; H.Pal = PalFire; Strike(O, H); }); } break;
		case CStill: if (Z.Team != Tm && (K == KCry || K == KAir)) { if (Z.By) if (FCaster* C = Man(Z.By)) { if (C->Cast == CStill && C->Stage == 1) { C->bShot = true; C->T = 99.f; } } for (FShot& S : Shots) if (S.bHang && FVector::Dist(S.P, Q) < Z.R) { S.bHang = false; if (K == KAir) { S.Team = Tm; S.By = By; S.V = (Q + Up*30. - S.P).GetSafeNormal()*3200.; S.Age = 0; } else { S.V = Up*-40.; S.Grav = 980.f; S.Dmg = 0; } } End(.2f); } break;
		case CCage: if (Z.By) if (FCaster* C = Man(Z.By)) if (C->Cast == CCage && C->Stage == 1) { if (K == KStorm || (K == KStone && Rad > 200.f) || K == KAir) { C->T = 99.f; Fx->Say(TEXT("Clash"), Q, 1.f, .8f); } else if (K == KFire) C->T += .8f; else if (K == KFrost) C->T -= .8f; else if (K == KLight) C->T -= .4f; else if (K == KCry) { Fx->Say(TEXT("BronzeRing"), Q, .8f); Z.HitT = 1.f; } else if (K == KUp) Z.V = Up*300.; } break;
		case CEye: if (Z.Team != Tm && (K == KStorm || K == KAir || K == KStone || K == KFire || K == KCry) && FVector::Dist(Z.P, P) < Rad + 500.f) End(.25f); break;
		case CPrints: if (K == KAir && Z.Team != Tm) Z.StT = .4f; break;
		default: break;
		}
	}
	for (AHeroCharacter* O : All) if (O && !O->bDown && Gap(O, P) < Rad)
	{
		if (K == KFrost && O->BurnT > 0) { O->BurnT = 0; Steam(O->GetActorLocation(), 60); } if (K == KFrost && O->Bronze > 0 && O->BronzeHp > 1 && O->Team != Tm) { O->BronzeHp = 1; Fx->Say(TEXT("IceHold"), O->GetActorLocation(), .8f, .8f); } if (K == KLight && O->Team == Tm) { O->BurnT = 0; if (O->Frozen > 0) O->Thaw(false); } if (K == KAir) O->BurnT = 0;
		if ((K == KCry || K == KAir) && O->Team != Tm && O->Act == CMirror && O->ActGo >= 0 && !O->ActEnd) { if (FCaster* C = Man(O)) C->T = 99.f; Fx->Say(TEXT("MirrorDust"), O->GetActorLocation(), 1.f); Fx->Sparks(O->GetActorLocation() + Up*20., Up, 40, 500, 500, PalLight, 1.3f, .8f); }
	}
}

// ---------------------------------------------------------------- the wall
void AHeroMagic::Raise(AHeroCharacter* By, const FVector& P, const FVector& N, int32 i)
{
	if (P.Size2D() > Wall - 90) return; FZone& Z = Zone(CWall, By, Floor(P), 78.f, 10.f + .06f*i); Z.D = Flat(N); Z.Hp = 3.f; Z.Q = FRotationMatrix::MakeFromYZ(Z.D, Up).ToQuat()*FQuat(Up, R.FRandRange(-.07f, .07f)); Z.Body = Fx->Solid(Slab1 + i%3, PalStone, Z.P - Up*400., FVector(1.68f, 1.45f, 2.72f)*R.FRandRange(.96f, 1.06f), 99, 3); Z.N = i;
	int32 b = Boxes.IndexOfByPredicate([](const UBoxComponent* B) { return B && B->GetCollisionEnabled() == ECollisionEnabled::NoCollision; }); if (b < 0) { UBoxComponent* B = NewObject<UBoxComponent>(this); B->SetupAttachment(RootComponent); B->SetUsingAbsoluteLocation(true); B->SetUsingAbsoluteRotation(true); B->SetBoxExtent(FVector(SlabW, SlabT, SlabH*.5f)); B->SetCollisionObjectType(ECC_WorldDynamic); B->SetCollisionResponseToAllChannels(ECR_Ignore); B->SetCollisionResponseToChannel(ECC_Pawn, ECR_Block); B->SetCanEverAffectNavigation(false); B->CanCharacterStepUpOn = ECB_No; B->RegisterComponent(); b = Boxes.Add(B); } Z.Box = b; Boxes[b]->SetWorldLocationAndRotation(Z.P + Up*(SlabH*.5f - 4.f), Z.Q); Boxes[b]->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
	const FVector Q = Z.P; Fx->Dust(Q, 46, 9, 620, 120, PalSand, 1.3f, 240); Fx->Bloom(PalSand, Q, 190, .4f, 10, 13, 1.1f, .3f); Fx->Mark(GCrack, PalFire, Q, 150, 3.f, .06f); Fx->Sparks(Q + Up*30., Up, 10, 900, 240, PalFire, 1.1f, .5f); Fx->Shake(Q, .30f, 1900); Fx->Say(TEXT("WallSlab"), Q, .95f, 1.06f - .02f*i); for (int k = 0; k < 4; k++) { const int32 s = Fx->Solid(k%3, PalStone, Q + Ring(R.FRand()*6.28f)*50. + Up*8., FVector(R.FRandRange(.08f, .22f)), 1.5f, 0); FFxSolid& B = Fx->At(s); B.V = Ring(R.FRand()*6.28f)*R.FRandRange(120.f, 420.f) + Up*R.FRandRange(420.f, 800.f); B.W = R.VRand()*10.f; }
	// whoever stands there is lifted aside, never stuck inside
	const FVector X = Z.Q.GetAxisX(), D = Z.D; for (AHeroCharacter* O : All) if (O && !O->bDown && !O->Far()) { const FVector d = O->GetActorLocation() - Q; const float y = float(d|D); if (FMath::Abs(float(d|X)) < SlabW + 34.f && FMath::Abs(y) < SlabT + 40.f && d.Z < 200.) { const float s = y >= 0 ? 1.f : -1.f; O->SetActorLocation(O->GetActorLocation() + D*(s*(SlabT + 46.f) - y), false, nullptr, ETeleportType::TeleportPhysics); O->GetCharacterMovement()->Velocity += D*s*420. + Up*300.; O->GetCharacterMovement()->SetMovementMode(MOVE_Falling); } }
}
/** a blow against a slab: true when that was its last */
bool AHeroMagic::Chip(FZone& Z, float Dmg, const FVector& From, const FVector& Way, int32 Cast, AHeroCharacter* By)
{
	Z.Hp -= Dmg; Z.HitT = 1.f; const FVector P = From; Fx->Sparks(P, -Way, 10, 600, 300, PalFire, 1.1f, .4f); Fx->Dust(P, 14, 4, 260, 80, PalSand, .9f, 40); for (int k = 0; k < 3; k++) { const int32 s = Fx->Solid(k%3, PalStone, P, FVector(R.FRandRange(.07f, .18f)), 1.4f, 0); FFxSolid& B = Fx->At(s); B.V = -Way*R.FRandRange(120.f, 360.f) + R.VRand()*220. + Up*160.; B.W = R.VRand()*12.f; B.bDust = false; } Fx->Say(TEXT("WallHit"), P, Dmg > 1.f ? 1.f : .7f, Dmg > 1.f ? .9f : 1.1f); if (Z.Hp > 0.f) return false; Crumble(Z, Way, By, Force(Cast) == KStone ? 1300.f : 420.f); return true;
}
void AHeroMagic::Crumble(FZone& Z, const FVector& Way, AHeroCharacter* By, float Fly)
{
	if (Z.bPop) return; Z.bPop = true; Z.Life = Z.Age + .02f; const FVector P = Z.P; const uint8 St = Z.St; Fx->Say(TEXT("WallFall"), P, .9f, R.FRandRange(.94f, 1.08f)); Fx->Dust(P + Up*90., 60, 16, 620, 170, PalSand, 1.8f, 110); Fx->Shake(P, .4f, 2300); for (int k = 0; k < 13; k++) { const int32 s = Fx->Solid(k < 5 ? Slab1 + k%3 : k%3, PalStone, P + Z.Q.RotateVector(FVector(R.FRandRange(-60.f, 60.f), 0, 0)) + Up*R.FRandRange(20.f, 290.f), FVector(k < 5 ? R.FRandRange(.45f, .75f) : R.FRandRange(.16f, .42f)), R.FRandRange(1.9f, 3.f), 0); FFxSolid& B = Fx->At(s); B.V = Way*Fly*R.FRandRange(.3f, .9f) + R.VRand()*180. + Up*R.FRandRange(60.f, 340.f); B.W = R.VRand()*R.FRandRange(3.f, 9.f); B.Heat = St == 1 ? 1.f : 0.f; }
	if (Fly > 600.f && By) { const FVector C = P + Up*120.; for (int k = 0; k < 2; k++) { FShot& S = Shoot(CQuake, By, C + Way*70. + Up*60.*k, (Way + R.VRand()*.10).GetSafeNormal()*Fly*1.5f + Up*(Way.Z > .5f ? 0.f : 260.f), 26, 7, 1.6f); S.Grav = 900; S.Body = Fx->Solid(Rock1 + k, PalStone, S.P, FVector(.55f), 9, 3); S.Trail = Fx->Trail(PalSand, .8f, .3f, 7, S.P, Way); } }        // the pieces are a weapon of their own
}
void AHeroMagic::Blood(AHeroCharacter* From, AHeroCharacter* To, float Amt)
{
	TWeakObjectPtr<AHeroCharacter> A = From, B = To; const FVector S0 = From->GetActorLocation() + Up*15.; for (int i = 0; i < 9; i++) { const FVector Off = R.VRand()*R.FRandRange(120.f, 330.f) + Up*90.; const float T0 = i*.022f; const int32 T = Fx->Trail(i%3 ? PalFoe : PalFire, .85f - .05f*i, .42f, 8, S0, Off); for (int n = 1; n <= 22; n++) After(T0 + n*.0185f, [this, T, S0, Off, B, n] { if (!B.IsValid()) { if (n == 22) Fx->End(T); return; } const float u = n/22.f, e = u*u*(3.f - 2.f*u); const FVector P1 = S0 + Off, E = B->GetActorLocation() + Up*18.; Fx->Follow(T, FMath::Lerp(FMath::Lerp(S0, P1, e), FMath::Lerp(P1, E, e), e)); if (n == 22) Fx->End(T); }); }
	After(.46f, [this, B, Amt] { if (!B.IsValid() || B->bDown) return; AHeroCharacter* H = B.Get(); Heal(H, H, Amt); const FVector P = H->GetActorLocation(); Fx->Say(TEXT("StealIn"), P, 1.f); Fx->Swirl(PalFoe, P, 150, 14, -50, 50, .34f, 12, 1.2f, 12); Fx->Bloom(PalFire, P + Up*15., 170, .35f, 11, 9, .4f, .9f); Fx->Lamp(P, PalFoe, 60, .3f, 900); H->Skin(PalFoe, .95f, .18f); H->Ln.Drain = -1.f; H->Ln.Beat = 1.f; H->KickCam(-24.f); });
}

// ---------------------------------------------------------------- gathering
void AHeroMagic::BoonWind(FCaster& C)
{
	AHeroCharacter* H = C.H; const FSpell& S = Spell(C.Cast); const FVector P = H->GetActorLocation(), F = Flat(H->GetControlRotation().Vector()), Ft = Floor(P); auto Sw = [&](uint8 Pal, uint8 Where, float R0, float R1, float H0, float H1, int32 N, float Tn, float Wd) { FFxSwirl& s = Fx->Swirl(Pal, P, R0, R1, H0, H1, S.Wind*1.08f, N, Tn, Wd); s.On = H; s.Where = Where; s.Len = .62f; };
	switch (C.Cast)
	{
	case CSmoke: Sw(PalAsh, 3, 210, 12, -70, 0, 10, .9f, 20); Fx->Dust(Ft + F*40., 260, 12, -520, 80, PalAsh, .5f, 30); break;
	case CSanc: Sw(PalSea, 1, 260, 12, -240, 0, 14, 1.3f, 13); break;
	case CMend: Sw(PalGold, 1, 60, 10, -20, 10, 8, 3.2f, 4); break;
	case CLight: Sw(PalLight, 1, 240, 14, 320, 0, 12, .8f, 15); break;
	case CRenew: Fx->Dust(Ft, 50, 8, 420, 70, PalSand, .9f, 60); break;
	case CSteal: Sw(PalFoe, 3, 170, 8, -30, 20, 9, 1.6f, 9); break;
	case CWall: Sw(PalStone, 4, 300, 90, 2, 40, 9, .7f, 15); Fx->Mark(GCrack, PalFire, P + F*240., 260, 1.6f, .5f); Fx->Dust(Ft + F*200., 160, 10, 60, 90, PalSand, 1.f, 150); break;
	case CBronze: break; case CMirror: Sw(PalLight, 6, 160, 30, -60, 60, 9, .7f, 10); break;
	case CPrints: Fx->Dust(Ft + F*60., 90, 9, 260, 60, PalSand, .8f, 40); Sw(PalGold, 4, 40, 230, 2, 6, 7, .8f, 6); break;
	case CEye: { Sw(PalSea, 5, 200, 12, -190, 10, 12, 1.4f, 9); const int32 b = Fx->Solid(Eye, PalGold, H->Spot(5) + Up*50., FVector(.02f), 99, 3); C.Got.Add(b); break; }
	case CCry: Sw(PalFire, 0, 330, 20, -60, 20, 12, .5f, 15); break; case CBorrow: Sw(PalBlue, 5, 130, 8, -40, -30, 9, 1.8f, 6); break; case CCage: Sw(PalGold, 3, 160, 10, -20, 0, 9, 1.f, 10); break;
	case CFlip: Sw(PalBlue, 1, 120, 200, -60, 60, 9, -1.4f, 9); break; case CStill: Sw(PalBlue, 3, 420, 6, -30, 30, 14, .3f, 8); break;
	default: break;
	}
}
void AHeroMagic::BoonWinding(FCaster& C, float Dt, float t, bool bTick)
{
	AHeroCharacter* H = C.H; const FVector P = H->GetActorLocation(), F = Flat(H->GetControlRotation().Vector()), Sd = Up ^ F, Ft = Floor(P);
	switch (C.Cast)
	{
	case CSmoke: if (bTick) { FFxBit& b = Fx->Bit(2, PalAsh, H->Spot(3) + R.VRand()*30., -F*60. + Up*40., .5f, 20 + 40*t, 60 + 80*t); b.Fade = .3f; } break;
	case CMend:
	{
		// thread wound on the spear like on a spindle, tighter with every turn
		const FVector S1 = H->Spot(1), Ax = (S1 - H->Spot(2)).GetSafeNormal(); FVector X = (Ax ^ Up).GetSafeNormal(1e-3, Sd), Y = Ax ^ X; TArray<FVector> Q; for (int i = 0; i <= 60; i++) { const float s = i/60.f, a = s*(20.f + 26.f*t) - C.T*21.f; Q.Add(S1 - Ax*(8.f + 52.f*s) + (X*FMath::Cos(a) + Y*FMath::Sin(a))*(4.f + 13.f*FMath::Sin(s*PI)*(1.3f - .7f*t))); } const FVector L = H->Spot(3); Q.Insert(FMath::Lerp(L, Q[0], .5) - Up*5., 0); Q.Insert(L, 0); Fx->Rope(Q, 2.4f, PalGold, Clock*14.f); break;
	}
	case CLight: if (bTick) { Fx->Sparks(H->Spot(1) + R.VRand()*40., Up, 2, 60, 40, PalLight, 1.3f, .6f); Fx->Lamp(H->Spot(1), PalLight, 10 + 40*t, .1f, 900); } break;
	case CRenew: if (C.T > .26f && !C.bShot) { C.bShot = true; const FVector S = Ft + F*46. + Sd*24.; Fx->Mark(GCrack, PalGold, S, 210, 4.f, .07f); Fx->Mark(GWave, PalSand, S, 260, .4f); Fx->Dust(S, 24, 9, 520, 90, PalSand, 1.f, 90); Fx->Sparks(S, Up, 16, 700, 240, PalGold, 1.2f, .5f); Fx->Shake(S, .25f, 1100); } break;
	case CSteal: if (bTick) Fx->Sparks(H->Spot(3), Up, 2, 160, 90, PalFoe, 1.2f, .35f); break;
	case CWall: if (bTick) { H->Shiver = .5f*t; Fx->Dust(Ft + F*(200. + 200.*R.FRand()) + Sd*R.FRandRange(-220.f, 220.f), 20, 1, 60, 60, PalSand, .7f, 160); } break;
	case CBronze: for (int i = 0; i < 2; i++) if (C.T > (i ? .42f : .14f) && C.N <= i) { C.N = i + 1; const FVector S = H->Spot(6); Fx->Sparks(S, F + Up*.4, 26 + 14*i, 900, 420, PalGold, 1.4f, .5f); Fx->Bloom(PalGold, S, 150 + 60*i, .26f, 10, 10, .1f, .8f, F); Fx->Lamp(S + F*30., PalFire, 60, .16f, 900); Fx->Shake(S, .18f, 900); H->KickCam(-12.f - 8.f*i); } break;
	case CPrints: if (bTick) Fx->Sparks(Ft + F*70. + R.VRand()*30., Up, 1, 90, 40, PalGold, 1.f, .4f); break;
	case CEye: if (C.Got.Num()) { FFxSolid& B = Fx->At(C.Got[0]); B.P = H->Spot(5) + Up*(30. + 60.*t); B.S0 = B.S1 = FVector(.75f*Out(t, 2.f)); B.Q = FQuat(Up, C.T*14.f*(1.f - t))*FRotator(0, H->GetControlRotation().Yaw, 0).Quaternion(); } break;
	case CCage: if (bTick) Fx->Sparks(H->Spot(3) + R.VRand()*40., -F, 2, 120, 40, PalGold, 1.f, .3f); break;
	case CFlip:
	{
		// where it will happen, the sand has already begun to fall upward
		const FAimAt Aa = Aim(H, 2600, 170); const FVector Q = Aa.Who ? Floor(Aa.Who->GetActorLocation() + Aa.Who->GetVelocity()*.25) : Aim(H, 2600, 0, true).P; C.Spot = C.T < .55f ? Q : C.Spot; for (C.Next2 -= Dt; C.Next2 <= 0; C.Next2 += .012f) { const FVector S = Floor(C.Spot) + Ring(R.FRand()*6.28f)*600.*FMath::Sqrt(R.FRand()); FFxBit& b = Fx->Bit(0, R.FRand() < .3f ? PalBlue : PalSand, S, Up*(60. + 520.*t*t), .9f, R.FRandRange(3.f, 8.f), 1); b.Lift = 240; b.Drag = .2f; } if (C.T > .2f && !C.bShot) { C.bShot = true; for (AHeroCharacter* O : All) if (O && O->Team != H->Team && FVector::Dist2D(O->GetActorLocation(), C.Spot) < 720) if (AHeroHUD* U = Screen(O)) U->Warn(true, .8f); } break;
	}
	case CStill: if (bTick) for (int i = 0; i < 3; i++) { const FVector O = R.VRand()*R.FRandRange(260.f, 520.f); FFxBit& b = Fx->Bit(0, PalSand, H->Spot(3) + O, -O*2.2, .42f, 5, 1); b.Drag = 0; b.Lift = 0; } break;
	default: break;
	}
}

// ---------------------------------------------------------------- letting go
void AHeroMagic::BoonGo(FCaster& C)
{
	AHeroCharacter* H = C.H; const FVector P = H->GetActorLocation(), F = Flat(H->GetControlRotation().Vector()), Sd = Up ^ F, Ft = Floor(P); const uint8 Tm = H->Team; H->ActGo = 0; C.Next = C.Next2 = 0; C.N = 0; C.bShot = false; auto Pick = [&](AHeroCharacter* W) { if (!H->Far()) { H->TetherWho = W; H->Tell(DRope, 0, FVector::ZeroVector, W); } };
	switch (C.Cast)
	{
	case CSmoke: C.Loop = Fx->Say(TEXT("AshGo"), P, 1.f, 1.f, H->GetRootComponent()); H->KickCam(-24); break;
	case CSanc:
	{
		React(KOrder, H, P, 420); FZone& Z = Zone(CSanc, H, P, 420, 6.4f); Z.Hp = 2; C.Zn = Z.Id; Z.Body = Fx->Shell(Ball, PalSea, P, FVector(.1f), FVector(.1f), 99, 1.f); Fx->At(Z.Body).Mode = 3; Fx->At(Z.Body).Life = 99; Fx->Mark(GSun, PalSea, Ft, 480, .8f); Fx->Mark(GWave, PalSea, Ft, 820, .7f); Fx->Mark(GWave, PalSand, Ft, 1000, .8f); Fx->Bloom(PalSea, Ft + Up*10., 560, .6f, 18, 20, 1.1f, .9f); Fx->Dust(Ft, 330, 24, 900, 120, PalSand, 1.3f, 40); Fx->Lamp(P, PalSea, 130, .6f, 1500); Fx->Shake(P, .4f, 1600); Fx->Say(TEXT("SancGo"), P, 1.f); H->Shock(P, .7f);
		// whoever stands on its edge when it opens is shoved out of it
		Near(P, 430, Tm, [&](AHeroCharacter* O) { FHeroHit Q; Q.Damage = 0; Q.From = P; Q.Push = Flat(O->GetActorLocation() - P)*900. + Up*260.; Q.bNoBlock = true; Q.bCast = false; Q.Cast = CSanc; Q.By = H; Q.Pal = PalSea; Strike(O, Q); }); break;
	}
	case CMend: Pick(Mate(H, 2500)); if (H->Here() && !H->TetherWho) { if (AHeroHUD* U = Screen(H)) { U->Refund(CMend); U->Tell(TEXT("Nobody on your side to mend")); } C.T = 99; break; } C.Loop = Fx->Say(TEXT("MendGo"), P, .9f, 1.f, H->GetRootComponent()); break;
	case CLight: C.Loop = Fx->Say(TEXT("LightGo"), P, 1.f, 1.f, H->GetRootComponent()); Fx->Bloom(PalLight, H->Spot(1), 260, .5f, 12, 14, -.4f, .5f); break;
	case CRenew: C.Loop = Fx->Say(TEXT("RenewGo"), P, 1.f, 1.f, H->GetRootComponent()); Fx->Mark(GSun, PalGold, Ft, 190, 2.3f); break;
	case CSteal: { const FVector T = H->Spot(3); const FAimAt A = Aim(H, 3000, 60); const FVector D = (A.P - T).GetSafeNormal(); FShot& S = Shoot(CSteal, H, T, D*3100., 30, 14, .80f); S.X = (Up ^ D).GetSafeNormal(); S.Trail = Fx->Trail(PalFoe, 1.1f, .30f, 9, T, D); S.Trail2 = Fx->Trail(PalFire, .6f, .30f, 9, T, D); Fx->Bloom(PalFoe, T, 190, .3f, 12, 12, .1f, 1.2f, D, .7f); Fx->Sparks(T, D, 20, 1300, 300, PalFoe, 1.2f, .4f); Fx->Say(TEXT("StealGo"), T, 1.f); H->KickCam(-28); break; }
	case CWall: C.From = Ft + F*430.; C.Len = H->GetControlRotation().Yaw; C.Dirs = { Sd }; C.Pts = { C.From, C.From }; H->KickCam(-34); break;
	case CBronze: { H->Bronze = 8.f; H->BronzeHp = 3; FZone& Z = Zone(CBronze, H, P, 60, 8.4f); if (!H->Ru().Air()) Z.Body = Fx->Solid(Plate, PalGold, P, FVector(1.f), 99, 3); if (Z.Body >= 0 && Fx->At(Z.Body).M) Fx->At(Z.Body).M->SetScalarParameterValue(TEXT("T"), 1.f); const FVector S = H->Spot(6); Fx->Swirl(PalFire, S, 130, 24, -90, 60, .6f, 11, 1.1f, 14).On = nullptr; Fx->Bloom(PalGold, S, 260, .5f, 14, 14, -.6f, .4f); Fx->Sparks(S, -Up, 34, 420, 300, PalFire, 1.6f, .9f); Fx->Lamp(S, PalFire, 90, .6f, 1100); Fx->Say(TEXT("BronzeGo"), P, 1.f, 1.f, H->GetRootComponent()); H->Skin(PalGold, .9f, .35f); break; }
	case CMirror: { const int32 b = Fx->Solid(Ghost, PalLight, P + F*90., FVector(2.f), 99, 3); C.Got.Add(b); Fx->Say(TEXT("MirrorGo"), P, 1.f); Fx->Bloom(PalLight, P + F*90. + Up*10., 240, .4f, 14, 10, 1.f, .4f, F); Fx->Sparks(P + F*80., Up, 26, 700, 260, PalLight, 1.2f, .5f); break; }
	case CPrints:
	{
		Fx->Say(TEXT("PrintGo"), P, 1.f); FZone& Z = Zone(CPrints, H, P, 6000, 8.f); (void)Z; Fx->Mark(GWave, PalGold, Ft, 1500, 1.1f); Fx->Dust(Ft + F*80., 60, 14, 1500, 70, PalSand, 1.2f, 20); if (Side(Tm)) break;
		int32 n = 0; for (auto& K : Feet) if (K.Key.IsValid() && K.Key->Team != Tm && FVector::Dist2D(K.Key->GetActorLocation(), P) < 6000) { const TArray<FFoot>& L = K.Value; n++; for (int i = 0; i < L.Num(); i++) { const FFoot q = L[i]; const float Old = Clock - q.T; After(.08f + i*.026f, [this, q, Old] { const int32 m = Fx->Mark(GFoot, PalGold, q.P, 38, FMath::Max(1.2f, 8.4f - Old*.45f), .08f); if (FFxMark* M = Fx->MarkAt(m)) M->Yaw = FMath::DegreesToRadians(q.Yaw); }); } } if (!n) if (AHeroHUD* U = Screen(H)) U->Tell(TEXT("No fresh tracks")); break;
	}
	case CEye: C.Spot = H->Spot(5) + Up*90.; C.Loop = Fx->Say(TEXT("EyeGo"), P, 1.f, 1.f, H->GetRootComponent()); C.N = Fx->Trail(PalSea, .95f, .55f, 9, C.Spot, F); Fx->Bloom(PalSea, C.Spot, 240, .5f, 14, 12, .3f, 1.4f); Fx->Mark(GWave, PalSand, Ft, 330, .5f); break;
	case CCry:
	{
		Fx->Say(TEXT("CryGo"), P, 1.f); H->Echo(1.f); H->Shock(P, 1.f); H->Rush = .8f; H->KickCam(-50); H->Yell = .8f; Fx->Shake(P, .55f, 2600); for (int i = 0; i < 4; i++) After(i*.11f, [this, Ft, i] { Fx->Mark(GWave, i%2 ? PalSand : PalFire, Ft, 3800.f - 500.f*i, 1.05f); Fx->Dust(Ft, 200.f + 260.f*i, 16, 1900, 130, PalSand, 1.4f, 30); }); Fx->Shell(Ball, PalSand, P, FVector(.5f), FVector(20.f, 20.f, 9.f), .55f); Fx->Bloom(PalFire, P + Up*50., 420, .5f, 16, 16, .1f, .5f, F, .7f); React(KCry, H, Ft, 2400);
		for (AHeroCharacter* O : All) if (O && O->Team != Tm && !O->bDown) { const float d = float(FVector::Dist(O->GetActorLocation(), P)); if (d > 3800) continue; After(.05f + d/5200.f, [this, O, H] { if (!IsValid(O) || !IsValid(H) || O->bDown) return; O->Seen = 4.f; const FVector q = O->GetActorLocation(); Fx->Say(TEXT("EyeFind"), q, .9f, .8f); Fx->Sparks(q, Flat(q - H->GetActorLocation()), 16, 500, 160, PalFire, 1.f, .5f); O->Echo(.8f); { FHeroHit Q; Q.Damage = 0; Q.From = H->GetActorLocation(); Q.bNoBlock = true; Q.bCast = false; Q.Cast = CCry; Q.By = H; Q.Pal = PalFire; Q.Push = Flat(q - Q.From)*260.; Strike(O, Q); } }); } break;
	}
	case CBorrow: { AHeroCharacter* W = Aim(H, 7000, 500).Who; if (!W) { float Bd = 1e9f; for (AHeroCharacter* O : All) if (O && O->Team != Tm && !O->bDown) { const float d = float(FVector::Dist(O->GetActorLocation(), P)); if (d < Bd) { Bd = d; W = O; } } } Pick(W); if (H->Here() && !W) { if (AHeroHUD* U = Screen(H)) U->Refund(CBorrow); C.T = 99; break; } H->Ln.Blink = 1.f; if (H->Here()) C.Loop = Fx->Say(TEXT("BorrowGo"), P, 1.f, 1.f, H->GetRootComponent()); Fx->Bloom(PalBlue, H->Spot(5) - Up*30., 130, .4f, 9, 7, .2f, 1.4f); break; }
	case CCage: Pick(Aim(H, 2300, 170).Who); if (H->Here() && !H->TetherWho) { if (AHeroHUD* U = Screen(H)) U->Refund(CCage); Fx->Say(TEXT("Clash"), H->Spot(3), .5f, 1.2f); C.T = 99; break; } H->KickCam(-30); break;
	case CFlip:
	{
		const FVector Q = Floor(C.Spot); React(KUp, H, Q, 600); FZone& Z = Zone(CFlip, H, Q, 600, 1.95f); Z.Body = -1; Fx->Say(TEXT("FlipGo"), Q, 1.f); Fx->Mark(GCrack, PalBlue, Q, 760, 4.f, .3f); Fx->Mark(GWave, PalSand, Q, 700, .6f); Fx->Dust(Q, 420, 26, 200, 170, PalSand, 1.6f, 900); Fx->Swirl(PalBlue, Q, 560, 420, 0, 1050, 1.5f, 11, -.9f, 24).Len = .5f; Fx->Shake(Q, .5f, 2600); for (int i = 0; i < 16; i++) { const FVector O = Ring(i*2.4f)*600.*FMath::Sqrt((i + .5f)/16.f); const int32 k = Fx->Solid(i%5 < 2 ? Slab1 + i%3 : i%3, PalStone, Q + O - Up*30., FVector(R.FRandRange(.25f, .85f)), 99, 3); Z.Got.Add(k); } H->KickCam(-20); break;
	}
	case CStill: { React(KStill, H, P, 1600); FZone& Z = Zone(CStill, H, P, 1600, 3.3f); C.Zn = Z.Id; Fx->Say(TEXT("StillGo"), P, 1.f, 1.f, H->GetRootComponent()); Fx->Mark(GWave, PalBlue, Ft, 1900, .5f); Fx->Shell(Ball, PalBlue, P, FVector(16.5f), FVector(15.f), .35f); break; }
	default: break;
	}
}

// ---------------------------------------------------------------- while it lasts
bool AHeroMagic::BoonHold(FCaster& C, float Dt)
{
	AHeroCharacter* H = C.H; const FVector P = H->GetActorLocation(), Look = H->GetControlRotation().Vector(), F = Flat(Look), Sd = Up ^ F, Ft = Floor(P); const uint8 Tm = H->Team; const FSpell& Sp = Spell(C.Cast);
	switch (C.Cast)
	{
	case CSmoke:
	{
		// a breath of ash, laid down wherever he sweeps his hand
		const float Rch = 420.f + 1900.f*Sm(0.f, .95f, C.T); const FVector T = H->Spot(3); for (C.Next2 -= Dt; C.Next2 <= 0; C.Next2 += .014f) { const float s = R.FRand(); FFxBit& b = Fx->Bit(2, PalAsh, T + F*30. + R.VRand()*16., F*(900. + 1500.*s) + R.VRand()*(110. + 130.*s) + Up*60., R.FRandRange(.55f, 1.f), 30, 210 + 130*s); b.Drag = 1.1f; b.Lift = 20; b.Fade = .4f; b.Var = R.RandRange(0, 1); b.F0 = R.FRandRange(4.f, 14.f); b.F1 = b.F0 + 12; }
		if ((C.Next -= Dt) <= 0) { C.Next = .115f; const FVector Q = Floor(P + F*Rch); if (Q.Size2D() < Wall - 80.) { FZone& Z = Zone(CSmoke, H, Q, 340.f, 9.f - C.T*.4f); (void)Z; Fx->Dust(Q, 70, 10, 700, 230, PalAsh, 1.7f, 160); Fx->Shake(Q, .08f, 700); } } H->Shiver = .2f; break;
	}
	case CSanc: { FZone* Z = ZoneOf(C.Zn); if (!Z || Z->bPop) return true; if (Z->V.IsNearlyZero(4.)) Z->P = P; if (Spent(C, 6.f)) return true; return false; }
	case CMend:
	{
		AHeroCharacter* W = H->TetherWho; if (!W || !IsValid(W) || W->bDown || FVector::Dist(W->GetActorLocation(), P) > 2800 || (C.T > .3f && ((W->GetActorLocation() - P).GetSafeNormal()|Look) < .05f)) return C.T > .35f || H->Owns(); C.Prey = W; const FVector A = H->Spot(1), B = W->GetActorLocation() + Up*14.; const float Pu = FMath::Frac(C.T/.5f), Tight = Out(Pu*1.6f, 2.f), In = Out(C.T/.22f, 2.f), Ln_ = float(FVector::Dist(A, B)); const FVector X = (Up ^ (B - A)).GetSafeNormal(), Y = (B - A).GetSafeNormal() ^ X;
		for (int r = 0; r < 3; r++) { TArray<FVector> Q; for (int i = 0; i <= 40; i++) { const float s = i/40.f*In, a = s*Ln_*.012f + r*2.094f - Clock*8.f, Rr = (3.f + 15.f*(1.f - Tight))*FMath::Sin(s*PI); Q.Add(FMath::Lerp(A, B, s) - Up*FMath::Sin(s*PI)*Ln_*.10f*(1.f - Tight) + (X*FMath::Cos(a) + Y*FMath::Sin(a))*Rr); } if (r == 0 && In > .98f) { const float a0 = FMath::Atan2(float(A.Y - B.Y), float(A.X - B.X)), Rw = FMath::Lerp(62.f, 31.f, Tight); for (int i = 1; i <= 64; i++) { const float s = i/64.f, a = a0 + s*6.283f*(3.f + C.T) + C.T*1.5f*s; Q.Add(B + FVector(FMath::Cos(a)*Rw, FMath::Sin(a)*Rw, -34.f + 72.f*s)); } } Fx->Rope(Q, r ? 1.9f : 3.1f, r == 1 ? PalLight : PalGold, Clock*(r ? -11.f : 13.f)); }
		if (C.T > .30f + C.N*.5f && C.N < 6) { C.N++; Heal(H, W, 9.f); Fx->Say(TEXT("MendPulse"), B, 1.f, .94f + .035f*C.N); Fx->Swirl(PalGold, B, 96, 20, -30, 30, .28f, 8, 1.4f, 6); Fx->Bloom(PalLight, B, 90, .3f, 8, 5, .5f, .6f); Fx->Sparks(B, Up, 9, 220, 160, PalGold, 1.f, .6f); Fx->Lamp(B, PalGold, 30, .25f, 600); W->Skin(PalGold, .62f, .14f); W->Ln.Beat = H->Ln.Beat = 1.f; }
		if (C.N >= 6 && C.T > 3.f) { Fx->Say(TEXT("MendEnd"), B, 1.f); Fx->Bloom(PalGold, B, 230, .5f, 14, 9, .5f, 1.5f); Fx->Mark(GSun, PalGold, B, 170, .7f); Fx->Sparks(B, Up, 30, 420, 320, PalLight, 1.2f, .8f); W->Skin(PalLight, 1.f, .2f); return true; } return false;
	}
	case CLight:
	{
		// honey-slow light runs off the point of the spear and along the floor
		const FVector S = H->Spot(1), G0 = Floor(S + F*26.); const float Dy = 1.f - Sm(3.2f, 3.6f, C.T), Rr = 1500.f*Out(C.T/1.1f, 2.f); for (int r = 0; r < 13; r++) { TArray<FVector> Q; TArray<float> W; const float a0 = r*.483f + .21f*FMath::Sin(r*7.3f), Lr = Rr*(.55f + .45f*FMath::Frac(r*.618f)); for (int i = 0; i <= 18; i++) { const float s = i/18.f, a = a0 + .55f*s*FMath::Sin(r*2.1f + s*3.1f) + .10f*FMath::Sin(s*9.f + r - Clock*1.4f); Q.Add(G0 + Ring(a)*Lr*s + Up*(5. + 2.*FMath::Sin(s*14.f - Clock*7.f + r))); W.Add((15.f*(1.f - s)*(1.f - s) + 2.2f)*Dy*(.75f + .25f*FMath::Sin(s*11.f - Clock*9.f + r*1.7f))*FMath::Min(1.f, (1.f - s)*7.f)); } Fx->Line(Q, W, r%3 ? PalLight : PalGold, r%3 ? .9f : .55f, .25f + .03f*r); } for (int r = 0; r < 7; r++) { TArray<FVector> Q; TArray<float> W; const float o = r*.9f; for (int i = 0; i <= 16; i++) { const float s = i/16.f; Q.Add(FMath::Lerp(S, G0, FMath::Pow(s, 1.7f)) + F*26.*FMath::Sin(s*1.57f) + (Sd*FMath::Sin(o*2.f + s*4.f - Clock*5.f) + F*FMath::Cos(o*3.f + s*3.f - Clock*4.f))*(4.f + 17.f*s)); W.Add((r < 3 ? 10.f : 2.4f)*(1.f - .3f*s)*Dy*FMath::Min(1.f, s*6.f + .3f)); } Fx->Line(Q, W, r%2 ? PalLight : PalGold, r < 3 ? .5f : 1.f, .2f + .05f*r); }
		for (C.Next2 -= Dt; C.Next2 <= 0; C.Next2 += .020f) { const FVector O = Ring(R.FRand()*6.28f); if (R.FRand() < .35f) { FFxBit& b = Fx->Bit(0, PalLight, G0 + O*20. + Up*10., O*R.FRandRange(500.f, 1500.f), R.FRandRange(.7f, 1.2f), R.FRandRange(4.f, 9.f), 1); b.Drag = 1.2f; b.Lift = 0; } if (R.FRand() < .6f) { const FVector q = Ft + Ring(R.FRand()*6.28f)*Rr*FMath::Sqrt(R.FRand()); FFxBit& m = Fx->Bit(0, PalLight, q + Up*6., Up*R.FRandRange(60.f, 190.f), 1.4f, R.FRandRange(3.f, 6.f), 1); m.Lift = 30; m.Drag = .3f; } }
		if ((C.Next -= Dt) <= 0) { C.Next = .25f; C.N++; if (C.N%3 == 1) { Fx->Mark(GWave, PalLight, G0, 1700, 1.5f); Fx->Mark(GSun, PalLight, G0, 260, 1.f); } React(KLight, H, P, Rr); Fx->Lamp(G0 + Up*50., PalLight, 60, .4f, 1500); for (AHeroCharacter* O : TArray<AHeroCharacter*>(All)) if (O && O->Team == Tm && !O->bDown && FVector::Dist2D(O->GetActorLocation(), P) < Rr) { Heal(H, O, (O == H ? 5.f : 9.f)*.25f); const FVector q = O->GetActorLocation(); Fx->Sparks(q - Up*60., Up, 4, 260, 70, PalLight, 1.f, .8f); if (C.N%2) { FFxSwirl& w = Fx->Swirl(PalLight, q, 46, 30, -80, 70, .8f, 4, .8f, 5); w.On = O; } O->Skin(PalLight, .35f, .26f); } } break;
	}
	case CRenew:
	{
		static const float Bt[4] = { .10f, .68f, 1.22f, 1.72f }, Am[4] = { 4.f, 7.f, 12.f, 22.f }; const float u = C.T/2.2f; for (int r = 0; r < 4; r++) { TArray<FVector> Q; TArray<float> W; const float Hi = 20.f + 190.f*Sm(0.f, 1.f, u); for (int i = 0; i <= 34; i++) { const float s = i/34.f, a = s*8.5f + r*1.571f - Clock*(3.f + 5.f*u), Rr = FMath::Lerp(62.f, 26.f, s)*(1.f + .10f*H->Ln.Beat); Q.Add(Ft + Ring(a)*Rr + Up*(4.f + Hi*s)); W.Add((r%2 ? 2.2f : 7.f)*FMath::Sin(PI*FMath::Min(s*.95f + .05f, 1.f))*(.5f + .8f*u)); } Fx->Line(Q, W, r%2 ? PalLight : PalGold, r%2 ? 1.f : .5f, .22f); }
		if (C.N < 4 && C.T > Bt[C.N]) { const int32 k = C.N++; Heal(H, H, Am[k]); H->Ln.Beat = 1.f; H->Skin(PalGold, .35f + .2f*k, .16f); Fx->Swirl(PalGold, Ft, 210 + 40*k, 30, 2, 60 + 40*k, .5f, 7 + 2*k, .8f, 8 + 2*k); Fx->Mark(GWave, PalGold, Ft, 180 + 70*k, .5f); Fx->Lamp(P, PalGold, 24 + 22*k, .35f, 800); Fx->Shake(P, .06f + .04f*k, 600); }
		if (C.T >= 2.2f) { Fx->Say(TEXT("RenewEnd"), P, 1.f); Fx->Shell(Ball, PalGold, P, FVector(.2f), FVector(2.4f), .4f); Fx->Bloom(PalLight, P, 300, .6f, 16, 14, 1.1f, .6f); Fx->Sparks(P, Up, 50, 900, 300, PalLight, 1.5f, 1.f); H->Skin(PalLight, 1.2f, .22f); H->Flash(FLinearColor(1.f, .86f, .5f), .22f); return true; } return false;
	}
	case CSteal: break;
	case CWall:
	{
		// eight slabs, outward from the middle; turn while they rise and the wall turns with you
		const float Dy = FMath::Clamp(FMath::FindDeltaAngleDegrees(C.Len, H->GetControlRotation().Yaw)*1.4f, -80.f, 80.f); while (C.N < 8 && C.T > C.N*.088f) { const int32 i = C.N++; if (i == 0) { Raise(H, C.From, F, 0); continue; } const bool bR = i%2 == 1; FVector& E = C.Pts[bR ? 0 : 1]; const FVector D = FRotator(0, bR ? Dy : Dy, 0).RotateVector(C.Dirs[0])*(bR ? 1. : -1.); E += D*140.; Raise(H, E, D ^ Up, i); H->KickCam(-6.f); } H->Shiver = .4f*(1.f - C.T); return C.T > .95f;
	}
	case CBronze: break;
	case CMirror:
	{
		if (C.Got.Num()) { FFxSolid& B = Fx->At(C.Got[0]); const float o = Out(C.T/.16f, 2.4f)*(1.f - Sm(2.3f, 2.5f, C.T)); B.P = P + F*(92.f + 3.f*FMath::Sin(Clock*5.f)) - Up*(105.f*o); B.Q = FRotationMatrix::MakeFromYZ(F, Up).ToQuat(); B.S0 = B.S1 = FVector(2.05f*o, 1.2f, 2.05f*o); if (B.M) { B.M->SetScalarParameterValue(TEXT("T"), 1.f - o); B.M->SetScalarParameterValue(TEXT("Gain"), 1.f + .8f*FMath::Exp(-C.T*7.f)); } } if ((C.Next -= Dt) <= 0) { C.Next = .12f; Fx->Sparks(P + F*95. + Sd*R.FRandRange(-60.f, 60.f) + Up*R.FRandRange(-80.f, 90.f), Up, 1, 120, 30, PalLight, 1.f, .5f); } if (C.T > 50.f) return true; if (Spent(C, 2.5f)) { Fx->Say(TEXT("MirrorDust"), P, .7f); return true; } return false;
	}
	case CEye:
	{
		// his eye leaves him. He steers it; one click and it stays where it is
		if (H->Far()) { if (!H->FarMark.IsZero()) C.Spot = H->FarMark; } else { FVector Q = C.Spot + Look*(900.f + 1700.f*Sm(0.f, .5f, C.T))*Dt; Q.Z = FMath::Clamp(Q.Z, G(Q) + 420., G(Q) + 1700.); if (C.T < .5f) Q.Z = FMath::Max(Q.Z, C.Spot.Z + 900.*Dt); if (Q.Size2D() > Wall - 300) { const FVector g = Q.GetSafeNormal2D()*(Wall - 300); Q = FVector(g.X, g.Y, Q.Z); } C.Spot = Q; } if (C.Got.Num()) { FFxSolid& B = Fx->At(C.Got[0]); B.P = C.Spot; B.S0 = B.S1 = FVector(.95f); B.Q = FRotator(H->GetControlRotation().Pitch*.5f, H->GetControlRotation().Yaw, FMath::Sin(C.T*6.f)*10.f).Quaternion(); } Fx->Follow(C.N, C.Spot); if ((C.Next -= Dt) <= 0) { C.Next = .05f; Fx->Sparks(C.Spot, -Look, 1, 200, 60, PalSea, 1.f, .5f); } for (AHeroCharacter* O : All) if (O && O->Team != H->Team && !O->bDown && FVector::Dist2D(O->GetActorLocation(), C.Spot) < 1500 && !InZone(CSmoke, O->GetActorLocation(), -1, -90.f)) { if (O->Seen <= 0) Fx->Say(TEXT("EyeFind"), O->GetActorLocation(), .9f); O->Seen = FMath::Max(O->Seen, .8f); }
		if (!Spent(C, 2.4f)) return false; const FVector S = C.Spot; const int32 B = C.Got.Num() ? C.Got[0] : -1; C.Got.Reset(); Fx->End(C.N); FZone& Z = Zone(CEye, H, S, 1500, 6.f); Z.Body = B; Z.D = F; Fx->Say(TEXT("EyeStop"), S, 1.f); Fx->Bloom(PalSea, S, 420, .6f, 16, 16, .1f, 1.5f); Fx->Mark(GWave, PalSea, S, 1700, .8f); Fx->Lamp(S, PalSea, 160, .7f, 2600); H->Ln.Blink = .7f; return true;
	}
	case CCry: break;
	case CBorrow: { AHeroCharacter* W = H->TetherWho; C.Prey = W; if (!W || W->bDown) return true; if (C.T < .1f && W->Here()) W->Ln.Blink = .5f; if (C.T > .3f && H->SinceHurt < .1f) return true; return Spent(C, 4.f); }
	case CCage:
	{
		AHeroCharacter* W = H->TetherWho; if (!C.Prey) { if (W && !C.bShot && C.T > .05f) { C.bShot = true; FHeroHit Q; Q.Damage = 3; Q.From = H->Spot(3); Q.Cast = CCage; Q.By = H; Q.Pal = PalGold; if (Strike(W, Q) == 2) { C.Prey = W; W->Held_ = true; W->CageT = 3.f; if (!W->Far()) { W->GetCharacterMovement()->StopMovementImmediately(); W->GetCharacterMovement()->SetMovementMode(MOVE_Flying); } const FVector q = W->GetActorLocation(); FZone& Z = Zone(CCage, H, q, 100, 9.f); C.Zn = Z.Id; for (int i = 0; i < 6; i++) Z.Got.Add(Fx->Solid(BowLimb, PalGold, q, FVector(.01f), 99, 3)); Fx->Say(TEXT("CageGo"), q, 1.f); Fx->Say(TEXT("CageHold"), q, .9f, 1.f, W->GetRootComponent(), .3f); Fx->Mark(GCrack, PalGold, q, 260, 3.6f, .06f); Fx->Mark(GWave, PalSand, q, 360, .5f); Fx->Dust(Floor(q), 90, 16, 700, 120, PalSand, 1.3f, 60); Fx->Bloom(PalGold, q, 260, .4f, 16, 13, .1f, 1.f); Fx->Shake(q, .45f, 1700); W->Ln.Press = 1.f; W->Shock(q, .9f); C.T = 0; } } if (!C.Prey) return C.T > .30f; }
		W = C.Prey; if (!W || W->bDown) return true; if (!W->Far()) W->GetCharacterMovement()->Velocity = FVector::ZeroVector; W->CageT = FMath::Max(W->CageT, .1f); W->Held_ = true; { TArray<FVector> Q; const FVector A = H->Spot(3), B = W->GetActorLocation() + Up*60.; for (int i = 0; i <= 24; i++) { const float s = i/24.f; Q.Add(FMath::Lerp(A, B, s) - Up*FMath::Sin(s*PI)*18.); } Fx->Rope(Q, 2.2f, PalGold, Clock*4.f); } H->Shiver = .5f; if (C.T > .25f && H->SinceHurt < C.T - .15f) return true; return Spent(C, 3.f);
	}
	case CFlip: break;
	case CStill:
	{
		if (C.bShot) return true; FZone* Z = ZoneOf(C.Zn); if (!Z || Z->bPop) return true; Z->P = P; H->Shiver = .12f; if (C.bClick) { C.bClick = false; if (C.N < 8 && C.T > C.Next2) { C.N++; C.Next2 = C.T + .13f; const FVector S0 = H->Spot(3), D = (Aim(H, 6000, 0).P - S0).GetSafeNormal(); FShot& S = Shoot(CBolt, H, S0, (D + R.VRand()*.35).GetSafeNormal()*1700., 18, 3.f, 4.f); S.X = (Up ^ D).GetSafeNormal(); S.Beat = 0; S.Trail = Fx->Trail(Side(Tm) ? PalFoe : PalGold, .6f, .3f, 7, S0, D); Fx->Say(TEXT("StillAdd"), S0, .8f, .9f + .06f*C.N); } }
		if (C.bRight || C.T > 3.f) { if (!C.bRight) H->Tell(DClick, 1); Loose(C); return true; } return false;
	}
	default: break;
	}
	return C.T >= Sp.Hold;
}
/** everything that hung in the air goes where he looks */
void AHeroMagic::Loose(FCaster& C)
{
	AHeroCharacter* H = C.H; const FVector P = H->GetActorLocation(); const FAimAt A = Aim(H, 7000, 60); const FVector To = A.Who ? A.Who->GetActorLocation() : A.P; int32 n = 0; for (FShot& S : Shots) if (S.bHang && FVector::Dist(S.P, P) < 1750) { S.bHang = false; S.Team = H->Team; S.By = H; S.Prey = nullptr; S.Age = 0; S.Life = 2.4f; S.Grav = 0; S.Wait = .02f*n++; S.V = (To + R.VRand()*30. - S.P).GetSafeNormal()*4300.; Fx->Bloom(S.Cast == CBolt ? (Side(S.Team) ? PalFoe : PalGold) : Spell(S.Cast).Pal, S.P, 120, .3f, 8, 8, .1f, 1.f, S.V.GetSafeNormal(), .7f); }
	if (FZone* Z = ZoneOf(C.Zn)) { Z->bPop = true; Z->Life = Z->Age + .1f; } C.bShot = true; Fx->Say(TEXT("StillLoose"), P, n ? 1.f : .7f); Fx->Shell(Ball, PalBlue, P, FVector(1.f), FVector(16.f), .4f); Fx->Mark(GWave, PalSand, P, 1500, .7f); Fx->Dust(Floor(P), 200, 22, 1700, 130, PalSand, 1.4f, 30); Fx->Shake(P, .6f, 3000); H->Shock(P, 1.2f); H->Rush = 1.f; H->KickCam(-60); if (n && H->Here()) H->InkFlash(.09f); if (n) { HitStop(.04f); }
}
void AHeroMagic::BoonDone(FCaster& C)
{
	AHeroCharacter* H = C.H; for (int32 g : C.Got) Fx->Drop(g); C.Got.Reset(); FZone* Z = ZoneOf(C.Zn); if (C.Cast == CEye) Fx->End(C.N); if (C.Cast == CSanc && Z && !Z->bPop) { Z->bPop = true; Z->Life = Z->Age + .42f; Fx->Say(TEXT("MirrorDust"), Z->P, .6f, .8f); } if (C.Cast == CStill && Z && !Z->bPop) { Z->bPop = true; Z->Life = Z->Age + .1f; for (FShot& S : Shots) if (S.bHang && FVector::Dist(S.P, H->GetActorLocation()) < 1750) { S.bHang = false; S.V = Up*-30.; S.Grav = 980; S.Dmg = 0; } }
	if (C.Cast == CCage && C.Prey) { AHeroCharacter* W = C.Prey; W->Held_ = false; W->CageT = 0; if (!W->bDown && !W->Far()) W->GetCharacterMovement()->SetMovementMode(MOVE_Falling); if (Z) { Z->bPop = true; Z->Life = Z->Age + .02f; } const FVector q = W->GetActorLocation(); Fx->Say(TEXT("CageEnd"), q, 1.f); Fx->Bloom(PalGold, q, 280, .4f, 16, 12, .3f, .9f); Fx->Sparks(q, Up, 40, 800, 500, PalGold, 1.4f, .7f); W->Shock(q, .7f); }
	if (C.Cast == CBorrow && C.Prey) { C.Prey->Seen = FMath::Max(C.Prey->Seen, 3.f); H->Ln.Blink = 1.f; if (H->Here()) Fx->Say(TEXT("BorrowEnd"), H->GetActorLocation(), 1.f); }
	if ((C.Cast == CSmoke || C.Cast == CLight || C.Cast == CMend || C.Cast == CRenew) && C.Loop.IsValid()) C.Loop->FadeOut(.25f, 0.f);
}

// ---------------------------------------------------------------- what stays behind
void AHeroMagic::ZoneEnd(FZone& Z) { if (Z.Body >= 0) Fx->Drop(Z.Body); for (int32 g : Z.Got) Fx->Drop(g); if (Z.Loop.IsValid()) Z.Loop->FadeOut(.4f, 0.f); if (Boxes.IsValidIndex(Z.Box) && Boxes[Z.Box]) Boxes[Z.Box]->SetCollisionEnabled(ECollisionEnabled::NoCollision); }
void AHeroMagic::BoonZone(FZone& Z, float Dt, float k, float Left)
{
	Z.HitT = FMath::Max(0.f, Z.HitT - Dt*3.f);
	switch (Z.Cast)
	{
	case CIce: if ((Z.Next -= Dt) <= 0) { Z.Next = .09f; const FVector q = Z.P + Ring(R.FRand()*6.28f)*Z.R*FMath::Sqrt(R.FRand()); Fx->Sparks(q + Up*6., Up, 1, 50, 20, PalIce, .9f, .9f); } break;
	case CWall: if (Z.Body >= 0)
	{
		FFxSolid& B = Fx->At(Z.Body); const float u = FMath::Min(Z.Age/.14f, 1.f), r = Out(u, 2.6f)*(1.f + .07f*FMath::Sin(FMath::Min(Z.Age/.34f, 1.f)*PI)) - Sm(.45f, 0.f, Left); B.P = Z.P + Up*(-190.f + 332.f*r) + Z.D*3.*Z.HitT*FMath::Sin(Clock*70.f); B.Q = Z.Q; if (B.M) { B.M->SetScalarParameterValue(TEXT("Heat"), Z.St == 1 ? .9f*FMath::Min(1.f, Z.StT) : FMath::Max(.9f*FMath::Exp(-Z.Age*2.2f), .25f*(3.f - FMath::Min(Z.Hp, 3.f)))); B.M->SetScalarParameterValue(TEXT("Flash"), Z.HitT*.35f); } if (Left < .45f && Z.Box >= 0) Boxes[Z.Box]->SetCollisionEnabled(ECollisionEnabled::NoCollision); if (Left < .45f && !Z.bPop && R.FRand() < Dt*40.f) Fx->Dust(Z.P, 60, 1, 120, 80, PalSand, .8f, 60);
		if (Z.St == 1 && (Z.Next -= Dt) <= 0) { Z.Next = .3f; FFxBit& b = Fx->Bit(1, PalFire, Z.P + Z.Q.RotateVector(FVector(R.FRandRange(-60.f, 60.f), 0, 0)) + Up*R.FRandRange(60.f, 300.f), Up*70., .5f, 40, 90); b.Lift = 90; Near(Z.P + Up*90., 105, Z.Team, [&](AHeroCharacter* O) { FHeroHit Q; Q.Damage = 2; Q.From = Z.P; Q.Burn = 1.2f; Q.bNoBlock = true; Q.bCast = false; Q.Cast = CFlame; Q.By = Z.By; Q.Pal = PalFire; Strike(O, Q); }); } break;
	} break;
	case CBronze: { AHeroCharacter* H = Z.By; if (!H || H->Bronze <= 0.f || H->bDown) { if (!Z.bPop) { Z.bPop = true; Z.Life = Z.Age; if (H && !H->bDown) { const FVector S = H->Spot(6); Fx->Sparks(S, -Up, 34, 360, 300, PalGold, 1.4f, .9f); Fx->Say(TEXT("MirrorDust"), S, .7f, .7f); } } break; } const FTransform T = ShieldAt(H); Z.P = H->GetActorLocation(); if (Z.Body >= 0) { FFxSolid& B = Fx->At(Z.Body); const FVector S = T.GetScale3D()*1.07; B.P = T.GetLocation() - T.GetRotation().GetAxisZ()*56.*S.Z; B.Q = T.GetRotation(); const bool bSee = !H->GetMesh()->bOwnerNoSee && H->GetMesh()->IsVisible() && H->ShieldOut <= 0.f; B.S0 = B.S1 = bSee ? S : FVector(.001f); if (B.M) { B.M->SetScalarParameterValue(TEXT("T"), FMath::Max(1.f - Out(Z.Age/.7f, 1.6f), H->BronzeHp < 2 ? .25f : 0.f)); B.M->SetScalarParameterValue(TEXT("Gain"), 1.f + 1.2f*FMath::Exp(-H->SinceBlock*6.f)); } } if ((Z.Next -= Dt) <= 0) { Z.Next = .16f; if (H->Ru().Air()) H->Skin(PalGold, .22f + .16f*H->BronzeHp, .30f); Fx->Sparks(T.GetLocation(), -Up, 1, 60, 40, PalFire, 1.f, .7f); } break; }        // the bronze is on his own skin, and wears thin with every blow
	case CEye:
	{
		if (FFxSolid* S = Z.Body >= 0 ? &Fx->At(Z.Body) : nullptr) { S->P = Z.P + Up*FMath::Sin(Z.Age*2.6f)*14.; const FVector D0 = FRotator(-52.f, Z.D.Rotation().Yaw + Z.Age*62.f, 0).Vector(); S->Q = D0.ToOrientationQuat(); S->S0 = S->S1 = FVector(1.5f*(1.f + .4f*FMath::Exp(-Z.Age*5.f))*Sm(-.02f, .28f, Left)); if (S->M) S->M->SetScalarParameterValue(TEXT("T"), Left < .4f ? 1.f - Left/.4f : 0.f); const float d = float((Z.P.Z - G(Z.P))/FMath::Max(-D0.Z, .2)); const FVector A = S->P + D0*34., B = A + D0*d*.97; for (int q = -1; q <= 1; q += 2) { const FVector Sd = (D0 ^ Up).GetSafeNormal()*q; Fx->Line({ A, FMath::Lerp(A, B, .5) + Sd*150., B + Sd*330. }, { 1.5f, 6.f, 11.f }, PalSea, 1.f, .25f, .9f*k); } }
		if ((Z.Next -= Dt) <= 0 && Left > .5f) { Z.Next = .95f; Fx->Mark(GWave, PalSea, Z.P, Z.R*1.1f, 1.2f); } if ((Z.Next2 -= Dt) <= 0) { Z.Next2 = .15f; for (AHeroCharacter* H : All) if (H && H->Team != Z.Team && !H->bDown && FVector::Dist2D(H->GetActorLocation(), Z.P) < Z.R && !InZone(CSmoke, H->GetActorLocation(), -1, -90.f)) { if (H->Seen <= 0) Fx->Say(TEXT("EyeFind"), H->GetActorLocation(), .9f); H->Seen = FMath::Max(H->Seen, 1.2f); } } break;
	}
	case CCage: { Z.P += Z.V*Dt; Z.V *= FMath::Exp(-1.5f*Dt); AHeroCharacter* W = nullptr; if (Z.By) if (FCaster* C = Man(Z.By)) W = C->Cast == CCage ? C->Prey : nullptr; if (!W) { if (!Z.bPop) { Z.bPop = true; Z.Life = Z.Age; } break; } if (!W->Far() && !Z.V.IsNearlyZero(5.)) W->SetActorLocation(Z.P); Z.P = W->GetActorLocation(); const float In = Out(Z.Age/.16f, 2.4f), Pr = 1.f + .05f*FMath::Sin(Clock*26.f)*(.4f + Z.HitT); for (int i = 0; i < Z.Got.Num(); i++) { FFxSolid& B = Fx->At(Z.Got[i]); const float a = i*1.0472f + .3f; const FVector O = Ring(a); B.P = Floor(Z.P) + O*(260.f - 176.f*In)*Pr + Up*(Z.P.Z - G(Z.P) - 92.f + 22.f); B.Q = FRotationMatrix::MakeFromZX((Up - O*.16).GetSafeNormal(), -O).ToQuat(); B.S0 = B.S1 = FVector(1.55f*In); if (B.M) { B.M->SetScalarParameterValue(TEXT("T"), 1.f - In); B.M->SetScalarParameterValue(TEXT("Gain"), .85f + Z.HitT); } } for (int r = 0; r < 3; r++) { TArray<FVector> Q; const float z = -52.f + 62.f*r, Rr = (r == 2 ? 62.f : 82.f)*Pr*(3.f - 2.f*In); for (int i = 0; i <= 40; i++) { const float a = i/40.f*6.2832f*1.03f + Clock*(r%2 ? .8f : -.6f); Q.Add(Z.P + Ring(a)*Rr + Up*(z + 3.*FMath::Sin(a*3.f))); } Fx->Rope(Q, 3.4f, r == 1 ? PalLight : PalGold, Clock*5.f); } break; }
	case CFlip:
	{
		// everything loose falls into the sky, hangs, and remembers which way is down
		const float T1 = 1.32f, Hi = 860.f; const bool bUp = Z.Age < T1; for (int i = 0; i < Z.Got.Num(); i++) { FFxSolid& B = Fx->At(Z.Got[i]); const FVector O = Ring(i*2.4f)*600.*FMath::Sqrt((i + .5f)/16.f); const float h0 = (420.f + 60.f*(i%8))*Out(Z.Age/.85f, 2.4f), d = FMath::Max(Z.Age - T1, 0.f); const float h = FMath::Max(h0 - 6200.f*d*d - 900.f*d, 8.f); B.P = Z.P + O + Up*h; B.Q = FQuat(FVector(FMath::Sin(i*2.f), FMath::Cos(i*3.f), .4).GetSafeNormal(), Dt*(1.2f + i%4)*(h > 9.f ? 1.f : 0.f))*B.Q; }
		if (bUp && (Z.Next -= Dt) <= 0) { Z.Next = .02f; const FVector q = Z.P + Ring(R.FRand()*6.28f)*Z.R*FMath::Sqrt(R.FRand()); FFxBit& b = Fx->Bit(0, R.FRand() < .35f ? PalBlue : PalSand, q, Up*900., .95f, R.FRandRange(4.f, 9.f), 1); b.Lift = 300; b.Drag = .2f; }
		for (AHeroCharacter* O : All) if (O && O->Team != Z.Team && !O->bDown && !O->IsDashing() && O->CageT <= 0 && O->Act != CComet && O->Act != CArrow)
		{
			const FVector q = O->GetActorLocation(); const bool bIn = FVector::Dist2D(q, Z.P) < Z.R && q.Z < Z.P.Z + 1150.f; UCharacterMovementComponent* M = O->GetCharacterMovement(); if (bUp && bIn) { if (!Z.In.Contains(O)) { Z.In.Add(O); O->Ln.Twist = .9f; O->Shock(q, .6f); Fx->Dust(Floor(q), 30, 5, 260, 80, PalSand, 1.f, 420); } O->FlipT = .16f; if (!O->Far()) { if (M->MovementMode != MOVE_Falling) M->SetMovementMode(MOVE_Falling); const float Goal = Z.P.Z + 92.f + Hi*Out(Z.Age/.95f, 2.2f); M->Velocity.Z = FMath::Clamp((Goal - q.Z)*7.f, -200.f, 1700.f); M->Velocity.X *= FMath::Exp(-2.f*Dt); M->Velocity.Y *= FMath::Exp(-2.f*Dt); } } else if (!bUp && Z.In.Contains(O) && bIn && !O->Far() && Z.N == 0) M->Velocity.Z = Z.St == 2 ? -700.f : -3600.f;
		}
		if (!bUp && Z.N == 0) { Z.N = 1; Fx->Say(TEXT("FlipSlam"), Z.P, 1.f, 1.f, nullptr, .22f); const FVector P = Z.P; const float Rr = Z.R; AHeroCharacter* By = Z.By; TArray<AHeroCharacter*> In = Z.In; const bool bSoft = Z.St == 2; After(.24f, [this, P, Rr, By, In, bSoft] { Fx->Mark(GCrack, PalFire, P, 860, 6.f, .08f); Fx->Mark(GWave, PalSand, P, 1300, .8f); Fx->Dust(P, 380, 40, 1900, 210, PalSand, 2.f, 130); Fx->Bloom(PalSand, P + Up*10., 900, .7f, 18, 30, .4f, .3f); Fx->Sparks(P, Up, 60, 1300, 1400, PalFire, 1.7f, .9f); Fx->Shake(P, 1.f, 4600); HitStop(.05f); for (AHeroCharacter* H : All) if (H && H->Here() && FVector::Dist(H->GetActorLocation(), P) < 2600) H->Shock(P, 1.1f);
			if (IsValid(By)) for (AHeroCharacter* O : In) if (IsValid(O) && !O->bDown && FVector::Dist2D(O->GetActorLocation(), P) < Rr + 160.f && !O->IsDashing()) { FHeroHit Q; Q.Damage = bSoft ? 4.f : 10.f; Q.From = P + Up*900.; Q.bNoBlock = Q.bHeavy = true; Q.Stun = bSoft ? 0.f : .35f; Q.Cast = CFlip; Q.By = By; Q.Pal = PalStone; Strike(O, Q); Fx->Dust(Floor(O->GetActorLocation()), 40, 9, 700, 120, PalSand, 1.2f, 90); } }); } break;
	}
	case CStill: if ((Z.Next -= Dt) <= 0) { Z.Next = .03f; for (int i = 0; i < 3; i++) { const FVector q = Z.P + R.VRand()*Z.R*FMath::Pow(R.FRand(), .4f)*.9f; if (q.Z > G(q)) { FFxBit& b = Fx->Bit(0, PalSand, q, FVector::ZeroVector, .8f, 4, 4); b.Lift = 0; b.Drag = 9; } } } break;
	case CPrints:
	{
		// a thread runs through the steps to where he is now, low over the sand, so the way he took reads from far off
		Z.StT = FMath::Max(0.f, Z.StT - Dt); if (Side(Z.Team)) break; const float In = Sm(.1f, .9f, Z.Age)*Sm(0.f, .5f, Left); if (In > .01f && Z.StT <= 0) for (auto& K : Feet) if (K.Key.IsValid() && K.Key->Team != Z.Team && !K.Key->bDown && K.Value.Num() > 2 && FVector::Dist2D(K.Key->GetActorLocation(), Z.P) < Z.R) { const TArray<FFoot>& L = K.Value; TArray<FVector> Q; TArray<float> W; const int32 St = FMath::Max(1, L.Num()/34); for (int i = L.Num() - 1; i >= 0; i -= St) { const float o = (Clock - L[i].T)/10.f; if (o > In*1.1f) break; Q.Add(L[i].P + Up*(15. + 6.*FMath::Sin(L[i].T*5.f - Clock*4.f))); W.Add(6.f*(1.f - .75f*o)*FMath::Clamp(FVector::Dist(L[i].P, Z.By ? Z.By->GetActorLocation() : Z.P)/1300.f, .7f, 2.6f)*In); } if (Q.Num() > 2) { Q.Insert(Floor(K.Key->GetActorLocation()) + Up*16., 0); { const float W0 = W[0]; W.Insert(W0, 0); } Fx->Line(Q, W, PalGold, .9f, .4f, .85f); } } break;
	}
	default: break;
	}
}

// ---------------------------------------------------------------- everyone's tracks
void AHeroMagic::Walks(float Dt)
{
	for (AHeroCharacter* H : All) { if (!H) continue; H->CageT = FMath::Max(0.f, H->CageT - Dt); if (H->bDown || H->GetCharacterMovement()->IsFalling()) continue; TArray<FFoot>& L = Feet.FindOrAdd(H); const FVector P = Floor(H->GetActorLocation()); if (L.Num() && FVector::Dist2D(L.Last().P, P) < 78.) continue; const FVector V = H->GetVelocity(); if (V.Size2D() < 60.) continue; const FVector D = Flat(V), S = Up ^ D; const bool bL = L.Num() ? !L.Last().bLeft : true; L.Add({ P + S*(bL ? -13. : 13.), Clock, float(D.Rotation().Yaw), bL }); while (L.Num() && Clock - L[0].T > 10.f) L.RemoveAt(0);
		for (const FZone& Z : Zones) if (Z.Cast == CPrints && Z.Team != H->Team && Z.Team == Mine && Z.StT <= 0 && FVector::Dist2D(Z.P, P) < Z.R) { const int32 m = Fx->Mark(GFoot, PalGold, L.Last().P, 38, 5.5f, .06f); if (FFxMark* M = Fx->MarkAt(m)) M->Yaw = FMath::DegreesToRadians(L.Last().Yaw); Fx->Sparks(L.Last().P, Up, 2, 160, 40, PalGold, .9f, .5f); Fx->Say(TEXT("PrintStep"), L.Last().P, .8f); break; } }
}
const AHeroCharacter* AHeroMagic::Eyes(const AHeroCharacter* H) const { const FCaster* C = Man(H); return C && C->Cast == CBorrow && C->Stage == 1 && C->T > .15f ? C->Prey : nullptr; }
void AHeroMagic::Screens(const AHeroCharacter* Me, FHeroLens& L) const
{
	L.Gild = L.Drain = L.Still = L.Orb = L.Press = L.Grit = L.Roll = L.Gloom = L.Pull = 0.f; const FVector P = Me->GetActorLocation(); for (const FCaster& C : Men) { if (C.Cast < 0 || C.Stage != 1 || !C.H) continue; if (C.Cast == CMend && (C.Prey == Me || C.H == Me)) { L.Gild = C.Prey == Me ? 1.f : .55f; L.GildK = 1.f; } if (C.Cast == CLight && C.H->Team == Me->Team && FVector::Dist2D(C.H->GetActorLocation(), P) < 1500) { L.Gild = .9f; L.GildK = 2.f; } if (C.Cast == CRenew && C.H == Me) { L.Gild = 1.f; L.GildK = 3.f; } if (C.Cast == CEye && C.H == Me) L.Orb = 1.f; if (C.Cast == CSerpent && C.H == Me) L.Grit = .01f; if (C.Cast == CRecall && C.H == Me && C.N == 2) L.Roll = float((C.Spot - P)|(FVector::UpVector ^ Me->GetControlRotation().Vector())) > 0 ? 7.f : -7.f; if (C.Cast == CStar) { const float d = float(FVector::Dist(C.Spot, P)); L.PullP = C.Spot; L.Pull = (C.H == Me ? .8f : 1.f)*(1.f - Sm(700.f, 2600.f, d))*(.45f + .55f*C.Len)*Sm(0.f, .5f, C.T); if (C.bShot) L.Pull *= 1.7f; } }
	if (Me->bDown && !Me->bSpec) L.Drain = 1.f; if (Me->CageT > 0) L.Press = 1.f; if (Me->FlipT > 0) L.Roll = 34.f; const FVector E = Eyes(Me) ? Me->GetActorLocation() : Me->AimEye; float Gr = 0.f; for (const FZone& Z : Zones) { if (Z.Cast == CSmoke && !Z.bPop) { const float a = 1.f - Sm(Z.R*.75f, Z.R*1.05f, float(FVector::Dist(E, Z.P + Up*110.))); Gr = FMath::Max(Gr, a*Sm(0.f, .4f, Z.Age)*Sm(0.f, .6f, Z.Life - Z.Age)*(Z.St == 7 ? .5f : .82f)); } if (Z.Cast == CStill && !Z.bPop && FVector::Dist(P, Z.P) < Z.R) L.Still = Z.By == Me ? 1.f : .6f; if (Z.Cast == CSanc && !Z.bPop && FVector::Dist(E, Z.P) < Z.R) L.Orb = FMath::Max(L.Orb, .10f); if (Z.Cast == CPrints && Z.Team == Me->Team && Z.Age < 1.6f) L.Drain = FMath::Max(L.Drain, .55f*Sm(1.6f, .8f, Z.Age)); if (Z.Cast == CStatue && Z.Age < 2.f) { const FVector q = P - Z.P; const float y = float((q - Z.D*double(q|Z.D)).Size2D()); L.Gloom = FMath::Max(L.Gloom, Sm(.2f, 1.f, Z.Age)*((q|Z.D) > -200. ? FMath::Lerp(1.f, .58f, Sm(330.f, 700.f, y)) : .58f)); } } L.Grit = Gr;
}
