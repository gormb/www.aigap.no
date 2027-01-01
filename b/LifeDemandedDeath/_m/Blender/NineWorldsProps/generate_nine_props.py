"""Generate nine original low-poly props for the nine LDD worlds.

Run inside Blender (Scripting > Console): it builds a fresh scene named
LDD_NineWorldsProps, saves it as nine_worlds_props.blend next to this script,
and exports one FBX per prop to ./FBX for static-mesh import into Unreal.
The already open scene/file is left untouched on disk.
"""

import json
import math
import os

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

DEFAULT_OUT_DIR = r"C:\doc\www.aigap.no\b\LifeDemandedDeath\_m\Blender\NineWorldsProps"
OUT_DIR = os.environ.get("NW_PROPS_OUT", DEFAULT_OUT_DIR)
FBX_DIR = os.path.join(OUT_DIR, "FBX")
BLEND_PATH = os.path.join(OUT_DIR, "nine_worlds_props.blend")
REPORT_PATH = os.path.join(OUT_DIR, "nine_worlds_props_report.json")
SCENE_NAME = "LDD_NineWorldsProps"
PI = math.pi
rad = math.radians


def srgb_to_linear(channel):
    c = channel / 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def hex_rgba(value):
    value = value.lstrip("#")
    return tuple(srgb_to_linear(int(value[i:i + 2], 16)) for i in (0, 2, 4)) + (1.0,)


def make_material(name, hexcolor, metallic=0.0, roughness=0.5, emission=None, emission_strength=0.0):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    rgba = hex_rgba(hexcolor)
    bsdf.inputs["Base Color"].default_value = rgba
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if "IOR" in bsdf.inputs:
        bsdf.inputs["IOR"].default_value = 1.45
    try:
        if emission is not None:
            bsdf.inputs["Emission Color"].default_value = hex_rgba(emission)
            bsdf.inputs["Emission Strength"].default_value = emission_strength
    except Exception:
        pass
    mat.diffuse_color = rgba
    mat.metallic = metallic
    mat.roughness = roughness
    return mat


