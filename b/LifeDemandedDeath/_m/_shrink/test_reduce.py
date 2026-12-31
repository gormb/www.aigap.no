import time
import unreal

MESH_PATH = "/Game/Fab/Kawasaki_ZX10-R/Bike556k"
PERCENT = 0.05


def log(msg):
    unreal.log("SHRINK: " + str(msg))


mesh = unreal.EditorAssetLibrary.load_asset(MESH_PATH)
log("loaded tris=%d verts=%s" % (mesh.get_num_triangles(0), mesh.get_num_vertices(0)))

sub = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
if sub is None:
    log("NO StaticMeshEditorSubsystem")
rs = sub.get_lod_reduction_settings(mesh, 0)
rs.set_editor_property("percent_triangles", PERCENT)
log("calling set_lod_reduction_settings percent=%s" % PERCENT)
try:
    sub.set_lod_reduction_settings(mesh, 0, rs)
except Exception as e:
    log("subsystem setter exception: %s" % e)

last = None
for i in range(90):
    time.sleep(2)
    try:
        tris = mesh.get_num_triangles(0)
        verts = mesh.get_num_vertices(0)
    except Exception as e:
        tris = "err:%s" % e
        verts = "?"
    if (tris, verts) != last:
        log("poll %d: tris=%s verts=%s" % (i, tris, verts))
        last = (tris, verts)
    if isinstance(tris, int) and tris < 200000:
        log("REDUCED after %ds" % (i * 2))
        break

rs2 = sub.get_lod_reduction_settings(mesh, 0)
log("final percent_triangles=%s tris=%s" % (rs2.get_editor_property("percent_triangles"), mesh.get_num_triangles(0)))
log("TEST DONE")
