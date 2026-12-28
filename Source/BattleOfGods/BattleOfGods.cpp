#include "Modules/ModuleManager.h"
#include "HeroOnline.h"
class FBattleOfGodsModule : public FDefaultGameModuleImpl { public: virtual void ShutdownModule() override { FHeroOnline::Get().End(); } };
IMPLEMENT_PRIMARY_GAME_MODULE(FBattleOfGodsModule, BattleOfGods, "BattleOfGods");
