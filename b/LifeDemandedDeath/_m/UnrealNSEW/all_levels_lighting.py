"""Mood-specific lighting for the remaining LDD worlds, applied through Unreal MCP.

Nine small worlds: retune existing rect lights, add ONE directional key/ambient
and ONE height fog, save.  LVL_ride keeps its authored sky rig and gets a
protective grade only.  LVL_coastSun is already complete and is not touched.
"""
import unreal
import json

OUT = r"C:\doc\www.aigap.no\b\LifeDemandedDeath\_m\UnrealNSEW\all_levels_lighting_report.json"
MAPS = "/Game/_LifeDemandsDeath/Maps/"
TAG = "LDD_Lighting_v1"

# Shorthand: (r,g,b) are sRGB light colours. Rects are in candelas, directional in lux.
# rect tuple: intensity, colour, width, height, radius, shadows, specular, volumetric scattering, indirect
PROFILES = {
 "LVL_barNight": {
  "mood": "Close, smoky, after-hours; low-key complicity before the road takes over",
  "dir": ("BarNight_NightSky_Directional", 0.28, (120,136,186), -38.0, -140.0, False, 1.0, 0.0, 0.15, 1.0),
  "rects": {
   "Key_RectLight": ("Tight warm tungsten pool", 150.0, (255,182,106), 240.0, 150.0, 1150.0, True, 1.15, 0.65, 1.0),
   "Fill_RectLight": ("Low warm amber booth bounce", 38.0, (255,154,96), 260.0, 160.0, 1350.0, False, 0.55, 0.35, 1.0),
   "Rim_RectLight": ("Low amber rim-bounce", 58.0, (255,168,90), 220.0, 150.0, 1400.0, True, 1.2, 0.55, 1.0),
   "Top_RectLight": ("Dim charred warm overhead", 12.0, (170,112,78), 220.0, 200.0, 1000.0, False, 0.25, 0.1, 0.8)},
  "fog": (0.0045, 0.18, 0.38, 1500.0, 50000.0, (0.115,0.07,0.045), (0.22,0.12,0.055), 4.0, 2000.0)},
 "LVL_court": {
  "mood": "Cool, spare, ledger-like; sharp trade-offs and quiet verdict weight",
  "dir": ("Court_VerdictKey_Directional", 4.2, (232,240,255), -34.0, 132.0, True, 0.9, 0.75, 1.25, 0.9),
  "rects": {
   "Key_RectLight": ("Cool-white high-contrast key", 150.0, (220,236,255), 300.0, 190.0, 2000.0, True, 1.35, 0.45, 1.0),
   "Fill_RectLight": ("Cool slate fill", 52.0, (126,158,194), 340.0, 210.0, 2200.0, False, 0.45, 0.2, 1.1),
   "Rim_RectLight": ("Crisp brass specular accent", 92.0, (255,214,150), 220.0, 150.0, 1900.0, True, 1.65, 0.4, 1.0),
   "Top_RectLight": ("Sparse cool zenith", 22.0, (194,214,230), 260.0, 240.0, 1500.0, False, 0.3, 0.15, 0.9)},
  "fog": (0.0016, 0.12, 0.22, 16000.0, 70000.0, (0.20,0.25,0.31), (0.32,0.30,0.25), 4.0, 8000.0)},
 "LVL_forestRun": {
  "mood": "Paranoia, oxygen-starved, haunted; branches closing in around a pulse",
  "dir": ("ForestRun_Moon_Directional", 1.25, (154,204,234), -22.0, -58.0, True, 1.2, 0.9, 0.75, 0.95),
  "rects": {
   "Key_RectLight": ("Low-angle moon shafts", 46.0, (138,186,224), 180.0, 130.0, 1700.0, True, 0.85, 0.85, 0.85),
   "Fill_RectLight": ("Muted moss bounce", 34.0, (110,164,118), 300.0, 180.0, 1800.0, False, 0.35, 0.3, 1.1),
   "Rim_RectLight": ("Uneven cold-teal silhouette rim", 50.0, (122,205,190), 240.0, 160.0, 1800.0, True, 1.0, 0.65, 1.0),
   "Top_RectLight": ("Dim canopy-filtered sky", 11.0, (126,158,146), 260.0, 230.0, 1400.0, False, 0.25, 0.2, 0.9)},
  "fog": (0.0065, 0.17, 0.44, 2000.0, 60000.0, (0.075,0.125,0.115), (0.16,0.24,0.26), 3.0, 1500.0)},
 "LVL_gasRain": {
  "mood": "Gritty, wet, relentless; cold pit-stops between winter kilometers",
  "dir": ("GasRain_OvercastSky_Directional", 1.65, (176,202,224), -62.0, 25.0, False, 3.0, 0.25, 0.5, 1.05),
  "rects": {
   "Key_RectLight": ("Cold overcast wet-bounce key", 96.0, (168,198,214), 360.0, 230.0, 2100.0, True, 0.9, 0.35, 1.05),
   "Fill_RectLight": ("Wet blue-grey fill", 54.0, (114,164,184), 320.0, 200.0, 2200.0, False, 0.65, 0.25, 1.05),
   "Rim_RectLight": ("Sodium pump-globe warmth", 118.0, (255,178,92), 200.0, 150.0, 1500.0, True, 1.45, 0.7, 1.0),
   "Top_RectLight": ("Sodium-grey canopy bounce", 26.0, (224,202,170), 280.0, 240.0, 1400.0, False, 0.4, 0.2, 0.95)},
  "fog": (0.0055, 0.14, 0.36, 2000.0, 65000.0, (0.16,0.205,0.235), (0.30,0.19,0.09), 3.0, 3000.0)},
 "LVL_gym": {
  "mood": "Disciplined, rhythmic, grounded; iron cadence and physical reset",
  "dir": ("Gym_OverheadStrip_Directional", 2.8, (238,244,238), -76.0, 24.0, True, 0.75, 0.3, 1.05, 0.9),
  "rects": {
   "Key_RectLight": ("Industrial side work-light", 84.0, (240,246,238), 330.0, 200.0, 2000.0, True, 1.1, 0.3, 1.0),
   "Fill_RectLight": ("Muted rubber-floor bounce", 36.0, (174,160,146), 320.0, 190.0, 1800.0, False, 0.3, 0.15, 1.05),
   "Rim_RectLight": ("Chrome highlight kicker", 94.0, (220,236,255), 180.0, 130.0, 1700.0, True, 1.75, 0.35, 0.95),
   "Top_RectLight": ("Overhead fluorescent strip bank", 142.0, (238,247,240), 340.0, 220.0, 1800.0, True, 1.15, 0.35, 1.0)},
  "fog": (0.0014, 0.10, 0.16, 15000.0, 65000.0, (0.183,0.20,0.195), (0.23,0.22,0.19), 4.0, 8000.0)},
 "LVL_icu": {
  "mood": "Clinical, suspended, detached; sterile monitors and morphine drift",
  "dir": ("Icu_OverheadCoolSteel_Directional", 1.9, (214,230,240), -82.0, 12.0, False, 3.5, 0.15, 0.7, 1.05),
  "rects": {
   "Key_RectLight": ("Flat cool-steel clinical key", 96.0, (214,234,240), 380.0, 240.0, 2200.0, False, 0.8, 0.2, 1.05),
   "Fill_RectLight": ("Soft aqua fluid-glow bounce", 44.0, (150,222,212), 300.0, 190.0, 1800.0, False, 0.4, 0.35, 1.05),
   "Rim_RectLight": ("Faint aqua monitor rim", 54.0, (166,236,222), 230.0, 160.0, 1600.0, False, 0.95, 0.4, 1.0),
   "Top_RectLight": ("Sterile overhead softbox", 112.0, (224,238,240), 340.0, 300.0, 1900.0, True, 0.75, 0.3, 1.0)},
  "fog": (0.0020, 0.08, 0.20, 12000.0, 60000.0, (0.20,0.245,0.25), (0.24,0.30,0.30), 2.5, 5000.0)},
 "LVL_marina": {
  "mood": "Quietly moored, observant, slightly estranged from inherited ease",
  "dir": ("Marina_HorizonGlow_Directional", 2.5, (255,204,150), -13.0, -22.0, True, 1.0, 0.9, 1.1, 0.95),
  "rects": {
   "Key_RectLight": ("Dockside warm lantern pool", 104.0, (255,188,122), 250.0, 160.0, 1400.0, True, 1.05, 0.55, 1.0),
   "Fill_RectLight": ("Cool water-reflection fill", 66.0, (116,190,212), 360.0, 210.0, 2200.0, False, 0.75, 0.25, 1.05),
   "Rim_RectLight": ("Low golden horizon glint", 88.0, (255,210,150), 300.0, 180.0, 2200.0, True, 1.3, 0.7, 0.95),
   "Top_RectLight": ("Calm dusk-blue overhead", 24.0, (148,188,208), 280.0, 250.0, 1700.0, False, 0.35, 0.2, 1.0)},
  "fog": (0.0029, 0.10, 0.34, 9000.0, 70000.0, (0.19,0.27,0.32), (0.48,0.28,0.12), 2.5, 4000.0)},
 "LVL_shatter": {
  "mood": "Brittle, fractured, disorienting; impact echo and shattered glass",
  "dir": ("Shatter_IceKey_Directional", 3.4, (160,222,255), -36.0, -42.0, True, 0.55, 1.25, 1.65, 0.8),
  "rects": {
   "Key_RectLight": ("Cold cyan ice-shaft key", 118.0, (176,230,255), 150.0, 90.0, 1900.0, True, 1.65, 1.15, 0.8),
   "Fill_RectLight": ("Low deep-blue fill", 24.0, (84,144,190), 300.0, 190.0, 1800.0, False, 0.45, 0.2, 0.8),
   "Rim_RectLight": ("Razor ice-edge rim", 98.0, (160,242,255), 160.0, 100.0, 1800.0, True, 1.85, 0.8, 0.85),
   "Top_RectLight": ("Sparse cold sky fill", 16.0, (150,196,220), 250.0, 220.0, 1500.0, False, 0.55, 0.2, 0.8)},
  "fog": (0.0019, 0.16, 0.24, 6000.0, 60000.0, (0.07,0.115,0.155), (0.17,0.32,0.42), 3.5, 2500.0)},
 "LVL_blank": {
  "mood": "Hushed, empty, uncommitted; waiting room between states",
  "dir": ("Blank_DatumRim_Directional", 0.22, (180,194,222), -28.0, 165.0, False, 1.0, 0.08, 0.45, 0.9),
  "rects": {
   "Key_RectLight": ("Faint slate wash key", 26.0, (176,188,200), 360.0, 230.0, 1900.0, False, 0.4, 0.15, 0.9),
   "Fill_RectLight": ("Near-zero ambient fill", 8.0, (126,138,154), 320.0, 210.0, 1500.0, False, 0.2, 0.08, 0.9),
   "Rim_RectLight": ("Slate datum rim", 42.0, (182,190,212), 220.0, 140.0, 1700.0, False, 0.65, 0.3, 0.85),
   "Top_RectLight": ("Uncommitted dim overhead wash", 6.0, (142,148,164), 260.0, 230.0, 1200.0, False, 0.2, 0.05, 0.9)},
  "fog": (0.0012, 0.07, 0.16, 15000.0, 70000.0, (0.085,0.09,0.11), (0.12,0.13,0.17), 2.0, 12000.0)},
}
RIDE_NOTE = "Existing authored sky rig preserved: SkyAtmosphere + VolumetricCloud + real-time SkyLight + one sun + fog. Graded in place only; no second directional, no geometry changes."

