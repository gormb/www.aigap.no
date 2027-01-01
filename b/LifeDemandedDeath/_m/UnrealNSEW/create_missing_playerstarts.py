"""Create missing PS_<id> PlayerStarts by duplicating each level's plain PS_.

Each copy is renamed PS_<id>, placed in outliner folder x<id>, and rotated by a
random whole-degree yaw offset. Existing PlayerStarts are never changed.
Idempotent: labels already present are skipped. Saves each map after its batch.
"""
import unreal
import json
import os
import random
import time

HERE = r"C:\doc\www.aigap.no\b\LifeDemandedDeath\_m\UnrealNSEW"
DESIRED_FILE = os.path.join(HERE, "playerstarts_desired.txt")
OUT = os.path.join(HERE, "playerstarts_creation_report.json")
MAPS = ["LVL_barNight", "LVL_coastSun", "LVL_court", "LVL_forestRun", "LVL_gasRain", "LVL_gym", "LVL_icu", "LVL_marina", "LVL_shatter", "LVL_ride"]

desired = {}
for line in open(DESIRED_FILE, encoding="utf-8-sig"):
    line = line.strip()
    if not line:
        continue
    lvl, ps = line.split(",", 1)
    desired.setdefault(lvl.strip(), [])
    if ps.strip() not in desired[lvl.strip()]:
        desired[lvl.strip()].append(ps.strip())

ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
aas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
els = unreal.EditorLoadingAndSavingUtils
rng = random.Random()
report = {"rule": {"source": "plain PlayerStart labelled PS_ in the same map", "label": "PS_<id>", "folder": "x<id>", "rotation": "inherited orientation plus random integer yaw offset 1..359 degrees"}, "maps": {}, "errors": [], "started": time.strftime("%Y-%m-%d %H:%M:%S")}

for lvl in MAPS:
    mp = "/Game/_LifeDemandsDeath/Maps/" + lvl
    entry = {"map": mp, "created": [], "skipped_existing": []}
    try:
        ok = bool(els.load_map(mp))
        world = ues.get_editor_world()
        if not ok or not world or world.get_name() != lvl:
            raise RuntimeError("load failed: ok=%s world=%s" % (ok, world.get_name() if world else None))
        actors = list(aas.get_all_level_actors())
        starts = [a for a in actors if a.get_class().get_name() == "PlayerStart"]
        existing = [str(a.get_actor_label()) for a in starts]
        sources = [a for a in starts if str(a.get_actor_label()) == "PS_"]
        if not sources:
            raise RuntimeError("no plain PS_ PlayerStart to duplicate")
        src = sources[0]
        sr = src.get_actor_rotation()
        entry["source"] = {"label": str(src.get_actor_label()), "name": str(src.get_name()), "yaw": round(sr.yaw, 3), "roll": round(sr.roll, 3), "pitch": round(sr.pitch, 3), "folder": str(src.get_folder_path()), "loc": [round(src.get_actor_location().x, 1), round(src.get_actor_location().y, 1), round(src.get_actor_location().z, 1)]}
        entry["playerstarts_before"] = len(starts)
        for ps in desired.get(lvl, []):
            if ps in existing:
                entry["skipped_existing"].append(ps)
                continue
            if not ps.startswith("PS_") or len(ps) <= 3:
                raise RuntimeError("unexpected PlayerStart id: " + ps)
            folder = "x" + ps[3:]
            dup = aas.duplicate_actor(src)
            if dup is None:
                raise RuntimeError("duplicate_actor returned None for " + ps)
            dup.set_actor_label(ps)
            dup.set_folder_path(folder)
            # Read the duplicated orientation, then apply a random whole-degree yaw turn.
            dr = dup.get_actor_rotation()
            delta = rng.randint(1, 359)
            new_yaw = (float(dr.yaw) + delta) % 360.0
            dup.set_actor_rotation(unreal.Rotator(roll=dr.roll, pitch=dr.pitch, yaw=new_yaw), False)
            ar = dup.get_actor_rotation()
            al = dup.get_actor_location()
            rec = {"label": str(dup.get_actor_label()), "name": str(dup.get_name()), "folder": str(dup.get_folder_path()), "inherited_yaw": round(float(dr.yaw), 3), "random_yaw_offset": delta, "new_yaw": round(float(ar.yaw), 3), "loc": [round(al.x, 3), round(al.y, 3), round(al.z, 3)], "package": str(dup.get_package().get_name()) if dup.get_package() else None}
            if rec["label"] != ps or rec["folder"] != folder:
                raise RuntimeError("verification failed for %s: %r" % (ps, rec))
            entry["created"].append(rec)
            existing.append(ps)
        saved = bool(els.save_map(world, mp))
        entry["saved"] = saved
        after = [str(a.get_actor_label()) for a in aas.get_all_level_actors() if a.get_class().get_name() == "PlayerStart"]
        entry["playerstarts_after"] = len(after)
        entry["missing_after"] = [p for p in desired.get(lvl, []) if p not in set(after)]
        if not saved or entry["missing_after"]:
            raise RuntimeError("save/verification problem saved=%s missing=%s" % (saved, entry["missing_after"]))
    except Exception as e:
        entry["error"] = repr(e)
        report["errors"].append("%s: %r" % (lvl, e))
    report["maps"][lvl] = entry
    json.dump(report, open(OUT, "w", encoding="utf-8"), indent=2)

# Leave the editor on Ride, as we found it.
try:
    els.load_map("/Game/_LifeDemandsDeath/Maps/LVL_ride")
    report["returned_to"] = ues.get_editor_world().get_name()
except Exception as e:
    report["errors"].append("return load: %r" % e)
report["finished"] = time.strftime("%Y-%m-%d %H:%M:%S")
report["summary"] = {lvl: {"created": len(v.get("created", [])), "skipped_existing": len(v.get("skipped_existing", [])), "saved": v.get("saved", False), "error": v.get("error")} for lvl, v in report["maps"].items()}
report["total_created"] = sum(v["created"] for v in report["summary"].values())
json.dump(report, open(OUT, "w", encoding="utf-8"), indent=2)
