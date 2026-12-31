import unreal

def show(obj, name):
    names = [n for n in dir(obj) if not n.startswith("_")]
    unreal.log("SHRINK: === %s (%d) ===" % (name, len(names)))
    for n in names:
        unreal.log("SHRINK:   %s" % n)

for nm in ("StaticMeshEditorSubsystem", "EditorStaticMeshLibrary", "MeshReductionSettings"):
    if hasattr(unreal, nm):
        show(getattr(unreal, nm), nm)
    else:
        unreal.log("SHRINK: %s NOT FOUND" % nm)

hits = [n for n in dir(unreal) if any(k in n.lower() for k in ("reduc", "simplif", "geometryscriptlibrary_mesh", "create_new_static_mesh", "copy_mesh_to_static"))]
unreal.log("SHRINK: === dir(unreal) hits (%d) ===" % len(hits))
for n in hits:
    unreal.log("SHRINK:   %s" % n)

for cls in ("StaticMesh",):
    a = unreal.EditorAssetLibrary.load_asset("/Game/Fab/Kawasaki_ZX10-R/Bike556k")
    names = [n for n in dir(a) if not n.startswith("_") and any(k in n.lower() for k in ("lod", "reduc", "nanite", "triangle", "vertex", "build", "material", "bound", "collision", "distance"))]
    unreal.log("SHRINK: === StaticMesh relevant attrs (%d) ===" % len(names))
    for n in names:
        unreal.log("SHRINK:   %s" % n)
    for prop in ("lod_settings", "auto_compute_lod_screen_sizes", "lod_for_collision", "min_lod", "max_lod", "num_lods"):
        try:
            unreal.log("SHRINK:   prop %s = %r" % (prop, a.get_editor_property(prop)))
        except Exception as e:
            unreal.log("SHRINK:   prop %s ERR %s" % (prop, str(e)[:120]))

unreal.log("SHRINK: INTROSPECT DONE")
