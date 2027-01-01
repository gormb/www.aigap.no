"""Export the two BlankRideProps meshes to FBX for Unreal (does not save or move anything in the .blend).

Usage:
    blender --background blank_ride_props.blend --python export_blank_ride_fbx.py
Writes FBX/SM_NowhereSignpost.fbx, FBX/SM_RiderHelmet.fbx and fbx_export_report.json.
"""
import json
import os

import bpy

HERE = r"C:\doc\www.aigap.no\b\LifeDemandedDeath\_m\Blender\BlankRideProps"
FBX_DIR = os.path.join(HERE, "FBX")
REPORT = os.path.join(HERE, "fbx_export_report.json")
ASSETS = ("SM_NowhereSignpost", "SM_RiderHelmet")

os.makedirs(FBX_DIR, exist_ok=True)
report = {"blender": bpy.app.version_string, "source_blend": bpy.data.filepath, "assets": {}}
for name in ASSETS:
    obj = bpy.data.objects.get(name)
    if obj is None or obj.type != "MESH":
        raise RuntimeError("Mesh object missing from blend: " + name)
    original_location = obj.location.copy()
    obj.location = (0.0, 0.0, 0.0)
    for other in bpy.context.view_layer.objects:
        other.select_set(False)
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.context.view_layer.update()
    fbx = os.path.join(FBX_DIR, name + ".fbx")
    bpy.ops.export_scene.fbx(
        filepath=fbx,
        use_selection=True,
        object_types={"MESH"},
        axis_forward="-Z",
        axis_up="Y",
        apply_unit_scale=True,
        apply_scale_options="FBX_SCALE_ALL",
        bake_space_transform=False,
        global_scale=1.0,
        use_mesh_modifiers=True,
        mesh_smooth_type="FACE",
        use_tspace=False,
        use_custom_props=False,
        add_leaf_bones=False,
        bake_anim=False,
        path_mode="AUTO",
        embed_textures=False,
    )
    mesh = obj.data
    mesh.calc_loop_triangles()
    report["assets"][name] = {
        "fbx": fbx,
        "fbx_bytes": os.path.getsize(fbx),
        "triangles": len(mesh.loop_triangles),
        "vertices": len(mesh.vertices),
        "materials": [m.name for m in mesh.materials],
        "export_pivot": [0.0, 0.0, 0.0],
    }
    obj.location = original_location
bpy.context.view_layer.update()
with open(REPORT, "w", encoding="utf-8") as handle:
    json.dump(report, handle, indent=2)
print("BLANK_RIDE_FBX_OK", len(report["assets"]), "files")
