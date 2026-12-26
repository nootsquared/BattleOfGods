#include "HeroHUD.h"
#include "Components/AudioComponent.h"
#include "TimerManager.h"
#include "HeroBeacon.h"
#include "HeroOnline.h"
#include "SocketSubsystem.h"
#include "HAL/PlatformApplicationMisc.h"
#include "Engine/NetDriver.h"
#include "HeroCharacter.h"
#include "HeroCast.h"
#include "HeroFoe.h"
#include "HeroFx.h"
#include "HeroMap.h"
#include "CanvasItem.h"
#include "Components/SkeletalMeshComponent.h"
#include "HeroLobby.h"
#if WITH_EDITOR
#include "AssetCompilingManager.h"
#endif
#include "Camera/CameraComponent.h"
#include "AudioDevice.h"
#include "CanvasItem.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/Canvas.h"
#include "Engine/Engine.h"
#include "Engine/Font.h"
#include "Engine/GameViewportClient.h"
#include "Engine/Texture2D.h"
#include "Engine/World.h"
#include "Engine/NetConnection.h"
#include "EngineUtils.h"
#include "Fonts/CompositeFont.h"
#include "Fonts/FontMeasure.h"
#include "Framework/Application/SlateApplication.h"
#include "GameFramework/GameUserSettings.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/CommandLine.h"
#include "Misc/ConfigCacheIni.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "Sound/SoundBase.h"
#include "TextureResource.h"
#include "TimerManager.h"
#include "ProfilingDebugging/CsvProfiler.h"
CSV_DECLARE_CATEGORY_EXTERN(Hero);

namespace
{
	const FLinearColor Ivory(.84f, .84f, .82f), Dim(.30f, .30f, .32f), Gold(.66f, .37f, .09f), Pale(.92f, .55f, .13f), InkC(.006f, .004f, .009f), Ours(.17f, .40f, .62f), Theirs(.70f, .10f, .065f), Rock(.0075f, .008f, .0105f), White = FLinearColor::White, OursL(.33f, .62f, .98f), TheirsL(.98f, .34f, .28f), HealL(.46f, .95f, .42f), HotC(.90f, .075f, .045f), Charge(.98f, .60f, .16f); constexpr float Sx = 780.f;
	FLinearColor Fa(FLinearColor C, float A) { C.A *= A; return C; } float Ease(float x) { x = 1.f - FMath::Clamp(x, 0.f, 1.f); return 1.f - x*x*x; } float Go(float A, float B, float R, float Dt) { return A + (B - A)*(1.f - FMath::Exp(-R*Dt)); }
	const FCastInfo Casts[CastN] = {
		{ TEXT("flame"), TEXT("Flame"), TEXT("Area damage up close"), TEXT("A stream of fire you steer for 2 to 3 seconds. Burns people, pushes them back and leaves the ground burning. Reaches 16 m."), 10.f, FLinearColor(.75f, .13f, .02f) },
		{ TEXT("snap"), TEXT("Snap"), TEXT("Makes space"), TEXT("Snap your fingers and everyone within 15 m is thrown right across the arena, shield or not. Shots in the air fly back too."), 13.f, FLinearColor(.55f, .24f, .05f) },
		{ TEXT("quake"), TEXT("Quake"), TEXT("Launches people"), TEXT("Stomp, and the ground breaks open for 10 m around you. Anyone on it goes up in the air, where they can't shield."), 12.f, FLinearColor(.40f, .15f, .06f) },
		{ TEXT("godfist"), TEXT("Godfist"), TEXT("Breaks shields"), TEXT("A giant golden fist flies 14 m from your hand and throws whoever it hits right across the arena. They can see it coming."), 15.f, FLinearColor(.60f, .30f, .04f) },
		{ TEXT("ice"), TEXT("Ice Burst"), TEXT("Freezes people"), TEXT("Freezes everyone within 5.6 m of where it lands and leaves the ground covered in ice. Any hit breaks the freeze."), 13.f, FLinearColor(.05f, .27f, .50f) },
		{ TEXT("tether"), TEXT("Golden Tether"), TEXT("Moves people"), TEXT("Whip a rope around a player up to 20 m away and swing them with your mouse. Let go and they fly. Right click yanks them over to you."), 14.f, FLinearColor(.55f, .30f, .05f) },
		{ TEXT("chain"), TEXT("Chain Arc"), TEXT("Punishes groups"), TEXT("Lightning that locks people up and jumps to whoever is within 10 m. Each jump hits harder."), 11.f, FLinearColor(.08f, .20f, .62f) },
		{ TEXT("volley"), TEXT("Stone Volley"), TEXT("Big damage on one spot"), TEXT("Tear three boulders out of the floor and throw them. Each one breaks open and hurts everyone within 3 m."), 12.f, FLinearColor(.28f, .20f, .18f) },
		{ TEXT("heaven"), TEXT("Heaven's Eye"), TEXT("Sniping"), TEXT("A long weapon made of light. Aim down the sights and take one strong shot. It knocks people off their feet."), 17.f, FLinearColor(.55f, .33f, .08f) },
		{ TEXT("judgment"), TEXT("Judgment"), TEXT("Shuts down any spot"), TEXT("Open the map and pick a spot. A pillar of light lands there a second later."), 22.f, FLinearColor(.62f, .40f, .10f) },
		{ TEXT("seeker"), TEXT("Seeker Motes"), TEXT("Pressure without aiming"), TEXT("Three lights chase the player you lock on to and make them stagger. They can be shot down."), 12.f, FLinearColor(.50f, .27f, .05f) },
		{ TEXT("comet"), TEXT("Comet"), TEXT("Gets you across the map"), TEXT("Launch into the sky, hang for a beat to aim, then crash down far away."), 24.f, FLinearColor(.70f, .15f, .03f) },
		{ TEXT("ash"), TEXT("Ash Breath"), TEXT("Blocks sight"), TEXT("Sweep your hand and pour thick ash wherever you look. It hangs for 9 seconds. Fire sets it off."), 15.f, FLinearColor(.24f, .20f, .22f) },
		{ TEXT("swap"), TEXT("Swap"), TEXT("Last-second escape"), TEXT("Trade places with an incoming spell or object."), 16.f, FLinearColor(.10f, .24f, .55f) },
		{ TEXT("sanctuary"), TEXT("Sanctuary"), TEXT("One safe moment"), TEXT("A dome around you that moves when you walk. Up to 6 seconds, and it takes two spells to break it."), 18.f, FLinearColor(.03f, .33f, .27f) },
		{ TEXT("oracle"), TEXT("Oracle's Eye"), TEXT("Scouting"), TEXT("Send an eye to an area. Enemies inside show up for your whole team for 3 seconds."), 18.f, FLinearColor(.04f, .30f, .25f) }, { TEXT("bow"), TEXT("Divine Arrow"), TEXT("Ultimate"), TEXT("Rise up, draw, and let one arrow fall out of the sky."), 0.f, FLinearColor(.6f, .4f, .1f) },
		{ TEXT("mend"), TEXT("Mend"), TEXT("Heals one friend a lot"), TEXT("Wind a thread of light around a teammate up to 25 m away. 18 health a second for 3 seconds, as long as you can see them."), 15.f, FLinearColor(.55f, .32f, .07f) },
		{ TEXT("light"), TEXT("Healing Light"), TEXT("Heals your whole team"), TEXT("Pour light over everyone within 15 m. 9 health a second for them, 5 for you. Puts out fire and thaws ice."), 16.f, FLinearColor(.55f, .42f, .20f) },
		{ TEXT("renew"), TEXT("Renew"), TEXT("Heals you a lot"), TEXT("Kneel for 2 seconds and get 45 health back, most of it at the end. Any spell that hits you stops it."), 18.f, FLinearColor(.50f, .30f, .06f) },
		{ TEXT("steal"), TEXT("Health Steal"), TEXT("Heals you by hitting"), TEXT("Throw it at someone. If it lands it does 14 damage and gives you 20 health. If you miss it comes back in 5 seconds."), 9.f, FLinearColor(.50f, .04f, .05f) },
		{ TEXT("wall"), TEXT("Rising Wall"), TEXT("Cover in the shape you draw"), TEXT("Slabs punch out of the ground where you look. Turn while they rise to bend the wall. Each slab takes one spell or three hits."), 16.f, FLinearColor(.24f, .20f, .19f) },
		{ TEXT("bronze"), TEXT("Bronze Skin"), TEXT("Walk through a fight"), TEXT("Your shield takes three spells without breaking and nothing pushes you, for 8 seconds. Your back is still open."), 20.f, FLinearColor(.45f, .22f, .05f) },
		{ TEXT("mirror"), TEXT("Mirror"), TEXT("Sends it back"), TEXT("The first thing that hits you in the next 2.5 seconds goes back to whoever threw it, faster."), 14.f, FLinearColor(.45f, .38f, .26f) },
		{ TEXT("prints"), TEXT("Footprints"), TEXT("Where they went"), TEXT("Shows every step enemies took in the last 10 seconds, and the ones they take for the next 8, within 60 m."), 14.f, FLinearColor(.45f, .28f, .08f) },
		{ TEXT("eye"), TEXT("Sky Eye"), TEXT("Sees a whole area"), TEXT("You fly the eye yourself. Click to stop it, and your team sees everyone within 30 m of it for 6 seconds."), 16.f, FLinearColor(.04f, .30f, .25f) },
		{ TEXT("cry"), TEXT("War Cry"), TEXT("Finds everyone ahead"), TEXT("Roar. Everyone within 38 m in front of you shows up for 4 seconds, and whatever they were casting is broken."), 13.f, FLinearColor(.60f, .16f, .03f) },
		{ TEXT("borrow"), TEXT("Borrowed Eyes"), TEXT("See what they see"), TEXT("Look out of an enemy's eyes for 4 seconds. Click to stop early. After that they show up for 3 more."), 14.f, FLinearColor(.10f, .22f, .55f) },
		{ TEXT("cage"), TEXT("Hold Fast"), TEXT("Takes one person out"), TEXT("Hold someone still for 3 seconds. Nobody can hurt them meanwhile, and any hit on you lets them go."), 18.f, FLinearColor(.45f, .25f, .06f) },
		{ TEXT("flip"), TEXT("Gravity Flip"), TEXT("Lifts a crowd"), TEXT("Everyone in a 12 m circle falls up, hangs there, then slams down. Dash to get out of it."), 18.f, FLinearColor(.10f, .22f, .58f) },
		{ TEXT("still"), TEXT("Held Breath"), TEXT("Stops every shot"), TEXT("Every shot within 16 m hangs in the air for 3 seconds, yours too. Then they all fly where you are looking."), 18.f, FLinearColor(.16f, .24f, .40f) },
		{ TEXT("blades"), TEXT("Blade Dance"), TEXT("Six cuts, your timing"), TEXT("Six swords turn around you for up to 6 seconds. Click to flick one, right click to throw them all."), 15.f, FLinearColor(0.62f, 0.46f, 0.22f) },
		{ TEXT("sunlash"), TEXT("Sunlash"), TEXT("Hit with the tip"), TEXT("A whip of fire 11 m long. The last bit of it cracks for 34. Up close it barely stings."), 10.f, FLinearColor(0.75f, 0.26f, 0.03f) },
		{ TEXT("recall"), TEXT("Spear Recall"), TEXT("Hits twice"), TEXT("Throw your spear, then right click to call it back through whoever is in between. No spear, no basic attack."), 11.f, FLinearColor(0.6f, 0.36f, 0.07f) },
		{ TEXT("thunder"), TEXT("Thunder Step"), TEXT("Gets you behind them"), TEXT("You turn into lightning and go straight through people, up to 17 m, and come out facing their back."), 13.f, FLinearColor(0.1f, 0.24f, 0.66f) },
		{ TEXT("chariot"), TEXT("Chariot"), TEXT("Clears a lane"), TEXT("A chariot of light jumps over your head and runs 60 m, through walls too. One step sideways and it misses."), 18.f, FLinearColor(0.62f, 0.48f, 0.24f) },
		{ TEXT("serpent"), TEXT("Sand Serpent"), TEXT("Hunts one person down"), TEXT("A stone snake swims through the floor where you look for 5 seconds. Click to lunge. You can't move while you steer."), 18.f, FLinearColor(0.42f, 0.26f, 0.1f) },
		{ TEXT("wave"), TEXT("Great Wave"), TEXT("Carries people off"), TEXT("A wave 15 m wide drags everyone along and slams them into walls. Dash through it."), 17.f, FLinearColor(0.05f, 0.22f, 0.52f) },
		{ TEXT("brand"), TEXT("Sun Brand"), TEXT("Better with friends"), TEXT("Mark someone. After 4 seconds they take 70% of everything your team did to them, again."), 16.f, FLinearColor(0.72f, 0.3f, 0.04f) },
		{ TEXT("hands"), TEXT("Stone Hands"), TEXT("Punishes standing still"), TEXT("Two hands come up around a spot and clap a second later. Crushes walls and ice."), 17.f, FLinearColor(0.34f, 0.24f, 0.17f) },
		{ TEXT("star"), TEXT("Dying Star"), TEXT("Pulls them in"), TEXT("Push out a dying star that drags everyone closer for 3 seconds, then goes off. It eats fire, ash and shots and gets bigger."), 21.f, FLinearColor(0.7f, 0.18f, 0.04f) },
		{ TEXT("statue"), TEXT("Statue's Blade"), TEXT("Biggest hit there is"), TEXT("One of the gods in the stands gets up and brings his sword down across the arena. The shadow shows where, 2 seconds early."), 25.f, FLinearColor(0.46f, 0.28f, 0.08f) } };
	// the five kinds, in the order the spell screen lists them, and what is planned but can't be picked yet
	struct FKind { const TCHAR* Name; int32 N; int32 Id[20]; }; const FKind Kinds[5] = {
		{ TEXT("Damage"), 19, { CFlame, CLash, CRecall, CChain, CSeek, CVolley, CThunder, CFist, CBlades, CBrand, CWave, CHands, CHeaven, CSerpent, CChariot, CStar, CJudge, CComet, CStatue } },
		{ TEXT("Control"), 8, { CIce, CQuake, CSnap, CTether, CSmoke, CCage, CFlip, CStill } },
		{ TEXT("Shields"), 4, { CSanc, CWall, CBronze, CMirror } },
		{ TEXT("Recon"), 4, { CPrints, CEye, CCry, CBorrow } },
		{ TEXT("Heals"), 4, { CMend, CLight, CRenew, CSteal } } };
	const TCHAR* Ini = TEXT("BattleOfGods.Interface");
}

// ------------------------------------------------------------------ brushes
UTexture2D* AHeroHUD::Art(const TCHAR* N) { TObjectPtr<UTexture2D>& P = Arts.FindOrAdd(N); static TSet<FName> None_; if (!P && !None_.Contains(N)) { P = LoadObject<UTexture2D>(nullptr, *FString::Printf(TEXT("/Game/UI/%s.%s"), N, N)); if (!P) { None_.Add(N); UE_LOG(LogTemp, Display, TEXT("HERO no picture %s"), N); } } return P; }
void AHeroHUD::Pic(const TCHAR* N, float X, float Y, float Wd, float Hd, FLinearColor C, float U0, float U1, float Rot)
{
	UTexture2D* A = Art(N); if (!A || !A->GetResource() || C.A*Al < .004f) return; if (Wd <= 0) Wd = A->GetSizeX()*.5f; if (Hd <= 0) Hd = A->GetSizeY()*.5f; C.A *= Al;
	FCanvasTileItem I(FVector2D((X + Wd*U0 + Sh.X)*K, (Y + Sh.Y)*K), A->GetResource(), FVector2D(Wd*(U1 - U0)*K, Hd*K), FVector2D(U0, 0), FVector2D(U1, 1), C); I.BlendMode = SE_BLEND_Translucent; if (Rot != 0.f) { I.Rotation = FRotator(0, Rot, 0); I.PivotPoint = FVector2D(.5f, .5f); } Canvas->DrawItem(I);
}
float AHeroHUD::Wide(const FString& S, float Size, int32 Face) { if (!FSlateApplication::IsInitialized()) return 0.f; return FSlateApplication::Get().GetRenderer()->GetFontMeasureService()->Measure(S, FSlateFontInfo(Faces[Face].Get(), Size*K*.75f)).X/K; }
float AHeroHUD::Text(const FString& S, float X, float Y, float Size, FLinearColor C, float Align, int32 Face, float Ink)
{
	if (bCarved && Face == 0) Face = 3; if (S.IsEmpty() || C.A*Al < .01f || !Faces[Face]) return 0.f; const FSlateFontInfo F(Faces[Face].Get(), Size*K*.75f); const float Wd = Wide(S, Size, Face); const FVector2D P(FMath::RoundToFloat((X - Wd*Align + Sh.X)*K), FMath::RoundToFloat((Y + Sh.Y)*K)); const FText Tx = FText::FromString(S); C.A *= Al;
	if (Face == 3 && C.R + C.G + C.B > .3f) { const float r = FMath::Max(1.f, K*(1.1f + Size*.030f)); for (int i = 0; i < 12; i++) { float s, c; FMath::SinCos(&s, &c, i*UE_TWO_PI/12.f); FCanvasTextItem I(P + FVector2D(c, s)*r + FVector2D(0, r*.35f), Tx, F, Fa(InkC, C.A)); I.BlendMode = SE_BLEND_Translucent; Canvas->DrawItem(I); } Ink = 0.f; } if (HudIn < .05f && Now != EGodScreen::None) Ink = 0.f; if (Ink > 0) for (int i = 0; i < 6; i++) { static const FVector2D D[6] = { { 0, 1.5f }, { 0, 2.5f }, { -1.f, 1.f }, { 1.f, 1.f }, { -1.f, 2.f }, { 1.f, 2.f } }; FCanvasTextItem I(P + D[i]*FMath::Max(1.f, K*(.7f + Size*.008f)), Tx, F, Fa(InkC, C.A*.20f)); I.BlendMode = SE_BLEND_Translucent; Canvas->DrawItem(I); }        // a soft drop shadow, no outline
	FCanvasTextItem I(P, Tx, F, C); I.BlendMode = SE_BLEND_Translucent; Canvas->DrawItem(I); return Wd;
}
float AHeroHUD::Para(const FString& S, float X, float Y, float Wd, float Size, FLinearColor C)
{
	TArray<FString> Ws; S.ParseIntoArray(Ws, TEXT(" ")); FString L; for (const FString& w : Ws) { const FString Try = L.IsEmpty() ? w : L + TEXT(" ") + w; if (Wide(Try, Size, 1) > Wd && !L.IsEmpty()) { Text(L, X, Y, Size, C, 0.f, 1, 0.f); Y += Size*1.32f; L = w; } else L = Try; } if (!L.IsEmpty()) { Text(L, X, Y, Size, C, 0.f, 1, 0.f); Y += Size*1.32f; } return Y;
}
void AHeroHUD::Arc(float X, float Y, float R0, float R1, float A0, float A1, FLinearColor C)
{
	C.A *= Al; if (C.A < .01f) return; const int32 N = FMath::Max(2, int32(FMath::Abs(A1 - A0)/4.f)); TArray<FCanvasUVTri> L; auto P = [&](float R, float A) { const float a = FMath::DegreesToRadians(A - 90.f); return FVector2D((X + FMath::Cos(a)*R + Sh.X)*K, (Y + FMath::Sin(a)*R + Sh.Y)*K); };
	auto Tri = [&](FVector2D a, FVector2D b, FVector2D c) { FCanvasUVTri t; t.V0_Pos = a; t.V1_Pos = b; t.V2_Pos = c; t.V0_Color = t.V1_Color = t.V2_Color = C; L.Add(t); }; for (int i = 0; i < N; i++) { const float a = FMath::Lerp(A0, A1, float(i)/N), b = FMath::Lerp(A0, A1, float(i + 1)/N); Tri(P(R0, a), P(R1, a), P(R1, b)); Tri(P(R0, a), P(R1, b), P(R0, b)); } FCanvasTriangleItem I(L, GWhiteTexture); I.BlendMode = SE_BLEND_Translucent; Canvas->DrawItem(I);
}
// the part of the cooldown still to run, as a shade that closes clockwise
void AHeroHUD::Sweep(float X, float Y, float S, float Part, FLinearColor C, bool bRound)
{
	if (Part <= .002f) return; const float c = S*.5f; if (bRound) { Arc(X + c, Y + c, 0.f, c, 360.f*(1.f - Part), 360.f, C); return; } C.A *= Al; TArray<FCanvasUVTri> L; auto P = [&](float A) { const float a = FMath::DegreesToRadians(A - 90.f), u = FMath::Cos(a), v = FMath::Sin(a), r = c/FMath::Max(FMath::Abs(u), FMath::Abs(v)); return FVector2D((X + c + u*r + Sh.X)*K, (Y + c + v*r + Sh.Y)*K); };
	float A = 360.f*(1.f - Part); while (A < 359.99f) { const float B = FMath::Min(360.f, (FMath::FloorToFloat(A/45.f + 1e-4f) + 1.f)*45.f); FCanvasUVTri t; t.V0_Pos = FVector2D((X + c + Sh.X)*K, (Y + c + Sh.Y)*K); t.V1_Pos = P(A); t.V2_Pos = P(B); t.V0_Color = t.V1_Color = t.V2_Color = C; L.Add(t); A = B; } FCanvasTriangleItem I(L, GWhiteTexture); I.BlendMode = SE_BLEND_Translucent; Canvas->DrawItem(I);
}
void AHeroHUD::Key(const FString& S, float X, float Y, float Sc) { const float Wd = FMath::Max(30.f, Wide(S, 20) + 18.f)*Sc, Hd = 30.f*Sc; Frame(X - Wd*.5f, Y - Hd*.5f, Wd, Hd, Dim, 1.6f); Text(S, X, Y - 12.f*Sc, 20.f*Sc, Ivory, .5f, 0, 0.f); }
// four things build every screen: a flat shape, the arena's wall stone, one pen line, and a frame made of four of them
void AHeroHUD::Box(float X, float Y, float Wd, float Hd, FLinearColor C) { C.A *= Al; if (C.A < .004f || Wd <= 0 || Hd <= 0) return; FCanvasTileItem I(FVector2D((X + Sh.X)*K, (Y + Sh.Y)*K), GWhiteTexture, FVector2D(Wd*K, Hd*K), C); I.BlendMode = SE_BLEND_Translucent; Canvas->DrawItem(I); }
void AHeroHUD::Stone(float X, float Y, float Wd, float Hd, FLinearColor C) { Box(X, Y, Wd, Hd, C); }
void AHeroHUD::Line(float X, float Y, float Len, float Th, FLinearColor C, bool bDown)
{
	const float t = FMath::Max(1.f, FMath::RoundToFloat(Th*K*.7f))/K; bDown ? Box(X - t*.5f, Y, t, Len, C) : Box(X, Y - t*.5f, Len, t, C);
}
void AHeroHUD::Frame(float X, float Y, float Wd, float Hd, FLinearColor C, float Th) { const float t = FMath::Max(1.f, FMath::RoundToFloat(Th*K*.7f))/K; Box(X, Y, Wd, t, C); Box(X, Y + Hd - t, Wd, t, C); Box(X, Y + t, t, Hd - 2*t, C); Box(X + Wd - t, Y + t, t, Hd - 2*t, C); }
void AHeroHUD::Panel(float X, float Y, float Wd, float Hd, float A) { Box(X, Y, Wd, Hd, Fa(Rock, A)); }
// part of a ring, cut from a smooth texture so both edges stay clean at any size
void AHeroHUD::Ringed(const TCHAR* N, float X, float Y, float S, float A0, float A1, FLinearColor C)
{
	UTexture2D* A = Art(N); C.A *= Al; if (!A || !A->GetResource() || A1 - A0 < .1f || C.A < .004f) return; const int32 n = FMath::Max(1, FMath::CeilToInt((A1 - A0)/6.f)); TArray<FCanvasUVTri> L; auto Put = [&](FVector2D& P, FVector2D& U, float a, float r) { const float q = FMath::DegreesToRadians(a - 90.f); const FVector2D d(FMath::Cos(q)*r, FMath::Sin(q)*r); U = FVector2D(.5f, .5f) + d*.5f; P = FVector2D((X + Sh.X + d.X*S*.5f)*K, (Y + Sh.Y + d.Y*S*.5f)*K); };
	for (int i = 0; i < n; i++) { FCanvasUVTri t; Put(t.V0_Pos, t.V0_UV, 0, 0); Put(t.V1_Pos, t.V1_UV, FMath::Lerp(A0, A1, float(i)/n), 1.01f); Put(t.V2_Pos, t.V2_UV, FMath::Lerp(A0, A1, float(i + 1)/n), 1.01f); t.V0_Color = t.V1_Color = t.V2_Color = C; L.Add(t); } FCanvasTriangleItem I(L, A->GetResource()); I.BlendMode = SE_BLEND_Translucent; Canvas->DrawItem(I);
}
// touches that come often have more than one take, never the same one twice running
void AHeroHUD::Say(const TCHAR* N, float Vol, float Pitch)
{
	FName Nk(N); const int32 Tk = !FCString::Strcmp(N, TEXT("S_UI_Hover")) ? 3 : !FCString::Strcmp(N, TEXT("S_UI_Press")) ? 2 : !FCString::Strcmp(N, TEXT("S_UI_Hit")) ? 4 : 0;
	if (Tk) { int32& W_ = TakeWas.FindOrAdd(Nk); W_ = (W_ + FMath::RandRange(1, Tk - 1))%Tk; Nk = FName(*FString::Printf(TEXT("%s_%d"), N, W_ + 1)); }
	TObjectPtr<USoundBase>& S = Sounds.FindOrAdd(Nk); static TSet<FName> None_; if (!S && !None_.Contains(Nk)) { S = LoadObject<USoundBase>(nullptr, *FString::Printf(TEXT("/Game/UI/%s.%s"), *Nk.ToString(), *Nk.ToString())); if (!S) { None_.Add(Nk); UE_LOG(LogTemp, Display, TEXT("HERO no ui sound %s"), *Nk.ToString()); } } if (S) UGameplayStatics::PlaySound2D(this, S, Vol, Pitch);
}
// the orchestra: what ends a life, a round, a match
UAudioComponent* AHeroHUD::Score(const TCHAR* N, float Vol, float Late)
{
	TObjectPtr<USoundBase>& Q = Sounds.FindOrAdd(N); if (!Q) Q = LoadObject<USoundBase>(nullptr, *FString::Printf(TEXT("/Game/Under/Sound/%s.%s"), N, N)); if (!Q) return nullptr; UAudioComponent* A = Late > 0.f ? UGameplayStatics::CreateSound2D(this, Q, Vol) : UGameplayStatics::SpawnSound2D(this, Q, Vol);
	if (A && Late > 0.f) { FTimerHandle Th; TWeakObjectPtr<UAudioComponent> Wk = A; GetWorldTimerManager().SetTimer(Th, FTimerDelegate::CreateLambda([Wk] { if (Wk.IsValid()) Wk->Play(); }), Late, false); } return A;
}
void AHeroHUD::Slot(int32 C, float X, float Y, float S, bool bLit, float Left, float Max, bool bFrame)
{
	const bool bPlay = Now == EGodScreen::None || HudIn > .5f; Pic(TEXT("f_plate"), X, Y, S, S, bPlay ? Fa(InkC, .72f) : FLinearColor(.024f, .025f, .031f)); Pic(TEXT("f_platel"), X, Y, S, S, bLit && bFrame ? Pale : FLinearColor(1, 1, 1, .22f)); if (C < 0) return;
	const float m = S*.21f; Pic(*FString::Printf(TEXT("i_%s"), Casts[C].Icon), X + m, Y + m, S - 2*m, S - 2*m, Left > 0 ? FLinearColor(1, 1, 1, .22f) : bLit ? Pale : White);
}

