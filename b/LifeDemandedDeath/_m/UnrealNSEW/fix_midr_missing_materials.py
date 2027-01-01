"""Repair missing FBX material bindings on the 44 _midr meshes.

Several meshes imported with WorldGridMaterial for some slots even though the
slot names were correct. Bind those slots by name to the existing palette:
textured MI_Midr_Rock_<key> where available, otherwise the root NSEW_<key>
material from the foreground import. Saved asset-by-asset with an audit.
"""
import unreal
import json

EAL = unreal.EditorAssetLibrary
ROOT = "/Game/_LifeDemandsDeath/Props/ElevenWorldsNSEW"
MIDR = ROOT + "/Midr"
MI = "/Game/_LifeDemandsDeath/Materials/NSEW_Midr"
OUT = r"C:\doc\www.aigap.no\b\LifeDemandedDeath\_m\UnrealNSEW\midr_material_repair_report.json"

rootmap = {}
for p in EAL.list_assets(ROOT, recursive=False, include_folder=False):
    a = EAL.load_asset(p)
    if a and a.get_name().startswith("NSEW_"):
        rootmap[a.get_name()] = a
midmap = {}
for p in EAL.list_assets(MIDR, recursive=False, include_folder=False):
    a = EAL.load_asset(p)
    if a and a.get_name().startswith("NSEW_"):
        midmap[a.get_name()] = a
texmap = {}
for p in EAL.list_assets(MI, recursive=False, include_folder=False):
    a = EAL.load_asset(p)
    if a and a.get_name().startswith("MI_Midr_Rock_"):
        texmap[a.get_name()[len("MI_Midr_Rock_"):]] = a

report = {"root_palette": len(rootmap), "textured_instances": sorted(texmap.keys()), "meshes": {}, "missing_slot_names": [], "errors": []}
for p in EAL.list_assets(MIDR, recursive=False, include_folder=False):
    mesh = EAL.load_asset(p)
    if not mesh or mesh.get_class().get_name() != "StaticMesh" or not mesh.get_name().endswith("_midr"):
        continue
    changed = []
    for i, sm in enumerate(mesh.get_editor_property("static_materials")):
        cur = sm.get_editor_property("material_interface")
        if cur is not None and cur.get_name() != "WorldGridMaterial":
            continue
        slot = str(sm.get_editor_property("material_slot_name"))
        key = slot[5:] if slot.startswith("NSEW_") else slot
        try:
            if key in texmap:
                new = texmap[key]; kind = "textured"
            elif slot in rootmap:
                new = rootmap[slot]; kind = "palette_root"
            elif slot in midmap:
                new = midmap[slot]; kind = "palette_midr"
            else:
                report["missing_slot_names"].append({"mesh": mesh.get_name(), "slot": slot})
                continue
            mesh.set_material(i, new)
            changed.append({"slot": i, "name": key, "assigned": new.get_name(), "kind": kind})
        except Exception as e:
            report["errors"].append({"mesh": mesh.get_name(), "slot": slot, "error": str(e)[:140]})
    if changed:
        ok = EAL.save_asset(p, only_if_is_dirty=False)
        report["meshes"][mesh.get_name()] = {"repaired_slots": len(changed), "saved": bool(ok), "assignments": changed}

# Re-open all 44 and verify there are no WorldGrid placeholders left.
remaining = {}; textured_summary = {}; total_slots = 0; textured_slots = 0
for p in EAL.list_assets(MIDR, recursive=False, include_folder=False):
    mesh = EAL.load_asset(p)
    if not mesh or mesh.get_class().get_name() != "StaticMesh" or not mesh.get_name().endswith("_midr"):
        continue
    bad = []; tx = []
    for sm in mesh.get_editor_property("static_materials"):
        total_slots += 1
        mi = sm.get_editor_property("material_interface")
        n = str(mi.get_name()) if mi else "None"
        if mi is None or n == "WorldGridMaterial":
            bad.append(str(sm.get_editor_property("material_slot_name")))
        elif n.startswith("MI_Midr_Rock_"):
            textured_slots += 1; tx.append(n.replace("MI_Midr_Rock_", ""))
    if bad:
        remaining[mesh.get_name()] = bad
    textured_summary[mesh.get_name()] = tx
report["remaining_worldgrid"] = remaining
report["textured_slots_per_mesh"] = textured_summary
report["summary"] = {"meshes_repaired": len(report["meshes"]), "slots_repaired": sum(v["repaired_slots"] for v in report["meshes"].values()), "all_repairs_saved": all(v["saved"] for v in report["meshes"].values()), "worldgrid_remaining": sum(len(v) for v in remaining.values()), "total_midr_meshes": len(textured_summary), "total_material_slots": total_slots, "textured_slots": textured_slots, "meshes_with_texture": sum(1 for v in textured_summary.values() if v), "meshes_without_texture": [k for k, v in textured_summary.items() if not v], "errors": report["errors"], "missing_slot_names": report["missing_slot_names"]}
json.dump(report, open(OUT, "w", encoding="utf-8"), indent=2)
