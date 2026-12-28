#include "HeroMap.h"
#include "HeroCharacter.h"
#include "HeroFx.h"
#include "HeroRules.h"
#include "Components/PointLightComponent.h"
#include "Sound/SoundWave.h"
#include "Sound/SoundAttenuation.h"
#include "Components/AudioComponent.h"
#include "Components/BoxComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Kismet/GameplayStatics.h"
#include "Kismet/KismetMaterialLibrary.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialParameterCollection.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "UObject/UObjectGlobals.h"
#include "Algo/Reverse.h"
#include "ProfilingDebugging/CsvProfiler.h"
CSV_DECLARE_CATEGORY_EXTERN(Hero);

TArray<int32> AHeroMap::LiftCells[2]; bool FBarrow::bOn = false, FBarrow::bPen[2] = { false, false }; uint8 FBarrow::Shut = 3;
namespace
{
	struct FPlan
	{
		int32 n = 0; float C = .25f, R = 112.f; TArray<FString> Names; TArray<int16> Fl, Top, Roof; TArray<uint8> Cov, Zn, Flag; TArray<uint8> Rim;
		int32 I(double v) const { return FMath::FloorToInt((v + R)/C + .5); }        // cell round a corner of the plan's grid
		bool In(int32 x, int32 y) const { return x >= 0 && y >= 0 && x < n && y < n; } int32 At(const FVector& P) const { const int32 x = I(P.Y*.01), y = I(P.X*.01); return In(x, y) ? y*n + x : -1; }
	} G;
	constexpr int16 None = -32768; TMap<int32, float> Lump; struct FLump { float x, y, hx, hy, a, h; bool bPlan; }; TArray<FLump> Lumps;
	/** the thing that fills a cell of kind W or D */
	int32 ThingAt(int32 x, int32 y, uint8 k) { const float e = x*G.C - G.R; return k == 4 ? (e < 0 ? 0 : 1) : (e > 20 ? 2 : 3); }
	/** how high a cell is solid, map centimetres. What: which breakable thing */
	float High(int32 c, int32 x, int32 y, bool bSight, int32& What)
	{
		What = -1; const int16 f = G.Fl[c]; if (f == None) return G.Top[c]; switch (G.Cov[c]) { case 1: return f + 520.f; case 6: What = FBarrow::Pillar; return f + 2700.f; case 8: return FBarrow::bPen[y > G.n/2] ? f + 520.f : f; case 7: { const float* l = Lump.Find(c); return f + (l ? *l : 0.f); } case 2: return f + 118.f; case 3: return f; case 4: case 5: { const int32 t = ThingAt(x, y, G.Cov[c]); if (FBarrow::Shut & (1 << t)) { What = t; return f + 520.f; } return f; } default: return f; }
	}
	// ---- walking: a coarser net, one metre, with how close each knot is to a wall
	constexpr int32 Q = 4; struct FNet { int32 m = 0; TArray<int16> H; TArray<uint8> Ok, Thing; TArray<float> Cost; } K;
	TArray<FVector> GapL;
	void Weave()
	{
		K.m = G.n/Q; const int32 m = K.m; K.H.Init(None, m*m); K.Ok.Init(0, m*m); K.Thing.Init(255, m*m); K.Cost.Init(1.f, m*m); auto Free = [](int32 x, int32 y) { if (!G.In(x, y)) return false; const int32 c = y*G.n + x; return G.Fl[c] != None && (G.Cov[c] == 0 || G.Cov[c] == 4 || G.Cov[c] == 5 || G.Cov[c] == 8); };
		for (int32 j = 0; j < m; j++) for (int32 i = 0; i < m; i++) { const int32 x = i*Q + Q/2, y = j*Q + Q/2, c = y*G.n + x; int32 Bad = 0, Far = 0; for (int a = -2; a <= 2; a++) for (int b = -2; b <= 2; b++) Bad += !Free(x + a, y + b); for (int a = -6; a <= 6; a += 3) for (int b = -6; b <= 6; b += 3) Far += !Free(x + a, y + b); if (Bad > 3 || G.Fl[c] == None) continue; K.Ok[j*m + i] = 1; K.H[j*m + i] = G.Fl[c]; K.Cost[j*m + i] = 1.f + Bad*.35f + Far*.05f; if (G.Cov[c] == 4 || G.Cov[c] == 5) K.Thing[j*m + i] = uint8(ThingAt(x, y, G.Cov[c])); if (G.Flag[c] & 12) K.Ok[j*m + i] = 0; }
		// a wall of roots is thinner than the net: mark every knot whose square it touches
		for (int32 j = 0; j < m; j++) for (int32 i = 0; i < m; i++) if (K.Ok[j*m + i]) for (int a = 0; a < Q; a++) for (int b = 0; b < Q; b++) { const int32 c = (j*Q + a)*G.n + i*Q + b; if (G.Cov[c] == 4 || G.Cov[c] == 5) K.Thing[j*m + i] = uint8(ThingAt(i*Q + b, j*Q + a, G.Cov[c])); }
		GapL.Reset();
	}
	int32 Knot(const FVector& P) { const int32 x = FMath::Clamp(G.I(P.Y*.01)/Q, 0, K.m - 1), y = FMath::Clamp(G.I(P.X*.01)/Q, 0, K.m - 1); return y*K.m + x; }
	int32 Good(const FVector& P)
	{
		const int32 c = Knot(P); if (K.Ok[c]) return c; const int32 x = c%K.m, y = c/K.m; for (int32 r = 1; r < 14; r++) { int32 B = -1; float Bd = 1e9f; for (int32 j = -r; j <= r; j++) for (int32 i = -r; i <= r; i++) { if (FMath::Max(FMath::Abs(i), FMath::Abs(j)) != r) continue; const int32 a = x + i, b = y + j; if (a < 0 || b < 0 || a >= K.m || b >= K.m || !K.Ok[b*K.m + a]) continue; const float d = float(i*i + j*j) + FMath::Abs(K.H[b*K.m + a] - float(P.Z - FBarrow::Z0 - 90.))*.02f; if (d < Bd) { Bd = d; B = b*K.m + a; } } if (B >= 0) return B; } return -1;
	}
	FVector Pos(int32 k) { const double e = ((k%K.m)*Q + Q/2)*G.C - G.R, nn = ((k/K.m)*Q + Q/2)*G.C - G.R; return FVector(nn*100., e*100., K.H[k] + FBarrow::Z0); }
	/** a straight walk from a to b stays on open floor without a step he cannot take */
	bool Straight(const FVector& A, const FVector& B) { const double L = FVector::Dist2D(A, B); const int32 n = FMath::CeilToInt(L/25.); float h = FBarrow::Ground(A); const FVector D = (B - A).GetSafeNormal2D(), S(-D.Y*32., D.X*32., 0); for (int32 i = 1; i <= n; i++) { const FVector p = FMath::Lerp(A, B, double(i)/n); for (const FVector& o : { FVector::ZeroVector, S, -S }) if (!FBarrow::Walk(p + o)) return false; const float g = FBarrow::Ground(p); if (g - h > 34.f || h - g > 45.f) return false; h = g; } return true; }
}
bool FBarrow::Load()
{
	if (G.n) return true; TArray<uint8> B; if (!FFileHelper::LoadFileToArray(B, *(FPaths::ProjectContentDir() / TEXT("Under/Data/plan.bin")))) { UE_LOG(LogTemp, Error, TEXT("HERO map: no plan")); return false; }
	const uint8* p = B.GetData(); int32 n, l; FMemory::Memcpy(&n, p, 4); FMemory::Memcpy(&G.C, p + 4, 4); FMemory::Memcpy(&G.R, p + 8, 4); FMemory::Memcpy(&l, p + 12, 4); p += 16; { TArray<ANSICHAR> S; S.Append((const ANSICHAR*)p, l); S.Add(0); FString(ANSI_TO_TCHAR(S.GetData())).ParseIntoArray(G.Names, TEXT("|")); } p += l; const int32 N = n*n;
	auto A2 = [&](TArray<int16>& T) { T.SetNumUninitialized(N); FMemory::Memcpy(T.GetData(), p, N*2); p += N*2; }; auto A1 = [&](TArray<uint8>& T) { T.SetNumUninitialized(N); FMemory::Memcpy(T.GetData(), p, N); p += N; }; A2(G.Fl); A2(G.Top); A2(G.Roof); A1(G.Cov); A1(G.Zn); A1(G.Flag); G.n = n; for (int32 c = 0; c < N; c++) if (G.Flag[c] & 12) AHeroMap::LiftCells[G.Flag[c] & 8 ? 1 : 0].Add(c);
	// racks, crates and the like: what stands by the walls and is in the way
	TArray<FString> Ls; FFileHelper::LoadFileToStringArray(Ls, *(FPaths::ProjectContentDir() / TEXT("Under/Data/solid.txt")));
	for (const FString& s : Ls)
	{
		TArray<FString> W; s.ParseIntoArray(W, TEXT(" ")); if (W.Num() < 6) continue; auto F = [&](int32 i) { return FCString::Atof(*W[i]); }; const FLump q{ F(0), F(1), F(2), F(3), F(4), F(5), W.Num() > 6 }; Lumps.Add(q); const float a = FMath::DegreesToRadians(q.a), ca = FMath::Cos(a), sa = FMath::Sin(a), r = FMath::Sqrt(q.hx*q.hx + q.hy*q.hy);
		for (int32 y = G.I(q.y - r); y <= G.I(q.y + r); y++) for (int32 x = G.I(q.x - r); x <= G.I(q.x + r); x++) { if (!G.In(x, y)) continue; const float dx = x*G.C - G.R - q.x, dy = y*G.C - G.R - q.y; const int32 k = y*n + x; if (FMath::Abs(dx*ca + dy*sa) < q.hx && FMath::Abs(dy*ca - dx*sa) < q.hy && G.Fl[k] != None && !G.Cov[k]) { G.Cov[k] = 7; Lump.Add(k, q.h*100.f); } }
	}
	Weave(); UE_LOG(LogTemp, Display, TEXT("HERO map: plan %d, %d spots"), n, G.Names.Num()); return true;
}
void FBarrow::Flatten(bool b)
{
	bFlat = bOn = b; Fence(-1, 0.f); if (!b) return; constexpr int32 n = 977; constexpr int16 Lv = 880; const int32 N = n*n; if (G.n != n || G.R != 122.f) { G.n = n; G.C = .25f; G.R = 122.f; } G.Names.Reset(); G.Fl.Init(Lv, N); G.Top.Init(Lv, N); G.Roof.Init(9999, N); G.Cov.Init(0, N); G.Zn.Init(255, N); G.Flag.Init(0, N); Lump.Reset(); Lumps.Reset(); for (auto& l : AHeroMap::LiftCells) l.Reset();
	for (int32 y = 0; y < n; y++) for (int32 x = 0; x < n; x++) { const float e = x*G.C - G.R, k = y*G.C - G.R; if (e*e + k*k > 121.4f*121.4f) { G.Fl[y*n + x] = None; G.Top[y*n + x] = Lv + 2100; } }
	for (const FPost& p : Posts) { const float a = FMath::DegreesToRadians(p.Yaw), ca = FMath::Cos(a), sa = FMath::Sin(a), r = FMath::Sqrt(p.Hx*p.Hx + p.Hy*p.Hy)*.01f, px = float(p.P.X)*.01f, py = float(p.P.Y)*.01f; for (int32 y = G.I(px - r); y <= G.I(px + r); y++) for (int32 x = G.I(py - r); x <= G.I(py + r); x++) { if (!G.In(x, y)) continue; const float dx = y*G.C - G.R - px, dy = x*G.C - G.R - py; if (FMath::Abs(dx*ca + dy*sa) < p.Hx*.01f && FMath::Abs(dy*ca - dx*sa) < p.Hy*.01f && G.Fl[y*n + x] != None) { G.Cov[y*n + x] = 7; Lump.Add(y*n + x, p.H); } } }
	Weave();
}
float FBarrow::Ground(const FVector& P, float Flat)
{
	if (!bOn) return Flat; const double x = (P.Y*.01 + G.R)/G.C, y = (P.X*.01 + G.R)/G.C; const int32 i = FMath::FloorToInt(x), j = FMath::FloorToInt(y); if (i < 0 || j < 0 || i >= G.n - 1 || j >= G.n - 1) return Z0 + 880.f; const int32 c0 = FMath::RoundToInt(y)*G.n + FMath::RoundToInt(x); auto V = [&](int32 c) { return float(G.Fl[c] == None ? G.Top[c] : G.Fl[c]); }; const float h = V(c0); float s = 0, w = 0; const float fx = float(x - i), fy = float(y - j);
	for (int32 k = 0; k < 4; k++) { const float q = V((j + (k >> 1))*G.n + i + (k & 1)), a = (k & 1 ? fx : 1 - fx)*(k >> 1 ? fy : 1 - fy); if (FMath::Abs(q - h) < 30.f) { s += q*a; w += a; } } return Z0 + (w > .01f ? s/w : h);
}
bool FBarrow::Walk(const FVector& P) { const int32 c = G.At(P); if (c < 0 || G.Fl[c] == None) return false; const uint8 k = G.Cov[c]; return k == 0 || (k == 8 && !bPen[c/G.n > G.n/2]) || ((k == 4 || k == 5) && !(Shut & (1 << ThingAt(c%G.n, c/G.n, k)))); }
bool FBarrow::Solid(const FVector& P) { const int32 c = G.At(P); return bOn && c >= 0 && G.Fl[c] == None; }
bool FBarrow::Pit(const FVector& P) { const int32 c = G.At(P); return bOn && c >= 0 && (G.Flag[c] & 1); }
bool FBarrow::Water(const FVector& P) { const int32 c = G.At(P); return bOn && c >= 0 && G.Fl[c] != None && G.Fl[c] < -142 && P.Z < Z0 + 20.f; }
float FBarrow::Roof(const FVector& P) { const int32 c = G.At(P); return bOn && c >= 0 && G.Roof[c] < 9000 && P.Z < Z0 + G.Roof[c] ? Z0 + G.Roof[c] : 1e6f; }
int32 FBarrow::Zone(const FVector& P) { const int32 c = G.At(P); return bOn && c >= 0 && G.Zn[c] != 255 ? G.Zn[c] : -1; }
const FString& FBarrow::Name(int32 z) { static const FString E; return G.Names.IsValidIndex(z) ? G.Names[z] : E; } int32 FBarrow::Find(const TCHAR* N) { return G.Names.Find(N); }
FBox2D FBarrow::Foot(int32 t) { static const float B[4][4] = { { -38.5f, -41.5f, -37, -33 }, { 96, 0, 104.2f, 1.5f }, { 40, -40.5f, 41.4f, -31.5f }, { 7, 26.5f, 8.4f, 35 } }; const float* b = B[FMath::Clamp(t, 0, 3)]; return FBox2D(FVector2D(b[1], b[0])*100., FVector2D(b[3], b[2])*100.); }
FVector FBarrow::Mid(int32 t) { const FVector2D c = Foot(t).GetCenter(); FVector P(c.X, c.Y, 0); const bool b = bOn; bOn = true; P.Z = Ground(P); bOn = b; return P; }
namespace { FVector On(FVector P) { const bool b = FBarrow::bOn; FBarrow::bOn = G.n > 0; P.Z = FBarrow::Ground(P, float(P.Z)); FBarrow::bOn = b; return P; } }
FVector FBarrow::Statue(int32 i) { return On(i ? W(67, 0) : W(-62, 3)); }
FVector FBarrow::Normal(const FVector& P) { const float e = 35.f, h = Ground(P); auto d = [&](double x, double y) { const float q = Ground(P + FVector(x, y, 0)) - h; return FMath::Abs(q) > 40.f ? 0.f : q; }; return FVector(d(-e, 0) - d(e, 0), d(0, -e) - d(0, e), 2.*e).GetSafeNormal(); }
float FBarrow::March(const FVector& P, const FVector& D, float L)
{
	if (!bOn) return L; float Ok = 0.f, h = Ground(P); for (float l = 20.f; l <= L; l += 20.f) { const FVector q = P + D*l; if (Pit(q)) continue; if (!Walk(q)) break; const float g = Ground(q); if (g - h > 70.f && l - Ok < 30.f) break; if (Walk(q + D*36.)) { Ok = l; h = g; } } return Ok;
}
const FBarrow::FPart& FBarrow::Part(int32 i)
{
	// checked against the plan: 48 m to walk from one start to the other, both on the same height, neither sees the other
	static const FPart L[Parts] = { { TEXT("Rotunda"), -62, 3, 31, -57.5f, -20.5f, -51.5f, 25.5f }, { TEXT("Green Arches"), 68, 6, 32, 86.5f, -6.5f, 48.5f, 17.5f }, { TEXT("Pillar"), 0, 0, 27, -21.5f, -6.5f, 19.5f, 9.5f }, { TEXT("Great Hall"), 0, 56, 30, 20.5f, 49.5f, -22.5f, 61.5f }, { TEXT("Columns"), -51, -56, 29, -33.5f, -68.5f, -64.5f, -39.5f }, { TEXT("Cages"), 50, -57, 29, 37.5f, -69.5f, 52.5f, -37.5f }, { TEXT("Court"), 0, -62, 30, 21.5f, -68.5f, -9.5f, -41.5f }, { TEXT("Street"), 54, 53, 29, 68.5f, 35.5f, 33.5f, 66.5f } };
	return L[FMath::Clamp(i, 0, Parts - 1)];
}
FString FBarrow::Called(int32 z) { const FString& N = Name(z); return N == TEXT("A") ? TEXT("Rotunda") : N == TEXT("A steps") ? TEXT("Rotunda steps") : N == TEXT("B") ? TEXT("Green Arches") : N == TEXT("B steps") ? TEXT("Arch steps") : *N; }
void FBarrow::Fence(int32 i, float R) { Reg = i; RegC = i < 0 ? FVector::ZeroVector : FVector(Part(i).N*100., Part(i).E*100., 0); RegR = i < 0 ? 12100.f : R; }
FVector FBarrow::Inside(const FVector& P, double Room) { const FVector d = P - RegC; const double m = FMath::Max(260., RegR - Room); if (Reg < 0 || d.SizeSquared2D() <= m*m) return P; FVector q = RegC + d.GetSafeNormal2D()*m; q.Z = Ground(q) + 90.; return Near(q); }
FVector FBarrow::Spawn(int32 S, int32 k) { if (Reg >= 0) { const FPart& p = Part(Reg); FVector A = S ? W(p.Be, p.Bn) : W(p.Ae, p.An); const FVector D = (RegC - A).GetSafeNormal2D(), Sd(-D.Y, D.X, 0); A += Sd*(k%2 ? 170. : -170.) - D*(300.*(k/2)); if (!Walk(A) || Pit(A)) { A.Z = Ground(A) + 90.; A = Near(A); } return On(A); } static const float X[5] = { 0, -4, 4, -8, 8 }; k = FMath::Clamp(k, 0, 4); return On(S ? W(X[k], 104 + (k%2)*1.5) : W(X[k], -100 - (k%2)*1.5)); }
const TArray<FVector>& FBarrow::Gaps() { return GapL; }
FVector FBarrow::Near(const FVector& P) { const int32 k = Good(P); return k < 0 ? P : Pos(k); }
bool FBarrow::Ray(const FVector& A, const FVector& B, float* T, FVector* N, int32* What, bool bSight)
{
	if (!bBowls || !bOn) return RayMap(A, B, T, N, What, bSight); float t = 2.f; bool bHit = RayMap(A, B, &t, N, What, bSight);
	for (int i = 0; i < 2; i++)
	{
		const FVector C = Statue(i) + FVector(0, 0, 226), S(1./150., 1./150., 1./66.), a = (A - C)*S, d = (B - A)*S; const double q = d|d, b = a|d, c = (a|a) - 1.; if (c <= 0. || b >= 0. || q < 1e-9) continue; const double k = b*b - q*c; if (k < 0.) continue; const double u = (-b - FMath::Sqrt(k))/q; if (u < 0. || u > 1. || u > t) continue; t = float(u); bHit = true; if (N) *N = ((a + d*u)*S).GetSafeNormal(); if (What) *What = -1;
	}
	if (bHit && T) *T = t; return bHit;
}
bool FBarrow::RayMap(const FVector& A, const FVector& B, float* T, FVector* N, int32* What, bool bSight)
{
	if (!bOn) return false; const double ax = (A.Y*.01 + G.R)/G.C + .5, ay = (A.X*.01 + G.R)/G.C + .5, dx = (B.Y - A.Y)*.01/G.C, dy = (B.X - A.X)*.01/G.C, az = A.Z - Z0, dz = B.Z - A.Z; int32 x = FMath::FloorToInt(ax), y = FMath::FloorToInt(ay); const int32 sx = dx > 0 ? 1 : -1, sy = dy > 0 ? 1 : -1; const double tx = FMath::Abs(dx) > 1e-9 ? 1./FMath::Abs(dx) : 1e18, ty = FMath::Abs(dy) > 1e-9 ? 1./FMath::Abs(dy) : 1e18; double nx = FMath::Abs(dx) > 1e-9 ? (dx > 0 ? x + 1 - ax : ax - x)*tx : 1e18, ny = FMath::Abs(dy) > 1e-9 ? (dy > 0 ? y + 1 - ay : ay - y)*ty : 1e18, t0 = 0.; int32 Ax = 0; bool bIn = true;
	for (int32 g = 0; g < 4000; g++)
	{
		const double t1 = FMath::Min(1., FMath::Min(nx, ny)); if (!G.In(x, y)) return false; const int32 c = y*G.n + x; int32 w = -1; const float h = High(c, x, y, bSight, w); const double z0 = az + dz*t0, z1 = az + dz*t1; const float r = G.Roof[c] < 9000 && G.Fl[c] != None ? float(G.Roof[c]) : 1e6f; float Rt = r + 420.f; if (G.Fl[c] != None && r < 1e5f) Rt = FMath::Max(Rt, float(G.Top[c]) + 0.f);
		const bool b0 = z0 < h || (z0 > r && z0 < Rt), b1 = z1 < h || (z1 > r && z1 < Rt); if (bIn && !b0) bIn = false;        // he may start inside the edge of something he leans on
		if (!bIn && (b0 || b1)) { double t = t0; FVector q = Ax == 1 ? FVector(0, -sx, 0) : Ax == 2 ? FVector(-sy, 0, 0) : FVector::UpVector; if (!b0) { const double e = z1 < h ? h : z1 > r ? r : h; t = FMath::Abs(z1 - z0) > 1e-6 ? t0 + (t1 - t0)*FMath::Clamp((e - z0)/(z1 - z0), 0., 1.) : t0; q = z1 < h ? FVector::UpVector : FVector::DownVector; } if (T) *T = float(t); if (N) *N = q; if (What) *What = w; return true; }
		if (t1 >= 1.) return false; t0 = t1; if (nx < ny) { nx += tx; x += sx; Ax = 1; } else { ny += ty; y += sy; Ax = 2; }
	} return false;
}
namespace { TArray<int32> Trail_; }
bool FBarrow::Way(const FVector& From, const FVector& To, FVector& Next, bool& bGap, float* Left, uint32 Taste)
{
	bGap = false; Trail_.Reset(); const int32 s = Good(From), e = Good(To), m = K.m; if (s < 0 || e < 0) return false; if (FVector::Dist2D(From, To) < 900. && Straight(From, Pos(e))) { Next = Pos(e); if (Left) *Left = float(FVector::Dist2D(From, To)); return true; }
	static TArray<float> D; static TArray<int32> Pr, St; static int32 Run = 0; if (D.Num() != m*m) { D.SetNumZeroed(m*m); Pr.SetNumZeroed(m*m); St.SetNumZeroed(m*m); } Run++; struct FN { float f; int32 k; bool operator<(const FN& o) const { return f < o.f; } }; static TArray<FN> H; H.Reset(); const FVector E = Pos(e); auto Est = [&](int32 k) { return float(FVector::Dist2D(Pos(k), E))*.0098f; }; auto See = [&](int32 k, float d, int32 p) { if (St[k] == Run && D[k] <= d) return; St[k] = Run; D[k] = d; Pr[k] = p; H.HeapPush(FN{ d + Est(k), k }); };
	See(s, 0.f, -1); int32 Gn = 0; bool bFound = false; const int32 Sx = int32(Taste%97), Sy = int32(Taste%89), Nw = m + 292; static TArray<float> Nz; if (Nz.Num() != Nw*(m + 268)) { Nz.SetNumUninitialized(Nw*(m + 268)); for (int32 q = 0; q < Nz.Num(); q++) Nz[q] = 1.f + .9f*FMath::PerlinNoise2D(FVector2D(q%Nw*.045, q/Nw*.045)); }
	while (H.Num() && Gn++ < 30000)
	{
		FN c; H.HeapPop(c, EAllowShrinking::No); if (c.f > D[c.k] + Est(c.k) + 1e-3f) continue; if (c.k == e) { bFound = true; break; } const int32 x = c.k%m, y = c.k/m;
		for (int32 j = -1; j <= 1; j++) for (int32 i = -1; i <= 1; i++) { if (!i && !j) continue; const int32 a = x + i, b = y + j; if (a < 0 || b < 0 || a >= m || b >= m) continue; const int32 k = b*m + a; if (!K.Ok[k]) continue; const float up = float(K.H[k] - K.H[c.k]); if (up > 62.f*(i && j ? 1.4f : 1.f)) continue; if (i && j && (!K.Ok[y*m + a] || !K.Ok[b*m + x])) continue; float w = K.Cost[k]*(i && j ? 1.414f : 1.f); if (up < -120.f) w += 1.5f; if (K.Thing[k] != 255 && (Shut & (1 << K.Thing[k]))) w += K.Thing[k] < 2 ? 14.f : 22.f; if (Reg >= 0 && FVector::DistSquared2D(Pos(k), RegC) > FMath::Square(double(RegR) - 120.)) w += 12.f; if (Taste) w *= Nz[(b + Sy*3)*Nw + a + Sx*3]; See(k, D[c.k] + FMath::Max(w, .3f), c.k); }
		for (int32 g = 0; g < GapL.Num(); g++) if (Knot(GapL[g]) == c.k) { const int32 o = Knot(GapL[g ^ 1]); if (K.H[o] - K.H[c.k] < 60) See(o, D[c.k] + 7.f, c.k); }
	}
	if (!bFound) return false; if (Left) *Left = D[e]*100.f; static TArray<int32> L; L.Reset(); for (int32 k = e; k >= 0 && L.Num() < 2000; k = Pr[k]) L.Add(k); Algo::Reverse(L); Trail_ = L;
	// the farthest point along it he can walk to in a straight line
	auto Jump = [&](int32 a, int32 b) { return FMath::Abs(a%m - b%m) > 1 || FMath::Abs(a/m - b/m) > 1; }; if (L.Num() < 2) { Next = E; return true; } if (Jump(L[0], L[1]) && FVector::Dist2D(From, Pos(L[0])) < 90.) { Next = Pos(L[1]); bGap = true; return true; }
	int32 Far = 1; for (int32 i = 1; i < FMath::Min(L.Num(), 26); i++) { if (Jump(L[i - 1], L[i])) { Far = FMath::Min(Far, i - 1); if (Far < 1) Next = Pos(L[0]); break; } if (i > 2 && !Straight(From, Pos(L[i]))) break; Far = i; } Next = Pos(L[Far]); return true;
}

