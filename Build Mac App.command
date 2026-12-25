#!/bin/bash
# Double-click this on a Mac. It makes "Battle of Gods.app" and a zip to send to friends.
# Needs: Unreal Engine 5.8 (Epic Games Launcher) and Xcode (App Store, opened once).
cd "$(dirname "$0")" || exit 1
HERE="$(pwd)"; ENGINE="${UE:-/Users/Shared/Epic Games/UE_5.8}"
stop(){ echo; echo "STOPPED: $1"; read -r -p "Press Enter to close."; exit 1; }
[ -d "$ENGINE" ] || stop "Unreal Engine 5.8 is not in $ENGINE. Install it from the Epic Games Launcher."
xcodebuild -version >/dev/null 2>&1 || stop "Xcode is missing or was never opened. Install it from the App Store, open it once, then try again."
echo "Building. The first time takes a while because every shader is made for the Mac."
"$ENGINE/Engine/Build/BatchFiles/RunUAT.sh" BuildCookRun -project="$HERE/BattleOfGods.uproject" -noP4 -platform=Mac -clientconfig=Shipping -build -cook -stage -pak -iostore -compressed -package -archive -archivedirectory="$HERE/Dist/Mac" -utf8output -unattended 2>&1 | tee "$HERE/mac_build.log" | grep -E "error|Error:|BUILD|Compile|Cooked"
[ "${PIPESTATUS[0]}" = 0 ] || stop "The build failed. The reason is in mac_build.log next to this file."
APP="$(find "$HERE/Dist/Mac" -maxdepth 3 -name '*.app' | head -1)"; [ -n "$APP" ] || stop "It built, but no app was found in Dist/Mac."
ditto -c -k --keepParent "$APP" "$HERE/Dist/BattleOfGods-Mac.zip" || stop "The app is made, but zipping it failed."
echo; echo "Done: Dist/BattleOfGods-Mac.zip"; open "$HERE/Dist"; read -r -p "Press Enter to close."
