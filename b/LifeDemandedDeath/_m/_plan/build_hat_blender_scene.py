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
from collections import defaultdict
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
    p.add_argument("--hat-variants-only", action="store_true", help="build only validated rigid rotations of the canonical Hat")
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


def point_location(point, polygon, eps=1e-8):
    """Return -1 outside, 0 on boundary, +1 inside (float-tolerant)."""
    x, y = point
    inside = False
    for i, a in enumerate(polygon):
        b = polygon[(i + 1) % len(polygon)]
        dx, dy = b[0]-a[0], b[1]-a[1]
        cross = (x-a[0])*dy - (y-a[1])*dx
        dot = (x-a[0])*dx + (y-a[1])*dy
        if abs(cross) <= eps and -eps <= dot <= dx*dx + dy*dy + eps:
            return 0
        if (a[1] > y) != (b[1] > y):
            if x < (b[0]-a[0])*(y-a[1])/(b[1]-a[1]) + a[0]:
                inside = not inside
    return 1 if inside else -1


def proper_cross(a, b, c, d, eps=1e-8):
    def orient(p, q, r):
        return (q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0])
    ab_c, ab_d = orient(a,b,c), orient(a,b,d)
    cd_a, cd_b = orient(c,d,a), orient(c,d,b)
    return ((ab_c > eps and ab_d < -eps or ab_c < -eps and ab_d > eps) and
            (cd_a > eps and cd_b < -eps or cd_a < -eps and cd_b > eps))


def derive_union_outline(polygons, precision=8):
    """Recover a single exact-edge boundary loop from adjacent CCW polygons."""
    scale = 10 ** precision
    def key(p): return (round(p[0]*scale), round(p[1]*scale))
    counts = defaultdict(int)
    for poly in polygons:
        signed = sum(poly[i][0]*poly[(i+1)%len(poly)][1] - poly[(i+1)%len(poly)][0]*poly[i][1]
                     for i in range(len(poly)))
        points = poly if signed > 0 else list(reversed(poly))
        for i, p in enumerate(points):
            a, b = key(p), key(points[(i+1)%len(points)])
            if (b,a) in counts and counts[(b,a)] > 0:
                counts[(b,a)] -= 1
            else:
                counts[(a,b)] += 1
    edges = [edge for edge,count in counts.items() if count > 0 for _ in range(count)]
    if not edges or any(count > 1 for count in counts.values()):
        return None, "duplicate directed boundary edge"
    outgoing, incoming = defaultdict(list), defaultdict(list)
    for a,b in edges:
        outgoing[a].append(b); incoming[b].append(a)
    vertices = set(outgoing) | set(incoming)
    if any(len(outgoing[v]) != 1 or len(incoming[v]) != 1 for v in vertices):
        return None, "boundary has a branch, gap, or multiple loops"
    start = edges[0][0]
    loop, current = [start], start
    for _ in range(len(edges)):
        current = outgoing[current][0]
        if current == start: break
        loop.append(current)
    if current != start or len(loop) != len(edges):
        return None, "boundary is disconnected or has holes"
    return [(x/scale,y/scale) for x,y in loop], "single boundary loop"


