"""Forty-four original compass-edge props for the eleven LDD worlds.

Driven through the Blender MCP ``execute_blender_code`` tool.  The manifest is
written before this module is imported.  Every prop is a single, flat-shaded,
texture-free low-poly mesh with a bottom-centre pivot.  Compass convention in
Blender world space: +Y North, +X East, -Y South, -X West.  Builders work with
their front at local -Y; finish_prop bakes the real bearing into the mesh.
"""

import json
import math
import os
import sys
from datetime import datetime, timezone

import bmesh
import bpy
from mathutils import Matrix, Vector

HERE = r"C:\doc\www.aigap.no\b\LifeDemandedDeath\_m\Blender\ElevenWorldsNSEW"
NINE_DIR = os.path.join(os.path.dirname(HERE), "NineWorldsProps")
if NINE_DIR not in sys.path:
    sys.path.insert(0, NINE_DIR)
from generate_nine_props import Builder, make_material  # noqa: E402

PI = math.pi
rad = math.radians
SCENE_NAME = "LDD_ElevenWorldsNSEW"
ROOT_COLLECTION = "LDD_ElevenWorldsNSEW"
MANIFEST_PATH = os.path.join(HERE, "eleven_worlds_nsew_manifest.json")
BLEND_PATH = os.path.join(HERE, "eleven_worlds_nsew.blend")
REPORT_PATH = os.path.join(HERE, "eleven_worlds_nsew_report.json")
FBX_DIR = os.path.join(HERE, "FBX")
EMISSION_CAP = 0.24

# +Y is North. Bearings are degrees clockwise from North. Geometry is authored
# facing local -Y, then turned by (180 - bearing) around Z before the pivot is
# centred, so no object rotation is needed at export or placement time.
COMPASS = {
    "N": {"cardinal": "North", "bearing_deg": 0, "axis": "+Y", "vector": [0, 1, 0], "turn_z_deg": 180},
    "S": {"cardinal": "South", "bearing_deg": 180, "axis": "-Y", "vector": [0, -1, 0], "turn_z_deg": 0},
    "E": {"cardinal": "East", "bearing_deg": 90, "axis": "+X", "vector": [1, 0, 0], "turn_z_deg": 90},
    "W": {"cardinal": "West", "bearing_deg": 270, "axis": "-X", "vector": [-1, 0, 0], "turn_z_deg": -90},
}

