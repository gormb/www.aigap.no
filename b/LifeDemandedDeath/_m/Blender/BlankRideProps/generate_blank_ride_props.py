"""Two extra original low-poly props, Blender-only and intentionally unplaced.

- SM_NowhereSignpost  -> LVL_blank ("Nowhere" signpost with blank pastel arrows)
- SM_RiderHelmet      -> LVL_ride  (racing-green cafe-racer helmet with smoked visor)

Run inside Blender's Python console:
    exec(open(r"...\\BlankRideProps\\generate_blank_ride_props.py").read())
It builds a fresh LDD_BlankAndRideProps scene, saves blank_ride_props.blend in this
folder, and leaves the existing NineWorldsProps scene/file untouched.
No FBX export and no Unreal work: these are just the two Blender objects.
"""

import json
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = r"C:\doc\www.aigap.no\b\LifeDemandedDeath\_m\Blender\BlankRideProps"
NINE_DIR = os.path.join(os.path.dirname(HERE), "NineWorldsProps")
if NINE_DIR not in sys.path:
    sys.path.insert(0, NINE_DIR)
from generate_nine_props import Builder, make_material  # noqa: E402

PI = math.pi
rad = math.radians
SCENE_NAME = "LDD_BlankAndRideProps"
COLLECTION_NAME = "LDD_BlankAndRideProps"
BLEND_PATH = os.path.join(HERE, "blank_ride_props.blend")
REPORT_PATH = os.path.join(HERE, "blank_ride_props_report.json")
DISPLAY_LOCATIONS = {"SM_NowhereSignpost": (-0.78, 0.0, 0.0), "SM_RiderHelmet": (0.72, 0.0, 0.0)}


def arrow_points(tail=-0.265, tip=0.315, head=0.14, half_height=0.078):
    return [(tail, -half_height), (tip - head, -half_height), (tip, 0.0), (tip - head, half_height), (tail, half_height)]


def build_nowhere_signpost(col):
    mats = [
        make_material("NW_SignpostWeatheredOak", "#6B4F3A", 0.0, 0.78),
        make_material("NW_SignpostMossSlate", "#42564C", 0.0, 0.9),
        make_material("NW_SignpostLichen", "#708575", 0.0, 0.86),
        make_material("NW_ArrowCoral", "#E07359", 0.05, 0.42, emission="#C4573F", emission_strength=0.06),
        make_material("NW_ArrowSage", "#58B39D", 0.05, 0.4, emission="#3A9E88", emission_strength=0.06),
        make_material("NW_ArrowMarigold", "#F0C164", 0.05, 0.4, emission="#E0A73B", emission_strength=0.06),
        make_material("NW_SignpostBolts", "#C9A45B", 0.8, 0.32),
    ]
    b = Builder(mats)
    # Small wind-worn rocky islet as the foot; the crooked timber post grows out of it.
    b.ico(1, (0.255, 0.215, 0.095), (0.01, 0.0, 0.07), (rad(6), rad(-5), rad(18)), mat=1)
    b.ico(1, (0.12, 0.10, 0.062), (-0.205, 0.065, 0.052), (rad(-9), rad(12), rad(-35)), mat=2)
    b.ico(1, (0.078, 0.072, 0.045), (0.185, -0.10, 0.043), (rad(11), rad(8), rad(24)), mat=1)

    # Crooked octagonal post, tapering as it climbs.
    post = [
        ((0.000, 0.000, 0.10), 0.060),
        ((0.024, 0.002, 0.47), 0.053),
        ((-0.030, 0.014, 0.93), 0.046),
        ((0.010, 0.004, 1.36), 0.039),
        ((0.060, 0.000, 1.70), 0.028),
    ]
    for i in range(len(post) - 1):
        a, ra = post[i]
        c, rc = post[i + 1]
        b.limb(a, c, ra, rc, segments=8, mat=0)

    pts = arrow_points()
    thickness = 0.056
    # (z height, yaw degrees, material index, attach x, attach y)
    arrows = [
        (1.535, 12.0, 3, 0.034, 0.002),
        (1.255, 194.0, 4, 0.001, 0.008),
        (1.010, -18.0, 5, -0.020, 0.012),
    ]
    for z, yaw_deg, mat, ax, ay in arrows:
        yaw = rad(yaw_deg)
        dx, dy = math.cos(yaw), math.sin(yaw)
        offset = 0.17
        center = (ax + dx * offset, ay + dy * offset, z)
        b.prism(pts, thickness, mat=mat, loc=center, rot=(0.0, 0.0, yaw))
        # Brass carriage bolt through board and post at the straight part of the arrow.
        b.cyl(0.024, thickness + 0.022, loc=(ax, ay, z), segments=8, rot=(PI / 2.0, 0.0, yaw), mat=6)
    return b.finish("SM_NowhereSignpost", col, {
        "ldd_level": "LVL_blank",
        "ldd_role": "Unplaced extra prop: directionless pastel arrows for the Nowhere void",
        "ldd_status": "unplaced",
    }, center_xy=False)


