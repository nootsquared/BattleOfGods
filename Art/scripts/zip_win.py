"""the download for Windows: the packaged game without build leftovers, plus a short note"""
import zipfile, os
S=r"C:\BattleOfGods\Dist\Shipping\Windows"; O=r"C:\BattleOfGods\Dist\BattleOfGods-Windows.zip"; n=0
NOTE="""BATTLE OF GODS

1. Unzip the whole folder.
2. Open BattleOfGods.exe.
   Windows may say it does not know this app, because the game is not signed. Choose More info, then Run anyway.
   The first time you host or play a quick match, Windows asks about the network. Allow private networks.

HOW IT WORKS
Two against two, a new arena every round. Last side standing takes the round, first to 5 points wins.
Solo: you and bots.
Online, Quick match: whoever is on, bots take the empty places.
Online, Custom game: Host shows a five letter code. Friends choose Custom game, Join with code, and type it.
Everyone needs the same version of the game. Codes and quick match work over the internet, from any house. No account needed.

CONTROLS
WASD         move, forward is a sprint
Space        jump, again in the air to go higher
Ctrl         in the air: drop
Left click   your attack, or the spell you picked
1            your attack
2 to 5       pick a spell. Heals go off as soon as you press the key
Shift        dash at the enemy you have marked. You have two. Click on the way in to smash them away
Right click  parry. A dial shows over the head of whoever attacks you: click when the needle is in the green
B            change your spells between rounds
Tab, M       score, map

You cannot dash while an attack is locked on you. Parry it first.
"""
with zipfile.ZipFile(O,"w",zipfile.ZIP_DEFLATED,compresslevel=3) as z:
    z.writestr("Battle of Gods/READ ME.txt",NOTE.replace("\n","\r\n")); z.write(r"C:\BattleOfGods\CREDITS.md","Battle of Gods/CREDITS.txt")
    for r,_,f in os.walk(S):
        for x in f:
            if x.endswith(".pdb") or x.startswith("Manifest_"): continue
            p=os.path.join(r,x); c=zipfile.ZIP_STORED if x.endswith((".ucas",".pak")) else zipfile.ZIP_DEFLATED; z.write(p,"Battle of Gods/"+os.path.relpath(p,S).replace("\\","/"),c); n+=1
print("files",n,"MB",round(os.path.getsize(O)/1e6))
