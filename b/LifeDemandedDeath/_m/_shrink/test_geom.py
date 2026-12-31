import time
import unreal

MESH_PATH = "/Game/Fab/Kawasaki_ZX10-R/Bike556k"
TARGET_TRIS = 60000


def log(msg):
    unreal.log("SHRINK: " + str(msg))


mesh = unreal.EditorAssetLibrary.load_asset(MESH_PATH)
log("loaded tris=%d verts=%s" % (mesh.get_num_triangles(0), mesh.get_num_vertices(0)))

dyn = unreal.DynamicMesh()
log("DynamicMesh methods: %s" % ", ".join([n for n in dir(dyn) if "tri" in n.lower() or "vertex" in n.lower()][:12]))

asset_utils = unreal.GeometryScript_AssetUtils
simp = unreal.GeometryScript_MeshSimplification

read_opts = unreal.GeometryScriptCopyMeshFromAssetOptions()
log("calling copy_mesh_from_static_mesh")
try:
    read_lod = unreal.GeometryScriptMeshReadLOD()
    read_lod.set_editor_property("lod_index", 0)
    res = asset_utils.copy_mesh_from_static_mesh(mesh, dyn, read_opts, read_lod, None)
    log("copy_from result=%r" % (res,))
except Exception as e:
    log("copy_from exception: %r" % e)

try:
    log("dyn tris before=%s verts=%s" % (dyn.get_triangle_count(), dyn.get_vertex_count()))
except Exception as e:
    log("dyn count err %r" % e)

try:
    opts = unreal.GeometryScriptSimplifyMeshOptions()
    log("calling apply_simplify_to_triangle_count target=%d" % TARGET_TRIS)
    t0 = time.time()
    simp.apply_simplify_to_triangle_count(dyn, TARGET_TRIS, opts, None)
    log("simplify took %.1fs" % (time.time() - t0))
    log("dyn tris after=%s verts=%s" % (dyn.get_triangle_count(), dyn.get_vertex_count()))
except Exception as e:
    log("simplify exception: %r" % e)

try:
    write_opts = unreal.GeometryScriptCopyMeshToAssetOptions()
    write_lod = unreal.GeometryScriptMeshWriteLOD()
    write_lod.set_editor_property("lod_index", 0)
    res = asset_utils.copy_mesh_to_static_mesh(dyn, mesh, write_opts, write_lod, True, None)
    log("copy_to result=%r" % (res,))
except Exception as e:
    log("copy_to exception: %r" % e)

last = None
for i in range(60):
    time.sleep(2)
    tris = mesh.get_num_triangles(0)
    verts = mesh.get_num_vertices(0)
    if (tris, verts) != last:
        log("poll %d: mesh tris=%s verts=%s" % (i, tris, verts))
        last = (tris, verts)
    if isinstance(tris, int) and tris < 100000:
        break
log("TEST3 DONE")
