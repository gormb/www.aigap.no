"""Finish the four partially textured _midr meshes.

ForestRun E/W: organic moss, bark, rootwood, needles and birch.
GasRain E/S: wet concrete, enamel, painted metal and rust.
All new instances reuse the existing 256-capped Fab Granite triplanar master.
Glass, water, emissives, atmospheric mist and hazard markings stay untouched.
Run in the Unreal MCP editor Python session. Idempotent.
"""
import unreal
import json

EAL = unreal.EditorAssetLibrary
MEL = unreal.MaterialEditingLibrary
AT = unreal.AssetToolsHelpers.get_asset_tools()
ROOT = "/Game/_LifeDemandsDeath/Props/ElevenWorldsNSEW"
MIDR = ROOT + "/Midr"
MP = "/Game/_LifeDemandsDeath/Materials/NSEW_Midr"
MASTER_PATH = MP + "/M_Midr_Rock_Triplanar"
OUT = r"C:\doc\www.aigap.no\b\LifeDemandedDeath\_m\UnrealNSEW\partial_midr_textures_report.json"
TARGETS = ["SM_ForestRun_E_midr", "SM_ForestRun_W_midr", "SM_GasRain_E_midr", "SM_GasRain_S_midr"]

# key: (roughness, specular, grain gain, tile scale)
ORGANIC = {
    "moss_dark":       (0.92, 0.22, 3.4, 0.0016),
    "moss_mid":        (0.90, 0.24, 3.4, 0.0016),
    "moss_light":      (0.88, 0.26, 3.4, 0.0016),
    "root_bark":       (0.82, 0.28, 3.4, 0.0012),
    "rootwood":        (0.78, 0.30, 3.4, 0.0013),
    "needle_deep":     (0.86, 0.24, 3.4, 0.0020),
    "needle_pine":     (0.86, 0.26, 3.4, 0.0020),
    "birch_pale":      (0.74, 0.32, 3.4, 0.0014),
}
INDUSTRIAL = {
    "rain_teal_dark":    (0.38, 0.46, 3.4, 0.0013),
    "gym_slate":         (0.42, 0.42, 3.4, 0.0013),
    "enamel_teal":       (0.28, 0.50, 3.4, 0.0015),
    "enamel_cool":       (0.24, 0.50, 3.4, 0.0015),
    "concrete_wet":      (0.48, 0.48, 3.4, 0.0012),
    "wet_concrete_blue": (0.42, 0.50, 3.4, 0.0012),
    "safety_green":      (0.36, 0.44, 3.4, 0.0014),
    "concrete_dark":     (0.58, 0.38, 3.4, 0.0013),
    "steel":             (0.32, 0.52, 3.4, 0.0016),
    "galvanized":        (0.38, 0.50, 3.4, 0.0015),
    "iron":              (0.46, 0.42, 3.4, 0.0014),
    "harbor_red":        (0.34, 0.46, 3.4, 0.0014),
    "gym_mustard":       (0.38, 0.42, 3.4, 0.0014),
    "rust":              (0.72, 0.24, 3.4, 0.0012),
    "harbor_green":      (0.34, 0.44, 3.4, 0.0014),
}

report = {"master": MASTER_PATH, "new_instances": {}, "meshes": {}, "errors": [], "skipped_by_design": {}}
master = EAL.load_asset(MASTER_PATH)
if master is None:
    raise RuntimeError("Triplanar master missing: " + MASTER_PATH)