bool FBarrow::Path(const FVector& From, const FVector& To, TArray<FVector>& Out, TArray<uint8>& Gap, uint32 Taste)
{
	Out.Reset(); Gap.Reset(); FVector P = From, N; bool g = false; if (!Way(From, To, N, g, nullptr, Taste)) return false; if (!Trail_.Num()) { Out.Add(N); Gap.Add(0); return true; }
	const TArray<int32>& L = Trail_; const int32 m = K.m; auto Jump = [&](int32 a, int32 b) { return FMath::Abs(a%m - b%m) > 1 || FMath::Abs(a/m - b/m) > 1; }; int32 i = 0; FVector A = From;
	while (i < L.Num() - 1 && Out.Num() < 200) { if (Jump(L[i], L[i + 1])) { if (FVector::Dist2D(A, Pos(L[i])) > 40.) { Out.Add(Pos(L[i])); Gap.Add(0); } Out.Add(Pos(L[i + 1])); Gap.Add(1); A = Pos(L[++i]); continue; } int32 Far = i + 1; for (int32 j = i + 2; j < FMath::Min(L.Num(), i + 26); j++) { if (Jump(L[j - 1], L[j]) || !Straight(A, Pos(L[j]))) break; Far = j; } A = Pos(L[Far]); Out.Add(A); Gap.Add(0); i = Far; } return Out.Num() > 0;
}
int32 FBarrow::Zones() { return G.Names.Num(); }
const TArray<FVector>& FBarrow::Middles()
{
	static TArray<FVector> M; if (M.Num() || !Load()) return M; const int32 n = G.Names.Num(); TArray<FVector> S; S.Init(FVector::ZeroVector, n); for (int32 y = 0; y < G.n; y += 2) for (int32 x = 0; x < G.n; x += 2) { const int32 z = G.Zn[y*G.n + x]; if (z < n) S[z] += FVector(y*G.C - G.R, x*G.C - G.R, 1); }
	for (int32 z = 0; z < n; z++) { const FVector c = S[z]/FMath::Max(S[z].Z, 1.); double Bd = 1e18; FVector B = c; for (int32 y = 0; y < G.n; y += 2) for (int32 x = 0; x < G.n; x += 2) if (G.Zn[y*G.n + x] == z) { const FVector q(y*G.C - G.R, x*G.C - G.R, 0); const double d = FVector::DistSquared2D(q, c); if (d < Bd) { Bd = d; B = q; } } M.Add(FVector(B.X*100., B.Y*100., 0)); } return M;
}

