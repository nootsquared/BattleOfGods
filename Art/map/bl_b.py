"""Shared Blender helper for Barrow: from bl_b import * gives kit.py's tools plus out(ob) which writes Art/map/fbx/<name>.fbx the way the engine wants it."""
import sys; sys.path[:0]=[r"C:\BattleOfGods\Art\map",r"C:\BattleOfGods\Art\scripts"]
from kit import *
def out(o,name=None):
    if name: o.name=name
    for x in bpy.data.objects: x.select_set(x==o)
    bpy.context.view_layer.objects.active=o
    if not o.data.uv_layers: o.data.uv_layers.new(name="UVMap")
    bpy.ops.export_scene.fbx(filepath=rf"C:\BattleOfGods\Art\map\fbx\{o.name}.fbx",use_selection=True,object_types={'MESH'},colors_type='LINEAR',mesh_smooth_type='FACE',use_tspace=False,axis_forward='X',axis_up='Z',apply_unit_scale=True,add_leaf_bones=False)
    print("OUT",o.name,len(o.data.polygons),"faces",[round(v,2) for v in o.dimensions],[m.name if m else None for m in o.data.materials])
