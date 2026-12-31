import time
import unreal

MESH_PATH = "/Game/Fab/Kawasaki_ZX10-R/Bike556k"
PERCENT = 0.05


def log(msg):
    unreal.log("SHRINK: " + str(msg))


mesh = unreal.EditorAssetLibrary.load_asset(MESH_PATH)
log("loaded tris=%d verts=%s" % (mesh.get_num_triangles(0), mesh.get_num_vertices(0)))

try:
    src = mesh.get_editor_property("source_models")
    log("source_models type=%s len=%s" % (type(src), len(src)))
    m0 = src[0]
    log("source model type=%s" % type(m0))
    rs = m0.get_editor_property("reduction_settings")
    log("rs before percent=%s term=%s" % (rs.get_editor_property("percent_triangles"), rs.get_editor_property("termination_criterion")))
    rs.set_editor_property("percent_triangles", PERCENT)
    m0.set_editor_property("reduction_settings", rs)
    src[0] = m0
    mesh.set_editor_property("source_models", src)
    log("source_models assigned")
except Exception as e:
    log("source_models edit failed: %r" % e)

last = None
for i in range(120):
    time.sleep(2)
    tris = mesh.get_num_triangles(0)
    verts = mesh.get_num_vertices(0)
    if (tris, verts) != last:
        log("poll %d: tris=%s verts=%s" % (i, tris, verts))
        last = (tris, verts)
    if isinstance(tris, int) and tris < 200000:
        log("REDUCED after ~%ds" % (i * 2))
        break

try:
    src = mesh.get_editor_property("source_models")
    rs = src[0].get_editor_property("reduction_settings")
    log("final percent=%s tris=%s" % (rs.get_editor_property("percent_triangles"), mesh.get_num_triangles(0)))
except Exception as e:
    log("final read err %r" % e)
log("TEST2 DONE")
