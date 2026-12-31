import unreal

ROOT = "/Game/Fab/Kawasaki_ZX10-R"
TEX_MAX = 256          # 4096 -> 256 (1/256 of the pixels)
MESH_PERCENT = 0.05    # 1,200,480 tris -> ~60k tris


def log(msg):
    unreal.log("SHRINK: " + str(msg))


def size_of(tex):
    try:
        return "%dx%d" % (tex.blueprint_get_size_x(), tex.blueprint_get_size_y())
    except Exception as e:
        return "err:%s" % e


assets = unreal.EditorAssetLibrary.list_assets(ROOT, recursive=True, include_folder=False)
log("assets=%d" % len(assets))

textures = []
for p in assets:
    a = unreal.EditorAssetLibrary.load_asset(p)
    if a is None:
        log("FAILED TO LOAD %s" % p)
        continue
    cls = a.get_class().get_name()
    if cls == "Texture2D":
        before_size = size_of(a)
        before_max = a.get_editor_property("max_texture_size")
        # only shrink the big ones; leave the tiny 512 helper texture alone
        if a.blueprint_get_size_x() > TEX_MAX:
            a.set_editor_property("max_texture_size", TEX_MAX)
            ok = unreal.EditorAssetLibrary.save_asset(p, only_if_is_dirty=False)
            log("TEX %s max %s->%s built %s->%s saved=%s" % (
                a.get_name(), before_max, a.get_editor_property("max_texture_size"),
                before_size, size_of(a), ok))
            textures.append(p)
        else:
            log("TEX %s left alone (%s)" % (a.get_name(), before_size))

# --- static mesh ---
mesh_path = ROOT + "/Bike556k"
mesh = unreal.EditorAssetLibrary.load_asset(mesh_path)
log("MESH %s lods=%d tris_before=%d verts_before=%s" % (
    mesh.get_name(), mesh.get_num_lods(), mesh.get_num_triangles(0), mesh.get_num_vertices(0)))

lib = unreal.EditorStaticMeshLibrary
rs = lib.get_lod_reduction_settings(mesh, 0)
try:
    log("MESH reduction before: percent_triangles=%s termination=%s max_deviation=%s welding=%s recalc_normals=%s" % (
        rs.get_editor_property("percent_triangles"),
        rs.get_editor_property("termination_criterion"),
        rs.get_editor_property("max_deviation"),
        rs.get_editor_property("welding_threshold"),
        rs.get_editor_property("recalculate_normals")))
except Exception as e:
    log("MESH reduction print err %s" % e)

rs.set_editor_property("percent_triangles", MESH_PERCENT)
lib.set_lod_reduction_settings(mesh, 0, rs)

log("MESH tris_after=%d verts_after=%s lods=%d" % (
    mesh.get_num_triangles(0), mesh.get_num_vertices(0), mesh.get_num_lods()))
saved = unreal.EditorAssetLibrary.save_asset(mesh_path, only_if_is_dirty=False)
log("MESH saved=%s" % saved)

# confirm what is now in the asset on disk
mesh2 = unreal.EditorAssetLibrary.load_asset(mesh_path)
log("MESH reloaded tris=%d verts=%s" % (mesh2.get_num_triangles(0), mesh2.get_num_vertices(0)))
rs2 = lib.get_lod_reduction_settings(mesh2, 0)
log("MESH reduction after: percent_triangles=%s" % rs2.get_editor_property("percent_triangles"))
log("SHRINK DONE")
