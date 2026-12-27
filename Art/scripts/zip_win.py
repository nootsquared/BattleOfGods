"""the download for Windows: the packaged game without build leftovers, plus a short note"""
import zipfile, os
S=r"C:\BattleOfGods\Dist\Shipping\Windows"; O=r"C:\BattleOfGods\Dist\BattleOfGods-Windows.zip"; n=0
NOTE="""BATTLE OF GODS

1. Unzip the whole folder.
2. Open BattleOfGods.exe.
   Windows may say it does not know this app, because the game is not signed. Choose More info, then Run anyway.
   The first time you host or play a quick match, Windows asks about the network. Allow private networks.

HOW IT WORKS
Two against two. Last side standing takes the round, first to 5 points wins.
Solo: you and bots.
Online, Quick match: whoever is on, bots take the empty places.
Online, Custom game: Host shows a five letter code. Friends choose Custom game, Join with code, and type it.
Everyone needs the same version of the game. In this version quick match and codes work between people on the same network.

CONTROLS
WASD move, mouse aims, left click strikes, right click shield, Shift dash, Space jump, Ctrl crouch
Scroll picks a spell and E casts it, or press 1 to 4. Q is the Divine Arrow, once you have done enough damage.
B changes your spells between rounds. Tab shows the score, M the map.
"""
with zipfile.ZipFile(O,"w",zipfile.ZIP_DEFLATED,compresslevel=3) as z:
    z.writestr("Battle of Gods/READ ME.txt",NOTE.replace("\n","\r\n")); z.write(r"C:\BattleOfGods\CREDITS.md","Battle of Gods/CREDITS.txt")
    for r,_,f in os.walk(S):
        for x in f:
            if x.endswith(".pdb") or x.startswith("Manifest_"): continue
            p=os.path.join(r,x); c=zipfile.ZIP_STORED if x.endswith((".ucas",".pak")) else zipfile.ZIP_DEFLATED; z.write(p,"Battle of Gods/"+os.path.relpath(p,S).replace("\\","/"),c); n+=1
print("files",n,"MB",round(os.path.getsize(O)/1e6))