// ------------------------------------------------------------------ what happens
void AHeroHUD::BeginPlay()
{
	Super::BeginPlay(); const FString D = FPaths::ProjectContentDir()/TEXT("UI/Fonts/"); int32 i = 0; for (const TCHAR* F : { TEXT("BarlowCondensed-SemiBold.ttf"), TEXT("BarlowCondensed-Medium.ttf"), TEXT("BarlowSemiCondensed-SemiBold.ttf"), TEXT("ProtestStrike.ttf") }) { UFont* U = NewObject<UFont>(this); U->FontCacheType = EFontCacheType::Runtime; U->GetMutableInternalCompositeFont() = FStandaloneCompositeFont(NAME_None, D + F, EFontHinting::Default, EFontLoadingPolicy::LazyLoad); Faces[i++] = U; }
	LoadSettings(); Apply(); if (GEngine) { Lost[0] = GEngine->OnNetworkFailure().AddWeakLambda(this, [this](UWorld*, UNetDriver*, ENetworkFailure::Type, const FString&) { Note = Joining.IsEmpty() ? FString(TEXT("The host closed the lobby")) : FString::Printf(TEXT("Could not get into %s"), *Wanted); Joining.Reset(); }); Lost[1] = GEngine->OnTravelFailure().AddWeakLambda(this, [this](UWorld*, ETravelFailure::Type, const FString&) { Note = FString::Printf(TEXT("Could not get into %s"), *Wanted); Joining.Reset(); }); } if (GetWorld() && GetWorld()->GetGameViewport()) UE_LOG(LogTemp, Display, TEXT("HERO cursor %d, starts with %s"), GetWorld()->GetGameViewport()->SetHardwareCursor(EMouseCursor::Default, TEXT("UI/Cursor/cursor"), FVector2D(.06f, .06f)), *Report());
}
void AHeroHUD::TakeHit(float D) { Health = FMath::Max(0.f, Health - D); Hurt = FMath::Min(1.f, .45f + D*.018f); Jolt = 1.f; HpHold = .45f; }
void AHeroHUD::Struck(AHeroCharacter* Wh, float D, bool bB, bool bK) { StruckT = .28f; bStruckKill = bK; bStruckBlock = bB; if (Nums.Num() && Nums.Last().T < .22f && Nums.Last().bBlock == bB && !Nums.Last().bHeal) { Nums.Last().V += D; Nums.Last().T = FMath::Min(Nums.Last().T, .06f); Nums.Last().P = Wh->GetActorLocation() + FVector(0, 0, 120); } else { Nums.Add(FNum{ Wh->GetActorLocation() + FVector(0, 0, 120), D, 0.f, bB }); if (Nums.Num() > 8) Nums.RemoveAt(0); } if (bK) { const AHeroState* St = AHeroState::Get(this); const bool bRnd = St && St->Round > 0 && !St->Rules[RBack]; if ((!bRnd && T - KillAt > 9.f) || KillN >= 5) KillN = 0; KillN++; KillAt = T; if (KillSay.IsValid()) KillSay->FadeOut(.25f, 0.f); KillSay = Score(*FString::Printf(TEXT("Kill%d"), KillN)); } else if (!bB) Say(TEXT("S_UI_Hit"), FMath::Clamp(.45f + D*.018f, .5f, 1.f), FMath::Clamp(1.12f - D*.006f, .86f, 1.12f)); }
float AHeroHUD::Wait(int32 C) { return C >= 0 && C < CastN ? Casts[C].Cooldown : 10.f; }
void AHeroHUD::Healed(AHeroCharacter* Wh, float Amt) { if (!Wh) return; const FVector P = Wh->GetActorLocation() + FVector(0, 0, 124); for (FNum& N : Nums) if (N.bHeal && N.Who == Wh && N.T < .5f) { N.V += Amt; N.T = FMath::Min(N.T, .10f); N.P = P; HealT = Wh == GetOwningPawn() ? 1.f : HealT; return; } FNum N{ P, Amt, 0.f, false }; N.bHeal = true; N.Who = Wh; Nums.Add(N); if (Wh == GetOwningPawn()) HealT = 1.f; }
void AHeroHUD::Earned(float A) { const bool bWas = UltCharge >= 1.f; UltCharge = FMath::Min(1.f, UltCharge + A); UltGlow = 1.f; if (!bWas && UltCharge >= 1.f) { UltPop = 1.6f; Score(TEXT("GodReady"), .9f); } }
void AHeroHUD::TooHot() { if (T - HotSaid < .40f) return; HotSaid = T; HotPop = 1.f; Say(TEXT("S_UI_No"), .45f, .8f); }
void AHeroHUD::Tell(const TCHAR* S) { Hint = S; HintT = 1.9f; Say(TEXT("S_UI_No"), .5f); }
void AHeroHUD::Sooner(int32 C, float Secs) { for (int i = 0; i < 4; i++) if (Load[i] == C) Cd[i] = FMath::Min(Cd[i], Secs*(AHeroState::Of(this).Wait())); }
void AHeroHUD::Refund(int32 C) { for (int i = 0; i < 4; i++) if (Load[i] == C) { Cd[i] = .8f; Pop[i] = -.5f; } }
void AHeroHUD::Sets(int32 N) { static const int32 L[12][4] = { { CFlame, CIce, CHeaven, CSanc }, { CSnap, CTether, CWall, CSteal }, { CVolley, CMirror, CFlip, CRenew }, { CFist, CBronze, CCage, CCry }, { CSeek, CStill, CEye, CLight }, { CChain, CQuake, CSmoke, CPrints }, { CComet, CJudge, CMend, CBorrow }, { CBlades, CLash, CThunder, CSanc }, { CRecall, CWave, CBrand, CWall }, { CSerpent, CHands, CStar, CRenew }, { CChariot, CStatue, CIce, CMirror }, { CStar, CSmoke, CWave, CSteal } }; for (int i = 0; i < 4; i++) { Load[i] = L[N%12][i]; Cd[i] = 0.f; Pop[i] = 1.f; } Say(TEXT("S_UI_Open"), .5f); }
void AHeroHUD::Warn(bool bRed, float S) { bWarnRed = bRed; WarnT = S; if (bRed) Score(TEXT("Danger"), 1.f); else Score(TEXT("Danger"), .4f); }
void AHeroHUD::Feed(const FString& By, int32 C, const FString& Out, bool bO) { Feeds.Insert({ By, Out, C, bO, 0.f }, 0); if (Feeds.Num() > 5) Feeds.SetNum(5); }
void AHeroHUD::Banner(const TCHAR* A, const FString& L, float S, const TCHAR* I) { Ban = { A, L, I ? I : TEXT(""), 0.f, S }; }
bool AHeroHUD::TrySlot(int32 s)
{
	if (s == 4 && !AHeroState::Of(this)[RUlt]) { Tell(TEXT("No ultimates in this match")); return false; } if (s >= 0 && s < 4 && AHeroState::Of(this).Bans(Load[s])) { Pop[s] = -.5f; Tell(TEXT("That spell is off in this match")); return false; }
	if (s == 4) { UltPop = UltCharge >= 1.f ? 1.f : -.5f; if (UltCharge < 1.f) { Say(TEXT("S_UI_No"), .5f); return false; } UltCharge = 0.f; return true; }
	if (s < 0 || s > 3 || Load[s] < 0) return false; if (Cd[s] > 0) { Pop[s] = -.5f; Say(TEXT("S_UI_No"), .5f); return false; } Cd[s] = Casts[Load[s]].Cooldown*(AHeroState::Of(this).Wait()); Pop[s] = 1.f; return true;
}
/** on the map under the floor spells are changed up on his own steps, never below */
bool AHeroHUD::Locked() const { const AHeroState* St = AHeroState::Get(this); return bPast && St && FBarrow::bOn && !St->Rules[RSwap] && St->Stage == SFight; }
void AHeroHUD::Steps(AHeroCharacter* H)
{
	const AHeroState* St = AHeroState::Get(this); if (!St || !FBarrow::bOn || St->Stage == SOff || St->Rules[RSwap]) { bPast = false; return; } const FVector P = H->GetActorLocation(); static const int32 Za = FBarrow::Find(TEXT("South stair")), Zb = FBarrow::Find(TEXT("North stair")); const int32 z = FBarrow::Zone(P); const bool bUp = (z == Za || z == Zb) && P.Z > FBarrow::Z0 + 100.;
	if (St->Stage != SFight || H->bDown || (bUp && St->Rises())) bPast = false; else if (!bUp && !H->bAway && !H->bSpec) bPast = true; { static bool bWas = false; if (bWas != bPast) { bWas = bPast; UE_LOG(LogTemp, Display, TEXT("HERO spells %s"), bPast ? TEXT("locked") : TEXT("free")); } } if (bPast || H->bAway || H->bSpec || !(z == Za || z == Zb)) return;
	const bool bN = P.X > 0.; FVector At = FBarrow::W(0, bN ? 77.5 : -81.5); At.Z = FMath::Max(FBarrow::Ground(At) + 250., P.Z + 150.); const FVector Eye = GetOwningPlayerController()->PlayerCameraManager->GetCameraLocation(), Lk = GetOwningPlayerController()->PlayerCameraManager->GetCameraRotation().Vector(); const float D = float(FVector::Dist(Eye, At)); if (((At - Eye)|Lk) < 60.) return; FVector2D O; if (!GetOwningPlayerController()->ProjectWorldLocationToScreen(At, O)) return; O /= K;
	const float A0 = Al, s = FMath::Clamp(1500.f/D, .80f, 1.35f), Bob = 3.f*FMath::Sin(T*1.7f); Al = A0*FMath::Clamp((3600.f - D)/500.f, 0.f, 1.f)*FMath::Clamp((D - 260.f)/260.f, 0.f, 1.f)*(1.f - BigIn); if (Al > .01f) { Text(TEXT("Spells lock past this point"), O.X, O.Y - 34*s + Bob, 27*s, White, .5f, 3, 1.1f); Text(TEXT("B to change them now"), O.X, O.Y - 2*s + Bob, 20*s, Charge, .5f, 2, 1.f); } Al = A0;
}
void AHeroHUD::Open(EGodScreen S)
{
	if (S == Now) return; if (S == EGodScreen::Casts && Root == EGodScreen::None && Locked()) { Tell(TEXT("Spells are locked once you go down the steps")); return; } if (S == EGodScreen::None && Root == EGodScreen::None && bRedeal && !bNet) { bRedeal = false; UltCharge = 0.f; if (AHeroCharacter* He = Cast<AHeroCharacter>(GetOwningPawn())) AHeroFoe::Deal(He); } Was = Now; if (Was == EGodScreen::Over && Tune.IsValid()) Tune->FadeOut(1.4f, 0.f); const bool bSame = (Now == EGodScreen::Pause || Now == EGodScreen::Settings || Now == EGodScreen::Controls) && (S == EGodScreen::Pause || S == EGodScreen::Settings || S == EGodScreen::Controls); Now = S; In = bSame ? .55f : 0.f; HotId = -1; Drag = -1; LeaveT = 0.f; Heat.Reset(); if (Was == EGodScreen::Settings) SaveSettings(); Say(S == EGodScreen::None ? TEXT("S_UI_Close") : TEXT("S_UI_Open"), .6f);
	AHeroCharacter* H = Cast<AHeroCharacter>(GetOwningPawn()); const bool bM = S != EGodScreen::None && S != EGodScreen::Score; if (H) H->bMenu = bM; if (APlayerController* PC = GetOwningPlayerController()) { PC->SetShowMouseCursor(bM); if (bM) { FInputModeGameAndUI Md; Md.SetHideCursorDuringCapture(false); Md.SetLockMouseToViewportBehavior(EMouseLockMode::LockInFullscreen); PC->SetInputMode(Md); int32 vx, vy; PC->GetViewportSize(vx, vy); if (Was == EGodScreen::None && !bDemoMouse) PC->SetMouseLocation(vx/3, vy/2); } else PC->SetInputMode(FInputModeGameOnly()); }
}
void AHeroHUD::Sample(int32 N)
{
	SampleT = 5.f; 	Ban.T = Ban.Len; Phase = EGodPhase::Fight; bChosen = false; switch (N % 10)
	{
	case 0: TakeHit(24.f); break;
	case 1: Warn(false, 1.6f); break;
	case 2: Warn(true, 1.6f); break;
	case 3: Feed(TEXT("Player 3"), 11, TEXT("Player 8"), true); Feed(TEXT("Player 7"), 4, TEXT("Player 5"), false); Feed(TEXT("You"), 3, TEXT("Player 9"), true); UpThem = 3; UpUs = 4; break;
	case 4: bChosen = true; Banner(TEXT("YOU ARE THE CHOSEN"), TEXT("Only you can wake a statue this round"), 3.2f); break;
	case 5: bChosen = true; Phase = EGodPhase::Waking; Waking = 0.f; break;
	case 6: Phase = EGodPhase::Rising; Clock = 40.f; Banner(TEXT("STATUE AWAKE"), TEXT("Hold for 40 seconds"), 3.f); break;
	case 7: Banner(TEXT("ROUND WON"), TEXT("4 to 2. Three more to take the match."), 3.4f); RoundsUs = 4; UpUs = UpThem = 5; Clock = 100.f; break;
	case 8: Banner(TEXT("ROUND LOST"), TEXT("4 to 3"), 3.4f); RoundsThem = 3; break;
	case 9: Health = 0.f; Hurt = .8f; HpHold = .3f; Banner(TEXT("YOU ARE DOWN"), TEXT("A teammate can still pick you up"), 3.4f); break;
	}
	if (N % 10 == 0 || (N % 10 > 0 && Health <= 0.f && N % 10 != 9)) { if (N % 10) { Health = 100.f; } RoundsUs = 3; RoundsThem = 2; }
}
void AHeroHUD::Keys(AHeroCharacter* H)
{
	APlayerController* PC = GetOwningPlayerController(); if (!PC) return; bClick = false; if (bDemoMouse && !bLive) { M = DemoM; bHeld = false; return; } float mx = 0, my = 0; if (bDemoMouse) M = DemoM; else if (PC->GetMousePosition(mx, my)) M = FVector2D(mx/K, my/K); auto P = [&](const FKey& k) { return PC->WasInputKeyJustPressed(k); }; bClick = P(EKeys::LeftMouseButton) || (ClickAt && GFrameCounter - ClickAt < 60); ClickAt = 0; bHeld = PC->IsInputKeyDown(EKeys::LeftMouseButton); if (!bHeld) Drag = -1;
	if (P(EKeys::Escape) && !bCut) { if (Now == EGodScreen::Lobby) { if (Nook) { Nook = 0; Note.Reset(); Say(TEXT("S_UI_Close"), .5f); } else if (H->Net()) LeaveT = 3.f; else if (SeekAt <= 0. && Joining.IsEmpty()) Cut(EGodScreen::Online); } else if (Now == EGodScreen::Solo || Now == EGodScreen::Online) Cut(EGodScreen::Home); else if (Now != EGodScreen::Home && Now != EGodScreen::Over) Open(Up()); }
	if (Root == EGodScreen::None && P(EKeys::B) && (Now == EGodScreen::None || Now == EGodScreen::Casts)) { const AHeroState* St = AHeroState::Get(this); if (Now == EGodScreen::None && St && St->Rules[RPick]) Tell(TEXT("Everyone gets random spells in this match")); else if (Now == EGodScreen::None && St && St->Rules[RSwap] == 1 && St->Stage == SFight && !H->bDown) Tell(TEXT("You can change spells between rounds")); else Open(Now == EGodScreen::None ? EGodScreen::Casts : EGodScreen::None); }
	if (Now == EGodScreen::None && PC->IsInputKeyDown(EKeys::Tab)) Open(EGodScreen::Score); else if (Now == EGodScreen::Score && !PC->IsInputKeyDown(EKeys::Tab)) Open(EGodScreen::None);
	if (Now == EGodScreen::None) { const FKey S[5] = { EKeys::One, EKeys::Two, EKeys::Three, EKeys::Four, EKeys::Q }; for (int i = 0; i < 5; i++) if (P(S[i])) { if (i < 4 && Load[i] >= 0) Pick = i; if (!H->IsBusy() && TrySlot(i)) { H->Invoke(i < 4 ? Load[i] : CArrow); } } if (!bNet && AHeroState::Of(this).Still() && P(EKeys::R)) { static int32 Nset = 0; Sets(++Nset); }
		const int32 Way = P(EKeys::MouseScrollDown) ? 1 : P(EKeys::MouseScrollUp) ? -1 : 0; for (int k = 0, n = Pick; k < 4 && (Way || Load[Pick] < 0); k++) { n = (n + (Way ? Way : 1) + 4)%4; if (Load[n] >= 0) { if (n != Pick) { Pick = n; if (Way) Say(TEXT("S_UI_Hover"), .4f, .96f + .03f*n); } break; } }
		if (P(EKeys::E) && Load[Pick] >= 0 && !H->IsBusy() && TrySlot(Pick)) H->Invoke(Load[Pick]); if (P(EKeys::O)) { bInkLines = !bInkLines; Apply(); SaveSettings(); } }
}

