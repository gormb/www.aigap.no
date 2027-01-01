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
    "medical_ochre": ("#BFA65F", 0.16, 0.42),
    "medical_green": ("#4FA58E", 0.12, 0.42),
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

    def finish(self, name, collection, meta, center_xy=True):
        """Drop declared-but-unused palette entries to keep FBX material slots lean."""
        used = sorted({f.material_index for f in self.bm.faces})
        remap = {old: new for new, old in enumerate(used)}
        for f in self.bm.faces:
            f.material_index = remap[f.material_index]
        self.materials = [self.materials[i] for i in used]
        return super().finish(name, collection, meta, center_xy=center_xy)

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


# ---------------------------------------------------------------------------
# 03  LVL_coastSun  (CoastSun, xbd) - coast / recovery
# ---------------------------------------------------------------------------

@prop("coast_n_outer_skerry_beacon")
def build_coast_n(item, col):
    b = PropBuilder("wet_teal", "basalt_wet", "stone_cool", "bleached_granite", "offwhite", "sea_teal", "iron", "copper", "emit_coast_lantern")
    # Low tidal apron and jagged skerry teeth, all opaque.
    b.ico(1, (0.49, 0.44, 0.125), (0.0, 0.02, 0.105), (rad(3), rad(-4), rad(12)), mat="wet_teal")
    b.ico(1, (0.30, 0.27, 0.24), (-0.235, 0.08, 0.215), (rad(8), rad(-10), rad(25)), mat="stone_cool")
    b.ico(1, (0.26, 0.24, 0.205), (0.245, 0.06, 0.185), (rad(-5), rad(12), rad(-18)), mat="basalt_wet")
    b.ico(1, (0.20, 0.19, 0.15), (0.07, -0.235, 0.145), (rad(12), rad(8), rad(30)), mat="stone_cool")
    b.ico(1, (0.185, 0.17, 0.13), (-0.13, 0.235, 0.135), (rad(4), rad(-15), rad(40)), mat="bleached_granite")
    # Round stone caisson and tapered bleached beacon tower.
    b.cyl(0.255, 0.18, (0, 0, 0.315), segments=8, mat="stone_cool", r2=0.235)
    b.cyl(0.168, 1.16, (0, 0, 0.97), segments=8, mat="offwhite", r2=0.098)
    # Two sea-teal daymark bands follow the taper.
    b.cyl(0.159, 0.150, (0, 0, 0.690), segments=8, mat="sea_teal")
    b.cyl(0.123, 0.125, (0, 0, 1.265), segments=8, mat="sea_teal")
    b.cube((0.074, 0.035, 0.135), (0, -0.154, 0.545), mat="wet_teal")
    # Gallery deck with a thin rail, lantern room and copper cap.
    b.cyl(0.140, 0.055, (0, 0, 1.572), segments=8, mat="iron")
    b.torus(0.133, 0.011, (0, 0, 1.678), major=10, minor=3, mat="iron")
    for dx, dy in ((0.125, 0.0), (-0.125, 0.0), (0.0, 0.125), (0.0, -0.125)):
        b.limb((dx, dy, 1.594), (dx, dy, 1.678), 0.010, 0.010, segments=6, mat="iron")
    b.cyl(0.086, 0.050, (0, 0, 1.624), segments=8, mat="iron", r2=0.090)
    b.cyl(0.082, 0.175, (0, 0, 1.728), segments=8, mat="emit_coast_lantern", r2=0.070)
    b.cyl(0.106, 0.098, (0, 0, 1.860), segments=8, mat="copper", r2=0.026)
    b.ico(1, (0.032, 0.032, 0.050), (0, 0, 1.925), mat="copper")
    return finish_prop(b, item, col)


@prop("coast_s_beach_path_cairn")
def build_coast_s(item, col):
    b = PropBuilder("sand_dark", "granite_warm", "stone_warm", "bleached_granite", "fab_coral")
    # Five hand-balanced stones, darker and wetter at the base.
    b.ico(1, (0.310, 0.280, 0.160), (0.0, 0.0, 0.145), (rad(4), rad(-6), rad(14)), mat="sand_dark")
    b.ico(1, (0.245, 0.220, 0.125), (0.035, 0.01, 0.365), (rad(-8), rad(6), rad(32)), mat="granite_warm")
    b.ico(1, (0.195, 0.175, 0.105), (-0.030, 0.015, 0.565), (rad(5), rad(-9), rad(-20)), mat="stone_warm")
    b.ico(1, (0.148, 0.135, 0.090), (0.025, 0.0, 0.735), (rad(-5), rad(8), rad(18)), mat="granite_warm")
    b.ico(1, (0.105, 0.095, 0.075), (-0.015, 0.0, 0.860), (rad(4), rad(-5), rad(36)), mat="bleached_granite")
    # Muted coral path ribbon wrapped around the third stone, two loose tails.
    b.torus(0.192, 0.022, (-0.030, 0.015, 0.572), (rad(5), rad(-9), rad(-20)), major=10, minor=3, mat="fab_coral")
    b.ico(1, (0.042, 0.035, 0.036), (0.145, -0.120, 0.565), (rad(10), rad(-8), rad(12)), mat="fab_coral")
    b.bar((0.152, -0.142, 0.548), (0.190, -0.182, 0.440), 0.040, 0.019, "fab_coral")
    b.bar((0.148, -0.142, 0.550), (0.118, -0.185, 0.475), 0.032, 0.018, "fab_coral")
    return finish_prop(b, item, col)


@prop("coast_e_morning_tide_buoy")
def build_coast_e(item, col):
    b = PropBuilder("wet_teal", "sun_coral", "iron", "offwhite", "seafoam", "sea_teal", "copper", "emit_coast_lantern")
    # Low opaque waterline flare and classic taper-hulled navigation buoy.
    b.cyl(0.335, 0.090, (0, 0, 0.045), segments=10, mat="wet_teal", r2=0.360)
    b.cyl(0.310, 0.370, (0, 0, 0.275), segments=10, mat="sun_coral", r2=0.235)
    b.cyl(0.250, 0.075, (0, 0, 0.470), segments=10, mat="iron")
    b.cyl(0.222, 0.530, (0, 0, 0.770), segments=10, mat="offwhite", r2=0.085)
    b.cyl(0.202, 0.108, (0, 0, 0.618), segments=10, mat="seafoam")
    b.cyl(0.167, 0.045, (0, 0, 0.752), segments=10, mat="sea_teal")
    # Compact low-glow morning lamp with a copper weather cap and mast.
    b.cyl(0.102, 0.048, (0, 0, 1.041), segments=8, mat="iron")
    b.cyl(0.078, 0.126, (0, 0, 1.114), segments=8, mat="emit_coast_lantern", r2=0.064)
    b.cyl(0.106, 0.096, (0, 0, 1.223), segments=8, mat="copper", r2=0.028)
    b.limb((0, 0, 1.266), (0, 0, 1.405), 0.019, 0.010, segments=6, mat="copper")
    b.ico(1, (0.027, 0.027, 0.030), (0, 0, 1.411), mat="copper")
    # Small iron lifting lugs on the shoulders.
    for side in (-1.0, 1.0):
        b.ico(1, (0.040, 0.035, 0.033), (side * 0.233, 0.0, 0.486), mat="iron")
    return finish_prop(b, item, col)


@prop("coast_w_sunset_horizon_rock_fin")
def build_coast_w(item, col):
    b = PropBuilder("wet_teal", "basalt_wet", "stone_warm", "terracotta", "dune_mauve", "sunlit_rim")
    # Shallow dark-teal tide apron and wet basalt teeth around the fin foot.
    b.cyl(0.505, 0.058, (0, 0, 0.029), segments=10, mat="wet_teal")
    b.ico(1, (0.44, 0.35, 0.155), (0.01, 0.02, 0.132), (rad(3), rad(-4), rad(10)), mat="basalt_wet")
    b.ico(1, (0.235, 0.205, 0.135), (-0.325, -0.055, 0.105), (rad(8), rad(12), rad(-22)), mat="stone_warm")
    b.ico(1, (0.210, 0.195, 0.120), (0.335, -0.035, 0.098), (rad(-6), rad(10), rad(18)), mat="basalt_wet")
    # Leaning terracotta sea-stack sail.
    main = [(-0.42, 0.0), (-0.39, 0.22), (-0.30, 0.58), (-0.17, 0.98), (-0.02, 1.40), (0.075, 1.22), (0.16, 0.88), (0.26, 0.60), (0.36, 0.24), (0.40, 0.0)]
    b.prism(main, 0.240, mat="terracotta", loc=(0, 0.030, 0.035))
    # Dusky mauve buttress flake welded to the forward-left face.
    buttress = [(-0.46, 0.0), (-0.43, 0.26), (-0.35, 0.56), (-0.25, 0.78), (-0.18, 0.60), (-0.16, 0.32), (-0.12, 0.0)]
    b.prism(buttress, 0.190, mat="dune_mauve", loc=(0, 0.0, 0.025))
    # Warm sunlit sandstone rim riding the right-hand ridge.
    rim = [(0.020, 1.250), (0.102, 1.077), (0.214, 0.666), (0.170, 0.672), (0.052, 1.058), (-0.035, 1.220)]
    b.prism(rim, 0.046, mat="sunlit_rim", loc=(0, -0.110, 0.035))
    return finish_prop(b, item, col)


# ---------------------------------------------------------------------------
# 04  LVL_court  (Court, xrm) - court / friction
# ---------------------------------------------------------------------------

@prop("court_n_bench_crest_pillar")
def build_court_n(item, col):
    b = PropBuilder("court_green", "court_stone", "stone_cool", "walnut_dark", "walnut_warm", "court_bronze", "brass", "brass_aged", "verdigris", "ivory")
    # Three-step painted-stone and timber courtroom plinth.
    b.cube((0.66, 0.52, 0.110), (0, 0, 0.055), mat="court_green")
    b.cube((0.56, 0.44, 0.085), (0, 0, 0.1475), mat="court_stone")
    b.cube((0.44, 0.36, 0.060), (0, 0, 0.217), mat="walnut_dark")
    b.cyl(0.172, 0.070, (0, 0, 0.270), segments=8, mat="court_bronze", r2=0.150)
    # Octagonal stone shaft with bronze collars and shallow fluting inlays.
    b.cyl(0.130, 1.165, (0, 0, 0.840), segments=8, mat="court_stone", r2=0.105)
    for x in (-0.062, 0.0, 0.062):
        b.bar((x, -0.114, 0.360), (x * 0.82, -0.096, 1.345), 0.018, 0.020, "stone_cool")
    b.cyl(0.148, 0.060, (0, 0, 1.416), segments=8, mat="court_bronze", r2=0.158)
    # Capital dressed as the rolled crest/back of a judge's bench.
    b.cube((0.585, 0.325, 0.105), (0, 0, 1.495), mat="walnut_dark")
    b.cube((0.61, 0.30, 0.040), (0, 0, 1.562), mat="brass_aged")
    crest = [(-0.285, 0.0), (0.285, 0.0), (0.242, 0.098), (0.108, 0.186), (0.0, 0.238), (-0.108, 0.186), (-0.242, 0.098)]
    b.prism(crest, 0.205, mat="verdigris", loc=(0, 0.0, 1.575))
    # Brass medallion and faceted apex finial.
    b.cyl(0.080, 0.034, (0, -0.112, 1.671), segments=10, rot=(PI / 2, 0, 0), mat="brass")
    b.cyl(0.058, 0.038, (0, -0.119, 1.671), segments=10, rot=(PI / 2, 0, 0), mat="ivory")
    b.cyl(0.023, 0.040, (0, -0.143, 1.671), segments=8, rot=(PI / 2, 0, 0), mat="brass_aged")
    b.ico(1, (0.048, 0.045, 0.062), (0, -0.005, 1.838), mat="brass")
    return finish_prop(b, item, col)