# key: (sRGB hex, metallic, roughness, optional emission hex, emission strength)
MAT_SPECS = {
    # Structural / shared
    "iron": ("#242C32", 0.55, 0.42),
    "iron_blue": ("#303F4B", 0.55, 0.38),
    "steel": ("#435260", 0.62, 0.34),
    "steel_light": ("#A3B0B5", 0.64, 0.30),
    "stainless": ("#C4CDD0", 0.68, 0.25),
    "galvanized": ("#8297A0", 0.58, 0.32),
    "zinc_wet": ("#ADBBBD", 0.60, 0.26),
    "brass": ("#C89C55", 0.72, 0.32),
    "brass_aged": ("#9E7F4D", 0.58, 0.42),
    "bronze": ("#826A50", 0.62, 0.40),
    "copper": ("#B16B49", 0.62, 0.38),
    "verdigris": ("#4D897E", 0.38, 0.48),
    "rust": ("#9A5E3F", 0.25, 0.72),
    "concrete": ("#888D86", 0.0, 0.82),
    "concrete_wet": ("#5D6B71", 0.0, 0.55),
    "concrete_dark": ("#454F54", 0.0, 0.80),
    "stone_cool": ("#6E7C80", 0.0, 0.84),
    "stone_blue": ("#4F626D", 0.0, 0.80),
    "basalt_wet": ("#2E3C45", 0.10, 0.48),
    "stone_warm": ("#A38E74", 0.0, 0.86),
    "granite_warm": ("#8D7B69", 0.0, 0.84),
    "sand_dark": ("#6E5E50", 0.0, 0.88),
    "obsidian": ("#17202A", 0.28, 0.22),
    "charcoal": ("#20272C", 0.15, 0.62),
    "rubber": ("#161B1F", 0.0, 0.67),
    "black_glass": ("#111C23", 0.25, 0.10),
    "marble_dark": ("#2A3036", 0.18, 0.30),
    "ivory": ("#ECE0C8", 0.05, 0.52),
    "offwhite": ("#D7D8CC", 0.03, 0.56),
    "parchment": ("#E4D7B5", 0.0, 0.74),
    "ink": ("#2E2B2A", 0.0, 0.82),
    "asphalt": ("#343C43", 0.0, 0.72),
    "hazard_yellow": ("#D8B447", 0.15, 0.52),
    "faded_yellow": ("#A99860", 0.05, 0.70),
    "fab_coral": ("#C76B58", 0.02, 0.68),
    # Ride
    "cold_slate": ("#516A78", 0.36, 0.42),
    "ice_pale": ("#C7DEE1", 0.12, 0.35),
    "sunrise_sand": ("#E2B47A", 0.08, 0.58),
    "dusk_plum": ("#4A3D5C", 0.30, 0.46),
    "dusk_mauve": ("#7C567A", 0.30, 0.44),
    "dusk_heather": ("#8E6E93", 0.28, 0.46),
    "dusk_lilac": ("#A27798", 0.26, 0.48),
    "emit_ride_cyanish": ("#8FCBD6", 0.05, 0.32, "#79C5D5", 0.16),
    "emit_ride_amber": ("#F1A13A", 0.05, 0.34, "#FF9A2E", 0.20),
    "emit_ride_sunrise": ("#F39762", 0.04, 0.34, "#FF8750", 0.18),
    "emit_ride_dusk": ("#A88CD6", 0.05, 0.36, "#8F79D0", 0.13),
    # BarNight
    "espresso": ("#2C201C", 0.08, 0.52),
    "walnut_dark": ("#4D3428", 0.04, 0.66),
    "walnut_warm": ("#7B5037", 0.03, 0.62),
    "burgundy": ("#69303E", 0.02, 0.66),
    "burgundy_dark": ("#40202B", 0.02, 0.72),
    "amber_glass": ("#E3A249", 0.20, 0.22),
    "emit_bar_neon": ("#FFB765", 0.05, 0.34, "#FFA048", 0.22),
    "emit_bar_amber": ("#F3B45A", 0.05, 0.30, "#FFAA4A", 0.19),
    # CoastSun
    "sea_teal": ("#1F6670", 0.22, 0.40),
    "sea_mint": ("#75BEB1", 0.18, 0.36),
    "seafoam": ("#A5D6C5", 0.10, 0.40),
    "wet_teal": ("#234D56", 0.12, 0.32),
    "sun_coral": ("#D56A55", 0.08, 0.54),
    "terracotta": ("#B4654B", 0.02, 0.74),
    "dune_mauve": ("#775A6D", 0.02, 0.76),
    "sunlit_rim": ("#E6B775", 0.03, 0.66),
    "bleached_granite": ("#C8C0AF", 0.0, 0.82),
    "emit_coast_lantern": ("#B5E3C7", 0.05, 0.34, "#8BDDB8", 0.17),
    # Court
    "court_stone": ("#9B9585", 0.0, 0.80),
    "court_green": ("#2F4D48", 0.10, 0.62),
    "court_teal": ("#365F5C", 0.15, 0.58),
    "court_bronze": ("#8A6E4B", 0.55, 0.42),
    "oxblood": ("#763D3B", 0.02, 0.68),
    "emit_court_lamp": ("#F4D58A", 0.04, 0.36, "#FFD078", 0.18),
    # ForestRun
    "birch_pale": ("#D9D1B7", 0.0, 0.62),
    "birch_lenticel": ("#463733", 0.0, 0.76),
    "bark_dark": ("#3B2C29", 0.0, 0.78),
    "rootwood": ("#8B694B", 0.0, 0.72),
    "root_bark": ("#5A3D2E", 0.0, 0.78),
    "soil": ("#302B28", 0.0, 0.90),
    "moss_dark": ("#385444", 0.0, 0.88),
    "moss_mid": ("#58785C", 0.0, 0.86),
    "moss_light": ("#88A173", 0.0, 0.84),
    "needle_deep": ("#1E453E", 0.0, 0.78),
    "needle_pine": ("#2E5A4A", 0.0, 0.76),
    "mist_pale": ("#B8D9CA", 0.05, 0.40),
    "emit_forest_mist": ("#A9E3CD", 0.04, 0.36, "#86DDBD", 0.15),
    # GasRain
    "enamel_cool": ("#D4DED9", 0.18, 0.34),
    "enamel_teal": ("#27807B", 0.22, 0.32),
    "rain_teal_dark": ("#1D4448", 0.28, 0.38),
    "safety_green": ("#2F7968", 0.25, 0.38),
    "wet_concrete_blue": ("#697B82", 0.0, 0.48),
    "emit_gas_cool": ("#D5ECEA", 0.05, 0.30, "#BFE8E8", 0.15),
    # Gym
    "gym_charcoal": ("#20272D", 0.15, 0.60),
    "gym_slate": ("#34434D", 0.25, 0.48),
    "gym_teal": ("#277B78", 0.15, 0.46),
    "gym_teal_dark": ("#1B5155", 0.18, 0.42),
    "gym_mustard": ("#D29A3D", 0.18, 0.44),
    "gym_oxblood": ("#983E45", 0.15, 0.46),
    "gym_ply": ("#BE986B", 0.0, 0.72),
    "gym_ply_edge": ("#9A7652", 0.0, 0.76),
    "gym_pad": ("#205B60", 0.04, 0.56),
    "chalk": ("#ECE8DC", 0.0, 0.92),
    "chalk_shadow": ("#D4CDBD", 0.0, 0.93),
    # ICU
    "medical_ivory": ("#E5E8DF", 0.10, 0.42),
    "medical_mint": ("#B8DBD0", 0.08, 0.44),
    "medical_blue": ("#5B9AA8", 0.10, 0.44),
    "medical_deep": ("#2B5260", 0.18, 0.36),
    "monitor_glass": ("#0F2731", 0.28, 0.11),
    "curtain_seafoam": ("#8BC9BB", 0.0, 0.84),
    "curtain_shadow": ("#5C9E99", 0.0, 0.86),
    "emit_icu_mint": ("#9FE5CC", 0.04, 0.32, "#75E0BA", 0.18),
    "emit_icu_trace": ("#B9F2DE", 0.04, 0.32, "#83E9C7", 0.16),
    # Marina
    "teak_warm": ("#805B43", 0.03, 0.72),
    "teak_dark": ("#533D32", 0.03, 0.76),
    "dock_concrete": ("#6B7779", 0.0, 0.72),
    "rope_tan": ("#B79A6B", 0.0, 0.86),
    "harbor_red": ("#A94E46", 0.15, 0.50),
    "harbor_green": ("#2F8069", 0.15, 0.48),
    "marine_iron": ("#334652", 0.58, 0.40),
    "emit_harbor_green": ("#70D7A0", 0.05, 0.32, "#5BD59B", 0.16),
    "emit_harbor_red": ("#E07367", 0.05, 0.32, "#E76354", 0.16),
    "salt_crust": ("#9DB7A8", 0.0, 0.82),
    # Shatter (opaque, glossy, no alpha)
    "glass_deep": ("#1B4D68", 0.35, 0.14),
    "glass_sky": ("#4D9DB3", 0.32, 0.16),
    "glass_violet": ("#6F61A6", 0.30, 0.16),
    "glass_rose": ("#B87390", 0.26, 0.20),
    "glass_aqua": ("#65C2C4", 0.30, 0.15),
    "crystal_pale": ("#C4E4E1", 0.22, 0.18),
    "emit_prism_rose": ("#E39DB0", 0.08, 0.26, "#D98AA6", 0.14),
    "emit_prism_amber": ("#ECCB8C", 0.08, 0.26, "#E9BD72", 0.13),
    "emit_prism_aqua": ("#92D7D8", 0.08, 0.26, "#75CFD2", 0.15),
    "emit_prism_violet": ("#AB99DC", 0.08, 0.26, "#9885D6", 0.14),
    # Blank (quiet fallback)
    "void_graphite": ("#2A3035", 0.18, 0.62),
    "void_slate": ("#3D484E", 0.12, 0.68),
    "void_pewter": ("#8D9697", 0.42, 0.48),
    "void_stone_dark": ("#565C5A", 0.0, 0.86),
    "void_stone_mid": ("#838783", 0.0, 0.86),
    "void_stone_light": ("#A9AAA0", 0.0, 0.84),
    "void_fin_sage": ("#70837D", 0.08, 0.74),
    "void_fin_mist": ("#9AA5A3", 0.08, 0.72),
    "void_fin_mauve": ("#857D88", 0.08, 0.74),
    "emit_void_lavender": ("#CBC8E3", 0.06, 0.36, "#B6B3DC", 0.10),
    "emit_void_hairline": ("#D9DEE4", 0.06, 0.36, "#BAC9D8", 0.09),
}

