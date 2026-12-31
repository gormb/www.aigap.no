import unreal

ROOT = "/Game/Fab/IZ-49__clean____lowpoly/iz_49_clean_lowpoly"
CAP = 1024


def log(msg):
    unreal.log("SHRINK49: " + str(msg))


assets = sorted(unreal.EditorAssetLibrary.list_assets(ROOT, recursive=True, include_folder=False))
changed = 0
for p in assets:
    a = unreal.EditorAssetLibrary.load_asset(p)
    if a is None:
        log("LOAD_FAIL %s" % p)
        continue
    if a.get_class().get_name() != "Texture2D":
        continue
    sx = a.blueprint_get_size_x()
    sy = a.blueprint_get_size_y()
    before = a.get_editor_property("max_texture_size")
    if max(sx, sy) > CAP:
        a.set_editor_property("max_texture_size", CAP)
        ok = unreal.EditorAssetLibrary.save_asset(p, only_if_is_dirty=False)
        changed += 1
        log("TEX %s built=%dx%d max_texture_size %s->%s saved=%s" % (
            a.get_name(), sx, sy, before, a.get_editor_property("max_texture_size"), ok))
    else:
        log("TEX %s left alone (built=%dx%d)" % (a.get_name(), sx, sy))

log("changed=%d CAP=%d" % (changed, CAP))
log("SHRINK49 DONE")
