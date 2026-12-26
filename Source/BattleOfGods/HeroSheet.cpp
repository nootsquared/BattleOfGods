#include "HeroSheet.h"
#include "DynamicMeshBuilder.h"
#include "LocalVertexFactory.h"
#include "MaterialDomain.h"
#include "MaterialShared.h"
#include "Materials/Material.h"
#include "Materials/MaterialRenderProxy.h"
#include "PrimitiveSceneProxy.h"
#include "PrimitiveUniformShaderParametersBuilder.h"
#include "RenderingThread.h"
#include "SceneManagement.h"
#include "SceneView.h"
#include "StaticMeshResources.h"

class FHeroSheetProxy final : public FPrimitiveSceneProxy
{
public:
	SIZE_T GetTypeHash() const override { static size_t Own; return reinterpret_cast<size_t>(&Own); }
	FHeroSheetProxy(UHeroSheet* C) : FPrimitiveSceneProxy(C), VF(GetScene().GetFeatureLevel(), "FHeroSheet"), Rel(C->GetMaterialRelevance(GetScene().GetShaderPlatform())), bNeverHidden(C->bNeverHidden) { Mat = C->GetMaterial(0); if (!Mat) Mat = UMaterial::GetDefaultMaterial(MD_Surface); }
	virtual ~FHeroSheetProxy() { Drop(); }
	void Drop() { if (!Room) return; VB.PositionVertexBuffer.ReleaseResource(); VB.StaticMeshVertexBuffer.ReleaseResource(); VB.ColorVertexBuffer.ReleaseResource(); IB.ReleaseResource(); VF.ReleaseResource(); Room = RoomI = 0; }
	void Take(FRHICommandListBase& L, const FSheetData& D)
	{
		N = D.P.Num(); NI = D.I.Num(); if (!N || !NI) { N = NI = 0; return; }
		if (N > Room || NI > RoomI)
		{
			const int32 R = FMath::Max(Room, N > Room ? N + N/2 + 64 : 0), RI = FMath::Max(RoomI, NI > RoomI ? NI + NI/2 + 96 : 0); Drop(); Room = R; RoomI = RI;
			VB.PositionVertexBuffer.Init(R); VB.StaticMeshVertexBuffer.Init(R, 2); VB.ColorVertexBuffer.Init(R); FMemory::Memzero(VB.PositionVertexBuffer.GetVertexData(), R*sizeof(FVector3f)); FMemory::Memzero(VB.StaticMeshVertexBuffer.GetTangentData(), VB.StaticMeshVertexBuffer.GetTangentSize()); FMemory::Memzero(VB.StaticMeshVertexBuffer.GetTexCoordData(), VB.StaticMeshVertexBuffer.GetTexCoordSize()); FMemory::Memzero(VB.ColorVertexBuffer.GetVertexData(), R*sizeof(FColor)); IB.Indices.SetNumZeroed(RI);
			check(VB.StaticMeshVertexBuffer.GetTangentSize() == R*2*sizeof(FPackedNormal) && VB.StaticMeshVertexBuffer.GetTexCoordSize() == R*2*sizeof(FVector2DHalf));
			VB.PositionVertexBuffer.InitResource(L); VB.StaticMeshVertexBuffer.InitResource(L); VB.ColorVertexBuffer.InitResource(L); IB.InitResource(L);
			FLocalVertexFactory::FDataType X; VB.PositionVertexBuffer.BindPositionVertexBuffer(&VF, X); VB.StaticMeshVertexBuffer.BindTangentVertexBuffer(&VF, X); VB.StaticMeshVertexBuffer.BindPackedTexCoordVertexBuffer(&VF, X); VB.StaticMeshVertexBuffer.BindLightMapVertexBuffer(&VF, X, 0); VB.ColorVertexBuffer.BindColorVertexBuffer(&VF, X); VF.SetData(L, X); VF.InitResource(L);
		}
		auto Fill = [&L](FRHIBuffer* B, const void* From, uint32 Bytes) { void* To = L.LockBuffer(B, 0, Bytes, RLM_WriteOnly); FMemory::Memcpy(To, From, Bytes); L.UnlockBuffer(B); };
		Fill(VB.PositionVertexBuffer.VertexBufferRHI, D.P.GetData(), N*sizeof(FVector3f)); Fill(VB.StaticMeshVertexBuffer.TangentsVertexBuffer.VertexBufferRHI, D.T.GetData(), N*2*sizeof(FPackedNormal)); Fill(VB.StaticMeshVertexBuffer.TexCoordVertexBuffer.VertexBufferRHI, D.U.GetData(), N*2*sizeof(FVector2DHalf)); Fill(VB.ColorVertexBuffer.VertexBufferRHI, D.C.GetData(), N*sizeof(FColor)); Fill(IB.IndexBufferRHI, D.I.GetData(), NI*sizeof(uint32));
	}
	virtual void GetDynamicMeshElements(const TArray<const FSceneView*>& Views, const FSceneViewFamily& Family, uint32 Map, FMeshElementCollector& Out) const override
	{
		if (!NI) return;
		for (int32 v = 0; v < Views.Num(); v++) if (Map & (1 << v))
		{
			FMeshBatch& M = Out.AllocateMesh(); FMeshBatchElement& E = M.Elements[0]; E.IndexBuffer = &IB; M.VertexFactory = &VF; M.MaterialRenderProxy = Mat->GetRenderProxy();
			FDynamicPrimitiveUniformBuffer& Ub = Out.AllocateOneFrameResource<FDynamicPrimitiveUniformBuffer>(); FPrimitiveUniformShaderParametersBuilder B; BuildUniformShaderParameters(B); Ub.Set(Out.GetRHICommandList(), B); E.PrimitiveUniformBufferResource = &Ub.UniformBuffer;
			E.FirstIndex = 0; E.NumPrimitives = NI/3; E.MinVertexIndex = 0; E.MaxVertexIndex = N - 1; M.ReverseCulling = IsLocalToWorldDeterminantNegative(); M.Type = PT_TriangleList; M.DepthPriorityGroup = SDPG_World; M.bCanApplyViewModeOverrides = false; Out.AddMesh(v, M);
		}
	}
	virtual FPrimitiveViewRelevance GetViewRelevance(const FSceneView* View) const override
	{
		FPrimitiveViewRelevance R; R.bDrawRelevance = IsShown(View); R.bShadowRelevance = IsShadowCast(View); R.bDynamicRelevance = true; R.bRenderInMainPass = ShouldRenderInMainPass(); R.bUsesLightingChannels = GetLightingChannelMask() != GetDefaultLightingChannelMask(); R.bRenderCustomDepth = ShouldRenderCustomDepth(); R.bTranslucentSelfShadow = bCastVolumetricTranslucentShadow; Rel.SetPrimitiveViewRelevance(R); R.bVelocityRelevance = DrawsVelocity() && R.bOpaque && R.bRenderInMainPass; return R;
	}
	virtual bool CanBeOccluded() const override { return !bNeverHidden && !Rel.bDisableDepthTest; }
	virtual uint32 GetMemoryFootprint() const override { return sizeof(*this) + FPrimitiveSceneProxy::GetAllocatedSize(); }
private:
	FStaticMeshVertexBuffers VB; FDynamicMeshIndexBuffer32 IB; FLocalVertexFactory VF; UMaterialInterface* Mat = nullptr; FMaterialRelevance Rel; bool bNeverHidden; int32 N = 0, NI = 0, Room = 0, RoomI = 0;
};