def add_crown_stripe(b, mat, rx, ry, rz, cy, cz, half_width_angle=rad(11.0), lift=1.026,
                     inner_lift=0.965, start_deg=54.0, end_deg=232.0, steps=14):
    """Thin raised inlay band: outer face proud of the shell, root buried inside it."""
    def ring(scale):
        rows = []
        for i in range(steps + 1):
            alpha = rad(start_deg) + (rad(end_deg) - rad(start_deg)) * i / steps
            pair = []
            for side in (-1.0, 1.0):
                beta = side * half_width_angle
                x = rx * scale * math.sin(beta)
                y = cy - ry * scale * math.cos(beta) * math.cos(alpha)
                z = cz + rz * scale * math.cos(beta) * math.sin(alpha)
                pair.append(b.bm.verts.new(Vector((x, y, z))))
            rows.append(pair)
        return rows

    outer = ring(lift)
    inner = ring(inner_lift)
    faces = []
    for i in range(steps):
        faces.append((outer[i][0], outer[i][1], outer[i + 1][1], outer[i + 1][0]))
        faces.append((inner[i][0], inner[i + 1][0], inner[i + 1][1], inner[i][1]))
        faces.append((outer[i][0], outer[i + 1][0], inner[i + 1][0], inner[i][0]))
        faces.append((outer[i][1], inner[i][1], inner[i + 1][1], outer[i + 1][1]))
    faces.append((outer[0][0], outer[0][1], inner[0][1], inner[0][0]))
    faces.append((outer[-1][0], inner[-1][0], inner[-1][1], outer[-1][1]))
    for corners in faces:
        face = b.bm.faces.new(corners)
        face.material_index = mat
        face.smooth = False


def build_rider_helmet(col):
    mats = [
        make_material("NW_HelmetRacingGreen", "#237D69", 0.32, 0.27),
        make_material("NW_HelmetIvoryStripe", "#F3E7CC", 0.05, 0.34),
        make_material("NW_HelmetDeepChin", "#1A5D4F", 0.28, 0.34),
        make_material("NW_HelmetSmokedVisor", "#0A1824", 0.55, 0.09, emission="#16618A", emission_strength=0.22),
        make_material("NW_HelmetBrassPivots", "#D9A441", 0.85, 0.28),
        make_material("NW_HelmetVentRubber", "#141A1E", 0.05, 0.58),
    ]
    b = Builder(mats)
    center_y = 0.012
    rx, ry, rz, cz = 0.158, 0.182, 0.178, 0.190
    # Faceted full-face shell and a broader, deeper chin bar that merges into it.
    b.uvsphere(12, 8, (rx, ry, rz), (0.0, center_y, cz), mat=0)
    b.uvsphere(10, 6, (0.153, 0.112, 0.083), (0.0, -0.090, 0.106), mat=2)
    add_crown_stripe(b, 1, rx, ry, rz, center_y, cz)
    # Shallow smoked shield set into the brow rather than a separate bubble; brass temple pivots.
    b.uvsphere(12, 6, (0.157, 0.080, 0.075), (0.0, -0.105, 0.245), mat=3)
    for side in (-1.0, 1.0):
        b.cyl(0.031, 0.024, (side * 0.150, -0.022, 0.245), segments=10, rot=(0.0, PI / 2.0, 0.0), mat=4)
    # Recessed chin vent and two small brass fasteners.
    b.cube((0.080, 0.020, 0.025), (0.0, -0.199, 0.112), rot=(rad(-4), 0.0, 0.0), mat=5)
    for side in (-1.0, 1.0):
        b.cyl(0.011, 0.016, (side * 0.096, -0.185, 0.137), segments=8, rot=(PI / 2.0, 0.0, 0.0), mat=4)
    return b.finish("SM_RiderHelmet", col, {
        "ldd_level": "LVL_ride",
        "ldd_role": "Unplaced extra prop: cafe-racer helmet for the night ride",
        "ldd_status": "unplaced",
    })