// ------------------------------------------------------------------ the frame
void AHeroHUD::DrawHUD()
{ CSV_SCOPED_TIMING_STAT(Hero, Hud);
	static const bool bNone = FParse::Param(FCommandLine::Get(), TEXT("NoHud")); if (bNone) return;
	Draws++; Super::DrawHUD(); AHeroCharacter* H = Cast<AHeroCharacter>(GetOwningPawn()); if (!H || !Canvas || Canvas->ClipY < 16 || !Faces[0]) return; { const AHeroState* Se_ = AHeroState::Get(this); if (H->HideAim() && !(Se_ && Se_->Stage == SEnd)) return; } K = Canvas->ClipY/1080.f; W = Canvas->ClipX/K; Dt = FMath::Min(RenderDelta, .05f); T += Dt; Al = 1.f; Sh = FVector2D::ZeroVector; HotNow = -1;
	bNet = H->Net(); if (!bStarted && T > .1f) { bStarted = true; FString D; if (!FParse::Value(FCommandLine::Get(), TEXT("HeroDemo="), D) || D == "keysui" || D == "keysnet") { if (H->Net()) { Veil = 1.f; UltCharge = 0.f; } else Begin(); } } Keys(H); MatchTick(H);
	if (H->bPosed && Lobby) { const FVector2D Dr(FMath::Clamp(M.X/W*2.f - 1.f, -1.f, 1.f), FMath::Clamp(M.Y/540.f - 1.f, -1.f, 1.f)); Drift.X = Go(Drift.X, Dr.X, 3.f, Dt); Drift.Y = Go(Drift.Y, Dr.Y, 3.f, Dt); Lobby->View(W/1080.f, Drift, H->PoseAt, H->PoseRot, H->PoseFov); }
	Blur(Now == EGodScreen::Pause || Now == EGodScreen::Settings || Now == EGodScreen::Controls || Now == EGodScreen::Casts || Now == EGodScreen::Setup || Now == EGodScreen::Over ? 1.f : 0.f);
	// time passes
	HpShown = Go(HpShown, Health, 22.f, Dt); if ((HpHold -= Dt) < 0) HpLag = FMath::Max(HpShown, HpLag - Dt*70.f); ShShown = Go(ShShown, ShieldLeft, 14.f, Dt); Hurt = FMath::Max(0.f, Hurt - Dt*1.5f); Jolt = Go(Jolt, 0.f, 9.f, Dt);  UltPop = Go(UltPop, 0.f, 8.f, Dt); LeaveT = FMath::Max(0.f, LeaveT - Dt); LockT = FMath::Max(0.f, LockT - Dt);
	for (int i = 0; i < 4; i++) { Pop[i] = Go(Pop[i], 0.f, 8.f, Dt); if (Cd[i] > 0 && (Cd[i] -= Dt) <= 0) { Cd[i] = 0; Pop[i] = 1.f; Say(TEXT("S_UI_Spell"), .8f, .97f + .02f*i); } } UltGlow = Go(UltGlow, 0.f, 3.5f, Dt); HotPop = Go(HotPop, 0.f, 7.f, Dt); if (Phase == EGodPhase::Waking && (Waking += Dt/5.f) >= 1.f) Sample(6); if (Root == EGodScreen::None && (Clock -= Dt) <= 0) { Clock = 100.f; if (Phase == EGodPhase::Rising) Phase = EGodPhase::Fight; } SetupT = Now == EGodScreen::Casts ? FMath::Max(0.f, SetupT - Dt) : 20.f;
	ChosenIn = Go(ChosenIn, bChosen ? 1.f : 0.f, 9.f, Dt); In = FMath::Min(1.f, In + Dt/.34f); const bool bCover = Now != EGodScreen::None; const AHeroState* Fs = AHeroState::Get(this); const bool bCine = H->CineW > .25f && !(Fs && Fs->Stage == SEnd); HudIn = Go(HudIn, bCover || bCine ? 0.f : 1.f, bCine ? 30.f : 12.f, Dt); if (bCine && HudIn < .3f && Now == EGodScreen::None) { Al = 1.f; People(H); }
	if ((SampleT -= Dt) < 0) { const AHeroCharacter* Se = H->bSpec && H->Spec.IsValid() ? H->Spec.Get() : H; Health = Se->Health; ShieldLeft = H->ShieldOut > 0 ? 0.f : H->ShieldHp; }
	// hurt: ink and blood close in from the edges
	const float Low = Health < 30.f ? (.42f + .14f*FMath::Sin(T*4.6f))*(1.f - Health/45.f) : 0.f; const float Red = FMath::Max(Hurt*.85f, Low); if (Red > .01f) Pic(TEXT("f_vign"), 0, 0, W, 1080, FLinearColor(.36f, .008f, .012f, Red));
	if (const AHeroState* Se = AHeroState::Get(this); Se && Se->Stage == SEnd && HudIn > .01f) { Al = HudIn; Banners(); } else if (HudIn > .01f) { Al = HudIn; Objective(); Steps(H); Barrow(H); if (!H->bAway) { Vitals(); if (!H->bSpec) CastBar(); Warnings(H); } if (H->bSpec && !bCover) { if (H->Spec.IsValid()) Text(FString::Printf(TEXT("Watching %s"), *H->Spec->Called()), W*.5f, 900, 34, White, .5f, 2); Text(TEXT("You are back when the round is over. Click to follow someone else"), W*.5f, 1032, 22, Fa(White, .7f), .5f, 2); } Top(); CountIn(); FeedList(); People(H); Banners(); if (!bCover && !H->bAway && !H->bSpec) Aim(H); else if (H->bAway && !bCover) Text(TEXT("Click to follow someone else"), W*.5f, 1016, 24, Fa(White, .75f), .5f, 1); HealT = FMath::Max(0.f, HealT - Dt*1.6f); if (const float S0 = H->SinceStyle(); S0 < 2.f && !bCover) { Al = HudIn*FMath::Clamp((2.f - S0)*4.f, 0.f, 1.f); Text(FString::Printf(TEXT("%d  %s"), H->Style + 1, H->StyleName()), W*.5f, 760, 34, White, .5f, 2); } } Al = 1.f; Sh = FVector2D::ZeroVector;
	switch (Now) { case EGodScreen::Pause: PauseMenu(); break; case EGodScreen::Settings: SettingsMenu(); break; case EGodScreen::Controls: ControlsMenu(); break; case EGodScreen::Casts: CastMenu(); break; case EGodScreen::Score: ScoreMenu(); break; case EGodScreen::Home: HomeMenu(); break; case EGodScreen::Lobby: LobbyMenu(); break; case EGodScreen::Solo: SoloMenu(); break; case EGodScreen::Online: OnlineMenu(); break; case EGodScreen::Setup: SetupMenu(); break; case EGodScreen::Over: OverMenu(); break; default: break; }
	Al = 1.f; Sh = FVector2D::ZeroVector; if (HintT > 0) { HintT -= Dt; Al = FMath::Clamp(HintT*4.f, 0.f, 1.f); Text(Hint, W*.5f, 700, 30, White, .5f, 3, 1.f); Al = 1.f; } Veil = FMath::Clamp(Veil + (bCut ? Dt/.28f : -Dt/.5f), 0.f, 1.f); if (Warm > 0) { Veil = 1.f; bCut = false; Warm--; if (!Warm) { Root = EGodScreen::None; Lobby->Mode = 0; } if (Warm == 8 || Warm == 1) bReady = true; if (!Warm) Enter(EGodScreen::Home); } if (Veil > .002f) Box(0, 0, W, 1080, FLinearColor(0, 0, 0, FMath::SmoothStep(0.f, 1.f, Veil))); if (bCut && Veil >= 1.f) { bCut = false; Enter(CutTo); }
	if (HotNow != HotId) { if (HotNow >= 0) Say(TEXT("S_UI_Hover"), .32f, FMath::FRandRange(.97f, 1.03f)); HotId = HotNow; } for (auto& P : Heat) P.Value = Go(P.Value, P.Key == HotNow ? 1.f : 0.f, 17.f, Dt);
}
void AHeroHUD::Vitals()
{
	// health: ten blocks round the number, on the left. The ultimate is its twin on the right
	const float S = 112.f, X = W*.5f - 213.5f, Y = 978.f; Sh = FVector2D(FMath::Sin(T*61.f)*7.f*Jolt, (1.f - HudIn)*50.f + FMath::Cos(T*47.f)*3.f*Jolt); const bool bLow = Health < 30.f; auto D = [](float V) { return 360.f*FMath::Clamp(V/100.f, 0.f, 1.f); }; const TCHAR* B = TEXT("f_blk");
	Pic(TEXT("f_core"), X - S*.5f, Y - S*.5f, S, S, Fa(InkC, .77f)); Ringed(B, X, Y, S, 0, 360, Fa(InkC, .5f)); Ringed(B, X, Y, S, 0, 360, FLinearColor(1, 1, 1, .19f)); if (HpLag > HpShown + .2f) Ringed(B, X, Y, S, D(HpShown), D(HpLag), HotC); Ringed(B, X, Y, S, 0, D(HpShown), bLow ? HotC : White);
	const AHeroCharacter* Hc_ = Cast<AHeroCharacter>(GetOwningPawn()); Text(FString::FromInt(FMath::CeilToInt((HpShown - .01f)*AHeroState::Of(this).Hp(Hc_ ? Hc_->Team : 0))), X, Y - 25, 40, bLow ? TheirsL : White, .5f, 2); Sh = FVector2D::ZeroVector;
}
void AHeroHUD::CastBar()
{
	const float S0 = 62.f, G = 9.f, X0 = W*.5f - 137.5f, Yc = 978.f; Sh.Y = (1.f - HudIn)*50.f; static const TCHAR* Kn[4] = { TEXT("1"), TEXT("2"), TEXT("3"), TEXT("4") };
	for (int i = 0; i < 4; i++)
	{
		PickIn[i] = Go(PickIn[i], i == Pick && Load[i] >= 0 ? 1.f : 0.f, 20.f, Dt); const float p = Pop[i], u = PickIn[i], S = S0*(1.f + .08f*FMath::Max(p, 0.f) + .12f*u), X = X0 + i*(S0 + G) + S0*.5f + (p < 0 ? FMath::Sin(T*60.f)*8.f*p : 0.f);
		const bool bBan = AHeroState::Of(this).Bans(Load[i]); Slot(Load[i], X - S*.5f, Yc - S*.5f, S, p > .2f, bBan ? 1.f : Cd[i], Load[i] >= 0 ? Casts[Load[i]].Cooldown : 1.f); if (Cd[i] > 0) Text(FString::FromInt(FMath::CeilToInt(Cd[i])), X, Yc - 20, 32, White, .5f, 2); if (u > .02f) Pic(TEXT("f_platel"), X - S*.5f, Yc - S*.5f, S, S, Fa(Charge, u)); Text(i == Pick ? TEXT("E") : Kn[i], X, Yc + S*.5f + 4 - u*2, 17 + 4*u, FMath::Lerp(White, Charge, u), .5f, 2);
	}
	// the ultimate: same ring in gold, a solid gold coin when it's ready
	if (!AHeroState::Of(this)[RUlt]) { Sh = FVector2D::ZeroVector; return; } const bool bR = UltCharge >= 1.f; const float S = 112.f*(1.f + .07f*FMath::Max(UltPop, 0.f)), X = W*.5f + 213.5f + (UltPop < 0 ? FMath::Sin(T*60.f)*8.f*UltPop : 0.f); const TCHAR* B = TEXT("f_blk");
	Pic(TEXT("f_core"), X - S*.5f, Yc - S*.5f, S, S, bR ? Charge : Fa(InkC, .77f)); Ringed(B, X, Yc, S, 0, 360, Fa(InkC, .5f)); Ringed(B, X, Yc, S, 0, 360, FLinearColor(1, 1, 1, .19f)); Ringed(B, X, Yc, S, 0, 360.f*UltCharge, FMath::Lerp(Charge, White, .7f*UltGlow));
	Pic(TEXT("i_bow"), X - 22, Yc - 22, 44, 44, bR ? InkC : White); Text(TEXT("Q"), X, Yc + 56, 17, White, .5f, 2); Sh = FVector2D::ZeroVector;
}
void AHeroHUD::Top()
{
	// no boxes: clock, scores, and a dot for everyone still standing
	if (Phase == EGodPhase::Fight)
	{
		// points, a dot for everyone, hollow while he is down, and the clock when there is one
		const AHeroState* S = AHeroState::Get(this); const AHeroCharacter* H = Cast<AHeroCharacter>(GetOwningPawn()); if (!S || !H || S->Stage == SOff) return; const int32 Me = H->Team ? 1 : 0; const float c = W*.5f; TArray<const AHeroCharacter*> Who[2]; for (TActorIterator<AHeroCharacter> I(GetWorld()); I; ++I) if (!I->bAway && !I->bPosed) { const int32 s = (I->Team ? 1 : 0) == Me ? 0 : 1; if (*I == H) Who[s].Insert(*I, 0); else Who[s].Add(*I); }
		Sh.Y = -(1.f - HudIn)*70.f; const bool bTot = S->Rules.Totems() && FBarrow::bOn, bOver = S->OverAt != 0.f && S->Stage == SFight, bTime = S->Till > 0.f && S->Stage == SFight; const float L = S->Left(), Wd = bTime || bOver ? 104.f : 46.f; if (bOver) Text(TEXT("OVERTIME"), c, 116, 24, FMath::Lerp(Charge, White, .3f + .3f*FMath::Sin(T*4.2f)), .5f, 0); if (bTime) { const int32 n = FMath::CeilToInt(L); if (n <= 10 && n != TickN) { TickN = n; if (n > 0) Say(TEXT("S_UI_Count"), n <= 3 ? .8f : .38f, n <= 3 ? 1.12f : 1.25f); } Text(FString::Printf(TEXT("%d:%02d"), n/60, n%60), c, 26, 48, n <= 10 ? HotC : bOver ? Charge : White, .5f, 2); } else Text(TEXT("to"), c, 40, 24, Fa(White, .7f), .5f, 2);
		if (bTot && S->Stage == SFight) { for (int i = 0; i < 2; i++) { const AHeroCharacter* Hd = S->Held[i]; const int32 s = !Hd ? -1 : (Hd->Team ? 1 : 0) == Me ? 0 : 1; TotX[i] = Go(TotX[i], s < 0 ? (i ? 17.f : -17.f) : (s ? 1.f : -1.f)*(Wd + (i ? 14.f : -14.f)), 11.f, Dt); const FLinearColor Cl = s < 0 ? Charge : s ? TheirsL : OursL; Text(i ? TEXT("B") : TEXT("A"), c + TotX[i], 82, 27, Cl, .5f, 3, 1.f); } } 
		for (int s = 0; s < 2; s++) { const float q = s ? 1.f : -1.f; Text(FString::FromInt(S->Points[s ? 1 - Me : Me]), c + q*Wd, 20, 54, s ? TheirsL : OursL, .5f, 2); if (Who[s].Num() == 1) { Text(Who[s][0]->Called(), c + q*(Wd + 46.f), 38, 25, Who[s][0]->bDown ? Fa(White, .45f) : White, s ? 0.f : 1.f, 2); continue; } for (int i = 0; i < Who[s].Num(); i++) { const bool bUp = !Who[s][i]->bDown; const float x = c + q*(Wd + 52.f + i*20.f); Pic(TEXT("f_dot"), x - 8.f, 47.f, 16, 16, Fa(InkC, .35f)); Pic(bUp ? TEXT("f_dot") : TEXT("f_doto"), x - 6.5f, 48.5f, 13, 13, bUp ? White : FLinearColor(1, 1, 1, .5f)); } }
		Sh = FVector2D::ZeroVector; return;
	}
	const float C = W*.5f; Sh.Y = -(1.f - HudIn)*70.f; const bool bRise = Phase == EGodPhase::Rising; const int32 S = FMath::CeilToInt(Clock);
	for (int s = 0; s < 2; s++)
	{
		const float q = s ? 1.f : -1.f; const int32 Up = s ? UpThem : UpUs; Text(FString::FromInt(s ? RoundsThem : RoundsUs), C + q*87.f, 27, 44, s ? TheirsL : OursL, .5f, 2);
		for (int i = 0; i < 5; i++) { const bool bUp = i < Up; const float x = C + q*(135.f + i*16.f); Pic(TEXT("f_dot"), x - 6.5f, 48.5f, 13, 13, Fa(InkC, .30f)); Pic(bUp ? TEXT("f_dot") : TEXT("f_doto"), x - 5, 50, 10, 10, bUp ? (!s && !i && bChosen ? Charge : White) : FLinearColor(1, 1, 1, .5f)); }
	}
	Text(bRise ? FString::FromInt(S) : FString::Printf(TEXT("%d:%02d"), S/60, S%60), C, 20, 54, S <= 10 ? HotC : bRise ? Charge : White, .5f, 2); if (bRise) Text(bAttack ? TEXT("Protect the statue") : TEXT("Stop the statue"), C, 84, 20, White, .5f, 2); Sh = FVector2D::ZeroVector;
}
void AHeroHUD::FeedList()
{
	for (int i = Feeds.Num() - 1; i >= 0; i--)
	{
		FFeed& F = Feeds[i]; if (Now != EGodScreen::Pause) F.T += Dt; if (F.T > 7.f) { Feeds.RemoveAt(i); continue; } Al = HudIn*FMath::Min(Ease(F.T/.18f), FMath::Clamp((6.5f - F.T)/.5f, 0.f, 1.f)); const float Wo = Wide(F.Out, 22, 2), Wb = Wide(F.By, 22, 2), L = Wo + Wb + 48.f, X = W - 30.f - L, Y = 24.f + i*36.f;
		Text(F.By, X, Y + 3, 22, F.bOurs ? OursL : TheirsL, 0.f, 2); Pic(*FString::Printf(TEXT("i_%s"), F.Cast == CArrow ? TEXT("bow") : F.Cast >= 0 && F.Cast < CastN ? Casts[F.Cast].Icon : TEXT("bolt")), X + Wb + 12, Y + 5, 25, 25, White); Text(F.Out, X + L, Y + 3, 22, F.bOurs ? TheirsL : OursL, 1.f, 2);
	}
	Al = HudIn;
}
// symbols over heads while a cast winds up, thin health bars, what a hit did
void AHeroHUD::People(AHeroCharacter* H)
{
	APlayerController* PC = GetOwningPlayerController(); const FVector Eye = PC->PlayerCameraManager->GetCameraLocation(), Look = PC->PlayerCameraManager->GetCameraRotation().Vector(); auto Put = [&](const FVector& P, FVector2D& O) { if (((P - Eye)|Look) < 20) return false; if (!PC->ProjectWorldLocationToScreen(P, O)) return false; O /= K; return true; }; const float Tn = 540.f/FMath::Tan(FMath::DegreesToRadians(PC->PlayerCameraManager->GetFOVAngle()*.5f))*(W/1080.f); const float Al0 = Al;
	if (H->Magic) for (AHeroCharacter* O : H->Magic->All)
	{
		if (!O || O->bDown || O->bAway) continue; const FVector Hd = O->GetMesh()->GetSocketLocation(TEXT("head")); const float D = float(FVector::Dist(Eye, Hd)); FVector2D P; const bool bMate = O->Team == H->Team; if (O != H) { const AHeroState* Ps = AHeroState::Get(this); const bool bPing = Ps && Ps->Stage == SFight && Ps->Carries(O) && Ps->PingAgo() < AHeroState::PingFor; O->Rim((bMate ? 3 : 4) + (bPing ? 2 : 0)); if (O->Shrouded()) continue; } const bool bHid = O != H && !bMate && H->Magic->Hidden(Eye, Hd) && O->Seen <= 0; if (bHid) continue;
		if (O->Act >= 0 && O->Act < CastN && !(O == H && H->CineW > .2f))
		{
			// the symbol: drops in, a ring closes round it, and as it goes off it bursts outward and is gone
			const float t = FMath::Clamp(O->ActT/O->ActWind, 0.f, 1.f), g = O->ActGo, Go_ = FMath::Max(g, 0.f)/.24f; if (Go_ < 1.f && Put(Hd + FVector(0, 0, 58.f + 10.f*(1.f - t)), P)) { const float In_ = 1.f - FMath::Pow(1.f - FMath::Min(O->ActT/.14f, 1.f), 3.f); const float S = (O->Act == CArrow ? 1.5f : 1.f)*FMath::Clamp(78.f*Tn/FMath::Max(D, 60.f), 44.f, 132.f)*(1.55f - .55f*In_ + (g >= 0 ? .75f*Go_ : .05f*FMath::Sin(t*PI))); Al = Al0*In_*(g >= 0 ? 1.f - Go_ : 1.f); const FLinearColor Tc = AHeroFx::Tint(AHeroMagic::Spell(O->Act).Pal), Bri(FMath::Min(1.f, Tc.R*1.05f + .06f), FMath::Min(1.f, Tc.G*1.05f + .06f), FMath::Min(1.f, Tc.B*1.05f + .06f)); const float Y = P.Y - S*.30f;
				Pic(TEXT("f_core"), P.X - S*.5f, Y - S*.5f, S, S, Fa(InkC, g >= 0 ? .35f : .80f)); Arc(P.X, Y, S*.455f, S*.50f, 0, 360.f*t, Bri); const float m = S*.60f; Pic(*FString::Printf(TEXT("i_%s"), O->Act == CArrow ? TEXT("bow") : Casts[O->Act].Icon), P.X - m*.5f, Y - m*.5f, m, m, FMath::Lerp(White, Bri, .25f + .5f*t)); } Al = Al0;
		}
		if (O != H && bMate && !H->bAway && Put(Hd + FVector(0, 0, 34), P)) { Text(O->Called(), P.X, P.Y - 29, 22, OursL, .5f, 3, 1.f); Box(P.X - 27, P.Y - 2, 54, 7, Fa(InkC, .7f)); Box(P.X - 25, P.Y, 50.f*FMath::Clamp(O->Health/100.f, 0.f, 1.f), 3, OursL); }
		if (O->ShieldOut > .1f && O->Act < 0 && Put(Hd + FVector(0, 0, 58), P))
		{
			// no shield: the split shield over his head, filling again from below while it comes back
			const float S = FMath::Clamp(50.f*Tn/FMath::Max(D, 60.f), 30.f, 78.f), u = 1.f - O->ShieldOut/AHeroState::Of(this).ShieldSecs(), Pp = 1.f + .8f*FMath::Exp(-u*5.f*9.f), z = S*Pp, Sk = FMath::Exp(-u*5.f*5.f)*7.f*FMath::Sin(T*62.f); Pic(TEXT("i_broken"), P.X - z*.5f + Sk - 1.5f, P.Y - z*.62f + 1.5f, z, z, Fa(InkC, .8f)); Pic(TEXT("i_broken"), P.X - z*.5f + Sk, P.Y - z*.62f, z, z, FMath::Lerp(FLinearColor(1.f, .20f, .12f), White, FMath::Square(u)));
		}
		if (O == H || (bMate && !H->bAway)) continue; if (O->GetMesh()->IsVisible() && Put(Hd + FVector(0, 0, 34), P)) Text(O->Called(), P.X, P.Y - 31, 22, bMate ? OursL : TheirsL, .5f, 3, 1.f); if ((H->bAway || O->SinceHurt < 3.5f || O->SinceBlock < 2.f || O->ShieldOut > 0) && Put(Hd + FVector(0, 0, 32), P)) { const float Wd = FMath::Clamp(62.f*Tn/FMath::Max(D, 60.f), 46.f, 110.f), X = P.X - Wd*.5f, Y = P.Y; Box(X - 2, Y - 2, Wd + 4, 9, Fa(InkC, .75f)); Box(X, Y, Wd*FMath::Clamp(O->Health/100.f, 0.f, 1.f), 5, O->Team == H->Team ? OursL : FLinearColor(1.f, .16f, .10f)); if (O->ShieldHp < 100.f) { Box(X - 2, Y + 7, Wd + 4, 5, Fa(InkC, .75f)); Box(X, Y + 8, Wd*(O->ShieldOut > 0 ? 0.f : O->ShieldHp/100.f), 3, White); } }
		if (O->Seen > 0 && Put(O->GetActorLocation(), P)) { const float Hh = FMath::Clamp(105.f*Tn/FMath::Max(D, 60.f), 14.f, 300.f), Wh = Hh*.46f, a = FMath::Min(1.f, O->Seen*2.f); const FLinearColor C(.36f, 1.f, .78f, a); for (int i = 0; i < 4; i++) { const float u = i & 1 ? 1.f : -1.f, v = i & 2 ? 1.f : -1.f, l = FMath::Max(9.f, Hh*.20f); Line(P.X + u*Wh - (u > 0 ? l : 0.f), P.Y + v*Hh, l, 3.f, C); Line(P.X + u*Wh, P.Y + v*Hh - (v > 0 ? l : 0.f), l, 3.f, C, true); } }
	}
	for (int32 i = 0; i < Nums.Num(); i++) { FNum& N = Nums[i]; N.T += Dt; if (N.T > .75f) { Nums.RemoveAt(i--); continue; } FVector2D P; if (N.V >= .5f && !N.bBlock && Put(N.P, P)) { const float u = N.T/.75f, Pp = 1.f + .5f*FMath::Exp(-N.T*22.f); Al = Al0*(1.f - FMath::Square(u)); Text((N.bHeal ? TEXT("+") : TEXT("")) + FString::FromInt(FMath::RoundToInt(N.V)), P.X + (N.bHeal ? -46 : 46), P.Y - 20 - 30*(1.f - FMath::Pow(1.f - u, 3.f)), 34*Pp, N.bHeal ? HealL : White, .5f, 2); Al = Al0; } }
	if (StruckT > 0) { StruckT -= Dt; const float t = FMath::Clamp(StruckT/.28f, 0.f, 1.f), r0 = 9.f + 6.f*(1.f - t), r1 = r0 + (bStruckKill ? 14.f : 9.f); const FLinearColor C = Fa(bStruckKill ? FLinearColor(1.f, .16f, .08f) : bStruckBlock ? FLinearColor(.55f, .55f, .6f) : White, t); for (int i = 0; i < 4; i++) { const float a = PI*.25f + i*PI*.5f; const FVector2D d(FMath::Cos(a), FMath::Sin(a)); FCanvasLineItem Li(FVector2D(W*.5f + d.X*r0, 540 + d.Y*r0)*K, FVector2D(W*.5f + d.X*r1, 540 + d.Y*r1)*K); Li.SetColor(C); Li.LineThickness = 2.4f*K; Canvas->DrawItem(Li); } }
}
void AHeroHUD::Warnings(AHeroCharacter* H)
{
	WarnT -= Dt; WarnIn = Go(WarnIn, WarnT > 0 ? 1.f : 0.f, WarnT > 0 ? 24.f : 10.f, Dt); if (WarnIn > .02f)
	{
		const FVector Hd = H->GetMesh()->GetSocketLocation(TEXT("head")) + FVector(0, 0, 34.f); FVector2D P; if (GetOwningPlayerController()->ProjectWorldLocationToScreen(Hd, P)) { P /= K; const float Ds = FVector::Dist(GetOwningPlayerController()->PlayerCameraManager->GetCameraLocation(), Hd), s = FMath::Clamp(420.f/Ds, .5f, 1.5f)*(1.f + .35f*(1.f - WarnIn) + .03f*FMath::Sin(T*13.f)); const FLinearColor Cl = bWarnRed ? FLinearColor(.95f, .07f, .03f) : bBlueWarn ? FLinearColor(.12f, .45f, 1.f) : FLinearColor(1.f, .55f, .10f); Pic(TEXT("f_halo"), P.X - 110*s, P.Y - 48*s, 220*s, 84*s, Fa(Cl, WarnIn)); }
	}
	if (LockT > 0) { FVector2D P; if (GetOwningPlayerController()->ProjectWorldLocationToScreen(LockAt, P)) { P /= K; for (int i = 0; i < 4; i++) { const float u = i & 1 ? 1.f : -1.f, v = i & 2 ? 1.f : -1.f; Line(P.X + u*26.f - (u > 0 ? 12.f : 0.f), P.Y + v*26.f, 12.f, 3.f, Pale); Line(P.X + u*26.f, P.Y + v*26.f - (v > 0 ? 12.f : 0.f), 12.f, 3.f, Pale, true); } } }
}
void AHeroHUD::Banners()
{
	if (Ban.T >= Ban.Len) return; Ban.T += Dt; const float a = Ease(Ban.T/.22f), o = FMath::Clamp((Ban.Len - Ban.T)/.35f, 0.f, 1.f), C = W*.5f; const AHeroState* Se = AHeroState::Get(this); const bool bFin = Se && Se->Stage == SEnd; const float Y = bFin ? 868.f : 150.f; Al = HudIn*FMath::Min(a, o)*(1.f - BigIn); const float S = (bFin ? 168.f : 92.f)*(1.f + .10f*(1.f - a)); const bool bBad = Ban.Art.Contains(TEXT("LOST")) || Ban.Art.Contains(TEXT("DOWN"));
	Text(Ban.Art, C, Y + 46 - S*.5f, S, bBad ? FLinearColor(.80f, .09f, .05f) : bFin && Ban.Art == TEXT("YOU WIN") ? Charge : Ivory, .5f, 0, 1.2f); Text(Ban.Line, C, Y + (bFin ? 146 : 112), bFin ? 40 : 28, Ivory, .5f, 1, .8f); Al = HudIn;
}
// ------------------------------------------------------------------ Barrow on screen
void AHeroHUD::Chart(AHeroCharacter* H, float X, float Y, float S, bool bBig)
{
	const float HW = 122.f, q = S/(HW*2.f); auto At = [&](const FVector& P) { return FVector2D(X + (float(P.Y)*.01f + HW)*q, Y + (HW - float(P.X)*.01f)*q); };
	auto Tri = [&](FVector2D a, FVector2D b, FVector2D c, FLinearColor C) { C.A *= Al; FCanvasTriangleItem I(a*K, b*K, c*K, GWhiteTexture); I.SetColor(C); I.BlendMode = SE_BLEND_Translucent; Canvas->DrawItem(I); };
	auto Man = [&](const FVector& P, float Yw, float Z, FLinearColor C) { const FVector2D p = At(P); const float z = Z*2.f; Pic(TEXT("m_man"), p.X - z, p.Y - z, z*2.f, z*2.f, C, 0.f, 1.f, Yw); };
	Pic(bBig ? TEXT("t_underb") : TEXT("t_under"), X, Y, S, S, White); const AHeroState* St = AHeroState::Get(this); const bool bW = St && St->Rules.Totems(); const float Dz = bBig ? 11.f : 7.f;
	// roots and gates that are still in the way
	{ static const FLinearColor Rt(.93f, .84f, .66f), Gt(.84f, .47f, .06f); for (int i = 0; i < 4; i++) if (FBarrow::Shut >> i & 1) { const FVector2D p = At(FBarrow::Mid(i)); const FBox2D F = FBarrow::Foot(i); const float h = float(F.GetSize().X)*.01f*q, w = FMath::Max(3.f, float(F.GetSize().Y)*.01f*q), h0 = FMath::Max(3.f, h); Box(p.X - w*.5f - 1, p.Y - h0*.5f - 1, w + 2, h0 + 2, Fa(InkC, .8f)); Box(p.X - w*.5f, p.Y - h0*.5f, w, h0, i < 2 ? Rt : Gt); } }
	// the wall, once it moves
	if (St && St->OverAt != 0.f && St->Stage == SFight) { const float r = St->Ring()*.01f*q; const FVector2D m(X + HW*q, Y + HW*q); for (int i = 0; i < 64; i++) { const float a = i*.0981748f, b = a + .0981748f; const FVector2D u(FMath::Cos(a), FMath::Sin(a)), v(FMath::Cos(b), FMath::Sin(b)); const float w = bBig ? 5.f : 3.f; Tri(m + u*r, m + v*r, m + u*(r + w), Charge); Tri(m + v*r, m + v*(r + w), m + u*(r + w), Charge); } }
	if (bBig) { const TArray<FVector>& M_ = FBarrow::Middles(); for (int i = 0; i < M_.Num(); i++) { const FString Nm_(FBarrow::Name(i)); if (Nm_.Len() < 2 || Nm_ == TEXT("Drain out") || Nm_ == TEXT("Gallery end") || Nm_ == TEXT("Gallery stair") || Nm_ == TEXT("Hall stair") || Nm_ == TEXT("Balcony stair")) continue; const FVector2D p = At(M_[i]); Text(Nm_, p.X, p.Y - 13, 21, White, .5f, 2, 1.f); } }
	if (bW) for (int i = 0; i < 2; i++) { const AHeroCharacter* Hd = St->Held[i]; const bool bFar = Hd && Hd->Team != H->Team && !H->bAway; const FVector2D p = At(bFar ? PingP[i] : Hd ? Hd->GetActorLocation() : St->TotAt[i]); if (Hd && St->PingAgo() < .9f) { const float u = St->PingAgo()/.9f, r = (bBig ? 46.f : 27.f)*(.25f + .75f*Ease(u)); Arc(p.X, p.Y, r, r + (bBig ? 5.f : 3.2f), 0.f, 360.f, Fa(Hd->Team == H->Team ? OursL : TheirsL, 1.f - u)); } const float z = (bBig ? 38.f : 22.f)*(St->Grab[i] > .02f ? 1.f + .14f*FMath::Sin(T*16.f) : 1.f); Text(i ? TEXT("B") : TEXT("A"), p.X + (Hd ? z*.42f*(i ? 1.f : -1.f) : 0.f), p.Y - z*(Hd ? 1.15f : .62f), z, !Hd ? Charge : Hd->Team == H->Team ? OursL : TheirsL, .5f, 3, 1.f); }
	// what his side can see
	for (auto& s : Spotted) if (const AHeroCharacter* O = s.Key.Get()) { const float a = FMath::Clamp(float(s.Value.W)*1.4f, 0.f, 1.f); if (a > .02f && !O->bDown) { const FVector2D p = At(FVector(s.Value.X, s.Value.Y, s.Value.Z)); Pic(TEXT("f_dot"), p.X - Dz - 2, p.Y - Dz - 2, Dz*2 + 4, Dz*2 + 4, Fa(InkC, .85f*a)); Pic(TEXT("f_dot"), p.X - Dz, p.Y - Dz, Dz*2, Dz*2, FLinearColor(1.f, .10f, .06f, a)); } }
	const AHeroCharacter* Me_ = H->bSpec && H->Spec.IsValid() ? H->Spec.Get() : H; if (H->Magic) for (AHeroCharacter* O : H->Magic->All) if (O && O != Me_ && !O->bAway && !O->bDown && (O->Team == H->Team || H->bAway)) Man(O->GetActorLocation(), O->GetActorRotation().Yaw, Dz, O->Team == H->Team ? OursL : TheirsL);
	if (!H->bAway && Me_) { const FVector P = Me_->GetActorLocation(); const float Yw = Me_ == H ? H->GetControlRotation().Yaw : Me_->GetActorRotation().Yaw; const FVector2D p = At(P); const float c = 34.f*q; Pic(TEXT("m_cone"), p.X - c, p.Y - c, c*2.f, c*2.f, FLinearColor(1, 1, 1, .34f), 0.f, 1.f, Yw); Man(P, Yw, Dz*1.2f, White); }
}
void AHeroHUD::Barrow(AHeroCharacter* H)
{
	const AHeroState* St = AHeroState::Get(this); if (!St || !FBarrow::bOn || St->Stage == SOff) { BigIn = 0.f; return; } APlayerController* PC = GetOwningPlayerController();
	if ((SpotT -= Dt) < 0 && H->Magic) { SpotT = .2f; for (AHeroCharacter* O : H->Magic->All) { if (!O || O->bAway || O->bDown || O->Team == H->Team || H->bAway) continue; bool b = O->Seen > 0; for (AHeroCharacter* F : H->Magic->All) { if (b) break; if (F == H && O->Shrouded()) continue; if (!F || F->Team != H->Team || F->bDown || F->bAway) continue; const FVector a = F->GetActorLocation() + FVector(0, 0, 60), e = O->GetActorLocation() + FVector(0, 0, 40); const FVector Wy = F == H ? H->GetControlRotation().Vector() : F->GetActorForwardVector(); b = ((e - a).GetSafeNormal2D()|Wy.GetSafeNormal2D()) > .45 && !H->Magic->Hidden(a, e); } if (b) Spotted.Add(O, FVector4(O->GetActorLocation(), 1.4)); } }
	for (auto I = Spotted.CreateIterator(); I; ++I) if ((I.Value().W -= Dt) <= 0 || !I.Key().IsValid()) I.RemoveCurrent();
	const AHeroCharacter* Who = H->bSpec && H->Spec.IsValid() ? H->Spec.Get() : H; const int32 z = FBarrow::Zone(Who->GetActorLocation()); if (z >= 0 && z != PlaceSeen) { PlaceSeen = z; PlaceT = 1.f; } PlaceT = Go(PlaceT, 0.f, 2.5f, Dt);
	const bool bBig = PC && Now == EGodScreen::None && (PC->IsInputKeyDown(EKeys::M) || FParse::Param(FCommandLine::Get(), TEXT("BigMap"))); BigIn = Go(BigIn, bBig ? 1.f : 0.f, 20.f, Dt); const float A0 = Al;
	Al = A0*(1.f - BigIn); if (Al > .01f) { Chart(H, 22, 14, 330, false); if (PlaceSeen >= 0) Text(FBarrow::Name(PlaceSeen), 187, 344, 27, FMath::Lerp(White, Charge, PlaceT), .5f, 2, 1.f); } Al = A0;
	for (int i = 0; i < 2; i++) if (const AHeroCharacter* Hd = St->Held[i]) { const int32 n = FMath::FloorToInt(float(St->GetServerWorldTimeSeconds())/AHeroState::PingEach); if (n != PingN[i] || PingW[i].Get() != Hd) { PingN[i] = n; PingW[i] = Hd; PingP[i] = Hd->GetActorLocation(); } } else PingW[i] = nullptr;
	const bool bW = St->Rules.Totems(); const int32 Me = H->Team ? 1 : 0; const float C = W*.5f; auto Nm = [](int i) { return i ? TEXT("B") : TEXT("A"); };
	// who just took what, said once in plain words
	for (int i = 0; i < 2; i++) { AHeroCharacter* Hd = St->Held[i]; if (Hd == HeldSeen[i].Get() && !HeldSeen[i].IsStale()) continue; const bool bWas = HeldSeen[i].IsValid(); HeldSeen[i] = Hd; if (!bW || St->Stage != SFight) continue; SayT = 0.f; SayC = Hd ? (Hd->Team == H->Team ? OursL : TheirsL) : Charge; SayS = Hd == H ? FString::Printf(TEXT("You have %s"), Nm(i)) : Hd ? FString::Printf(TEXT("%s has %s"), *Hd->Called(), Nm(i)) : bWas ? FString::Printf(TEXT("%s is on the ground"), Nm(i)) : FString(); if (Hd && !H->bAway) Score(Hd->Team == H->Team ? TEXT("TotemOurs") : TEXT("TotemTheirs"), Hd == H ? 1.f : .8f); if (Hd && St->OverAt == 0.f && St->Has(Hd->Team ? 1 : 0) == 2) { SayS = Hd->Team == H->Team ? TEXT("You hold both. Keep them until the clock runs out") : TEXT("They hold both. Get one back before the clock runs out"); SayT = -1.4f; } }
	if (bW && St->OverAt != 0.f && !bOverSeen && St->Stage == SFight) { bOverSeen = true; Banner(TEXT("OVERTIME"), FString(TEXT("The wall is coming in. Hold both totems to win")), 3.4f); Score(TEXT("Overtime")); Roar(); SayT = 9.f; } if (St->OverAt == 0.f) bOverSeen = false;
	if (SayT < 2.6f && Ban.T >= Ban.Len) { SayT += Dt; Al = A0*FMath::Min(Ease((SayT + 1.4f)/.2f), FMath::Clamp((2.6f - SayT)*3.f, 0.f, 1.f)); Text(SayS, C, 138, 34, SayC, .5f, 3, 1.1f); Al = A0; }
	if (bW && St->Stage == SFight)
	{
		// where they are, through walls, held to the edge of the screen when they are behind him
		const FVector Eye = PC->PlayerCameraManager->GetCameraLocation(); const FRotationMatrix Cm(PC->PlayerCameraManager->GetCameraRotation()); for (int i = 0; i < 2; i++)
		{
			const AHeroCharacter* Hd = St->Held[i]; if (Hd == Who) continue; const bool bFar = Hd && Hd->Team != H->Team && !H->bAway; const FVector P = bFar ? PingP[i] + FVector(0, 0, 150) : Hd ? Hd->GetActorLocation() + FVector(0, 0, 150) : St->TotAt[i] + FVector(0, 0, 430), V = P - Eye; const float D = float(V.Size()), f = float(V|Cm.GetUnitAxis(EAxis::X)), r = float(V|Cm.GetUnitAxis(EAxis::Y)), u = float(V|Cm.GetUnitAxis(EAxis::Z)); FVector2D O; bool bIn = f > 50.f && PC->ProjectWorldLocationToScreen(P, O); if (bIn) { O /= K; bIn = O.X > 70 && O.X < W - 70 && O.Y > 130 && O.Y < 860; }
			if (!bIn) { FVector2D d(r, f > 0 ? -u : FMath::Abs(u) + 60.f); d = d.SizeSquared() < 1e-6 ? FVector2D(0, 1) : d.GetSafeNormal(); const double k = FMath::Min((C - 90.)/FMath::Max(FMath::Abs(d.X), 1e-3), 330./FMath::Max(FMath::Abs(d.Y), 1e-3)); O = FVector2D(C, 500) + d*k; } if (D < 650.f && bIn && !Hd) continue; if (Hd && bIn) O.Y -= 40.; /* over his head, not across him */
			MarkP[i] = MarkP[i].IsZero() || (MarkP[i] - O).Size() < 40. ? O : MarkP[i] + (O - MarkP[i])*(1.f - FMath::Exp(-22.f*Dt)); const FVector2D q = MarkP[i]; const float Off = float((q - FVector2D(C, 540)).Size()); Al = A0*FMath::Clamp((Off - 60.f)/160.f, .22f, 1.f)*(1.f - BigIn); const FLinearColor Cl = !Hd ? Charge : Hd->Team == H->Team ? OursL : TheirsL; const float zz = 38.f*(1.f + .16f*(St->Grab[i] > .02f ? FMath::Sin(T*17.f) : 0.f)); Text(Nm(i), q.X, q.Y - zz*.58f, zz, Cl, .5f, 3, 1.2f); Text(FString::Printf(TEXT("%d m"), FMath::RoundToInt(D*.01f)), q.X, q.Y + 18, 19, White, .5f, 2, 1.f);
		}
		Al = A0; if (const int32 n = St->Carries(Who); n && !H->bAway) { Text(n == 2 ? FString(TEXT("You carry both totems")) : FString::Printf(TEXT("You carry %s"), Nm(St->Held[0] == Who ? 0 : 1)), C, 862, 27, Charge, .5f, 3, 1.f); if (Who == H) Text(TEXT("G to put it down"), C, 892, 19, Fa(White, .75f), .5f, 2, 1.f); }
		for (int i = 0; i < 2; i++) { const bool bNear = !St->Held[i] && FVector::Dist2D(Who->GetActorLocation(), St->TotAt[i]) < AHeroState::Reach; const float v = St->Grab[i]; if (!bNear) continue; const bool bMine = St->GrabBy[i] == Who; const float Wd = 300.f, X = C - Wd*.5f, Y = 800.f; Text(bMine ? FString::Printf(TEXT("Taking %s"), Nm(i)) : FString(TEXT("Someone else is at it")), C, Y - 40, 28, bMine ? White : HotC, .5f, 3, 1.f); Box(X - 2, Y - 2, Wd + 4, 12, Fa(InkC, .8f)); Box(X, Y, Wd*FMath::Clamp(v, 0.f, 1.f), 8, Charge); }
	}
	if (BigIn > .01f) { Al = A0*BigIn; Box(0, 0, W, 1080, FLinearColor(.006f, .008f, .007f, .74f)); Chart(H, C - 450, 112, 900, true); Al = A0; }
}
void AHeroHUD::Objective()
{
	if (Phase != EGodPhase::Waking) return; const float C = W*.5f, Y = 790.f, Wd = 300.f; Text(TEXT("Waking the statue"), C - Wd*.5f, Y - 36, 26, Ivory); Text(FString::Printf(TEXT("%.1f"), FMath::Max(0.f, 5.f*(1.f - Waking))), C + Wd*.5f, Y - 36, 26, Ivory, 1.f); Box(C - Wd*.5f, Y, Wd, 8, Fa(Rock, .74f)); Box(C - Wd*.5f, Y, Wd*FMath::Min(Waking, 1.f), 8, Pale);
}
void AHeroHUD::Make(int32 H)
{
	// drawn at twice the size it is shown, straight from distances, so the edge is perfectly smooth at any resolution
	Made = H; const float k = H/1080.f; const int32 N = FMath::CeilToInt(30.f*k)*2; auto Tex = [&](float Rad, float Half) { UTexture2D* X = UTexture2D::CreateTransient(N, N, PF_B8G8R8A8); X->SRGB = true; X->Filter = TF_Bilinear; X->AddressX = X->AddressY = TA_Clamp; X->NeverStream = true; FColor* D = static_cast<FColor*>(X->GetPlatformData()->Mips[0].BulkData.Lock(LOCK_READ_WRITE));
		for (int y = 0; y < N; y++) for (int x = 0; x < N; x++) { const float r = FVector2f(x + .5f - N*.5f, y + .5f - N*.5f).Size()*.5f, d = FMath::Abs(r - Rad*k) - Half*k; const float I = FMath::Clamp(.5f - d, 0.f, 1.f), Out = FMath::Clamp(.5f - (d - .9f*k), 0.f, 1.f)*.62f, A = I + Out*(1.f - I), Wt = A > 0 ? I/A : 0.f; const uint8 c = uint8(FMath::Lerp(18.f, 255.f, Wt)); D[y*N + x] = FColor(c, c, c, uint8(A*255.f)); }
		X->GetPlatformData()->Mips[0].BulkData.Unlock(); X->UpdateResource(); return X; };
	Ring = Tex(10.f, .95f); Dot = Tex(0.f, 1.5f);
}
void AHeroHUD::Aim(AHeroCharacter* H)
{
	const int32 Sy = int32(Canvas->ClipY); if (Made != Sy || !Ring || !Dot) Make(Sy);
	// opens with a snap on every cast and settles back; draws in a touch behind the shield; steps back while sprinting
	const float Sc = H->SinceCast(), Goal = Sc < .09f ? .55f : H->IsGuarding() ? -.14f : 0.f; const int32 N = 6; for (int i = 0; i < N; i++) { WideV += ((Goal - Wide_)*900.f - WideV*38.f)*Dt/N; Wide_ += WideV*Dt/N; } Glow += ((Sc < .16f ? 1.f : 0.f) - Glow)*(1.f - FMath::Exp(-(Sc < .16f ? 40.f : 7.f)*Dt)); Fade += ((H->IsDashing() ? .45f : .95f) - Fade)*(1.f - FMath::Exp(-8.f*Dt));
	auto Put = [&](UTexture2D* X, float k, const FLinearColor& Cl) { const float w = X->GetSizeX()*.5f*k*Circle; FCanvasTileItem I(FVector2D(Canvas->ClipX*.5f - w*.5f, Canvas->ClipY*.5f - w*.5f), X->GetResource(), FVector2D(w, w), Cl); I.BlendMode = SE_BLEND_Translucent; Canvas->DrawItem(I); };
	const FLinearColor Iv(1.f, .93f, .80f), Gd(1.f, .62f, .16f); const bool bHot = H->GloveLock > 0; FLinearColor R = bHot ? FLinearColor(1.f, .16f, .05f) : FMath::Lerp(Iv, Gd, Glow); R.A = Fade*HudIn; FLinearColor D = Gd; D.A = Fade*HudIn; Put(Ring, 1.f + Wide_, R); if (!bHot) Put(Dot, 1.f + .5f*Glow, D);
	// two dashes, right under the circle: a short bar each, filling again while it comes back
	for (int i = 0; i < FMath::Min(AHeroState::Of(this)[RDash], 2); i++) { const float w = H->DashWait[i], u = 1.f - w/FMath::Max(H->DashBack, .1f), Bw = 22.f*Circle, x = W*.5f + (AHeroState::Of(this)[RDash] == 1 ? -Bw*.5f : i ? 3.f : -3.f - Bw), y = 540 + 34.f*Circle, h = 4.6f; DashPop[i] = w <= 0.f && bDashOut[i] ? 1.f : ::Go(DashPop[i], 0.f, 7.f, Dt); bDashOut[i] = w > 0.f; const float p = DashPop[i]*1.6f; Box(x - 1.6f, y - 1.6f, Bw + 3.2f, h + 3.2f, FLinearColor(.005f, .004f, .01f, .55f*Fade)); if (w > 0.f) { Box(x, y, Bw, h, FLinearColor(1, 1, 1, .24f*Fade)); Box(x, y, Bw*u, h, Fa(Iv, .85f*Fade)); } else Box(x - p, y - p, Bw + 2*p, h + 2*p, Fa(FMath::Lerp(Gd, Iv, DashPop[i]), Fade)); }
	// how hot the spear is, round the circle. When it closes the spear can't be used until all of it has run out again
	const float G = bHot ? FMath::Clamp(H->GloveLock/FMath::Max(H->HotOf, .1f), 0.f, 1.f) : H->GloveHeat; if (G > .03f) { const float r = 19.f*Circle*(1.f + .18f*HotPop), a = FMath::Clamp(G*8.f, 0.f, 1.f)*Fade; const FLinearColor Hc = bHot ? FMath::Lerp(FLinearColor(1.f, .13f, .04f), White, .7f*HotPop) : FMath::Lerp(FLinearColor(1.f, .72f, .22f), FLinearColor(1.f, .16f, .05f), FMath::Square(G)); Arc(W*.5f, 540, r - 1.6f, r + 5.2f, 0.f, 360.f, FLinearColor(.005f, .004f, .01f, (bHot ? .60f : .42f)*a)); Arc(W*.5f, 540, r, r + 3.6f, 0.f, 360.f*G, Fa(Hc, a)); if (bHot) { const float s = 1.f + .22f*HotPop, y = 540 - r - 58; Text(TEXT("Too hot"), W*.5f + (HotPop > .02f ? FMath::Sin(T*62.f)*7.f*HotPop : 0.f), y, 27*s, FLinearColor(1.f, .30f, .14f), .5f, 2); } }
}

