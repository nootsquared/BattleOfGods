using UnrealBuildTool;
public class BattleOfGods : ModuleRules
{
	public BattleOfGods(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs; bUseUnity = false;
		PublicDependencyModuleNames.AddRange(new string[] { "Core", "CoreUObject", "Engine", "InputCore", "ProceduralMeshComponent" });
		PrivateDependencyModuleNames.AddRange(new string[] { "RenderCore", "RHI", "Slate", "SlateCore", "Sockets", "Networking", "ApplicationCore", "AssetRegistry", "EOSShared", "EOSSDK", "SocketSubsystemEOS" });
	}
}