@prop("court_s_gallery_door_rail")
def build_court_s(item, col):
    b = PropBuilder("court_stone", "walnut_dark", "walnut_warm", "brass", "brass_aged", "parchment", "ink")
    # Stone threshold slab under the gallery gate.
    b.slab([(-0.565, -0.205), (0.565, -0.205), (0.535, 0.190), (-0.535, 0.190)], 0.060, mat="court_stone", loc=(0, 0, 0.030))
    # Turned walnut newel posts with brass shoes, collars and faceted finials.
    for side in (-1.0, 1.0):
        x = side * 0.470
        b.cube((0.128, 0.128, 0.055), (x, 0.035, 0.0875), mat="brass_aged")
        b.cube((0.105, 0.105, 0.900), (x, 0.035, 0.510), mat="walnut_dark")
        b.cube((0.122, 0.122, 0.030), (x, 0.035, 0.947), mat="brass")
        b.cyl(0.060, 0.045, (x, 0.035, 0.984), segments=8, mat="walnut_warm", r2=0.048)
        b.ico(1, (0.070, 0.064, 0.076), (x, 0.035, 1.033), mat="brass")
    # Fixed left gallery panel: two brass rails and three slim spindles.
    b.limb((-0.418, 0.010, 0.820), (-0.070, 0.010, 0.820), 0.026, 0.026, segments=8, mat="brass_aged")
    b.limb((-0.418, 0.010, 0.270), (-0.070, 0.010, 0.270), 0.020, 0.020, segments=8, mat="brass_aged")
    for x in (-0.388, -0.296, -0.204, -0.112):
        b.limb((x, 0.010, 0.268), (x, 0.010, 0.820), 0.016, 0.016, segments=6, mat="brass_aged")
    # Swinging gate hinged at the right newel, ajar into the gallery.
    H, Q = (0.420, 0.018, 0.832), (0.005, -0.225, 0.832)
    Hb, Qb = (0.420, 0.018, 0.242), (0.005, -0.225, 0.242)
    b.limb(H, Q, 0.027, 0.027, segments=8, mat="brass")
    b.limb(Hb, Qb, 0.021, 0.021, segments=8, mat="brass")
    for t in (0.16, 0.34, 0.52, 0.70, 0.88):
        x = H[0] + (Q[0] - H[0]) * t
        y = H[1] + (Q[1] - H[1]) * t
        b.limb((x, y, 0.240), (x, y, 0.832), 0.0155, 0.0155, segments=6, mat="brass")
    b.limb(Qb, Q, 0.024, 0.024, segments=8, mat="brass")
    # Brass latch handle on the ajar gate.
    b.limb((0.012, -0.228, 0.650), (-0.080, -0.236, 0.650), 0.019, 0.015, segments=6, mat="brass_aged")
    b.ico(1, (0.029, 0.029, 0.029), (-0.085, -0.236, 0.650), mat="brass_aged")
    # Small parchment notice pinned to the fixed panel.
    b.cube((0.105, 0.014, 0.070), (-0.248, -0.006, 0.740), mat="parchment")
    b.cube((0.064, 0.006, 0.008), (-0.248, -0.015, 0.756), mat="ink")
    b.cube((0.048, 0.006, 0.008), (-0.256, -0.015, 0.736), mat="ink")
    return finish_prop(b, item, col)


@prop("court_e_docket_lamp_ring")
def build_court_e(item, col):
    b = PropBuilder("marble_dark", "walnut_dark", "walnut_warm", "brass", "brass_aged", "court_bronze", "parchment", "ink", "emit_court_lamp")
    # Weighted oval-ish dark marble base with walnut step and bronze rim.
    b.cyl(0.215, 0.052, (0, 0, 0.026), segments=10, mat="marble_dark")
    b.cyl(0.174, 0.040, (0, 0, 0.070), segments=10, mat="walnut_dark")
    b.cyl(0.158, 0.018, (0, 0, 0.097), segments=10, mat="court_bronze")
    # Jointed brass task-lamp arm.
    b.cyl(0.054, 0.060, (0, 0.052, 0.128), segments=8, mat="brass_aged")
    b.limb((0, 0.052, 0.145), (-0.036, 0.068, 0.558), 0.030, 0.026, segments=8, mat="brass")
    b.ico(1, (0.046, 0.043, 0.046), (-0.036, 0.068, 0.558), mat="brass_aged")
    b.limb((-0.036, 0.068, 0.558), (0.0, -0.060, 0.900), 0.026, 0.023, segments=8, mat="brass")
    # Ring head tilted down toward the docket like a desk halo.
    tilt = (rad(112), 0, 0)
    b.torus(0.185, 0.034, (0.0, -0.120, 0.750), tilt, major=12, minor=4, mat="brass")
    b.torus(0.148, 0.013, (0.0, -0.130, 0.747), tilt, major=12, minor=3, mat="emit_court_lamp")
    # Small knuckle joining the arm to the rear of the lamp ring.
    b.ico(1, (0.040, 0.035, 0.040), (0.0, -0.068, 0.900), mat="brass_aged")
    # Parchment docket on the base with four raised ink lines and a brass pen.
    yaw = rad(-12)
    cx, cy, cz = 0.054, -0.060, 0.105

    def local(dx, dy, dz=0.0):
        return (cx + dx * math.cos(yaw) - dy * math.sin(yaw), cy + dx * math.sin(yaw) + dy * math.cos(yaw), cz + dz)

    b.cube((0.222, 0.152, 0.014), (cx, cy, cz), (0, 0, yaw), mat="parchment")
    for dx, dy, length in ((-0.012, 0.050, 0.138), (-0.022, 0.024, 0.162), (-0.018, -0.002, 0.128), (-0.032, -0.028, 0.090)):
        b.cube((length, 0.007, 0.005), local(dx, dy, 0.0105), (0, 0, yaw), mat="ink")
    b.limb(local(0.072, -0.050, 0.022), local(0.012, -0.075, 0.022), 0.010, 0.008, segments=6, mat="brass_aged")
    return finish_prop(b, item, col)


@prop("court_w_recess_wall_fins")
def build_court_w(item, col):
    b = PropBuilder("court_green", "walnut_dark", "walnut_warm", "brass_aged", "verdigris", "court_bronze")
    # Deep painted recess panel, heavy walnut sill, jambs and lintel.
    b.cube((1.0, 0.11, 1.16), (0, 0.12, 0.60), mat="court_green")
    b.cube((1.045, 0.34, 0.10), (0, 0, 0.050), mat="walnut_dark")
    for side in (-1.0, 1.0):
        b.cube((0.096, 0.27, 1.10), (side * 0.468, 0.002, 0.596), mat="walnut_warm")
    b.cube((1.045, 0.32, 0.115), (0, 0.002, 1.132), mat="walnut_dark")
    b.cube((0.925, 0.038, 0.030), (0, -0.160, 1.115), mat="brass_aged")
    # Six staggered, slightly fanned acoustic fins inside the recess.
    fins = [
        (-0.300, 0.760, "verdigris", -7.0),
        (-0.180, 0.940, "court_bronze", 6.0),
        (-0.060, 1.045, "verdigris", -5.0),
        (0.060, 1.045, "court_bronze", 5.0),
        (0.180, 0.940, "verdigris", -6.0),
        (0.300, 0.760, "court_bronze", 7.0),
    ]
    for x, height, material, yaw in fins:
        b.cube((0.058, 0.188, height), (x, 0.006, 0.100 + height / 2.0), (0, 0, rad(yaw)), mat=material)
    # Two slim bronze floor-level inlay bars anchor the composition.
    for x in (-0.24, 0.24):
        b.cube((0.16, 0.020, 0.025), (x, -0.169, 0.052), mat="brass_aged")
    return finish_prop(b, item, col)


# ---------------------------------------------------------------------------
# 05  LVL_forestRun  (ForestRun, xfm) - night trail
# ---------------------------------------------------------------------------

def _lerp3(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t)


def _bark_sleeve(b, p1, p2, r1, r2, t, width, material, segments=7):
    """Thin dark birch lenticel ring wrapped along a tapered limb segment."""
    a, c = Vector(p1), Vector(p2)
    direction = (c - a).normalized()
    centre = a.lerp(c, t)
    half = width / 2.0
    rr = r1 + (r2 - r1) * t + 0.005
    b.limb(tuple(centre - direction * half), tuple(centre + direction * half), rr, rr - 0.001, segments=segments, mat=material)


