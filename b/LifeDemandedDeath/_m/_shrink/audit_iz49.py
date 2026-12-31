import unreal

ROOT = "/Game/Fab/IZ-49__clean____lowpoly/iz_49_clean_lowpoly"
MESH = ROOT + "/StaticMeshes/iz_49_clean_lowpoly"


def log(msg):
    unreal.log("AUDIT: " + str(msg))


def safe(label, fn):
    try:
        return fn()
    except Exception as e:
        return "ERR(%s)" % str(e)[:160]


assets = unreal.EditorAssetLibrary.list_assets(ROOT, recursive=True, include_folder=False)
log("asset_count=%d" % len(assets))
for p in sorted(assets):
    log("ASSET %s" % p)

# ---------------- textures ----------------
for p in sorted(assets):
    a = unreal.EditorAssetLibrary.load_asset(p)
    if a is None:
        log("LOAD_FAIL %s" % p)
        continue
    cls = a.get_class().get_name()
    if cls == "Texture2D":
        log("TEX %s size=%sx%s max_tex=%s comp=%s lodgroup=%s srgb=%s never_stream=%s mips_gen=%s power_of_two=%s" % (
            a.get_name(),
            safe("sx", lambda: a.blueprint_get_size_x()),
            safe("sy", lambda: a.blueprint_get_size_y()),
            safe("mx", lambda: a.get_editor_property("max_texture_size")),
            safe("cm", lambda: a.get_editor_property("compression_settings")),
            safe("lg", lambda: a.get_editor_property("lod_group")),
            safe("sr", lambda: a.get_editor_property("srgb")),
            safe("ns", lambda: a.get_editor_property("never_stream")),
            safe("mg", lambda: a.get_editor_property("mip_gen_settings")),
            safe("p2", lambda: a.get_editor_property("power_of_two_mode")),
        ))
        log("TEX %s imported_size=%s source_file=%s asset_import_data=%s" % (
            a.get_name(),
            safe("is", lambda: a.get_editor_property("imported_size")),
            safe("sf", lambda: a.get_editor_property("source_file")),
            safe("ai", lambda: a.get_editor_property("asset_import_data")),
        ))

# ---------------- materials ----------------
mel = getattr(unreal, "MaterialEditingLibrary", None)
for p in sorted(assets):
    a = unreal.EditorAssetLibrary.load_asset(p)
    if a is None:
        continue
    cls = a.get_class().get_name()
    if cls in ("Material", "MaterialInstanceConstant"):
        log("MAT %s class=%s parent=%s blend=%s two_sided=%s" % (
            a.get_name(), cls,
            safe("par", lambda: a.get_editor_property("parent")),
            safe("bl", lambda: a.get_editor_property("blend_mode")),
            safe("ts", lambda: a.get_editor_property("two_sided")),
        ))
        if mel is not None and cls == "Material":
            tex = safe("ut", lambda: [str(t) for t in mel.get_used_textures(a)])
            log("MAT %s used_textures=%s" % (a.get_name(), tex))
            n = safe("np", lambda: mel.get_num_material_expressions(a))
            log("MAT %s expressions=%s" % (a.get_name(), n))
            for tp in ("BaseColor", "Normal", "Roughness", "Metallic", "Specular", "AmbientOcclusion", "EmissiveColor", "Opacity"):
                try:
                    node = mel.get_material_property_input_node(a, getattr(unreal.MaterialProperty, "MP_" + tp.upper()))
                    if node is not None:
                        log("MAT %s -> %s driven by %s" % (a.get_name(), tp, node.get_class().get_name()))
                except Exception:
                    pass
        if mel is not None and cls == "MaterialInstanceConstant":
            for tp in ("BaseColor", "Normal", "Roughness", "Metallic", "Specular", "AmbientOcclusion", "EmissiveColor"):
                try:
                    t = mel.get_material_instance_texture_parameter_value(a, tp)
                    if t is not None:
                        log("MAT %s param %s = %s" % (a.get_name(), tp, t.get_path_name()))
                except Exception:
                    pass

