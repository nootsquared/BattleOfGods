"""everything a Mac needs to make the Mac game, in one zip"""
import zipfile, os
R=r"C:\BattleOfGods"; O=R+r"\Dist\BattleOfGods-MakeOnMac.zip"; n=0
with zipfile.ZipFile(O,"w",zipfile.ZIP_DEFLATED,compresslevel=1) as z:
    i=zipfile.ZipInfo("BattleOfGods/Build Mac App.command",(2026,12,24,12,0,0)); i.create_system=3; i.external_attr=0o100755<<16; i.compress_type=zipfile.ZIP_DEFLATED; z.writestr(i,open(R+r"\Build Mac App.command","rb").read().replace(b"\r\n",b"\n"))
    z.write(R+r"\BattleOfGods.uproject","BattleOfGods/BattleOfGods.uproject"); z.write(R+r"\CREDITS.md","BattleOfGods/CREDITS.md")
    for d in("Content","Config","Source","Build"):
        for r,_,f in os.walk(os.path.join(R,d)):
            for x in f: p=os.path.join(r,x); z.write(p,"BattleOfGods/"+os.path.relpath(p,R).replace("\\","/")); n+=1
print("mac files",n,"MB",round(os.path.getsize(O)/1e6))