// ------------------------------------------------------------------ menus
// ------------------------------------------------------------------ title, lobby, and the words they share
EGodScreen AHeroHUD::Up() const { if (Now == EGodScreen::None) return EGodScreen::Pause; if (Root != EGodScreen::None) return Root; return Now == EGodScreen::Settings || Now == EGodScreen::Controls || Now == EGodScreen::Setup || (Now == EGodScreen::Casts && Was == EGodScreen::Pause) ? EGodScreen::Pause : EGodScreen::None; }
// behind black, the lobby is drawn for a moment first so its light, stone and pictures are all ready before anyone sees them
void AHeroHUD::Ready()
{
#if WITH_EDITOR
	FAssetCompilingManager::Get().FinishAllCompilation();        // pictures still being prepared report a tiny size, which would make the words too small to click
#endif
}
void AHeroHUD::Begin()
{
	Warm = 16; Veil = 1.f; Enter(EGodScreen::Lobby);
	for (const TCHAR* N : { TEXT("play"), TEXT("spells"), TEXT("settings"), TEXT("quit"), TEXT("back"), TEXT("resume"), TEXT("controls"), TEXT("leavematch"), TEXT("sure"), TEXT("start"), TEXT("host"), TEXT("joinwithcode"), TEXT("nearbylobbies"), TEXT("leavelobby"), TEXT("plus"), TEXT("solo"), TEXT("online"), TEXT("customgame"), TEXT("ranked"), TEXT("quickmatch"), TEXT("options"), TEXT("playagain"), TEXT("backtolobby"), TEXT("leave"), TEXT("fullgame"), TEXT("openmap"), TEXT("match"), TEXT("damage"), TEXT("movement"), TEXT("reset"), TEXT("switchside"), TEXT("changematch") }) { Art(*FString::Printf(TEXT("w_%s"), N)); Art(*FString::Printf(TEXT("w_%s_g"), N)); } for (const TCHAR* N : { TEXT("f_vein"), TEXT("f_side"), TEXT("f_foot"), TEXT("f_head"), TEXT("f_plate"), TEXT("f_platel"), TEXT("m_colosseum"), TEXT("m_fade") }) Art(N); for (const FCastInfo& C : Casts) Art(*FString::Printf(TEXT("i_%s"), C.Icon));
}
void AHeroHUD::DemoGo(int32 N) { if (N == 301) { bStarted = true; Begin(); } else if (N == 302) Cut(EGodScreen::Lobby); else if (N == 304) Cut(EGodScreen::Solo); else if (N == 305) Cut(EGodScreen::Online); else if (N == 306) Cut(EGodScreen::Home); else if (N >= 310 && N < 314) { SetTab = N - 310; In = .4f; } else if (N == 320) { SoloR.Set(RMates, 2); SoloR.Set(RFoes, 3); SoloR.Set(RDmg, 4); } else if (N == 321) { CustomR.Set(RFoes, 2); CustomR.Set(RMates, 1); CustomR.Set(RDmg, 4); CustomR.Set(RHpB, 4); CustomR.Set(RWait, 2); Spread(); } else if (N == 322) { SoloR = FHeroRules(); } else if (N == 323) { SorryT = 2.8f; } else if (N == 303) { Enter(EGodScreen::None); Open(EGodScreen::Pause); } else if (N == 300) Enter(EGodScreen::None); else if (N >= 200 && N < 300) Open(EGodScreen(N - 200)); }
void AHeroHUD::Enter(EGodScreen S)
{
	AHeroCharacter* H = Cast<AHeroCharacter>(GetOwningPawn()); if (!H) return; if (S == EGodScreen::Home && H->Net()) { UGameplayStatics::OpenLevel(this, FName(TEXT("/Game/Colosseum/Maps/Colosseum")), true, TEXT("game=/Script/BattleOfGods.HeroMode")); return; } const float Half = 88.f; if (HomeAt.IsZero()) { HomeAt = H->GetActorLocation(); HomeRot = H->GetActorRotation(); } if (!Lobby) Lobby = GetWorld()->SpawnActor<AHeroLobby>();
	FHitResult Ht; FCollisionQueryParams Q; Q.AddIgnoredActor(H); Q.AddIgnoredActor(Lobby); for (TActorIterator<APawn> Pw(GetWorld()); Pw; ++Pw) Q.AddIgnoredActor(*Pw); const bool bG = GetWorld()->LineTraceSingleByChannel(Ht, FVector(-2500, 0, 300), FVector(-2500, 0, -300), ECC_Pawn, Q); const float G = bG ? Ht.ImpactPoint.Z : HomeAt.Z - Half;
	const bool bM = S == EGodScreen::Home || S == EGodScreen::Lobby || S == EGodScreen::Solo || S == EGodScreen::Online, bGlide = bM && Root != EGodScreen::None && Warm <= 0; if (bM && Root == EGodScreen::None) { Unshuffle(); if (!H->Net()) { AHeroFoe::Deal(H); H->Unwatch(); if (H->bDown) { H->Rise(); H->Skin(0, 0.f, .01f); } H->Health = 100.f; } if (H->Magic) H->Magic->Wipe(); }
	if (!bM && !H->Net()) { if (AHeroState* St = AHeroState::Get(this)) St->Rules = SoloR; H->bFoes = false; } if (S == EGodScreen::Lobby && !H->Net()) if (AHeroState* St = AHeroState::Get(this)) St->Rules = CustomR; bRedeal = false; SorryT = 0.f;
	Lobby->Show(S == EGodScreen::Home ? 1 : S == EGodScreen::Solo ? 2 : S == EGodScreen::Online ? 3 : S == EGodScreen::Lobby ? 4 : 0, G, !bGlide); Nook = 0; Root = bM ? S : EGodScreen::None; ReadyT = 0.f; SpinV = 0.f; H->bPosed = bM;
	if (bGlide) { if (S == EGodScreen::Home) H->PoseYaw = FRotator::NormalizeAxis(H->PoseYaw)*.0f; } else if (bM) H->Stand(Lobby->Feet(), 0.f); else if (H->Net()) { if (H->GetController()) H->GetController()->SetControlRotation(FRotator(0, H->Team ? 180.f : 0.f, 0)); } else { H->Stand(HomeAt - FVector(0, 0, Half), HomeRot.Yaw); Clock = 100.f; Phase = EGodPhase::Fight; } Open(S);
}
void AHeroHUD::Blur(float Want)
{
	// lands exactly on 0 or 1: at high frame rates each step gets tiny, and a leftover sliver of blur would stay on the whole game
	float A = Go(Blurred, Want, 14.f, Dt); if (FMath::Abs(A - Want) < .02f) A = Want; if (Lobby) Lobby->Cover = A; if (A == Blurred) return; Blurred = A; AHeroCharacter* H = Cast<AHeroCharacter>(GetOwningPawn()); if (!H) return;
	FPostProcessSettings& P = H->Camera->PostProcessSettings; const bool b = A > 0.f; P.bOverride_DepthOfFieldFocalDistance = P.bOverride_DepthOfFieldFstop = P.bOverride_DepthOfFieldSensorWidth = b; P.DepthOfFieldFocalDistance = 12.f; P.DepthOfFieldSensorWidth = 24.576f; P.DepthOfFieldFstop = FMath::Lerp(32.f, 1.1f, FMath::Sqrt(A));
}
// a carved word; it turns to gold and leans in when you point at it. Size is the height of its capitals' line
bool AHeroHUD::Word(int32 Id, const TCHAR* N, float X, float Y, float Size, bool bOn, float Align)
{
	const FString A = FString::Printf(TEXT("w_%s"), N), B = A + TEXT("_g"); UTexture2D* Tx = Art(*A); if (!Tx) return false; const float k = Size/64.f, Wd = Tx->GetSizeX()*.5f*k, Hd = Tx->GetSizeY()*.5f*k; X -= Wd*Align + 16*k*(1.f - 2.f*Align); const bool b = Hot(X + 8*k, Y + 4*k, Wd - 16*k, Hd - 14*k) && In > .5f && !bCut; if (b) HotNow = Id; const float h = FMath::Max(Heat.FindOrAdd(Id), bOn ? 1.f : 0.f), g = 1.f + .07f*h, x = X - Wd*(g - 1.f)*Align - 16*k*0.f, y = Y - Hd*(g - 1.f)*.5f;
	if (h < .99f) Pic(*A, x, y, Wd*g, Hd*g, FLinearColor(1, 1, 1, 1.f - h)); if (h > .01f) Pic(*B, x, y, Wd*g, Hd*g, FLinearColor(1, 1, 1, h)); if (b && bClick) { Say(TEXT("S_UI_Press"), .6f); return true; } return false;
}
void AHeroHUD::HomeMenu()
{
	const float a = Ease((In - .15f)*1.2f); Al = a; Pic(TEXT("f_foot"), 0, 620, W, 460); Sh.X = -(1.f - a)*40.f; const float Y = 940; float X = 92; struct FW { const TCHAR* N; float S; }; static const FW L[] = { { TEXT("solo"), 84 }, { TEXT("online"), 84 }, { TEXT("spells"), 50 }, { TEXT("settings"), 50 }, { TEXT("quit"), 50 } };
	for (int i = 0; i < 5; i++) { const float y = Y + (84 - L[i].S)*.98f; const FString Wn = FString::Printf(TEXT("w_%s"), L[i].N); const bool c = Word(i == 4 ? 39 : 31 + i, L[i].N, X, y, L[i].S, !i && HotId != 32); X += (Art(*Wn) ? Art(*Wn)->GetSizeX()*.5f*L[i].S/64.f : 100.f) + (i < 2 ? 26.f : 18.f); if (c) { if (i == 0) Cut(EGodScreen::Solo); else if (i == 1) Cut(EGodScreen::Online); else if (i == 2) Open(EGodScreen::Casts); else if (i == 3) Open(EGodScreen::Settings); else FPlatformMisc::RequestExit(false); return; } }
	Sh = FVector2D::ZeroVector; Al = 1.f;
}
// the left side every in-game menu shares: where you are is lit, and a vein of gold runs to it from the edge
void AHeroHUD::Side()
{
	const float a = Ease(In); Al = 1.f; Pic(TEXT("f_side"), 0, 0, W, 1080, FLinearColor(1, 1, 1, (Now == EGodScreen::Pause ? a : 1.f))); const bool bOut = Root != EGodScreen::None; struct FW { const TCHAR* N; EGodScreen S; }; static const FW In4[] = { { TEXT("resume"), EGodScreen::None }, { TEXT("spells"), EGodScreen::Casts }, { TEXT("settings"), EGodScreen::Settings }, { TEXT("options"), EGodScreen::Setup }, { TEXT("controls"), EGodScreen::Controls } }, Out2[] = { { TEXT("settings"), EGodScreen::Settings }, { TEXT("controls"), EGodScreen::Controls } };
	const FW* L = bOut ? Out2 : In4; const int32 n = bOut ? 2 : 5; const float X = 150, Y0 = 268, D = 104; int32 On = INDEX_NONE; for (int i = 0; i < n; i++) if (Now == L[i].S && Now != EGodScreen::None) On = i; for (int i = 0; i < n; i++) if (HotId == i + 1) On = i; if (On == INDEX_NONE && Now == EGodScreen::Pause) On = 0; const float Yw = Y0 + FMath::Max(On, 0)*D; if (On != INDEX_NONE) { if (VeinY < 0) VeinY = Yw; if (FMath::Abs(Yw - VeinY) > 2.f && VeinIn > .05f) VeinIn = Go(VeinIn, 0.f, 26.f, Dt); else { VeinY = Yw; VeinIn = Go(VeinIn, 1.f, 9.f, Dt); } }
	Al = a; if (VeinIn > .02f) Pic(TEXT("f_vein"), 0, VeinY + 58, 560, 50, FLinearColor(1, 1, 1, 1), 0.f, VeinIn);
	for (int i = 0; i < n; i++) { Sh.X = -(1.f - Ease((In - i*.05f)*1.3f))*60.f; if (Word(i + 1, L[i].N, X, Y0 + i*D, 66, Now == L[i].S && Now != EGodScreen::None)) { Sh = FVector2D::ZeroVector; if (Now != L[i].S) Open(L[i].S); return; } } Sh = FVector2D::ZeroVector;
	if (bOut) { if (Word(5, TEXT("back"), X, 930, 44)) Open(Root); return; } if (Word(5, LeaveT > 0 ? TEXT("sure") : TEXT("leavematch"), X, 930, 44)) { if (LeaveT > 0) { LeaveT = 0; Cut(EGodScreen::Home); } else LeaveT = 3.f; }
	if (Now != EGodScreen::Pause) return; const AHeroState* S = AHeroState::Get(this); const AHeroCharacter* Hc = Cast<AHeroCharacter>(GetOwningPawn()); if (!S || !Hc) return; float y = 268;
	if (bNet) { const float R = W - 92; Text(TEXT("Lobby code"), R, 74, 32, White, 1.f, 3); Text(Hc->Code, R, 108, 84, Charge, 1.f, 3); Text(TEXT("Friends can still join"), R, 208, 25, Fa(White, .6f), 1.f, 1); if (GetNetMode() == NM_ListenServer && Word(64, TEXT("backtolobby"), R, 250, 44, false, 1.f)) { bClick = false; bBackLobby = true; return; } }
	// the match behind the menu, and the options people reach for most
	const int32 Me = Hc->Team ? 1 : 0; Text(FString::Printf(TEXT("%d to %d"), S->Points[Me], S->Points[1 - Me]), Sx, y - 30, 96, White, 0.f, 3); y += 118; const FHeroRules& R = Ed(); for (const int32 r : { RFoeSkill, RMateSkill, RWait, RDmg, RHeat }) { if ((r == RFoeSkill && (!R[RFoes] || R.Still())) || (r == RMateSkill && (!R[RMates] || R.Still()))) continue; Opt(r, Sx, Sx + 470, 360, y); y += 62; } if (!MayEdit()) Text(TEXT("Only the host can change these"), Sx, y + 6, 25, Fa(White, .6f), 0.f, 1);
}
bool AHeroHUD::Item(int32 Id, const FString& S, float X, float Y, float Size, float Wd)
{
	float& h = Heat.FindOrAdd(Id); const bool b = Hot(X - 20, Y - 6, Wd, Size + 18) && In > .6f; if (b) HotNow = Id; const float Lag = FMath::Clamp((In - .12f*(Id % 10)*.5f)/.5f, 0.f, 1.f), O = -(1.f - Ease(Lag))*70.f; if (h > .02f) Box(X - 26.f + O, Y + Size*.14f, 4.f, Size*.98f*h, Fa(Pale, h));        /* a short gold bar marks where you are */ Text(S, X + O, Y, Size, Fa(FMath::Lerp(FLinearColor(Ivory.R*.8f, Ivory.G*.8f, Ivory.B*.8f), White, h), Lag), 0.f, 0, 0.f); if (b && bClick) { Say(TEXT("S_UI_Press"), .6f); return true; } return false;
}
void AHeroHUD::PauseMenu()
{
	Side(); Al = 1.f;
}
bool AHeroHUD::Slider(int32 Id, const TCHAR* Name, float Y, float& V, float Lo, float Hi, const FString& Shown)
{
	const float X = Sx + 470, L = 360; const bool b = Hot(X - 10, Y - 4, L + 20, 40) && In > .6f; if (b || Drag == Id) HotNow = Id; if (b && bClick) Drag = Id; const float h = Heat.FindOrAdd(Id); Text(Name, Sx, Y - 1, 30, FMath::Lerp(White, Charge, h), 0.f, 3); bool bCh = false; if (Drag == Id && bHeld) { const float N = FMath::Lerp(Lo, Hi, FMath::Clamp(float(M.X - X - 8)/(L - 16), 0.f, 1.f)); bCh = N != V; V = N; } const float q = FMath::Clamp((V - Lo)/(Hi - Lo), 0.f, 1.f), s = 22.f + 6.f*h; Line(X, Y + 17, L, 3.f, Dim); Line(X, Y + 17, 8 + (L - 16)*q, 4.f, Ivory); Line(X + 8 + (L - 16)*q, Y + 17 - s*.5f, s, 7.f, h > .5f ? White : Ivory, true); Text(Shown, X + L + 24, Y - 1, 28, White, 0.f, 3); return bCh;
}
int32 AHeroHUD::Choice(int32 Id, const TCHAR* Name, float Y, const TCHAR* Shown)
{
	const float X = Sx + 470, L = 360; const bool a = Hot(X - 14, Y - 6, 46, 44) && In > .6f, b = Hot(X + L - 32, Y - 6, 46, 44) && In > .6f; if (a || b) HotNow = Id + (b ? 100 : 0); const float ha = Heat.FindOrAdd(Id), hb = Heat.FindOrAdd(Id + 100); Text(Name, Sx, Y - 1, 30, FMath::Lerp(White, Charge, FMath::Max(ha, hb)), 0.f, 3); auto Ar = [&](float x, float h, float r) { Text(r > 0 ? TEXT("<") : TEXT(">"), x, Y - 1 - 2*h, 28.f + 4.f*h, FMath::Lerp(Dim, White, h), .5f, 0, 0.f); }; Ar(X + 8, ha, 180.f); Ar(X + L - 8, hb, 0.f); Text(Shown, X + L*.5f, Y - 1, 29, White, .5f, 3); if (bClick && (a || b)) { Say(TEXT("S_UI_Press"), .5f); return b ? 1 : -1; } return 0;
}
bool AHeroHUD::Toggle(int32 Id, const TCHAR* Name, float Y, bool& V)
{
	const float X = Sx + 470; const bool b = Hot(X - 10, Y - 6, 140, 44) && In > .6f; if (b) HotNow = Id; const float h = Heat.FindOrAdd(Id); Text(Name, Sx, Y - 1, 30, FMath::Lerp(White, Charge, h), 0.f, 3); Frame(X + 2, Y + 5, 24, 24, V ? Ivory : Dim, 2.6f); if (V) Box(X + 8, Y + 11, 12, 12, Ivory); Text(V ? TEXT("On") : TEXT("Off"), X + 50, Y - 1, 28, V ? White : Dim, 0.f, 3); if (b && bClick) { V = !V; Say(TEXT("S_UI_Press"), .5f, V ? 1.06f : .94f); return true; } return false;
}
void AHeroHUD::SettingsMenu()
{
	Side(); if (Now != EGodScreen::Settings) return; Al = Ease((In - .2f)*1.4f); float Y = 214; const float D = 54; auto Head = [&](const TCHAR* S) { Text(S, Sx, Y - 4, 27, Charge, 0.f, 3); Y += 42; };
	bool c = false; Head(TEXT("Play")); c |= Slider(11, TEXT("Mouse speed"), Y, Mouse, .2f, 3.f, FString::Printf(TEXT("%.2f"), Mouse)); Y += D; c |= Toggle(12, TEXT("Invert up and down"), Y, bInvert); Y += D; c |= Slider(13, TEXT("Field of view"), Y, View, 70.f, 100.f, FString::FromInt(FMath::RoundToInt(View))); Y += D; c |= Slider(14, TEXT("Aim circle"), Y, Circle, .6f, 2.f, FString::Printf(TEXT("%d%%"), FMath::RoundToInt(Circle*100))); Y += D; if (Choice(15, TEXT("Warning halo"), Y, bBlueWarn ? TEXT("Blue and red") : TEXT("Gold and red"))) { bBlueWarn = !bBlueWarn; c = true; } Y += D + 14;
	Head(TEXT("Picture")); static const TCHAR* Qn[5] = { TEXT("Low"), TEXT("Medium"), TEXT("High"), TEXT("Best"), TEXT("Film") }; static const TCHAR* Wn[3] = { TEXT("Full screen"), TEXT("Borderless"), TEXT("Window") }; static const TCHAR* Cn[4] = { TEXT("No limit"), TEXT("60"), TEXT("120"), TEXT("144") };
	if (const int32 d = Choice(16, TEXT("Quality"), Y, Qn[Quality])) { Quality = FMath::Clamp(Quality + d, 0, 3); bVideo = c = true; } Y += D; if (const int32 d = Choice(17, TEXT("Display"), Y, Wn[Window])) { Window = (Window + d + 3)%3; bVideo = c = true; } Y += D; if (const int32 d = Choice(18, TEXT("Frame limit"), Y, Cn[Cap])) { Cap = (Cap + d + 4)%4; bVideo = c = true; } Y += D; c |= Toggle(19, TEXT("Ink outlines"), Y, bInkLines); Y += D + 14;
	Head(TEXT("Sound")); c |= Slider(20, TEXT("Volume"), Y, Volume, 0.f, 1.f, FString::Printf(TEXT("%d%%"), FMath::RoundToInt(Volume*100))); Y += D; c |= Slider(22, TEXT("Crowd"), Y, Stands, 0.f, 1.f, FString::Printf(TEXT("%d%%"), FMath::RoundToInt(Stands*100))); if (bVideo) { bVideo = false; GetWorldTimerManager().SetTimerForNextTick(this, &AHeroHUD::ApplyVideo); /* never while the frame is being drawn */ } if (c) Apply(); Al = 1.f;
}
void AHeroHUD::ControlsMenu()
{
	Side(); if (Now != EGodScreen::Controls) return; Al = Ease((In - .2f)*1.4f); struct FL { const TCHAR* A; const TCHAR* B; const TCHAR* S; }; static const FL L[] = { { TEXT("WASD"), nullptr, TEXT("Move") }, { TEXT("Shift"), nullptr, TEXT("Dash the way you are moving. You have two") }, { TEXT("Space"), nullptr, TEXT("Jump") }, { TEXT("Ctrl"), TEXT("C"), TEXT("Crouch") }, { TEXT("LMB"), nullptr, TEXT("Strike with your spear. Two full combos in a row and it is too hot to use") }, { TEXT("RMB"), nullptr, TEXT("Hold up your shield") }, { TEXT("1"), TEXT("4"), TEXT("Your four spells") }, { TEXT("Scroll"), TEXT("E"), TEXT("Pick a spell, then use it") }, { TEXT("Q"), nullptr, TEXT("Divine Arrow, once you have taken enough health") }, { TEXT("B"), nullptr, TEXT("Change your spells") }, { TEXT("Tab"), nullptr, TEXT("Scoreboard") }, { TEXT("M"), nullptr, TEXT("The whole map, with the name of every place") }, { TEXT("O"), nullptr, TEXT("Ink outlines on or off") }, { TEXT("R"), nullptr, TEXT("Against bots that stand still: next four spells") } };
	float Y = 214; for (const FL& l : L) { const float kw = FMath::Max(30.f, Wide(l.A, 20) + 18.f), x = Sx + kw*.5f; Key(l.A, x, Y + 17); if (l.B) { const float e = Sx + kw; if (*l.A == '1') Text(TEXT("to"), e + 19, Y + 5, 19, Dim, .5f, 1, 0.f); Key(l.B, e + (*l.A == '1' ? 56 : 24), Y + 17); } Text(l.S, Sx + 190, Y + 1, 28, White, 0.f, 3); Y += 51; } Al = 1.f;
}
// every spell there is, by what it is for. One of your four slots is lit: click a spell and it goes in there, whatever was in it before
void AHeroHUD::Put(int32 S, int32 C)
{
	int32 Had = INDEX_NONE; for (int j = 0; j < 4; j++) if (Load[j] == C) Had = j; if (Had == S) { Say(TEXT("S_UI_Hover"), .5f); return; } if (Had != INDEX_NONE) { Swap(Load[S], Load[Had]); Swap(Cd[S], Cd[Had]); Pop[Had] = 1.f; } else Load[S] = C;
	Pop[S] = 1.f; Say(TEXT("S_UI_Equip"), .9f); SaveSettings();
}
void AHeroHUD::CastMenu()
{
	APlayerController* PC = GetOwningPlayerController(); const float a = Ease(In), X = W*.5f - 800, Y = 110 + (1.f - a)*50, Rx = X + 1120; Al = a; Box(0, 0, W, 1080, FLinearColor(.006f, .003f, .005f, .66f)); bCarved = true; Text(TEXT("Pick four spells"), X, Y - 34, 72, White); int32 Hv = -1; const bool bLive_ = In > .7f; float y = Y + 84;
	for (int k = 0; k < 5; k++)
	{
		const FKind& Kd = Kinds[k]; const int32 Per = k ? 8 : 10; const float Gx = k ? 113.f : 92.f, Tl = k ? 82.f : 70.f, Rs = Tl + 40.f, Rh = Rs*((Kd.N + Per - 1)/Per) + 22.f; Line(X, y - 20, 1060, 2.f, FLinearColor(1, 1, 1, .10f)); const bool bKOff = Root != EGodScreen::Home && Kd.N && AHeroState::Of(this).Bans(Kd.Id[0]); Text(Kd.Name, X, y + 24, 32, bKOff ? Dim : Ivory, 0.f, 0, 0.f); if (bKOff) Text(TEXT("Off here"), X, y + 60, 21, HotC, 0.f, 1, 0.f);
		for (int i = 0; i < Kd.N; i++)
		{
			const int32 Id = Kd.Id[i]; const float x = X + 150 + (i%Per)*Gx, yy = y + (i/Per)*Rs; int32 In4 = INDEX_NONE; for (int j = 0; j < 4; j++) if (Load[j] == Id) In4 = j; const bool bOff = Root != EGodScreen::Home && AHeroState::Of(this).Bans(Id), b = Hot(x - 9, yy - 8, Gx - 2, Rs - 2) && bLive_ && !bOff; if (b) { HotNow = 200 + Id; Hv = Id; } const float Al1 = Al; if (bOff) Al *= .28f; const float h = Heat.FindOrAdd(200 + Id), s = Tl*(1.f + .08f*h);
			Slot(Id, x + Tl*.5f - s*.5f, yy + Tl*.5f - s*.5f, s, In4 != INDEX_NONE); Text(Casts[Id].Name, x + Tl*.5f, yy + Tl + 5, k ? 19 : 16, In4 != INDEX_NONE ? Pale : FMath::Lerp(Ivory, Pale, h), .5f, 0, .7f); if (In4 != INDEX_NONE) { Box(x + Tl - 22, yy, 22, 24, Pale); Text(FString::FromInt(In4 + 1), x + Tl - 11, yy - 2, 21, InkC, .5f, 0, 0.f); }
			Al = Al1; if (b && bClick) { const bool bNew = In4 == INDEX_NONE; Put(Sel, Id); if (bNew) Sel = (Sel + 1)%4; }
		}
		y += Rh;
	}
	if (PC && bLive_) { const FKey Nk[4] = { EKeys::One, EKeys::Two, EKeys::Three, EKeys::Four }; for (int j = 0; j < 4; j++) if (PC->WasInputKeyJustPressed(Nk[j])) { if (Hv >= 0) Put(j, Hv); Sel = j; } }
	if (Hv >= 0) Seen = Hv; const FCastInfo& C = Casts[Seen]; Pic(*FString::Printf(TEXT("i_%s"), C.Icon), Rx, Y + 100, 120, 120, Ivory); Text(C.Name, Rx + 146, Y + 98, 48, Ivory, 0.f, 0, 0.f); Text(C.Job, Rx + 148, Y + 158, 23, Ivory, 0.f, 0, .7f); Text(FString::Printf(TEXT("Ready again after %d s"), int32(C.Cooldown)), Rx + 148, Y + 190, 23, Dim, 0.f, 1, 0.f); Para(C.Says, Rx, Y + 256, 470, 27, Ivory);
	Text(TEXT("Your four"), Rx, Y + 476, 32, Ivory, 0.f, 0, 0.f);
	for (int j = 0; j < 4; j++) { const float x = Rx + j*112, y0 = Y + 530; const bool b = Hot(x - 4, y0 - 4, 104, 128) && bLive_; if (b) { HotNow = 230 + j; if (Load[j] >= 0) Seen = Load[j]; } PutIn[j] = ::Go(PutIn[j], j == Sel ? 1.f : 0.f, 18.f, Dt); const float u = PutIn[j], s = 96.f*(1.f + .04f*FMath::Max(Pop[j], 0.f) + .03f*Heat.FindOrAdd(230 + j)), e = 6.f; Slot(Load[j], x + 48 - s*.5f, y0 + 48 - s*.5f, s, b); if (u > .02f) Frame(x - e, y0 - e, 96 + 2*e, 96 + 2*e, Fa(Charge, u), 3.4f); Text(FString::FromInt(j + 1), x + 48, y0 + 104, 23, FMath::Lerp(Dim, Charge, u), .5f, 0, 0.f); if (b && bClick) { Sel = j; Say(TEXT("S_UI_Press"), .5f, .9f + .05f*j); } }
	Text(TEXT("Click a spell to put it in the gold slot"), Rx, Y + 672, 23, Dim, 0.f, 1, 0.f); if (Word(21, Root == EGodScreen::None ? TEXT("ready") : TEXT("back"), Rx, Y + 730, 60)) Open(Root); bCarved = false; Al = 1.f;
}
// ------------------------------------------------------------------ playing with other people
FString AHeroHUD::Note, AHeroHUD::Wanted;
void AHeroHUD::EndPlay(const EEndPlayReason::Type Why) { if (GEngine) { GEngine->OnNetworkFailure().Remove(Lost[0]); GEngine->OnTravelFailure().Remove(Lost[1]); } Beacon.Reset(); if (Why == EEndPlayReason::Quit) FHeroOnline::Get().Sleep(); else if (GetNetMode() == NM_ListenServer) FHeroOnline::Get().Close(); Super::EndPlay(Why); }
bool AHeroHUD::Host(bool bNow)
{
	AHeroMode* G = GetWorld()->GetAuthGameMode<AHeroMode>(); if (!G || GetNetMode() != NM_Standalone) return false; Nook = 0; { FString Rs; TArray<FString> L; if (FParse::Value(FCommandLine::Get(), TEXT("Rules="), Rs)) { Rs.ParseIntoArray(L, TEXT("+")); for (const FString& s : L) { FString a, b; if (s.Split(TEXT(":"), &a, &b)) CustomR.Set(FCString::Atoi(*a), FCString::Atoi(*b)); } } } if (AHeroState* St = AHeroState::Get(this)) St->Rules = CustomR; if (!G->OpenArena(FHeroOnline::NewCode(), !bNow)) { Note = TEXT("Could not open a lobby. Is the game already open in another window?"); return false; }
	Note.Reset(); UE_LOG(LogTemp, Display, TEXT("HERO net: lobby code %s"), *G->Code); if (FHeroOnline::Get().Ready()) FHeroOnline::Get().Open(G->Code, 10); Copy(); if (bNow) { UltCharge = 0.f; Enter(EGodScreen::None); } return true;
}
void AHeroHUD::Copy() { const AHeroCharacter* H = Cast<AHeroCharacter>(GetOwningPawn()); const AHeroMode* G = GetWorld()->GetAuthGameMode<AHeroMode>(); const FString C = G && !G->Code.IsEmpty() ? G->Code : H ? H->Code : FString(); if (C.IsEmpty()) return; if (!bDemoMouse && !FParse::Param(FCommandLine::Get(), TEXT("HeroBot"))) FPlatformApplicationMisc::ClipboardCopy(*C); CopiedT = 2.4f; }
void AHeroHUD::Join(const FString& To) { Note.Reset(); if (Wanted.IsEmpty()) Wanted = TEXT("the lobby"); Joining = To; JoinAt = FPlatformTime::Seconds(); Say(TEXT("S_UI_Equip"), 1.f, .9f); if (APlayerController* PC = GetOwningPlayerController()) PC->ClientTravel(To, TRAVEL_Absolute); }
// a code: first anyone on this network who is calling it out, then the internet
void AHeroHUD::Seek(const FString& C) { const FString Cn = FHeroOnline::Clean(C); if (Cn.Len() != FHeroOnline::Len || !Joining.IsEmpty()) return; Note.Reset(); Wanted = Cn; SeekAt = FPlatformTime::Seconds(); bAsked = false; bNoFar = false; }
void AHeroHUD::NetTick()
{
	AHeroCharacter* H = Cast<AHeroCharacter>(GetOwningPawn()); if (H && !bApplied) { bApplied = true; Apply(); }        // on a friend's machine the hero arrives after the screen does
	const double N = FPlatformTime::Seconds(); FHeroOnline& O = FHeroOnline::Get(); const bool bOpen = GetNetMode() == NM_ListenServer, bLook = GetNetMode() == NM_Standalone && (Now == EGodScreen::Lobby || SeekAt > 0.); if (Root != EGodScreen::None || bOpen) O.Wake();
	if ((bOpen || bLook) && !Beacon) Beacon = MakeShared<FHeroBeacon>(); if (Beacon) { if (bOpen) { int32 n = 0; for (FConstPlayerControllerIterator I = GetWorld()->GetPlayerControllerIterator(); I; ++I) n++; if (const AHeroMode* G = GetWorld()->GetAuthGameMode<AHeroMode>()) { UNetDriver* Nd = GetWorld()->GetNetDriver(); const bool bFar = Nd && Nd->GetSocketSubsystem() && FString(Nd->GetSocketSubsystem()->GetSocketAPIName()).Contains(TEXT("EOS")); Beacon->Call(bFar ? 0 : GetWorld()->URL.Port, n, 10, G->Code, !G->bWaiting); } } else if (bLook) Beacon->Listen(); else Beacon.Reset(); }
	if (SeekAt > 0. && Joining.IsEmpty())
	{
		if (Beacon) if (const FArenaSeen* S = Beacon->Seen.FindByPredicate([&](const FArenaSeen& X) { return X.Code == Wanted && !X.bFar; })) { const FString At = S->At; SeekAt = 0.; Join(At); return; }
		if (!bAsked && O.Ready()) { bAsked = true; O.Find(Wanted, [W = TWeakObjectPtr<AHeroHUD>(this), Cn = Wanted](const FString& At) { if (AHeroHUD* U = W.Get(); U && U->SeekAt > 0. && U->Wanted == Cn) { if (At.IsEmpty()) U->bNoFar = true; else { U->SeekAt = 0.; U->Join(At); } } }); }
		if (SeekAt > 0. && N - SeekAt > (O.Has() && !bNoFar ? 9. : 3.2)) { SeekAt = 0.; Note = FString::Printf(TEXT("No lobby with the code %s"), *Wanted); if (!O.Ready()) Note += O.Has() ? TEXT(" nearby, and the internet can't be reached") : TEXT(" on this network"); Say(TEXT("S_UI_No"), .5f); }
	}
	if (!Joining.IsEmpty() && N - JoinAt > 14.) { Note = FString::Printf(TEXT("%s does not answer"), *Wanted); Joining.Reset(); if (GEngine) GEngine->CancelPending(GetWorld()); }
	// the lobby on a friend's machine, and the moment the host starts
	if (H && H->Net() && bStarted && !bCut) { if (H->bWait && !bWaited) { bWaited = true; UE_LOG(LogTemp, Display, TEXT("HERO net: in the lobby %s"), *H->Code); if (Root != EGodScreen::Lobby) { Veil = 1.f; Enter(EGodScreen::Lobby); } } else if (!H->bWait && bWaited) { bWaited = false; Veil = 1.f; Enter(EGodScreen::None); UE_LOG(LogTemp, Display, TEXT("HERO net: fight, %d here"), [&] { int32 n = 0; for (TActorIterator<AHeroCharacter> I(GetWorld()); I; ++I) n++; return n; }()); } }
	if (Lobby && H && H->Net() && H->bWait && Root == EGodScreen::Lobby && FVector::Dist2D(H->GetActorLocation(), Lobby->Feet()) > 4.) { const float Yw = H->PoseYaw; H->Stand(Lobby->Feet(), 0.f); H->PoseYaw = Yw; }        // the host's machine may still be placing him when the lobby opens
	if (Lobby && H && H->Net()) { int32 k = 0; const bool bIn = Root == EGodScreen::Lobby; for (TActorIterator<AHeroCharacter> I(GetWorld()); I; ++I) if (*I != H && !I->bPuppet) { if (bIn && I->bWait) { I->bPosed = true; I->WaitAt = k < AHeroLobby::Spots ? Lobby->Friend(k, 0.f) : FVector(-2500, 0, -4000); I->PoseYaw = (k & 1 ? -1.f : 1.f)*(k < 2 ? 9.f : k < 4 ? 15.f : k < 6 ? 5.f : 12.f); k++; } else if (I->bPosed) { I->bPosed = false; I->WaitAt = FVector::ZeroVector; } } for (int32 i = 0; i < AHeroLobby::Spots; i++) Lobby->Full[i] = i < k ? 1.f : 0.f; People_ = k; }
	// for the tests: -HeroHost opens the arena at once, -HeroLobby waits for -HeroLobby=N friends and starts, -HeroJoin=address or code walks into one
	static bool bDid = false; static double Again = 0.; int32 Need = 0; if (FParse::Value(FCommandLine::Get(), TEXT("HeroLobby="), Need) && bOpen && People_ >= Need && Root == EGodScreen::Lobby) { if (Again <= 0.) Again = N + 7.; else if (N > Again) { Again = N + 999.; Start(); } }
	if (!bDid && Joining.IsEmpty() && SeekAt <= 0. && N > Again && GetNetMode() == NM_Standalone && Now == EGodScreen::Home && In >= 1.f) { FString A; if (FParse::Param(FCommandLine::Get(), TEXT("HeroHost"))) { bDid = true; Host(true); } else if (Need) { bDid = true; Enter(EGodScreen::Lobby); Host(false); } else if (FParse::Value(FCommandLine::Get(), TEXT("HeroJoin="), A)) { Again = N + 5.; if (FHeroOnline::Clean(A).Len() == 5 && !A.Contains(TEXT("."))) Seek(A); else if (A == TEXT("near")) { if (Beacon && Beacon->Seen.Num()) Seek(Beacon->Seen[0].Code); else { SeekAt = N; Wanted = TEXT("near"); Again = N + 3.5; } } else Join(A); } }
}
void AHeroHUD::Start()
{
	if (ReadyT > 0 || !Lobby) return; ReadyT = .001f; Lobby->Flash = 1.f; Say(TEXT("S_UI_ReadyUp"));
}
// where the title was: the same place and light, with the hero in the middle and a spot for every friend. Everything clickable is a carved word, like on the title
void AHeroHUD::LobbyMenu()
{
	AHeroCharacter* H = Cast<AHeroCharacter>(GetOwningPawn()); if (!H || !Lobby) return; const float Tn = Lobby->Turned(), a = FMath::SmoothStep(.60f, 1.f, Tn), C = W*.5f, R = W - 92; const bool bHost = GetNetMode() == NM_ListenServer, bGuest = GetNetMode() == NM_Client, bL = a > .7f && !bCut && ReadyT <= 0; const FString Code = bHost ? GetWorld()->GetAuthGameMode<AHeroMode>()->Code : H->Code; Al = 1.f; Pic(TEXT("f_foot"), 0, 620, W, 460); Al = a; Pic(TEXT("f_head"), 0, 0, W, 300); CopiedT = FMath::Max(0.f, CopiedT - Dt);
	// the spots: a plus while they are open, a name once somebody stands there. The ninth shows itself when the rest are taken
	TArray<AHeroCharacter*> Who; for (TActorIterator<AHeroCharacter> I(GetWorld()); I; ++I) if (*I != H && I->bWait && !I->bPuppet) Who.Add(*I); Lobby->Seats = Who.Num() >= 8 ? 9 : 8; const bool bBusy = !Joining.IsEmpty() || SeekAt > 0.;
	for (int i = 0; i < AHeroLobby::Spots; i++)
	{
		const FVector P = Canvas->Project(Lobby->Friend(i, 142.f + 2.f*FMath::Sin(T*1.25f + i*1.7f))), F = Canvas->Project(Lobby->Friend(i, 0.f)); const float x = P.X/K, y = P.Y/K, yf = F.Y/K, z = i < 4 ? 1.f : .76f; Lobby->Lit[i] = 0.f; if (i < Who.Num()) { const FVector Tp = Canvas->Project(Lobby->Friend(i, 200.f)); Text(Who[i]->Called(), Tp.X/K, Tp.Y/K - 18, 28*z, Who[i]->Team == H->Team ? OursL : TheirsL, .5f, 3); continue; } if (bGuest || i >= Lobby->Seats) continue;
		const bool bIn_ = FMath::Abs(M.X - x) < (i < 4 ? 74.f : 58.f), b = bIn_ && Hot(x - 80, y - 74, 160, yf - y + 90) && bL && HotNow < 0 && !(Nook && x > R - 520); if (b) HotNow = 50 + i; const float h = Heat.FindOrAdd(50 + i), Ld = Lobby->Down(i)*(!(i & 1) && !bHost ? 1.f - FMath::Max(NookIn[0], NookIn[1]) : 1.f); if (Ld < .02f) continue; Lobby->Lit[i] = h; Al = a*Ld*(i < 4 ? 1.f : .62f + .38f*h); Word(60 + i, TEXT("plus"), x, y - 62*z, (100 + 12*h)*z, h > .5f, .5f); if (i < 4 || h > .3f) { Al = a*Ld*(i < 4 ? .85f + .15f*h : h); Text(TEXT("Add a friend"), x, y + 34*z, 25, FMath::Lerp(White, Charge, h), .5f, 3); } Al = a; if (b) HotNow = 50 + i; if (b && bClick) { bClick = false; Say(TEXT("S_UI_Press"), .5f); if (bHost) Copy(); else if (!bBusy) Host(); }
	}
	// which game: two words at the top, the way it is now lit
	{ const float Sz = 50; auto Wd = [&](const TCHAR* N) { return Art(*FString::Printf(TEXT("w_%s"), N))->GetSizeX()*.5f*Sz/64.f; }; const float w0 = Wd(TEXT("openmap")), w1 = Wd(TEXT("fullgame")); float x = C - (w0 + w1 + 26)*.5f; const bool bO = Ed()[RMap] == 1; auto Pk = [&](bool o) { bClick = false; if (!MayEdit()) { Say(TEXT("S_UI_No"), .4f); return; } Say(TEXT("S_UI_Press"), .4f); if (o != bO) Change(RMap, o ? 1 : -1); }; Al = a*(bO ? 1.f : .45f); if (Word(75, TEXT("openmap"), x, 44, Sz, bO) && bL) Pk(true); x += w0 + 26; Al = a*(bO ? .45f : 1.f); if (Word(76, TEXT("fullgame"), x, 44, Sz, !bO) && bL) Pk(false); Al = a; SorryT = FMath::Max(0.f, SorryT - Dt); Text(SorryT > 0 && !SorryS.IsEmpty() ? *SorryS : (Ed()[RMap] == 1 ? TEXT("Colosseum, no objective, last side standing") : Ed().Totems() ? TEXT("Under the Floor, steal the totems") : TEXT("Under the Floor, last side standing")), C, 116, 26, SorryT > 0 && !SorryS.IsEmpty() ? Charge : Fa(White, .7f), .5f, 1); }
	// who fights whom: both sides by name, and how many bots each one gets
	int32 Nt[2] = {}, Nb[2] = {}; const FHeroRules& Rl = Ed(); { TArray<AHeroCharacter*> Sd[2]; Sd[H->Team & 1].Add(H); for (AHeroCharacter* O : Who) Sd[O->Team & 1].Add(O); for (int s = 0; s < 2; s++) Nt[s] = Sd[s].Num(); if (const AHeroState* St = AHeroState::Get(this)) St->Bots(Nt, Nb); float y = bHost || bGuest ? 286.f : 92.f; const float X = 92; Pic(TEXT("m_fade"), 0, 0, 640, 1080, FLinearColor(1, 1, 1, .8f));
	for (int s = 0; s < 2; s++)
	{
		const FLinearColor Cl = s == (H->Team & 1) ? OursL : TheirsL; Text(s ? TEXT("Far side") : TEXT("Near side"), X, y, 32, Cl, 0.f, 3); Text(FString::FromInt(Nt[s] + Nb[s]), X + 312, y, 32, Cl, 1.f, 3); y += 42; Line(X, y, 312, 2.f, Fa(Cl, .8f)); y += 8;
		for (AHeroCharacter* O : Sd[s]) { const bool bMay = (O == H || bHost) && bL, b = bMay && Hot(X - 8, y - 2, 328, 36); const int32 Id = 420 + (O == H ? 0 : 1 + Who.IndexOfByKey(O)); if (b) HotNow = Id; const float h = Heat.FindOrAdd(Id); Text(O->Called(), X + 8*h, y, 28, FMath::Lerp(White, Charge, h), 0.f, 3); if (h > .02f) Text(TEXT("Switch side"), X + 312, y + 3, 22, Fa(Charge, h), 1.f, 1); if (b && bClick) { bClick = false; Say(TEXT("S_UI_Press"), .5f); if (H->Net()) H->ServerSide(O); else H->Team ^= 1; } y += 35; }
		for (int i = 0; i < Nb[s]; i++) { Text(AHeroFoe::Name(s, i), X, y, 28, Fa(White, .55f), 0.f, 3); Text(Rl.Still() ? TEXT("Bot, stands still") : *FString::Printf(TEXT("%s bot"), FHeroRules::Info(RMateSkill).Say[Rl[s ? RFoeSkill : RMateSkill]]), X + 312, y + 3, 22, Fa(White, .5f), 1.f, 1); y += 35; }
		if (!(Nt[s] + Nb[s])) { Text(TEXT("Nobody yet"), X, y, 28, Fa(White, .4f), 0.f, 3); y += 35; } y += 6; Opt(s ? RFoes : RMates, X, X + 150, 162, y, 25.f, TEXT("Bots")); y += 58;
	}
	Opt(RFill, X, X + 150, 162, y, 25.f, TEXT("Even sides")); y += 48; const TArray<int32> Ch = Changed(Rl); for (int i = 0; i < Ch.Num() && i < 4; i++) { const bool bMore = i == 3 && Ch.Num() > 4; Text(bMore ? FString::Printf(TEXT("and %d more"), Ch.Num() - 3) : FString::Printf(TEXT("%s: %s"), RuleName(Ch[i]), FHeroRules::Info(Ch[i]).Say[Rl[Ch[i]]]), X, y, 23, Fa(Charge, .9f), 0.f, 1); y += 29; if (y > 890) break; } }
	// the code, big enough to read out loud
	if (bHost || bGuest) { Text(TEXT("Lobby code"), 92, 58, 30, Fa(White, .8f), 0.f, 3); const bool b = Hot(84, 84, 360, 110) && bL; if (b) HotNow = 70; const float h = FMath::Max(Heat.FindOrAdd(70), FMath::Min(CopiedT, 1.f)); float x = 92; for (int i = 0; i < Code.Len(); i++) x += Text(Code.Mid(i, 1), x, 86, 92, FMath::Lerp(White, Charge, h), 0.f, 3) + 7; Text(CopiedT > 0 ? TEXT("Copied, send it on") : TEXT("Click to copy"), 92, 196, 27, CopiedT > 0 ? Charge : Fa(White, .85f), 0.f, 1); if (b && bClick) { bClick = false; Say(TEXT("S_UI_Press"), .5f); Copy(); } const FHeroOnline& O = FHeroOnline::Get(); if (bHost && !O.Ready()) Text(O.Has() ? TEXT("Internet play can't be reached, works nearby") : TEXT("Works for people on your network"), 92, 230, 25, Fa(White, .60f), 0.f, 1); }
	// top right: the ways in
	if (!bHost && !bGuest)
	{
		float y = 48; if (Word(72, TEXT("joinwithcode"), R, y, 54, Nook == 1, 1.f) && bL && !bBusy) { bClick = false; Nook = Nook == 1 ? 0 : 1; Typed.Reset(); Note.Reset(); } y += 74; if (Nook == 1) CodeBox(R, y + 8, bL); NookIn[0] = Go(NookIn[0], Nook == 1 ? 1.f : 0.f, 14.f, Dt); y += 176*NookIn[0];
		if (Word(73, TEXT("nearbylobbies"), R, y, 54, Nook == 2, 1.f) && bL && !bBusy) { bClick = false; Nook = Nook == 2 ? 0 : 2; Note.Reset(); } y += 82; NookIn[1] = Go(NookIn[1], Nook == 2 ? 1.f : 0.f, 14.f, Dt); if (Nook == 2) Near(R, y, bL); y += 180*NookIn[1]; const float ys = y + 4; if (Nook == 1) {} else if (bBusy) Text(!Joining.IsEmpty() ? FString::Printf(TEXT("Joining %s"), *Wanted) : FString::Printf(TEXT("Looking for %s"), *Wanted), R, ys, 30, Charge, 1.f, 3); else if (!Note.IsEmpty()) Text(Note, R, ys, 26, HotC, 1.f, 3);
	}
	else if (Word(74, LeaveT > 0 ? TEXT("sure") : TEXT("leavelobby"), R, 48, 54, false, 1.f) && bL) { bClick = false; if (LeaveT > 0) { LeaveT = 0; Cut(EGodScreen::Home); return; } LeaveT = 3.f; }
	// bottom left, exactly where the title had its words. It opens the lobby first, then starts the match
	{
		const float Y = 940; float X = 92; auto Wd = [&](const TCHAR* N, float S) { return Art(*FString::Printf(TEXT("w_%s"), N))->GetSizeX()*.5f*S/64.f; }; if (bGuest) { Text(TEXT("Waiting for the host to start"), X, Y + 35, 42, White, 0.f, 3); X += Wide(TEXT("Waiting for the host to start"), 44, 3) + 50; }
		else { const TCHAR* N = bHost ? TEXT("start") : TEXT("host"); if (Word(bHost ? 49 : 71, N, X, Y, 84, true) && bL && !bBusy) { bClick = false; if (!bHost) Host(); else if (!(Nt[0] + Nb[0]) || !(Nt[1] + Nb[1])) { SorryT = 3.2f; SorryS = TEXT("One side is empty. Switch someone over or give it a bot"); Say(TEXT("S_UI_No"), .5f); } else Start(); } X += Wd(N, 84) + 30; }
		struct FW { const TCHAR* N; int32 Id; }; static const FW L[] = { { TEXT("switchside"), 77 }, { TEXT("options"), 43 }, { TEXT("spells"), 41 }, { TEXT("settings"), 42 }, { TEXT("back"), 44 } }; for (const FW& w : L) { if (w.Id == 44 && (bHost || bGuest)) continue; const bool c = Word(w.Id, w.N, X, Y + 33.3f, 50) && bL; X += Wd(w.N, 50) + 18; if (!c || (bBusy && w.Id == 44)) continue; bClick = false; if (w.Id == 77) { Say(TEXT("S_UI_Press"), .5f); if (H->Net()) H->ServerSide(H); else H->Team ^= 1; continue; } if (w.Id == 43) { SetTab = 0; Open(EGodScreen::Setup); } else if (w.Id == 41) Open(EGodScreen::Casts); else if (w.Id == 42) Open(EGodScreen::Settings); else Cut(EGodScreen::Online); return; }
	}
	// your four, bottom right
	for (int i = 0; i < 4; i++) { const float x = R - 275 + i*71.f, y = 958; const bool b = Hot(x, y, 62, 62) && bL; if (b) HotNow = 45 + i; const float s = 62.f*(1.f + .07f*Heat.FindOrAdd(45 + i)); Slot(Load[i], x + 31 - s*.5f, y + 31 - s*.5f, s, b); if (b && bClick) { Say(TEXT("S_UI_Press"), .5f); Open(EGodScreen::Casts); return; } }
	if (ReadyT > 0 && (ReadyT += Dt) > .75f) { if (bHost) { if (AHeroMode* G = GetWorld()->GetAuthGameMode<AHeroMode>()) bGo = true; ReadyT = 0.f; } else Cut(EGodScreen::None); }
	// drag anywhere else to turn the hero; he keeps a little of the spin
	if (bClick && HotNow < 0) { bSpin = true; SpinX = M.X; } if (!bHeld) bSpin = false; if (bSpin) { const float d = M.X - SpinX; SpinX = M.X; H->PoseYaw -= d*.42f; SpinV = Go(SpinV, -d*.42f/FMath::Max(Dt, .001f), 20.f, Dt); } else { H->PoseYaw += SpinV*Dt; SpinV = Go(SpinV, 0.f, 4.f, Dt); } Al = 1.f;
}
// five boxes; the fifth letter sends it, nothing to press
void AHeroHUD::CodeBox(float R, float Y, bool bL)
{
	APlayerController* PC = GetOwningPlayerController(); if (!PC) return; const bool bBusy = !Joining.IsEmpty() || SeekAt > 0.; const float S = 74, D = 84, X0 = R - D*5 + (D - S); const FString Show = bBusy ? Wanted : Typed; for (int i = 0; i < 5; i++) { const float x = X0 + i*D; const bool bAt = i == Show.Len() && !bBusy; Box(x, Y, S, 92, FLinearColor(0, 0, 0, .55f)); Frame(x, Y, S, 92, bAt ? Charge : FLinearColor(1, 1, 1, i < Show.Len() ? .55f : .24f), 2.6f); if (i < Show.Len()) Text(Show.Mid(i, 1), x + S*.5f, Y + 9, 66, bBusy ? Charge : White, .5f, 3); else if (bAt && FMath::Fmod(T, 1.f) < .55f) Box(x + S*.5f - 1.5f, Y + 22, 3, 48, Charge); }
	{ const FString St = !Joining.IsEmpty() ? FString::Printf(TEXT("Joining %s"), *Wanted) : SeekAt > 0. ? FString::Printf(TEXT("Looking for %s"), *Wanted) : Note; if (St.IsEmpty()) Text(PLATFORM_MAC ? TEXT("Type it, or paste it") : TEXT("Type it, or paste with Ctrl V"), R, Y + 106, 25, Fa(White, .7f), 1.f, 1); else Text(St, R, Y + 104, 27, bBusy ? Charge : HotC, 1.f, 3); } if (bBusy || !bL) return; auto P = [&](const FKey& k) { return PC->WasInputKeyJustPressed(k); }; const int32 Was_ = Typed.Len(); const bool bCtl = PC->IsInputKeyDown(EKeys::LeftControl) || PC->IsInputKeyDown(EKeys::RightControl) || PC->IsInputKeyDown(EKeys::LeftCommand) || PC->IsInputKeyDown(EKeys::RightCommand);
	if (bCtl && P(EKeys::V)) { FString Cp; FPlatformApplicationMisc::ClipboardPaste(Cp); Typed = FHeroOnline::Clean(Cp.Left(64)); } else if (!bCtl) { static const FKey Nk[10] = { EKeys::Zero, EKeys::One, EKeys::Two, EKeys::Three, EKeys::Four, EKeys::Five, EKeys::Six, EKeys::Seven, EKeys::Eight, EKeys::Nine }, Pk[10] = { EKeys::NumPadZero, EKeys::NumPadOne, EKeys::NumPadTwo, EKeys::NumPadThree, EKeys::NumPadFour, EKeys::NumPadFive, EKeys::NumPadSix, EKeys::NumPadSeven, EKeys::NumPadEight, EKeys::NumPadNine }; for (int i = 0; i < 10; i++) if (P(Nk[i]) || P(Pk[i])) Typed = FHeroOnline::Clean(Typed + FString::FromInt(i)); for (TCHAR c = 'A'; c <= 'Z'; c++) if (P(FKey(FName(*FString::Chr(c))))) Typed = FHeroOnline::Clean(Typed + FString::Chr(c)); }
	if (P(EKeys::BackSpace) && Typed.Len()) { Typed.LeftChopInline(1); Note.Reset(); } if (Typed.Len() > Was_) { Say(TEXT("S_UI_Hover"), .5f, 1.f + .04f*Typed.Len()); Note.Reset(); if (Typed.Len() == 5) { const FString C = Typed; Typed.Reset(); Seek(C); } }
}
void AHeroHUD::Near(float R, float Y, bool bL)
{
	const float Wd = 470; if (!Beacon || !Beacon->Seen.Num()) { const int32 n = int32(T*2.5f)%4; const float w = Wide(TEXT("Looking for lobbies on your network"), 27, 1); Text(TEXT("Looking for lobbies on your network"), R - 40, Y + 4, 27, Fa(White, .7f), 1.f, 1); for (int i = 0; i < 3; i++) Box(R - 32 + i*12, Y + 26, 5, 5, i < n ? White : FLinearColor(1, 1, 1, .18f)); return; }
	for (int32 i = 0; i < FMath::Min(Beacon->Seen.Num(), 4); i++) { const FArenaSeen& S = Beacon->Seen[i]; const float y = Y + i*62; const bool b = Hot(R - Wd, y, Wd, 54) && bL && Joining.IsEmpty() && SeekAt <= 0.; if (b) HotNow = 80 + i; const float h = Heat.FindOrAdd(80 + i); Box(R - Wd, y, Wd, 54, FLinearColor(0, 0, 0, .50f + .15f*h)); if (h > .02f) Box(R - Wd, y + 27*(1.f - h), 4, 54*h, Charge); Text(S.Code, R - Wd + 20, y + 6, 36, FMath::Lerp(White, Charge, h), 0.f, 3); Text(FString::Printf(TEXT("%s   %d of %d"), S.bFight ? TEXT("Fighting") : TEXT("Waiting"), S.In, S.Max), R - 18, y + 12, 26, Fa(White, .75f), 1.f, 1); if (b && bClick) { bClick = false; Say(TEXT("S_UI_Press"), .6f); const FString Cn = S.Code; Seek(Cn); break; } }
}
void AHeroHUD::ScoreMenu()
{
	int32 n[2] = {}; const AHeroCharacter* H = Cast<AHeroCharacter>(GetOwningPawn()); if (H) for (TActorIterator<AHeroCharacter> I(GetWorld()); I; ++I) if (!I->bAway) n[I->Team == H->Team ? 0 : 1]++; const float Ht = 260 + 50*(FMath::Clamp(n[0], 1, 5) + FMath::Clamp(n[1], 1, 5)), a = Ease(In*1.4f), X = W*.5f - 660, Y = 470 - Ht*.5f - (1.f - a)*30; Al = a; Panel(X, Y, 1320, Ht, .95f); Board(X, Y + 34); Al = 1.f;
}
// both sides, whoever they are: how many each has put down, how often he fell, and the health he took
void AHeroHUD::Board(float X, float Y)
{
	const AHeroCharacter* H = Cast<AHeroCharacter>(GetOwningPawn()); const AHeroState* St = AHeroState::Get(this); if (!H || !St) return; TArray<const AHeroCharacter*> Who[2]; for (TActorIterator<AHeroCharacter> I(GetWorld()); I; ++I) if (!I->bAway) Who[I->Team == H->Team ? 0 : 1].Add(*I); const int32 Me = H->Team ? 1 : 0; float y = Y;
	for (int s = 0; s < 2; s++)
	{
		Who[s].Sort([](const AHeroCharacter& P, const AHeroCharacter& Q) { return P.Dealt > Q.Dealt; }); const FLinearColor Cl = s ? TheirsL : OursL; Text(FString::FromInt(St->Points[s ? 1 - Me : Me]), X + 60, y - 4, 58, Cl, 0.f, 3); Text(s ? TEXT("Their side") : TEXT("Your side"), X + 130, y + 16, 32, Cl, 0.f, 3); if (!s) { Text(TEXT("Downs"), X + 850, y + 24, 23, Fa(White, .6f), .5f, 1); Text(TEXT("Fell"), X + 1010, y + 24, 23, Fa(White, .6f), .5f, 1); Text(TEXT("Damage"), X + 1185, y + 24, 23, Fa(White, .6f), .5f, 1); if (St->Rules.Totems()) Text(TEXT("Totems"), X + 690, y + 24, 23, Fa(White, .6f), .5f, 1); } y += 70; Line(X + 60, y, 1200, 2.4f, Cl);
		y += 10; if (!Who[s].Num()) Text(TEXT("Nobody yet"), X + 86, y + 6, 28, Dim, 0.f, 3); for (int i = 0; i < FMath::Min(Who[s].Num(), 5); i++) { const AHeroCharacter* O = Who[s][i]; const float A = Ease((In - i*.05f)*1.8f), yy = y + i*50; if (O == H) Box(X + 60, yy, 1200, 46, FLinearColor(1, 1, 1, .08f*A)); const FLinearColor C = Fa(O->bDown ? FLinearColor(1, 1, 1, .45f) : White, A); Text(O->Called(), X + 86, yy + 6, 29, O == H ? Fa(Charge, A) : C, 0.f, 3); if (St->Rules.Totems()) Text(FString::FromInt(O->Took), X + 690, yy + 6, 29, C, .5f, 3); Text(FString::FromInt(O->Downs), X + 850, yy + 6, 29, C, .5f, 3); Text(FString::FromInt(O->Outs), X + 1010, yy + 6, 29, C, .5f, 3); Text(FString::FromInt(FMath::RoundToInt(O->Dealt)), X + 1185, yy + 6, 29, C, .5f, 3); } y += FMath::Max(1, FMath::Min(Who[s].Num(), 5))*50 + 34;
	}
}

