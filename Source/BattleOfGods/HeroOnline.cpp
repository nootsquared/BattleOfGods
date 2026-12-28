#include "HeroOnline.h"
#include <string>
#include "Misc/ConfigCacheIni.h"
#include "EOSShared.h"
#include "IEOSSDKManager.h"
#include "SocketSubsystemEOS.h"
#include "SocketSubsystemEOSUtils.h"
#include "eos_sdk.h"
#include "eos_common.h"
#include "eos_connect.h"
#include "eos_lobby.h"

namespace
{
	const TCHAR* Letters = TEXT("ABCDEFGHJKLMNPQRSTUVWXYZ23456789");        // no I, O, 0 or 1: they get misread
	FString Id(const TCHAR* K) { FString V; GConfig->GetString(TEXT("BattleOfGods.Online"), K, V, GEngineIni); V.TrimStartAndEndInline(); return V; }
	class FUtils : public ISocketSubsystemEOSUtils { public: EOS_ProductUserId Me = nullptr; virtual EOS_ProductUserId GetLocalUserId() override { return Me; } virtual FString GetSessionId() override { return FString(); } virtual FName GetSubsystemInstanceName() override { return NAME_None; } virtual bool IsLoggedIn() override { return Me != nullptr; } };
}
struct FHeroOnline::FGuts { IEOSPlatformHandlePtr P; TSharedPtr<FUtils, ESPMode::ThreadSafe> Utils; TSharedPtr<FSocketSubsystemEOS> Sockets; EOS_HConnect Connect = nullptr; EOS_HLobby Lobby = nullptr; std::string LobbyId; FString Code; bool bOpening = false; int32 Ask = 0; EOS_HLobbySearch Search = nullptr; TFunction<void(const FString&, const FString&)> Then; TArray<FString> Not; int32 Place = -1, Said = -1; EOS_NotificationId Fresh = 0; };
struct FHeroOnlineCalls
{
	static void Say(const TCHAR* What, EOS_EResult R) { UE_LOG(LogTemp, Display, TEXT("HERO online: %s %hs"), What, EOS_EResult_ToString(R)); }
	static void In(EOS_ProductUserId Me) { FHeroOnline& O = FHeroOnline::Get(); O.G->Utils->Me = Me; if (!O.G->Sockets) { O.G->Sockets = MakeShared<FSocketSubsystemEOS>(O.G->P, O.G->Utils); FString E; O.G->Sockets->Init(E); } O.bReady = true; O.Trouble.Reset(); }
	static void Fail(const TCHAR* What, EOS_EResult R) { FHeroOnline& O = FHeroOnline::Get(); Say(What, R); O.bReady = false; O.bAsked = false; O.AskAgain = FPlatformTime::Seconds() + 15.; O.Trouble = TEXT("Can't reach the online service"); }
	static void EOS_CALL Device(const EOS_Connect_CreateDeviceIdCallbackInfo* D) { if (D->ResultCode == EOS_EResult::EOS_Success || D->ResultCode == EOS_EResult::EOS_DuplicateNotAllowed) FHeroOnline::Get().Login(); else Fail(TEXT("guest identity"), D->ResultCode); }
	static void EOS_CALL Gone(const EOS_Connect_DeleteDeviceIdCallbackInfo* D) { Say(TEXT("new guest"), D->ResultCode); FHeroOnline::Get().NewId(); }
	static void EOS_CALL Logged(const EOS_Connect_LoginCallbackInfo* D)
	{
		FHeroOnline& O = FHeroOnline::Get(); if (!O.G) return; if (D->ResultCode == EOS_EResult::EOS_Success) { Say(TEXT("signed in"), D->ResultCode); In(D->LocalUserId); return; }
		if (D->ResultCode == EOS_EResult::EOS_InvalidUser && D->ContinuanceToken) { EOS_Connect_CreateUserOptions U = {}; U.ApiVersion = 1; U.ContinuanceToken = D->ContinuanceToken; EOS_Connect_CreateUser(O.G->Connect, &U, nullptr, &Made); return; } Fail(TEXT("sign in"), D->ResultCode);
	}
	static void EOS_CALL Made(const EOS_Connect_CreateUserCallbackInfo* D) { if (!FHeroOnline::Get().G) return; if (D->ResultCode == EOS_EResult::EOS_Success) { Say(TEXT("first visit, signed in"), D->ResultCode); In(D->LocalUserId); } else Fail(TEXT("first visit"), D->ResultCode); }
	static void EOS_CALL Stale(const EOS_Connect_AuthExpirationCallbackInfo*) { FHeroOnline::Get().Login(); }
	static void EOS_CALL Opened(const EOS_Lobby_CreateLobbyCallbackInfo* D)
	{
		FHeroOnline& O = FHeroOnline::Get(); if (!O.G) return; O.G->bOpening = false; Say(TEXT("lobby opened"), D->ResultCode); if (D->ResultCode != EOS_EResult::EOS_Success) { O.Trouble = TEXT("The code only works nearby right now"); return; } O.G->LobbyId = D->LobbyId; if (O.G->Code.IsEmpty()) { O.Close(); return; }
		Tag("CODE", O.G->Code); O.G->Said = -1;
	}
	/** one word about the lobby that everybody who looks for one can read */
	static void Tag(const char* Key, const FString& What)
	{
		FHeroOnline& O = FHeroOnline::Get(); if (!O.G || O.G->LobbyId.empty()) return; EOS_Lobby_UpdateLobbyModificationOptions M = {}; M.ApiVersion = 1; M.LocalUserId = O.G->Utils->Me; M.LobbyId = O.G->LobbyId.c_str(); EOS_HLobbyModification H = nullptr; if (EOS_Lobby_UpdateLobbyModification(O.G->Lobby, &M, &H) != EOS_EResult::EOS_Success) return; const FTCHARToUTF8 C(*What);
		EOS_Lobby_AttributeData A = {}; A.ApiVersion = 1; A.Key = Key; A.Value.AsUtf8 = C.Get(); A.ValueType = EOS_ELobbyAttributeType::EOS_AT_STRING; EOS_LobbyModification_AddAttributeOptions Ad = {}; Ad.ApiVersion = 2; Ad.Attribute = &A; Ad.Visibility = EOS_ELobbyAttributeVisibility::EOS_LAT_PUBLIC; EOS_LobbyModification_AddAttribute(H, &Ad); EOS_Lobby_UpdateLobbyOptions U = {}; U.ApiVersion = 1; U.LobbyModificationHandle = H; EOS_Lobby_UpdateLobby(O.G->Lobby, &U, nullptr, &Coded); EOS_LobbyModification_Release(H);
	}
	static void EOS_CALL Coded(const EOS_Lobby_UpdateLobbyCallbackInfo* D) { Say(TEXT("code published"), D->ResultCode); if (D->ResultCode != EOS_EResult::EOS_Success && D->ResultCode != EOS_EResult::EOS_Sessions_OutOfSync) FHeroOnline::Get().Trouble = TEXT("The code only works nearby right now"); }
	static void EOS_CALL Shut(const EOS_Lobby_DestroyLobbyCallbackInfo* D) { Say(TEXT("lobby closed"), D->ResultCode); }
	static void EOS_CALL Found(const EOS_LobbySearch_FindCallbackInfo* D)
	{
		FHeroOnline& O = FHeroOnline::Get(); if (!O.G || !O.G->Search || int32(PTRINT(D->ClientData)) != O.G->Ask) return; Say(TEXT("search"), D->ResultCode); FString At, Cd; EOS_LobbySearch_GetSearchResultCountOptions N = {}; N.ApiVersion = 1;
		if (D->ResultCode == EOS_EResult::EOS_Success) for (uint32_t i = 0; i < EOS_LobbySearch_GetSearchResultCount(O.G->Search, &N) && At.IsEmpty(); i++) { EOS_LobbySearch_CopySearchResultByIndexOptions C = {}; C.ApiVersion = 1; C.LobbyIndex = i; EOS_HLobbyDetails L = nullptr; if (EOS_LobbySearch_CopySearchResultByIndex(O.G->Search, &C, &L) == EOS_EResult::EOS_Success) { EOS_LobbyDetails_GetLobbyOwnerOptions W = {}; W.ApiVersion = 1; if (const EOS_ProductUserId Who = EOS_LobbyDetails_GetLobbyOwner(L, &W); Who && Who != O.G->Utils->Me) { char B[EOS_PRODUCTUSERID_MAX_LENGTH + 1]; int32_t Ln = sizeof(B); if (EOS_ProductUserId_ToString(Who, B, &Ln) == EOS_EResult::EOS_Success) At = FString::Printf(TEXT("[EOS:%s]"), UTF8_TO_TCHAR(B)); if (O.G->Not.Contains(At)) At.Reset(); EOS_LobbyDetails_CopyAttributeByKeyOptions K = {}; K.ApiVersion = 1; K.AttrKey = "CODE"; EOS_Lobby_Attribute* T = nullptr; if (!At.IsEmpty() && EOS_LobbyDetails_CopyAttributeByKey(L, &K, &T) == EOS_EResult::EOS_Success && T) { if (T->Data && T->Data->ValueType == EOS_ELobbyAttributeType::EOS_AT_STRING) Cd = FHeroOnline::Clean(UTF8_TO_TCHAR(T->Data->Value.AsUtf8)); EOS_Lobby_Attribute_Release(T); } } EOS_LobbyDetails_Release(L); } }
		EOS_LobbySearch_Release(O.G->Search); O.G->Search = nullptr; auto Then = MoveTemp(O.G->Then); O.G->Then = nullptr; if (Then) Then(At, Cd);
	}
};
FHeroOnline& FHeroOnline::Get() { static FHeroOnline O; return O; }
FString FHeroOnline::NewCode() { FString C; const FGuid U = FGuid::NewGuid(); for (int32 i = 0; i < Len; i++) C.AppendChar(Letters[(U[i%4] >> (5*(i/4) + 3)) & 31]); return C; }
FString FHeroOnline::Clean(const FString& In, int32 Max) { FString C; for (TCHAR c : In.ToUpper()) { if (FCString::Strchr(Letters, c)) C.AppendChar(c); if (C.Len() >= Max) break; } return C; }
bool FHeroOnline::Has() const { static const bool b = !Id(TEXT("ProductId")).IsEmpty() && !Id(TEXT("SandboxId")).IsEmpty() && !Id(TEXT("DeploymentId")).IsEmpty() && !Id(TEXT("ClientId")).IsEmpty() && !Id(TEXT("ClientSecret")).IsEmpty(); return b; }
void FHeroOnline::Wake()
{
	if (bReady || bAsked || !Has() || FPlatformTime::Seconds() < AskAgain) return; bAsked = true; IEOSSDKManager* M = IEOSSDKManager::Get(); if (!M || !M->IsInitialized()) { Trouble = TEXT("The online service did not start"); return; }
	if (!G) { G = MakeShared<FGuts>(); G->Utils = MakeShared<FUtils, ESPMode::ThreadSafe>(); FEOSSDKPlatformConfig C; C.Name = TEXT("BattleOfGods"); C.ProductId = Id(TEXT("ProductId")); C.SandboxId = Id(TEXT("SandboxId")); C.DeploymentId = Id(TEXT("DeploymentId")); C.ClientId = Id(TEXT("ClientId")); C.ClientSecret = Id(TEXT("ClientSecret")); C.bDisableOverlay = C.bDisableSocialOverlay = true; C.bEnableRTC = false; C.bLoadingInEditor = GIsEditor; M->AddPlatformConfig(C, true); G->P = M->CreatePlatform(C.Name); if (!G->P) { G.Reset(); bAsked = false; AskAgain = FPlatformTime::Seconds() + 30.; Trouble = TEXT("The online service refused the game's ids"); return; } G->Connect = EOS_Platform_GetConnectInterface(*G->P); G->Lobby = EOS_Platform_GetLobbyInterface(*G->P); EOS_Connect_AddNotifyAuthExpirationOptions N = {}; N.ApiVersion = 1; G->Fresh = EOS_Connect_AddNotifyAuthExpiration(G->Connect, &N, nullptr, &FHeroOnlineCalls::Stale); }
#if !UE_BUILD_SHIPPING
	// for the tests: a second copy on this machine comes in as somebody else
	if (FParse::Param(FCommandLine::Get(), TEXT("FreshId"))) { EOS_Connect_DeleteDeviceIdOptions X = {}; X.ApiVersion = 1; EOS_Connect_DeleteDeviceId(G->Connect, &X, nullptr, &FHeroOnlineCalls::Gone); return; }
#endif
	NewId();
}
void FHeroOnline::NewId()
{
	if (!G) return; EOS_Connect_CreateDeviceIdOptions D = {}; D.ApiVersion = 1; D.DeviceModel = PLATFORM_MAC ? "Mac" : "PC"; EOS_Connect_CreateDeviceId(G->Connect, &D, nullptr, &FHeroOnlineCalls::Device);
}
void FHeroOnline::Login() { if (!G) return; EOS_Connect_Credentials C = {}; C.ApiVersion = 1; C.Token = nullptr; C.Type = EOS_EExternalCredentialType::EOS_ECT_DEVICEID_ACCESS_TOKEN; EOS_Connect_UserLoginInfo U = {}; U.ApiVersion = 2; U.DisplayName = "Player"; EOS_Connect_LoginOptions L = {}; L.ApiVersion = 2; L.Credentials = &C; L.UserLoginInfo = &U; EOS_Connect_Login(G->Connect, &L, nullptr, &FHeroOnlineCalls::Logged); }
void FHeroOnline::Sleep() { if (!G) return; Close(); bReady = false; if (G->Fresh) EOS_Connect_RemoveNotifyAuthExpiration(G->Connect, G->Fresh); bAsked = false;
	Last = G; G.Reset();        // kept for now: the engine lets go of the match's connection after this and still needs the sockets then
}
void FHeroOnline::End() { Sleep(); if (Last && Last->Sockets) { Last->Sockets->Shutdown(); Last->Sockets.Reset(); } Last.Reset(); }
void FHeroOnline::Open(const FString& Code, int32 Max)
{
	if (!bReady || G->bOpening) return; G->Code = Code; G->bOpening = true; EOS_Lobby_CreateLobbyOptions C = {}; C.ApiVersion = 10; C.LocalUserId = G->Utils->Me; C.MaxLobbyMembers = Max; C.PermissionLevel = EOS_ELobbyPermissionLevel::EOS_LPL_PUBLICADVERTISED; C.BucketId = "BattleOfGods1"; C.bDisableHostMigration = EOS_TRUE; EOS_Lobby_CreateLobby(G->Lobby, &C, nullptr, &FHeroOnlineCalls::Opened);
}
void FHeroOnline::Close() { if (!G) return; G->Code.Reset(); if (G->LobbyId.empty()) return; EOS_Lobby_DestroyLobbyOptions D = {}; D.ApiVersion = 1; D.LocalUserId = G->Utils->Me; D.LobbyId = G->LobbyId.c_str(); EOS_Lobby_DestroyLobby(G->Lobby, &D, nullptr, &FHeroOnlineCalls::Shut); G->LobbyId.clear(); }
void FHeroOnline::Mark(bool bPlace) { if (!G || G->LobbyId.empty() || G->bOpening || G->Said == int32(bPlace)) return; G->Said = bPlace; FHeroOnlineCalls::Tag("QUICK", bPlace ? TEXT("1") : TEXT("0")); }
void FHeroOnline::Find(const FString& Code, TFunction<void(const FString&)> Then) { if (G) G->Not.Reset(); Search("CODE", Code, 1, [T = MoveTemp(Then)](const FString& At, const FString&) { T(At); }); }
void FHeroOnline::FindQuick(const TArray<FString>& Not, TFunction<void(const FString&, const FString&)> Then) { if (G) G->Not = Not; Search("QUICK", TEXT("1"), 10, MoveTemp(Then)); }
void FHeroOnline::Search(const char* Key, const FString& What, int32 Most, TFunction<void(const FString&, const FString&)> Then)
{
	if (!bReady) { Then(FString(), FString()); return; } if (G->Search) { EOS_LobbySearch_Release(G->Search); G->Search = nullptr; } G->Ask++; EOS_Lobby_CreateLobbySearchOptions S = {}; S.ApiVersion = 1; S.MaxResults = Most; if (EOS_Lobby_CreateLobbySearch(G->Lobby, &S, &G->Search) != EOS_EResult::EOS_Success) { G->Search = nullptr; Then(FString(), FString()); return; }
	const FTCHARToUTF8 C(*What); EOS_Lobby_AttributeData A = {}; A.ApiVersion = 1; A.Key = Key; A.Value.AsUtf8 = C.Get(); A.ValueType = EOS_ELobbyAttributeType::EOS_AT_STRING; EOS_LobbySearch_SetParameterOptions P = {}; P.ApiVersion = 1; P.Parameter = &A; P.ComparisonOp = EOS_EComparisonOp::EOS_CO_EQUAL; EOS_LobbySearch_SetParameter(G->Search, &P); G->Then = MoveTemp(Then); EOS_LobbySearch_FindOptions F = {}; F.ApiVersion = 1; F.LocalUserId = G->Utils->Me; EOS_LobbySearch_Find(G->Search, &F, reinterpret_cast<void*>(PTRINT(G->Ask)), &FHeroOnlineCalls::Found);
}