_MATERIALS = {}


def get_material(key):
    if key in _MATERIALS:
        return _MATERIALS[key]
    spec = MAT_SPECS[key]
    emission = spec[3] if len(spec) > 3 else None
    strength = spec[4] if len(spec) > 4 else 0.0
    if strength > EMISSION_CAP:
        raise ValueError("%s exceeds restrained emission cap" % key)
    mat = make_material("NSEW_" + key, spec[0], spec[1], spec[2], emission=emission, emission_strength=strength)
    _MATERIALS[key] = mat
    return mat


class PropBuilder(Builder):
    """Builder with material-key arguments and two extra low-poly primitives."""

    def __init__(self, *material_keys):
        self.mat_keys = list(material_keys)
        self.mat_index = {key: i for i, key in enumerate(self.mat_keys)}
        super().__init__([get_material(key) for key in self.mat_keys])

    def _idx(self, mat):
        if isinstance(mat, str):
            if mat not in self.mat_index:
                raise KeyError("Material %r was not declared on this PropBuilder" % mat)
            return self.mat_index[mat]
        return mat

    def cube(self, size, loc=(0, 0, 0), rot=(0, 0, 0), mat=0):
        return super().cube(size, loc, rot, self._idx(mat))

    def cyl(self, r, depth, loc=(0, 0, 0), segments=8, rot=(0, 0, 0), mat=0, r2=None):
        return super().cyl(r, depth, loc, segments, rot, self._idx(mat), r2=r2)

    def limb(self, p1, p2, r1, r2, segments=7, mat=0):
        return super().limb(p1, p2, r1, r2, segments, self._idx(mat))

    def uvsphere(self, u, v, radii, loc=(0, 0, 0), rot=(0, 0, 0), mat=0):
        return super().uvsphere(u, v, radii, loc, rot, self._idx(mat))

    def ico(self, subdivisions, radii, loc=(0, 0, 0), rot=(0, 0, 0), mat=0):
        return super().ico(subdivisions, radii, loc, rot, self._idx(mat))

    def prism(self, points_xz, thickness, mat=0, loc=(0, 0, 0), rot=(0, 0, 0)):
        return super().prism(points_xz, thickness, self._idx(mat), loc, rot)

    def loft(self, top, bottom, mat_top=0, mat_bottom=0, mat_side=0):
        return super().loft(top, bottom, self._idx(mat_top), self._idx(mat_bottom), self._idx(mat_side))

    def torus(self, major_radius, minor_radius, loc=(0, 0, 0), rot=(0, 0, 0), major=12, minor=4, arc=None, mat=0, cap=True):
        return super().torus(major_radius, minor_radius, loc, rot, major, minor, arc, self._idx(mat), cap)

    def bar(self, p1, p2, width, depth, mat=0):
        """Rectangular beam from p1 to p2; width is local X, depth local Y."""
        a, b = Vector(p1), Vector(p2)
        direction = b - a
        rotation = direction.to_track_quat("Z", "Y").to_matrix().to_4x4()
        m = Matrix.Translation((a + b) / 2.0) @ rotation @ Matrix.Diagonal((width, depth, direction.length, 1.0))
        g = bmesh.ops.create_cube(self.bm, size=1.0, matrix=m)
        self._tag(g["verts"], self._idx(mat))

    def slab(self, points_xy, thickness, mat=0, loc=(0, 0, 0), rot=(0, 0, 0)):
        """Thick plan polygon: extrudes points in local XY symmetrically along Z."""
        m = self._transform(loc, rot)
        half = thickness / 2.0
        top = [self.bm.verts.new(m @ Vector((x, y, half))) for x, y in points_xy]
        bottom = [self.bm.verts.new(m @ Vector((x, y, -half))) for x, y in points_xy]
        n = len(points_xy)
        faces = [self.bm.faces.new(top), self.bm.faces.new(list(reversed(bottom)))]
        for i in range(n):
            j = (i + 1) % n
            faces.append(self.bm.faces.new((top[i], top[j], bottom[j], bottom[i])))
        for f in faces:
            f.material_index = self._idx(mat)
            f.smooth = False


BUILDERS = {}


def prop(anchor_id):
    def register(fn):
        BUILDERS[anchor_id] = fn
        return fn
    return register