@prop("forest_n_ridge_line_birch_post")
def build_forest_n(item, col):
    b = PropBuilder("moss_dark", "moss_mid", "moss_light", "stone_cool", "birch_pale", "birch_lenticel", "root_bark")
    # Mossy ridge shoulder and embedded pale stones.
    b.ico(1, (0.405, 0.340, 0.165), (0.01, 0.01, 0.140), (rad(4), rad(-5), rad(18)), mat="moss_dark")
    b.ico(1, (0.225, 0.205, 0.160), (-0.228, 0.065, 0.170), (rad(-8), rad(12), rad(-25)), mat="stone_cool")
    b.ico(1, (0.205, 0.190, 0.135), (0.242, -0.045, 0.132), (rad(10), rad(-10), rad(28)), mat="moss_mid")
    b.ico(1, (0.120, 0.110, 0.075), (-0.325, -0.090, 0.090), (rad(5), rad(8), rad(15)), mat="moss_light")
    # Slightly crooked pale birch rising off the ridge.
    A, B, C, D = (0.0, 0.0, 0.105), (0.035, 0.015, 0.62), (-0.030, 0.030, 1.22), (0.045, 0.0, 1.82)
    b.limb(A, B, 0.094, 0.078, segments=7, mat="birch_pale")
    b.limb(B, C, 0.078, 0.057, segments=7, mat="birch_pale")
    b.limb(C, D, 0.057, 0.030, segments=7, mat="birch_pale")
    b.ico(1, (0.036, 0.031, 0.050), (0.044, 0.002, 1.835), (rad(3), rad(9), 0), mat="birch_lenticel")
    # Characteristic dark birch lenticels, raised just proud of the bark.
    _bark_sleeve(b, A, B, 0.094, 0.078, 0.34, 0.038, "birch_lenticel")
    _bark_sleeve(b, A, B, 0.094, 0.078, 0.72, 0.045, "birch_lenticel")
    _bark_sleeve(b, B, C, 0.078, 0.057, 0.28, 0.036, "birch_lenticel")
    _bark_sleeve(b, B, C, 0.078, 0.057, 0.67, 0.040, "birch_lenticel")
    _bark_sleeve(b, C, D, 0.057, 0.030, 0.29, 0.030, "birch_lenticel")
    _bark_sleeve(b, C, D, 0.057, 0.030, 0.67, 0.033, "birch_lenticel")
    # Two snapped crown twigs: one reaching left, one right.
    b.limb((-0.021, 0.028, 1.155), (-0.245, 0.010, 1.475), 0.030, 0.016, segments=6, mat="birch_pale")
    b.limb((-0.162, 0.016, 1.352), (-0.210, -0.075, 1.550), 0.015, 0.006, segments=6, mat="birch_pale")
    b.limb((0.029, 0.006, 1.492), (0.248, 0.032, 1.685), 0.027, 0.012, segments=6, mat="birch_pale")
    b.limb((0.150, 0.020, 1.598), (0.164, 0.092, 1.760), 0.014, 0.006, segments=6, mat="root_bark")
    return finish_prop(b, item, col)


@prop("forest_s_trailhead_root_step")
def build_forest_s(item, col):
    b = PropBuilder("soil", "stone_cool", "granite_warm", "moss_dark", "moss_mid", "root_bark", "rootwood")
    # Low damp earth bank with embedded stones and moss patches.
    b.ico(1, (0.555, 0.335, 0.160), (0.0, 0.035, 0.125), (rad(2), rad(-4), rad(8)), mat="soil")
    b.ico(1, (0.165, 0.145, 0.100), (-0.372, 0.020, 0.150), (rad(5), rad(-8), rad(20)), mat="stone_cool")
    b.ico(1, (0.150, 0.130, 0.092), (0.396, 0.092, 0.132), (rad(-4), rad(9), rad(-16)), mat="granite_warm")
    b.ico(1, (0.132, 0.105, 0.056), (-0.365, 0.102, 0.238), (rad(-4), rad(8), rad(12)), mat="moss_mid")
    b.ico(1, (0.105, 0.090, 0.048), (0.345, 0.125, 0.197), (rad(3), rad(-5), rad(30)), mat="moss_dark")
    # Worn heartwood tread set into the roots.
    b.cube((0.650, 0.285, 0.075), (0.0, -0.035, 0.214), (rad(-4), 0, rad(3)), mat="rootwood")
    # Main front root loops across the tread edge, then dives back into the bank.
    rim = [((-0.490, 0.010, 0.085), 0.076), ((-0.285, -0.158, 0.195), 0.071), ((0.015, -0.184, 0.218), 0.063), ((0.275, -0.155, 0.188), 0.057), ((0.490, 0.040, 0.085), 0.040)]
    for (p, r), (q, s) in zip(rim[:-1], rim[1:]):
        b.limb(p, q, r, s, segments=7, mat="root_bark")
    # Curling finger roots grip over both ends of the worn tread.
    for pts, radii, material in (
        ([(-0.405, -0.020, 0.128), (-0.230, -0.140, 0.250), (-0.105, -0.118, 0.276)], [0.049, 0.037, 0.022], "root_bark"),
        ([(0.380, -0.030, 0.125), (0.236, -0.122, 0.236), (0.140, -0.114, 0.269)], [0.043, 0.032, 0.019], "root_bark"),
        ([(-0.155, -0.160, 0.102), (-0.112, -0.213, 0.204), (-0.138, -0.190, 0.262)], [0.035, 0.026, 0.014], "rootwood"),
        ([(0.105, -0.165, 0.098), (0.063, -0.213, 0.185), (0.092, -0.195, 0.256)], [0.031, 0.024, 0.013], "rootwood"),
    ):
        for i in range(len(pts) - 1):
            b.limb(pts[i], pts[i + 1], radii[i], radii[i + 1], segments=6, mat=material)
    return finish_prop(b, item, col)


@prop("forest_e_mist_lit_moss_ring")
def build_forest_e(item, col):
    b = PropBuilder("moss_dark", "moss_mid", "moss_light", "basalt_wet", "emit_forest_mist")
    # Low moss bank ring, pale luminous pool and a narrow raised light rim.
    b.torus(0.305, 0.065, (0, 0, 0.085), major=10, minor=4, mat="moss_dark")
    b.cyl(0.238, 0.046, (0, 0, 0.056), segments=10, mat="emit_forest_mist")
    b.torus(0.242, 0.013, (0, 0, 0.082), major=12, minor=3, mat="emit_forest_mist")
    # Eight irregular faceted moss boulders leaning around the pool.
    rocks = [
        (0.125, 0.110, 0.100, "moss_mid"), (0.110, 0.128, 0.086, "moss_light"),
        (0.135, 0.120, 0.106, "moss_dark"), (0.105, 0.100, 0.080, "moss_mid"),
        (0.125, 0.135, 0.095, "basalt_wet"), (0.100, 0.110, 0.076, "moss_light"),
        (0.130, 0.105, 0.091, "moss_mid"), (0.115, 0.122, 0.086, "moss_dark"),
    ]
    for i, (rx, ry, rz, material) in enumerate(rocks):
        angle = rad(12.0 + i * 45.0)
        radius = 0.338 + (i % 3) * 0.012
        loc = (radius * math.cos(angle), radius * math.sin(angle), rz * 0.86)
        b.ico(1, (rx, ry, rz), loc, (rad((i * 13) % 31 - 15), rad((i * 17) % 23 - 11), angle + rad((i * 9) % 20)), mat=material)
    return finish_prop(b, item, col)


@prop("forest_w_windfall_pine_birch_baffle")
def build_forest_w(item, col):
    b = PropBuilder("moss_dark", "moss_mid", "stone_cool", "birch_pale", "birch_lenticel", "root_bark", "rootwood", "needle_deep", "needle_pine")
    # High ridge brace rock on the left, low mossy root mound on the right.
    b.ico(1, (0.265, 0.235, 0.205), (-0.405, 0.020, 0.190), (rad(6), rad(-8), rad(20)), mat="stone_cool")
    b.ico(1, (0.245, 0.205, 0.135), (0.405, 0.032, 0.120), (rad(4), rad(5), rad(-18)), mat="moss_dark")
    b.ico(1, (0.120, 0.105, 0.068), (-0.425, 0.040, 0.372), (rad(-6), rad(8), rad(22)), mat="moss_mid")
    # Birch windfallen from lower right up across the rocks to upper left.
    A, B, C, D = (0.555, 0.020, 0.100), (0.170, 0.0, 0.415), (-0.200, 0.0, 0.770), (-0.440, 0.015, 0.985)
    b.limb(A, B, 0.118, 0.102, segments=7, mat="birch_pale")
    b.limb(B, C, 0.102, 0.079, segments=7, mat="birch_pale")
    b.limb(C, D, 0.079, 0.045, segments=7, mat="birch_pale")
    _bark_sleeve(b, A, B, 0.118, 0.102, 0.34, 0.040, "birch_lenticel")
    _bark_sleeve(b, A, B, 0.118, 0.102, 0.72, 0.046, "birch_lenticel")
    _bark_sleeve(b, B, C, 0.102, 0.079, 0.28, 0.036, "birch_lenticel")
    _bark_sleeve(b, B, C, 0.102, 0.079, 0.67, 0.042, "birch_lenticel")
    _bark_sleeve(b, C, D, 0.079, 0.045, 0.29, 0.031, "birch_lenticel")
    _bark_sleeve(b, C, D, 0.079, 0.045, 0.69, 0.034, "birch_lenticel")
    # Exposed roots curling from the low butt end.
    b.limb((0.525, 0.020, 0.120), (0.680, -0.105, 0.050), 0.052, 0.025, segments=6, mat="root_bark")
    b.limb((0.530, 0.040, 0.132), (0.665, 0.145, 0.075), 0.046, 0.021, segments=6, mat="root_bark")
    b.limb((0.502, 0.018, 0.140), (0.365, -0.150, 0.088), 0.047, 0.021, segments=6, mat="rootwood")
    # Snapped pine boughs project up from the fallen birch as a comb-like baffle.
    branches = [
        ((0.368, 0.011, 0.252), (0.505, 0.038, 0.625), 0.038, 0.018, "root_bark"),
        ((0.115, 0.005, 0.468), (0.230, -0.025, 0.900), 0.044, 0.020, "root_bark"),
        ((-0.034, 0.010, 0.610), (0.000, 0.035, 0.995), 0.038, 0.016, "rootwood"),
        ((-0.253, 0.003, 0.818), (-0.122, 0.020, 1.120), 0.034, 0.015, "root_bark"),
    ]
    for p, q, r, s, material in branches:
        b.limb(p, q, r, s, segments=6, mat=material)
    # Sparse faceted pine tufts at the snapped tips.
    b.ico(1, (0.106, 0.085, 0.074), (0.512, 0.042, 0.652), (rad(8), rad(-16), rad(20)), mat="needle_deep")
    b.ico(1, (0.110, 0.080, 0.068), (0.238, -0.026, 0.925), (rad(-6), rad(16), rad(-24)), mat="needle_pine")
    b.ico(1, (0.092, 0.072, 0.060), (-0.115, 0.021, 1.142), (rad(9), rad(-12), rad(28)), mat="needle_deep")
    return finish_prop(b, item, col)


# ---------------------------------------------------------------------------
# 06  LVL_gasRain  (GasRain, xss) - wet forecourt
# ---------------------------------------------------------------------------

