import unreal


def log(msg):
    unreal.log("FAB: " + str(msg))


assets = sorted(unreal.EditorAssetLibrary.list_assets("/Game/Fab", recursive=True, include_folder=False))
log("total assets=%d" % len(assets))
for p in assets:
    a = unreal.EditorAssetLibrary.load_asset(p)
    if a is None:
        log("LOAD_FAIL %s" % p)
        continue
    cls = a.get_class().get_name()
    rel = p.replace("/Game/Fab/", "")
    if cls == "StaticMesh":
        try:
            log("MESH|%s|tris=%d|verts=%s|lods=%d|slots=%d" % (rel, a.get_num_triangles(0), a.get_num_vertices(0), a.get_num_lods(), len(a.get_editor_property("static_materials"))))
        except Exception as e:
            log("MESH|%s|ERR %s" % (rel, e))
    elif cls == "Texture2D":
        try:
            log("TEX|%s|%dx%d|max=%s|comp=%s|lodgroup=%s" % (rel, a.blueprint_get_size_x(), a.blueprint_get_size_y(), a.get_editor_property("max_texture_size"), a.get_editor_property("compression_settings"), a.get_editor_property("lod_group")))
        except Exception as e:
            log("TEX|%s|ERR %s" % (rel, e))
    elif cls.startswith("Material"):
        pass
    elif cls == "SkeletalMesh":
        log("SKM|%s" % rel)
    else:
        log("OTHER|%s|%s" % (rel, cls))
log("AUDIT_FAB DONE")
