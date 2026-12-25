// Written by Art/scripts/chains.py: where the cape and skirt end
#pragma once
#include "CoreMinimal.h"
namespace HeroChains
{
	constexpr int32 CapeCols = 6, CapeRows = 6, SkirtCols = 12, SkirtRows = 2;
	inline TArray<FVector> CapeEnd() { return { FVector(-36.23, -25.62, 37.71), FVector(-21.56, -30.90, 35.40), FVector(-7.60, -28.53, 33.39), FVector(7.63, -27.44, 32.04), FVector(20.91, -29.52, 32.55), FVector(35.18, -26.80, 37.69) }; }
	inline TArray<FVector> SkirtEnd() { return { FVector(0.00, 18.90, 74.80), FVector(10.49, 18.17, 74.80), FVector(18.93, 10.93, 74.80), FVector(20.02, 0.00, 74.80), FVector(14.19, -8.19, 74.80), FVector(6.91, -11.97, 74.80), FVector(0.00, -12.35, 74.80), FVector(-6.92, -11.98, 74.80), FVector(-14.58, -8.42, 74.80), FVector(-19.92, -0.00, 74.80), FVector(-18.88, 10.90, 74.80), FVector(-10.59, 18.34, 74.80) }; }
}
