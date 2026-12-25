// Ways of running. Each is a real recorded run with its own pace, turning and freedom of the upper body.
#pragma once
#include "CoreMinimal.h"
struct FRunStyle
{
	const TCHAR* Name; const TCHAR* Clip; float Cycles, Phase, Stride;        // the recording: strides in it, where the left foot peaks, centimetres per stride
	float Speed, Accel, Brake, TurnW;                                          // cm/s, cm/s2, cm/s2, how eagerly he turns
	float Hip, Free, Arm, Lean, Low;                                           // how much of the recorded hip travel, chest swing and arm swing stays; extra lean (degrees); how far he sinks (cm)
};
static const FRunStyle GRuns[] = {
	{ TEXT("Easy jog"),   TEXT("/Game/Characters/Mannequins/Anims/Unarmed/Jog/MF_Unarmed_Jog_Fwd.MF_Unarmed_Jog_Fwd"), 3.f, -0.487f, 353.1f,       580.f, 3000.f, 2600.f, 13.f, .85f, .85f, .80f, 0.f, 0.f },
	{ TEXT("Spear run"),  TEXT("/Game/Characters/Mannequins/Anims/Rifle/Jog/MF_Rifle_Jog_Fwd.MF_Rifle_Jog_Fwd"),       3.0f, 0.087f, 318.3f, 620.f, 3600.f, 2900.f, 15.f, .75f, .70f, .25f, 5.f, 2.f },
	{ TEXT("Runner"),     TEXT("/Game/Characters/Hero/Runs/RUN_runner.RUN_runner"),                                    1.f, .057f, 284.f, 520.f, 2600.f, 2300.f, 12.f, .90f, .90f, .85f, 0.f, 0.f },
	{ TEXT("Heavy jog"),  TEXT("/Game/Characters/Hero/Runs/RUN_heavy.RUN_heavy"),                                      1.f, .462f, 234.f, 400.f, 2000.f, 2000.f, 10.f, .95f, .90f, .80f, 0.f, 0.f },
};
constexpr int32 GRunN = UE_ARRAY_COUNT(GRuns);
