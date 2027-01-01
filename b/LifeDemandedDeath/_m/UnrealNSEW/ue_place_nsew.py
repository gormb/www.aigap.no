"""Place the two LDD NSEW layers in Unreal via the MCP editor Python session.

Foreground props sit at the outermost floor edge; the much larger _midr
environments sit 120 m beyond that edge with their nearest face at that gap.
Idempotent: actors tagged LDDNSEW are replaced, never duplicated.
"""
import json
import math
import os
import unreal

BLENDER_DIR = r"C:\doc\www.aigap.no\b\LifeDemandedDeath\_m\Blender\ElevenWorldsNSEW"
OUT = r"C:\doc\www.aigap.no\b\LifeDemandedDeath\_m\UnrealNSEW\unreal_placement_report.json"
MAPS = "/Game/_LifeDemandsDeath/Maps/"
PROP_DIR = "/Game/_LifeDemandsDeath/Props/ElevenWorldsNSEW"
MIDR_DIR = PROP_DIR + "/Midr"
TINY = {"LVL_barNight", "LVL_coastSun", "LVL_court", "LVL_forestRun", "LVL_gasRain", "LVL_gym", "LVL_icu", "LVL_marina", "LVL_shatter", "LVL_blank"}
TINY_HALF = 1100.0
GAP = 12000.0
AAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
MESHES = {}

manifest = json.load(open(os.path.join(BLENDER_DIR, "eleven_worlds_nsew_manifest.json"), encoding="utf-8"))
fg_sizes = {p["asset"]: p["size_m"] for p in json.load(open(os.path.join(BLENDER_DIR, "eleven_worlds_nsew_report.json"), encoding="utf-8"))["props"]}
rules = json.load(open(os.path.join(BLENDER_DIR, "eleven_worlds_horizons_report.json"), encoding="utf-8"))
midr_sizes = {p["asset"]: p["size_m"] for p in rules["props"]}


def get_mesh(path):
    if path not in MESHES:
        mesh = unreal.EditorAssetLibrary.load_asset(path)
        if mesh is None:
            raise RuntimeError("Mesh not found: " + path)
        MESHES[path] = mesh
    return MESHES[path]


def tagset(actor):
    try:
        return {str(t) for t in actor.tags}
    except Exception:
        return set()


def spawn(mesh_path, label, loc, tags, folder):
    mesh = get_mesh(mesh_path)
    a = unreal.EditorLevelLibrary.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(*loc), unreal.Rotator(0.0, 0.0, 0.0))
    if a is None:
        raise RuntimeError("spawn failed " + label)
    c = a.get_component_by_class(unreal.StaticMeshComponent)
    c.set_mobility(unreal.ComponentMobility.STATIC)
    c.set_static_mesh(mesh)
    c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    a.set_actor_label(label)
    a.set_editor_property("tags", [unreal.Name(t) for t in tags])
    try:
        a.set_folder_path(folder)
    except Exception:
        pass
    return a


def same(a, b, tol=0.02):
    return abs(a.x - b.x) <= tol and abs(a.y - b.y) <= tol and abs(a.z - b.z) <= tol


