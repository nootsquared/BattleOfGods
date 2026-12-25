"""look.py -- out.png w h ex ey ez tx ty tz lens blend[,blend] : toon preview of kit files as authored"""
import sys; sys.path.insert(0, r"C:\BattleOfGods\Art\scripts")
from preview import *
a = sys.argv[sys.argv.index("--")+1:]; reset(); f = list(map(float, a[1:10]))
x = 0
for b_ in a[10].split(","):
    with bpy.data.libraries.load(ART+rf"\blend\{b_}.blend") as (s, d): d.objects = [n for n in s.objects if n.startswith("SM_")]
    for o in d.objects: bpy.context.scene.collection.objects.link(o)
stage((int(f[0]), int(f[1])), tuple(map(float, a[11].split(","))) if len(a) > 11 else (52, 0, 125)); toon(); w = float(a[12]) if len(a) > 12 else .03
for o in bpy.context.scene.collection.objects:
    if o.type == 'MESH': outline(o, w)
shot(ART+"\\previews\\"+a[0], f[2:5], f[5:8], f[8])
