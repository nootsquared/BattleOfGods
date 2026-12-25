"""writes HeroChains.h from what the rig measured"""
import json
j=json.load(open("C:/BattleOfGods/Art/hero/chains.json")); c,s=j["cape_end"],j["skirt_end"]; R=j.get("rows",[6,2]); f=lambda L:", ".join(f"FVector({x:.2f}, {-y:.2f}, {z:.2f})" for x,y,z in L)
open("C:/BattleOfGods/Source/BattleOfGods/HeroChains.h","w").write(f"""// Written by Art/scripts/chains.py: where the cape and skirt end
#pragma once
#include "CoreMinimal.h"
namespace HeroChains
{{
	constexpr int32 CapeCols = {len(c)}, CapeRows = {R[0]}, SkirtCols = {len(s)}, SkirtRows = {R[1]};
	inline TArray<FVector> CapeEnd() {{ return {{ {f(c)} }}; }}
	inline TArray<FVector> SkirtEnd() {{ return {{ {f(s)} }}; }}
}}
"""); print("chains",len(c),len(s))
