#!/usr/bin/env python3
"""Build a Blender review scene from generate_hat_shapes.py.

Run with Blender 5.3+:
  blender --background --python build_hat_blender_scene.py -- --out hat_hierarchy.blend

The scene contains real source Hat polygons and the generator's recursive
placements. It deliberately does not fuse them into a parent outline: the
parent-union coverage has not been certified. Blender collections/ID properties
record hierarchy; they are not equivalent to Unreal's runtime render LODs.
"""

from __future__ import annotations

import argparse
import importlib.util
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector


HERE = Path(__file__).resolve().parent
GENERATOR = HERE / "generate_hat_shapes.py"
spec = importlib.util.spec_from_file_location("hat_shape_generator", GENERATOR)
gen = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gen)

PALETTE = [
    (0.91, 0.31, 0.18, 1), (0.97, 0.67, 0.23, 1), (0.36, 0.72, 0.48, 1),
    (0.31, 0.60, 0.91, 1), (0.63, 0.45, 0.82, 1), (0.90, 0.43, 0.64, 1),
]
BG = (0.025, 0.035, 0.045, 1)


def cli():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", type=Path, default=HERE / "hat_hierarchy.blend")
    p.add_argument("--render", type=Path, default=None)
    p.add_argument("--rotation-step", type=int, default=0, choices=range(12))
    p.add_argument("--include-2-super", action="store_true", help="include the larger 2-super H example")
    return p.parse_args(argv)


def mat(name, color):
    m = bpy.data.materials.new(name)
    m.diffuse_color = color
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = color
        bsdf.inputs["Roughness"].default_value = 0.68
    return m


def coll(name, parent):
    c = bpy.data.collections.new(name)
    parent.children.link(c)
    return c


def add_text(name, body, loc, size, collection, material):
    data = bpy.data.curves.new(name, "FONT")
    data.body = body
    data.size = size
    data.extrude = 0
    obj = bpy.data.objects.new(name, data)
    collection.objects.link(obj)
    obj.location = loc
    data.materials.append(material)
    return obj


def polygon_area(points):
    return abs(sum(points[i][0] * points[(i + 1) % len(points)][1] -
                   points[(i + 1) % len(points)][0] * points[i][1]
                   for i in range(len(points))) * 0.5)


