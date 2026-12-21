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
from mathutils import Matrix, Vector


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
    p.add_argument("--meta-render", type=Path, default=None, help="optional second preview with standalone Kite fills hidden")
    p.add_argument("--alignment-render", type=Path, default=None, help="optional top-down preview with the standalone Kite detail overlaid on H0")
    p.add_argument("--rotation-step", type=int, default=0, choices=range(12))
    p.add_argument("--include-2-super", action="store_true", help="include the larger 2-super H example")
    p.add_argument("--hat-variants-only", action="store_true", help="build only validated rigid rotations of the canonical Hat")
    p.add_argument("--center-stack", action="store_true", help="stack Kite, Hat, and metatiles on one recursive center axis")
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


def place_h_hat(point, placement):
    """Apply an exact H-cluster rigid pose: (60-degree turns, mirror, lattice t)."""
    turns, reflected, translation = placement
    x,y=point
    if reflected:
        y=-y
    angle=turns*math.pi/3
    c,s=math.cos(angle),math.sin(angle)
    tx,ty=translation[0]+translation[1]*0.5,translation[1]*gen.H
    return (c*x-s*y+tx,s*x+c*y+ty)


def align_h_pose(point, placement, frame_placement, source_anchor, target_anchor):
    """Apply one shared rigid frame transform derived from the selected Hat."""
    source_origin = place_h_hat((0.0,0.0), frame_placement)
    source_x = place_h_hat((1.0,0.0), frame_placement)
    source_y = place_h_hat((0.0,1.0), frame_placement)
    anchor = place_h_hat(source_anchor, frame_placement)
    ex = (source_x[0]-source_origin[0], source_x[1]-source_origin[1])
    ey = (source_y[0]-source_origin[0], source_y[1]-source_origin[1])
    p = place_h_hat(point, placement)
    dx,dy=p[0]-anchor[0],p[1]-anchor[1]
    # The linear part is orthogonal (rotation/reflection), so its inverse is
    # its transpose. This removes only the selected Hat's pose, not a meta center.
    return (target_anchor[0]+ex[0]*dx+ex[1]*dy,
            target_anchor[1]+ey[0]*dx+ey[1]*dy)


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
    """Recover a boundary loop, splitting shared edges at T-junction vertices."""
    scale = 10 ** precision
    def key(p): return (round(p[0]*scale), round(p[1]*scale))
    vertices_all=[p for poly in polygons for p in poly]
    counts = defaultdict(int)
    for poly in polygons:
        signed = sum(poly[i][0]*poly[(i+1)%len(poly)][1] - poly[(i+1)%len(poly)][0]*poly[i][1]
                     for i in range(len(poly)))
        points = poly if signed > 0 else list(reversed(poly))
        for i, p in enumerate(points):
            q=points[(i+1)%len(points)]
            dx,dy=q[0]-p[0],q[1]-p[1]
            length2=dx*dx+dy*dy
            if length2 < 1e-16: continue
            splits=[(0.0,p),(1.0,q)]
            for r in vertices_all:
                t=((r[0]-p[0])*dx+(r[1]-p[1])*dy)/length2
                if -1e-8<t<1+1e-8:
                    cross=dx*(r[1]-p[1])-dy*(r[0]-p[0])
                    if abs(cross)<=1e-7*max(1.0,math.sqrt(length2)):
                        splits.append((min(1.0,max(0.0,t)),r))
            splits.sort(key=lambda item:item[0])
            unique=[]
            for t,r in splits:
                if not unique or key(r)!=key(unique[-1][1]): unique.append((t,r))
            for (_,u),(_,v) in zip(unique,unique[1:]):
                a,b=key(u),key(v)
                if a==b: continue
                if (b,a) in counts and counts[(b,a)]>0: counts[(b,a)]-=1
                else: counts[(a,b)]+=1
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


def point_segment_distance(point, a, b):
    dx,dy=b[0]-a[0],b[1]-a[1]
    length2=dx*dx+dy*dy
    if length2 <= 1e-24: return math.hypot(point[0]-a[0],point[1]-a[1])
    t=max(0.0,min(1.0,((point[0]-a[0])*dx+(point[1]-a[1])*dy)/length2))
    return math.hypot(point[0]-(a[0]+t*dx),point[1]-(a[1]+t*dy))


