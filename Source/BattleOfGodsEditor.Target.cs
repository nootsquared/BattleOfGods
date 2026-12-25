using UnrealBuildTool;
public class BattleOfGodsEditorTarget : TargetRules
{
	public BattleOfGodsEditorTarget(TargetInfo Target) : base(Target)
	{
		Type = TargetType.Editor; DefaultBuildSettings = BuildSettingsVersion.Latest; IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
		ExtraModuleNames.Add("BattleOfGods");
	}
}
