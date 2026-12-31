import unreal


def log(msg):
    unreal.log("SHRINK: " + str(msg))


BASE = set(["cast", "get_class", "get_default_object", "static_class", "call_method", "get_editor_property",
            "set_editor_property", "get_fname", "get_full_name", "get_name", "get_outer", "get_outermost",
            "get_package", "get_path_name", "get_typed_outer", "rename", "modify", "is_package_external",
            "edit_property", "modify_property", "acquire_editor_element_handle", "get_world", "set_editor_properties"])

for libname in ("GeometryScript_MeshSimplification", "GeometryScript_NewAssetUtils", "GeometryScript_AssetUtils",
                "GeometryScript_EditorDynamicMeshUtil", "GeometryScript_MeshEdits", "GeometryScript_MeshModeling"):
    lib = getattr(unreal, libname)
    log("=== %s ===" % libname)
    for n in sorted(dir(lib)):
        if n.startswith("_") or n in BASE:
            continue
        doc = ""
        try:
            doc = (getattr(lib, n).__doc__ or "").strip().splitlines()
            # find signature line
            sig = ""
            for d in doc:
                if n + "(" in d:
                    sig = d.strip()
                    break
            doc = sig if sig else (doc[0][:200] if doc else "")
        except Exception as e:
            doc = "(doc err %s)" % e
        log("  %s :: %s" % (n, doc[:260]))
log("INTROSPECT3 DONE")