@prop("gas_n_canopy_edge_mast")
def build_gas_n(item, col):
    b = PropBuilder("wet_concrete_blue", "concrete_dark", "hazard_yellow", "rubber", "enamel_cool", "enamel_teal", "steel", "rain_teal_dark", "galvanized", "emit_gas_cool")
    # Chamfered wet-concrete island plinth.
    b.slab([(-0.29, -0.22), (0.29, -0.22), (0.325, -0.18), (0.325, 0.19), (0.285, 0.225), (-0.285, 0.225), (-0.325, 0.19), (-0.325, -0.18)], 0.14, mat="wet_concrete_blue", loc=(0, 0, 0.07))
    b.cube((0.50, 0.36, 0.026), (0, 0.02, 0.152), mat="concrete_dark")
    # Two low hazard bollards guard the mast foot.
    for side in (-1.0, 1.0):
        b.cyl(0.034, 0.206, (side * 0.235, -0.140, 0.247), segments=8, mat="hazard_yellow")
        b.cyl(0.037, 0.032, (side * 0.235, -0.140, 0.334), segments=8, mat="rubber")
    # Tapered octagonal enamel mast, with a teal base shoe and mid collar.
    b.cyl(0.125, 0.070, (0, 0.040, 0.182), segments=8, mat="enamel_teal", r2=0.112)
    b.cyl(0.105, 1.650, (0, 0.040, 0.965), segments=8, mat="enamel_cool", r2=0.078)
    b.cyl(0.091, 0.080, (0, 0.040, 1.555), segments=8, mat="enamel_teal")
    # Rain downspout clipped along the leeward side of the mast.
    b.cyl(0.028, 1.470, (0.124, 0.085, 0.900), segments=6, mat="galvanized")
    b.limb((0.124, 0.085, 0.170), (0.176, 0.012, 0.078), 0.028, 0.028, segments=6, mat="galvanized")
    for z in (0.62, 1.31):
        b.cube((0.060, 0.050, 0.034), (0.118, 0.083, z), mat="rain_teal_dark")
    # Cantilevered canopy edge slab, ivory fascia and teal stripe.
    b.cube((0.880, 0.680, 0.110), (0, -0.225, 1.860), mat="steel")
    b.cube((0.892, 0.066, 0.158), (0, -0.565, 1.865), mat="enamel_cool")
    b.cube((0.820, 0.024, 0.070), (0, -0.602, 1.855), mat="enamel_teal")
    b.cube((0.040, 0.67, 0.155), (-0.446, -0.225, 1.862), mat="enamel_cool")
    b.cube((0.040, 0.67, 0.155), (0.446, -0.225, 1.862), mat="enamel_cool")
    # One small recessed cool-white under-canopy lamp.
    b.cyl(0.108, 0.046, (0, -0.235, 1.797), segments=8, mat="enamel_teal")
    b.cyl(0.074, 0.026, (0, -0.235, 1.768), segments=10, mat="emit_gas_cool")
    return finish_prop(b, item, col)


@prop("gas_s_apron_drain_curb")
def build_gas_s(item, col):
    b = PropBuilder("concrete_wet", "wet_concrete_blue", "faded_yellow", "iron", "black_glass", "steel", "zinc_wet", "rust")
    # Thin wet apron slab, then left and right curb blocks.
    b.slab([(-0.625, -0.170), (0.625, -0.170), (0.625, 0.170), (-0.625, 0.170)], 0.075, mat="concrete_wet", loc=(0, 0, 0.0375))
    for side in (-1.0, 1.0):
        b.cube((0.320, 0.260, 0.080), (side * 0.440, 0.0, 0.118), mat="wet_concrete_blue")
        b.cube((0.236, 0.020, 0.045), (side * 0.440, -0.136, 0.122), mat="faded_yellow")
        # Chamfered inner shoulder knocks the hard square corner off each curb.
        b.cube((0.050, 0.260, 0.060), (side * 0.274, 0.0, 0.110), (0, rad(side * 18.0), 0), mat="concrete_wet")
    # Dark catch basin under an open iron grate frame.
    b.cube((0.535, 0.255, 0.040), (0, 0, 0.089), mat="black_glass")
    for side in (-1.0, 1.0):
        b.cube((0.042, 0.270, 0.068), (side * 0.266, 0.0, 0.112), mat="iron")
        b.cube((0.492, 0.038, 0.068), (0, side * 0.116, 0.112), mat="iron")
    # Six wet-zinc grate bars span the drain opening fore-to-aft.
    for i, x in enumerate((-0.196, -0.118, -0.039, 0.039, 0.118, 0.196)):
        b.cube((0.036, 0.212, 0.031), (x, 0.0, 0.132), mat="zinc_wet" if i not in (1, 4) else "steel")
    # Small rust weeps where the iron meets the wet curb.
    for x in (-0.300, 0.300):
        b.cube((0.022, 0.020, 0.046), (x, -0.128, 0.103), mat="rust")
    return finish_prop(b, item, col)


@prop("gas_e_pump_island_ring")
def build_gas_e(item, col):
    b = PropBuilder("wet_concrete_blue", "concrete_wet", "hazard_yellow", "rubber", "enamel_teal", "enamel_cool", "rain_teal_dark", "steel_light", "safety_green")
    # Low rounded octagonal pump island.
    b.cyl(0.400, 0.120, (0, 0, 0.060), segments=8, mat="wet_concrete_blue", r2=0.378)
    b.cyl(0.392, 0.026, (0, 0, 0.124), segments=8, mat="concrete_wet", r2=0.385)
    # Thick yellow protective hoop standing on the island.
    b.torus(0.330, 0.054, (0, 0, 0.508), (PI / 2, 0, 0), major=12, minor=4, mat="hazard_yellow")
    # Dark rubber scuff sleeves at the hoop foot and shoulders.
    for side in (-1.0, 1.0):
        b.ico(1, (0.059, 0.045, 0.075), (side * 0.330, 0.0, 0.281), mat="rubber")
        b.ico(1, (0.035, 0.042, 0.040), (side * 0.330, 0.0, 0.740), mat="rubber")
    # Compact teal nozzle stand with ivory trim and a tiny green ready mark.
    b.cube((0.200, 0.170, 0.318), (0, 0.015, 0.290), mat="enamel_teal")
    b.cube((0.182, 0.152, 0.045), (0, 0.015, 0.457), mat="enamel_cool")
    b.cube((0.142, 0.022, 0.106), (0, -0.077, 0.342), mat="enamel_cool")
    b.cube((0.104, 0.015, 0.050), (0, -0.089, 0.353), mat="rain_teal_dark")
    b.cube((0.030, 0.015, 0.018), (0.034, -0.100, 0.354), mat="safety_green")
    b.cube((0.090, 0.018, 0.020), (-0.010, -0.090, 0.307), mat="rain_teal_dark")
    # Holstered nozzle: dark rubber grip and a short brushed-steel spout.
    b.cube((0.062, 0.066, 0.100), (0.135, 0.018, 0.438), mat="rain_teal_dark")
    b.limb((0.135, -0.020, 0.420), (0.158, -0.028, 0.548), 0.031, 0.026, segments=6, mat="rubber")
    b.limb((0.158, -0.028, 0.548), (0.110, -0.060, 0.606), 0.023, 0.018, segments=6, mat="steel_light")
    return finish_prop(b, item, col)


@prop("gas_w_rain_gutter_louvers")
def build_gas_w(item, col):
    b = PropBuilder("rain_teal_dark", "enamel_teal", "galvanized", "zinc_wet", "rust", "steel")
    # Deep teal shadow box behind the louver blades.
    b.cube((0.720, 0.105, 1.100), (0, 0.074, 0.600), mat="rain_teal_dark")
    # Painted-teal side jambs and head rail.
    for side in (-1.0, 1.0):
        b.cube((0.070, 0.175, 1.160), (side * 0.365, 0.0, 0.620), mat="enamel_teal")
    b.cube((0.800, 0.185, 0.072), (0, 0.0, 1.164), mat="enamel_teal")
    # Six pitched louver blades shed rain outward; the lowest is rusted through.
    for z, material in ((0.252, "rust"), (0.389, "galvanized"), (0.526, "zinc_wet"), (0.663, "galvanized"), (0.800, "zinc_wet"), (0.937, "galvanized")):
        b.cube((0.662, 0.228, 0.070), (0, -0.040, z), (rad(26), 0, 0), mat=material)
    # Teal gutter trough with a brighter enamel front lip.
    b.cube((0.810, 0.238, 0.080), (0, -0.028, 0.070), mat="rain_teal_dark")
    b.cube((0.812, 0.040, 0.076), (0, -0.162, 0.088), mat="enamel_teal")
    b.cube((0.805, 0.020, 0.022), (0, -0.162, 0.147), mat="rain_teal_dark")
    # Galvanized downspout on the right flank, with a forward elbow at its foot.
    b.cyl(0.052, 0.968, (0.448, 0.054, 0.574), segments=8, mat="galvanized")
    b.limb((0.448, 0.054, 0.092), (0.440, -0.098, 0.076), 0.054, 0.050, segments=8, mat="galvanized")
    for z in (0.340, 0.880):
        b.cube((0.044, 0.060, 0.045), (0.401, 0.054, z), mat="steel")
    # A narrow rust streak climbs the lower right jamb.
    b.cube((0.040, 0.018, 0.125), (0.354, -0.096, 0.238), mat="rust")
    return finish_prop(b, item, col)


# ---------------------------------------------------------------------------
# 07  LVL_gym  (Gym, xbt) - training
# ---------------------------------------------------------------------------

@prop("gym_n_rack_wall_totem")
def build_gym_n(item, col):
    b = PropBuilder("rubber", "iron", "steel", "gym_teal_dark", "gym_oxblood", "gym_mustard", "gym_teal", "gym_slate", "bronze")
    # Heavy rubber foot pad, iron chassis rail and twin steel rack uprights.
    b.cube((0.680, 0.520, 0.095), (0, 0, 0.0475), mat="rubber")
    b.cube((0.575, 0.120, 0.062), (0, 0.072, 0.128), mat="iron")
    for side in (-1.0, 1.0):
        b.cube((0.075, 0.100, 1.425), (side * 0.255, 0.075, 0.8425), mat="steel")
    b.cube((0.620, 0.110, 0.088), (0, 0.075, 1.574), mat="iron")
    b.cube((0.565, 0.022, 0.030), (0, 0.016, 1.576), mat="gym_teal_dark")
    # Five bumper plates stacked like a totem, tangent crown to toe, faces forward.
    plates = [
        (0.370, 0.205, "gym_oxblood"),
        (0.743, 0.168, "gym_mustard"),
        (1.049, 0.138, "gym_teal"),
        (1.299, 0.112, "gym_slate"),
        (1.499, 0.088, "gym_oxblood"),
    ]
    for z, radius, material in plates:
        b.cyl(radius, 0.064, (0, -0.012, z), segments=10, rot=(PI / 2, 0, 0), mat=material)
        b.cyl(radius * 0.30, 0.030, (0, -0.055, z), segments=8, rot=(PI / 2, 0, 0), mat="bronze")
    # Side storage horns with compact graphite change plates.
    for side in (-1.0, 1.0):
        b.limb((side * 0.292, 0.058, 1.075), (side * 0.504, 0.040, 1.075), 0.027, 0.022, segments=6, mat="iron")
        b.cyl(0.095, 0.058, (side * 0.405, 0.050, 1.075), segments=10, rot=(0, PI / 2, 0), mat="gym_slate")
        b.cyl(0.028, 0.072, (side * 0.405, 0.050, 1.075), segments=8, rot=(0, PI / 2, 0), mat="bronze")
    return finish_prop(b, item, col)