report = {"schema": "ldd.unreal_nsew.placement.v1", "gap_from_floor_m": GAP / 100.0, "levels": [], "actors": []}
for level in list(dict.fromkeys(m["ldd_level"] for m in manifest)):
    world = unreal.EditorLoadingAndSavingUtils.load_map(MAPS + level)
    if world is None:
        raise RuntimeError("Could not load " + level)
    actors = list(AAS.get_all_level_actors())
    tiny = level in TINY
    if tiny:
        stage = next((a for a in actors if str(a.get_actor_label()) == "Stage"), None)
        if stage is None:
            raise RuntimeError("Stage not found in " + level)
        o, e = stage.get_actor_bounds(False)
        factor = TINY_HALF / e.x
        if abs(factor - 1.0) > 1e-4:
            s = stage.get_actor_scale3d()
            stage.set_actor_scale3d(unreal.Vector(s.x * factor, s.y * factor, s.z * factor))
            stage.set_actor_location(unreal.Vector(stage.get_actor_location().x, stage.get_actor_location().y, -e.z * factor), False, False)
        stage.set_editor_property("tags", [unreal.Name("LDDNSEWStage")])
        o, e = stage.get_actor_bounds(False)
        cx, cy, z0 = o.x, o.y, o.z + e.z
        hx, hy = e.x, e.y
    else:
        cx, cy, z0, hx, hy = 0.0, 0.0, 25.0, 7500.0, 6000.0
    # Idempotent replacement of this layer only.
    for a in actors:
        if "LDDNSEW" in tagset(a):
            AAS.destroy_actor(a)
    level_rec = {"level": level, "map": MAPS + level, "tiny_stage_resized": tiny, "floor_center_xy": [cx, cy], "floor_top_z": z0, "floor_half_xy": [hx, hy], "placed": []}
    for it in [m for m in manifest if m["ldd_level"] == level]:
        card = it["ldd_cardinal"]
        name = it["asset"]
        sx, sy, sz = fg_sizes[name]
        if card == "N":
            x, y = cx, cy + hy - 1.0 - sy * 50.0
        elif card == "S":
            x, y = cx, cy - hy + 1.0 + sy * 50.0
        elif card == "E":
            x, y = cx + hx - 1.0 - sx * 50.0, cy + (3000.0 if not tiny else 0.0)
        else:
            x, y = cx - hx + 1.0 + sx * 50.0, cy + (3000.0 if not tiny else 0.0)
        tags = ["LDDNSEW", "ldd_layer=foreground", "ldd_level=" + level, "ldd_cardinal=" + card, "ldd_anchor_id=" + it["ldd_anchor_id"], "ldd_motif=" + it["ldd_motif"].replace(" ", "_")]
        a = spawn(PROP_DIR + "/" + name, "NSEW_" + name, (x, y, z0), tags, "LDD_NSEW/Props/" + level)
        report["actors"].append({"level": level, "layer": "foreground", "asset": name, "label": str(a.get_actor_label()), "location_cm": [round(x, 2), round(y, 2), round(z0, 2)], "tags": tags})
        level_rec["placed"].append(name)

        oname = name + "_midr"
        msx, msy, msz = midr_sizes[oname]
        mhx, mhy = msx * 50.0, msy * 50.0
        mz = z0 - 25.0 if not tiny else z0
        if level == "LVL_coastSun":
            mz -= 400.0  # sink the horizon ring below the extended Stage plane
        if card == "N":
            mx, my = cx, cy + hy + GAP + mhy
            nearest = mhy  # distance from pivot to the stage-facing edge
        elif card == "S":
            mx, my = cx, cy - hy - GAP - mhy
            nearest = mhy
        elif card == "E":
            mx, my = cx + hx + GAP + mhx, cy
            nearest = mhx
        else:
            mx, my = cx - hx - GAP - mhx, cy
            nearest = mhx
        mtags = ["LDDNSEW", "ldd_layer=midr", "ldd_level=" + level, "ldd_cardinal=" + card, "ldd_anchor_id=" + it["ldd_anchor_id"] + "_midr", "ldd_motif=" + it["ldd_motif"].replace(" ", "_")]
        ma = spawn(MIDR_DIR + "/" + oname, "MIDR_" + oname, (mx, my, mz), mtags, "LDD_NSEW/Midr/" + level)
        mo, me = ma.get_actor_bounds(False)
        report["actors"].append({"level": level, "layer": "midr", "asset": oname, "label": str(ma.get_actor_label()), "location_cm": [round(mx, 2), round(my, 2), round(mz, 2)], "pivot_distance_from_floor_boundary_m": round((math.hypot(mx - cx, my - cy) - (hy if card in ("N", "S") else hx)) / 100.0, 2), "nearest_edge_from_floor_boundary_m": round((math.hypot(mx - cx, my - cy) - nearest - (hy if card in ("N", "S") else hx)) / 100.0, 2), "far_edge_from_floor_boundary_m": round((math.hypot(mx - cx, my - cy) + nearest - (hy if card in ("N", "S") else hx)) / 100.0, 2), "world_extent_cm": [round(me.x, 1), round(me.y, 1), round(me.z, 1)], "tags": mtags})
    if level == "LVL_coastSun" and tiny:
        # Ground cover pass: fill the exact central opening between the four _midr tiles.
        # Tiles' inward faces: W x=-12770, E x=13430, S y=-13100, N y=13100 cm.
        s = stage.get_actor_scale3d()
        stage.set_actor_scale3d(unreal.Vector(624.0, 624.0, s.z))
        stage.set_actor_location(unreal.Vector(330.0, 0.0, -9.333333333333334), False, False)
        so, se = stage.get_actor_bounds(False)
        level_rec["floor_half_xy"] = [se.x, se.y]
        level_rec["stage_cover_half_m"] = se.x / 100.0
        level_rec["stage_cover_world_xy_cm"] = [[so.x - se.x, so.y - se.y], [so.x + se.x, so.y + se.y]]
        level_rec["stage_top_z"] = so.z + se.z
    ok = unreal.EditorLoadingAndSavingUtils.save_map(world, MAPS + level)
    level_rec["saved"] = bool(ok)
    report["levels"].append(level_rec)
    json.dump(report, open(OUT, "w", encoding="utf-8"), indent=2)
    pass

report["summary"] = {"levels": len(report["levels"]), "foreground_actors": sum(1 for a in report["actors"] if a["layer"] == "foreground"), "midr_actors": sum(1 for a in report["actors"] if a["layer"] == "midr"), "total": len(report["actors"]), "all_maps_saved": all(l["saved"] for l in report["levels"])}
json.dump(report, open(OUT, "w", encoding="utf-8"), indent=2)
json.dumps(report["summary"])