def finish_prop(b, item, col):
    """Bake the real compass bearing into vertices, then centre XY and floor Z."""
    compass = COMPASS[item["ldd_cardinal"]]
    rotation = Matrix.Rotation(rad(compass["turn_z_deg"]), 3, "Z")
    for v in b.bm.verts:
        v.co = rotation @ v.co
    meta = {
        "ldd_level": item["ldd_level"],
        "ldd_level_id": item["ldd_level_id"],
        "ldd_cardinal": compass["cardinal"],
        "ldd_anchor_id": item["ldd_anchor_id"],
        "ldd_motif": item["ldd_motif"],
        "ldd_bearing_deg": compass["bearing_deg"],
        "ldd_facing_axis": compass["axis"],
        "ldd_description": item["description"],
        "ldd_version": "v1",
    }
    return b.finish(item["asset"], col, meta, center_xy=True)


# ---------------------------------------------------------------------------
# 01  LVL_ride  (Ride, xod) - motorcycle / highway
# ---------------------------------------------------------------------------

@prop("ride_n_north_pass_marker")
def build_ride_n(item, col):
    b = PropBuilder("stone_blue", "stone_cool", "cold_slate", "ice_pale", "steel", "emit_ride_cyanish")
    # Wind-scoured granite foot: one low hex plinth and three shoulder rocks.
    b.cyl(0.30, 0.14, (0, 0, 0.07), segments=6, mat="stone_cool")
    b.ico(1, (0.31, 0.27, 0.15), (0.02, 0.02, 0.135), (rad(4), rad(-6), rad(14)), mat="stone_blue")
    b.ico(1, (0.155, 0.13, 0.10), (-0.245, -0.09, 0.10), (rad(-6), rad(15), rad(20)), mat="stone_cool")
    b.ico(1, (0.12, 0.11, 0.085), (0.25, 0.075, 0.085), (rad(8), 0, rad(-18)), mat="stone_blue")
    # Angular obelisk stele, silhouette like a pass between two shoulders.
    outline = [(-0.16, 0.0), (0.16, 0.0), (0.10, 0.68), (0.098, 1.16), (0.0, 1.58), (-0.098, 1.16), (-0.10, 0.68)]
    b.prism(outline, 0.215, mat="cold_slate", loc=(0, 0, 0.235))
    b.cyl(0.182, 0.065, (0, 0, 0.262), segments=6, mat="steel", r2=0.158)
    # Three raised ice chevrons on the cold forward face.
    for i, z in enumerate((0.545, 0.725, 0.905)):
        half = 0.070 - i * 0.007
        b.bar((-half, -0.132, z), (0.0, -0.132, z + 0.075), 0.040, 0.038, "ice_pale")
        b.bar((half, -0.132, z), (0.0, -0.132, z + 0.075), 0.040, 0.038, "ice_pale")
    # Tiny faceted summit crystal, the only emissive accent.
    b.ico(1, (0.058, 0.050, 0.108), (0.0, -0.012, 1.848), (rad(5), rad(11), rad(18)), mat="emit_ride_cyanish")
    return finish_prop(b, item, col)


@prop("ride_s_southern_exit_reflector")
def build_ride_s(item, col):
    b = PropBuilder("asphalt", "rubber", "charcoal", "steel_light", "hazard_yellow", "ivory", "emit_ride_amber")
    # Weighted wedge foot with rubber pad and a bolted post socket.
    b.slab([(-0.24, -0.18), (0.24, -0.18), (0.205, 0.18), (-0.205, 0.18)], 0.095, mat="asphalt", loc=(0, 0, 0.0475))
    b.cube((0.38, 0.29, 0.045), (0, 0.005, 0.105), mat="rubber")
    b.cyl(0.090, 0.065, (0, 0.012, 0.148), segments=8, mat="steel_light")
    # Reflective yellow delineator post with two charcoal visibility bands.
    b.limb((0, 0.016, 0.14), (0, 0.016, 0.59), 0.050, 0.040, segments=8, mat="hazard_yellow")
    b.limb((0, 0.016, 0.245), (0, 0.016, 0.305), 0.052, 0.050, segments=8, mat="charcoal")
    b.limb((0, 0.016, 0.405), (0, 0.016, 0.452), 0.048, 0.046, segments=8, mat="charcoal")
    # Chamfered reflective head, dark bezel and ivory face.
    head = [(-0.135, -0.175), (0.135, -0.175), (0.17, -0.14), (0.17, 0.14), (0.135, 0.175), (-0.135, 0.175), (-0.17, 0.14), (-0.17, -0.14)]
    face = [(-0.115, -0.155), (0.115, -0.155), (0.15, -0.12), (0.15, 0.12), (0.115, 0.155), (-0.115, 0.155), (-0.15, 0.12), (-0.15, -0.12)]
    b.prism(head, 0.090, mat="charcoal", loc=(0, 0.0, 0.615))
    b.prism(face, 0.032, mat="ivory", loc=(0, -0.054, 0.615))
    # Twin warm exit reflectors, vertically stacked.
    for z in (0.669, 0.561):
        b.cyl(0.050, 0.032, (0, -0.081, z), segments=10, rot=(PI / 2, 0, 0), mat="emit_ride_amber")
        b.cyl(0.060, 0.018, (0, -0.076, z), segments=10, rot=(PI / 2, 0, 0), mat="steel_light")
    # Low-visibility chevron marks on the ballast foot.
    b.bar((-0.185, -0.181, 0.026), (-0.085, -0.181, 0.088), 0.037, 0.022, "hazard_yellow")
    b.bar((-0.085, -0.181, 0.026), (0.015, -0.181, 0.088), 0.037, 0.022, "hazard_yellow")
    return finish_prop(b, item, col)