# Create (or refresh) tinted instances from the original FBX palette colours.
by_key = {}
for group, spec in (("organic", ORGANIC), ("industrial", INDUSTRIAL)):
    for key, (rough, specval, gain, tile) in spec.items():
        old = EAL.load_asset(MIDR + "/NSEW_" + key) or EAL.load_asset(ROOT + "/NSEW_" + key)
        if old is None:
            report["errors"].append("palette colour missing: " + key)
            continue
        col = MEL.get_material_instance_vector_parameter_value(old, "DiffuseColor")
        if col is None:
            report["errors"].append("DiffuseColor missing: " + key)
            continue
        col = unreal.LinearColor(r=col.r, g=col.g, b=col.b, a=1.0)
        iname = "MI_Midr_Rock_" + key
        ipath = MP + "/" + iname
        try:
            if EAL.does_asset_exist(ipath):
                mi = EAL.load_asset(ipath)
            else:
                mi = AT.create_asset(iname, MP, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
            MEL.set_material_instance_parent(mi, master)
            MEL.set_material_instance_vector_parameter_value(mi, "Tint", col)
            MEL.set_material_instance_scalar_parameter_value(mi, "Roughness", rough)
            MEL.set_material_instance_scalar_parameter_value(mi, "Specular", specval)
            MEL.set_material_instance_scalar_parameter_value(mi, "TileScale", tile)
            MEL.set_material_instance_scalar_parameter_value(mi, "GrainGain", gain)
            MEL.update_material_instance(mi)
            ok = EAL.save_asset(ipath, only_if_is_dirty=False)
            by_key[key] = mi
            report["new_instances"][iname] = {"group": group, "saved": bool(ok), "tint": [round(col.r, 4), round(col.g, 4), round(col.b, 4)], "roughness": rough, "specular": specval, "grain_gain": gain, "tile_scale": tile}
        except Exception as e:
            report["errors"].append("instance %s: %r" % (key, e))

# Assign only on the four partial meshes, preserving every skipped slot as-is.
for name in TARGETS:
    path = MIDR + "/" + name
    mesh = EAL.load_asset(path)
    if mesh is None:
        report["errors"].append("mesh missing: " + name)
        continue
    before = [str(sm.get_editor_property("material_interface").get_name()) for sm in mesh.get_editor_property("static_materials")]
    changed = []
    for i, sm in enumerate(mesh.get_editor_property("static_materials")):
        slot = str(sm.get_editor_property("material_slot_name"))
        key = slot[5:] if slot.startswith("NSEW_") else slot
        if key in by_key:
            try:
                mesh.set_material(i, by_key[key])
                changed.append({"slot": i, "name": key, "assigned": by_key[key].get_name()})
            except Exception as e:
                report["errors"].append("assign %s slot %d: %r" % (name, i, e))
    ok = EAL.save_asset(path, only_if_is_dirty=False) if changed else False
    after = [str(sm.get_editor_property("material_interface").get_name()) for sm in mesh.get_editor_property("static_materials")]
    report["meshes"][name] = {"slots_total": len(before), "slots_textured": sum(1 for n in after if n.startswith("MI_Midr_Rock_")), "assignments": changed, "saved": bool(ok), "kept_as_authored": [after[i] for i in range(len(after)) if not after[i].startswith("MI_Midr_Rock_")]}

# Final audit of all 44 meshes from their persisted material slots.
remaining = {}
textured_slots = 0
textured_meshes = 0
total_slots = 0
worldgrid = 0
for p in EAL.list_assets(MIDR, recursive=False, include_folder=False):
    mesh = EAL.load_asset(p)
    if not mesh or mesh.get_class().get_name() != "StaticMesh" or not mesh.get_name().endswith("_midr"):
        continue
    count = 0
    for sm in mesh.get_editor_property("static_materials"):
        total_slots += 1
        mi = sm.get_editor_property("material_interface")
        n = str(mi.get_name()) if mi else "None"
        if mi is None or n == "WorldGridMaterial":
            worldgrid += 1
        elif n.startswith("MI_Midr_Rock_"):
            count += 1
    textured_slots += count
    if count:
        textured_meshes += 1
    else:
        remaining[mesh.get_name()] = [str(sm.get_editor_property("material_interface").get_name()) for sm in mesh.get_editor_property("static_materials")]
report["remaining_untextured_meshes"] = remaining
report["summary"] = {"new_instances_created": len(report["new_instances"]), "all_instances_saved": all(v["saved"] for v in report["new_instances"].values()), "meshes_completed": len([v for v in report["meshes"].values() if v["slots_textured"] > 0]), "all_meshes_saved": all(v["saved"] for v in report["meshes"].values()), "slots_newly_textured": sum(len(v["assignments"]) for v in report["meshes"].values()), "total_midr_meshes": 44, "total_material_slots": total_slots, "textured_slots": textured_slots, "textured_meshes": textured_meshes, "untextured_meshes": list(remaining.keys()), "worldgrid_slots": worldgrid, "errors": report["errors"]}
json.dump(report, open(OUT, "w", encoding="utf-8"), indent=2)
print(json.dumps(report["summary"]))
