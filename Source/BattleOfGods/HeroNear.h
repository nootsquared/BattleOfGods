// everyone who is not on this side and stands within reach; include after Gap()
#pragma once
template<class F> void AHeroMagic::Near(const FVector& P, float Rad, uint8 Team, F Fn) { for (AHeroCharacter* H : TArray<AHeroCharacter*>(All)) if (H && H->Team != Team && !H->bDown && Gap(H, P) < Rad && (!FBarrow::bOn || FVector::Dist2D(H->GetActorLocation(), P) < 140. || FBarrow::Through(P + FVector(0, 0, 90), H->GetActorLocation() + FVector(0, 0, 30)))) Fn(H); }
