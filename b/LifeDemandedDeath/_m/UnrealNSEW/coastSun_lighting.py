"""LVL_coastSun lighting: pale-gold sun wash, teal sky fill, soft sea haze.

Run inside the Unreal MCP editor Python session.  Existing template rect lights
are retuned in place; one directional sun and height fog are added (or
updated) and tagged CoastSun_Lighting_v1.  The map is saved through the editor.
"""
import unreal
import json

MAP = "/Game/_LifeDemandsDeath/Maps/LVL_coastSun"
OUT = r"C:\doc\www.aigap.no\b\LifeDemandedDeath\_m\UnrealNSEW\coastSun_lighting_report.json"
TAG = "CoastSun_Lighting_v1"
world = unreal.EditorLoadingAndSavingUtils.load_map(MAP)
aas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
actors = list(aas.get_all_level_actors())
# Keep the authored template lights stable across reruns.
for a in actors:
    if TAG in {str(t) for t in a.tags} and str(a.get_class().get_name()) in ("DirectionalLight", "ExponentialHeightFog"):
        aas.destroy_actor(a)
report = {"map": MAP, "mood": "Bright, airy recovery: pale-gold sunrise wash, clean teal sky bounce, soft marine haze", "rect_lights": [], "added": []}


def setp(obj, name, value, rec):
    try:
        obj.set_editor_property(name, value)
        rec[name] = str(value)
    except Exception as e:
        rec["ERR_" + name] = str(e)[:140]


def color(r, g, b):
    return unreal.Color(r=r, g=g, b=b, a=255)


# Existing studio rect lights -> sunrise rig.
tuning = {
    "Key_RectLight": {"role": "Pale-gold sun wash key", "intensity": 138.0, "light_color": (255, 226, 174), "source_width": 420.0, "source_height": 250.0, "attenuation_radius": 2200.0, "specular_scale": 1.0, "volumetric_scattering_intensity": 0.75},
    "Fill_RectLight": {"role": "Clean teal open-sky fill", "intensity": 68.0, "light_color": (136, 214, 219), "source_width": 360.0, "source_height": 210.0, "attenuation_radius": 2100.0, "cast_shadows": False, "specular_scale": 0.6, "volumetric_scattering_intensity": 0.25},
    "Rim_RectLight": {"role": "Low golden horizon rim", "intensity": 86.0, "light_color": (255, 237, 196), "source_width": 300.0, "source_height": 190.0, "attenuation_radius": 2000.0, "specular_scale": 1.15, "volumetric_scattering_intensity": 0.55},
    "Top_RectLight": {"role": "Soft warm-white zenith bounce", "intensity": 30.0, "light_color": (201, 235, 228), "source_width": 300.0, "source_height": 280.0, "attenuation_radius": 1700.0, "cast_shadows": False, "specular_scale": 0.45, "volumetric_scattering_intensity": 0.15},
}
for a in actors:
    label = str(a.get_actor_label())
    if label in tuning and str(a.get_class().get_name()) == "RectLight":
        spec = tuning[label]
        c = a.get_component_by_class(unreal.LightComponent)
        rec = {"actor": label, "role": spec["role"]}
        for p, v in spec.items():
            if p == "role":
                continue
            if p == "light_color":
                setp(c, p, color(*v), rec)
            else:
                setp(c, p, v, rec)
        a.set_editor_property("tags", [unreal.Name(TAG), unreal.Name("CoastSun_Rect")])
        report["rect_lights"].append(rec)

# Global directional key: reaches the 100-500 m horizons, not only the 22 m stage.
sun = unreal.EditorLevelLibrary.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(330.0, 0.0, 620.0), unreal.Rotator(roll=0.0, pitch=-24.0, yaw=155.0))
sun.set_actor_label("CoastSun_GoldSun_Directional")
sun.set_editor_property("tags", [unreal.Name(TAG), unreal.Name("CoastSun_SunKey")])
sc = sun.get_component_by_class(unreal.DirectionalLightComponent)
srec = {"actor": "CoastSun_GoldSun_Directional", "role": "Global pale-gold directional sun wash; soft shadows"}
setp(sc, "light_color", color(255, 225, 173), srec)
setp(sc, "intensity", 3.6, srec)
setp(sc, "light_source_angle", 1.6, srec)
setp(sc, "cast_shadows", True, srec)
setp(sc, "dynamic_shadow_distance_movable_light", 18000.0, srec)
setp(sc, "dynamic_shadow_cascades", 3, srec)
setp(sc, "volumetric_scattering_intensity", 1.15, srec)
setp(sc, "specular_scale", 1.1, srec)
setp(sc, "indirect_lighting_intensity", 1.0, srec)
report["added"].append(srec)

# Soft marine haze: starts beyond the near stage, warms toward the sun.
fog = unreal.EditorLevelLibrary.spawn_actor_from_class(unreal.ExponentialHeightFog, unreal.Vector(330.0, 0.0, 0.0), unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0))
fog.set_actor_label("CoastSun_SeaHaze_HeightFog")
fog.set_editor_property("tags", [unreal.Name(TAG), unreal.Name("CoastSun_Haze")])
gc = fog.get_component_by_class(unreal.ExponentialHeightFogComponent)
grec = {"actor": "CoastSun_SeaHaze_HeightFog", "role": "Soft atmospheric marine haze, near stage kept crisp"}
setp(gc, "fog_density", 0.0028, grec)
setp(gc, "fog_height_falloff", 0.12, grec)
setp(gc, "fog_max_opacity", 0.38, grec)
setp(gc, "start_distance", 11000.0, grec)
setp(gc, "fog_cutoff_distance", 70000.0, grec)
setp(gc, "volumetric_fog", False, grec)
try:
    setp(gc, "fog_inscattering_luminance", unreal.LinearColor(r=0.34, g=0.43, b=0.40, a=1.0), grec)
    setp(gc, "directional_inscattering_luminance", unreal.LinearColor(r=0.48, g=0.34, b=0.18, a=1.0), grec)
    setp(gc, "directional_inscattering_exponent", 3.0, grec)
    setp(gc, "directional_inscattering_start_distance", 5000.0, grec)
except Exception as e:
    grec["ERR_fog_linear"] = str(e)[:160]
report["added"].append(grec)
report["saved"] = bool(unreal.EditorLoadingAndSavingUtils.save_map(world, MAP))
json.dump(report, open(OUT, "w", encoding="utf-8"), indent=2)