class Builder:
    """Accumulates flat-shaded low-poly parts into one mesh."""

    def __init__(self, materials):
        self.bm = bmesh.new()
        self.materials = materials

    def _transform(self, loc, rot=(0.0, 0.0, 0.0), scale=(1.0, 1.0, 1.0)):
        return (
            Matrix.Translation(loc)
            @ Euler(rot, "XYZ").to_matrix().to_4x4()
            @ Matrix.Diagonal((scale[0], scale[1], scale[2], 1.0))
        )

    def _tag(self, verts, mat):
        faces = set()
        for v in verts:
            for f in v.link_faces:
                faces.add(f)
        for f in faces:
            f.material_index = mat
            f.smooth = False

    def cube(self, size, loc=(0, 0, 0), rot=(0, 0, 0), mat=0):
        m = self._transform(loc, rot, size)
        g = bmesh.ops.create_cube(self.bm, size=1.0, matrix=m)
        self._tag(g["verts"], mat)

    def cyl(self, r, depth, loc=(0, 0, 0), segments=8, rot=(0, 0, 0), mat=0, r2=None):
        if r2 is None:
            r2 = r
        m = self._transform(loc, rot)
        g = bmesh.ops.create_cone(
            self.bm, cap_ends=True, cap_tris=False, segments=segments,
            radius1=r, radius2=r2, depth=depth, matrix=m,
        )
        self._tag(g["verts"], mat)

    def limb(self, p1, p2, r1, r2, segments=7, mat=0):
        a, b = Vector(p1), Vector(p2)
        direction = b - a
        rotation = direction.to_track_quat("Z", "Y").to_matrix().to_4x4()
        m = Matrix.Translation((a + b) / 2.0) @ rotation
        g = bmesh.ops.create_cone(
            self.bm, cap_ends=True, cap_tris=False, segments=segments,
            radius1=r1, radius2=r2, depth=direction.length, matrix=m,
        )
        self._tag(g["verts"], mat)

    def scale_all(self, factor):
        for v in self.bm.verts:
            v.co *= factor

    def uvsphere(self, u, v, radii, loc=(0, 0, 0), rot=(0, 0, 0), mat=0):
        m = self._transform(loc, rot, radii)
        g = bmesh.ops.create_uvsphere(
            self.bm, u_segments=u, v_segments=v, radius=1.0, matrix=m,
        )
        self._tag(g["verts"], mat)

    def ico(self, subdivisions, radii, loc=(0, 0, 0), rot=(0, 0, 0), mat=0):
        m = self._transform(loc, rot, radii)
        g = bmesh.ops.create_icosphere(
            self.bm, subdivisions=subdivisions, radius=1.0, matrix=m,
        )
        self._tag(g["verts"], mat)

    def prism(self, points_xz, thickness, mat=0, loc=(0, 0, 0), rot=(0, 0, 0)):
        m = self._transform(loc, rot)
        half = thickness / 2.0
        front = [self.bm.verts.new(m @ Vector((x, -half, z))) for x, z in points_xz]
        back = [self.bm.verts.new(m @ Vector((x, half, z))) for x, z in points_xz]
        n = len(points_xz)
        faces = [self.bm.faces.new(front), self.bm.faces.new(list(reversed(back)))]
        for i in range(n):
            j = (i + 1) % n
            faces.append(self.bm.faces.new((front[i], front[j], back[j], back[i])))
        for f in faces:
            f.material_index = mat
            f.smooth = False

    def loft(self, top, bottom, mat_top=0, mat_bottom=0, mat_side=0):
        topv = [self.bm.verts.new(Vector(p)) for p in top]
        botv = [self.bm.verts.new(Vector(p)) for p in bottom]
        n = len(top)
        faces = [(self.bm.faces.new(topv), mat_top), (self.bm.faces.new(list(reversed(botv))), mat_bottom)]
        for i in range(n):
            j = (i + 1) % n
            faces.append((self.bm.faces.new((topv[i], topv[j], botv[j], botv[i])), mat_side))
        for f, mat in faces:
            f.material_index = mat
            f.smooth = False

    def torus(self, major_radius, minor_radius, loc=(0, 0, 0), rot=(0, 0, 0), major=12, minor=4,
              arc=None, mat=0, cap=True):
        full = arc is None
        a0, a1 = (0.0, 2.0 * PI) if full else arc
        ring_count = major if full else major + 1
        m = self._transform(loc, rot)
        verts = []
        for i in range(ring_count):
            theta = a0 + (a1 - a0) * i / major
            for j in range(minor):
                phi = 2.0 * PI * j / minor
                rr = major_radius + minor_radius * math.cos(phi)
                local = Vector((rr * math.cos(theta), rr * math.sin(theta), minor_radius * math.sin(phi)))
                verts.append(self.bm.verts.new(m @ local))
        bm = self.bm
        for i in range(major):
            i2 = (i + 1) % ring_count if full else i + 1
            for j in range(minor):
                j2 = (j + 1) % minor
                f = bm.faces.new((verts[i * minor + j], verts[i2 * minor + j],
                                  verts[i2 * minor + j2], verts[i * minor + j2]))
                f.material_index = mat
                f.smooth = False
        if not full and cap:
            first = bm.faces.new(list(reversed(verts[:minor])))
            last = bm.faces.new(verts[major * minor:(major + 1) * minor])
            for f in (first, last):
                f.material_index = mat
                f.smooth = False

    def finish(self, name, collection, meta, center_xy=True):
        bm = self.bm
        bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
        xs = [v.co.x for v in bm.verts]
        ys = [v.co.y for v in bm.verts]
        zs = [v.co.z for v in bm.verts]
        minz = min(zs)
        if center_xy:
            cx, cy = (min(xs) + max(xs)) / 2.0, (min(ys) + max(ys)) / 2.0
        else:
            # Asymmetric props keep their authored footprint origin (e.g. a post base).
            cx, cy = 0.0, 0.0
        for v in bm.verts:
            v.co.x -= cx
            v.co.y -= cy
            v.co.z -= minz
        mesh = bpy.data.meshes.new(name)
        bm.to_mesh(mesh)
        bm.free()
        for material in self.materials:
            mesh.materials.append(material)
        mesh.update()
        mesh.calc_loop_triangles()
        obj = bpy.data.objects.new(name, mesh)
        collection.objects.link(obj)
        for key, value in meta.items():
            obj[key] = value
        return obj


