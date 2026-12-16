"""LDD world template.

The starting point for worlds generated from *LifeDemandedDeath* and its vector
items, and the test bed for the planned EinsteinHatTiler and other Wasm work.

Regenerate the template scene (and its Blender "New from Template" copy):

    "D:\\p\\Blender 5.3\\blender.exe" --background --python _template.py -- \
        --out _template.blend --register

Or from Blender's Python console:

    import _template; _template.build_template(); _template.export_for_unreal("_export/world.glb")

See _template.md for the unit/axis conventions and the Unreal round trip.
"""

from __future__ import annotations

import math
import os
import shutil
import sys

import bpy
from mathutils import Vector

TEMPLATE_VERSION = 1

# Unit/axis conventions (mirrored in _template.md):
#   Blender: Z-up, 1 blender unit == 1 metre (scene.unit_settings.scale_length).
#   Unreal:  Z-up, 1 uu == 1 centimetre. The glTF importer applies x100, so a
#            1-unit Blender object arrives as 100 uu.
#   Axis map after a glTF round trip: Blender +X -> UE +Y, Blender -Y -> UE +X,
#   Blender +Z -> UE +Z. Verify this on the first real import.
COLLECTIONS = ("00_REFERENCE", "10_WORLD", "20_HATS", "90_EXPORT")

# The 24 EinsteinHatTiler variants are 12 x 30 deg Z-rotations x 2 chiralities.
HAT_ROTATIONS = 12
HAT_ROTATION_STEP_DEG = 30.0
HAT_GRID_COLUMNS = 6
HAT_GRID_SPACING = 2.0

STARTUP_TEMPLATE_NAME = "LDD_World"

# Placeholder kite outline; replace with the real hat monotile mesh.
KITE_VERTS = ((0.0, 0.0, 0.0), (0.6, 0.35, 0.0), (0.0, 1.0, 0.0), (-0.6, 0.35, 0.0))


def _purge_orphans(include_objects: bool = False) -> None:
    if include_objects:
        for obj in list(bpy.data.objects):
            bpy.data.objects.remove(obj, do_unlink=True)
    for store in (
        bpy.data.meshes,
        bpy.data.materials,
        bpy.data.curves,
        bpy.data.cameras,
        bpy.data.lights,
        bpy.data.images,
        bpy.data.worlds,
        bpy.data.collections,
    ):
        for block in list(store):
            if block.users == 0:
                store.remove(block)


def ensure_collection(scene, name: str):
    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name)
    if col.name not in scene.collection.children:
        try:
            scene.collection.children.link(col)
        except RuntimeError:
            pass
    return col


def setup_units(scene) -> None:
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0
    scene.unit_settings.length_unit = "METERS"


def _supported_engine() -> str | None:
    items = bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items
    identifiers = {item.identifier for item in items}
    for engine in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT", "CYCLES"):
        if engine in identifiers:
            return engine
    return None


def setup_render(scene) -> None:
    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080
    scene.render.resolution_percentage = 100
    scene.render.fps = 30
    scene.render.image_settings.file_format = "PNG"
    scene.frame_start = 1
    scene.frame_end = 250
    scene.render.filepath = "//_export/frame_"

    engine = _supported_engine()
    if engine:
        scene.render.engine = engine

    if "AgX" in {i.identifier for i in bpy.types.ColorManagedViewSettings.bl_rna.properties["view_transform"].enum_items}:
        scene.view_settings.view_transform = "AgX"


def setup_world(scene):
    # A metallic surface renders near-black without a world background to reflect.
    world = bpy.data.worlds.get("TEMPLATE_WORLD") or bpy.data.worlds.new("TEMPLATE_WORLD")
    scene.world = world
    world.use_nodes = True
    background = next((n for n in world.node_tree.nodes if n.type == "BACKGROUND"), None)
    if background:
        background.inputs["Color"].default_value = (0.30, 0.33, 0.40, 1.0)
        background.inputs["Strength"].default_value = 1.0
    return world


