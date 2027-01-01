"""Ground cover + walkability for the remaining nine small LDD worlds.

For each: compute the four placed _midr extents, make the Stage Cube a much
larger base plane under the entire ring with top at Z=-2 cm, sink the four
tiles 4 m, enforce complex Pawn collision, save, and movement-trace N/S/E/W.
LVL_coastSun is already complete. LVL_ride is a bespoke large map and is not resized.
"""
import math
import json
import unreal

OUT = r"C:\doc\www.aigap.no\b\LifeDemandedDeath\_m\UnrealNSEW\all_levels_ground_cover_report.json"
MAPS = "/Game/_LifeDemandsDeath/Maps/"
LEVELS = ["LVL_barNight", "LVL_court", "LVL_forestRun", "LVL_gasRain", "LVL_gym", "LVL_icu", "LVL_marina", "LVL_shatter", "LVL_blank"]
SINK = -400.0
MARGIN = 800.0
Z_TOP = -2.0
Z_SCALE = 0.14666666666666667
report = {"schema": "ldd.ground_cover.multi.v1", "rule": "Stage is a 100 cm Cube: half-extent cm = 50 * RelativeScale.XY. Stage top held at -2 cm; tile actors sunk 4 m below it.", "levels": {}}

for level in LEVELS:
    world = unreal.EditorLoadingAndSavingUtils.load_map(MAPS + level)
    aas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    actors = list(aas.get_all_level_actors())
    stage = next(a for a in actors if str(a.get_actor_label()) == "Stage")
    loc = stage.get_actor_location(); center_x, center_y = loc.x, loc.y
    tiles = [a for a in actors if str(a.get_actor_label()).startswith("MIDR_")]
    if len(tiles) != 4:
        raise RuntimeError(level + " expected four MIDR actors, got %d" % len(tiles))
    max_abs = 0.0; tile_info = {}
    for a in tiles:
        o, e = a.get_actor_bounds(False)
        corners = [(o.x - e.x, o.y - e.y), (o.x + e.x, o.y - e.y), (o.x - e.x, o.y + e.y), (o.x + e.x, o.y + e.y)]
        far = max(max(abs(cx - center_x), abs(cy - center_y)) for cx, cy in corners)
        max_abs = max(max_abs, far)
        tile_info[str(a.get_actor_label())] = {"origin_xy": [round(o.x, 1), round(o.y, 1)], "extent_xy": [round(e.x, 1), round(e.y, 1)], "far_from_stage_centre_cm": round(far, 1)}
    target_half = math.ceil((max_abs + MARGIN) / 100.0) * 100.0
    scale_xy = target_half / 50.0
    old = stage.get_actor_scale3d()
    stage.set_actor_scale3d(unreal.Vector(scale_xy, scale_xy, old.z))
    stage.set_actor_location(unreal.Vector(center_x, center_y, Z_TOP - Z_SCALE * 50.0), False, False)
    # Explicitly make the ring Pawn-walkable with triangle-precise collision.
    for a in tiles:
        l = a.get_actor_location()
        a.set_actor_location(unreal.Vector(l.x, l.y, SINK), False, False)
        c = a.get_component_by_class(unreal.StaticMeshComponent)
        c.set_collision_enabled(unreal.CollisionEnabled.QUERY_AND_PHYSICS)
        c.set_collision_profile_name("BlockAll")
        try:
            c.set_editor_property("trace_complex_on_move", True)
        except Exception:
            pass
    unreal.SystemLibrary.execute_console_command(world, "FlushPersistentDebugLines")
    so, se = stage.get_actor_bounds(False)
    saved = bool(unreal.EditorLoadingAndSavingUtils.save_map(world, MAPS + level))
    # Movement-style simple collision probes after save, every metre through the overlaps.
    def probe(x, y):
        h = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(x, y, 14000), unreal.Vector(x, y, -1500), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [], unreal.DrawDebugTrace.NONE, True)
        if h is None:
            return None
        t = h.to_tuple()
        return (str(t[9].get_actor_label()) if t[9] else None, round(t[4].z, 2))
    scans = {}
    for name, pts in [("north", [(center_x, center_y + d) for d in range(13000, 17001, 100)]), ("south", [(center_x, center_y - d) for d in range(13000, 17001, 100)]), ("east", [(center_x + d, center_y) for d in range(13000, 17001, 100)]), ("west", [(center_x - d, center_y) for d in range(13000, 17001, 100)])]:
        res = [probe(x, y) for x, y in pts]
        hits = [r for r in res if r]
        scans[name] = {"points": len(pts), "gaps": len(pts) - len(hits), "actors_hit": sorted({r[0] for r in hits}), "surface_z_min_cm": min(r[1] for r in hits), "surface_z_max_cm": max(r[1] for r in hits)}
    report["levels"][level] = {"stage_scale_before": [old.x, old.y, old.z], "stage_scale_final": [scale_xy, scale_xy, old.z], "stage_location": [round(so.x, 3), round(so.y, 3), round(so.z, 3)], "stage_bounds_half_cm": [round(se.x, 1), round(se.y, 1), round(se.z, 3)], "stage_world_xy_cm": [[round(so.x - se.x, 1), round(so.y - se.y, 1)], [round(so.x + se.x, 1), round(so.y + se.y, 1)]], "stage_top_z_cm": round(so.z + se.z, 3), "farthest_tile_bound_from_centre_cm": round(max_abs, 1), "margin_cm": MARGIN, "tile_sink_cm": SINK, "tiles": tile_info, "traces_simple": scans, "saved": saved}
    json.dump(report, open(OUT, "w", encoding="utf-8"), indent=2)
report["summary"] = {"levels_updated": len(report["levels"]), "all_saved": all(v["saved"] for v in report["levels"].values()), "all_zero_gap": all(s["gaps"] == 0 for v in report["levels"].values() for s in v["traces_simple"].values()), "stage_half_m_range": [min(v["stage_bounds_half_cm"][0] for v in report["levels"].values()) / 100.0, max(v["stage_bounds_half_cm"][0] for v in report["levels"].values()) / 100.0]}
json.dump(report, open(OUT, "w", encoding="utf-8"), indent=2)