def build_tungsten_coupe(col):
    mats = [
        make_material("NW_SmokedAmberGlass", "#C97B4A", 0.0, 0.14, emission="#FF9E52", emission_strength=0.32),
        make_material("NW_TungstenRim", "#FFD28A", 0.0, 0.25, emission="#FFB45E", emission_strength=3.0),
        make_material("NW_BarDarkMetal", "#23262E", 0.4, 0.45),
        make_material("NW_AmberLiquid", "#F6A94A", 0.0, 0.15, emission="#FF9C3E", emission_strength=0.6),
    ]
    b = Builder(mats)
    b.cyl(0.19, 0.035, (0, 0, 0.0175), segments=12, mat=2, r2=0.16)
    b.cyl(0.022, 0.50, (0, 0, 0.285), segments=8, mat=2, r2=0.016)
    b.cyl(0.020, 0.31, (0, 0, 0.63), segments=12, mat=0, r2=0.255)
    b.torus(0.255, 0.014, loc=(0, 0, 0.785), major=12, minor=4, mat=1)
    b.cyl(0.218, 0.012, (0, 0, 0.787), segments=12, mat=3)
    return b.finish("SM_TungstenCoupe", col, {"ldd_level": "LVL_barNight", "ldd_id": "xcb"})


def build_sunlit_skerry(col):
    mats = [
        make_material("NW_TidalTeal", "#4FA9B8", 0.0, 0.18, emission="#1C6F86", emission_strength=0.12),
        make_material("NW_BleachedGranite", "#E0CFAF", 0.0, 0.85),
        make_material("NW_SkerryShadow", "#7D8994", 0.0, 0.9),
        make_material("NW_SunlitCrest", "#F7E0A3", 0.0, 0.7),
    ]
    b = Builder(mats)
    b.cyl(0.60, 0.06, (0, 0, 0.03), segments=10, rot=(0, 0, rad(12)), mat=0)
    b.ico(2, (0.34, 0.29, 0.31), (-0.08, 0.03, 0.30), (rad(12), rad(-14), rad(25)), mat=1)
    b.ico(2, (0.24, 0.21, 0.19), (-0.38, 0.06, 0.185), (rad(-8), rad(20), rad(-30)), mat=2)
    b.ico(2, (0.23, 0.18, 0.16), (0.35, -0.03, 0.158), (rad(10), rad(15), rad(48)), mat=3)
    b.ico(2, (0.145, 0.13, 0.26), (0.17, 0.13, 0.255), (rad(-10), rad(18), rad(30)), mat=1)
    return b.finish("SM_SunlitSkerry", col, {"ldd_level": "LVL_coastSun", "ldd_id": "xbd"})


def build_balance_scale(col):
    mats = [
        make_material("NW_JetIron", "#2E3A44", 0.5, 0.35),
        make_material("NW_AntiqueGold", "#D6A84B", 0.7, 0.3),
        make_material("NW_DarkBronze", "#7A5C2E", 0.65, 0.4),
    ]
    b = Builder(mats)
    b.cyl(0.27, 0.07, (0, 0, 0.035), segments=12, mat=0)
    b.cyl(0.17, 0.04, (0, 0, 0.087), segments=12, mat=2)
    b.cyl(0.085, 0.045, (0, 0, 0.17), segments=10, mat=1)
    b.cyl(0.065, 1.35, (0, 0, 0.795), segments=10, mat=0, r2=0.04)
    b.ico(1, (0.075, 0.075, 0.075), (0, 0, 1.44), mat=1)
    b.cyl(0.032, 1.12, (0, 0, 1.44), segments=8, rot=(0, PI / 2, 0), mat=1)
    b.ico(1, (0.058, 0.058, 0.058), (0, 0, 1.52), mat=1)
    for side in (-1, 1):
        cx = side * 0.52
        b.cyl(0.07, 0.11, (cx, 0, 0.745), segments=12, mat=1, r2=0.255)
        b.cyl(0.225, 0.008, (cx, 0, 0.803), segments=12, mat=2)
        b.limb((side * 0.52, 0, 1.425), (cx - 0.20, 0, 0.802), 0.012, 0.012, segments=5, mat=2)
        b.limb((side * 0.52, 0, 1.425), (cx + 0.20, 0, 0.802), 0.012, 0.012, segments=5, mat=2)
    return b.finish("SM_BalanceScale", col, {"ldd_level": "LVL_court", "ldd_id": "xrm"})


