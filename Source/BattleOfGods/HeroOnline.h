// Lobby codes that work across the internet, on Epic's free online service. Nobody signs in: each machine gets a guest identity by itself, and the two games are joined through Epic, so no address is ever shown or typed.
#pragma once
#include "CoreMinimal.h"

class FHeroOnline
{
public:
	static FHeroOnline& Get();
	static FString NewCode(); static FString Clean(const FString& In, int32 Max = 5); static constexpr int32 Len = 5;
	/** the five ids from Epic's website are in the config, so internet play can work at all */
	bool Has() const; bool Ready() const { return bReady; } void Wake(); void Sleep();
	void Open(const FString& Code, int32 Max); void Close(); void Find(const FString& Code, TFunction<void(const FString& Address)> Then); FString Trouble;
private:
	struct FGuts; TSharedPtr<FGuts> G; bool bReady = false, bAsked = false; double AskAgain = 0.; void Login(); friend struct FHeroOnlineCalls;
};
