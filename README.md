# Battle of Gods

2v2 magic combat in a giant golden Colosseum. Last side standing takes the round, first to 5 points wins. Made in Unreal Engine 5.8 with C++.

## Just play it

1. Download [BattleOfGods-Windows.zip](https://github.com/nootsquared/BattleOfGods/releases/latest/download/BattleOfGods-Windows.zip) and unzip the whole folder.
2. Run `BattleOfGods.exe`. Windows may warn you because the game isn't signed. Click More info, then Run anyway.

## Ways to play

- **Solo**: you and a bot against two bots, or 1v1, or just watch four bots fight.
- **Quick match**: 2v2 with whoever is on. Bots take the empty places.
- **Custom game**: host, send your friends the five letter code, and set your own rules.

Quick match and codes work between people on the same network. To play over the internet, see below.

## Maps

- **Colosseum**: the open arena.
- **Under the Floor**: the ruins below it. Every round is fought in a different closed off part, eight in all. If a round drags on, the golden wall closes in.

## Controls

| Key | |
|---|---|
| WASD, Space, Ctrl | move, jump, crouch |
| Shift | dash, you have two |
| Left click | spear |
| Right click | shield, one spell or five hits break it |
| 1 to 4, or scroll and E | spells |
| Q | Divine Arrow, charged by doing damage |
| B | change spells between rounds |
| Tab, M | scoreboard, map |

## Open the project

1. Install **Unreal Engine 5.8** from the Epic launcher, and **Visual Studio** with "Desktop development with C++" (on a Mac: Xcode).
2. Clone this repo. `C:\BattleOfGods` is best, the scripts in `Art` have that path written in them.
3. Double click `BattleOfGods.uproject`. It asks to rebuild the first time, say yes.
4. Press play. First start is slow while shaders build.

Mac app: run `Build Mac App.command` on a Mac.

## Play over the internet

The game uses Epic Online Services for this, which is free. Make a product at [dev.epicgames.com/portal](https://dev.epicgames.com/portal), make a client for it with the Peer2Peer policy, and put the five ids under `[BattleOfGods.Online]` in `Config/DefaultEngine.ini`. Then package the game again. Don't commit the client secret.

## Where things are

- `Source` game code
- `Content` everything in the game
- `Art` source models, textures, sounds, and the scripts that make and import them
- `GAME_DESIGN.md` how the game works
- `CREDITS.md` outside sources and licences