def build_bent_birch(col):
    mats = [
        make_material("NW_BirchBark", "#D8D2C2", 0.0, 0.72),
        make_material("NW_BirchRoots", "#4A4E52", 0.0, 0.8),
        make_material("NW_BirchLeafDeep", "#2F5D50", 0.0, 0.7),
        make_material("NW_BirchLeafMid", "#3F7A66", 0.0, 0.68),
        make_material("NW_BirchLeafLight", "#7FAE92", 0.0, 0.62),
    ]
    b = Builder(mats)
    b.cyl(0.16, 0.22, (0, 0, 0.11), segments=8, mat=1, r2=0.10)
    roots = [
        ((0.0, 0.0, 0.15), (0.30, 0.04, 0.025), 0.075, 0.018),
        ((0.0, 0.0, 0.15), (-0.27, 0.06, 0.02), 0.07, 0.018),
        ((0.0, 0.0, 0.15), (0.03, -0.28, 0.02), 0.065, 0.016),
        ((0.0, 0.0, 0.15), (-0.04, 0.24, 0.025), 0.06, 0.016),
    ]
    for a, c, r1, r2 in roots:
        b.limb(a, c, r1, r2, segments=6, mat=1)
    trunk = [
        ((0.0, 0.0, 0.14), 0.105), ((0.025, 0.0, 0.48), 0.092), ((-0.095, 0.03, 0.90), 0.078),
        ((-0.055, 0.05, 1.28), 0.062), ((0.075, 0.03, 1.60), 0.046), ((0.21, 0.0, 1.90), 0.026),
        ((0.285, 0.0, 2.02), 0.010),
    ]
    for i in range(len(trunk) - 1):
        p1, r1 = trunk[i]
        p2, r2 = trunk[i + 1]
        b.limb(p1, p2, r1, r2, segments=8, mat=0)
    bands = [
        ((-0.04, 0.02, 0.76), (-0.065, 0.03, 0.83), 0.081, 0.080),
        ((0.0, 0.04, 1.36), (0.02, 0.045, 1.43), 0.064, 0.062),
    ]
    for a, c, r1, r2 in bands:
        b.limb(a, c, r1, r2, segments=8, mat=1)
    b.limb((-0.085, 0.03, 1.10), (-0.37, 0.035, 1.46), 0.035, 0.012, segments=6, mat=0)
    b.limb((0.01, 0.04, 1.40), (0.34, 0.05, 1.72), 0.030, 0.010, segments=6, mat=0)
    b.ico(1, (0.25, 0.21, 0.19), (-0.40, 0.03, 1.50), (rad(8), rad(-10), rad(18)), mat=2)
    b.ico(1, (0.24, 0.19, 0.17), (0.37, 0.04, 1.76), (rad(-6), rad(14), rad(-22)), mat=3)
    b.ico(1, (0.29, 0.24, 0.21), (0.28, 0.0, 2.00), (rad(10), rad(8), rad(30)), mat=3)
    b.ico(1, (0.19, 0.17, 0.15), (0.03, 0.10, 1.64), (rad(-12), rad(-8), rad(40)), mat=4)
    b.scale_all(0.80)
    return b.finish("SM_BentBirch", col, {"ldd_level": "LVL_forestRun", "ldd_id": "xfm"})