report = {"schema": "ldd.lighting.multi.v1", "levels": {}, "ride": {}, "errors": []}


def col(rgb):
    return unreal.Color(r=int(rgb[0]), g=int(rgb[1]), b=int(rgb[2]), a=255)


def setp(obj, name, value, rec):
    try:
        obj.set_editor_property(name, value)
        rec[name] = value if isinstance(value, (int, float, bool, str)) else str(value)
    except Exception as e:
        rec["ERR_" + name] = str(e)[:120]


def rgbstr(v):
    return [int(v.r), int(v.g), int(v.b)]


# ---------------------------------------------------------------- LVL_ride grade
world = unreal.EditorLoadingAndSavingUtils.load_map(MAPS + "LVL_ride")
aas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
rrec = {"note": RIDE_NOTE, "mood": "Tunnel-visioned, hypoxic, fast; noise flattening into stillness"}
for a in aas.get_all_level_actors():
    cls = str(a.get_class().get_name())
    if cls == "DirectionalLight":
        c = a.get_component_by_class(unreal.DirectionalLightComponent)
        rrec["directional"] = {"actor": str(a.get_actor_label()), "before": {"intensity": float(c.get_editor_property("intensity")), "temperature": float(c.get_editor_property("temperature"))}}
        setp(c, "intensity", 5.2, rrec["directional"])
        setp(c, "use_temperature", False, rrec["directional"])
        setp(c, "light_color", col((255,232,206)), rrec["directional"])
        setp(c, "light_source_angle", 1.2, rrec["directional"])
        setp(c, "cast_shadows", True, rrec["directional"])
        setp(c, "forward_shading_priority", 1, rrec["directional"])
        setp(c, "atmosphere_sun_light", True, rrec["directional"])
        setp(c, "volumetric_scattering_intensity", 1.35, rrec["directional"])
        setp(c, "specular_scale", 1.15, rrec["directional"])
    elif cls == "SkyLight":
        c = a.get_component_by_class(unreal.SkyLightComponent)
        rrec["skylight"] = {"actor": str(a.get_actor_label())}
        setp(c, "intensity", 0.55, rrec["skylight"])
        setp(c, "light_color", col((160,185,220)), rrec["skylight"])
        setp(c, "lower_hemisphere_is_black", True, rrec["skylight"])
        setp(c, "real_time_capture", True, rrec["skylight"])
    elif cls == "ExponentialHeightFog":
        c = a.get_component_by_class(unreal.ExponentialHeightFogComponent)
        rrec["fog"] = {"actor": str(a.get_actor_label())}
        setp(c, "fog_density", 0.030, rrec["fog"])
        setp(c, "fog_height_falloff", 0.20, rrec["fog"])
        setp(c, "fog_max_opacity", 0.82, rrec["fog"])
        setp(c, "start_distance", 7500.0, rrec["fog"])
        setp(c, "fog_cutoff_distance", 0.0, rrec["fog"])
        setp(c, "fog_inscattering_luminance", unreal.LinearColor(r=0.035, g=0.055, b=0.095, a=1.0), rrec["fog"])
        setp(c, "directional_inscattering_luminance", unreal.LinearColor(r=0.52, g=0.29, b=0.13, a=1.0), rrec["fog"])
        setp(c, "directional_inscattering_exponent", 3.2, rrec["fog"])
        setp(c, "directional_inscattering_start_distance", 3000.0, rrec["fog"])
        setp(c, "enable_volumetric_fog", False, rrec["fog"])
    elif str(a.get_actor_label()).startswith("MIDR_"):
        cc = a.get_component_by_class(unreal.StaticMeshComponent)
        cc.set_collision_enabled(unreal.CollisionEnabled.QUERY_AND_PHYSICS)
        cc.set_collision_profile_name("BlockAll")
        try:
            cc.set_editor_property("trace_complex_on_move", True)
        except Exception:
            pass