@prop("ride_e_sunrise_shoulder_pylon")
def build_ride_e(item, col):
    b = PropBuilder("concrete_dark", "concrete", "steel", "cold_slate", "ivory", "brass_aged", "dusk_plum", "sunrise_sand", "emit_ride_sunrise")
    # Stepped concrete shoulder footing.
    b.slab([(-0.29, -0.20), (0.29, -0.20), (0.24, 0.20), (-0.24, 0.20)], 0.075, mat="concrete_dark", loc=(0, 0, 0.0375))
    b.cube((0.42, 0.30, 0.070), (0, 0, 0.105), mat="concrete")
    # Slanted steel pylon, tallest at the sunrise-facing edge.
    b.prism([(-0.215, 0.0), (0.215, 0.0), (0.112, 1.30), (-0.075, 1.60)], 0.185, mat="steel", loc=(0, 0.0, 0.125))
    # Warm horizon strata inset low on the face.
    b.cube((0.285, 0.028, 0.060), (0, -0.103, 0.41), mat="dusk_plum")
    b.cube((0.235, 0.028, 0.050), (0, -0.103, 0.50), mat="sunrise_sand")
    # Rising sun disc within an ivory halo.
    b.torus(0.108, 0.022, (0, -0.108, 1.005), (PI / 2, 0, 0), major=12, minor=3, mat="ivory")
    b.cyl(0.071, 0.036, (0, -0.112, 1.005), segments=10, rot=(PI / 2, 0, 0), mat="emit_ride_sunrise")
    for x in (-0.111, 0.111):
        b.cyl(0.018, 0.036, (x, -0.116, 1.005), segments=6, rot=(PI / 2, 0, 0), mat="brass_aged")
    # Small cooling slots near the slanted crown.
    for z, w in ((1.23, 0.118), (1.32, 0.093)):
        b.cube((w, 0.024, 0.027), (0.011, -0.099, z), mat="cold_slate")
    return finish_prop(b, item, col)


@prop("ride_w_dusk_crosswind_baffle")
def build_ride_w(item, col):
    b = PropBuilder("iron", "steel", "concrete_dark", "dusk_plum", "dusk_mauve", "dusk_heather", "dusk_lilac")
    # Two ballasted footings and slightly raked side posts.
    for side in (-1.0, 1.0):
        b.cube((0.20, 0.30, 0.078), (side * 0.435, 0.02, 0.039), mat="concrete_dark")
        b.bar((side * 0.44, 0.052, 0.07), (side * 0.395, 0.075, 0.985), 0.064, 0.072, "steel")
        b.cube((0.082, 0.095, 0.044), (side * 0.395, 0.075, 1.002), mat="iron")
    # Rear tie bar gives the baffle a rigid frame.
    b.cube((0.80, 0.055, 0.060), (0, 0.095, 0.42), mat="iron")
    # Four pitched alloy louvres, deep plum at the base fading to dusk lilac.
    for z, width, height, material in (
        (0.295, 0.865, 0.145, "dusk_plum"),
        (0.478, 0.810, 0.137, "dusk_mauve"),
        (0.655, 0.750, 0.130, "dusk_heather"),
        (0.825, 0.675, 0.118, "dusk_lilac"),
    ):
        b.cube((width, 0.058, height), (0, 0.015, z), (rad(26), 0, 0), mat=material)
    # Two small dusk facets on the post crowns.
    for side in (-1.0, 1.0):
        b.ico(1, (0.030, 0.026, 0.038), (side * 0.395, 0.075, 1.048), mat="dusk_lilac")
    return finish_prop(b, item, col)


# ---------------------------------------------------------------------------
# 02  LVL_barNight  (BarNight, xcb) - late bar
# ---------------------------------------------------------------------------

@prop("bar_n_backbar_neon_column")
def build_bar_n(item, col):
    b = PropBuilder("espresso", "walnut_dark", "walnut_warm", "burgundy_dark", "brass", "brass_aged", "amber_glass", "emit_bar_neon")
    # Stepped dark timber plinth with brass shoes.
    b.cube((0.49, 0.40, 0.075), (0, 0, 0.0375), mat="espresso")
    b.cube((0.42, 0.34, 0.060), (0, 0, 0.105), mat="walnut_dark")
    b.cyl(0.185, 0.070, (0, 0, 0.205), segments=10, mat="brass_aged", r2=0.165)
    # Fluted-look lacquer pilaster, faceted at low poly.
    b.cyl(0.158, 1.36, (0, 0, 0.875), segments=10, mat="espresso")
    for x in (-0.092, -0.046, 0.0, 0.046, 0.092):
        # slim warm walnut flutes catch light on the forward half
        b.bar((x, -0.149, 0.25), (x, -0.149, 1.44), 0.016, 0.026, "walnut_dark")
    # Brass capital and faceted amber finial.
    b.cyl(0.180, 0.085, (0, 0, 1.545), segments=10, mat="brass", r2=0.198)
    b.cube((0.36, 0.34, 0.045), (0, 0, 1.605), mat="walnut_dark")
    b.cube((0.31, 0.30, 0.032), (0, 0, 1.642), mat="brass_aged")
    b.ico(1, (0.075, 0.065, 0.105), (0, 0, 1.735), (rad(4), rad(7), rad(18)), mat="amber_glass")
    # Recessed dark front panel and one warm folded neon ribbon.
    b.cube((0.108, 0.034, 1.125), (0, -0.151, 0.885), mat="burgundy_dark")
    path = [(-0.052, -0.176, 0.375), (-0.052, -0.176, 0.875), (0.052, -0.176, 1.035), (0.052, -0.176, 1.37)]
    for p, q in zip(path[:-1], path[1:]):
        b.limb(p, q, 0.0185, 0.0185, segments=6, mat="emit_bar_neon")
    # Tiny brass ribbon clips at both ends.
    for z in (0.36, 1.386):
        b.cyl(0.031, 0.028, (0, -0.176, z), segments=8, rot=(PI / 2, 0, 0), mat="brass_aged")
    return finish_prop(b, item, col)