def build_gas_pump(col):
    mats = [
        make_material("NW_PumpRed", "#D64045", 0.15, 0.35),
        make_material("NW_PumpCream", "#F4E7C3", 0.0, 0.45),
        make_material("NW_RubberCharcoal", "#24282E", 0.0, 0.65),
        make_material("NW_Brass", "#D9A441", 0.85, 0.28),
        make_material("NW_GlobeWarm", "#FFE9A8", 0.0, 0.25, emission="#FFD36B", emission_strength=1.2),
        make_material("NW_PumpDisplay", "#143642", 0.2, 0.2),
    ]
    b = Builder(mats)
    b.cube((0.54, 0.40, 0.10), (0, 0, 0.05), mat=2)
    b.cube((0.46, 0.32, 1.05), (0, 0, 0.625), mat=0)
    b.cube((0.475, 0.335, 0.045), (0, 0, 0.125), mat=3)
    b.uvsphere(12, 6, (0.25, 0.19, 0.19), (0, 0, 1.12), mat=0)
    b.cyl(0.095, 0.055, (0, 0, 1.325), segments=10, mat=3)
    b.uvsphere(10, 6, (0.155, 0.155, 0.165), (0, 0, 1.50), mat=4)
    for side in (-1, 1):
        b.cube((0.30, 0.024, 0.55), (0, side * 0.164, 0.80), mat=1)
        b.cube((0.20, 0.016, 0.13), (0, side * 0.181, 0.955), mat=5)
    b.torus(0.235, 0.030, loc=(0.35, 0, 0.71), rot=(PI / 2, 0, 0), major=14, minor=4, mat=2)
    return b.finish("SM_GasPump", col, {"ldd_level": "LVL_gasRain", "ldd_id": "xss"})


def build_dumbbell(col):
    mats = [
        make_material("NW_CastIron", "#2B2D33", 0.55, 0.5),
        make_material("NW_Chrome", "#B8C0CC", 0.9, 0.22),
        make_material("NW_AccentOrange", "#F28C28", 0.3, 0.35),
    ]
    b = Builder(mats)
    b.cyl(0.22, 0.15, (-0.315, 0, 0.22), segments=10, rot=(0, PI / 2, 0), mat=0)
    b.cyl(0.22, 0.15, (0.315, 0, 0.22), segments=10, rot=(0, PI / 2, 0), mat=0)
    b.cyl(0.165, 0.11, (-0.446, 0, 0.22), segments=10, rot=(0, PI / 2, 0), mat=0)
    b.cyl(0.165, 0.11, (0.446, 0, 0.22), segments=10, rot=(0, PI / 2, 0), mat=0)
    b.cyl(0.085, 0.055, (-0.225, 0, 0.22), segments=8, rot=(0, PI / 2, 0), mat=2)
    b.cyl(0.085, 0.055, (0.225, 0, 0.22), segments=8, rot=(0, PI / 2, 0), mat=2)
    b.cyl(0.048, 0.48, (0, 0, 0.22), segments=10, rot=(0, PI / 2, 0), mat=1)
    return b.finish("SM_Dumbbell", col, {"ldd_level": "LVL_gym", "ldd_id": "xbt"})


def build_iv_drip_stand(col):
    mats = [
        make_material("NW_ClinicSteel", "#AFC0D0", 0.7, 0.3),
        make_material("NW_SlateBase", "#4D6175", 0.4, 0.45),
        make_material("NW_IVFluid", "#58C4D6", 0.0, 0.18, emission="#2FA9C4", emission_strength=0.25),
        make_material("NW_LabelCream", "#F2F4EE", 0.0, 0.6),
    ]
    b = Builder(mats)
    for k in range(5):
        angle = rad(72.0 * k)
        b.cube((0.42, 0.068, 0.05), (0.25 * math.cos(angle), 0.25 * math.sin(angle), 0.045),
               (0, 0, angle), mat=1)
    b.cyl(0.105, 0.075, (0, 0, 0.0475), segments=8, mat=1)
    b.cyl(0.038, 0.74, (0, 0, 0.445), segments=8, mat=0)
    b.cyl(0.026, 0.86, (0, 0, 1.21), segments=8, mat=0)
    b.cyl(0.022, 0.45, (0, 0, 1.605), segments=6, rot=(0, PI / 2, 0), mat=0)
    for x in (-0.205, 0.205):
        b.torus(0.067, 0.018, loc=(x, 0, 1.55), rot=(PI / 2, 0, 0), major=8, minor=4, mat=0)
    b.uvsphere(10, 6, (0.12, 0.052, 0.185), (0.205, 0, 1.315), mat=2)
    b.cyl(0.032, 0.06, (0.205, 0, 1.49), segments=8, mat=0)
    for side in (-1, 1):
        b.cube((0.11, 0.014, 0.075), (0.205, side * 0.048, 1.31), mat=3)
    b.cyl(0.036, 0.11, (0.205, 0, 1.075), segments=10, mat=2)
    b.cyl(0.012, 0.44, (0.205, 0, 0.80), segments=6, mat=2)
    return b.finish("SM_IVDripStand", col, {"ldd_level": "LVL_icu", "ldd_id": "xma"})