@prop("gym_s_chalk_bench_block")
def build_gym_s(item, col):
    b = PropBuilder("rubber", "gym_ply", "gym_ply_edge", "gym_pad", "gym_teal_dark", "gym_mustard", "faded_yellow", "gym_charcoal", "chalk", "chalk_shadow")
    # Four low rubber feet lift the chamfered plyometric block.
    for side_x in (-1.0, 1.0):
        for side_y in (-1.0, 1.0):
            b.cube((0.105, 0.092, 0.038), (side_x * 0.360, side_y * 0.180, 0.019), mat="rubber")
    outline = [(-0.460, 0.0), (0.460, 0.0), (0.410, 0.390), (0.360, 0.470), (-0.360, 0.470), (-0.410, 0.390)]
    b.prism(outline, 0.500, mat="gym_ply", loc=(0, 0, 0.035))
    b.cube((0.736, 0.505, 0.022), (0, 0, 0.508), mat="gym_ply_edge")
    # Faded gym stripes stencilled low on the forward plywood face.
    b.cube((0.560, 0.014, 0.048), (0.0, -0.254, 0.350), mat="gym_mustard")
    b.cube((0.360, 0.014, 0.024), (-0.090, -0.254, 0.293), mat="gym_teal_dark")
    # Deep teal stitched pad with one narrow centre seam.
    b.cube((0.680, 0.445, 0.076), (0, 0, 0.557), mat="gym_pad")
    b.cube((0.680, 0.014, 0.010), (0, -0.060, 0.598), mat="gym_teal_dark")
    # Faceted dark chalk bowl with a heaped pale chalk mound.
    b.cyl(0.112, 0.038, (0.228, -0.018, 0.615), segments=8, mat="gym_charcoal", r2=0.122)
    b.ico(1, (0.090, 0.080, 0.054), (0.228, -0.018, 0.646), (rad(5), rad(-8), rad(20)), mat="chalk")
    b.ico(1, (0.047, 0.040, 0.028), (0.204, -0.040, 0.690), (rad(-8), rad(11), rad(35)), mat="chalk_shadow")
    # Broken chalk lumps and a dusty smear fallen onto the pad.
    b.ico(1, (0.055, 0.045, 0.030), (-0.015, -0.092, 0.610), (rad(8), rad(-4), rad(22)), mat="chalk")
    b.ico(1, (0.036, 0.031, 0.021), (-0.094, 0.028, 0.607), (rad(4), rad(-10), rad(14)), mat="chalk_shadow")
    b.ico(1, (0.070, 0.050, 0.014), (0.074, -0.033, 0.598), (rad(3), rad(2), rad(-18)), mat="chalk_shadow")
    return finish_prop(b, item, col)


@prop("gym_e_clock_timer_ring")
def build_gym_e(item, col):
    b = PropBuilder("rubber", "iron", "gym_charcoal", "gym_teal_dark", "gym_mustard", "ivory", "chalk")
    # Heavy chamfered rubber pedestal foot and dark charcoal riser.
    b.slab([(-0.200, -0.150), (0.200, -0.150), (0.235, -0.115), (0.235, 0.115), (0.200, 0.150), (-0.200, 0.150), (-0.235, 0.115), (-0.235, -0.115)], 0.070, mat="rubber", loc=(0, 0, 0.035))
    b.cube((0.248, 0.170, 0.340), (0, 0.024, 0.240), mat="gym_charcoal")
    b.cube((0.280, 0.150, 0.038), (0, 0.024, 0.413), mat="iron")
    # Thick round timer casing, bold mustard bezel and deep teal dial.
    b.cyl(0.355, 0.118, (0, 0.015, 0.745), segments=12, rot=(PI / 2, 0, 0), mat="gym_charcoal")
    b.torus(0.300, 0.045, (0, -0.052, 0.745), (PI / 2, 0, 0), major=12, minor=4, mat="gym_mustard")
    b.cyl(0.292, 0.030, (0, -0.060, 0.745), segments=12, rot=(PI / 2, 0, 0), mat="gym_teal_dark")
    # Twelve ivory hour ticks arranged clockwise from the top.
    for i in range(12):
        theta = rad(i * 30.0)
        radius = 0.236
        x = radius * math.sin(theta)
        z = 0.745 + radius * math.cos(theta)
        b.cube((0.032 if i % 3 == 0 else 0.022, 0.014, 0.058), (x, -0.080, z), (0, theta, 0), mat="ivory" if i % 3 == 0 else "chalk")
    # One bold mustard interval hand pointing toward 4 o'clock and stacked hub.
    theta = rad(120.0)
    length = 0.212
    hx = (length * 0.5) * math.sin(theta)
    hz = 0.745 + (length * 0.5) * math.cos(theta)
    b.cube((0.036, 0.026, length), (hx, -0.094, hz), (0, theta, 0), mat="gym_mustard")
    b.cyl(0.054, 0.044, (0, -0.090, 0.745), segments=10, rot=(PI / 2, 0, 0), mat="gym_mustard")
    b.cyl(0.025, 0.022, (0, -0.116, 0.745), segments=8, rot=(PI / 2, 0, 0), mat="gym_charcoal")
    # Top stopwatch crown: iron stem and faceted mustard button.
    b.cyl(0.052, 0.045, (0, 0.015, 1.114), segments=8, mat="iron")
    b.cyl(0.069, 0.052, (0, 0.015, 1.159), segments=8, mat="gym_mustard", r2=0.062)
    return finish_prop(b, item, col)


@prop("gym_w_plate_tree_fins")
def build_gym_w(item, col):
    b = PropBuilder("rubber", "iron", "steel", "gym_slate", "gym_mustard", "gym_teal", "gym_oxblood")
    # Heavy iron base with a bolted octagonal centre post.
    b.cube((0.640, 0.440, 0.085), (0, 0, 0.0425), mat="iron")
    b.cube((0.690, 0.475, 0.020), (0, 0, 0.010), mat="rubber")
    b.cyl(0.108, 0.070, (0, 0.045, 0.108), segments=8, mat="steel")
    b.limb((0, 0.045, 0.085), (0, 0.040, 1.220), 0.068, 0.046, segments=8, mat="iron")
    b.ico(1, (0.058, 0.054, 0.058), (0, 0.040, 1.224), mat="steel")
    # Two triangular gusset fins brace the upright against the base.
    for side in (-1.0, 1.0):
        b.limb((side * 0.285, 0.045, 0.082), (side * 0.048, 0.043, 0.330), 0.035, 0.027, segments=6, mat="steel")

    def horn(p, q, r1, r2, t0, t1, plate_radius, material):
        a, c = Vector(p), Vector(q)
        b.limb(p, q, r1, r2, segments=7, mat="iron")
        b.limb(tuple(a.lerp(c, t0)), tuple(a.lerp(c, t1)), plate_radius, plate_radius, segments=10, mat=material)
        b.ico(1, (r2 * 1.07, r2 * 1.07, r2 * 1.07), (q[0], q[1], q[2] + 0.0), mat="rubber")

    # Four upward-fanned weight horns, each sleeved with a colored bumper plate.
    horn((-0.035, 0.045, 0.350), (-0.490, 0.020, 0.545), 0.044, 0.030, 0.5095, 0.6505, 0.155, "gym_mustard")
    horn((0.035, 0.045, 0.570), (0.480, 0.020, 0.765), 0.044, 0.030, 0.508, 0.652, 0.160, "gym_teal")
    horn((-0.035, 0.043, 0.845), (-0.380, 0.022, 1.075), 0.038, 0.027, 0.4755, 0.6445, 0.125, "gym_oxblood")
    horn((0.033, 0.043, 1.000), (0.325, 0.025, 1.225), 0.036, 0.025, 0.525, 0.715, 0.108, "gym_slate")
    return finish_prop(b, item, col)


# ---------------------------------------------------------------------------
# 08  LVL_icu  (Icu, xma) - hospital / coma
# ---------------------------------------------------------------------------

@prop("icu_n_headwall_monitor_mast")
def build_icu_n(item, col):
    b = PropBuilder("rubber", "iron", "stainless", "medical_ivory", "medical_mint", "medical_blue", "medical_deep", "medical_ochre", "medical_green", "monitor_glass", "emit_icu_trace")
    # Five-caster mobile pedestal: faceted rubber wheels, pale enamel star legs.
    b.cyl(0.125, 0.085, (0, 0, 0.113), segments=8, mat="iron")
    b.cyl(0.102, 0.036, (0, 0, 0.161), segments=8, mat="stainless")
    for i in range(5):
        angle = rad(90.0 + i * 72.0)
        fx, fy = 0.385 * math.cos(angle), 0.385 * math.sin(angle)
        b.limb((0.0, 0.0, 0.116), (fx, fy, 0.078), 0.034, 0.027, segments=6, mat="medical_ivory")
        b.ico(1, (0.050, 0.050, 0.048), (fx, fy, 0.048), (rad(8), rad(-6), angle), mat="rubber")
    # Slim brushed-stainless equipment mast.
    b.limb((0, 0.010, 0.155), (0, 0.022, 1.345), 0.052, 0.043, segments=8, mat="stainless")
    # Pale mint headwall service panel with three muted gas outlets.
    panel = [(-0.190, -0.125), (0.190, -0.125), (0.235, -0.080), (0.235, 0.080), (0.190, 0.125), (-0.190, 0.125), (-0.235, 0.080), (-0.235, -0.080)]
    b.prism(panel, 0.100, mat="medical_mint", loc=(0, -0.035, 0.950))
    for x, material in ((-0.138, "medical_green"), (0.0, "medical_ochre"), (0.138, "medical_blue")):
        b.cyl(0.038, 0.032, (x, -0.091, 0.962), segments=8, rot=(PI / 2, 0, 0), mat=material)
        b.cyl(0.017, 0.014, (x, -0.111, 0.962), segments=6, rot=(PI / 2, 0, 0), mat="medical_deep")
    b.cube((.115, .015, .028), (0, -0.092, 0.837), mat="medical_blue")
    # Bedside monitor casing, deep bezel and dark glass.
    b.cube((0.620, 0.100, 0.400), (0, -0.010, 1.470), mat="medical_ivory")
    b.cube((0.565, 0.036, 0.332), (0, -0.073, 1.470), mat="medical_deep")
    b.cube((0.520, 0.022, 0.282), (0, -0.095, 1.470), mat="monitor_glass")
    # One small low-glow mint ECG trace on the glass.
    trace = [(-0.214, 1.468), (-0.146, 1.468), (-0.066, 1.409), (-0.012, 1.550), (0.040, 1.446), (0.110, 1.468), (0.214, 1.468)]
    for (x1, z1), (x2, z2) in zip(trace[:-1], trace[1:]):
        b.limb((x1, -0.109, z1), (x2, -0.109, z2), 0.0072, 0.0072, segments=4, mat="emit_icu_trace")
    # One tiny neutral status dot on the lower bezel.
    b.ico(1, (0.014, 0.011, 0.014), (-0.214, -0.093, 1.325), mat="medical_mint")
    return finish_prop(b, item, col)