@prop("bar_s_threshold_mat_step")
def build_bar_s(item, col):
    b = PropBuilder("espresso", "walnut_dark", "walnut_warm", "burgundy", "burgundy_dark", "brass", "brass_aged")
    # Two shallow timber tiers make a low threshold step.
    b.slab([(-0.61, -0.23), (0.61, -0.23), (0.58, 0.205), (-0.58, 0.205)], 0.085, mat="espresso", loc=(0, 0, 0.0425))
    b.slab([(-0.555, -0.195), (0.555, -0.195), (0.525, 0.165), (-0.525, 0.165)], 0.060, mat="walnut_warm", loc=(0, 0, 0.108))
    # Brass nosing wraps the exposed front riser.
    b.cube((1.065, 0.040, 0.058), (0, -0.183, 0.112), mat="brass")
    for x in (-0.48, 0.48):
        b.cube((0.036, 0.034, 0.050), (x, -0.183, 0.112), mat="brass_aged")
    # Burgundy ribbed mat set into the upper tread.
    b.cube((1.015, 0.305, 0.034), (0, -0.004, 0.154), mat="burgundy")
    for y in (-0.086, -0.044, -0.002, 0.040, 0.082):
        b.cube((0.835, 0.024, 0.017), (0, y, 0.174), mat="burgundy_dark")
    # Slim brass inlay stripes border the ribs.
    for y in (-0.119, 0.113):
        b.cube((0.80, 0.012, 0.018), (0, y, 0.174), mat="brass")
    # Brass end brackets pin the mat at both ends.
    for x in (-0.466, 0.466):
        b.cube((0.038, 0.268, 0.021), (x, -0.004, 0.175), mat="brass_aged")
    return finish_prop(b, item, col)


@prop("bar_e_tap_rail_halo")
def build_bar_e(item, col):
    b = PropBuilder("marble_dark", "brass", "brass_aged", "steel_light", "ivory", "burgundy", "emit_bar_amber")
    # Dark marble foot with a brass shoulder.
    b.cyl(0.245, 0.055, (0, 0, 0.0275), segments=10, mat="marble_dark")
    b.cyl(0.205, 0.032, (0, 0, 0.070), segments=10, mat="brass_aged")
    # Twin brass uprights flare out to cradle the halo at its equator.
    for side in (-1.0, 1.0):
        b.limb((side * 0.168, 0.0, 0.080), (side * 0.225, -0.005, 0.860), 0.029, 0.025, segments=8, mat="brass")
        b.ico(1, (0.045, 0.045, 0.040), (side * 0.172, 0.0, 0.094), mat="brass_aged")
    # Brass halo and a slender amber diffuser nestled inside it.
    b.torus(0.225, 0.027, (0, -0.006, 0.86), (PI / 2, 0, 0), major=12, minor=4, mat="brass")
    b.torus(0.186, 0.014, (0, -0.032, 0.86), (PI / 2, 0, 0), major=12, minor=3, mat="emit_bar_amber")
    # Low brass tap rail between the uprights, with turned end finials.
    b.limb((-0.225, -0.022, 0.385), (0.225, -0.022, 0.385), 0.024, 0.024, segments=8, mat="brass_aged")
    for side in (-1.0, 1.0):
        b.ico(1, (0.034, 0.034, 0.034), (side * 0.237, -0.022, 0.385), mat="brass")
    # Two compact draft taps with faceted handles inside the halo.
    for side, handle_mat in ((-1.0, "ivory"), (1.0, "burgundy")):
        x = side * 0.095
        b.cyl(0.029, 0.275, (x, 0.030, 0.220), segments=8, mat="brass_aged", r2=0.025)
        b.limb((x, 0.030, 0.505), (x, -0.020, 0.590), 0.026, 0.022, segments=6, mat="steel_light")
        b.limb((x, 0.030, 0.552), (x, 0.012, 0.682), 0.050, 0.038, segments=6, mat=handle_mat)
        b.cyl(0.036, 0.022, (x, 0.030, 0.365), segments=8, mat="brass")
    return finish_prop(b, item, col)


@prop("bar_w_booth_corner_sconce")
def build_bar_w(item, col):
    b = PropBuilder("espresso", "walnut_dark", "walnut_warm", "burgundy", "burgundy_dark", "brass", "brass_aged", "emit_bar_amber")
    # Low booth-corner plinth with brass step.
    b.cube((0.53, 0.42, 0.080), (0, 0, 0.040), mat="espresso")
    b.cyl(0.268, 0.042, (0, 0, 0.098), segments=8, mat="brass_aged")
    # Rounded booth-corner column upholstered in burgundy velvet.
    b.cyl(0.242, 0.555, (0, 0, 0.392), segments=8, mat="burgundy")
    # Quilted diamond buttons on the forward face.
    for x, z in ((0.0, 0.29), (-0.090, 0.36), (0.090, 0.36), (0.0, 0.43), (-0.090, 0.50), (0.090, 0.50), (0.0, 0.575)):
        b.ico(1, (0.025, 0.018, 0.025), (x, -0.236, z), mat="brass")
    # Darker piping near the foot and a walnut crown with brass band.
    b.cyl(0.247, 0.032, (0, 0, 0.168), segments=8, mat="burgundy_dark")
    b.cyl(0.262, 0.074, (0, 0, 0.706), segments=8, mat="walnut_warm")
    b.cyl(0.268, 0.030, (0, 0, 0.714), segments=8, mat="brass_aged")
    b.cube((0.47, 0.39, 0.050), (0, 0, 0.748), mat="walnut_dark")
    # Curved brass gooseneck arm reaching forward over the booth corner.
    b.limb((0.0, 0.060, 0.750), (-0.118, 0.020, 0.920), 0.029, 0.026, segments=8, mat="brass")
    b.limb((-0.118, 0.020, 0.920), (0.0, -0.100, 1.115), 0.026, 0.023, segments=8, mat="brass")
    b.ico(1, (0.045, 0.042, 0.042), (-0.118, 0.020, 0.920), mat="brass_aged")
    # Dim amber faceted sconce shade, capped in brass.
    b.cyl(0.112, 0.220, (0.0, -0.100, 1.000), segments=8, mat="emit_bar_amber", r2=0.048)
    b.cyl(0.060, 0.045, (0.0, -0.100, 1.119), segments=8, mat="brass", r2=0.050)
    b.ico(1, (0.030, 0.030, 0.040), (0.0, -0.100, 1.168), mat="brass")
    b.ico(1, (0.026, 0.026, 0.038), (0.0, -0.100, 0.872), mat="brass_aged")
    return finish_prop(b, item, col)