def setup_camera(scene, collection, target=Vector((0.0, 0.0, 0.9))):
    cam_data = bpy.data.cameras.new("TEMPLATE_CAM")
    cam_data.lens = 50.0
    cam = bpy.data.objects.new("TEMPLATE_CAM", cam_data)
    cam.location = Vector((5.2, -5.2, 3.4))
    cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
    collection.objects.link(cam)
    scene.camera = cam
    return cam


def setup_lighting(scene, collection, target=Vector((0.0, 0.0, 0.9))):
    sun_data = bpy.data.lights.new("TEMPLATE_SUN", type="SUN")
    sun_data.energy = 3.0
    sun_data.angle = math.radians(3.0)
    sun = bpy.data.objects.new("TEMPLATE_SUN", sun_data)
    sun.location = Vector((4.0, -4.0, 6.0))
    sun.rotation_euler = (target - sun.location).to_track_quat("-Z", "Y").to_euler()
    collection.objects.link(sun)

    fill_data = bpy.data.lights.new("TEMPLATE_FILL", type="AREA")
    fill_data.energy = 200.0
    fill_data.size = 6.0
    fill = bpy.data.objects.new("TEMPLATE_FILL", fill_data)
    fill.location = Vector((-4.5, -3.0, 4.0))
    fill.rotation_euler = (target - fill.location).to_track_quat("-Z", "Y").to_euler()
    collection.objects.link(fill)

    return sun, fill


def make_hat_mesh(name: str = "HatBase"):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(KITE_VERTS, [], [(0, 1, 2, 3)])
    mesh.update()
    for poly in mesh.polygons:
        poly.use_smooth = False
    return mesh


def make_hat_material():
    mat = bpy.data.materials.get("HatTemplate") or bpy.data.materials.new("HatTemplate")
    mat.use_nodes = True
    principled = next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if principled:
        principled.inputs["Base Color"].default_value = (0.72, 0.18, 0.16, 1.0)
        principled.inputs["Metallic"].default_value = 0.6
        principled.inputs["Roughness"].default_value = 0.35
    return mat