# ---------------- static mesh ----------------
mesh = unreal.EditorAssetLibrary.load_asset(MESH)
if mesh is None:
    log("MESH LOAD FAIL")
else:
    log("MESH %s class=%s" % (mesh.get_name(), mesh.get_class().get_name()))
    lods = safe("lods", lambda: mesh.get_num_lods())
    log("MESH num_lods=%s" % lods)
    if isinstance(lods, int):
        for i in range(lods):
            log("MESH lod%d tris=%s verts=%s sections=%s screen_size=%s" % (
                i,
                safe("t", lambda: mesh.get_num_triangles(i)),
                safe("v", lambda: mesh.get_num_vertices(i)),
                safe("s", lambda: len(mesh.get_editor_property("lod_settings") if i == 0 else [])),
                safe("ss", lambda: mesh.get_lod_screen_size(i)),
            ))
    log("MESH num_uv_channels=%s has_vertex_colors=%s lod_for_collision=%s" % (
        safe("uv", lambda: unreal.EditorStaticMeshLibrary.get_num_uv_channels(mesh, 0)),
        safe("vc", lambda: mesh.has_vertex_colors(0)),
        safe("lfc", lambda: mesh.get_editor_property("lod_for_collision")),
    ))
    ns = safe("ns", lambda: mesh.get_editor_property("nanite_settings"))
    log("MESH nanite_enabled=%s nanite_tris=%s nanite_verts=%s valid_nanite=%s" % (
        safe("ne", lambda: ns.get_editor_property("enabled")),
        safe("nt", lambda: mesh.get_num_nanite_triangles()),
        safe("nv", lambda: mesh.get_num_nanite_vertices()),
        safe("vn", lambda: mesh.has_valid_nanite_data()),
    ))
    log("MESH simple_collision_count=%s collision_complexity=%s allow_cpu_access=%s" % (
        safe("scc", lambda: unreal.EditorStaticMeshLibrary.get_simple_collision_count(mesh)),
        safe("cc", lambda: unreal.EditorStaticMeshLibrary.get_collision_complexity(mesh)),
        safe("ac", lambda: mesh.get_editor_property("allow_cpu_access")),
    ))
    mats = mesh.get_editor_property("static_materials")
    log("MESH material_slots=%d" % len(mats))
    for i, m in enumerate(mats):
        log("MESH slot[%d] name=%s material=%s" % (
            i,
            safe("sn", lambda: m.get_editor_property("material_slot_name")),
            safe("mi", lambda: m.get_editor_property("material_interface")),
        ))
    try:
        bb = mesh.get_editor_property("extended_bounds")
        log("MESH extended_bounds=%s" % bb)
    except Exception as e:
        log("MESH bounds err %s" % str(e)[:100])
    for ls in ("lod_settings"):
        try:
            ls_ = mesh.get_editor_property("lod_settings" if False else "lod_group")
        except Exception:
            pass

# ---------------- references ----------------
try:
    refs = unreal.EditorAssetLibrary.find_package_referencers_for_asset(MESH, load_assets_to_confirm=True)
    log("MESH referencers=%s" % [str(r) for r in refs])
except Exception as e:
    log("MESH referencers err %s" % str(e)[:160])

ar = unreal.AssetRegistryHelpers.get_asset_registry()
try:
    deps = ar.get_dependencies(unreal.Name(MESH), unreal.AssetRegistryDependencyOptions(include_soft_package_references=True, include_hard_package_references=True, include_searchable_names=False, include_soft_management_references=False, include_hard_management_references=False))
    log("MESH assetregistry_deps=%s" % [str(d) for d in deps])
except Exception as e:
    log("MESH deps err %s" % str(e)[:160])

try:
    filt = unreal.ARFilter(class_paths=[unreal.TopLevelAssetPath("/Script/Engine", "World")], recursive_paths=True)
    for a in ar.get_assets(filt):
        log("MAP %s" % a.package_name)
except Exception as e:
    log("map list err %s" % str(e)[:160])

log("AUDIT DONE")