@prop("icu_s_foot_of_bed_rail")
def build_icu_s(item, col):
    b = PropBuilder("rubber", "iron", "stainless", "medical_ivory", "medical_mint", "medical_blue")
    # Two low rubber caster tyres and a pale enamel bed-end chassis.
    for side in (-1.0, 1.0):
        b.ico(1, (0.064, 0.104, 0.051), (side * 0.342, 0.0, 0.051), mat="rubber")
    b.cube((0.880, 0.340, 0.075), (0, 0, 0.1125), mat="medical_ivory")
    b.cube((0.838, 0.018, 0.030), (0, -0.176, 0.121), mat="stainless")
    # Brushed stainless uprights and rounded-corner grab bar.
    for side in (-1.0, 1.0):
        b.limb((side * 0.375, 0.0, 0.140), (side * 0.375, 0.0, 0.876), 0.032, 0.032, segments=8, mat="stainless")
        b.ico(1, (0.047, 0.047, 0.047), (side * 0.375, 0.0, 0.882), mat="stainless")
    b.limb((-0.375, 0.0, 0.882), (0.375, 0.0, 0.882), 0.035, 0.035, segments=8, mat="stainless")
    # Two slim intermediate rails.
    for z in (0.690, 0.535):
        b.limb((-0.362, 0.0, z), (0.362, 0.0, z), 0.020, 0.020, segments=8, mat="stainless")
    # Lower pale-mint moulded footboard panel with two recessed service insets.
    b.cube((0.700, 0.060, 0.340), (0, 0.042, 0.305), mat="medical_mint")
    for x in (-0.165, 0.165):
        b.cube((0.212, 0.014, 0.086), (x, 0.006, 0.316), mat="medical_blue")
    # Muted blue chart clip clipped over the top grab rail.
    b.cube((0.086, 0.078, 0.060), (0.170, -0.004, 0.909), mat="medical_blue")
    b.cube((0.050, 0.050, 0.064), (0.170, -0.036, 0.874), mat="medical_blue")
    return finish_prop(b, item, col)


@prop("icu_e_vitals_light_ring")
def build_icu_e(item, col):
    b = PropBuilder("rubber", "stainless", "medical_ivory", "medical_mint", "emit_icu_mint")
    # Weighted rubber sole under a softly chamfered ivory pedestal shoe.
    b.cyl(0.255, 0.055, (0, 0, 0.0275), segments=10, mat="rubber")
    b.cyl(0.226, 0.052, (0, 0, 0.077), segments=10, mat="medical_ivory")
    b.cyl(0.230, 0.016, (0, 0, 0.106), segments=10, mat="stainless")
    b.cyl(0.058, 0.050, (0, 0, 0.129), segments=8, mat="stainless")
    # Slim brushed-stainless stem rises to the underside of the ceramic halo.
    b.limb((0, 0.0, 0.128), (0, -0.006, 0.540), 0.041, 0.031, segments=8, mat="stainless")
    b.ico(1, (0.048, 0.042, 0.048), (0, -0.006, 0.532), mat="stainless")
    # Ceramic outer halo and a narrow, low-glow mint light ring seated within.
    b.torus(0.238, 0.046, (0, -0.010, 0.790), (PI / 2, 0, 0), major=12, minor=4, mat="medical_ivory")
    b.torus(0.203, 0.018, (0, -0.042, 0.790), (PI / 2, 0, 0), major=12, minor=3, mat="emit_icu_mint")
    # Tiny luminous pulse glyph suspended across the open centre.
    pulse = [(-0.142, 0.790), (-0.088, 0.790), (-0.063, 0.814), (-0.028, 0.751), (0.004, 0.850), (0.036, 0.780), (0.065, 0.800), (0.095, 0.792), (0.142, 0.790)]
    for (x1, z1), (x2, z2) in zip(pulse[:-1], pulse[1:]):
        b.limb((x1, -0.046, z1), (x2, -0.046, z2), 0.0078, 0.0078, segments=4, mat="emit_icu_mint")
    return finish_prop(b, item, col)


@prop("icu_w_curtain_track_fins")
def build_icu_w(item, col):
    b = PropBuilder("rubber", "iron", "stainless", "medical_ivory", "medical_blue", "brass_aged", "curtain_seafoam", "curtain_shadow")
    # Mobile T-foot bases and tall brushed-stainless side posts.
    for side in (-1.0, 1.0):
        b.cube((0.240, 0.420, 0.066), (side * 0.520, 0.0, 0.033), mat="iron")
        b.cube((0.090, 0.300, 0.018), (side * 0.520, 0.0, 0.008), mat="rubber")
        b.limb((side * 0.520, 0.055, 0.060), (side * 0.520, 0.055, 1.568), 0.032, 0.030, segments=8, mat="stainless")
        b.ico(1, (0.050, 0.050, 0.050), (side * 0.520, 0.055, 1.580), mat="stainless")
    # Stainless top track, dark lower runner and two muted blue end stops.
    b.cube((1.180, 0.112, 0.082), (0, 0.052, 1.582), mat="stainless")
    b.cube((1.075, 0.048, 0.026), (0, 0.022, 1.541), mat="iron")
    for side in (-1.0, 1.0):
        b.cube((0.040, 0.122, 0.094), (side * 0.592, 0.052, 1.580), mat="medical_blue")
    # Seven pleated privacy-curtain fins hung in a zigzag along the track.
    spacing = 0.155 * math.cos(rad(26.0))
    for i in range(7):
        x = (i - 3) * spacing
        angle = rad(26.0 if i % 2 == 0 else -26.0)
        material = "curtain_seafoam" if i % 2 == 0 else "curtain_shadow"
        b.cube((0.155, 0.024, 0.990), (x, 0.0, 1.022), (0, 0, angle), mat=material)
        # Faceted brass roller at the head of every pleat.
        b.ico(1, (0.023, 0.022, 0.023), (x, 0.0, 1.533), mat="brass_aged")
    return finish_prop(b, item, col)


# ---------------------------------------------------------------------------
# 09  LVL_marina  (Marina, xmg) - Bensern dock
# ---------------------------------------------------------------------------

@prop("marina_n_fairway_light_post")
def build_marina_n(item, col):
    b = PropBuilder("dock_concrete", "marine_iron", "teak_dark", "offwhite", "harbor_green", "rope_tan", "brass", "brass_aged", "emit_harbor_red", "emit_harbor_green")
    # Wet dock-block plinth with an iron mooring plate at the piling foot.
    b.slab([(-0.300, -0.220), (0.300, -0.220), (0.330, -0.180), (0.330, 0.180), (0.290, 0.220), (-0.290, 0.220), (-0.330, 0.180), (-0.330, -0.180)], 0.130, mat="dock_concrete", loc=(0, 0, 0.065))
    b.cyl(0.160, 0.036, (0, 0, 0.146), segments=8, mat="marine_iron")
    # Tapered weathered teak piling with a rounded brass cap.
    b.cyl(0.120, 1.420, (0, 0, 0.840), segments=8, mat="teak_dark", r2=0.096)
    b.cyl(0.112, 0.056, (0, 0, 1.566), segments=8, mat="brass_aged", r2=0.085)
    b.ico(1, (0.048, 0.048, 0.050), (0, 0, 1.610), mat="brass_aged")
    # Painted marine daymark bands follow the piling taper.
    b.cyl(0.108, 0.105, (0, 0, 1.035), segments=8, mat="harbor_green")
    b.cyl(0.105, 0.112, (0, 0, 1.300), segments=8, mat="offwhite")
    # Two chunky low-poly rope coils around the waist, with a short loose end.
    for z, yaw in ((0.512, 0.0), (0.596, 2.0)):
        b.torus(0.134, 0.031, (0, 0, z), (0, 0, rad(yaw)), major=8, minor=3, mat="rope_tan")
    b.limb((0.145, -0.038, 0.505), (0.168, -0.060, 0.315), 0.022, 0.017, segments=6, mat="rope_tan")
    b.ico(1, (0.037, 0.032, 0.032), (0.129, -0.082, 0.496), mat="rope_tan")
    # Brass crossarm carrying one tiny red and one tiny green fairway lens.
    b.limb((-0.360, 0.0, 1.405), (0.360, 0.0, 1.405), 0.038, 0.038, segments=8, mat="brass")
    for side in (-1.0, 1.0):
        b.ico(1, (0.045, 0.043, 0.043), (side * 0.368, 0.0, 1.405), mat="brass_aged")
        b.cube((0.125, 0.105, 0.135), (side * 0.272, 0.0, 1.468), mat="marine_iron")
        b.cube((0.142, 0.125, 0.025), (side * 0.272, -0.008, 1.540), mat="brass_aged")
        b.cyl(0.052, 0.020, (side * 0.272, -0.061, 1.470), segments=10, rot=(PI / 2, 0, 0), mat="brass_aged")
        b.cyl(0.040, 0.028, (side * 0.272, -0.076, 1.470), segments=10, rot=(PI / 2, 0, 0), mat="emit_harbor_red" if side < 0 else "emit_harbor_green")
    return finish_prop(b, item, col)


@prop("marina_s_gangway_bumper")
def build_marina_s(item, col):
    b = PropBuilder("teak_dark", "teak_warm", "dock_concrete", "rope_tan", "rubber", "brass", "brass_aged")
    # Low weathered landing sill and two stout round teak posts.
    b.cube((1.080, 0.400, 0.085), (0, 0, 0.0425), mat="teak_dark")
    for side in (-1.0, 1.0):
        b.cyl(0.096, 0.650, (side * 0.400, 0.045, 0.400), segments=8, mat="teak_warm", r2=0.084)
        b.ico(1, (0.101, 0.101, 0.050), (side * 0.400, 0.045, 0.735), mat="teak_dark")
    # Heavy horizontal gangway bumper beam and its lower weathered plank.
    b.cube((1.080, 0.172, 0.202), (0, -0.034, 0.480), mat="teak_warm")
    b.cube((0.980, 0.146, 0.112), (0, -0.010, 0.216), mat="teak_dark")
    # Brass through-bolts on the beam face, either side of the fender.
    for x in (-0.465, 0.465):
        b.cyl(0.022, 0.025, (x, -0.124, 0.490), segments=6, rot=(PI / 2, 0, 0), mat="brass_aged")
    # Heavy tire fender hung on the forward face, open centre showing timber.
    b.torus(0.215, 0.078, (0, -0.148, 0.430), (PI / 2, 0, 0), major=12, minor=4, mat="rubber")
    # Rope V-lashing over the tire shoulders and a knotted crown.
    b.limb((-0.074, -0.199, 0.584), (0.0, -0.190, 0.718), 0.022, 0.022, segments=6, mat="rope_tan")
    b.limb((0.074, -0.199, 0.584), (0.0, -0.190, 0.718), 0.022, 0.022, segments=6, mat="rope_tan")
    b.ico(1, (0.044, 0.034, 0.038), (0.0, -0.194, 0.718), mat="rope_tan")
    # Compact brass mooring cleat on top of the beam, right of centre.
    xc = 0.245
    b.cube((0.190, 0.078, 0.026), (xc, -0.045, 0.593), mat="brass_aged")
    for dx in (-0.055, 0.055):
        b.limb((xc + dx, -0.041, 0.598), (xc + dx, -0.041, 0.646), 0.028, 0.022, segments=6, mat="brass")
    b.limb((xc - 0.092, -0.038, 0.650), (xc + 0.092, -0.038, 0.650), 0.025, 0.022, segments=8, mat="brass")
    for dx in (-0.092, 0.092):
        b.ico(1, (0.031, 0.029, 0.031), (xc + dx, -0.038, 0.650), mat="brass")
    return finish_prop(b, item, col)


