"""Fab Granite 01 -> UV-free triplanar rock material for the NSEW _midr meshes.

- Caps all installed Granite 01 textures to the project's usual 256 px cook size.
- Builds M_Midr_Rock_Triplanar (world-space XY/XZ/YZ projection, normal-weighted).
- Creates tinted material instances from each original FBX flat colour, so the
  art-direction palette is retained while every rock surface gains stone grain.
- Assigns the textured instances to rock/stone slots on the 44 SM_*_midr meshes.
Run in the Unreal MCP editor Python session. Idempotent.
"""
import unreal
import json
import os

MEL = unreal.MaterialEditingLibrary
AT = unreal.AssetToolsHelpers.get_asset_tools()
EAL = unreal.EditorAssetLibrary
DEST = "/Game/_LifeDemandsDeath/Materials/NSEW_Midr"
MIDR = "/Game/_LifeDemandsDeath/Props/ElevenWorldsNSEW/Midr"
TEXDIR = "/Game/Granite_01/Texture/Granite_01/"
OUT = r"C:\doc\www.aigap.no\b\LifeDemandedDeath\_m\UnrealNSEW\midr_granite_material_report.json"
EAL.make_directory(DEST)
report = {"fab_listing": {"title": "Granite 01", "seller": "Yi-Art", "fabUrl": "https://www.fab.com/listings/4438256b-11c1-48d4-893c-1fb5a340e09e", "maps": ["BaseColor", "Normal", "ORMH"]}, "textures": {}, "material": {}, "instances": {}, "mesh_slots": {}, "errors": []}

# 1. Texture budget -----------------------------------------------------------
for n in ("T_Granite_01_BaseColor", "T_Granite_01_Normal", "T_Granite_01_ORMH"):
    p = TEXDIR + n
    t = EAL.load_asset(p)
    if not t:
        report["errors"].append("missing texture " + p)
        continue
    before = int(t.get_editor_property("max_texture_size"))
    t.set_editor_property("max_texture_size", 256)
    ok = EAL.save_asset(p, only_if_is_dirty=False)
    report["textures"][n] = {"max_texture_size_before": before, "max_texture_size": int(t.get_editor_property("max_texture_size")), "source_ui_size": [t.blueprint_get_size_x(), t.blueprint_get_size_y()], "saved": bool(ok)}
basecolor = EAL.load_asset(TEXDIR + "T_Granite_01_BaseColor")
if basecolor is None:
    raise RuntimeError("Granite 01 BaseColor missing")

# 2. Master material: world-space triplanar sampled base colour ----------------
MP = "/Game/_LifeDemandsDeath/Materials/NSEW_Midr"
MPATH = MP + "/M_Midr_Rock_Triplanar"
if EAL.does_asset_exist(MPATH):
    mat = EAL.load_asset(MPATH)
    MEL.delete_all_material_expressions(mat)
else:
    mat = AT.create_asset("M_Midr_Rock_Triplanar", MP, unreal.Material, unreal.MaterialFactoryNew())
mat.set_editor_property("two_sided", False)


def node(cls, x, y, **props):
    e = MEL.create_material_expression(mat, getattr(unreal, cls), x, y)
    for k, v in props.items():
        e.set_editor_property(k, v)
    return e


def link(a, ao, b, bi):
    ok = MEL.connect_material_expressions(a, ao, b, bi)
    if not ok:
        raise RuntimeError("connect failed %s.%s -> %s.%s" % (a.get_name(), ao, b.get_name(), bi))


wp = node("MaterialExpressionWorldPosition", -1800, -100)
scale = node("MaterialExpressionScalarParameter", -1800, 120, parameter_name="TileScale", default_value=0.00115)
tint = node("MaterialExpressionVectorParameter", -700, 260, parameter_name="Tint", default_value=unreal.LinearColor(r=1.0, g=1.0, b=1.0, a=1.0))
gain = node("MaterialExpressionScalarParameter", -700, 420, parameter_name="GrainGain", default_value=3.4)
rough = node("MaterialExpressionScalarParameter", -700, 560, parameter_name="Roughness", default_value=0.80)
spec = node("MaterialExpressionScalarParameter", -700, 660, parameter_name="Specular", default_value=0.32)