# BUILDERS_INSERT


def load_manifest():
    with open(MANIFEST_PATH, "r", encoding="utf-8") as handle:
        return json.load(handle)


def _reset_scene_artifacts():
    old = bpy.data.scenes.get(SCENE_NAME)
    if old is not None:
        for obj in list(old.objects):
            bpy.data.objects.remove(obj, do_unlink=True)
        bpy.data.scenes.remove(old)
    for col in list(bpy.data.collections):
        if col.name.startswith("LVL_") and col.name.endswith("_NSEW"):
            bpy.data.collections.remove(col)
    master = bpy.data.collections.get(ROOT_COLLECTION)
    if master is not None and master.users == 0:
        bpy.data.collections.remove(master)
    manifest = load_manifest()
    for item in manifest:
        mesh = bpy.data.meshes.get(item["asset"])
        if mesh is not None and mesh.users == 0:
            bpy.data.meshes.remove(mesh)


def _fbx_export(obj, path):
    for other in bpy.context.view_layer.objects:
        other.select_set(False)
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.export_scene.fbx(
        filepath=path,
        use_selection=True,
        object_types={"MESH"},
        axis_forward="-Z",
        axis_up="Y",
        apply_unit_scale=True,
        apply_scale_options="FBX_SCALE_ALL",
        bake_space_transform=False,
        global_scale=1.0,
        use_mesh_modifiers=True,
        mesh_smooth_type="FACE",
        use_tspace=False,
        use_custom_props=True,
        add_leaf_bones=False,
        bake_anim=False,
        path_mode="AUTO",
        embed_textures=False,
    )