@prop("marina_e_slipway_ring")
def build_marina_e(item, col):
    b = PropBuilder("wet_teal", "basalt_wet", "dock_concrete", "stone_cool", "marine_iron", "bronze", "rust", "rope_tan", "salt_crust")
    # Shallow dark wet apron and low sea-worn slipway blocks.
    b.cyl(0.455, 0.042, (0, 0, 0.021), segments=10, mat="wet_teal")
    b.slab([(-0.320, -0.245), (0.310, -0.250), (0.345, -0.180), (0.330, 0.235), (0.255, 0.262), (-0.305, 0.250), (-0.352, 0.182), (-0.350, -0.172)], 0.140, mat="dock_concrete", loc=(0, 0, 0.070))
    b.cube((0.470, 0.380, 0.095), (-0.006, -0.018, 0.160), (0, rad(2), rad(-5)), mat="stone_cool")
    b.ico(1, (0.170, 0.150, 0.100), (-0.300, 0.118, 0.088), (rad(4), rad(-8), rad(22)), mat="basalt_wet")
    b.ico(1, (0.155, 0.140, 0.088), (0.295, -0.115, 0.080), (rad(-5), rad(10), rad(-18)), mat="dock_concrete")
    # Bolted iron anchor plate upright on the front face of the upper stone.
    b.cube((0.360, 0.046, 0.172), (0, -0.198, 0.190), (rad(-5), 0, 0), mat="marine_iron")
    for x in (-0.137, 0.137):
        for z in (0.142, 0.238):
            b.cyl(0.018, 0.024, (x, -0.226, z), segments=6, rot=(PI / 2, 0, 0), mat="rust")
    # Thick bronze mooring ring, clamped through two iron lugs low on the plate.
    b.torus(0.205, 0.048, (0, -0.252, 0.394), (PI / 2, 0, 0), major=12, minor=4, mat="bronze")
    for side in (-1.0, 1.0):
        b.cube((0.058, 0.082, 0.074), (side * 0.146, -0.244, 0.250), (rad(-5), 0, 0), mat="marine_iron")
        b.cyl(0.020, 0.022, (side * 0.146, -0.295, 0.250), segments=6, rot=(PI / 2, 0, 0), mat="rust")
    # Short tan rope tail tied through the lower-right quadrant, draped on the stone.
    A, B, C, D = (0.176, -0.276, 0.292), (0.228, -0.296, 0.213), (0.208, -0.195, 0.225), (0.265, -0.118, 0.231)
    b.limb(A, B, 0.027, 0.024, segments=6, mat="rope_tan")
    b.limb(B, C, 0.024, 0.022, segments=6, mat="rope_tan")
    b.limb(C, D, 0.022, 0.016, segments=6, mat="rope_tan")
    b.ico(1, (0.036, 0.031, 0.035), A, mat="rope_tan")
    # Sea-salt and barnacle crust clustered on the wet lower-left stone edge.
    for rx, ry, rz, loc in ((0.054, 0.046, 0.036, (-0.278, -0.168, 0.112)), (0.038, 0.034, 0.027, (-0.226, -0.190, 0.092)), (0.030, 0.027, 0.023, (-0.310, -0.075, 0.163)), (0.041, 0.034, 0.027, (0.300, -0.050, 0.172))):
        b.ico(1, (rx, ry, rz), loc, (rad(8), rad(-6), rad(20)), mat="salt_crust")
    return finish_prop(b, item, col)


@prop("marina_w_breakwater_fins")
def build_marina_w(item, col):
    b = PropBuilder("wet_teal", "basalt_wet", "dock_concrete", "concrete_wet", "stone_cool", "salt_crust")
    # Dark wet apron, one uneven basalt reef body and two shoulder chunks.
    b.cyl(0.565, 0.050, (0, 0, 0.025), segments=10, mat="wet_teal")
    b.ico(1, (0.545, 0.345, 0.155), (0, 0.025, 0.122), (rad(2), rad(-3), rad(6)), mat="basalt_wet")
    b.ico(1, (0.205, 0.185, 0.122), (-0.425, -0.030, 0.108), (rad(5), rad(-8), rad(22)), mat="basalt_wet")
    b.ico(1, (0.215, 0.180, 0.118), (0.430, 0.035, 0.102), (rad(-6), rad(9), rad(-20)), mat="dock_concrete")
    # Four thick splayed groyne fins, fanned outward at different leans.
    fins = [
        # x, y, points_xz, thickness, lean_y_deg, yaw_z_deg, material
        (-0.400, 0.015, [(-0.140, 0.0), (0.140, 0.0), (0.090, 0.380), (0.010, 0.700), (-0.065, 0.445), (-0.140, 0.205)], 0.150, -12.0, -14.0, "dock_concrete"),
        (-0.135, -0.020, [(-0.170, 0.0), (0.170, 0.0), (0.112, 0.465), (0.0, 0.905), (-0.072, 0.610), (-0.170, 0.230)], 0.160, 6.0, 8.0, "concrete_wet"),
        (0.125, 0.025, [(-0.175, 0.0), (0.175, 0.0), (0.122, 0.485), (0.032, 0.925), (-0.058, 1.060), (-0.120, 0.660), (-0.175, 0.220)], 0.170, -6.0, -8.0, "stone_cool"),
        (0.390, -0.010, [(-0.155, 0.0), (0.155, 0.0), (0.110, 0.385), (0.028, 0.795), (-0.060, 0.540), (-0.155, 0.210)], 0.150, 14.0, 17.0, "dock_concrete"),
    ]
    for x, y, pts, thick, lean, yaw, material in fins:
        b.prism(pts, thick, mat=material, loc=(x, y, 0.040), rot=(0, rad(lean), rad(yaw)))
    # Faceted sea-salt crust accents hugging the waterline and fin feet.
    for rx, ry, rz, loc, rzdeg in (
        (0.074, 0.050, 0.052, (-0.500, -0.075, 0.148), 18.0),
        (0.056, 0.042, 0.038, (-0.265, -0.185, 0.110), -12.0),
        (0.066, 0.046, 0.046, (0.458, -0.072, 0.162), 25.0),
        (0.047, 0.038, 0.034, (0.272, -0.170, 0.112), -24.0),
    ):
        b.ico(1, (rx, ry, rz), loc, (rad(8), rad(-7), rad(rzdeg)), mat="salt_crust")
    return finish_prop(b, item, col)


# ---------------------------------------------------------------------------
# 10  LVL_shatter  (Shatter, xdic) - fracture
# ---------------------------------------------------------------------------

@prop("shatter_n_high_shard_spire")
def build_shatter_n(item, col):
    b = PropBuilder("obsidian", "glass_deep", "glass_sky", "glass_violet", "glass_aqua", "crystal_pale")
    # Faceted obsidian fracture mound and two dark shoulder chunks.
    b.ico(1, (0.500, 0.415, 0.160), (0.0, 0.0, 0.125), (rad(4), rad(-6), rad(14)), mat="obsidian")
    b.ico(1, (0.235, 0.205, 0.130), (-0.300, -0.080, 0.100), (rad(-8), rad(12), rad(-25)), mat="obsidian")
    b.ico(1, (0.205, 0.190, 0.120), (0.300, 0.080, 0.098), (rad(10), rad(-9), rad(28)), mat="obsidian")
    # Five elongated, glossy opaque crystal shards climb from the mound.
    shards = [
        ("glass_violet", (-0.120, 0.055, 0.105), (-0.480, 0.025, 1.340), 0.168, 0.011, 5),
        ("glass_sky", (-0.010, 0.035, 0.095), (0.060, 0.000, 1.970), 0.245, 0.012, 6),
        ("glass_aqua", (0.125, 0.040, 0.105), (0.430, 0.000, 1.080), 0.152, 0.010, 5),
        ("glass_deep", (0.035, -0.100, 0.100), (0.105, -0.250, 0.880), 0.112, 0.008, 5),
        ("glass_deep", (-0.035, 0.140, 0.105), (-0.170, 0.290, 1.500), 0.128, 0.009, 5),
    ]
    for material, p, q, r1, r2, segments in shards:
        b.limb(p, q, r1, r2, segments=segments, mat=material)
    # Small pale crystal chips at the foot, kept separate from the five spires.
    for rx, ry, rz, loc, material in ((0.050, 0.042, 0.068, (-0.235, -0.185, 0.188), "crystal_pale"), (0.042, 0.035, 0.052, (0.255, -0.155, 0.188), "glass_aqua"), (0.034, 0.030, 0.045, (0.065, -0.225, 0.172), "crystal_pale")):
        b.ico(1, (rx, ry, rz), loc, (rad(12), rad(-16), rad(22)), mat=material)
    return finish_prop(b, item, col)