// ------------------------------------------------------------------ the match: what each screen shows when its stage changes
void AHeroHUD::Roar() { if (CrowdSnd.Num() > 5) if (USoundWave* S = CrowdSnd[5 + FMath::RandRange(0, CrowdSnd.Num() - 6)]) UGameplayStatics::PlaySound2D(this, S, .75f); }
void AHeroHUD::Shuffle()
{
	if (!bRandom) { bRandom = true; for (int i = 0; i < 4; i++) Own[i] = Load[i]; } TArray<int32> L; for (const FKind& k : Kinds) for (int32 i = 0; i < k.N; i++) if (!AHeroState::Of(this).Bans(k.Id[i])) L.Add(k.Id[i]); for (int i = 0; i < 4; i++) { Cd[i] = 0.f; Pop[i] = 1.f; if (!L.Num()) { Load[i] = -1; continue; } const int32 j = FMath::RandRange(0, L.Num() - 1); Load[i] = L[j]; L.RemoveAt(j); }
}
void AHeroHUD::Unshuffle() { if (bRandom) for (int i = 0; i < 4; i++) Load[i] = Own[i]; bRandom = false; }
void AHeroHUD::MatchTick(AHeroCharacter* H)
{
	const AHeroState* S = AHeroState::Get(this); if (!S) return; if (OverT > 4.05f && OverT - Dt <= 4.05f && S->Stage == SEnd) { const int32 m = H->Team ? 1 : 0; Ban = { S->Won == 2 ? TEXT("DRAW") : H->bAway ? (S->Won ? TEXT("FAR SIDE WINS") : TEXT("NEAR SIDE WINS")) : S->Won == m ? TEXT("YOU WIN") : TEXT("YOU LOSE"), FString::Printf(TEXT("%d to %d"), S->Points[m], S->Points[1 - m]), TEXT(""), 0.f, 3.7f }; Roar(); }
	if (OverT > 0.f && (OverT -= Dt) <= 0.f && S->Stage == SEnd && Root == EGodScreen::None) { Open(EGodScreen::Over); return; } if (S->Turn == TurnSeen) return; TurnSeen = S->Turn; const int32 Me = H->Team ? 1 : 0; UE_LOG(LogTemp, Display, TEXT("HERO sees: stage %d round %d points %d to %d, side %d at %.0f %.0f %.0f%s"), S->Stage, S->Round, S->Points[0], S->Points[1], H->Team, H->GetActorLocation().Y*.01, H->GetActorLocation().X*.01, H->GetActorLocation().Z*.01, FBarrow::bOn && S->Stage == SFight && !FBarrow::Walk(H->GetActorLocation()) ? TEXT(" IN A WALL") : TEXT("")); const bool bWatch = H->bAway; static FString Ln_;
	switch (S->Stage)
	{
	case SOff: if (H->Magic) H->Magic->Wipe(); break;
	case SReady: if (H->Magic) H->Magic->Wipe(); if (Now == EGodScreen::Over) Open(EGodScreen::None); for (int i = 0; i < 4; i++) { Cd[i] = 0.f; Pop[i] = 1.f; } if (S->Round <= 1) UltCharge = S->Rules[RUltStart] ? 1.f : 0.f; if (S->Rules[RPick]) Shuffle(); else Unshuffle(); CountN = 0; Ban.T = Ban.Len; Feeds.Reset(); KillN = 0; if (Tune.IsValid()) Tune->FadeOut(1.2f, 0.f); break;
	case SFight: if (S->Round) Score(TEXT("Fight")); HeldSeen[0] = HeldSeen[1] = nullptr; SayT = 9.f; bOverSeen = false; TickN = 99; if (S->Round && S->Rules.Totems() && !bWatch) Banner(TEXT("FIGHT"), S->Round == 1 ? FString(TEXT("Steal the totems. Hold more of them when the clock runs out")) : FString(TEXT("Steal the totems")), S->Round == 1 ? 3.f : 1.8f); else if (S->Round) Banner(TEXT("FIGHT"), S->Round > 1 || bWatch ? FString() : FString(Me ? TEXT("You fight for the far side") : TEXT("You fight for the near side")), 1.3f); break;
	case SOver: Ln_ = S->Won == 2 ? FString::Printf(TEXT("A point each, %d to %d"), S->Points[Me], S->Points[1 - Me]) : FString::Printf(TEXT("%d to %d"), S->Points[Me], S->Points[1 - Me]); Banner(S->Won == 2 ? TEXT("DRAW") : bWatch ? (S->Won ? TEXT("FAR SIDE WINS") : TEXT("NEAR SIDE WINS")) : S->Won == Me ? TEXT("ROUND WON") : TEXT("ROUND LOST"), Ln_, 3.2f); { const bool bLast = T - KillAt < .8f; if (bLast && KillSay.IsValid()) KillSay->FadeOut(1.1f, 0.f); static int32 Tk = 0; Tk++; Tune = Score(S->Won == 2 ? TEXT("RoundDraw") : bWatch || S->Won == Me ? *FString::Printf(TEXT("RoundWon%d"), Tk%3 + 1) : *FString::Printf(TEXT("RoundLost%d"), Tk%2 + 1), bWatch ? .6f : 1.f, bLast ? .55f : .05f); } Roar(); break;
	case SEnd: OverT = 6.1f; Ban.T = Ban.Len; if (Tune.IsValid()) Tune->FadeOut(.5f, 0.f); Tune = Score(S->Won == 2 || bWatch || S->Won == Me ? TEXT("MatchWon") : TEXT("MatchLost")); break;
	}
}
// three, two, one, while everybody lands
void AHeroHUD::CountIn()
{
	const AHeroState* S = AHeroState::Get(this); if (!S || S->Stage != SReady) return; const int32 n = FMath::Clamp(FMath::CeilToInt(S->Left()), 1, 3); if (n != CountN) { CountN = n; CountP = 1.f; Say(TEXT("S_UI_Count"), 1.15f - .15f*n, .92f + .03f*n); } CountP = Go(CountP, 0.f, 9.f, Dt); if (S->Rules.Goal() && S->Points[0] == S->Points[1] && S->Points[0] >= S->Rules.Goal() - 1) Text(TEXT("Next point wins"), W*.5f, 176, 44, Charge, .5f, 3); const float s = 170.f*(1.f + .35f*CountP); Text(FString::FromInt(n), W*.5f, 316 - s*.5f, s, FMath::Lerp(White, Charge, CountP), .5f, 3);
	if (!Hint.IsEmpty() && HintT > 0) return; if (!bNet || GetNetMode() != NM_Standalone) Text(S->Rules[RPick] ? TEXT("Your spells are new every round") : TEXT("B to change your spells"), W*.5f, 440, 26, Fa(White, .8f), .5f, 2);
}
void AHeroHUD::OverMenu()
{
	const AHeroState* S = AHeroState::Get(this); const AHeroCharacter* H = Cast<AHeroCharacter>(GetOwningPawn()); if (!S || !H) return; const int32 Me = H->Team ? 1 : 0; const float a = Ease(In*1.2f), X = W*.5f - 660; Al = a; Box(0, 0, W, 1080, FLinearColor(.004f, .003f, .005f, .66f)); const bool bWon = S->Won == Me, bDraw = S->Won == 2; Sh.X = -(1.f - a)*50.f;
	Text(bDraw ? TEXT("Draw") : H->bAway ? (S->Won ? TEXT("Far side wins") : TEXT("Near side wins")) : bWon ? TEXT("You win") : TEXT("You lose"), X + 56, 70, 120, bDraw || H->bAway ? White : bWon ? Charge : TheirsL, 0.f, 3); Sh.X = 0.f; { const int32 Sc = FMath::RoundToInt(S->Lasted); Text(FString::Printf(TEXT("%s%d min %02d s"), S->Rules.Rounds() ? *FString::Printf(TEXT("%d %s, "), S->Round, S->Round == 1 ? TEXT("round") : TEXT("rounds")) : TEXT(""), Sc/60, Sc%60), X + 1260, 150, 28, Fa(White, .75f), 1.f, 1); } Board(X, 236); const bool bGuest = GetNetMode() == NM_Client, bL = In > .7f; float x = X + 60; const float Y = 940;
	auto Wd = [&](const TCHAR* N, float Sz) { const UTexture2D* A = Art(*FString::Printf(TEXT("w_%s"), N)); return (A ? A->GetSizeX()*.5f*Sz/64.f : 200.f) + 24.f; };
	if (bGuest) { Text(TEXT("Waiting for the host"), x, Y + 35, 42, White, 0.f, 3); x += Wide(TEXT("Waiting for the host"), 42, 3) + 50; }
	else { if (Word(91, TEXT("playagain"), x, Y, 84, true) && bL) { bClick = false; if (AHeroState* St = AHeroState::Get(this)) St->Again(); return; } x += Wd(TEXT("playagain"), 84) + 6; const TCHAR* N = TEXT("backtolobby"); if (Word(92, N, x, Y + 33.3f, 50) && bL) { bClick = false; if (bNet) bBackLobby = true; else Cut(EGodScreen::Solo); return; } x += Wd(N, 50); }
	if (Word(93, TEXT("leave"), x, Y + 33.3f, 50) && bL) { bClick = false; Cut(EGodScreen::Home); return; } Al = 1.f;
}
// ------------------------------------------------------------------ the options of a match
bool AHeroHUD::Custom() const { return GetNetMode() != NM_Standalone || Root == EGodScreen::Lobby; }
bool AHeroHUD::MayEdit() const { return GetNetMode() != NM_Client; }
const FHeroRules& AHeroHUD::Ed() const { if (!MayEdit()) return AHeroState::Of(this); return Custom() ? CustomR : SoloR; }
void AHeroHUD::Spread() { if (!MayEdit()) return; if (Root == EGodScreen::Home || Root == EGodScreen::Online) return; if (AHeroState* St = AHeroState::Get(this)) { St->Rules = Ed(); St->ForceNetUpdate(); } }
void AHeroHUD::Change(int32 r, int32 d) { if (!MayEdit()) return; FHeroRules& R = Custom() ? CustomR : SoloR; R.Step(r, d); if (Root == EGodScreen::None && !bNet && (r == RMates || r == RFoes || r == RAct || r == RYou || r == RBack || r == RTo)) bRedeal = true; Spread(); SaveSettings(); }
const TCHAR* AHeroHUD::RuleName(int32 r) const { if (Custom()) switch (r) { case RMates: return TEXT("Bots on the near side"); case RFoes: return TEXT("Bots on the far side"); case RMateSkill: return TEXT("Near side's bots are"); case RFoeSkill: return TEXT("Far side's bots are"); case RHpA: return TEXT("Near side's health"); case RHpB: return TEXT("Far side's health"); } return FHeroRules::Info(r).Name; }
// one option: its name, and what it is set to between two arrows. Gold once it isn't the usual
bool AHeroHUD::Opt(int32 r, float X, float Vx, float L, float Y, float Size, const TCHAR* Nm)
{
	const FHeroRules& R = Ed(); const FRuleInfo& I = FHeroRules::Info(r); const bool bE = MayEdit(), a = bE && Hot(Vx - 14, Y - 8, L*.5f + 10, Size + 18) && In > .6f && !bCut, b = bE && Hot(Vx + L*.5f + 4, Y - 8, L*.5f + 10, Size + 18) && In > .6f && !bCut; if (a || b) HotNow = (b ? 340 : 300) + r; const float ha = Heat.FindOrAdd(300 + r), hb = Heat.FindOrAdd(340 + r); const int32 v = R[r]; const bool bLoop = I.N == 2, bLo = bLoop || v > 0, bHi = bLoop || v < I.N - 1;
	Text(Nm ? Nm : RuleName(r), X, Y - 1, Size, FMath::Lerp(White, Charge, FMath::Max(ha, hb)), 0.f, 3); if (bE) { Text(TEXT("<"), Vx + 8 - 4*ha, Y - 1 - Size*.24f, Size*1.4f, bLo ? FMath::Lerp(Fa(White, .8f), Charge, ha) : Fa(White, .14f), .5f, 3); Text(TEXT(">"), Vx + L - 8 + 4*hb, Y - 1 - Size*.24f, Size*1.4f, bHi ? FMath::Lerp(Fa(White, .8f), Charge, hb) : Fa(White, .14f), .5f, 3); } Text(I.Say[v], Vx + L*.5f, Y - 1, Size, R.Plain(r) || (Custom() && r == RFoes && !v) ? White : Charge, .5f, 3);
	if (bClick && (a || b)) { bClick = false; if (a ? bLo : bHi) { Say(TEXT("S_UI_Press"), .5f, b ? 1.05f : .95f); Change(r, b ? 1 : -1); return true; } Say(TEXT("S_UI_No"), .3f); } return false;
}
TArray<int32> AHeroHUD::Changed(const FHeroRules& R) const { TArray<int32> L; for (int32 r = RBack; r < RuleN; r++) if (!R.Plain(r) && !(r == RGame && R[RMap] == 1) && !(r == RHeatSecs && !R[RHeat]) && !(r == RShieldBack && !R[RShield]) && !((r == RUltCost || r == RUltStart) && !R[RUlt])) L.Add(r); return L; }
void AHeroHUD::Vein(float Yw) { if (VeinY < 0) VeinY = Yw; if (FMath::Abs(Yw - VeinY) > 2.f && VeinIn > .05f) VeinIn = Go(VeinIn, 0.f, 26.f, Dt); else { VeinY = Yw; VeinIn = Go(VeinIn, 1.f, 9.f, Dt); } if (VeinIn > .02f) Pic(TEXT("f_vein"), 0, VeinY + 58, 560, 50, White, 0.f, VeinIn); }
void AHeroHUD::SetupMenu()
{
	const float a = Ease(In); Al = 1.f; Pic(TEXT("f_side"), 0, 0, W, 1080, FLinearColor(1, 1, 1, a)); Al = a; static const TCHAR* Tabs[4] = { TEXT("match"), TEXT("damage"), TEXT("spells"), TEXT("movement") }; const float X = 150, Y0 = 268, D = 104; Vein(Y0 + SetTab*D);
	for (int i = 0; i < 4; i++) { Sh.X = -(1.f - Ease((In - i*.05f)*1.3f))*60.f; if (Word(i + 1, Tabs[i], X, Y0 + i*D, 66, SetTab == i)) { bClick = false; SetTab = i; } } Sh = FVector2D::ZeroVector; float x = X; if (Word(5, TEXT("back"), x, 930, 44)) { bClick = false; Open(Up()); return; } x += Art(TEXT("w_back"))->GetSizeX()*.5f*44/64.f + 20; if (MayEdit() && Word(6, TEXT("reset"), x, 930, 44)) { bClick = false; FHeroRules& R = Custom() ? CustomR : SoloR; const FHeroRules Old = R; R = FHeroRules(); if (Custom()) R.Set(RFoes, 0); else { R.Set(RTo, 3); for (int32 r : { RMates, RFoes, RMateSkill, RFoeSkill }) R.Set(r, Old[r]); } if (Root == EGodScreen::None && !bNet) bRedeal = true; Spread(); SaveSettings(); }
	Al = Ease((In - .2f)*1.4f); const FHeroRules& R = Ed(); TArray<int32> L; const bool bC = Custom(), bStill_ = R.Still();
	if (SetTab == 0) { L = { RMates, RFoes, RMateSkill, RFoeSkill, RAct }; L.Add(bC ? RFill : RYou); L.Append({ RBack, RTo, RTime, RSwap }); if (R[RMap] == 0 && R.Rounds()) L.Insert(RGame, 0); if (!R[RFill] || !bC) { if (!R[RMates]) L.Remove(RMateSkill); if (!R[RFoes]) L.Remove(RFoeSkill); } if (bStill_) { L.Remove(RMateSkill); L.Remove(RFoeSkill); } }
	else if (SetTab == 1) { L = { RHpA, RHpB, RDmg, RHeal, RPush, RHeat, RHeatSecs, RShield, RShieldBack }; if (!R[RHeat]) L.Remove(RHeatSecs); if (!R[RShield]) L.Remove(RShieldBack); }
	else if (SetTab == 2) { L = { RWait, RPick, RKind0, RKind1, RKind2, RKind3, RKind4, RUlt, RUltCost, RUltStart }; if (!R[RUlt]) { L.Remove(RUltCost); L.Remove(RUltStart); } }
	else { L = { RDash, RDashBack, RFloat }; if (!R[RDash] || R[RDash] == 3) L.Remove(RDashBack); }
	float y = 230; for (const int32 r : L) { Opt(r, Sx, Sx + 520, 420, y, 32.f); y += 64; } y += 10; Text(!MayEdit() ? TEXT("Only the host can change these") : bRedeal ? TEXT("The match starts again with these when you go back in") : TEXT("Gold means it is not the usual"), Sx, y, 26, bRedeal ? Charge : Fa(White, .55f), 0.f, 1); Al = 1.f;
}
// ------------------------------------------------------------------ solo: the hero on his stage, and who he is up against
void AHeroHUD::SoloMenu()
{
	AHeroCharacter* H = Cast<AHeroCharacter>(GetOwningPawn()); if (!H || !Lobby) return; const float a = FMath::SmoothStep(.45f, 1.f, Lobby->Turned()); const bool bL = a > .7f && !bCut && ReadyT <= 0; Al = 1.f; Pic(TEXT("f_foot"), 0, 620, W, 460); Al = a; Pic(TEXT("m_fade"), 0, 0, 1280, 1080); const float X = 92; float Y = 64; Sh.X = -(1.f - a)*50.f;
	// where: two pictures
	Text(TEXT("Map"), X, Y, 30, Fa(White, .8f), 0.f, 3); Y += 44; for (int i = 0; i < 2; i++)
	{
		const float Wd = 296, Hd = 166, x = X + i*(Wd + 20); const bool bC = (i ? 1 : 0) == SoloR[RMap], b = Hot(x, Y, Wd, Hd) && bL; if (b) HotNow = 400 + i; const float h = Heat.FindOrAdd(400 + i); Pic(i ? TEXT("m_colosseum") : TEXT("m_under"), x, Y, Wd, Hd, bC ? FMath::Lerp(FLinearColor(.88f, .88f, .88f), White, h) : FMath::Lerp(FLinearColor(.34f, .34f, .36f), FLinearColor(.62f, .62f, .64f), h)); Frame(x, Y, Wd, Hd, bC ? Charge : FLinearColor(1, 1, 1, .20f + .3f*h), bC ? 4.f : 2.4f); Box(x + 3, Y + Hd - 49, Wd - 6, 46, FLinearColor(0, 0, 0, .62f)); Text(i ? TEXT("Colosseum") : TEXT("Under the Floor"), x + 16, Y + Hd - 45, 31, bC ? White : Fa(White, .65f), 0.f, 3); if (b && bClick) { bClick = false; Say(TEXT("S_UI_Press"), .5f); if (!bC) Change(RMap, i ? 1 : -1); }
	}
	Y += 166 + 38;
	// how many: two big numbers
	const FHeroRules& R = SoloR; const bool bW = R[RYou] == 1; for (int s = 0; s < 2; s++)
	{
		const int32 r = s ? RFoes : RMates, n = R[r] + (s || bW ? 0 : 1), Hi = FHeroRules::Info(r).N - 1; const float x = X + s*316, Cx = x + 148; Text(s ? TEXT("Against you") : TEXT("Your side"), Cx, Y, 30, s ? TheirsL : OursL, .5f, 3); const bool p = Hot(x + 14, Y + 40, 126, 140) && bL, q = Hot(x + 156, Y + 40, 126, 140) && bL; if (p || q) HotNow = (q ? 340 : 300) + r; const float hp = Heat.FindOrAdd(300 + r), hq = Heat.FindOrAdd(340 + r); Text(FString::FromInt(n), Cx, Y + 30, 128, White, .5f, 3); Text(TEXT("<"), Cx - 92 - 5*hp, Y + 70, 62, R[r] > 0 ? FMath::Lerp(Fa(White, .6f), Charge, hp) : Fa(White, .15f), .5f, 3); Text(TEXT(">"), Cx + 92 + 5*hq, Y + 70, 62, R[r] < Hi ? FMath::Lerp(Fa(White, .6f), Charge, hq) : Fa(White, .15f), .5f, 3);
		if (bClick && (p || q)) { bClick = false; if (p ? R[r] > 0 : R[r] < Hi) { Say(TEXT("S_UI_Press"), .55f, .9f + .05f*n); Change(r, q ? 1 : -1); } else Say(TEXT("S_UI_No"), .3f); }
	}
	Text(TEXT("v"), X + 306, Y + 82, 48, Fa(White, .6f), .5f, 3); Y += 196; for (const int32 r : { RFoeSkill, RMateSkill, RAct, RBack, RTo }) { if (((r == RFoeSkill && !R[RFoes]) || (r == RMateSkill && !R[RMates])) || (R.Still() && (r == RFoeSkill || r == RMateSkill))) continue; Opt(r, X, X + 330, 282, Y, 28.f); Y += 53; }
	{ const int32 n = Changed(R).Num() - (R[RBack] ? 1 : 0) - (R[RTo] ? 1 : 0); if (n > 0) Text(n == 1 ? TEXT("1 more option is changed") : FString::Printf(TEXT("%d more options are changed"), n), X, 902, 26, Fa(White, .65f), 0.f, 1); SorryT = FMath::Max(0.f, SorryT - Dt); }
	Sh.X = 0.f; Lobby->Seats = R[RMates];
	// his side, waiting with their gear
	for (int i = 0; i < R[RMates]; i++) { const float d = Lobby->Down(i); if (d < .02f) continue; const FVector P = Canvas->Project(Lobby->Friend(i, 150.f)); Al = a*d; Text(AHeroFoe::Name(0, i), P.X/K, P.Y/K - 16, 30, White, .5f, 3); Text(R.Still() ? TEXT("Hurt, heal them") : FHeroRules::Info(RMateSkill).Say[R[RMateSkill]], P.X/K, P.Y/K + 18, 23, Fa(White, .7f), .5f, 1); Al = a; }
	// the bottom line, where the title had it
	{ const float Yb = 940; float x = X; struct FW { const TCHAR* N; int32 Id; }; static const FW L[] = { { TEXT("start"), 49 }, { TEXT("options"), 43 }, { TEXT("spells"), 41 }, { TEXT("settings"), 42 }, { TEXT("back"), 44 } }; for (int i = 0; i < 5; i++) { const float S = i ? 50.f : 84.f; const bool c = Word(L[i].Id, L[i].N, x, i ? Yb + 33.3f : Yb, S, !i) && bL; x += Art(*FString::Printf(TEXT("w_%s"), L[i].N))->GetSizeX()*.5f*S/64.f + (i ? 18.f : 30.f); if (!c) continue; bClick = false; if (i == 0) Start(); else if (i == 1) { SetTab = 0; Open(EGodScreen::Setup); } else if (i == 2) Open(EGodScreen::Casts); else if (i == 3) Open(EGodScreen::Settings); else Cut(EGodScreen::Home); if (i) return; } }
	if (ReadyT > 0 && (ReadyT += Dt) > .75f) Cut(EGodScreen::None);
	if (bClick && HotNow < 0) { bSpin = true; SpinX = M.X; } if (!bHeld) bSpin = false; if (bSpin) { const float d = M.X - SpinX; SpinX = M.X; H->PoseYaw -= d*.42f; SpinV = Go(SpinV, -d*.42f/FMath::Max(Dt, .001f), 20.f, Dt); } else { H->PoseYaw += SpinV*Dt; SpinV = Go(SpinV, 0.f, 4.f, Dt); } Al = 1.f;
}
// ------------------------------------------------------------------ online: three ways to play, one of them open
void AHeroHUD::OnlineMenu()
{
	if (!Lobby) return; const float a = FMath::SmoothStep(.45f, 1.f, Lobby->Turned()); const bool bL = a > .7f && !bCut; Lobby->Seats = 0; Al = 1.f; Pic(TEXT("f_foot"), 0, 620, W, 460); Al = a; Pic(TEXT("m_fade"), 0, 0, 1280, 1080); const float X = 92; Sh.X = -(1.f - a)*50.f; struct FW { const TCHAR* N; const TCHAR* S; }; static const FW L[3] = { { TEXT("quickmatch"), TEXT("Five against five with whoever is on") }, { TEXT("ranked"), TEXT("The same, but it counts") }, { TEXT("customgame"), TEXT("Up to ten friends and bots, by your own rules") } };
	for (int i = 0; i < 3; i++) { const float y = 250 + i*182; Al = a*(i < 2 ? .50f : 1.f); const bool c = Word(410 + i, L[i].N, X, y, 86, i == 2) && bL; Al = a; Text(L[i].S, X, y + 108, 28, Fa(White, i < 2 ? .5f : .9f), 0.f, 1); if (c) { bClick = false; if (i == 2) { Cut(EGodScreen::Lobby); return; } SorryT = 2.8f; SorryS.Reset(); Say(TEXT("S_UI_No"), .5f); } }
	if (SorryT > 0) { SorryT -= Dt; Al = a*FMath::Clamp(SorryT*3.f, 0.f, 1.f); Text(TEXT("Sorry, online play is inactive right now"), X, 806, 38, Charge, 0.f, 3); Al = a; } Sh.X = 0.f; float x = X; const float Yb = 940; static const TCHAR* B[3] = { TEXT("back"), TEXT("spells"), TEXT("settings") }; for (int i = 0; i < 3; i++) { const bool c = Word(i ? 40 + i : 44, B[i], x, Yb + 33.3f, 50) && bL; x += Art(*FString::Printf(TEXT("w_%s"), B[i]))->GetSizeX()*.5f*50/64.f + 18.f; if (c) { bClick = false; if (!i) Cut(EGodScreen::Home); else Open(i == 1 ? EGodScreen::Casts : EGodScreen::Settings); return; } } Al = 1.f;
}