// ------------------------------------------------------------------ what is there to see
AHeroMap::AHeroMap() { PrimaryActorTick.bCanEverTick = true; RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root")); RootComponent->SetMobility(EComponentMobility::Movable); }
AHeroMap* AHeroMap::Get(UWorld* W, bool bMake) { if (!W) return nullptr; for (TActorIterator<AHeroMap> I(W); I; ++I) return *I; return bMake ? W->SpawnActor<AHeroMap>() : nullptr; }
namespace { UStaticMesh* MeshOf(const FString& N) { return LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("/Game/%s/Meshes/%s.%s"), N.StartsWith(TEXT("SM_U_")) ? TEXT("Under") : TEXT("Colosseum"), *N, *N), nullptr, LOAD_NoWarn | LOAD_Quiet); } }
UStaticMeshComponent* AHeroMap::One(const TCHAR* Mesh, const FVector& At, float Yaw)
{
	UStaticMesh* M = MeshOf(Mesh); if (!M) return nullptr; UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this); C->SetMobility(EComponentMobility::Movable); C->SetStaticMesh(M); C->SetCollisionEnabled(ECollisionEnabled::NoCollision); C->SetupAttachment(RootComponent); C->SetWorldLocationAndRotation(At, FRotator(0, Yaw, 0)); C->RegisterComponent(); Whole.Add(C); return C;
}
void AHeroMap::Build()
{
	if (bBuilt || !FBarrow::Load()) return; bBuilt = true; const double T0 = FPlatformTime::Seconds(); Live = LoadObject<UMaterialParameterCollection>(nullptr, TEXT("/Game/Under/Materials/MPC_Under.MPC_Under")); const FVector O(0, 0, FBarrow::Z0);
	for (const TCHAR* N : { TEXT("SM_U_Floor"), TEXT("SM_U_Land"), TEXT("SM_U_Wall"), TEXT("SM_U_Ledge"), TEXT("SM_U_Stairs"), TEXT("SM_U_Blocks"), TEXT("SM_U_Arches"), TEXT("SM_U_Ribs"), TEXT("SM_U_Bars"), TEXT("SM_U_Water"), TEXT("SM_U_Fall"), TEXT("SM_U_Mist"), TEXT("SM_U_Drops"), TEXT("SM_U_Spill"), TEXT("SM_U_Back"), TEXT("SM_U_Start") }) if (UStaticMeshComponent* C = One(N, O, 90.f))
	{
		auto Is = [N](const TCHAR* W) { return FCString::Strstr(N, W) != nullptr; };
		if (Is(TEXT("Arches")) || Is(TEXT("Ribs")) || Is(TEXT("Spill")) || Is(TEXT("Start"))) { C->SetCollisionProfileName(TEXT("BlockAll")); C->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics); }        // every arch is as solid as it looks
		if (Is(TEXT("Mist")) || Is(TEXT("Drops")) || Is(TEXT("Water")) || Is(TEXT("SM_U_Fall"))) { C->SetCastShadow(false); C->SetBoundsScale(Is(TEXT("Mist")) || Is(TEXT("Drops")) ? 4.f : 1.05f); C->SetTranslucentSortPriority(Is(TEXT("Water")) ? 0 : Is(TEXT("SM_U_Fall")) ? 1 : 2); }
	}
	Hull = One(TEXT("SM_U_Hull"), O, 90.f); if (Hull) { Hull->SetVisibility(false); Hull->SetCastShadow(false); Hull->SetCollisionProfileName(TEXT("BlockAll")); Hull->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics); }
	for (const FLump& q : Lumps) { if (q.bPlan) continue; UBoxComponent* b = NewObject<UBoxComponent>(this); b->SetMobility(EComponentMobility::Movable); b->SetupAttachment(RootComponent); FVector At = FBarrow::W(q.x, q.y, 0); { const bool k = FBarrow::bOn; FBarrow::bOn = true; At.Z = FBarrow::Ground(At) + q.h*50.f; FBarrow::bOn = k; } b->SetWorldLocationAndRotation(At, FRotator(0, 90.f - q.a, 0)); b->SetBoxExtent(FVector(q.hx, q.hy, q.h*.5f)*100.f); b->SetCollisionProfileName(TEXT("BlockAll")); b->SetHiddenInGame(true); b->RegisterComponent(); }
	TArray<uint8> B; int32 Kinds = 0, Pieces = 0, Lost = 0; if (FFileHelper::LoadFileToArray(B, *(FPaths::ProjectContentDir() / TEXT("Under/Data/things.bin"))))
	{
		const uint8* p = B.GetData(); auto I4 = [&] { int32 v; FMemory::Memcpy(&v, p, 4); p += 4; return v; }; const int32 K_ = I4();
		for (int32 k = 0; k < K_; k++)
		{
			const int32 l = I4(); FString Nm; for (int32 i = 0; i < l; i++) Nm += TCHAR(p[i]); p += l; float Far; FMemory::Memcpy(&Far, p, 4); p += 4; const int32 Sh = I4(), n = I4(); const float* f = (const float*)p; p += n*36; const bool bFlame = Nm.StartsWith(TEXT("SM_U_Flame")); UStaticMesh* M = MeshOf(bFlame ? FString(TEXT("SM_Quad")) : Nm); if (!M) { Lost++; UE_LOG(LogTemp, Display, TEXT("HERO map: missing %s"), *Nm); continue; } Kinds++; Pieces += n;
			TArray<FTransform> X; X.Reserve(n); for (int32 i = 0; i < n; i++, f += 9) { float v[9]; FMemory::Memcpy(v, f, 36); X.Add(FTransform(FRotator(v[4], 90.f - v[3], v[5]), FBarrow::W(v[0], v[1], v[2]), FVector(v[6], v[7], v[8]))); }
			if (bFlame) { UMaterialInterface* Mf = LoadObject<UMaterialInterface>(nullptr, *FString::Printf(TEXT("/Game/Under/Materials/MI_U%s.MI_U%s"), *Nm.RightChop(5), *Nm.RightChop(5))); for (const FTransform& t : X) if (UStaticMeshComponent* C = One(TEXT("SM_Quad"), t.GetLocation(), 0)) { if (Mf) C->SetMaterial(0, Mf); C->SetCastShadow(false); C->SetCullDistance(9000.f); } continue; }
			if (n == 1) { if (UStaticMeshComponent* C = One(*Nm, X[0].GetLocation(), 0)) { C->SetWorldTransform(X[0]); C->SetCastShadow(Sh != 0); if (Nm == TEXT("SM_Wheel")) { C->SetCollisionProfileName(TEXT("BlockAll")); C->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics); } if (Far > 0) C->SetCullDistance(Far*100.f); } continue; }
			UInstancedStaticMeshComponent* C = NewObject<UInstancedStaticMeshComponent>(this); C->SetMobility(EComponentMobility::Movable); C->SetStaticMesh(M); C->SetCollisionEnabled(ECollisionEnabled::NoCollision); C->SetCastShadow(Sh != 0); C->bAffectDistanceFieldLighting = false; if (Far > 0) C->SetCullDistances(int32(Far*70.f), int32(Far*100.f)); C->SetupAttachment(RootComponent); C->AddInstances(X, false, true, false); C->RegisterComponent(); Many.Add(C);
		}
	}
	// the four that move, and the two who sleep
	static const TCHAR* Tn[4] = { TEXT("SM_U_CrackA"), TEXT("SM_U_CrackB"), TEXT("SM_U_GateX"), TEXT("SM_U_GateG") }; for (int32 i = 0; i < 4; i++) { Things.Add(One(Tn[i], FBarrow::Mid(i), i == 1 ? 0.f : 90.f)); UBoxComponent* Bx = NewObject<UBoxComponent>(this); const FBox2D F = FBarrow::Foot(i); Bx->SetupAttachment(RootComponent); Bx->SetWorldLocation(FBarrow::Mid(i) + FVector(0, 0, 300)); Bx->SetBoxExtent(FVector(F.GetExtent().X, F.GetExtent().Y, 360)); Bx->SetCollisionProfileName(TEXT("BlockAll")); Bx->RegisterComponent(); Blocks.Add(Bx); }
	for (int32 i = 0; i < 2; i++) { const FVector P = FBarrow::W(0, FBarrow::GateAt[i], FBarrow::GateFoot); Doors.Add(One(TEXT("SM_U_GateS"), P + FVector(0, 0, 500), 90.f)); UBoxComponent* Bx = NewObject<UBoxComponent>(this); Bx->SetupAttachment(RootComponent); Bx->SetWorldLocation(P + FVector(0, 0, 420)); Bx->SetBoxExtent(FVector(34, 1330, 560)); Bx->SetCollisionProfileName(TEXT("BlockAll")); Bx->RegisterComponent(); Bx->SetCollisionEnabled(ECollisionEnabled::NoCollision); DoorBox.Add(Bx); }
	// the two lifts, one up while the other is down, and the Pillar on the middle of everything
	for (int32 i = 0; i < 2; i++) { UStaticMeshComponent* C = One(TEXT("SM_U_Lift"), FBarrow::LiftAt(i), 90.f); if (C) { C->SetCollisionProfileName(TEXT("BlockAll")); C->SetCollisionEnabled(ECollisionEnabled::NoCollision); } Lifts.Add(C); UBoxComponent* Bx = NewObject<UBoxComponent>(this); Bx->SetMobility(EComponentMobility::Movable); Bx->SetupAttachment(RootComponent); Bx->SetBoxExtent(FVector(350, 350, 265)); Bx->SetWorldLocation(FBarrow::LiftAt(i) - FVector(0, 0, 265)); Bx->SetCollisionProfileName(TEXT("BlockAll")); Bx->RegisterComponent(); LiftBox.Add(Bx); }
	Column = One(TEXT("SM_Column"), FBarrow::W(0, 0, -.1), 0.f); if (Column) Column->SetWorldScale3D(FVector(3.75, 3.75, 2.33))        /* as long as fits between the arch and the far wall when it lies down */; for (int32 k = 0; k < 3; k++) { UBoxComponent* Bx = NewObject<UBoxComponent>(this); Bx->SetupAttachment(RootComponent); Bx->SetBoxExtent(k == 2 ? FVector(306, 306, 50) : k ? FVector(1070, 240, 330) : FVector(225, 225, 1060)); Bx->SetWorldLocation(FBarrow::W(0, 0, k ? 0 : 10)); Bx->SetCollisionProfileName(TEXT("BlockAll")); Bx->RegisterComponent(); if (k == 1) Bx->SetCollisionEnabled(ECollisionEnabled::NoCollision); PostBox.Add(Bx); }
	Life();
	UE_LOG(LogTemp, Display, TEXT("HERO map: built %d kinds, %d pieces, %d missing, in %.2f s"), Kinds, Pieces, Lost, FPlatformTime::Seconds() - T0);
}
void AHeroMap::Show(bool b)
{
	if (b) Build(); if (b == bShown) return; bShown = b; FBarrow::bOn = b && bBuilt; SetActorHiddenInGame(!b); SetActorEnableCollision(b); if (!b) { for (UAudioComponent* A : Loops) if (A) A->Stop(); for (UAudioComponent* A : BedC) if (A) A->Stop(); for (UAudioComponent* A : Deed) if (A) A->Stop(); }
	// the arena's own sand is under it and would only cost time
	if (!Sand.Num()) for (TActorIterator<AActor> I(GetWorld()); I; ++I) if (const UStaticMeshComponent* C = I->FindComponentByClass<UStaticMeshComponent>()) if (C->GetStaticMesh()) { const FString N = C->GetStaticMesh()->GetName(); if (N.StartsWith(TEXT("SM_Floor")) || N.StartsWith(TEXT("SM_Rubble")) || N.StartsWith(TEXT("SM_Paving")) || N.StartsWith(TEXT("SM_Pebbles")) || N.StartsWith(TEXT("SM_Stones")) || N.StartsWith(TEXT("SM_Heap"))) Sand.Add(*I); } for (AActor* A : Sand) if (A) { A->SetActorHiddenInGame(b); A->SetActorEnableCollision(!b); }
	// nothing of the old arena floor may hold him up: whatever still lies between the sky and the hollow stops being solid
	static TArray<TWeakObjectPtr<UPrimitiveComponent>> Off; if (!b) { for (auto& C : Off) if (C.IsValid()) C->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics); Off.Reset(); return; }
	TArray<FVector> Pt = FBarrow::Middles(); Pt.Add(FBarrow::Spawn(0, 0)); Pt.Add(FBarrow::Spawn(1, 0)); for (const FVector& m : Pt) { const FVector q(m.X, m.Y, 0); for (int32 n = 0; n < 6; n++) { FHitResult H; if (!GetWorld()->LineTraceSingleByChannel(H, q + FVector(0, 0, 350), q - FVector(0, 0, 1300), ECC_Pawn)) { UE_LOG(LogTemp, Display, TEXT("HERO solid: nothing at %s"), *q.ToCompactString()); break; } UPrimitiveComponent* C = H.GetComponent(); if (!C || H.GetActor() == this || Cast<APawn>(H.GetActor())) { if (&m == &Pt.Last() || n) UE_LOG(LogTemp, Display, TEXT("HERO solid: own ground %.0f, plan %.0f"), H.ImpactPoint.Z, FBarrow::Ground(q)); break; } UE_LOG(LogTemp, Display, TEXT("HERO solid: off %s of %s at %.0f"), *C->GetName(), *GetNameSafe(H.GetActor()), H.ImpactPoint.Z); C->SetCollisionEnabled(ECollisionEnabled::NoCollision); Off.Add(C); } }
}
const TArray<FVector>& AHeroMap::Chains() { static TArray<FVector> L; if (!L.Num() && FBarrow::Load()) { const bool b = FBarrow::bOn; FBarrow::bOn = true; for (const FVector2D& p : { FVector2D(43.4, -39.7), FVector2D(37.9, -32.4), FVector2D(10.3, 34.2), FVector2D(5.2, 27.3) }) { const FVector q = FBarrow::W(p.X, p.Y); L.Add(FVector(q.X, q.Y, FBarrow::Ground(q) + 185.)); } FBarrow::bOn = b; } return L; }
FVector FBarrow::LiftAt(int32 i) { return i ? W(20.5, -5.5) : W(-19, 5.5); }
/** how high each of the two stands, 0 down to 1 up; the plan follows, so every spell and every foot knows */
void AHeroMap::Raise(float West, float East)
{
	static const float Kt = [] { float q = -1.f; FParse::Value(FCommandLine::Get(), TEXT("LiftK="), q); return q; }(); if (Kt >= 0.f) West = East = Kt;
	const float K_[2] = { West, East }; for (int32 i = 0; i < 2; i++) { if (LiftK[i] == K_[i]) continue; LiftK[i] = K_[i]; const float z = 450.f*K_[i]; for (int32 c : LiftCells[i]) G.Fl[c] = int16(z); const FVector P = FBarrow::LiftAt(i) + FVector(0, 0, z); if (Lifts.IsValidIndex(i) && Lifts[i]) Lifts[i]->SetWorldLocation(P); if (LiftBox.IsValidIndex(i) && LiftBox[i]) LiftBox[i]->SetWorldLocation(P - FVector(0, 0, 265)); }
}
/** 0 it stands, 1 it lies to the north, 2 to the south. Since: how long ago it was struck down */
void AHeroMap::Fell(uint8 Way, float Since)
{
	if (Way != PostWay)
	{
		PostWay = Way; bLanded = false; for (auto& c : PostWas) G.Cov[c.Key] = c.Value; PostWas.Reset(); for (int32 k = 0; k < PostBox.Num(); k++) if (PostBox[k]) PostBox[k]->SetCollisionEnabled(k != 1 ? ECollisionEnabled::QueryAndPhysics : ECollisionEnabled::NoCollision); if (PostBox.IsValidIndex(0) && PostBox[0]) { PostBox[0]->SetBoxExtent(FVector(225, 225, 1060)); PostBox[0]->SetWorldLocation(FBarrow::W(0, 0, 10)); }
		if (!Way) { if (Column) { Column->SetWorldLocationAndRotation(FBarrow::W(0, 0, -.1), FRotator::ZeroRotator); } Weave(); }
		else if (Since < 3.f) { const FVector P = FBarrow::W(0, 0, 1.2); if (AHeroFx* Fx = AHeroFx::Get(GetWorld())) { Fx->Dust(P, 330, 26, 700, 170, PalStone, 1.5f, 120); Fx->Sparks(P, FVector::UpVector, 22, 900, 300, PalGold, 1.4f, .7f); Fx->Shake(P, .35f, 5200); } Play(TEXT("PillarCrack"), P, 1.f, 1.f, 160.f); }
	}
	if (!Way || !Column) return; const float s = Way == 1 ? 1.f : -1.f, t = FMath::Clamp(Since/1.75f, 0.f, 1.f), k = FMath::Pow(t, 2.7f), a = 90.f*k + (t >= 1.f ? -1.6f*FMath::Exp(-(Since - 1.75f)*6.f)*FMath::Abs(FMath::Sin((Since - 1.75f)*13.f)) : 0.f); Column->SetWorldLocationAndRotation(FBarrow::W(0, s*(.6 + 1.2*k), FMath::Lerp(-.1, 2.05, double(k))), FRotator(-s*a, 0, 0));
	if (t >= 1.f && !bLanded)
	{
		bLanded = true; for (int32 y = 0; y < G.n; y++) for (int32 x = 0; x < G.n; x++) { const float e = x*G.C - G.R, n_ = (y*G.C - G.R)*s; const int32 c = y*G.n + x; if (G.Fl[c] == None) continue; const bool bStump = e*e + n_*n_ < 3.3f*3.3f, bBody = FMath::Abs(e) < 2.45f && n_ >= 1.4f && n_ < 22.9f; if (bBody || bStump) { PostWas.Add({ c, G.Cov[c] }); G.Cov[c] = 1; } } Weave();
		if (PostBox.Num() > 1 && PostBox[1]) { PostBox[1]->SetWorldLocation(FBarrow::W(0, s*12.1, 1.6)); PostBox[1]->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics); PostBox[0]->SetBoxExtent(FVector(225, 225, 330)); PostBox[0]->SetWorldLocation(FBarrow::W(0, 0, 1.6)); }
		if (Since < 4.f) { AHeroFx* Fx = AHeroFx::Get(GetWorld()); FRandomStream R(FMath::Rand()); for (int i = 0; i < 9; i++) { const FVector P = FBarrow::W(R.FRandRange(-1.f, 1.f), s*(3. + i*2.6), .3); if (Fx) { Fx->Dust(P, 260, 12, 1250, 210, i%2 ? PalSand : PalStone, 2.1f, 150); if (i%2) Fx->Sparks(P + FVector(0, 0, 120), FVector::UpVector, 9, 1100, 500, PalGold, 1.3f, .8f); } for (int k_ = 0; k_ < 4; k_++) Throw(FString::Printf(TEXT("SM_U_Chunk%d"), 1 + (i + k_)%3), P + FVector(0, 0, 120), FVector(R.FRandRange(-260.f, 260.f), (k_%2 ? 1. : -1.)*R.FRandRange(260.f, 900.f), R.FRandRange(260.f, 760.f)), R.FRandRange(.5f, 1.5f)); } if (Fx) Fx->Shake(FBarrow::W(0, s*12), .95f, 7500); Play(TEXT("PillarFall"), FBarrow::W(0, s*12, 1), 1.f, 1.f, 240.f); }
	}
}
void AHeroMap::Struck(int32 i, const FVector& At, const FVector& Way)
{
	AHeroFx* Fx = AHeroFx::Get(GetWorld()); if (!Fx || i < 0 || i > 4) return; if (i < 4) Shiver[i] = 1.f; const bool bRoot = i < 2 || i > 3; FRandomStream R(FMath::Rand()); Fx->Dust(At, 16, 5, 280, 90, PalSand, 1.f, 50); Fx->Sparks(At, -Way, bRoot ? 8 : 14, 600, 260, bRoot ? PalGold : PalFire, 1.1f, .4f); if (i == FBarrow::Pillar) { Fx->Dust(At, 60, 10, 420, 130, PalStone, 1.4f, 80); Fx->Shake(At, .22f, 2400); }
	if (bRoot) for (int k = 0; k < 4; k++) { const FString N = FString::Printf(TEXT("%s%d"), TEXT("SM_U_Chunk"), 1 + k%3); Throw(N, At, -Way*R.FRandRange(120.f, 360.f) + R.VRand()*180. + FVector(0, 0, 200), .45f); }
	Play(FString::Printf(TEXT("%s%d"), bRoot ? TEXT("StoneHit") : TEXT("GateHit"), R.RandRange(1, 3)), At, 1.f, R.FRandRange(.94f, 1.06f));
}
USoundAttenuation* AHeroMap::Range(float M)
{
	const int32 k = FMath::RoundToInt(M); if (TObjectPtr<USoundAttenuation>* F = Ranges.Find(k)) return *F; USoundAttenuation* A = NewObject<USoundAttenuation>(this); FSoundAttenuationSettings& S = A->Attenuation; S.bAttenuate = true; S.bSpatialize = true; S.DistanceAlgorithm = EAttenuationDistanceModel::NaturalSound; S.dBAttenuationAtMax = -48.f; S.AttenuationShape = EAttenuationShape::Sphere; S.AttenuationShapeExtents = FVector(FMath::Min(M*22.f, 700.f)); S.FalloffDistance = M*100.f; S.bAttenuateWithLPF = true; S.LPFRadiusMin = M*40.f; S.LPFRadiusMax = M*100.f; Ranges.Add(k, A); return A;
}
USoundBase* AHeroMap::Heard(const FString& N) { if (const TObjectPtr<USoundBase>* F = Known.Find(N)) return *F; TObjectPtr<USoundBase>& Keep = Known.Add(N); for (const TCHAR* D : { TEXT("Under"), TEXT("Barrow") }) if (USoundBase* S = LoadObject<USoundBase>(nullptr, *FString::Printf(TEXT("/Game/%s/Sound/%s.%s"), D, *N, *N), nullptr, LOAD_NoWarn | LOAD_Quiet)) { Keep = S; return S; } return nullptr; }
void AHeroMap::Play(const FString& N, const FVector& P, float V, float Pt, float M) { if (USoundBase* S = Heard(N)) UGameplayStatics::PlaySoundAtLocation(this, S, P, V, Pt, 0.f, Range(M)); }
void AHeroMap::Flat(const TCHAR* N, float V, float Pt) { if (USoundBase* S = Heard(N)) UGameplayStatics::PlaySound2D(this, S, V, Pt); }
void AHeroMap::Step(const FVector& P, float V, bool bLand)
{
	FString N = TEXT("StepStone"); const FVector q(P.Y*.01, P.X*.01, 0); if (const auto* F = Feet.Find(FBarrow::Zone(P))) N = F->Key; if (FBarrow::Water(P)) N = TEXT("StepWater"); if (bLand && N == TEXT("StepWater")) Play(FString::Printf(TEXT("Splash%d"), FMath::RandRange(1, 3)), P, V, FMath::FRandRange(.95f, 1.05f), 45.f); else if (bLand) Play(N == TEXT("StepGrass") ? TEXT("LandGrass") : TEXT("LandStone"), P, V, FMath::FRandRange(.94f, 1.04f), 45.f); else Play(FString::Printf(TEXT("%s%d"), *N, FMath::RandRange(1, 5)), P, V, FMath::FRandRange(.94f, 1.05f), 38.f);
}
/** voices of the places, and the small lamps, from Content/Barrow/Data/life.txt */
void AHeroMap::Life()
{
	TArray<FString> L; FFileHelper::LoadFileToStringArray(L, *(FPaths::ProjectContentDir() / TEXT("Under/Data/life.txt"))); auto Zs = [](const FString& S, TFunctionRef<void(int32)> Do) { TArray<FString> A; S.ParseIntoArray(A, TEXT(",")); for (FString& z : A) { z.ReplaceInline(TEXT("_"), TEXT(" ")); const int32 k = FBarrow::Find(*z); if (k >= 0) Do(k); } };
	for (const FString& s : L)
	{
		TArray<FString> W; s.ParseIntoArray(W, TEXT(" ")); if (W.Num() < 4) continue; auto F = [&](int32 i) { return W.IsValidIndex(i) ? FCString::Atof(*W[i]) : 0.f; };
		if (W[0] == TEXT("BED")) { FBed B; B.Name = W[1]; B.V = F(2); Zs(W[3], [&](int32 z) { B.Z.Add(z); }); Beds.Add(B); USoundBase* S = Heard(B.Name); UAudioComponent* C = nullptr; if (S) { if (USoundWave* Wv = Cast<USoundWave>(S)) Wv->bLooping = true; C = NewObject<UAudioComponent>(this); C->SetSound(S); C->bAutoActivate = false; C->bAllowSpatialization = false; C->SetupAttachment(RootComponent); C->RegisterComponent(); } BedC.Add(C); }
		else if (W[0] == TEXT("STEP")) Zs(W[3], [&](int32 z) { if (W[1] != TEXT("StepWater") && W[1] != TEXT("StepWood") && !Feet.Contains(z)) Feet.Add(z, { W[1], FCString::Atoi(*W[2]) }); });
		else if (W[0] == TEXT("LOOP")) { Voices.Add({ W[1], FBarrow::W(F(2), F(3), F(4)), F(5), F(6) }); Loops.Add(nullptr); }
		else if (W[0] == TEXT("SHOT")) Shots.Add({ W[1], FBarrow::W(F(2), F(3), F(4)), F(5), F(6) });
		else if (W[0] == TEXT("LAMP")) { UPointLightComponent* P = NewObject<UPointLightComponent>(this); P->SetMobility(EComponentMobility::Movable); P->SetupAttachment(RootComponent); P->SetWorldLocation(FBarrow::W(F(1), F(2), F(3))); P->SetLightColor(FLinearColor(F(4), F(5), F(6))); P->SetIntensityUnits(ELightUnits::Candelas); P->SetIntensity(F(7)); P->SetAttenuationRadius(F(8)*100.f); P->SetCastShadows(false); P->SetSourceRadius(45.f); P->MaxDrawDistance = 5200.f; P->MaxDistanceFadeRange = 900.f; P->RegisterComponent(); Lamps.Add(P); }
	}
	UE_LOG(LogTemp, Display, TEXT("HERO map: %d voices, %d beds, %d lamps, %d kinds of ground"), Voices.Num(), Beds.Num(), Lamps.Num(), Feet.Num());
}
/** only what is near enough to be heard is playing */
void AHeroMap::Hear(float Dt)
{
	const APlayerController* PC = GetWorld()->GetFirstPlayerController(); if (!PC || !PC->PlayerCameraManager || GetNetMode() == NM_DedicatedServer) return; const FVector E = PC->PlayerCameraManager->GetCameraLocation(); const int32 z = FBarrow::Zone(PC->GetPawn() ? PC->GetPawn()->GetActorLocation() : E); FRandomStream R(FMath::Rand());
	for (int32 i = 0; i < Beds.Num(); i++) { FBed& B = Beds[i]; UAudioComponent* C = BedC[i]; if (!C) continue; const float To = B.Z.Contains(z) ? B.V : 0.f; if (z >= 0) B.Now = FMath::FInterpConstantTo(B.Now, To, Dt, .67f); if (B.Now > .01f) { if (!C->IsPlaying()) C->Play(R.FRandRange(0.f, 30.f)); C->SetVolumeMultiplier(B.Now); } else if (C->IsPlaying()) C->Stop(); }
	if ((HearT -= Dt) < 0.f) { HearT = .3f; for (int32 i = 0; i < Voices.Num(); i++) { FVoice& v = Voices[i]; const float d = float(FVector::Dist(E, v.P)), M = v.R*100.f; UAudioComponent* C = Loops[i]; const bool b = C && C->IsPlaying(); if (!b && d < M*1.05f) { if (!C) { USoundBase* S = Heard(v.Name); if (!S) continue; if (USoundWave* Wv = Cast<USoundWave>(S)) Wv->bLooping = true; C = NewObject<UAudioComponent>(this); C->SetSound(S); C->bAutoActivate = false; C->AttenuationSettings = Range(v.R); C->SetupAttachment(RootComponent); C->RegisterComponent(); C->SetWorldLocation(v.P); C->SetVolumeMultiplier(v.V); C->SetPitchMultiplier(R.FRandRange(.94f, 1.06f)); Loops[i] = C; } C->Play(R.FRandRange(0.f, 25.f)); } else if (b && d > M*1.25f) C->Stop(); } }
	auto Shot = [&](const TCHAR* N, float Pt) { for (const FVoice& v : Shots) if (v.Name == N && FVector::Dist(E, v.P) < v.R*110.f) Play(v.Name, v.P, v.V, Pt, v.R); }; auto One_ = [&](const TCHAR* N) { TArray<int32> L; for (int32 i = 0; i < Shots.Num(); i++) if (Shots[i].Name == N) L.Add(i); if (L.Num()) { const FVoice& v = Shots[L[R.RandRange(0, L.Num() - 1)]]; Play(v.Name, v.P, v.V, R.FRandRange(.95f, 1.05f), v.R); } };
}
void AHeroMap::Throw(const FString& Mesh, const FVector& At, const FVector& V, float Size) { UStaticMesh* M = MeshOf(Mesh); if (!M || Bits.Num() > 90) return; UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this); C->SetMobility(EComponentMobility::Movable); C->SetStaticMesh(M); C->SetCollisionEnabled(ECollisionEnabled::NoCollision); C->SetupAttachment(RootComponent); C->SetWorldLocationAndRotation(At, FRotator(FMath::FRandRange(0.f, 360.f), FMath::FRandRange(0.f, 360.f), 0)); C->SetWorldScale3D(FVector(Size)); C->RegisterComponent(); Bits.Add(C); FBit b; b.V = V; b.W = FRotator(FMath::FRandRange(-400.f, 400.f), FMath::FRandRange(-400.f, 400.f), FMath::FRandRange(-300.f, 300.f)); b.S = Size; BitM.Add(b); }
void AHeroMap::Set(int32 i, bool bShut, bool bSudden) { if (i < 0 || i > 3) return;
	if (!bSudden && bShown)
	{
		// the moment itself: roots burst apart or grow back, a gate falls, climbs or is smashed
		const FVector M = FBarrow::Mid(i); const FBox2D F = FBarrow::Foot(i); AHeroFx* Fx = AHeroFx::Get(GetWorld()); if (i < 2) { if (!bShut) Play(TEXT("WallBreak"), M, 1.f, 1.f, 130.f); if (!bShut) { for (int k = 0; k < 40; k++) Throw(FString::Printf(TEXT("SM_U_Chunk%d"), 1 + k%3), FVector(FMath::FRandRange(F.Min.X, F.Max.X), FMath::FRandRange(F.Min.Y, F.Max.Y), M.Z + FMath::FRandRange(30.f, 420.f)), FMath::VRand()*FMath::FRandRange(180.f, 620.f) + FVector(0, 0, 260), FMath::FRandRange(.6f, 1.9f)); if (Fx) { Fx->Dust(M + FVector(0, 0, 150), 230, 26, 900, 220, PalStone, 1.8f, 120); Fx->Dust(M, 260, 14, 700, 170, PalSand, 1.4f, 60); Fx->Sparks(M + FVector(0, 0, 200), FVector::UpVector, 18, 900, 600, PalGold, 1.2f, .7f); Fx->Shake(M, .5f, 3200); } } }
		else { Play(bShut ? TEXT("GateDrop") : TEXT("GateRise"), M, 1.f, 1.f, 120.f); Play(TEXT("ChainPull"), M, .9f, 1.f); if (Fx && bShut) Fx->Shake(M, .25f, 1800); }
	} if (bShut) FBarrow::Shut |= 1 << i; else FBarrow::Shut &= ~(1 << i); if (Blocks.IsValidIndex(i) && Blocks[i]) Blocks[i]->SetCollisionEnabled(bShut ? ECollisionEnabled::QueryAndPhysics : ECollisionEnabled::NoCollision); if (bSudden) Down[i] = bShut ? 1.f : 0.f; }