def boundary_distance(a, b):
    """Bidirectional vertex-to-segment distance between two polygon loops."""
    def directed(vertices, loop):
        return max(min(point_segment_distance(p,loop[i],loop[(i+1)%len(loop)])
                       for i in range(len(loop))) for p in vertices)
    return max(directed(a,b),directed(b,a))


def build(args):
    if args.hat_variants_only:
        return build_hat_variants(args)
    if args.center_stack:
        return build_center_stack(args)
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
    if args.meta_render:
        args.meta_render.parent.mkdir(parents=True, exist_ok=True)
        single_kites=[o for o in bpy.data.objects if o.name.startswith("Hat_%02d_Kite_"%selected_step)]
        old_states=[o.hide_render for o in single_kites]
        for obj in single_kites: obj.hide_render=True
        scene.render.filepath=str(args.meta_render.resolve())
        bpy.ops.render.render(write_still=True)
        for obj,state in zip(single_kites,old_states): obj.hide_render=state
    print(f"Saved {args.out.resolve()}")
    if args.render:
        print(f"Rendered {args.render.resolve()}")


def build_center_stack(args):
    """Show the recursively selected Kite/Hat/metatile anchors on one Z axis."""
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    for c in list(bpy.data.collections):
        if c.name != "Collection":
            bpy.data.collections.remove(c)
    scene=bpy.context.scene
    scene.unit_settings.system="METRIC"
    scene.unit_settings.scale_length=1.0
    scene.render.engine="BLENDER_EEVEE"
    scene.render.resolution_x,scene.render.resolution_y=1600,2200
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format="PNG"
    world=bpy.data.worlds.new("Recursive center stack world")
    world.use_nodes=True
    world.node_tree.nodes.get("Background").inputs["Color"].default_value=BG
    world.node_tree.nodes.get("Background").inputs["Strength"].default_value=0.8
    scene.world=world
    scene.view_settings.view_transform="Standard"
    root=scene.collection
    stack=coll("CENTERED_XY_HIERARCHY_STACK",root)
    mats=[mat(f"Kite colour {i}",c) for i,c in enumerate(PALETTE)]
    mat_kite=mat("Selected central Kite",(1.0,0.78,0.18,1))
    mat_outline=mat("Parent boundary",(0.92,0.95,0.98,1))
    mat_fail=mat("Failed geometry warning",(1.0,0.12,0.12,1))
    label_mat=mat("Layer labels",(0.94,0.96,0.99,1))
    center_mat=mat("Recursive center marker",(1.0,0.15,0.10,1))

    # Certify the published Kite decomposition against the canonical Hat loop.
    kite_boundary,kite_boundary_note=derive_union_outline(gen.HAT_KITES)
    kite_ok,kite_note=validate_union(gen.HAT,gen.HAT_KITES)
    if kite_boundary is None:
        kite_ok=False
    if not kite_ok:
        print(f"KITE/HAT VALIDATION FAIL: {kite_boundary_note}; {kite_note}")
    else:
        print(f"KITE/HAT VALIDATION PASS: 8 kites, central index {gen.CENTRAL_KITE_INDEX}, "
              f"recursive Hat anchor {gen.HAT_CENTER}")

    level0=gen.build_levels(1)[0]
    # The requested stack order: smallest (one Kite) above Hat; parent types
    # step downward in Z. All geometry stays at world XY=(0,0) by anchor.
    z_kite,z_hat=3.0,0.0
    meta_z={"H":-4.0,"T":-8.0,"P":-12.0,"F":-16.0}
    all_nodes=[]

    def make_poly(name,points,z,collection,material,props=None):
        mesh=bpy.data.meshes.new(name+"_mesh")
        mesh.from_pydata([(x,y,0.0) for x,y in points],[],[tuple(range(len(points)))])
        mesh.update()
        obj=bpy.data.objects.new(name,mesh)
        collection.objects.link(obj)
        obj.location.z=z
        obj.data.materials.append(material)
        for key,value in (props or {}).items(): obj[key]=value
        return obj

    def make_boundary(name,points,z,collection,material,note):
        curve=bpy.data.curves.new(name+"_curve","CURVE")
        curve.dimensions="3D"
        curve.bevel_depth=0.012
        curve.bevel_resolution=1
        spline=curve.splines.new("POLY")
        spline.points.add(len(points)-1)
        for i,(x,y) in enumerate(points): spline.points[i].co=(x,y,0.015,1)
        spline.use_cyclic_u=True
        obj=bpy.data.objects.new(name,curve)
        collection.objects.link(obj)
        obj.location.z=z
        curve.materials.append(material)
        obj["boundary_note"]=note
        return obj

    def center_marker(label,z):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=8,radius=0.055,location=(0,0,z+0.06))
        obj=bpy.context.object
        obj.name=label+"_recursive_center_0_0"
        for c in list(obj.users_collection): c.objects.unlink(obj)
        stack.objects.link(obj)
        obj.data.materials.append(center_mat)
        obj["center_xy"]="(0,0)"
        obj["center_rule"]="recursive central child path down to Kite"

    def title(label,z,status):
        data=bpy.data.curves.new(label+"_label_curve","FONT")
        data.body=label+("  ·  "+status if status else "")
        data.size=0.34
        obj=bpy.data.objects.new(label+"_label",data)
        stack.objects.link(obj)
        obj.location=(4.8,-0.35,z+0.04)
        data.materials.append(mat_fail if status and "FAIL" in status else label_mat)

    # One actual constituent Kite, centered by its longer diagonal, above Hat.
    kite_index=gen.CENTRAL_KITE_INDEX
    kite=gen.HAT_KITES[kite_index]
    kc=gen.KITE_CENTERS[kite_index]
    kite_local=[(x-kc[0],y-kc[1]) for x,y in kite]
    kite_col=coll("L_MINUS_1_SELECTED_KITE",stack)
    kite_obj=make_poly(f"Kite_{kite_index}_centered",kite_local,z_kite,kite_col,mat_kite,
                       {"hierarchy_level":-1,"kite_id":kite_index,"center_xy":"(0,0)",
                        "center_definition":"midpoint of longer diagonal / opposite tips"})
    make_boundary("Kite_selected_boundary",kite_local,z_kite,kite_col,mat_outline,"canonical Kite polygon")
    kite_obj["hat_local_center_xy"]=list(kc)
    center_marker("Kite",z_kite)
    title("KITE · index "+str(kite_index),z_kite,"PASS" if kite_ok else "FAIL")
    all_nodes.append(kite_obj)

    # Hat at the origin: show all eight constituent Kite faces and highlight
    # the same central Kite whose center defines both Hat origin and overlay.
    hat_col=coll("L0_HAT_AT_RECURSIVE_CENTER",stack)
    for i,poly in enumerate(gen.HAT_KITES):
        local=[(x-gen.HAT_CENTER[0],y-gen.HAT_CENTER[1]) for x,y in poly]
        selected=(i==kite_index)
        obj=make_poly(f"Hat_Kite_{i}"+ ("_CENTRAL" if selected else ""),local,z_hat,hat_col,
                      mat_kite if selected else mats[i%len(mats)],
                      {"hierarchy_level":0,"hat_local_kite_id":i,"center_kite":selected})
    hat_outline=[(x-gen.HAT_CENTER[0],y-gen.HAT_CENTER[1]) for x,y in gen.HAT]
    make_boundary("Hat_13_edge_outline",hat_outline,z_hat,hat_col,mat_outline,
                  "canonical Hat outline; checked against union of 8 Kite faces")
    center_marker("Hat",z_hat)
    title("HAT · level 0",z_hat,"PASS" if kite_ok else "FAIL kite decomposition")

    # Parent metas are individually recentered from their recursively selected
    # slot-0 path, never from a bounding box. Keep failed unions visible as FAIL.
    for tile_type in ("H","T","P","F"):
        node=level0[tile_type]
        exported=gen.export_node(node,0)
        z=meta_z[tile_type]
        meta_col=coll(f"L1_{tile_type}_METATILE",stack)
        polygons=[h["vertices"] for h in exported["hats"]]
        recovered,note=derive_union_outline(polygons)
        union_ok,union_note=validate_union(recovered,polygons) if recovered else (False,note)
        boundary=recovered if recovered else exported["outline"]
        status="PASS recovered union" if union_ok else "FAIL "+union_note
        center_id=exported["centerHatId"]
        anchor=bpy.data.objects.new(f"{tile_type}_meta_recursive_anchor",None)
        meta_col.objects.link(anchor)
        anchor.location=(0,0,z)
        anchor.empty_display_type="CIRCLE"
        anchor.empty_display_size=0.13
        anchor["hierarchy_level"]=1
        anchor["tile_type"]=tile_type
        anchor["center_child_path"]=".".join(map(str,center_id))
        anchor["center_xy"]="(0,0)"
        anchor["center_method"]="closest immediate child center to mean; recurse through child center path to Kite"
        anchor["union_validation"]=status
        anchor["source_outline_area"]=polygon_area(exported["outline"])
        anchor["recovered_child_union_area"]=polygon_area(recovered) if recovered else 0.0
        anchor["source_outline_mismatch"]=bool(recovered and abs(anchor["source_outline_area"]-anchor["recovered_child_union_area"])>1e-7)
        for i,hat in enumerate(exported["hats"]):
            child_path=hat["id"]
            central=(child_path==center_id)
            material=mat_kite if central else mats[i%len(mats)]
            obj=make_poly(f"{tile_type}_Hat_{i}"+("_CENTER_CHILD" if central else ""),hat["vertices"],z,
                          meta_col,material,{"hierarchy_level":1,"tile_type":tile_type,
                                             "child_id":".".join(map(str,child_path)),"is_center_child":central})
        make_boundary(f"{tile_type}_{'child_union' if recovered else 'source_outline_FAIL'}",boundary,z,
                      meta_col,mat_outline if union_ok else mat_fail,
                      "recovered from child Hat polygons" if recovered else "source outline only; child union invalid")
        center_marker(tile_type+" metatile",z)
        title(tile_type+" META · L1 · center "+(".".join(map(str,center_id)) or "0"),z,
              "PASS union" if union_ok else "FAIL union")
        print(f"META {tile_type}: centerHat={center_id}; {status}; sourceOutlineArea={anchor['source_outline_area']:.9f}; "
              f"childUnionArea={anchor['recovered_child_union_area']:.9f}")
        all_nodes.append(anchor)

    # Vertical guide makes the shared world-space origin unambiguous.
    guide=bpy.data.curves.new("XY_origin_vertical_guide_curve","CURVE")
    guide.dimensions="3D"
    guide.bevel_depth=0.008
    guide.bevel_resolution=1
    spline=guide.splines.new("POLY")
    spline.points.add(1)
    spline.points[0].co=(0,0,-16.4,1)
    spline.points[1].co=(0,0,3.5,1)
    guide_obj=bpy.data.objects.new("Shared_XY_0_0_vertical_guide",guide)
    stack.objects.link(guide_obj)
    guide.materials.append(mat_outline)
    guide_obj["meaning"]="all displayed hierarchy anchors share XY=(0,0); Z is display separation only"

    # Camera: elevated side view exposes the Z separation while keeping every
    # tile centered on the same vertical axis.
    target=Vector((0.2,0,-6.5))
    camera_data=bpy.data.cameras.new("Recursive_center_stack_camera")
    camera=bpy.data.objects.new("Recursive_center_stack_camera",camera_data)
    root.objects.link(camera)
    camera.location=(18,-26,10)
    camera.rotation_euler=(target-camera.location).to_track_quat("-Z","Y").to_euler()
    camera_data.type="ORTHO"
    camera_data.ortho_scale=24.5
    scene.camera=camera
    for name,location,power,size in (("Key",(2,-8,12),3300,9),("Fill",(-7,5,4),1800,8)):
        ld=bpy.data.lights.new(name,"AREA")
        ld.energy=power
        ld.shape="DISK"
        ld.size=size
        light=bpy.data.objects.new(name,ld)
        root.objects.link(light)
        light.location=location
        light.rotation_euler=(target-light.location).to_track_quat("-Z","Y").to_euler()
    scene["center_rule"]="recursive central child path; Hat anchor is central Kite center"
    scene["central_kite_local_index"]=kite_index
    scene["shared_xy_anchor"]="(0,0) for every displayed level"
    scene["z_offsets_display_only"]="Kite=+3, Hat=0, H=-4, T=-8, P=-12, F=-16"
    scene["warning"]="H/T/P/F union validation status is embedded on each metatile anchor"
    args.out.parent.mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(args.out.resolve()))
    if args.render:
        args.render.parent.mkdir(parents=True,exist_ok=True)
        scene.render.filepath=str(args.render.resolve())
        bpy.ops.render.render(write_still=True)
    print(f"Saved centered stack: {args.out.resolve()}")
    if args.render: print(f"Rendered centered stack: {args.render.resolve()}")