def build_anchor(col):
    mats = [
        make_material("NW_AnchorBrass", "#C99A4A", 0.8, 0.3),
        make_material("NW_AgedBronze", "#7A5C2E", 0.7, 0.4),
    ]
    b = Builder(mats)
    b.cyl(0.06, 1.29, (0, 0, 0.76), segments=8, mat=0, r2=0.038)
    b.ico(1, (0.118, 0.10, 0.118), (0, 0, 0.118), mat=0)
    arc = (rad(160), rad(380))
    b.torus(0.44, 0.052, loc=(0, 0, 0.56), rot=(PI / 2, 0, 0), major=12, minor=5, arc=arc, mat=0)
    for side in (-1, 1):
        beta = side * rad(20)
        center_x = side * (0.44 * math.cos(rad(20)) - 0.342 * 0.09)
        center_z = 0.56 + 0.44 * math.sin(rad(20)) + 0.94 * 0.09
        b.cyl(0.105, 0.24, (center_x, 0, center_z), segments=8, rot=(0, beta, 0), mat=0, r2=0.0)
    b.cyl(0.045, 0.84, (0, 0, 1.255), segments=8, rot=(0, PI / 2, 0), mat=1)
    for x in (-0.425, 0.425):
        b.ico(1, (0.075, 0.075, 0.075), (x, 0, 1.255), mat=0)
    b.cyl(0.055, 0.10, (0, 0, 1.435), segments=8, mat=1)
    b.torus(0.115, 0.032, loc=(0, 0, 1.595), rot=(PI / 2, 0, 0), major=12, minor=4, mat=0)
    return b.finish("SM_Anchor", col, {"ldd_level": "LVL_marina", "ldd_id": "xmg"})


def build_glass_shards(col):
    mats = [
        make_material("NW_IceGlass", "#73D2F6", 0.1, 0.12, emission="#2AA7E0", emission_strength=0.18),
        make_material("NW_DeepGlass", "#2E8BC0", 0.1, 0.15, emission="#1B6FA8", emission_strength=0.12),
        make_material("NW_FrostGlass", "#DDF6FF", 0.05, 0.08, emission="#9FE4FF", emission_strength=0.2),
    ]
    b = Builder(mats)
    shards = [
        ((0.185, 0.125, 0.56), (0.00, 0.00, 0.50), (rad(5), rad(-7), rad(12)), 0),
        ((0.15, 0.11, 0.42), (-0.26, 0.03, 0.36), (rad(-6), rad(-24), rad(15)), 1),
        ((0.135, 0.10, 0.37), (0.26, 0.02, 0.32), (rad(6), rad(26), rad(-18)), 2),
        ((0.12, 0.10, 0.30), (0.04, 0.20, 0.27), (rad(-20), rad(6), rad(35)), 1),
        ((0.11, 0.085, 0.23), (-0.16, -0.18, 0.17), (rad(24), rad(-18), rad(10)), 2),
        ((0.09, 0.07, 0.17), (0.15, -0.21, 0.13), (rad(30), rad(20), rad(-25)), 0),
        ((0.065, 0.05, 0.13), (-0.46, -0.06, 0.08), (rad(8), rad(-40), rad(20)), 2),
        ((0.06, 0.05, 0.12), (0.47, -0.04, 0.075), (rad(-10), rad(42), rad(-15)), 1),
    ]
    for radii, loc, rot, mat in shards:
        b.ico(1, radii, loc, rot, mat)
    return b.finish("SM_GlassShards", col, {"ldd_level": "LVL_shatter", "ldd_id": "xdic"})


