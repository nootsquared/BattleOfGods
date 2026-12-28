// Lobby codes that work across the internet, on Epic's free online service. Nobody signs in: each machine gets a guest identity by itself, and the two games are joined through Epic, so no address is ever shown or typed.
#pragma once
#include "CoreMinimal.h"

class FHeroOnline
{
public:
	static FHeroOnline& Get();
	static FString NewCode(); static FString Clean(const FString& In, int32 Max = 5); static constexpr int32 Len = 5;
	/** the five ids from Epic's website are in the config, so internet play can work at all */
	bool Has() const; bool Ready() const { return bReady; } void Wake(); void Sleep(); /** the program is closing and every match is gone: lets go of the line itself */ void End();
	void Open(const FString& Code, int32 Max); void Close(); void Find(const FString& Code, TFunction<void(const FString& Address)> Then); /** any quick match with a place left: its address and its code, both empty when there is none */ void FindQuick(const TArray<FString>& Not, TFunction<void(const FString& Address, const FString& Code)> Then); /** the host of a quick match says whether there is a place left in it */ void Mark(bool bPlace); FString Trouble;
private:
	struct FGuts; TSharedPtr<FGuts> G, Last; bool bReady = false, bAsked = false; double AskAgain = 0.; void Login(); void NewId(); void Search(const char* Key, const FString& What, int32 Most, TFunction<void(const FString&, const FString&)> Then); friend struct FHeroOnlineCalls;
};