def build_hat_variants(args):
    """Create all twelve Hat rotations around the recursive Kite center at world zero."""
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    for c in list(bpy.data.collections):
        if c.name != "Collection":
            bpy.data.collections.remove(c)
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x, scene.render.resolution_y = 1100, 900
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.world = bpy.data.worlds.new("Origin centered Hat rotations")
    scene.world.use_nodes = True
    scene.world.node_tree.nodes.get("Background").inputs["Color"].default_value = BG
    scene.view_settings.view_transform = "Standard"
    root = scene.collection
    variants = coll("HAT_ROTATIONS_ALL_AT_SHARED_ORIGIN", root)
    palette = [mat("Kite_%02d" % i, color) for i, color in enumerate(PALETTE)]
    line_mat = mat("Hat outline", (0.98, 0.98, 0.93, 1))
    center_overlay_mat = mat("Central Hat overlay outline", (0.96, 0.18, 0.88, 1))
    center_index = gen.CENTRAL_KITE_INDEX
    cx, cy = gen.HAT_CENTER
    hat_boundary, hat_boundary_note = derive_union_outline(gen.HAT_KITES)
    if not hat_boundary:
        raise RuntimeError("Cannot draw Hat boundary from Kite union: " + hat_boundary_note)
    selected_step = args.rotation_step
    for step in range(12):
        group = coll("ROT_%02d_%03ddeg" % (step, step*30), variants)
        group.hide_viewport = step != selected_step
        group.hide_render = step != selected_step
        pivot = bpy.data.objects.new("Pivot_%02d_origin_0_0_0" % step, None)
        group.objects.link(pivot)
        pivot.location = (0, 0, 0)
        pivot.rotation_euler.z = math.radians(step*30)
        pivot.empty_display_type = "ARROWS"
        pivot.empty_display_size = 0.35
        pivot["rotation_step_30deg"] = step
        pivot["recursive_center"] = "center of central Kite %d (HAT_CENTER), at local (0,0)" % center_index
        pivot["rotation_pivot_world"] = "(0,0,0)"
        for i, kite in enumerate(gen.HAT_KITES):
            verts = [(x-cx, y-cy, 0) for x,y in kite]
            mesh = bpy.data.meshes.new("Kite_%02d_mesh_%02d" % (step,i))
            mesh.from_pydata(verts, [], [tuple(range(len(verts)))])
            mesh.update()
            obj = bpy.data.objects.new("Hat_%02d_Kite_%02d" % (step,i), mesh)
            group.objects.link(obj)
            obj.data.materials.append(palette[4] if i == center_index else palette[i % len(palette)])
            obj.parent = pivot
            obj.matrix_parent_inverse = Matrix.Identity(4)
            # The displayed Hat placement uses a shared half-unit X offset for
            # every Kite (Kite 05 was the manually verified reference).
            obj.location = (-0.5,0,0)
            obj["subtile_id"] = i
            obj["is_recursive_center_kite"] = i == center_index
        pts = [(x-cx-0.5,y-cy) for x,y in hat_boundary]
        curve = bpy.data.curves.new("Hat_outline_%02d" % step, "CURVE")
        curve.dimensions = "3D"
        curve.bevel_depth = 0.018
        curve.bevel_resolution = 2
        spline = curve.splines.new("POLY")
        spline.points.add(len(pts)-1)
        for j,(x,y) in enumerate(pts): spline.points[j].co = (x,y,0.025,1)
        spline.use_cyclic_u = True
        border = bpy.data.objects.new("Hat_outline_%02d" % step, curve)
        group.objects.link(border)
        border.data.materials.append(line_mat)
        border.parent = pivot
        border.matrix_parent_inverse = Matrix.Identity(4)
        border.location = (0,0,0)
    # Figure 4.1 source order H1,H2,H3,H4. Preserve the explicit plan mapping
    # H4->slot 0, H3->1, H2->2, H1->3; do not recenter the cluster by its bbox.
    h_source_placements=[(4,True,(4,4)),(0,False,(0,6)),(0,False,(6,0)),(4,False,(2,2))]
    h_source_labels=["H1","H2","H3","H4"]
    central_local_anchor=(cx,cy)
    h_source_centers=[place_h_hat(central_local_anchor,p) for p in h_source_placements]
    h_center_mean=(sum(p[0] for p in h_source_centers)/len(h_source_centers),
                   sum(p[1] for p in h_source_centers)/len(h_source_centers))
    h_center_distances=[(p[0]-h_center_mean[0])**2+(p[1]-h_center_mean[1])**2
                        for p in h_source_centers]
    h_mean_nearest_source_index=min(range(len(h_source_placements)),key=lambda i:h_center_distances[i])
    # The design document's explicit H4->H0 mapping takes precedence for the
    # displayed IDs. Keep the mean-distance result in metadata for audit because
    # it currently disagrees with that explicit mapping.
    h_slot_order=[3,2,1,0]
    h_placements=[h_source_placements[i] for i in h_slot_order]
    h_slot_labels=[h_source_labels[i] for i in h_slot_order]
    desired_anchor=(-0.5,0.0)
    selected_source_index=h_slot_order[0]
    selected_frame_placement=h_placements[0]
    meta = coll("L1_H_METATILE_AT_Z_MINUS_1", root)
    meta_anchor = bpy.data.objects.new("H_metatile_anchor_0_0_minus_1", None)
    meta.objects.link(meta_anchor)
    meta_anchor.location = (0,0,-1)
    meta_anchor.empty_display_type = "CIRCLE"
    meta_anchor.empty_display_size = 0.22
    meta_anchor["hierarchy_level"] = 1
    meta_anchor["tile_type"] = "H"
    meta_anchor["recursive_center_id"] = "0"
    meta_anchor["anchor_xyz"] = "(0,0,-1)"
    meta_anchor["child_hat_scale"] = 1.0
    meta_anchor["note"] = "H children use rigid Figure 4.1 poses and the explicit plan ID order H4->0, H3->1, H2->2, H1->3. No Hat is resized."
    h_polygons = []
    for i, placement in enumerate(h_placements):
        pts2=[]
        for x,y in gen.HAT:
            q=align_h_pose((x,y),placement,selected_frame_placement,central_local_anchor,desired_anchor)
            pts2.append(gen.rotate_point(q,selected_step))
        h_polygons.append(pts2)
        # Metatile children are whole Hat outlines. The Kite decomposition is
        # intentionally used only for the standalone level-0 Hat above.
        hat_curve=bpy.data.curves.new("H_meta_Hat_%02d_outline"%i,"CURVE")
        hat_curve.dimensions="2D"
        hat_curve.fill_mode="BOTH"
        hat_spline=hat_curve.splines.new("POLY")
        hat_spline.points.add(len(pts2)-1)
        for j,(x,y) in enumerate(pts2): hat_spline.points[j].co=(x,y,0,1)
        hat_spline.use_cyclic_u=True
        hat_curve.bevel_depth=0.006
        hat_curve.bevel_resolution=1
        hat_obj=bpy.data.objects.new("H_meta_Hat_%02d"%i,hat_curve)
        meta.objects.link(hat_obj)
        hat_obj.location=(0,0,-1)
        # Keep color associated with the paper's source child label, not its slot.
        hat_curve.materials.append(palette[int(h_slot_labels[i][1:])-1])
        hat_obj["child_id"]=str(i)
        hat_obj["source_figure_label"]=h_slot_labels[i]
        hat_obj["is_recursive_center_hat"]=i==0
        hat_obj["hierarchy_level"]=1
    anchor_obj=bpy.data.objects.new("H0_and_single_Hat_shared_recursive_anchor",None)
    meta.objects.link(anchor_obj)
    anchor_obj.location=(desired_anchor[0],desired_anchor[1],-0.94)
    anchor_obj.empty_display_type="SPHERE"
    anchor_obj.empty_display_size=0.1
    anchor_obj["meaning"]="The recursive anchor of H_meta_Hat_00 aligns with the single Hat's anchor in XY."
    marker_curve=bpy.data.curves.new("Shared_single_and_H0_anchor_marker_curve","CURVE")
    marker_curve.dimensions="2D"
    marker_curve.fill_mode="BOTH"
    marker_spline=marker_curve.splines.new("POLY")
    marker_spline.points.add(23)
    for j in range(24):
        a=2*math.pi*j/24
        marker_spline.points[j].co=(0.085*math.cos(a),0.085*math.sin(a),0,1)
    marker_spline.use_cyclic_u=True
    marker=bpy.data.objects.new("Shared_single_and_H0_recursive_center_display_marker",marker_curve)
    root.objects.link(marker)
    marker.location=(desired_anchor[0],desired_anchor[1],0.05)
    marker_curve.materials.append(center_overlay_mat)
    marker["meaning"]="Display-only XY marker: single Hat and H_meta_Hat_00 recursive centers coincide here."
    alignment_curve=bpy.data.curves.new("H_meta_Hat_00_projected_alignment_curve","CURVE")
    alignment_curve.dimensions="3D"
    alignment_curve.bevel_depth=0.022
    alignment_curve.bevel_resolution=2
    alignment_spline=alignment_curve.splines.new("POLY")
    alignment_spline.points.add(len(h_polygons[0])-1)
    for j,(x,y) in enumerate(h_polygons[0]): alignment_spline.points[j].co=(x,y,0.08,1)
    alignment_spline.use_cyclic_u=True
    alignment_obj=bpy.data.objects.new("H_meta_Hat_00_alignment_projection_display_only",alignment_curve)
    root.objects.link(alignment_obj)
    alignment_curve.materials.append(center_overlay_mat)
    alignment_obj.hide_viewport=True
    alignment_obj["meaning"]="Display-only XY projection of H_meta_Hat_00's outline onto the standalone Hat plane; used to verify exact overlay."
    h_outline, h_note = derive_union_outline(h_polygons)
    expected_h0=[gen.rotate_point((x-cx-0.5,y-cy),selected_step) for x,y in gen.HAT]
    h0_outline_error=max(math.hypot(h_polygons[0][i][0]-expected_h0[i][0],
                                    h_polygons[0][i][1]-expected_h0[i][1])
                         for i in range(len(expected_h0)))
    if h0_outline_error > 1e-7:
        raise RuntimeError("H_meta_Hat_00 outline does not align with standalone Hat (max vertex error %.9g)" % h0_outline_error)
    standalone_kite_union=[gen.rotate_point((x-cx-0.5,y-cy),selected_step) for x,y in hat_boundary]
    h0_kite_union_error=boundary_distance(h_polygons[0],standalone_kite_union)
    if h0_kite_union_error > 1e-7:
        raise RuntimeError("H_meta_Hat_00 does not cover the standalone Kite-union boundary (distance %.9g)" % h0_kite_union_error)
    h_overlap_checks=[]
    for ai,a in enumerate(h_polygons):
        for bi,b in enumerate(h_polygons[ai+1:],start=ai+1):
            crossing=any(proper_cross(p,a[(pi+1)%len(a)],q,b[(qi+1)%len(b)])
                         for pi,p in enumerate(a) for qi,q in enumerate(b))
            contained=any(point_location(p,b)>0 for p in a) or any(point_location(p,a)>0 for p in b)
            h_overlap_checks.append((ai,bi,crossing,contained))
    h_union_ok,h_union_note=validate_union(h_outline,h_polygons) if h_outline else (False,h_note)
    if h_union_ok:
        h_boundary_status = "PASS: exact child-Hat union"
        hc = bpy.data.curves.new("H_meta_boundary_curve", "CURVE")
        hc.dimensions = "3D"
        hc.bevel_depth = 0.025
        hc.bevel_resolution = 2
        hs = hc.splines.new("POLY")
        hs.points.add(len(h_outline)-1)
        for j,(x,y) in enumerate(h_outline): hs.points[j].co=(x,y,-0.96,1)
        hs.use_cyclic_u=True
        ho=bpy.data.objects.new("H_meta_boundary",hc)
        meta.objects.link(ho)
        hc.materials.append(line_mat)
        ho["boundary_status"] = h_boundary_status
    else:
        h_boundary_status = "FAIL: " + h_union_note
    scene["H_meta_boundary_status"] = h_boundary_status
    scene["H_meta_pairwise_overlap_checks"] = str(h_overlap_checks)
    meta_anchor["all_child_hat_scales"] = [1.0]*len(h_placements)
    meta_anchor["placement_source"] = "Figure 4.1 cluster H exact rigid placements"
    meta_anchor["central_child_xy_matches_standalone"] = True
    meta_anchor["central_child_outline_matches_standalone"] = True
    scene["H_meta_H0_outline_max_vertex_error"] = h0_outline_error
    meta_anchor["source_child_slot_order"] = h_slot_labels
    meta_anchor["recursive_child_center_mean_xy"] = h_center_mean
    meta_anchor["recursive_child_center_distances_squared"] = h_center_distances
    meta_anchor["mean_rule_nearest_source_label"] = h_source_labels[h_mean_nearest_source_index]
    scene["H_meta_H0_vs_kite_union_boundary_error"] = h0_kite_union_error
    print("H metatile validation: explicit slot order=%s; source centers=%s; mean=%s; d2=%s; mean-rule nearest=%s; 4 unit-scale poses; canonical vertex error=%.3g; Kite-union boundary error=%.3g; pairwise=%s; union=%s (%s)" % (h_slot_labels,h_source_centers,h_center_mean,h_center_distances,h_source_labels[h_mean_nearest_source_index],h0_outline_error,h0_kite_union_error,h_overlap_checks,h_union_ok,h_union_note))
    label = "H METATILE · boundary FAIL" if not h_union_ok else "H METATILE · center (0,0,-1)"
    add_text("H_meta_label", label, (-4,-5,-0.8), 0.34, meta, line_mat)
    scene["center_rule"] = "The explicit H source mapping selects H4 as slot 0. The standalone Hat outline is aligned to H_meta_Hat_00 at Z=-1; cluster origin is not a bbox or polygon center. The immediate-center mean calculation is stored for audit."
    scene["active_rotation_step_30deg"] = selected_step
    scene["all_rotation_alternatives_share_origin"] = True
    cam_data = bpy.data.cameras.new("Hat_origin_camera")
    cam = bpy.data.objects.new("Hat_origin_camera", cam_data)
    root.objects.link(cam)
    cam.location = (0,0,18)
    cam.rotation_euler = (0,0,0)
    cam_data.type = "ORTHO"
    cam_data.ortho_scale = 20
    scene.camera = cam
    for name, loc, power in (("Key",(-4,-5,9),1800),("Fill",(5,4,7),900)):
        ld = bpy.data.lights.new(name, "AREA")
        ld.energy = power
        ld.shape = "DISK"
        ld.size = 7
        obj = bpy.data.objects.new(name, ld)
        root.objects.link(obj)
        obj.location = loc
        obj.rotation_euler = (Vector((0,0,0))-obj.location).to_track_quat("-Z","Y").to_euler()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(args.out.resolve()))
    if args.render:
        args.render.parent.mkdir(parents=True, exist_ok=True)
        old_meta_visibility = meta.hide_render
        old_marker_visibility = marker.hide_render
        try:
            meta.hide_render = True
            marker.hide_render = True
            scene.render.filepath = str(args.render.resolve())
            bpy.ops.render.render(write_still=True)
        finally:
            meta.hide_render = old_meta_visibility
            marker.hide_render = old_marker_visibility
    if args.meta_render:
        args.meta_render.parent.mkdir(parents=True, exist_ok=True)
        standalone = [o for o in bpy.data.objects
                      if o.name.startswith("Hat_%02d_Kite_" % selected_step)
                      or o.name == "Hat_outline_%02d" % selected_step]
        old_states = [o.hide_render for o in standalone]
        try:
            for obj in standalone:
                obj.hide_render = True
            scene.render.filepath = str(args.meta_render.resolve())
            bpy.ops.render.render(write_still=True)
        finally:
            for obj, state in zip(standalone, old_states):
                obj.hide_render = state
    if args.alignment_render:
        args.alignment_render.parent.mkdir(parents=True, exist_ok=True)
        old_meta_visibility = meta.hide_render
        meta_object_states = [(obj,obj.hide_render) for obj in meta.objects]
        standalone_kites = [obj for obj in bpy.data.objects
                            if obj.name.startswith("Hat_%02d_Kite_" % selected_step)]
        kite_states = [(obj,obj.hide_render) for obj in standalone_kites]
        old_alignment_state = alignment_obj.hide_render
        try:
            # Match the user's inspection: one Hat outline over the selected
            # center-child fill, with Kite meshes and other meta children hidden.
            meta.hide_render = False
            for obj in meta.objects:
                obj.hide_render = obj.name != "H_meta_Hat_00"
            for obj in standalone_kites:
                obj.hide_render = True
            alignment_obj.hide_render = False
            scene.render.filepath = str(args.alignment_render.resolve())
            bpy.ops.render.render(write_still=True)
        finally:
            meta.hide_render = old_meta_visibility
            for obj,state in meta_object_states:
                obj.hide_render=state
            for obj,state in kite_states:
                obj.hide_render=state
            alignment_obj.hide_render=old_alignment_state
    print("Saved origin-centered variants; all 12 pivots are at world (0,0,0).")


if __name__ == "__main__":
    build(cli())
