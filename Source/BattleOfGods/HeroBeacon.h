// Finds arenas that are open on the same network: a host calls out once a second, anyone looking listens.
#pragma once
#include "CoreMinimal.h"

class FSocket;
struct FArenaSeen { FString At, Code; bool bFight = false, bFar = false, bQuick = false; int32 In = 0, Max = 10; double Last = 0.; };
class FHeroBeacon
{
public:
	~FHeroBeacon() { Quiet(); }
	void Call(int32 GamePort, int32 In, int32 Max, const FString& Code, bool bFight, bool bQuick); void Listen(); void Quiet(); TArray<FArenaSeen> Seen; static FString MyAddress();
private:
	FSocket* Mouth = nullptr; FSocket* Ear = nullptr; double Next = 0., Retry = 0.;
};