FSheetRef UHeroSheet::Fresh() { for (const FSheetRef& D : Pool) if (D.IsUnique()) return D; FSheetRef D = MakeShared<FSheetData, ESPMode::ThreadSafe>(); Pool.Add(D); return D; }
void UHeroSheet::Give(const FSheetRef& D, const FBox& Box, const UE::Tasks::FTask& Job) { Cur = D; Wait = Job; Here = Box; UpdateBounds(); MarkRenderTransformDirty(); MarkRenderDynamicDataDirty(); }
void UHeroSheet::Give(const FSheetRef& D) { FVector3f A(MAX_flt), B(-MAX_flt); for (const FVector3f& p : D->P) { A = FVector3f::Min(A, p); B = FVector3f::Max(B, p); } Give(D, D->P.Num() ? FBox(FVector(A), FVector(B)) : FBox(ForceInit)); }
FBoxSphereBounds UHeroSheet::CalcBounds(const FTransform& To) const { FBoxSphereBounds R((Here.IsValid ? FBoxSphereBounds(Here) : FBoxSphereBounds(FVector::ZeroVector, FVector::ZeroVector, 0)).TransformBy(To)); R.BoxExtent *= BoundsScale; R.SphereRadius *= BoundsScale; return R; }
FPrimitiveSceneProxy* UHeroSheet::CreateSceneProxy() { return new FHeroSheetProxy(this); }
void UHeroSheet::CreateRenderState_Concurrent(FRegisterComponentContext* X) { Super::CreateRenderState_Concurrent(X); SendRenderDynamicData_Concurrent(); }
void UHeroSheet::SendRenderDynamicData_Concurrent()
{
	Super::SendRenderDynamicData_Concurrent(); if (!SceneProxy || !Cur) return;
	ENQUEUE_RENDER_COMMAND(HeroSheet)([S = static_cast<FHeroSheetProxy*>(SceneProxy), D = Cur, W = Wait](FRHICommandListImmediate& L) mutable { if (W.IsValid()) W.Wait(); S->Take(L, *D); });
}