# scaled world axes
mul_xy = node("MaterialExpressionMultiply", -1500, -300)
link(wp, "XY", mul_xy, "A"); link(scale, "", mul_xy, "B")
mx = node("MaterialExpressionComponentMask", -1600, -60, r=True, g=False, b=False, a=False)
link(wp, "XY", mx, "Input")
mul_x = node("MaterialExpressionMultiply", -1450, -60)
link(mx, "", mul_x, "A"); link(scale, "", mul_x, "B")
my = node("MaterialExpressionComponentMask", -1600, 60, r=False, g=True, b=False, a=False)
link(wp, "XY", my, "Input")
mul_y = node("MaterialExpressionMultiply", -1450, 60)
link(my, "", mul_y, "A"); link(scale, "", mul_y, "B")
mul_z = node("MaterialExpressionMultiply", -1450, 180)
link(wp, "Z", mul_z, "A"); link(scale, "", mul_z, "B")
uv_xz = node("MaterialExpressionAppendVector", -1200, 0)
link(mul_x, "", uv_xz, "A"); link(mul_z, "", uv_xz, "B")
uv_yz = node("MaterialExpressionAppendVector", -1200, 120)
link(mul_y, "", uv_yz, "A"); link(mul_z, "", uv_yz, "B")

# three projections of the one Fab base-colour texture
t_xy = node("MaterialExpressionTextureSample", -900, -300, texture=basecolor, sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_COLOR)
t_xz = node("MaterialExpressionTextureSample", -900, 0, texture=basecolor, sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_COLOR)
t_yz = node("MaterialExpressionTextureSample", -900, 120, texture=basecolor, sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_COLOR)
link(mul_xy, "", t_xy, "UVs"); link(uv_xz, "", t_xz, "UVs"); link(uv_yz, "", t_yz, "UVs")

normal = node("MaterialExpressionVertexNormalWS", -1800, 380)
wz = node("MaterialExpressionAbs", -1400, 380)
mask_nz = node("MaterialExpressionComponentMask", -1600, 380, r=False, g=False, b=True, a=False)
link(normal, "", mask_nz, "Input"); link(mask_nz, "", wz, "Input")
wx = node("MaterialExpressionAbs", -1400, 500)
mask_nx = node("MaterialExpressionComponentMask", -1600, 500, r=True, g=False, b=False, a=False)
link(normal, "", mask_nx, "Input"); link(mask_nx, "", wx, "Input")
wy = node("MaterialExpressionAbs", -1400, 620)
mask_ny = node("MaterialExpressionComponentMask", -1600, 620, r=False, g=True, b=False, a=False)
link(normal, "", mask_ny, "Input"); link(mask_ny, "", wy, "Input")

p_xy = node("MaterialExpressionMultiply", -450, -310); link(t_xy, "RGB", p_xy, "A"); link(wz, "", p_xy, "B")
p_xz = node("MaterialExpressionMultiply", -450, -190); link(t_xz, "RGB", p_xz, "A"); link(wy, "", p_xz, "B")
p_yz = node("MaterialExpressionMultiply", -450, -70); link(t_yz, "RGB", p_yz, "A"); link(wx, "", p_yz, "B")
sum1 = node("MaterialExpressionAdd", -200, -260); link(p_xy, "", sum1, "A"); link(p_xz, "", sum1, "B")
sum2 = node("MaterialExpressionAdd", 0, -160); link(sum1, "", sum2, "A"); link(p_yz, "", sum2, "B")
with_gain = node("MaterialExpressionMultiply", 220, -120); link(sum2, "", with_gain, "A"); link(gain, "", with_gain, "B")
final = node("MaterialExpressionMultiply", 440, -40); link(with_gain, "", final, "A"); link(tint, "RGB", final, "B")
MEL.connect_material_property(final, "", unreal.MaterialProperty.MP_BASE_COLOR)
MEL.connect_material_property(rough, "", unreal.MaterialProperty.MP_ROUGHNESS)
MEL.connect_material_property(spec, "", unreal.MaterialProperty.MP_SPECULAR)
MEL.recompile_material(mat)
mat_ok = EAL.save_asset(MPATH, only_if_is_dirty=False)
report["material"] = {"path": MPATH, "saved": bool(mat_ok), "nodes": MEL.get_num_material_expressions(mat), "projection": "world-space triplanar XY/XZ/YZ, normal-weighted", "texture": "T_Granite_01_BaseColor", "params": ["TileScale", "Tint", "GrainGain", "Roughness", "Specular"]}

