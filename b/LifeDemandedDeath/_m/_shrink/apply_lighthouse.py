import os
import time
import unreal

MESH_PATH = "/Game/Fab/Lighthouse/Lighthouse"
CONTENT = r"C:\doc\LifeDemandDeath\Content\Fab\Lighthouse"
TARGET_TRIS = 75000  # 155,198 -> ~75k (about 48%): cooked 12.31 MB -> should land ~6-7 MB, well under the 10 MB pak limit


def log(msg):
    unreal.log("LHL: " + str(msg))


def fsize(name):
    try:
        return "%.2fMB" % (os.path.getsize(os.path.join(CONTENT, name)) / (1024.0 * 1024.0))
    except Exception as e:
        return "err:%s" % e


mesh = unreal.EditorAssetLibrary.load_asset(MESH_PATH)
log("before: tris=%d verts=%s lods=%d file=%s" % (mesh.get_num_triangles(0), mesh.get_num_vertices(0), mesh.get_num_lods(), fsize("Lighthouse.uasset")))

asset_utils = unreal.GeometryScript_AssetUtils
simp = unreal.GeometryScript_MeshSimplification

dyn = unreal.DynamicMesh()
read_lod = unreal.GeometryScriptMeshReadLOD()
read_lod.set_editor_property("lod_index", 0)
read_opts = unreal.GeometryScriptCopyMeshFromAssetOptions()
r = asset_utils.copy_mesh_from_static_mesh(mesh, dyn, read_opts, read_lod, None)
log("copy_from outcome=%s dyn tris=%d verts=%d" % (r[1], dyn.get_triangle_count(), dyn.get_vertex_count()))
if dyn.get_triangle_count() < 1000:
    log("ABORT: dynamic mesh copy looks wrong")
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
    if isinstance(tris, int) and tris <= TARGET_TRIS + 1000:
        break
log("in memory after rebuild: tris=%s verts=%s (waited %ds)" % (tris, mesh.get_num_vertices(0), (i + 1) * 2))
if not (isinstance(tris, int) and tris <= TARGET_TRIS + 1000):
    log("ABORT: mesh did not rebuild to reduced size")
    raise RuntimeError("mesh rebuild not reduced")

ok = unreal.EditorAssetLibrary.save_asset(MESH_PATH, only_if_is_dirty=False)
log("saved=%s file=%s" % (ok, fsize("Lighthouse.uasset")))

mesh2 = unreal.EditorAssetLibrary.load_asset(MESH_PATH)
log("reloaded: tris=%d verts=%s lods=%d" % (mesh2.get_num_triangles(0), mesh2.get_num_vertices(0), mesh2.get_num_lods()))
for m in mesh2.get_editor_property("static_materials"):
    log("  slot=%s mat=%s" % (m.get_editor_property("material_slot_name"), m.get_editor_property("material_interface")))
log("APPLY_LIGHTHOUSE DONE")
