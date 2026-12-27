#include "HeroBeacon.h"
#include "HeroOnline.h"
#include "Common/UdpSocketBuilder.h"
#include "IPAddress.h"
#include "Misc/CommandLine.h"
#include "Interfaces/IPv4/IPv4Address.h"
#include "Interfaces/IPv4/IPv4Endpoint.h"
#include "SocketSubsystem.h"
#include "Sockets.h"

namespace { constexpr int32 CallPort = 7787; const char Sign[] = "BATTLEOFGODS3"; /** several copies on one machine, for the tests: each has its own 127.0.0.x */ FIPv4Address Own_() { static const FIPv4Address A = [] { FString S; FIPv4Address q = FIPv4Address::Any; FParse::Value(FCommandLine::Get(), TEXT("MULTIHOME="), S); return S.StartsWith(TEXT("127.")) && FIPv4Address::Parse(S, q) ? q : FIPv4Address::Any; }(); return A; } }
void FHeroBeacon::Quiet() { if (ISocketSubsystem* S = ISocketSubsystem::Get(PLATFORM_SOCKETSUBSYSTEM)) for (FSocket** X : { &Mouth, &Ear }) if (*X) { (*X)->Close(); S->DestroySocket(*X); *X = nullptr; } Seen.Reset(); }
// the address people on the same network can reach: home ranges first, never a sleeping adapter's 169.254 one
FString FHeroBeacon::MyAddress()
{
	static FString Best; static double At = -99.; const double N = FPlatformTime::Seconds(); if (N - At < 5.) return Best; At = N; if (FCString::Strifind(FCommandLine::Get(), TEXT("MULTIHOME=127"))) return Best = Own_().ToString();
	ISocketSubsystem* S = ISocketSubsystem::Get(PLATFORM_SOCKETSUBSYSTEM); if (!S) return Best; TArray<TSharedPtr<FInternetAddr>> All; S->GetLocalAdapterAddresses(All); int32 Top = 0; Best = TEXT("not found");
	for (const TSharedPtr<FInternetAddr>& A : All) { const FString X = A->ToString(false); if (X.Contains(TEXT(":")) || X.StartsWith(TEXT("127.")) || X.StartsWith(TEXT("169.254."))) continue; const int32 R = X.StartsWith(TEXT("192.168.")) ? 4 : X.StartsWith(TEXT("10.")) ? 3 : X.StartsWith(TEXT("172.")) ? 2 : 1; if (R > Top) { Top = R; Best = X; } } return Best;
}
void FHeroBeacon::Call(int32 GamePort, int32 In, int32 Max, const FString& Code, bool bFight, bool bQuick)
{
	const double N = FPlatformTime::Seconds(); if (N < Next) return; Next = N + 1.; const FIPv4Address Ot = Own_(); if (!Mouth) Mouth = Ot == FIPv4Address::Any ? FUdpSocketBuilder(TEXT("ArenaCall")).AsNonBlocking().WithBroadcast().Build() : FUdpSocketBuilder(TEXT("ArenaCall")).AsNonBlocking().BoundToAddress(Ot).Build(); if (!Mouth) return;
	const FTCHARToUTF8 M(*FString::Printf(TEXT("%hs|%d|%d|%d|%s|%d|%d"), Sign, GamePort, In, Max, *Code, bFight ? 1 : 0, bQuick ? 1 : 0)); FIPv4Address Own = FIPv4Address::InternalLoopback; if (FIPv4Address::Parse(MyAddress(), Own) && !Own.IsLoopbackAddress()) Own.D = 255; else Own = FIPv4Address::InternalLoopback;        // the whole network says it again on the right adapter, for machines that have several
	if (Ot != FIPv4Address::Any) { for (uint8 k = 1; k < 8; k++) { int32 Sent = 0; Mouth->SendTo(reinterpret_cast<const uint8*>(M.Get()), M.Length(), Sent, *FIPv4Endpoint(FIPv4Address(127, 0, 0, k), CallPort).ToInternetAddr()); } return; }
	for (const FIPv4Address& A : { FIPv4Address::LanBroadcast, FIPv4Address::InternalLoopback, Own }) { int32 Sent = 0; Mouth->SendTo(reinterpret_cast<const uint8*>(M.Get()), M.Length(), Sent, *FIPv4Endpoint(A, CallPort).ToInternetAddr()); }
}
void FHeroBeacon::Listen()
{
	const double N = FPlatformTime::Seconds(); if (!Ear) { if (N < Retry) return; Retry = N + 2.; Ear = FUdpSocketBuilder(TEXT("ArenaEar")).AsNonBlocking().AsReusable().BoundToEndpoint(FIPv4Endpoint(Own_(), CallPort)).Build(); } if (!Ear) return;
	// what arrives comes from a stranger: only the tag, a cleaned code and five numbers are read, nothing else it says is ever shown or run
	const TSharedRef<FInternetAddr> From = ISocketSubsystem::Get(PLATFORM_SOCKETSUBSYSTEM)->CreateInternetAddr(); uint8 Buf[128]; int32 Got = 0; for (int32 k = 0; k < 64 && Ear->RecvFrom(Buf, sizeof(Buf) - 1, Got, *From) && Got > 0; k++)
	{
		Buf[Got] = 0; TArray<FString> P; FString(UTF8_TO_TCHAR(reinterpret_cast<const char*>(Buf))).ParseIntoArray(P, TEXT("|")); if (P.Num() != 7 || P[0] != ANSI_TO_TCHAR(Sign)) continue; const int32 Gp = FCString::Atoi(*P[1]); const FString Cd = FHeroOnline::Clean(P[4]); if ((Gp && Gp < 1024) || Gp > 65535 || Cd.Len() != FHeroOnline::Len) continue;        // port 0: he is open through the internet service only
		 FString Ip = From->ToString(false); const FString At = FString::Printf(TEXT("%s:%d"), *Ip, Gp);
		FArenaSeen* A = Seen.FindByPredicate([&](const FArenaSeen& X) { return X.Code == Cd; }); if (!A && Seen.Num() < 6) A = &Seen.AddDefaulted_GetRef(); if (!A) continue; const bool bHome = At.StartsWith(TEXT("127.")) && !A->At.IsEmpty() && N - A->Last < 2.5; if (!bHome) A->At = At; A->Code = Cd; A->bFar = !Gp; A->bFight = P[5] == TEXT("1"); A->bQuick = P[6] == TEXT("1"); A->In = FMath::Clamp(FCString::Atoi(*P[2]), 0, 99); A->Max = FMath::Clamp(FCString::Atoi(*P[3]), 1, 99); A->Last = N;
	}
	Seen.RemoveAll([N](const FArenaSeen& X) { return N - X.Last > 4.; });
}