# 3. Tinted rock instances + assignment ----------------------------------------
# Choose rough geological surfaces; keep water, glass, stained glass, metals and emissives untouched.
ROCK = {"granite_warm": 0.82, "bleached_granite": 0.80, "stone_warm": 0.84, "stone_cool": 0.82, "stone_blue": 0.78, "basalt_wet": 0.62, "terracotta": 0.84, "dune_mauve": 0.84, "sand_dark": 0.88, "sunlit_rim": 0.74, "sunrise_sand": 0.82, "void_stone_dark": 0.84, "void_stone_mid": 0.84, "void_slate": 0.80, "void_graphite": 0.72, "court_stone": 0.80}
existing = {}
for p in EAL.list_assets(MIDR, recursive=False, include_folder=False):
    a = EAL.load_asset(p)
    if a and a.get_class().get_name() == "MaterialInstanceConstant":
        existing[a.get_name()] = a
new_instances = {}
for key, rv in ROCK.items():
    old_name = "NSEW_" + key
    if old_name not in existing:
        continue
    old = existing[old_name]
    try:
        col = MEL.get_material_instance_vector_parameter_value(old, "DiffuseColor")
        if col is None:
            raise RuntimeError("DiffuseColor missing")
        col = unreal.LinearColor(r=col.r, g=col.g, b=col.b, a=1.0)
    except Exception as e:
        report["errors"].append("colour %s: %r" % (key, e))
        continue
    iname = "MI_Midr_Rock_" + key
    ipath = MP + "/" + iname
    if EAL.does_asset_exist(ipath):
        mi = EAL.load_asset(ipath)
    else:
        mi = AT.create_asset(iname, MP, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    MEL.set_material_instance_parent(mi, mat)
    MEL.set_material_instance_vector_parameter_value(mi, "Tint", col)
    MEL.set_material_instance_scalar_parameter_value(mi, "Roughness", rv)
    MEL.set_material_instance_scalar_parameter_value(mi, "Specular", 0.32)
    MEL.set_material_instance_scalar_parameter_value(mi, "TileScale", 0.00115)
    MEL.set_material_instance_scalar_parameter_value(mi, "GrainGain", 3.4)
    MEL.update_material_instance(mi)
    ok = EAL.save_asset(ipath, only_if_is_dirty=False)
    new_instances[old_name] = mi
    report["instances"][iname] = {"saved": bool(ok), "source_linear_color": [round(col.r, 4), round(col.g, 4), round(col.b, 4)], "roughness": rv, "grain_gain": 3.4}

# Assign only on the 44 _midr meshes, slot-by-slot; other materials stay as authored.
for p in EAL.list_assets(MIDR, recursive=False, include_folder=False):
    mesh = EAL.load_asset(p)
    if not mesh or mesh.get_class().get_name() != "StaticMesh" or not mesh.get_name().endswith("_midr"):
        continue
    slots = mesh.get_editor_property("static_materials")
    changed = []
    for i, sm in enumerate(slots):
        mi = sm.get_editor_property("material_interface")
        if mi is None:
            continue
        mi_name = mi.get_name()
        if mi_name in new_instances:
            try:
                mesh.set_material(i, new_instances[mi_name])
                changed.append(mi_name.replace("NSEW_", ""))
            except Exception as e:
                report["errors"].append("assign %s slot %d: %r" % (mesh.get_name(), i, e))
    if changed:
        ok = EAL.save_asset(p, only_if_is_dirty=False)
        report["mesh_slots"][mesh.get_name()] = {"slots_changed": changed, "saved": bool(ok)}

report["summary"] = {"installed_textures_capped_256": len(report["textures"]), "master_material_saved": report["material"].get("saved"), "rock_instances": len(report["instances"]), "midr_meshes_updated": len(report["mesh_slots"]), "slots_textured": sum(len(v["slots_changed"]) for v in report["mesh_slots"].values()), "errors": report["errors"]}
json.dump(report, open(OUT, "w", encoding="utf-8"), indent=2)