def build(args):
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    for c in list(bpy.data.collections):
        if c.name != "Collection":
            bpy.data.collections.remove(c)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x, scene.render.resolution_y = 1800, 1040
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.film_transparent = False
    scene.world.color = BG[:3]
    scene.view_settings.view_transform = "Standard"
    scene.render.image_settings.color_mode = "RGBA"

    root = scene.collection
    samples = coll("HIERARCHY_SAMPLES", root)
    mats = [mat("Hat facet %02d" % i, color) for i, color in enumerate(PALETTE)]
    line_mat = mat("Outlines and labels", (0.90, 0.93, 0.95, 1))
    floor_mat = mat("Background", BG)

    # The generated bases are source Hat polygons, placed using the currently
    # encoded author-derived H/T/P/F recursive rules.
    max_level = 3 if args.include_2_super else 2
    levels = gen.build_levels(max_level)
    rotation = args.rotation_step
    entries = [("HAT", 0, None, None)]
    entries += [(f"{t} METATILE", 1, t, levels[0][t]) for t in gen.TYPE_ORDER]
    entries += [("H 1-SUPER", 2, "H", levels[1]["H"])]
    if args.include_2_super:
        entries += [("H 2-SUPER", 3, "H", levels[2]["H"])]

    # Arrange separate examples in a readable strip. Distances are derived from
    # the generated exact bounding boxes rather than arbitrary per-child offsets.
    cursor_x = 0.0
    gap = 1.7
    scene_root = coll("01_EXAMPLES", samples)
    for label, hierarchy_level, tile_type, node in entries:
        if node is None:
            polygons = [{"id": [], "vertices": gen.centered(gen.HAT, rotation)}]
            outline = gen.centered(gen.HAT, rotation)
            center_id = []
        else:
            item = gen.export_node(node, rotation)
            polygons, outline, center_id = item["hats"], item["outline"], item["centerHatId"]
        xs = [p[0] for p in outline]
        ys = [p[1] for p in outline]
        width, height = max(xs)-min(xs), max(ys)-min(ys)
        group = coll(f"L{hierarchy_level}_{label.replace(' ', '_')}", scene_root)
        anchor = bpy.data.objects.new(f"{label} · level {hierarchy_level}", None)
        group.objects.link(anchor)
        anchor.location = (cursor_x, 0, 0)
        anchor.empty_display_type = "CIRCLE"
        anchor.empty_display_size = 0.12
        anchor["hierarchy_level"] = hierarchy_level
        anchor["tile_type"] = tile_type or "Hat"
        anchor["rotation_step_30deg"] = rotation
        anchor["center_hat_id"] = ".".join(map(str, center_id)) if center_id else "(root Hat)"
        anchor["validation"] = "Hat leaf polygons and placements generated; parent union not certified"

        for index, hat in enumerate(polygons):
            verts2 = hat["vertices"]
            mesh = bpy.data.meshes.new(f"{label}_hat_{index:03d}_mesh")
            mesh.from_pydata([(x, y, 0.015) for x, y in verts2], [], [tuple(range(len(verts2)))])
            mesh.update()
            obj = bpy.data.objects.new(f"{label}_Hat_{index:03d}", mesh)
            group.objects.link(obj)
            obj.location.x = cursor_x
            obj.data.materials.append(mats[(hat["id"][0] if hat["id"] else 0) % len(mats)])
            obj["hierarchy_level"] = hierarchy_level
            obj["tile_type"] = tile_type or "Hat"
            obj["child_id"] = ".".join(map(str, hat["id"])) if hat["id"] else "0"
            obj["leaf_shape"] = "canonical 13-vertex Hat polygon"
            obj["area_lattice_units2"] = polygon_area(verts2)

        # Dashed-ish parent outline is represented as a thin curve, separate
        # from the Hat meshes so it cannot be mistaken for a fused tile.
        curve = bpy.data.curves.new(f"{label}_boundary_reference", "CURVE")
        curve.dimensions = "3D"
        curve.bevel_depth = 0.012
        curve.bevel_resolution = 1
        spline = curve.splines.new("POLY")
        spline.points.add(len(outline)-1)
        for i, (x, y) in enumerate(outline):
            spline.points[i].co = (x+cursor_x, y, 0.035, 1)
        spline.use_cyclic_u = True
        border = bpy.data.objects.new(f"{label}_boundary_REFERENCE_ONLY", curve)
        group.objects.link(border)
        curve.materials.append(line_mat)
        border["meaning"] = "source parent boundary reference; not asserted equal to child union"

        add_text(f"{label}_title", label, (cursor_x + min(xs), min(ys)-0.62, 0.05),
                 max(0.24, min(0.38, height*0.055)), group, line_mat)
        add_text(f"{label}_stats", f"L{hierarchy_level}  ·  {len(polygons)} Hats  ·  {width:.2f} × {height:.2f}",
                 (cursor_x + min(xs), min(ys)-1.02, 0.05), max(0.14, min(0.20, height*0.03)), group, line_mat)
        cursor_x += width + gap

    # Floor, camera and lights.
    floor_mesh = bpy.data.meshes.new("Scene_floor_mesh")
    floor_mesh.from_pydata([(-3,-16,-0.06),(cursor_x+2,-16,-0.06),(cursor_x+2,5,-0.06),(-3,5,-0.06)], [], [(0,1,2,3)])
    floor = bpy.data.objects.new("Scene_floor", floor_mesh)
    root.objects.link(floor)
    floor.data.materials.append(floor_mat)
    target = Vector((cursor_x*0.48, 0.4, 0.0))
    cam_data = bpy.data.cameras.new("Hierarchy_review_camera")
    cam = bpy.data.objects.new("Hierarchy_review_camera", cam_data)
    root.objects.link(cam)
    cam.location = (target.x, -max(24, cursor_x*1.45), max(30, cursor_x*1.5))
    cam.rotation_euler = (target-cam.location).to_track_quat("-Z", "Y").to_euler()
    cam_data.type = "ORTHO"
    cam_data.ortho_scale = max(29, cursor_x*1.12)
    scene.camera = cam
    for name, loc, power, size in (("Key",(target.x-4,-8,18),5000,12),("Fill",(target.x+10,4,12),2700,10)):
        light_data = bpy.data.lights.new(name, "AREA")
        light_data.energy = power
        light_data.shape = "DISK"
        light_data.size = size
        light = bpy.data.objects.new(name, light_data)
        root.objects.link(light)
        light.location = loc
        light.rotation_euler = (target-light.location).to_track_quat("-Z", "Y").to_euler()

    scene["generator"] = GENERATOR.name
    scene["rotation_step_30deg"] = rotation
    scene["coordinates"] = "source lattice units; canonical unit edge=1, diagonal=sqrt(3)/2"
    scene["validation_status"] = "Leaf Hat polygons + encoded placements; parent polygon union remains unverified"
    scene["UE_mapping"] = "Hierarchy level is tile aggregation/addressing, not render LOD. Configure UE LODs separately."
    args.out.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(args.out.resolve()))
    if args.render:
        args.render.parent.mkdir(parents=True, exist_ok=True)
        scene.render.filepath = str(args.render.resolve())
        bpy.ops.render.render(write_still=True)
    print(f"Saved {args.out.resolve()}")
    if args.render:
        print(f"Rendered {args.render.resolve()}")


if __name__ == "__main__":
    build(cli())
