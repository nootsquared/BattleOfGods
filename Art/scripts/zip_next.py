"""the download for Windows: the packaged game without build leftovers, plus a short note"""
import zipfile, os
S=r"C:\BattleOfGods\Dist\Next\Windows"; O=r"C:\BattleOfGods\Dist\BattleOfGods-Windows.zip"; n=0
NOTE="""BATTLE OF GODS (test build)

1. Unzip the whole folder.
2. Open BattleOfGods.exe.
   Windows may say it does not know this app, because the game is not signed yet. Choose More info, then Run anyway.
   The first time you host, Windows asks about the network. Allow private networks.

PLAY TOGETHER
Press Online, then Custom game, then Host. You get a five-letter code. Friends go to Online, Custom game, Join with code, and type it. Or they open Nearby lobbies and click yours.
On your own: press Solo, pick the map and how many bots, and Start.

THE MAP
Two golden totems, A and B. Stand at one to take it. Knock out the other side, or hold more totems when the clock runs out. Level means overtime: the golden wall closes in and the first side to hold both wins. Hold M for the map.
Everyone needs the same version of the game.

CONTROLS
WASD move, mouse aims, left click strikes, right click shield, Shift dash, Space jump
Scroll picks a spell and E casts it, or press 1 to 4. Q is the ultimate.
"""
with zipfile.ZipFile(O,"w",zipfile.ZIP_DEFLATED,compresslevel=3) as z:
    z.writestr("Battle of Gods/READ ME.txt",NOTE.replace("\n","\r\n")); z.write(r"C:\BattleOfGods\CREDITS.md","Battle of Gods/CREDITS.txt")
    for r,_,f in os.walk(S):
        for x in f:
            if x.endswith(".pdb") or x.startswith("Manifest_"): continue
            p=os.path.join(r,x); c=zipfile.ZIP_STORED if x.endswith((".ucas",".pak")) else zipfile.ZIP_DEFLATED; z.write(p,"Battle of Gods/"+os.path.relpath(p,S).replace("\\","/"),c); n+=1
print("files",n,"MB",round(os.path.getsize(O)/1e6))