// ------------------------------------------------------------------ settings
void AHeroHUD::LoadSettings()
{
	const FString& F = GGameUserSettingsIni; auto G = [&](const TCHAR* N, float& V) { GConfig->GetFloat(Ini, N, V, F); }; G(TEXT("Mouse"), Mouse); G(TEXT("View"), View); G(TEXT("Circle"), Circle); G(TEXT("Volume"), Volume); { float Old = -1.f; G(TEXT("Crowd"), Old); if (Old >= 0.f) Stands = FMath::Pow(FMath::Clamp(Old, 0.f, 1.f), 1.f/StandsPow); G(TEXT("Stands"), Stands); } GConfig->GetBool(Ini, TEXT("Invert"), bInvert, F); GConfig->GetBool(Ini, TEXT("InkLines"), bInkLines, F); GConfig->GetBool(Ini, TEXT("BlueWarn"), bBlueWarn, F); GConfig->GetInt(Ini, TEXT("Quality"), Quality, F); GConfig->GetInt(Ini, TEXT("Window"), Window, F); GConfig->GetInt(Ini, TEXT("Cap"), Cap, F); SoloR.Set(RTo, 3); CustomR.Set(RFoes, 0); { FString s; if (GConfig->GetString(Ini, TEXT("SoloMatch"), s, F)) SoloR.Read(s); if (GConfig->GetString(Ini, TEXT("CustomMatch"), s, F)) CustomR.Read(s); int32 Lg = 0; GConfig->GetInt(Ini, TEXT("LongRounds"), Lg, F); if (!Lg) { for (FHeroRules* q : { &SoloR, &CustomR }) if ((*q)[RTime] < 4) q->Set(RTime, 4); } } for (int i = 0; i < 4; i++) { GConfig->GetInt(Ini, *FString::Printf(TEXT("Cast%d"), i + 1), Load[i], F); if (Load[i] >= CastN || Load[i] == CSwap || Load[i] == COracle || Load[i] == CArrow) Load[i] = -1; }
	for (int i = 0; i < 4; i++) for (int j = 0; j < 4 && Load[i] < 0; j++) { static const int32 First[4] = { CFlame, CIce, CHeaven, CSanc }; bool bHad = false; for (int32 l : Load) bHad |= l == First[j]; if (!bHad) Load[i] = First[j]; }
	Mouse = FMath::Clamp(Mouse, .2f, 3.f); View = FMath::Clamp(View, 70.f, 100.f); Circle = FMath::Clamp(Circle, .6f, 2.f); Volume = FMath::Clamp(Volume, 0.f, 1.f); Stands = FMath::Clamp(Stands, 0.f, 1.f); Quality = FMath::Clamp(Quality, 0, 3); Window = FMath::Clamp(Window, 0, 2); Cap = FMath::Clamp(Cap, 0, 3); if (UGameUserSettings* S = GEngine ? GEngine->GetGameUserSettings() : nullptr) if (const APlayerController* PC = GetOwningPlayerController(); PC && GEngine->GameViewport) { const EWindowMode::Type Md = GEngine->GameViewport->GetWindow().IsValid() ? GEngine->GameViewport->GetWindow()->GetWindowMode() : S->GetFullscreenMode(); Window = Md == EWindowMode::Fullscreen ? 0 : Md == EWindowMode::WindowedFullscreen ? 1 : 2; }
}
void AHeroHUD::SaveSettings()
{
	if (bDemoMouse && !FParse::Param(FCommandLine::Get(), TEXT("UISave"))) return; const FString& F = GGameUserSettingsIni; GConfig->SetFloat(Ini, TEXT("Mouse"), Mouse, F); GConfig->SetInt(Ini, TEXT("LongRounds"), 1, F); GConfig->SetString(Ini, TEXT("SoloMatch"), *SoloR.Write(), F); GConfig->SetString(Ini, TEXT("CustomMatch"), *CustomR.Write(), F); GConfig->SetFloat(Ini, TEXT("View"), View, F); GConfig->SetFloat(Ini, TEXT("Circle"), Circle, F); GConfig->SetFloat(Ini, TEXT("Volume"), Volume, F); GConfig->SetFloat(Ini, TEXT("Stands"), Stands, F); GConfig->SetBool(Ini, TEXT("Invert"), bInvert, F); GConfig->SetBool(Ini, TEXT("InkLines"), bInkLines, F); GConfig->SetBool(Ini, TEXT("BlueWarn"), bBlueWarn, F); GConfig->SetInt(Ini, TEXT("Quality"), Quality, F); GConfig->SetInt(Ini, TEXT("Window"), Window, F); GConfig->SetInt(Ini, TEXT("Cap"), Cap, F); for (int i = 0; i < 4; i++) GConfig->SetInt(Ini, *FString::Printf(TEXT("Cast%d"), i + 1), bRandom ? Own[i] : Load[i], F); GConfig->Flush(false, F);
}
void AHeroHUD::Apply()
{
	if (AHeroCharacter* H = Cast<AHeroCharacter>(GetOwningPawn())) { H->LookSpeed = Mouse; H->bInvertLook = bInvert; H->BaseView = View; H->GetMesh()->SetCustomDepthStencilValue(bInkLines ? 2 : 1); } if (GEngine) if (FAudioDevice* A = GetWorld()->GetAudioDeviceRaw()) A->SetTransientPrimaryVolume(Volume);
	// everyone in the stands: the murmur, the cheers and the roar at the end of an ultimate
	if (!CrowdSnd.Num()) for (const TCHAR* N : { TEXT("Colosseum/Sound/S_Crowd_Wide"), TEXT("Colosseum/Sound/S_Crowd_1"), TEXT("Colosseum/Sound/S_Crowd_2"), TEXT("Colosseum/Sound/S_Crowd_3"), TEXT("Colosseum/Sound/S_Crowd_4"), TEXT("Colosseum/Sound/S_Roar_1"), TEXT("Colosseum/Sound/S_Roar_2"), TEXT("Colosseum/Sound/S_Roar_3"), TEXT("Colosseum/Sound/S_Roar_4"), TEXT("Colosseum/Sound/S_Roar_5") }) if (USoundWave* S = LoadObject<USoundWave>(nullptr, *(FString(TEXT("/Game/")) + N))) CrowdSnd.Add(S);
	for (USoundWave* S : CrowdSnd) if (S) S->Volume = FMath::Pow(Stands, StandsPow);
}
void AHeroHUD::ApplyVideo()
{
	UGameUserSettings* S = GEngine ? GEngine->GetGameUserSettings() : nullptr; if (!S || (bDemoMouse && !FParse::Param(FCommandLine::Get(), TEXT("UISave")))) return; static const float Cs[4] = { 0.f, 60.f, 120.f, 144.f }; S->SetOverallScalabilityLevel(Quality); S->SetFrameRateLimit(Cs[Cap]); S->SetFullscreenMode(Window == 0 ? EWindowMode::Fullscreen : Window == 1 ? EWindowMode::WindowedFullscreen : EWindowMode::Windowed); if (Window < 2) S->SetScreenResolution(S->GetDesktopResolution()); else S->SetScreenResolution(FIntPoint(1600, 900)); S->ApplySettings(false);
}
FString AHeroHUD::Report() const { UGameUserSettings* S = GEngine->GetGameUserSettings(); return FString::Printf(TEXT("pick %d cools %.0f %.0f %.0f %.0f blur %.3f hot %d in %.2f cut %d veil %.2f T %.2f draws %d held %d screen %d mouse %.2f flip %d circle %.2f seen %d [%s] note [%s] address [%s] casts %d %d %d %d cool %.0f sample %d leave %d quality %d/%d cap %d/%.0f"), Pick + 1, Cd[0], Cd[1], Cd[2], Cd[3], Blurred, HotId, In, bCut, Veil, T, Draws, bHeld, int32(Now), Mouse, bInvert, Circle, Beacon ? Beacon->Seen.Num() : 0, Beacon && Beacon->Seen.Num() ? *Beacon->Seen[0].Code : TEXT(""), *Note, *Typed, Load[0], Load[1], Load[2], Load[3], Cd[1], SampleN, LeaveT > 0, Quality, S ? S->GetOverallScalabilityLevel() : -9, Cap, GEngine->GetMaxFPS()); }

// a click is noted every tick, so one that lands on a frame the picture skipped (loading) still counts
void AHeroHUD::Tick(float D)
{ CSV_SCOPED_TIMING_STAT(Hero, HudTick);
	Super::Tick(D); if (bGo) { bGo = false; if (AHeroMode* G = GetWorld()->GetAuthGameMode<AHeroMode>()) G->Go(); } if (bBackLobby) { bBackLobby = false; if (AHeroMode* G = GetWorld()->GetAuthGameMode<AHeroMode>()) G->Regroup(); }
	// title and lobby are one shot: no black between them
	if (bCut && Root != EGodScreen::None && CutTo != EGodScreen::None && GetNetMode() == NM_Standalone && Warm <= 0) { bCut = false; Enter(CutTo); } NetTick(); if (bReady) { bReady = false; Ready(); /* never while a frame is being drawn */ } if (const APlayerController* PC = GetOwningPlayerController()) if (PC->WasInputKeyJustPressed(EKeys::LeftMouseButton)) ClickAt = GFrameCounter; }
