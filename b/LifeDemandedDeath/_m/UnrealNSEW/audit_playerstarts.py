"""Read-only PlayerStart audit across all eleven LVL maps (saves dirty packages first)."""
import unreal
import json
import os
import time

HERE = r"C:\doc\www.aigap.no\b\LifeDemandedDeath\_m\UnrealNSEW"
DESIRED_FILE = os.path.join(HERE, "playerstarts_desired.txt")
OUT = os.path.join(HERE, "playerstarts_audit.json")
MAPS = ["LVL_ride", "LVL_barNight", "LVL_coastSun", "LVL_court", "LVL_forestRun", "LVL_gasRain", "LVL_gym", "LVL_icu", "LVL_marina", "LVL_shatter", "LVL_blank"]

desired = {}
raw_count = 0
for line in open(DESIRED_FILE, encoding="utf-8-sig"):
    line = line.strip()
    if not line:
        continue
    raw_count += 1
    lvl, ps = line.split(",", 1)
    desired.setdefault(lvl.strip(), [])
    if ps.strip() not in desired[lvl.strip()]:
        desired[lvl.strip()].append(ps.strip())

report = {"desired_raw_lines": raw_count, "desired_unique": sum(len(v) for v in desired.values()), "desired": desired, "maps": {}, "errors": []}
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
aas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
els = unreal.EditorLoadingAndSavingUtils

# Preserve any unsaved edits before switching maps.
try:
    report["dirty_before"] = [str(p.get_name()) for p in els.get_dirty_map_packages()]
    report["save_dirty_ok"] = bool(els.save_dirty_packages(True, False))
    report["dirty_after"] = [str(p.get_name()) for p in els.get_dirty_map_packages()]
except Exception as e:
    report["errors"].append("save dirty: %r" % e)
    report["dirty_after"] = ["unknown"]

if not report.get("dirty_after"):
    for lvl in MAPS:
        mp = "/Game/_LifeDemandsDeath/Maps/" + lvl
        entry = {"path": mp}
        try:
            ok = bool(els.load_map(mp))
            entry["loaded"] = ok
            world = ues.get_editor_world()
            entry["world"] = world.get_name() if world else None
            if not ok or not world or world.get_name() != lvl:
                raise RuntimeError("world mismatch after load: %s" % entry["world"])
            actors = list(aas.get_all_level_actors())
            ps = []
            other_ps_labels = []
            for a in actors:
                lab = str(a.get_actor_label())
                cls = a.get_class().get_name()
                if cls == "PlayerStart":
                    loc = a.get_actor_location(); rot = a.get_actor_rotation()
                    ps.append({"label": lab, "name": str(a.get_name()), "folder": str(a.get_folder_path()), "loc": [round(loc.x, 1), round(loc.y, 1), round(loc.z, 1)], "yaw": round(rot.yaw, 3), "pitch": round(rot.pitch, 3), "roll": round(rot.roll, 3)})
                elif lab.startswith("PS"):
                    other_ps_labels.append({"label": lab, "class": cls})
            entry["actor_count"] = len(actors)
            entry["playerstarts"] = ps
            entry["ps_prefixed_non_playerstart"] = other_ps_labels
            labels = [p["label"] for p in ps]
            want = desired.get(lvl, [])
            entry["present_desired"] = sorted(set(want) & set(labels))
            entry["missing_desired"] = [x for x in want if x not in set(labels)]
            entry["extra_actual"] = sorted(set(labels) - set(want))
            entry["duplicate_labels"] = sorted(set(x for x in labels if labels.count(x) > 1))
        except Exception as e:
            entry["exception"] = repr(e)
            report["errors"].append("%s: %r" % (lvl, e))
        report["maps"][lvl] = entry
    # Leave the editor back on the map it started on.
    try:
        els.load_map("/Game/_LifeDemandsDeath/Maps/LVL_ride")
        report["returned_to"] = ues.get_editor_world().get_name()
    except Exception as e:
        report["errors"].append("return load: %r" % e)

report["summary"] = {lvl: {"have": len(v.get("present_desired", [])), "want": len(desired.get(lvl, [])), "missing": len(v.get("missing_desired", [])), "extra_actual": len(v.get("extra_actual", []))} for lvl, v in report["maps"].items()}
report["total_missing"] = sum(v.get("missing", 0) for v in report["summary"].values())
json.dump(report, open(OUT, "w", encoding="utf-8"), indent=2)