def generate():
    os.makedirs(HERE, exist_ok=True)
    previous_scene = bpy.context.window.scene if bpy.context.window is not None else None
    old = bpy.data.scenes.get(SCENE_NAME)
    if old is not None:
        for obj in list(old.objects):
            bpy.data.objects.remove(obj, do_unlink=True)
        bpy.data.scenes.remove(old)
    for name in ("SM_NowhereSignpost", "SM_RiderHelmet"):
        mesh = bpy.data.meshes.get(name)
        if mesh is not None and mesh.users == 0:
            bpy.data.meshes.remove(mesh)

    scene = bpy.data.scenes.new(SCENE_NAME)
    bpy.context.window.scene = scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0
    scene.unit_settings.length_unit = "METERS"
    scene.render.fps = 30
    col = bpy.data.collections.new(COLLECTION_NAME)
    scene.collection.children.link(col)
    bpy.context.view_layer.update()

    built = [
        (build_nowhere_signpost(col), "LVL_blank", "Leaning weathered signpost with three blank pastel arrows pointing different ways, growing from a mossy islet"),
        (build_rider_helmet(col), "LVL_ride", "Faceted racing-green cafe-racer helmet with ivory crown stripe, smoked bubble visor and brass pivot bosses"),
    ]
    bpy.context.view_layer.update()

    report = {"blender": bpy.app.version_string, "scene": SCENE_NAME, "blend": BLEND_PATH, "props": []}
    for index, (obj, level, description) in enumerate(built):
        mesh = obj.data
        mesh.calc_loop_triangles()
        xs = [v.co.x for v in mesh.vertices]
        ys = [v.co.y for v in mesh.vertices]
        zs = [v.co.z for v in mesh.vertices]
        report["props"].append({
            "index": index,
            "asset": obj.name,
            "level": level,
            "description": description,
            "status": "unplaced",
            "vertices": len(mesh.vertices),
            "edges": len(mesh.edges),
            "polygons": len(mesh.polygons),
            "triangles": len(mesh.loop_triangles),
            "materials": [m.name for m in mesh.materials],
            "bounds_min_m": [round(min(xs), 4), round(min(ys), 4), round(min(zs), 4)],
            "bounds_max_m": [round(max(xs), 4), round(max(ys), 4), round(max(zs), 4)],
            "size_m": [round(max(xs) - min(xs), 4), round(max(ys) - min(ys), 4), round(max(zs) - min(zs), 4)],
            "display_location_m": list(DISPLAY_LOCATIONS[obj.name]),
        })
        obj.location = DISPLAY_LOCATIONS[obj.name]

    for other in bpy.context.view_layer.objects:
        other.select_set(False)
    built[0][0].select_set(True)
    bpy.context.view_layer.objects.active = built[0][0]
    bpy.context.view_layer.update()

    report["total_triangles"] = sum(p["triangles"] for p in report["props"])
    report["total_vertices"] = sum(p["vertices"] for p in report["props"])
    report["fbx_exported"] = False
    report["unreal_imported"] = False

    # Write only the new scene and what it uses to its own .blend. This neither saves nor
    # alters any other scene in memory, so unsaved work in the open file stays exactly as it was.
    if os.path.exists(BLEND_PATH):
        os.remove(BLEND_PATH)
    bpy.data.libraries.write(BLEND_PATH, {scene}, path_remap="NONE", fake_user=False, compress=False)
    report["write_mode"] = "bpy.data.libraries.write of the isolated LDD_BlankAndRideProps scene"
    report["blend_bytes"] = os.path.getsize(BLEND_PATH)
    with open(REPORT_PATH, "w", encoding="utf-8") as handle:
        json.dump(report, handle, indent=2)

    # Put the previously active scene back so the live session is left as it was found.
    if previous_scene is not None and previous_scene != scene and previous_scene.name in bpy.data.scenes:
        try:
            bpy.context.window.scene = previous_scene
        except Exception:
            pass
    print("BLANK_RIDE_PROPS_OK", len(built), "props", report["total_triangles"], "tris")
    return report


if __name__ == "__main__":
    generate()