void AHeroMap::Wake(int32 i, float K_, bool bAwake) { if (i == 0 || i == 1) WakeTo[i] = K_; }
void AHeroMap::Pen(bool bSouth, bool bNorth)
{
	for (int32 i = 0; i < 2; i++) { const bool b = i ? bNorth : bSouth; if (b == FBarrow::bPen[i]) continue; FBarrow::bPen[i] = b; PenV[i] = 0.f; for (UBoxComponent* B : DoorBox) if (B && (B->GetComponentLocation().X > 0.) == (i == 1)) B->SetCollisionEnabled(b ? ECollisionEnabled::QueryAndPhysics : ECollisionEnabled::NoCollision); if (b) { PenK[i] = 1.f; continue; } const FVector P = FBarrow::W(0, FBarrow::GateAt[i], FBarrow::GateFoot); Play(TEXT("GateRise"), P + FVector(0, 0, 200), 1.f, .82f, 150.f); Play(TEXT("ChainPull"), P + FVector(0, 0, 500), 1.f, .9f, 90.f); if (AHeroFx* Fx = AHeroFx::Get(GetWorld())) for (int k = -1; k < 2; k++) { Fx->Dust(P + FVector(0, k*790., 10), 230, 12, 420, 120, PalSand, 1.4f, 50); Fx->Dust(P + FVector(0, k*790., 470), 220, 7, 160, 90, PalStone, 1.2f, -40); } }
}
void AHeroMap::HitField(const FVector& P, float Power) { HitP = P; HitW = FMath::Max(HitW, Power); }
void AHeroMap::Tick(float Dt)
{ CSV_SCOPED_TIMING_STAT(Hero, Map);
	Super::Tick(Dt); if (!bShown) return; Clock += Dt;
	for (int32 i = 0; i < 4; i++) { Shiver[i] = FMath::Max(0.f, Shiver[i] - Dt*4.f); const bool b = (FBarrow::Shut >> i) & 1; if (i < 2) Down[i] = FMath::FInterpTo(Down[i], b ? 1.f : 0.f, Dt, b ? 2.2f : 18.f); else if (b) { Vel[i] += 3.2f*Dt; Down[i] += Vel[i]*Dt; if (Down[i] >= 1.f) { Down[i] = 1.f; Vel[i] = Vel[i] > .5f ? -Vel[i]*.12f : 0.f; } } else { Vel[i] = 0.f; Down[i] = FMath::FInterpConstantTo(Down[i], 0.f, Dt, .42f); }
		if (Things.IsValidIndex(i) && Things[i]) { const FVector M = FBarrow::Mid(i); if (i < 2) { Things[i]->SetVisibility(b); Things[i]->SetWorldLocation(M + FVector(FMath::Sin(Clock*83.f)*4.f*Shiver[i], FMath::Sin(Clock*71.f)*3.f*Shiver[i], 0)); } else Things[i]->SetWorldLocation(M + FVector(FMath::Sin(Clock*70.f)*3.f*Shiver[i], 0, 455.f*(1.f - Down[i]))); } }
	// up with a heave: slow while the weight comes off the ground, then quick, and a knock at the top
	for (int32 i = 0; i < 2; i++) if (!FBarrow::bPen[i] && PenK[i] > 0.f) { PenV[i] = FMath::Min(PenV[i] + Dt*1.5f, 1.05f); PenK[i] = FMath::Max(0.f, PenK[i] - PenV[i]*Dt); } for (int32 i = 0; i < FMath::Min(Doors.Num(), 2); i++) if (Doors[i]) { const bool bSee = PenK[i] > .002f; if (Doors[i]->IsVisible() != bSee) Doors[i]->SetVisibility(bSee); if (bSee) Doors[i]->SetWorldLocation(FBarrow::W(0, FBarrow::GateAt[i], FBarrow::GateFoot) + FVector(0, 0, 500.f*(1.f - PenK[i]) + (PenK[i] < 1.f && !FBarrow::bPen[i] ? 1.6f*FMath::Sin(Clock*61.f)*PenK[i] : 0.f))); }
	for (int32 i = 0; i < 2; i++) WakeK[i] = FMath::FInterpTo(WakeK[i], WakeTo[i], Dt, 2.5f);
	for (int32 k = Bits.Num() - 1; k >= 0; k--) { FBit& b = BitM[k]; b.T += Dt; b.V.Z -= 980.*1.3*Dt; FVector P = Bits[k]->GetComponentLocation() + b.V*Dt; const float g = FBarrow::Ground(P); if (P.Z < g + 6. && b.V.Z < 0.) { P.Z = g + 6.; b.V *= FVector(.5, .5, -.28); b.W *= .5f; if (FMath::Abs(b.V.Z) < 45.) { b.V = FVector::ZeroVector; b.W = FRotator::ZeroRotator; } } Bits[k]->SetWorldLocationAndRotation(P, Bits[k]->GetComponentRotation() + b.W*Dt); if (b.T > 3.4f) Bits[k]->SetWorldScale3D(FVector(b.S*FMath::Max(0.f, 1.f - (b.T - 3.4f)/.6f))); if (b.T > 4.f) { Bits[k]->DestroyComponent(); Bits.RemoveAt(k); BitM.RemoveAt(k); } }
	Hear(Dt); if (!Live) return; HitW = FMath::Max(0.f, HitW - Dt*.9f); auto S = [&](const TCHAR* N, float v) { UKismetMaterialLibrary::SetScalarParameterValue(this, Live, N, v); };
	S(TEXT("Wind"), .95f + .35f*FMath::Sin(Clock*.23f) + .2f*FMath::Sin(Clock*.61f + 1.f)); S(TEXT("WakeA"), WakeK[0]); S(TEXT("WakeB"), WakeK[1]);
	if (const APawn* P = UGameplayStatics::GetPlayerPawn(this, 0)) UKismetMaterialLibrary::SetVectorParameterValue(this, Live, TEXT("Hero"), FLinearColor(P->GetActorLocation())); UKismetMaterialLibrary::SetVectorParameterValue(this, Live, TEXT("Hit"), FLinearColor(HitP.X, HitP.Y, HitP.Z, HitW));
}
UAudioComponent* AHeroMap::Hold(const TCHAR* Name, float Rg) { USoundBase* S = Heard(Name); if (!S) return nullptr; if (USoundWave* W = Cast<USoundWave>(S)) W->bLooping = true; UAudioComponent* C = NewObject<UAudioComponent>(this); C->SetSound(S); C->bAutoActivate = false; C->AttenuationSettings = Range(Rg); C->SetupAttachment(RootComponent); C->RegisterComponent(); return C; }