def validate_union(outline, polygons):
    """Numerical planar check: equal area, contained vertices, no interior overlaps."""
    area_out = polygon_area(outline)
    area_sum = sum(polygon_area(p) for p in polygons)
    if abs(area_sum-area_out) > 1e-7 * max(1.0, area_out):
        return False, "area mismatch"
    for poly in polygons:
        if any(point_location(p, outline) < 0 for p in poly):
            return False, "child vertex outside parent outline"
    for i, a in enumerate(polygons):
        for b in polygons[i+1:]:
            for ai, p in enumerate(a):
                q = a[(ai+1) % len(a)]
                for bi, r in enumerate(b):
                    s = b[(bi+1) % len(b)]
                    if proper_cross(p,q,r,s):
                        return False, "child boundaries cross"
            if any(point_location(p, b) > 0 for p in a) or any(point_location(p, a) > 0 for p in b):
                return False, "child interiors overlap"
    return True, "area/containment/intersection checks pass"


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
    world = bpy.data.worlds.new("Hat hierarchy review world")
    world.use_nodes = True
    world.node_tree.nodes.get("Background").inputs["Color"].default_value = BG
    world.node_tree.nodes.get("Background").inputs["Strength"].default_value = 0.8
    scene.world = world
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
    if args.hat_variants_only:
        entries = [(f"HAT {step*30}°", 0, None, None) for step in (0, 1, 2, 3)]
    else:
        entries = [("HAT", 0, None, None)]
        entries += [(f"{t} METATILE", 1, t, levels[0][t]) for t in gen.TYPE_ORDER]
        entries += [("H 1-SUPER", 2, "H", levels[1]["H"])]
        if args.include_2_super:
            entries += [("H 2-SUPER", 3, "H", levels[2]["H"])]

    # Arrange separate examples in a readable strip. Distances are derived from
    # the generated exact bounding boxes rather than arbitrary per-child offsets.
    cursor_x = 3.0
    gap = 1.7
    x_bounds = []
    scene_root = coll("01_EXAMPLES", samples)
    for label, hierarchy_level, tile_type, node in entries:
        node_rotation = (int(label.split()[1][:-1]) // 30) if args.hat_variants_only else rotation
        if node is None:
            polygons = [{"id": [], "vertices": gen.centered(gen.HAT, node_rotation)}]
            outline = gen.centered(gen.HAT, node_rotation)
            center_id = []
        else:
            item = gen.export_node(node, rotation)
            polygons, outline, center_id = item["hats"], item["outline"], item["centerHatId"]
        leaf_polygons = [h["vertices"] for h in polygons]
        derived_outline, boundary_note = derive_union_outline(leaf_polygons)
        source_outline = outline
        if derived_outline is not None:
            outline = derived_outline
        xs = [p[0] for p in outline]
        ys = [p[1] for p in outline]
        width, height = max(xs)-min(xs), max(ys)-min(ys)
        x_bounds.extend((cursor_x+min(xs), cursor_x+max(xs)))
        outline_area = polygon_area(outline)
        leaf_area_sum = sum(polygon_area(hat["vertices"]) for hat in polygons)
        area_ratio = leaf_area_sum / outline_area if outline_area else float("inf")
        union_ok, union_note = validate_union(outline, leaf_polygons)
        if derived_outline is None:
            union_ok, union_note = False, boundary_note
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
        source_area = polygon_area(source_outline)
        anchor["source_outline_area_lattice2"] = source_area
        anchor["source_outline_differs_from_child_union"] = abs(source_area-outline_area) > 1e-7
        anchor["validation"] = union_note if union_ok else "FAIL: " + union_note
        anchor["boundary_source"] = "recovered from child Hat edges" if derived_outline is not None else "original recipe outline; boundary recovery failed"
        anchor["parent_outline_area_lattice2"] = outline_area
        anchor["sum_leaf_hat_area_lattice2"] = leaf_area_sum
        anchor["sum_to_outline_area_ratio_diagnostic"] = area_ratio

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
        boundary_name = "child_union_boundary" if derived_outline is not None else "source_boundary_REFERENCE_ONLY"
        border = bpy.data.objects.new(f"{label}_{boundary_name}", curve)
        group.objects.link(border)
        curve.materials.append(line_mat)
        border["meaning"] = ("recovered outer boundary of child Hat union" if derived_outline is not None
                              else "source recipe boundary; child union boundary recovery failed")

        display_label = label if union_ok else f"{label} — FAIL"
        add_text(f"{label}_title", display_label, (cursor_x + min(xs), min(ys)-0.62, 0.05),
                 max(0.24, min(0.38, height*0.055)), group, line_mat)
        state = "PASS · recovered union" if union_ok and derived_outline is not None else (
            "PASS · Hat" if union_ok else "FAIL · " + union_note)
        add_text(f"{label}_stats", f"L{hierarchy_level}  ·  {len(polygons)} Hats  ·  {width:.2f} × {height:.2f}  ·  {state}",
                 (cursor_x + min(xs), min(ys)-1.02, 0.05), max(0.14, min(0.20, height*0.03)), group, line_mat)
        cursor_x += width + gap
        print(f"CHECK {label}: {len(polygons)} Hats; unionCheck={'PASS' if union_ok else 'FAIL'} ({union_note}); "
              f"boundary={boundary_note}; sourceOutlineArea={source_area:.9f}; "
              f"sumHatArea={leaf_area_sum:.9f}; "
              f"outlineArea={outline_area:.9f}; areaRatio={area_ratio:.9f} "
              f"(validation uses float geometry, see embedded metadata)")

    # Floor, camera and lights.
    # Straight-on top view makes the 2D lattice geometry and labels legible.
    all_y = [-1.35, 1.0]
    for _, _, _, node in entries:
        outline = gen.centered(gen.HAT, rotation) if node is None else gen.export_node(node, rotation)["outline"]
        all_y.extend(p[1] for p in outline)
    left, right = min(x_bounds), max(x_bounds)
    bottom, top = min(all_y), max(all_y)
    target = Vector(((left+right)*0.5, (bottom+top)*0.5, 0.0))
    cam_data = bpy.data.cameras.new("Hierarchy_review_camera")
    cam = bpy.data.objects.new("Hierarchy_review_camera", cam_data)
    root.objects.link(cam)
    cam.location = (target.x, target.y, max(30, cursor_x*1.5))
    cam.rotation_euler = (target-cam.location).to_track_quat("-Z", "Y").to_euler()
    cam_data.type = "ORTHO"
    cam_data.ortho_scale = max((right-left)+2.5, ((top-bottom)+2.0)*1800/1040)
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
    scene["validation_status"] = "Per-sample numerical union checks are stored on sample anchors; this is not a formal proof"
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