rrec["saved"] = bool(unreal.EditorLoadingAndSavingUtils.save_map(world, MAPS + "LVL_ride"))
report["ride"] = rrec

# ---------------------------------------------------------- other nine profiles
for level, prof in PROFILES.items():
    world = unreal.EditorLoadingAndSavingUtils.load_map(MAPS + level)
    if world is None:
        report["errors"].append("load failed " + level)
        continue
    aas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    actors = list(aas.get_all_level_actors())
    for a in actors:
        if TAG in {str(t) for t in a.tags} and str(a.get_class().get_name()) in ("DirectionalLight", "ExponentialHeightFog"):
            aas.destroy_actor(a)
    lrec = {"mood": prof["mood"], "rect_lights": {}, "directionals": [], "fog": {}}
    # rect rig
    for a in actors:
        lab = str(a.get_actor_label())
        if lab in prof["rects"] and str(a.get_class().get_name()) == "RectLight":
            role, inten, rgb, w, h, rad, shadows, spec, vsc, indirect = prof["rects"][lab]
            c = a.get_component_by_class(unreal.LightComponent)
            rr = {"role": role}
            setp(c, "intensity", inten, rr); setp(c, "light_color", col(rgb), rr)
            setp(c, "source_width", w, rr); setp(c, "source_height", h, rr); setp(c, "attenuation_radius", rad, rr)
            setp(c, "cast_shadows", shadows, rr); setp(c, "specular_scale", spec, rr)
            setp(c, "volumetric_scattering_intensity", vsc, rr); setp(c, "indirect_lighting_intensity", indirect, rr)
            a.set_editor_property("tags", [unreal.Name(TAG), unreal.Name("LDD_Rect")])
            lrec["rect_lights"][lab] = rr
    # one directional
    dl, inten, rgb, pitch, yaw, shadows, srcang, vsc, spec, indirect = prof["dir"]
    d = unreal.EditorLevelLibrary.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(330.0, 0.0, 620.0), unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw))
    d.set_actor_label(dl); d.set_editor_property("tags", [unreal.Name(TAG), unreal.Name("LDD_Directional")])
    dc = d.get_component_by_class(unreal.DirectionalLightComponent); dr = {"label": dl, "role": "Only directional: key / global sky wash"}
    setp(dc, "intensity", inten, dr); setp(dc, "light_color", col(rgb), dr); setp(dc, "cast_shadows", shadows, dr)
    setp(dc, "light_source_angle", srcang, dr); setp(dc, "volumetric_scattering_intensity", vsc, dr)
    setp(dc, "specular_scale", spec, dr); setp(dc, "indirect_lighting_intensity", indirect, dr)
    setp(dc, "forward_shading_priority", 1, dr); setp(dc, "atmosphere_sun_light", False, dr)
    if shadows:
        setp(dc, "dynamic_shadow_distance_movable_light", 18000.0, dr); setp(dc, "dynamic_shadow_cascades", 3, dr)
    lrec["directionals"].append(dr)
    # one height fog
    density, falloff, maxop, startd, cutoff, insc, dinsc, dexp, dstart = prof["fog"]
    f = unreal.EditorLevelLibrary.spawn_actor_from_class(unreal.ExponentialHeightFog, unreal.Vector(330.0, 0.0, 0.0), unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0))
    f.set_actor_label(level.replace("LVL_", "LDD_") + "_MoodHaze_HeightFog"); f.set_editor_property("tags", [unreal.Name(TAG), unreal.Name("LDD_Haze")])
    fc = f.get_component_by_class(unreal.ExponentialHeightFogComponent); fr = {"role": "Mood-specific soft atmospheric haze"}
    setp(fc, "fog_density", density, fr); setp(fc, "fog_height_falloff", falloff, fr); setp(fc, "fog_max_opacity", maxop, fr)
    setp(fc, "start_distance", startd, fr); setp(fc, "fog_cutoff_distance", cutoff, fr); setp(fc, "enable_volumetric_fog", False, fr)
    setp(fc, "fog_inscattering_luminance", unreal.LinearColor(r=insc[0], g=insc[1], b=insc[2], a=1.0), fr)
    setp(fc, "directional_inscattering_luminance", unreal.LinearColor(r=dinsc[0], g=dinsc[1], b=dinsc[2], a=1.0), fr)
    setp(fc, "directional_inscattering_exponent", dexp, fr); setp(fc, "directional_inscattering_start_distance", dstart, fr)
    lrec["fog"] = fr
    lrec["directional_count"] = len([a for a in aas.get_all_level_actors() if str(a.get_class().get_name()) == "DirectionalLight"])
    lrec["saved"] = bool(unreal.EditorLoadingAndSavingUtils.save_map(world, MAPS + level))
    report["levels"][level] = lrec
    json.dump(report, open(OUT, "w", encoding="utf-8"), indent=2)
json.dump(report, open(OUT, "w", encoding="utf-8"), indent=2)