def build_einstein_hat_test(scene, collection, extrude: bool = True):
    """Lay out the 24 hat variants as a 6 x 4 grid.

    Mirrored variants use a negative X scale, which inverts triangle winding;
    see plan_arEinsteinHats.md. That is deliberate - this grid is the check.
    """
    mesh = make_hat_mesh()
    mesh.materials.append(make_hat_material())

    objects = []
    for rotation_index in range(HAT_ROTATIONS):
        for mirrored in (False, True):
            variant = rotation_index + (HAT_ROTATIONS if mirrored else 0)
            obj = bpy.data.objects.new("HAT_v%02d%s" % (variant, "_M" if mirrored else ""), mesh)
            obj.location = (
                (variant % HAT_GRID_COLUMNS) * HAT_GRID_SPACING,
                (variant // HAT_GRID_COLUMNS) * HAT_GRID_SPACING,
                0.0,
            )
            obj.rotation_euler = (0.0, 0.0, math.radians(rotation_index * HAT_ROTATION_STEP_DEG))
            if mirrored:
                obj.scale = (-1.0, 1.0, 1.0)
            if extrude:
                solidify = obj.modifiers.new("Solidify", type="SOLIDIFY")
                solidify.thickness = 0.05
                solidify.offset = 0.0
            collection.objects.link(obj)
            objects.append(obj)
    return objects


def import_vector(filepath: str, collection_name: str = "00_REFERENCE"):
    """Import a vector item into the reference collection.

    Blender imports SVG (bpy.ops.import_curve.svg); it cannot read PDF, so export
    the book artwork to SVG first. DXF/OBJ/STL are separate importers.
    """
    if not filepath.lower().endswith(".svg"):
        raise ValueError("import_vector expects an .svg file, got: %s" % filepath)

    scene = bpy.context.scene
    collection = ensure_collection(scene, collection_name)
    before = set(bpy.data.objects)
    bpy.ops.import_curve.svg(filepath=filepath)

    imported = [obj for obj in bpy.data.objects if obj not in before]
    for obj in imported:
        for owner in list(obj.users_collection):
            owner.objects.unlink(obj)
        collection.objects.link(obj)
    return imported


def export_for_unreal(filepath: str, collection_name: str = "90_EXPORT"):
    """Export glTF binary (.glb) with the settings Unreal expects.

    Exports the 90_EXPORT collection when it has content, otherwise the whole scene.
    """
    scene = bpy.context.scene
    collection = bpy.data.collections.get(collection_name)
    targets = list(collection.all_objects) if collection else []
    if not targets:
        targets = list(scene.objects)

    exportable = [obj for obj in targets if obj.type in {"MESH", "CURVE", "FONT", "EMPTY", "ARMATURE"}]
    for obj in bpy.data.objects:
        obj.select_set(obj in exportable)
    for obj in exportable:
        if obj.name in bpy.context.view_layer.objects:
            bpy.context.view_layer.objects.active = obj
            break

    directory = os.path.dirname(os.path.abspath(filepath))
    if directory:
        os.makedirs(directory, exist_ok=True)

    args = {"filepath": filepath, "export_format": "GLB"}
    try:
        bpy.ops.export_scene.gltf(**args, use_selection=True, export_apply=True)
    except TypeError:
        bpy.ops.export_scene.gltf(**args)
    return filepath


def build_template():
    """Rebuild the template scene from scratch. Returns the scene."""
    scene = bpy.context.scene
    scene.name = "LDD_Template"

    _purge_orphans(include_objects=True)
    for child in list(scene.collection.children):
        scene.collection.children.unlink(child)
    _purge_orphans()

    setup_units(scene)
    setup_render(scene)
    setup_world(scene)

    collections = {name: ensure_collection(scene, name) for name in COLLECTIONS}
    setup_camera(scene, collections["10_WORLD"])
    setup_lighting(scene, collections["10_WORLD"])
    build_einstein_hat_test(scene, collections["20_HATS"])

    scene["ldd_template_version"] = TEMPLATE_VERSION
    scene["ldd_units"] = "1 blender unit = 1 m = 100 uu"
    scene["ldd_axis_map"] = "blender +X->UE +Y, blender -Y->UE +X, blender +Z->UE +Z"

    _purge_orphans()
    return scene


def startup_template_dir(name: str = STARTUP_TEMPLATE_NAME) -> str:
    base = bpy.utils.user_resource(
        "SCRIPTS", path=os.path.join("startup", "bl_app_templates_user"), create=True
    )
    return os.path.join(base, name)


def install_startup_template(blend_path: str, name: str = STARTUP_TEMPLATE_NAME) -> str:
    """Copy a .blend into Blender's user app-template folder as startup.blend."""
    directory = startup_template_dir(name)
    os.makedirs(directory, exist_ok=True)
    destination = os.path.join(directory, "startup.blend")
    shutil.copy2(blend_path, destination)
    return destination


def main(argv=None):
    argv = list(sys.argv if argv is None else argv)
    rest = argv[argv.index("--") + 1:] if "--" in argv else []

    out = None
    register = False
    for index, token in enumerate(rest):
        if token == "--out" and index + 1 < len(rest):
            out = rest[index + 1]
        elif token.startswith("--out="):
            out = token.split("=", 1)[1]
        elif token == "--register":
            register = True

    if out is None:
        out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_template.blend")
    out = os.path.abspath(out)

    print("TEMPLATE: building scene")
    build_template()
    bpy.ops.wm.save_as_mainfile(filepath=out)
    print("TEMPLATE: saved %s" % out)

    if register:
        print("TEMPLATE: registered %s" % install_startup_template(out))
    return out


if __name__ == "__main__":
    main()
