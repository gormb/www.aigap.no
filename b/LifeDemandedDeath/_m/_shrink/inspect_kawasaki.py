import unreal

ROOT = "/Game/Fab/Kawasaki_ZX10-R"

assets = unreal.EditorAssetLibrary.list_assets(ROOT, recursive=True, include_folder=False)
unreal.log("SHRINK: %d assets under %s" % (len(assets), ROOT))

for path in assets:
    asset = unreal.EditorAssetLibrary.load_asset(path)
    cls = asset.get_class().get_name() if asset else "None"
    unreal.log("SHRINK: ASSET %s class=%s" % (path, cls))
    if cls == "StaticMesh":
        try:
            lods = asset.get_num_lods()
            unreal.log("SHRINK:   lods=%d" % lods)
            for i in range(lods):
                tris = asset.get_num_triangles(i)
                verts = asset.get_num_vertices(i)
                unreal.log("SHRINK:   lod%d tris=%d verts=%d" % (i, tris, verts))
                try:
                    unreal.log("SHRINK:   lod%d screen_size=%s" % (i, asset.get_lod_screen_size(i)))
                except Exception as e:
                    unreal.log("SHRINK:   (screen size err %s)" % e)
            ns = asset.get_editor_property("nanite_settings")
            unreal.log("SHRINK:   nanite_enabled=%s" % ns.get_editor_property("enabled"))
            unreal.log("SHRINK:   auto_compute_lod=%s" % asset.get_editor_property("auto_compute_lod_screen_sizes"))
            mats = asset.get_editor_property("static_materials")
            for m in mats:
                unreal.log("SHRINK:   matslot=%s mat=%s" % (m.get_editor_property("material_slot_name"), m.get_editor_property("material_interface")))
        except Exception as e:
            unreal.log("SHRINK:   mesh inspect error: %s" % e)
    elif cls in ("Texture2D", "TextureRenderTarget2D"):
        try:
            unreal.log("SHRINK:   max_texture_size=%s compression=%s lod_group=%s srgb=%s never_stream=%s" % (
                asset.get_editor_property("max_texture_size"),
                asset.get_editor_property("compression_settings"),
                asset.get_editor_property("lod_group"),
                asset.get_editor_property("srgb"),
                asset.get_editor_property("never_stream")))
            try:
                unreal.log("SHRINK:   virtual_texture_streaming=%s" % asset.get_editor_property("virtual_texture_streaming"))
            except Exception as e:
                pass
            try:
                unreal.log("SHRINK:   imported_size=%s" % (asset.get_editor_property("imported_size"),))
            except Exception as e:
                pass
            try:
                unreal.log("SHRINK:   blueprinted_size=%s" % asset.blueprint_get_size_x() + "x" + str(asset.blueprint_get_size_y()))
            except Exception as e:
                unreal.log("SHRINK:   (blueprint size err %s)" % e)
        except Exception as e:
            unreal.log("SHRINK:   tex inspect error: %s" % e)
    elif cls.startswith("Material"):
        try:
            unreal.log("SHRINK:   blend=%s two_sided=%s" % (asset.get_editor_property("blend_mode"), asset.get_editor_property("two_sided")))
        except Exception as e:
            pass

# Where is the bike referenced from?
bike = "/Game/Fab/Kawasaki_ZX10-R/Bike556k"
for ref in unreal.EditorAssetLibrary.find_package_referencers_for_asset(bike, load_assets_to_confirm=True):
    unreal.log("SHRINK: REFERENCER %s" % ref)

# all maps in project
try:
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    filt = unreal.ARFilter(class_paths=[unreal.TopLevelAssetPath("/Script/Engine", "World")], recursive_paths=True)
    for a in ar.get_assets(filt):
        unreal.log("SHRINK: MAP %s" % a.package_name)
except Exception as e:
    unreal.log("SHRINK: map list error %s" % e)

unreal.log("SHRINK: INSPECT DONE")
