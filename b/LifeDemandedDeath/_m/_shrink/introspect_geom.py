import unreal


def log(msg):
    unreal.log("SHRINK: " + str(msg))


libs = [n for n in dir(unreal) if "GeometryScript" in n]
log("GeometryScript symbols: %d" % len(libs))
for n in libs:
    if "Library" in n or "Functions" in n or "Options" in n and ("Simplify" in n or "CopyMesh" in n or "StaticMesh" in n):
        log("SYM %s" % n)

for libname in ("GeometryScriptLibrary_MeshSimplifyFunctions",
                "GeometryScriptLibrary_StaticMeshFunctions",
                "GeometryScriptLibrary_CreateNewAssetFunctions"):
    if hasattr(unreal, libname):
        lib = getattr(unreal, libname)
        fns = [n for n in dir(lib) if not n.startswith("_")]
        log("=== %s ===" % libname)
        for n in fns:
            if n in ("cast", "get_class", "get_default_object", "static_class", "call_method", "get_editor_property", "set_editor_property", "get_fname", "get_full_name", "get_name", "get_outer", "get_outermost", "get_package", "get_path_name", "get_typed_outer", "rename", "modify", "is_package_external", "edit_property", "modify_property", "acquire_editor_element_handle", "get_world", "set_editor_properties"):
                continue
            log("  %s" % n)
    else:
        log("MISSING %s" % libname)

for oname in ("GeometryScriptSimplifyMeshOptions", "GeometryScriptCopyMeshFromAssetOptions", "GeometryScriptCopyMeshToAssetOptions", "GeometryScriptMeshWriteLOD", "GeometryScriptMeshReadLOD"):
    if hasattr(unreal, oname):
        o = getattr(unreal, oname)
        log("=== OPTIONS %s ===" % oname)
        log("  " + ", ".join([n for n in dir(o) if not n.startswith("_") and n not in ("cast", "get_class", "get_default_object", "static_class", "call_method", "get_editor_property", "set_editor_property", "get_fname", "get_full_name", "get_name", "get_outer", "get_outermost", "get_package", "get_path_name", "get_typed_outer", "rename", "modify", "is_package_external", "edit_property", "modify_property", "get_world")]))
    else:
        log("MISSING OPTIONS %s" % oname)
log("INTROSPECT2 DONE")
