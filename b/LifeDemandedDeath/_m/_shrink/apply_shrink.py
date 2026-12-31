import os
import time
import unreal

ROOT = "/Game/Fab/Kawasaki_ZX10-R"
TEX_MAX = 256
TARGET_TRIS = 60000
CONTENT = r"C:\doc\LifeDemandDeath\Content\Fab\Kawasaki_ZX10-R"


def log(msg):
    unreal.log("SHRINK: " + str(msg))


def fsize(name):
    try:
        return "%.2fMB" % (os.path.getsize(os.path.join(CONTENT, name)) / (1024.0 * 1024.0))
    except Exception as e:
        return "err:%s" % e


def tex_size(tex):
    try:
        return "%dx%d" % (tex.blueprint_get_size_x(), tex.blueprint_get_size_y())
    except Exception as e:
        return "err:%s" % e


assets = sorted(unreal.EditorAssetLibrary.list_assets(ROOT, recursive=True, include_folder=False))
log("assets=%d" % len(assets))

# ---------------- textures ----------------
for p in assets:
    a = unreal.EditorAssetLibrary.load_asset(p)
    if a is None:
        log("LOAD_FAIL %s" % p)
        continue
    if a.get_class().get_name() != "Texture2D":
        continue
    fname = os.path.basename(p) + ".uasset"
    before_src = tex_size(a)
    before_max = a.get_editor_property("max_texture_size")
    before_file = fsize(fname)
    if max(a.blueprint_get_size_x(), a.blueprint_get_size_y()) > TEX_MAX or before_max != TEX_MAX:
        a.set_editor_property("max_texture_size", TEX_MAX)
        ok = unreal.EditorAssetLibrary.save_asset(p, only_if_is_dirty=False)
        log("TEX %s src %s max %s->%s file %s->%s saved=%s" % (
            a.get_name(), before_src, before_max, a.get_editor_property("max_texture_size"),
            before_file, fsize(fname), ok))

# ---------------- static mesh ----------------
MESH_PATH = ROOT + "/Bike556k"
mesh = unreal.EditorAssetLibrary.load_asset(MESH_PATH)
log("MESH before: tris=%d verts=%s lods=%d file=%s" % (
    mesh.get_num_triangles(0), mesh.get_num_vertices(0), mesh.get_num_lods(), fsize("Bike556k.uasset")))

asset_utils = unreal.GeometryScript_AssetUtils
simp = unreal.GeometryScript_MeshSimplification

dyn = unreal.DynamicMesh()
read_lod = unreal.GeometryScriptMeshReadLOD()
read_lod.set_editor_property("lod_index", 0)
read_opts = unreal.GeometryScriptCopyMeshFromAssetOptions()
r = asset_utils.copy_mesh_from_static_mesh(mesh, dyn, read_opts, read_lod, None)
log("copy_from outcome=%s dyn tris=%d verts=%d" % (r[1], dyn.get_triangle_count(), dyn.get_vertex_count()))
if dyn.get_triangle_count() < 100000:
    log("ABORT: dynamic mesh copy looks wrong (%d tris)" % dyn.get_triangle_count())
    raise RuntimeError("copy_mesh_from_static_mesh failed")

t0 = time.time()
simp_opts = unreal.GeometryScriptSimplifyMeshOptions()
simp.apply_simplify_to_triangle_count(dyn, TARGET_TRIS, simp_opts, None)
log("simplified in %.1fs: dyn tris=%d verts=%d" % (time.time() - t0, dyn.get_triangle_count(), dyn.get_vertex_count()))

write_lod = unreal.GeometryScriptMeshWriteLOD()
write_lod.set_editor_property("lod_index", 0)
write_opts = unreal.GeometryScriptCopyMeshToAssetOptions()
w = asset_utils.copy_mesh_to_static_mesh(dyn, mesh, write_opts, write_lod, True, None)
log("copy_to outcome=%s" % (w[1],))

tris = None
for i in range(60):
    time.sleep(2)
    tris = mesh.get_num_triangles(0)
    if isinstance(tris, int) and tris < 200000:
        break
log("mesh in memory after rebuild: tris=%s verts=%s (waited %ds)" % (tris, mesh.get_num_vertices(0), (i + 1) * 2))
if not (isinstance(tris, int) and tris < 200000):
    log("ABORT: mesh did not rebuild to reduced size")
    raise RuntimeError("mesh rebuild not reduced")

ok = unreal.EditorAssetLibrary.save_asset(MESH_PATH, only_if_is_dirty=False)
log("MESH saved=%s file=%s" % (ok, fsize("Bike556k.uasset")))

mesh2 = unreal.EditorAssetLibrary.load_asset(MESH_PATH)
log("MESH reloaded: tris=%d verts=%s lods=%d" % (mesh2.get_num_triangles(0), mesh2.get_num_vertices(0), mesh2.get_num_lods()))
mats = mesh2.get_editor_property("static_materials")
for m in mats:
    log("MESH matslot=%s mat=%s" % (m.get_editor_property("material_slot_name"), m.get_editor_property("material_interface")))
log("APPLY_SHRINK DONE")
