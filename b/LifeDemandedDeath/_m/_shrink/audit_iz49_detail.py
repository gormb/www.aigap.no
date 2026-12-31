import unreal

ROOT = "/Game/Fab/IZ-49__clean____lowpoly/iz_49_clean_lowpoly"
MESH = ROOT + "/StaticMeshes/iz_49_clean_lowpoly"


def log(msg):
    unreal.log("AUDIT2: " + str(msg))


def safe(label, fn):
    try:
        return fn()
    except Exception as e:
        return "ERR(%s)" % str(e)[:140]


ar = unreal.AssetRegistryHelpers.get_asset_registry()
assets = sorted(unreal.EditorAssetLibrary.list_assets(ROOT, recursive=True, include_folder=False))

# text -> referencers
for p in assets:
    a = unreal.EditorAssetLibrary.load_asset(p)
    if a is None:
        continue
    if a.get_class().get_name() == "Texture2D":
        pkg = str(p).split(".")[0]
        refs = safe("r", lambda: [str(x) for x in ar.get_referencers(unreal.Name(pkg), unreal.AssetRegistryDependencyOptions(include_soft_package_references=True, include_hard_package_references=True, include_searchable_names=False, include_soft_management_references=False, include_hard_management_references=False))])
        log("TEXREF %s -> %s" % (a.get_name(), refs))

# material -> textures
mel = getattr(unreal, "MaterialEditingLibrary", None)
for p in assets:
    a = unreal.EditorAssetLibrary.load_asset(p)
    if a is None:
        continue
    if a.get_class().get_name() == "MaterialInstanceConstant":
        log("MI %s" % a.get_name())
        if mel is not None:
            ut = safe("ut", lambda: [str(t.get_path_name()) for t in mel.get_used_textures(a)])
            log("MI %s get_used_textures=%s" % (a.get_name(), ut))
            for nm in ("get_texture_parameter_names", "get_material_instance_texture_parameter_value", "get_vector_parameter_names", "get_scalar_parameter_names"):
                log("MI %s has %s=%s" % (a.get_name(), nm, hasattr(mel, nm)))
            bp = safe("bp", lambda: a.get_editor_property("texture_parameter_values"))
            log("MI %s texture_parameter_values=%s" % (a.get_name(), bp))
        try:
            par = a.get_editor_property("parent")
            log("MI %s parent=%s" % (a.get_name(), par.get_path_name() if par else None))
        except Exception as e:
            log("MI parent err %s" % str(e)[:100])

# mesh sections / uv
mesh = unreal.EditorAssetLibrary.load_asset(MESH)
names = [n for n in dir(mesh) if not n.startswith("_") and any(k in n.lower() for k in ("section", "material", "lod", "screen", "uv", "vertex", "triangle", "bounds"))]
log("MESH attr hits: %s" % ", ".join(names))
for call in ("get_num_sections", "get_num_uv_channels", "get_num_triangles", "get_num_vertices", "get_lod_screen_size", "get_bounds"):
    try:
        if call == "get_num_sections":
            log("MESH get_num_sections(0)=%s" % mesh.get_num_sections(0))
        elif call == "get_lod_screen_size":
            log("MESH get_lod_screen_size(0)=%s" % mesh.get_lod_screen_size(0))
        elif call == "get_num_uv_channels":
            log("MESH get_num_uv_channels(0)=%s" % mesh.get_num_uv_channels(0))
        elif call == "get_bounds":
            log("MESH get_bounds=%s" % mesh.get_bounds())
    except Exception as e:
        log("MESH %s -> %s" % (call, str(e)[:140]))
log("MESH has_vertex_colors=%s" % safe("vc", lambda: unreal.EditorStaticMeshLibrary.has_vertex_colors(mesh)))
log("MESH num_uv_channels lib=%s" % safe("uv", lambda: unreal.EditorStaticMeshLibrary.get_num_uv_channels(mesh, 0)))
sub = safe("sub", lambda: unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem))
for i in range(8):
    log("MESH lod_material_slot[%d]=%s" % (i, safe("s", lambda: sub.get_lod_material_slot(mesh, 0, i) if sub else None)))
log("MESH collision_complexity=%s" % safe("cc", lambda: sub.get_collision_complexity(mesh) if sub else None))
log("AUDIT2 DONE")