@prop("shatter_s_fallen_glass_slab")
def build_shatter_s(item, col):
    b = PropBuilder("obsidian", "glass_deep", "glass_sky", "glass_rose", "crystal_pale", "glass_aqua")
    # Dark fracture rubble props up the low corners of the collapsed pane.
    b.ico(1, (0.300, 0.230, 0.130), (-0.220, 0.100, 0.115), (rad(7), rad(-11), rad(22)), mat="obsidian")
    b.ico(1, (0.260, 0.210, 0.120), (0.250, -0.020, 0.105), (rad(-4), rad(9), rad(-18)), mat="obsidian")
    b.ico(1, (0.165, 0.135, 0.095), (0.040, 0.120, 0.090), (rad(9), rad(6), rad(31)), mat="obsidian")
    # Three thick pane fragments in different glass tones, tilted as one fallen sheet.
    loc = (0.0, 0.0, 0.265)
    rot = (rad(12), rad(-5), rad(9))
    b.slab([(-0.58, -0.11), (-0.48, -0.29), (-0.04, -0.31), (0.07, -0.16), (-0.05, 0.02), (-0.33, 0.12)], 0.095, mat="glass_deep", loc=loc, rot=rot)
    b.slab([(0.105, -0.24), (0.50, -0.30), (0.59, -0.11), (0.48, 0.02), (0.18, -0.01), (0.02, -0.06)], 0.095, mat="glass_sky", loc=(0.008, 0.004, 0.261), rot=(rad(11), rad(-4), rad(10.2)))
    b.slab([(-0.41, 0.15), (-0.04, 0.06), (0.20, 0.03), (0.48, 0.05), (0.55, 0.16), (0.24, 0.28), (-0.10, 0.25)], 0.095, mat="glass_rose", loc=(-0.006, 0.004, 0.268), rot=(rad(13), rad(-6), rad(8.4)))

    # Thin raised pale fracture seams bridging the three main cracks.
    def seam(p, q, width=0.015):
        dx, dy = q[0] - p[0], q[1] - p[1]
        length = math.hypot(dx, dy)
        nx, ny = -dy / length * width / 2.0, dx / length * width / 2.0
        pts = [(p[0] + nx, p[1] + ny), (q[0] + nx, q[1] + ny), (q[0] - nx, q[1] - ny), (p[0] - nx, p[1] - ny)]
        b.slab(pts, 0.014, mat="crystal_pale", loc=(0.0, 0.0, loc[2] + 0.050), rot=rot)

    seam((-0.375, 0.137), (-0.072, 0.055))
    seam((0.210, 0.011), (0.475, 0.039))
    seam((0.083, -0.205), (0.008, -0.045))
    seam((0.008, -0.045), (0.075, -0.010), width=0.012)
    # Small loose glass splinters around the foot of the fall.
    for material, p, q, r1 in (
        ("glass_aqua", (-0.430, -0.260, 0.054), (-0.525, -0.285, 0.130), 0.040),
        ("glass_sky", (0.440, -0.245, 0.050), (0.520, -0.255, 0.142), 0.036),
        ("crystal_pale", (-0.085, -0.285, 0.048), (-0.125, -0.320, 0.103), 0.027),
    ):
        b.limb(p, q, r1, 0.006, segments=5, mat=material)
    return finish_prop(b, item, col)


@prop("shatter_e_refraction_ring")
def build_shatter_e(item, col):
    b = PropBuilder("obsidian", "bronze", "emit_prism_rose", "emit_prism_amber", "emit_prism_aqua", "emit_prism_violet")
    # Faceted obsidian plinth, bronze collar and short dark stem.
    b.cyl(0.338, 0.165, (0, 0, 0.0825), segments=8, mat="obsidian", r2=0.295)
    b.cyl(0.154, 0.034, (0, 0, 0.176), segments=8, mat="bronze", r2=0.142)
    b.cyl(0.089, 0.225, (0, 0, 0.262), segments=8, mat="obsidian", r2=0.066)
    # Thick faceted halo split into four restrained low-glow spectral quadrants.
    eps = rad(1.2)
    quadrant = [
        (0.0, "emit_prism_rose"),
        (PI / 2.0, "emit_prism_amber"),
        (PI, "emit_prism_aqua"),
        (3.0 * PI / 2.0, "emit_prism_violet"),
    ]
    for start, material in quadrant:
        b.torus(0.278, 0.056, (0, 0, 0.700), (PI / 2, 0, 0), major=3, minor=4, arc=(start + eps, start + PI / 2.0 - eps), mat=material, cap=True)
    # Four faceted bronze claw prongs clasp the ring at its cardinal seams.
    for angle in (0.0, PI / 2.0, PI, 3.0 * PI / 2.0):
        x, z = 0.278 * math.cos(angle), 0.700 + 0.278 * math.sin(angle)
        b.ico(1, (0.045, 0.065, 0.052), (x, -0.004, z), (0, -angle, 0), mat="bronze")
    return finish_prop(b, item, col)


@prop("shatter_w_angled_splinter_fins")
def build_shatter_w(item, col):
    b = PropBuilder("obsidian", "glass_violet", "glass_aqua", "glass_sky", "glass_deep", "glass_rose")
    # Irregular obsidian fracture base with a smaller shoulder chunk.
    b.ico(1, (0.495, 0.320, 0.115), (0.0, 0.020, 0.100), (rad(3), rad(-4), rad(12)), mat="obsidian")
    b.ico(1, (0.220, 0.185, 0.105), (-0.285, 0.080, 0.090), (rad(-6), rad(8), rad(-22)), mat="obsidian")
    # Five tapered splinter blades fanned at alternating leans from the base.
    fins = [
        # x, y, points_xz, thickness, lean_y_deg, yaw_z_deg, material
        (-0.360, 0.010, [(-0.105, 0.0), (0.105, 0.0), (0.086, 0.360), (0.020, 0.880), (-0.046, 0.560), (-0.115, 0.220)], 0.072, -19.0, -11.0, "glass_violet"),
        (-0.185, -0.035, [(-0.125, 0.0), (0.125, 0.0), (0.105, 0.460), (0.035, 1.220), (-0.022, 0.860), (-0.105, 0.340)], 0.084, 11.0, 6.0, "glass_aqua"),
        (-0.020, 0.028, [(-0.130, 0.0), (0.140, 0.0), (0.110, 0.420), (0.045, 1.080), (-0.026, 0.920), (-0.102, 0.380)], 0.090, -8.0, -4.5, "glass_sky"),
        (0.168, -0.018, [(-0.118, 0.0), (0.122, 0.0), (0.092, 0.440), (0.016, 1.150), (-0.050, 0.740), (-0.096, 0.280)], 0.080, 22.0, 10.0, "glass_deep"),
        (0.340, 0.020, [(-0.110, 0.0), (0.110, 0.0), (0.086, 0.350), (0.016, 0.790), (-0.036, 0.600), (-0.095, 0.200)], 0.070, -24.0, -14.0, "glass_rose"),
    ]
    for x, y, pts, thick, lean, yaw, material in fins:
        b.prism(pts, thick, mat=material, loc=(x, y, 0.070), rot=(0, rad(lean), rad(yaw)))
    return finish_prop(b, item, col)


# ---------------------------------------------------------------------------
# 11  LVL_blank  (Blank, fallback) - unplaced void
# ---------------------------------------------------------------------------

@prop("blank_n_faint_north_datum_pin")
def build_blank_n(item, col):
    b = PropBuilder("void_graphite", "void_slate", "void_pewter", "emit_void_lavender")
    # Small stepped survey foot and a very slender graphite datum needle.
    b.cyl(0.166, 0.034, (0, 0, 0.017), segments=8, mat="void_graphite")
    b.cyl(0.120, 0.022, (0, 0, 0.044), segments=8, mat="void_slate")
    b.limb((0, 0, 0.050), (0, 0, 1.515), 0.027, 0.013, segments=6, mat="void_graphite")
    # One pewter datum collar, a top ferrule and the very faint lavender pinhead.
    b.torus(0.052, 0.019, (0, 0, 0.322), major=8, minor=3, mat="void_pewter")
    b.cyl(0.033, 0.040, (0, 0, 1.502), segments=6, mat="void_pewter", r2=0.027)
    b.ico(1, (0.056, 0.056, 0.092), (0, 0, 1.585), (rad(4), rad(9), rad(18)), mat="emit_void_lavender")
    return finish_prop(b, item, col)


@prop("blank_s_south_baseline_block")
def build_blank_s(item, col):
    b = PropBuilder("void_slate", "void_stone_dark", "void_stone_mid", "void_stone_light", "void_graphite")
    # Three stepped neutral-grey reference tiers.
    b.cube((1.250, 0.470, 0.070), (0, 0, 0.035), mat="void_slate")
    b.cube((1.130, 0.390, 0.240), (0, 0, 0.190), mat="void_stone_mid")
    b.cube((1.100, 0.370, 0.034), (0, 0, 0.327), mat="void_stone_light")
    # Dark incised-looking baseline with spaced ticks, plus a shallow crown slot.
    b.cube((0.925, 0.015, 0.020), (0, -0.1955, 0.200), mat="void_graphite")
    for i, x in enumerate((-0.408, -0.204, 0.0, 0.204, 0.408)):
        h = 0.058 if i == 2 else 0.042
        b.cube((0.015, 0.015, h), (x, -0.1960, 0.200 + 0.006 + h / 2.0), mat="void_graphite")
    b.cube((0.050, 0.365, 0.014), (0, 0, 0.345), mat="void_graphite")
    # Small pair of graphite end notches reinforce the calibration read.
    for x in (-0.4625, 0.4625):
        b.cube((0.016, 0.014, 0.034), (x, -0.1960, 0.200), mat="void_graphite")
    return finish_prop(b, item, col)


@prop("blank_e_east_hairline_ring")
def build_blank_e(item, col):
    b = PropBuilder("void_graphite", "void_slate", "void_pewter", "emit_void_hairline")
    # Minimal two-step graphite foot, slim pewter stem and a hairline upright ring.
    b.cyl(0.152, 0.034, (0, 0, 0.017), segments=8, mat="void_graphite")
    b.cyl(0.106, 0.022, (0, 0, 0.044), segments=8, mat="void_slate")
    b.limb((0, 0, 0.052), (0, 0, 0.318), 0.018, 0.012, segments=6, mat="void_pewter")
    b.ico(1, (0.022, 0.021, 0.022), (0, 0, 0.312), mat="void_pewter")
    b.torus(0.265, 0.0115, (0, 0, 0.580), (PI / 2, 0, 0), major=16, minor=3, mat="emit_void_hairline")
    return finish_prop(b, item, col)


@prop("blank_w_west_mute_fins")
def build_blank_w(item, col):
    b = PropBuilder("void_graphite", "void_slate", "void_fin_sage", "void_fin_mist", "void_fin_mauve")
    # Low graphite rail with chamfered ends.
    b.slab([(-0.495, -0.165), (0.495, -0.165), (0.525, -0.135), (0.525, 0.135), (0.495, 0.165), (-0.495, 0.165), (-0.525, 0.135), (-0.525, -0.135)], 0.068, mat="void_graphite", loc=(0, 0, 0.034))
    b.cube((0.970, 0.250, 0.018), (0, 0, 0.074), mat="void_slate")
    # Six tapered acoustic blades, a quiet tent-like stride in height and muted colour.
    fins = [
        (-0.402, 0.54, 0.072, -0.027, 0.200, "void_slate"),
        (-0.242, 0.68, 0.078, -0.016, 0.228, "void_fin_sage"),
        (-0.081, 0.80, 0.084, -0.004, 0.250, "void_fin_mist"),
        (0.081, 0.82, 0.084, 0.006, 0.250, "void_fin_mauve"),
        (0.242, 0.70, 0.078, 0.016, 0.228, "void_fin_sage"),
        (0.402, 0.56, 0.072, 0.028, 0.200, "void_slate"),
    ]
    for x, height, width, shift, depth, material in fins:
        top_w = 0.032
        pts = [(-width / 2.0, 0.0), (width / 2.0, 0.0), (shift + top_w / 2.0, height), (shift - top_w / 2.0, height)]
        b.prism(pts, depth, mat=material, loc=(x, 0.0, 0.070))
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
