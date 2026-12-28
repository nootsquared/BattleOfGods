// How a bot fights in the air combat. It never just stands in front of you and presses: it opens space, waits a breath, comes back in,
// and reads what is on its way to it no better than somebody of its skill would.
#include "HeroFoe.h"
#include "HeroCast.h"
#include "HeroHUD.h"
#include "HeroMap.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/Controller.h"

namespace
{
	const float Reads[4] = { .22f, .42f, .60f, .78f }, Early[4] = { .30f, .22f, .15f, .08f }, Wits[4] = { .75f, .45f, .28f, .16f }, Calm_[4] = { 1.7f, 1.2f, 1.f, .78f }, Wide_[4] = { 110.f, 60.f, 30.f, 12.f };
	const FVector Up = FVector::UpVector;
}
void AHeroFoe::ThinkAir(float Dt)
{
	const FVector P = GetActorLocation(); for (float& c : Cool) c = FMath::Max(0.f, c - Dt); if (!Foe || Foe->bDown || Foe->bAway || T > LookAt) { LookAt = T + 1.2f; Foe = Nearest(); } if (!Foe) return;
	const FVector E = Foe->GetActorLocation(), To = E - P; const float Ds = float(To.Size()), D2 = float(To.Size2D()); const bool bSee = !Magic->Hidden(P + Up*50., E + Up*30.), bAir = GetCharacterMovement()->IsFalling(), bLost = Helpless();
	// where he looks
	if (T > SwayAt) { SwayAt = T + R.FRandRange(.35f, .8f); SwayTo = R.VRand()*Wide_[Skill]; } Sway += (SwayTo - Sway)*(1.f - FMath::Exp(-5.f*Dt)); const FVector Look = E + Foe->GetVelocity()*double(FMath::Min(.5f, Ds/5200.f)) + Sway; Controller->SetControlRotation(FMath::RInterpTo(Controller->GetControlRotation(), (Look - P - Up*62.).Rotation(), Dt, 7.f + 3.f*Skill));
	// ---- what is on its way to him: he makes up his mind once about each, and is right as often as his skill
	int32 Coming = 0; float Soon = 9.f; for (const FThreat& Q : Threats) if (Q.St == 0) { Coming++; Soon = FMath::Min(Soon, Q.Due - Clock); }
	Minds.RemoveAll([&](const FMind& M) { return Clock > M.Due + 1.f; });
	for (const FThreat& Q : Threats) if (Q.St == 0) { FMind* M = Minds.FindByPredicate([&](const FMind& A) { return A.By == Q.By && A.Cast == Q.Cast && FMath::Abs(A.Born - Q.Born) < .01f; }); if (!M) { FMind N; N.By = Q.By; N.Cast = Q.Cast; N.Born = Q.Born; N.Due = Q.Due; const float p = Reads[Skill]*FMath::Pow(.82f, float(FMath::Max(0, Coming - 1)))*(Q.Cast == KRush ? .62f : Q.Due - Q.Born < .4f ? .6f : 1.f), r = R.FRand(); N.At = r < p ? Q.Due - R.FRandRange(.02f, .20f) : r < p + (1.f - p)*Early[Skill]*2.f && Q.Due - GreenFor > Q.Born + .15f ? Q.Due - GreenFor - R.FRandRange(.05f, .30f) : 1e9f; N.At = FMath::Max(N.At, Q.Born + .12f); Minds.Add(N); } else if (Clock >= M->At) { M->At = 1e9f; if (Parry()) { Answers++; NextSpell = FMath::Min(NextSpell, T + Wits[Skill]*.6f); NextDash = FMath::Min(NextDash, T + .35f + Wits[Skill]); } break; } }
	if (bLost) { FreeAt = T + Wits[Skill]*R.FRandRange(.6f, 1.6f); return; }
	// ---- flung away: he catches himself, by a jump off nothing or a blast against the way he flies
	if (KnockT >= 0.f && T > FreeAt) { if (R.FRand() < .55f || !Able()) AirJump(FVector::ZeroVector); else Bolt(); if (KnockT >= 0.f) FreeAt = T + .25f; NextDash = T + R.FRandRange(.3f, 1.0f)*Calm_[Skill]; }
	// ---- just come in: the punch, or a spell while they are close
	if (Clock - ArriveAt < .8f) { if (InAt < ArriveAt) { InAt = ArriveAt; HitAt = T + R.FRandRange(.04f, .16f) + Wits[Skill]*.35f; bFist = R.FRand() < .62f; } else if (T > HitAt && HitAt > 0.f) { HitAt = -1.f; bool bDone = false; if (!bFist) bDone = Pull(Ds, 0) || Pull(Ds, 1); if (!bDone) Punch(); NextSpell = FMath::Max(NextSpell, T + .5f); NextBolt = T + R.FRandRange(.8f, 1.5f); return; } }
	const bool bFree = Act < 0 && !IsDashing() && PunchAt < 0.f; FVector Way = FVector::ZeroVector; const FVector Fw = To.GetSafeNormal2D(), Rt = Up ^ Fw;
	if (T > SideAt) { SideAt = T + R.FRandRange(.7f, 1.7f); SideKey = R.RandRange(-1, 1); Fair = R.FRandRange(1100.f, 2300.f); }
	if (!bSee || D2 > Fair + 350.f) Way = Fw + Rt*double(SideKey*.35f); else if (D2 < Fair - 450.f) Way = -Fw*.8 + Rt*double(SideKey ? SideKey : 1); else Way = Rt*double(SideKey);
	if (P.Size2D() > 10400.) Way = -P.GetSafeNormal2D() + Rt*double(SideKey*.3f); if (FBarrow::bOn && !FBarrow::Walk(P + Way.GetSafeNormal2D()*260.)) { SideKey = SideKey > 0 ? -1 : 1; Way = Rt*double(SideKey) - P.GetSafeNormal2D()*.5; } if (!bSee)        // something is between them: round it, and all the way round by the same side
	{
		static TMap<const AHeroFoe*, FVector2D> Round; FVector2D& Rs = Round.FindOrAdd(this); if (Clock > Rs.Y || Rs.X == 0.) { Rs.X = R.FRand() < .5f ? -1. : 1.; } Rs.Y = Clock + 1.2f;
		const FVector F2 = To.GetSafeNormal2D(); double Best = 1e9; for (int32 i = 0; i < 12; i++) { const double a = Rs.X*(i*15. - 15.); const FVector d = F2.RotateAngleAxis(a, Up); bool bOk = true; for (double s = 120.; s < 900. && bOk; s += 130.) bOk = s > D2 || ((!FBarrow::bOn || FBarrow::Walk(P + d*s)) && (P + d*s).Size2D() < 11000. && !Magic->Hidden(P - Up*20., P + d*s - Up*20.)); if (bOk) { Best = a; Way = d; break; } }
		if (Best > 1e8) { Rs.X = -Rs.X; Way = F2.RotateAngleAxis(Rs.X*90., Up); }
	}
	if (!Way.IsNearlyZero()) Steer(Way);
	// ---- up: before a spell, over what runs along the floor, or because the other one is up there
	const bool bUnder = E.Z > P.Z + 350.; if (!bAir && T > HopAt && Able() && bFree) { HopAt = T + (bUnder ? R.FRandRange(.8f, 1.8f) : R.FRandRange(3.5f, 8.f)); JumpWant = Clock; HopTill = T + .34f; } if (bAir && HopTill > 0.f && T > HopTill) { HopTill = -1.f; if (R.FRand() < .75f) AirJump(Way.GetSafeNormal2D()); }
	if (!bFree || !bSee) return; const bool bBusy = Coming > 0 && Soon < .30f;
	// ---- a spell of his own: hurt when it will count, a shield or a cure when he needs it
	if (T > NextSpell && !bBusy) { const bool bLow = Health < 60.f; if ((bLow && (Pull(Ds, 2) || Pull(Ds, 4))) || (Foe->KnockT >= 0.f && Pull(Ds, 0)) || (R.FRand() < .38f && Pull(Ds, 1)) || Pull(Ds, 0) || Pull(Ds, 1)) { NextDash = FMath::Max(NextDash, T + R.FRandRange(.9f, 1.8f)); return; } NextSpell = T + .4f; }
	// ---- the dash: only with something to follow it, never as a way to walk
	if (T > NextDash && CanDash() && Ds > 600.f && Ds < 6500.f && !Hunted() && !bBusy && Able()) { NextDash = T + R.FRandRange(1.0f, 2.6f)*Calm_[Skill]; if (Clock - DashAt > .6f && LockDash(Foe)) { bPunchDue = R.FRand() < .30f + .12f*Skill; DashSide = bUnder ? 2 : R.FRand() < .22f ? 1 : R.FRand() < .25f ? 2 : 0; return; } }
	// ---- and the plain spear in between, a few at a time
	if (T > NextBolt && Ds < 5000.f && Able()) { Bolt(); if (++Burst_ >= 2 + R.RandRange(0, 2)) { Burst_ = 0; NextBolt = T + R.FRandRange(1.f, 2.4f)*Calm_[Skill]; } else NextBolt = T + .42f; }
}
/** one of his spells of this kind that is ready and reaches */
bool AHeroFoe::Pull(float Ds, int32 Kind)
{
	int32 a[5], n = 0; for (int32 i = 0; i < 4; i++) if (Kit[i] >= 0 && Cool[i] <= 0.f && FHeroRules::KindOf(Kit[i]) == Kind && (!Aimed(Kit[i]) || Ds < Reach(Kit[i])*.92f)) a[n++] = Kit[i]; if (!n) return false; const int32 C = a[R.RandRange(0, n - 1)]; AimWho = Aimed(C) ? Foe.Get() : nullptr; if (Aimed(C) && Grounded(C) && Foe->GetActorLocation().Z > FBarrow::Ground(Foe->GetActorLocation(), Fx ? Fx->Ground : 0.f) + 600.f) return false;
	if (!Use(C)) return false; NextSpell = T + R.FRandRange(1.3f, 2.6f)*Calm_[Skill]; return true;
}
