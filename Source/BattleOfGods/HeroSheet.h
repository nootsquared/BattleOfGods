// A mesh that is made anew every frame: effects, the dash, the capes. Its buffers stay with the graphics card and are only filled again.
#pragma once
#include "CoreMinimal.h"
#include "Components/MeshComponent.h"
#include "PackedNormal.h"
#include "Tasks/Task.h"
#include "HeroSheet.generated.h"

struct FSheetData
{
	TArray<FVector3f> P; TArray<FPackedNormal> T; TArray<FVector2DHalf> U; TArray<FColor> C; TArray<uint32> I;        // T: along, then out, for each point; U: two for each point
	void Clear() { P.Reset(); T.Reset(); U.Reset(); C.Reset(); I.Reset(); }
	void Size(int32 N) { P.SetNumUninitialized(N); T.SetNumUninitialized(N*2); U.SetNumUninitialized(N*2); C.SetNumUninitialized(N); }
	FORCEINLINE void Put(int32 k, const FVector& p, const FVector& n, const FVector2f& a, const FVector2f& b, FColor c) { P[k] = FVector3f(p); T[k*2] = FPackedNormal(FVector(1, 0, 0)); T[k*2 + 1] = FPackedNormal(n); U[k*2] = FVector2DHalf(a); U[k*2 + 1] = FVector2DHalf(b); C[k] = c; }
	/** room for n more points; returns the first */
	int32 More(int32 n) { const int32 B = P.Num(); P.AddUninitialized(n); T.AddUninitialized(n*2); U.AddUninitialized(n*2); C.AddUninitialized(n); return B; }
	void Quad(uint32 a, uint32 b, uint32 c, uint32 d) { const int32 k = I.AddUninitialized(6); uint32* q = I.GetData() + k; q[0] = a; q[1] = b; q[2] = c; q[3] = c; q[4] = b; q[5] = d; }
};
using FSheetRef = TSharedPtr<FSheetData, ESPMode::ThreadSafe>;

UCLASS()
class BATTLEOFGODS_API UHeroSheet : public UMeshComponent
{
	GENERATED_BODY()
public:
	/** a block nobody is reading any more */
	FSheetRef Fresh();
	/** show this from now on; if a job is still filling it, the drawing side waits for that, not the game */
	void Give(const FSheetRef& D, const FBox& Box, const UE::Tasks::FTask& Job = UE::Tasks::FTask()); void Give(const FSheetRef& D);
	bool bNeverHidden = false;        // never skipped for standing behind something
	virtual int32 GetNumMaterials() const override { return 1; } virtual FPrimitiveSceneProxy* CreateSceneProxy() override; virtual FBoxSphereBounds CalcBounds(const FTransform& To) const override;
protected:
	virtual void CreateRenderState_Concurrent(FRegisterComponentContext* X) override; virtual void SendRenderDynamicData_Concurrent() override;
private:
	TArray<FSheetRef> Pool; FSheetRef Cur; UE::Tasks::FTask Wait; FBox Here = FBox(ForceInit);
};
