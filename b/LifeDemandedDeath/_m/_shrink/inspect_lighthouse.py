import unreal

ROOT = "/Game/Fab/Lighthouse"


def log(msg):
    unreal.log("LHL: " + str(msg))


assets = unreal.EditorAssetLibrary.list_assets(ROOT, recursive=True, include_folder=False)
log("assets=%d" % len(assets))
for p in sorted(assets):
    a = unreal.EditorAssetLibrary.load_asset(p)
    if a is None:
        log("LOAD_FAIL %s" % p)
        continue
    cls = a.get_class().get_name()
    if cls == "StaticMesh":
        log("MESH %s tris=%d verts=%s lods=%d" % (p, a.get_num_triangles(0), a.get_num_vertices(0), a.get_num_lods()))
        for m in a.get_editor_property("static_materials"):
            log("  slot=%s mat=%s" % (m.get_editor_property("material_slot_name"), m.get_editor_property("material_interface")))
    elif cls == "Texture2D":
        try:
            log("TEX %s %dx%d max=%s" % (p.split("/")[-1], a.blueprint_get_size_x(), a.blueprint_get_size_y(), a.get_editor_property("max_texture_size")))
        except Exception as e:
            log("TEX %s ?" % p.split("/")[-1])
log("INSPECT_LH DONE")