BUILDERS = [
    (build_tungsten_coupe, "Smoked-amber coupe glass with a softly glowing tungsten rim", "LVL_barNight", "xcb"),
    (build_sunlit_skerry, "Sun-bleached skerry outcrop rising from a small pale-teal tidal pool", "LVL_coastSun", "xbd"),
    (build_balance_scale, "Antique-gold balance scale with two hanging pans on a jet-iron pillar", "LVL_court", "xrm"),
    (build_bent_birch, "Crooked pale-trunked mountain birch with exposed roots and sparse angular canopy", "LVL_forestRun", "xfm"),
    (build_gas_pump, "Retro red gas pump with cream panels, warm globe and wrapped hose", "LVL_gasRain", "xss"),
    (build_dumbbell, "Cast-iron dumbbell with chrome grip and orange collars", "LVL_gym", "xbt"),
    (build_iv_drip_stand, "Rolling IV pole with twin hooks and a hanging aqua drip bag", "LVL_icu", "xma"),
    (build_anchor, "Brass ship's anchor with curved arms, flukes and top ring", "LVL_marina", "xmg"),
    (build_glass_shards, "Cluster of eight faceted ice-blue glass shards bursting upward", "LVL_shatter", "xdic"),
]

GRID_COLS = 3
GRID_SPACING = 2.6


def generate():
    os.makedirs(FBX_DIR, exist_ok=True)
    old = bpy.data.scenes.get(SCENE_NAME)
    if old is not None:
        bpy.data.scenes.remove(old)
    scene = bpy.data.scenes.new(SCENE_NAME)
    bpy.context.window.scene = scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0
    scene.unit_settings.length_unit = "METERS"
    scene.render.fps = 30
    col = bpy.data.collections.new("LDD_NineWorldsProps")
    scene.collection.children.link(col)
    bpy.context.view_layer.update()

    objects = []
    report = {"blender": bpy.app.version_string, "scene": SCENE_NAME, "blend": BLEND_PATH, "props": []}
    for index, (builder, description, level, lvl_id) in enumerate(BUILDERS):
        obj = builder(col)
        mesh = obj.data
        mesh.calc_loop_triangles()
        xs = [v.co.x for v in mesh.vertices]
        ys = [v.co.y for v in mesh.vertices]
        zs = [v.co.z for v in mesh.vertices]
        report["props"].append({
            "index": index,
            "asset": obj.name,
            "level": level,
            "id": lvl_id,
            "description": description,
            "vertices": len(mesh.vertices),
            "edges": len(mesh.edges),
            "polygons": len(mesh.polygons),
            "triangles": len(mesh.loop_triangles),
            "materials": [m.name for m in mesh.materials],
            "bounds_min_m": [round(min(xs), 4), round(min(ys), 4), round(min(zs), 4)],
            "bounds_max_m": [round(max(xs), 4), round(max(ys), 4), round(max(zs), 4)],
            "size_m": [round(max(xs) - min(xs), 4), round(max(ys) - min(ys), 4), round(max(zs) - min(zs), 4)],
        })
        objects.append(obj)

    # Export from the origin so every FBX has a clean bottom-centre pivot.
    for obj, entry in zip(objects, report["props"]):
        obj.location = (0.0, 0.0, 0.0)
        for other in bpy.context.view_layer.objects:
            other.select_set(False)
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        fbx_name = obj.name + ".fbx"
        fbx_path = os.path.join(FBX_DIR, fbx_name)
        bpy.ops.export_scene.fbx(
            filepath=fbx_path,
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
            use_custom_props=False,
            add_leaf_bones=False,
            bake_anim=False,
            path_mode="AUTO",
            embed_textures=False,
        )
        entry["fbx"] = fbx_path
        entry["fbx_bytes"] = os.path.getsize(fbx_path)

    # Present the nine props in a 3 x 3 grid in the saved Blender scene.
    for index, obj in enumerate(objects):
        row, column = divmod(index, GRID_COLS)
        obj.location = ((column - 1) * GRID_SPACING, (1 - row) * GRID_SPACING, 0.0)
    for other in bpy.context.view_layer.objects:
        other.select_set(False)
    objects[0].select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    bpy.context.view_layer.update()

    report["total_triangles"] = sum(p["triangles"] for p in report["props"])
    report["total_vertices"] = sum(p["vertices"] for p in report["props"])
    report["total_fbx_bytes"] = sum(p["fbx_bytes"] for p in report["props"])
    with open(REPORT_PATH, "w", encoding="utf-8") as handle:
        json.dump(report, handle, indent=2)

    bpy.ops.wm.save_as_mainfile(filepath=BLEND_PATH, check_existing=False)
    print("NINE_WORLDS_PROPS_OK", len(objects), "props", report["total_triangles"], "tris")
    return report


if __name__ == "__main__":
    generate()
