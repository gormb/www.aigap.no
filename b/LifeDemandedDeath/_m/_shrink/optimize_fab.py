"""Optimize all Fab content not yet optimized (headless, UnrealEditor-Cmd -run=pythonscript).

Same policy as the Kawasaki pack was given by hand:
  * every Texture2D larger than TEX_MAX is capped with max_texture_size = TEX_MAX (cook output shrinks; source untouched)
  * every StaticMesh above MESH_TRIS is decimated to MESH_TRIS triangles with Geometry Script quadric simplification and
    written back to the same asset (materials/sections preserved)
Originals are backed up in _shrink\backup_orig_fab. Nothing here deletes assets.
"""
import time
import unreal

ROOT = "/Game/Fab"
TEX_MAX = 256
MESH_TRIS = 60000


def log(msg):
    unreal.log("OPT: " + str(msg))


assets = sorted(unreal.EditorAssetLibrary.list_assets(ROOT, recursive=True, include_folder=False))
log("assets=%d" % len(assets))

asset_utils = unreal.GeometryScript_AssetUtils
simp = unreal.GeometryScript_MeshSimplification

tex_done = 0
tex_fail = 0
meshes_done = []
meshes_fail = []

for p in assets:
    a = unreal.EditorAssetLibrary.load_asset(p)
    if a is None:
        log("LOAD_FAIL %s" % p)
        continue
    cls = a.get_class().get_name()
    if cls == "Texture2D":
        try:
            sx, sy = a.blueprint_get_size_x(), a.blueprint_get_size_y()
            if max(sx, sy) <= TEX_MAX:
                continue
            before = a.get_editor_property("max_texture_size")
            a.set_editor_property("max_texture_size", TEX_MAX)
            ok = unreal.EditorAssetLibrary.save_asset(p, only_if_is_dirty=False)
            log("TEX %s built=%dx%d max %s->%s saved=%s" % (p.replace(ROOT + "/", ""), sx, sy, before, a.get_editor_property("max_texture_size"), ok))
            if ok:
                tex_done += 1
            else:
                tex_fail += 1
        except Exception as e:
            log("TEX_FAIL %s: %r" % (p, e))
            tex_fail += 1

for p in assets:
    a = unreal.EditorAssetLibrary.load_asset(p)
    if a is None or a.get_class().get_name() != "StaticMesh":
        continue
    name = p.replace(ROOT + "/", "")
    try:
        t0_tris = a.get_num_triangles(0)
        if t0_tris <= MESH_TRIS:
            continue
        log("MESH start %s tris=%d verts=%s" % (name, t0_tris, a.get_num_vertices(0)))
        dyn = unreal.DynamicMesh()
        read_lod = unreal.GeometryScriptMeshReadLOD()
        read_lod.set_editor_property("lod_index", 0)
        r = asset_utils.copy_mesh_from_static_mesh(a, dyn, unreal.GeometryScriptCopyMeshFromAssetOptions(), read_lod, None)
        dtris = dyn.get_triangle_count()
        log("  copy_from=%s dyn tris=%d verts=%d" % (r[1], dtris, dyn.get_vertex_count()))
        if dtris < 1000:
            raise RuntimeError("dynamic mesh copy empty")
        if dtris <= MESH_TRIS:
            log("  dynamic mesh already <= %d, decimating anyway not needed" % MESH_TRIS)
            continue
        ts = time.time()
        simp.apply_simplify_to_triangle_count(dyn, MESH_TRIS, unreal.GeometryScriptSimplifyMeshOptions(), None)
        log("  simplified in %.1fs -> dyn tris=%d verts=%d" % (time.time() - ts, dyn.get_triangle_count(), dyn.get_vertex_count()))
        write_lod = unreal.GeometryScriptMeshWriteLOD()
        write_lod.set_editor_property("lod_index", 0)
        w = asset_utils.copy_mesh_to_static_mesh(dyn, a, unreal.GeometryScriptCopyMeshToAssetOptions(), write_lod, True, None)
        tris = None
        for i in range(120):
            time.sleep(2)
            tris = a.get_num_triangles(0)
            if isinstance(tris, int) and tris <= MESH_TRIS + 1000:
                break
        log("  copy_to=%s rebuilt tris=%s verts=%s (waited %ds)" % (w[1], tris, a.get_num_vertices(0), (i + 1) * 2))
        if not (isinstance(tris, int) and tris <= MESH_TRIS + 1000):
            raise RuntimeError("mesh did not rebuild reduced: %s" % tris)
        ok = unreal.EditorAssetLibrary.save_asset(p, only_if_is_dirty=False)
        reloaded = unreal.EditorAssetLibrary.load_asset(p)
        mats = [str(m.get_editor_property("material_interface")).split("/")[-1].split(".")[0] for m in reloaded.get_editor_property("static_materials")]
        log("  saved=%s reloaded tris=%d verts=%s slots=%s" % (ok, reloaded.get_num_triangles(0), reloaded.get_num_vertices(0), ",".join(mats)))
        if ok:
            meshes_done.append((name, t0_tris, reloaded.get_num_triangles(0)))
        else:
            meshes_fail.append(name)
    except Exception as e:
        log("MESH_FAIL %s: %r" % (name, e))
        meshes_fail.append(name)

log("SUMMARY textures capped=%d failed=%d" % (tex_done, tex_fail))
for n, before, after in meshes_done:
    log("SUMMARY mesh %s: %d -> %d tris" % (n, before, after))
log("SUMMARY meshes failed=%d %s" % (len(meshes_fail), meshes_fail))
log("OPTIMIZE_FAB DONE")