def generate():
    os.makedirs(FBX_DIR, exist_ok=True)
    manifest = load_manifest()
    if len(manifest) != 44:
        raise RuntimeError("Manifest must contain 44 items")
    missing = [item["ldd_anchor_id"] for item in manifest if item["ldd_anchor_id"] not in BUILDERS]
    if missing:
        raise RuntimeError("Missing builders: %s" % ", ".join(missing))

    previous_scene = bpy.context.window.scene if bpy.context.window is not None else None
    _reset_scene_artifacts()
    scene = bpy.data.scenes.new(SCENE_NAME)
    bpy.context.window.scene = scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0
    scene.unit_settings.length_unit = "METERS"
    scene.render.fps = 30
    root = bpy.data.collections.new(ROOT_COLLECTION)
    scene.collection.children.link(root)
    bpy.context.view_layer.update()

    collections = {}
    for item in manifest:
        level = item["ldd_level"]
        if level not in collections:
            col = bpy.data.collections.new(level + "_NSEW")
            root.children.link(col)
            collections[level] = col

    objects = []
    for item in manifest:
        col = collections[item["ldd_level"]]
        obj = BUILDERS[item["ldd_anchor_id"]](item, col)
        objects.append(obj)
    bpy.context.view_layer.update()

    report = {
        "schema": "ldd.eleven_worlds_nsew.report.v1",
        "generated_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "blender": bpy.app.version_string,
        "scene": SCENE_NAME,
        "root_collection": ROOT_COLLECTION,
        "blend": BLEND_PATH,
        "manifest": MANIFEST_PATH,
        "fbx_dir": FBX_DIR,
        "compass_convention": {
            "blender_world": "+Y = North, +X = East, -Y = South, -X = West; Z up",
            "bearing_reference": "degrees clockwise from North (+Y)",
            "authoring": "front authored toward local -Y; bearing baked into mesh vertices around Z before pivot centring",
            "object_rotation_deg": [0.0, 0.0, 0.0],
            "note": "display grid locations are only for gallery inspection; FBX files are exported at the origin",
        },
        "wasm_policy": {
            "textures": 0,
            "alpha_or_transparent_materials": 0,
            "emission_strength_cap": EMISSION_CAP,
            "shading": "flat faces only",
            "materials": "shared opaque Principled palette across the set",
        },
        "levels": [],
        "props": [],
    }
    for level, col in collections.items():
        sample = next(i for i in manifest if i["ldd_level"] == level)
        report["levels"].append({
            "level": level, "level_id": sample["ldd_level_id"], "level_short": sample["ldd_level_short"],
            "collection": col.name, "assets": [i["asset"] for i in manifest if i["ldd_level"] == level],
        })

    # A gallery grid: 4 compass columns (N S E W) x 11 world rows.  It is only
    # a display layout; each FBX is exported later at (0, 0, 0) with the true
    # cardinal bearing baked into its geometry.
    col_spacing, row_spacing = 1.75, 2.35
    display_slots = {}
    for index, item in enumerate(manifest):
        row, colidx = divmod(index, 4)
        display_slots[item["asset"]] = ((colidx - 1.5) * col_spacing, (5.0 - row) * row_spacing, 0.0)

    flat_ok = True
    for index, (item, obj) in enumerate(zip(manifest, objects)):
        mesh = obj.data
        mesh.calc_loop_triangles()
        if any(p.use_smooth for p in mesh.polygons):
            flat_ok = False
        xs = [v.co.x for v in mesh.vertices]
        ys = [v.co.y for v in mesh.vertices]
        zs = [v.co.z for v in mesh.vertices]
        mn = [min(xs), min(ys), min(zs)]
        mx = [max(xs), max(ys), max(zs)]
        emissive = []
        for mat in mesh.materials:
            bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
            strength = float(bsdf.inputs["Emission Strength"].default_value)
            if strength > 0.0:
                emissive.append({"material": mat.name, "strength": round(strength, 4)})
        emissive_tris = sum(len(p.vertices) - 2 for p in mesh.polygons if mesh.materials[p.material_index].name in {e["material"] for e in emissive}) if emissive else 0
        entry = {
            "index": index,
            "asset": obj.name,
            "ldd_level": item["ldd_level"],
            "ldd_level_short": item["ldd_level_short"],
            "ldd_level_id": item["ldd_level_id"],
            "ldd_cardinal": item["ldd_cardinal"],
            "ldd_bearing_deg": item["ldd_bearing_deg"],
            "ldd_facing_axis": item["ldd_facing_axis"],
            "ldd_front_vector": COMPASS[item["ldd_cardinal"]]["vector"],
            "ldd_anchor_id": item["ldd_anchor_id"],
            "ldd_motif": item["ldd_motif"],
            "description": item["description"],
            "collection": collections[item["ldd_level"]].name,
            "vertices": len(mesh.vertices),
            "edges": len(mesh.edges),
            "polygons": len(mesh.polygons),
            "triangles": len(mesh.loop_triangles),
            "flat_shaded": not any(p.use_smooth for p in mesh.polygons),
            "material_slots": len(mesh.materials),
            "materials": [m.name for m in mesh.materials],
            "emissive_materials": emissive,
            "emissive_triangles": emissive_tris,
            "max_emission_strength": max([e["strength"] for e in emissive], default=0.0),
            "textures": len(bpy.data.images) and sum(1 for m in mesh.materials for n in m.node_tree.nodes if n.type == "TEX_IMAGE"),
            "bounds_min_m": [round(v, 5) for v in mn],
            "bounds_max_m": [round(v, 5) for v in mx],
            "size_m": [round(mx[k] - mn[k], 5) for k in range(3)],
            "pivot": "bottom-center, mesh-local (0,0,0)",
            "pivot_xy_error_m": round(max(abs(mn[0] + mx[0]), abs(mn[1] + mx[1])) / 2.0, 6),
            "pivot_floor_error_m": round(abs(mn[2]), 7),
            "object_rotation_euler_rad": [round(v, 7) for v in obj.rotation_euler],
            "object_scale": [round(v, 7) for v in obj.scale],
            "display_location_m": [round(v, 4) for v in display_slots[obj.name]],
        }
        report["props"].append(entry)

    # Export all 44 from the origin.  Each FBX contains exactly one mesh.
    for obj, entry in zip(objects, report["props"]):
        obj.location = (0.0, 0.0, 0.0)
        bpy.context.view_layer.update()
        fbx_path = os.path.join(FBX_DIR, obj.name + ".fbx")
        _fbx_export(obj, fbx_path)
        entry["fbx"] = fbx_path
        entry["fbx_bytes"] = os.path.getsize(fbx_path)
        entry["fbx_up_axis"] = "Y"
        entry["fbx_at_origin"] = True

    # Gallery presentation only.
    for obj in objects:
        obj.location = display_slots[obj.name]
    for other in bpy.context.view_layer.objects:
        other.select_set(False)
    objects[0].select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    bpy.context.view_layer.update()

    unique_mats = sorted({m for p in report["props"] for m in p["materials"]})
    emitted = sorted({e["material"] for p in report["props"] for e in p["emissive_materials"]})
    report["totals"] = {
        "props": len(report["props"]),
        "levels": len(report["levels"]),
        "vertices": sum(p["vertices"] for p in report["props"]),
        "triangles": sum(p["triangles"] for p in report["props"]),
        "fbx_files": len(report["props"]),
        "fbx_bytes": sum(p["fbx_bytes"] for p in report["props"]),
        "unique_materials": len(unique_mats),
        "materials_used": unique_mats,
        "emissive_materials_used": emitted,
        "max_emission_strength": max(p["max_emission_strength"] for p in report["props"]),
        "min_triangles_single_prop": min(p["triangles"] for p in report["props"]),
        "max_triangles_single_prop": max(p["triangles"] for p in report["props"]),
        "mean_triangles_single_prop": round(sum(p["triangles"] for p in report["props"]) / 44.0, 2),
        "all_flat_shaded": flat_ok,
        "all_pivots_valid": all(p["pivot_xy_error_m"] <= 1e-5 and p["pivot_floor_error_m"] <= 1e-6 for p in report["props"]),
        "all_object_rotations_identity": all(max(abs(v) for v in p["object_rotation_euler_rad"]) <= 1e-6 for p in report["props"]),
        "textures_used": sum(p["textures"] for p in report["props"]),
    }
    report["unreal_imported"] = False

    if os.path.exists(BLEND_PATH):
        os.remove(BLEND_PATH)
    bpy.data.libraries.write(BLEND_PATH, {scene}, path_remap="NONE", fake_user=False, compress=True)
    report["write_mode"] = "bpy.data.libraries.write of the isolated LDD_ElevenWorldsNSEW scene"
    report["blend_bytes"] = os.path.getsize(BLEND_PATH)
    with open(REPORT_PATH, "w", encoding="utf-8", newline="\n") as handle:
        json.dump(report, handle, indent=2, ensure_ascii=False)
        handle.write("\n")

    if previous_scene is not None and previous_scene != scene and previous_scene.name in bpy.data.scenes:
        try:
            bpy.context.window.scene = previous_scene
        except Exception:
            pass
    print("ELEVEN_WORLDS_NSEW_OK", len(objects), "props", report["totals"]["triangles"], "tris", report["totals"]["fbx_files"], "FBX")
    return report


if __name__ == "__main__":
    generate()
