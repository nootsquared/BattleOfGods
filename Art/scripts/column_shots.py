import sys; sys.path.insert(0, r"C:\BattleOfGods\Art\scripts")
from preview import *
bpy.ops.wm.open_mainfile(filepath=ART+r"\blend\column.blend"); ob = bpy.data.objects["SM_Column"]
stage((760, 1240)); toon(); outline(ob, .012); P = ART+r"\previews\column_"
shot(P+"full.png", (9, -13, 3.2), (0, 0, 4.5), 50)
bpy.context.scene.render.resolution_x = 1100; bpy.context.scene.render.resolution_y = 900
shot(P+"capital.png", (2.4, -3.3, 7.3), (0, 0, 8.15), 60); shot(P+"base.png", (2.6, -3.4, 1.9), (0, 0, .9), 50)
