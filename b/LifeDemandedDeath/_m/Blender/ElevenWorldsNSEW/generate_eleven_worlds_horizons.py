"""44 large world-specific horizon environments for the eleven LDD worlds.

Second layer, authored after the foreground compass-edge props proved too small
for the brief.  One low-poly environment per world and cardinal bearing.  Each
is a dense, multi-feature composition (terrain plus nature / district / water)
built to read from 100-500 m away, flat-shaded and texture-free.  World +Y is
North, +X East; the facing rotation is baked in like the prop layer.
"""

import importlib.util
import json
import math
import os
import sys
from datetime import datetime, timezone

import bmesh
import bpy
from mathutils import Matrix, Vector

HERE = r"C:\doc\www.aigap.no\b\LifeDemandedDeath\_m\Blender\ElevenWorldsNSEW"
BASE_PATH = os.path.join(HERE, "generate_eleven_worlds_nsew.py")
_spec = importlib.util.spec_from_file_location("ldd_nsew_base", BASE_PATH)
base = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = base
_spec.loader.exec_module(base)

PI = math.pi
rad = math.radians
SCENE_NAME = "LDD_ElevenWorldsHorizons"
ROOT_COLLECTION = "LDD_ElevenWorldsHorizons"
MANIFEST_PATH = os.path.join(HERE, "horizon_manifest.json")
BLEND_PATH = os.path.join(HERE, "eleven_worlds_horizons.blend")
REPORT_PATH = os.path.join(HERE, "eleven_worlds_horizons_report.json")
FBX_DIR = os.path.join(HERE, "FBX_Horizons")
EMISSION_CAP = base.EMISSION_CAP
COMPASS = base.COMPASS
PropBuilder = base.PropBuilder

class HB(PropBuilder):
    """PropBuilder that pulls any existing palette colour by key on first use."""

    def __init__(self, *keys):
        self.mat_keys = list(keys)
        self.mat_index = {k: i for i, k in enumerate(keys)}
        base.Builder.__init__(self, [base.get_material(k) for k in keys])

    def _idx(self, mat):
        if isinstance(mat, str) and mat not in self.mat_index:
            if mat not in base.MAT_SPECS:
                raise KeyError("Unknown palette key " + mat)
            self.mat_index[mat] = len(self.mat_keys)
            self.mat_keys.append(mat)
            self.materials.append(base.get_material(mat))
        return super()._idx(mat)

    def finish(self, name, collection, meta, center_xy=True):
        used = sorted({f.material_index for f in self.bm.faces})
        if used and (used[0] < 0 or used[-1] >= len(self.materials)):
            bad = [(f.material_index, len(f.verts), tuple(round(c, 1) for c in f.calc_center_median())) for f in self.bm.faces if f.material_index >= len(self.materials)]
            raise RuntimeError("HB material index mismatch %s materials=%d keys=%s badfaces=%s" % (name, len(self.materials), self.mat_keys, bad[:5]))
        return super().finish(name, collection, meta, center_xy=center_xy)


BUILDERS = {}


def scene(anchor_id):
    def wrap(fn):
        BUILDERS[anchor_id] = fn
        return fn
    return wrap


# ---------------------------------------------------------------------------
# Scale-model kit. Coordinates and sizes are metres.
# ---------------------------------------------------------------------------

def ground(b, w, d, mat, z=0.0, x=0.0, y=0.0):
    b.cube((w, d, 0.8), (x, y, z - 0.4), mat=mat)


def mid(b, x, y, bw, bd, bh, mat, top=None, chirp=0.0, yaw=0.0, base=0.0):
    """Banded low-poly office / apartment block. chirp drops tiers back in plan."""
    rot = (0, 0, rad(yaw))
    b.cube((bw, bd, bh), (x, y, base + bh / 2), rot, mat=mat)
    if top:
        th = bh * 0.24
        b.cube((bw * 0.72, bd * 0.72, th), (x, y, base + bh + th / 2), rot, mat=top)
        if chirp:
            sh = chirp
            b.cyl(max(bw, bd) * 0.055, sh, (x, y, base + bh + th + sh / 2), segments=5, rot=rot, mat=top, r2=0.02)


def tower(b, x, y, bw, h, mat, top, bh=0.0, spire=0.0, stripes=0, stripe_mat=None, base=0.0):
    mid(b, x, y, bw, bw, h, mat, top, spire, base=base)
    if stripes and stripe_mat:
        for i in range(stripes):
            sx = x + (i - (stripes - 1) / 2.0) * bw * 0.68 / max(1, stripes)
            b.cube((bw * 0.045, 0.22, h * 0.62), (sx, y - bw / 2 - 0.06, base + h * 0.48), mat=stripe_mat)


def hip(b, x, y, w, d, h, mat, rotz=0.0):
    """Hipped or pyramidal roof, footprint w x d, apex at height h."""
    R = Matrix.Rotation(rad(rotz), 3, "Z")
    T = Vector((x, y, h))
    pts = [Vector((-w / 2, -d / 2, 0)), Vector((w / 2, -d / 2, 0)), Vector((w / 2, d / 2, 0)), Vector((-w / 2, d / 2, 0))]
    vs = [b.bm.verts.new(R @ p) for p in pts]
    apex = b.bm.verts.new(R @ Vector((0, 0, h)))
    for i in range(4):
        f = b.bm.faces.new((vs[i], vs[(i + 1) % 4], apex))
        f.material_index = b._idx(mat)
        f.smooth = False


def gable(b, x, y, z, w, d, h, roofmat, wallmat, yaw=0.0, over=0.35):
    """Gable roof, ridge along local X, eaves at z."""
    R = Matrix.Rotation(rad(yaw), 3, "Z")
    T = Vector((x, y, z))
    ww = w / 2 + over
    dd = d / 2 + over
    e = [Vector((-ww, -dd, 0)), Vector((ww, -dd, 0)), Vector((ww, dd, 0)), Vector((-ww, dd, 0))]
    vs = [b.bm.verts.new(R @ p + T) for p in e]
    r0 = b.bm.verts.new(R @ Vector((-ww, 0, h)) + T)
    r1 = b.bm.verts.new(R @ Vector((ww, 0, h)) + T)
    for corners, mat in (((vs[0], vs[1], r1, r0), roofmat), ((vs[2], vs[3], r0, r1), roofmat),
                         ((vs[1], vs[2], r1), wallmat), ((vs[3], vs[0], r0), wallmat)):
        f = b.bm.faces.new(corners)
        f.material_index = b._idx(mat)
        f.smooth = False


def house(b, x, y, w, d, h, wall, roof, roof_h=None, yaw=0.0, base=0.0):
    rot = (0, 0, rad(yaw))
    b.cube((w, d, h), (x, y, base + h / 2), rot, mat=wall)
    gable(b, x, y, base + h, w, d, roof_h if roof_h else d * 0.46, roof, wall, yaw=yaw)


def roof_flat_trim(b, x, y, z, w, d, mat, h=0.55):
    b.cube((w + 0.6, d + 0.6, h), (x, y, z + h / 2), mat=mat)


def ridge(b, width, depth, peaks, low, high, snow=None, snowline=None, nx=14, ny=7, rough=0.06, y=0.0, seed=0.0):
    """Faceted heightfield mountain terrain with a two-tone rock / cap material.

    Design calls pass (low_height_marker, base_material, cap_material, cap_height).
    The numeric first value is kept as the lowland design threshold; cap height is
    either the explicit snowline or, when omitted, a fraction of the tallest peak.
    """
    numeric_mode = isinstance(low, (int, float))
    if numeric_mode:
        base_mat, cap_mat, explicit_line = high, snow, snowline
    else:
        base_mat, cap_mat, explicit_line = low, high, snow
        snowline = None
    verts = []
    maxh = 0.0
    for j in range(ny + 1):
        row = []
        v = j / ny
        for i in range(nx + 1):
            u = i / nx
            x = (u - 0.5) * width
            yy = (v - 0.5) * depth + y
            # deterministic coarse facet jitter, interior only
            if 0 < i < nx:
                x += math.sin(i * 12.9898 + j * 78.233 + seed) * width / nx * 0.23
            if 0 < j < ny:
                yy += math.cos(i * 39.346 + j * 11.135 + seed) * depth / ny * 0.20
            h = 0.0
            for (px, py, ph, sx, sy) in peaks:
                dx = (x - px) / sx
                dy = (yy - y - py) / sy
                h = max(h, ph * math.exp(-dx * dx - dy * dy))
            # broad low ridge shoulder for a continuous silhouette
            h = max(h, low * (0.55 + 0.45 * math.sin(u * PI)))
            # irregular crag noise
            h *= 1.0 + rough * (math.sin(i * 8.37 + j * 5.91 + seed) + 0.5 * math.cos(i * 3.77 - j * 9.13 + seed))
            # taper to zero at the outer boundary
            edge = min(1.0, min(i, nx - i) / 1.0, min(j, ny - j) / 1.0 + 0.18)
            h *= edge
            row.append(b.bm.verts.new(Vector((x, yy, max(0.0, h)))))
            maxh = max(maxh, h)
        verts.append(row)
    for j in range(ny):
        for i in range(nx):
            a, c, d, e = verts[j][i], verts[j + 1][i], verts[j + 1][i + 1], verts[j][i + 1]
            avg = (a.co.z + c.co.z + d.co.z + e.co.z) / 4.0
            if numeric_mode:
                if cap_mat is None:
                    mat = base_mat
                elif isinstance(explicit_line, (int, float)):
                    mat = cap_mat if avg >= explicit_line else base_mat
                else:
                    mat = cap_mat if avg > max(3.5, maxh * 0.24) else base_mat
            else:
                mat = cap_mat if avg > max(3.5, maxh * 0.24) else base_mat
                if snowline is not None and avg >= snowline:
                    mat = high
            f = b.bm.faces.new((a, c, d, e))
            f.material_index = b._idx(mat)
            f.smooth = False


def water(b, w, d, mat, z=1.3, x=0.0, y=-28.0, skew=0.0):
    pts = [(-w / 2 + skew, -d / 2), (-w * 0.22 + skew, -d / 2 - 2.0), (w * 0.30 + skew, -d / 2), (w / 2 + skew, -d / 2 + 3.0),
           (w / 2 + skew - 3.0, d / 2), (w * 0.15 + skew, d / 2 + 2.0), (-w / 2 + skew + 2.0, d / 2), (-w / 2 + skew, d * 0.15)]
    b.slab(pts, 0.6, mat=mat, loc=(x, y, z - 0.3))


def ribbon(b, pts, widths, mat, z=1.55):
    """Opaque winding river strip. pts are (x, y) in metres."""
    left, right = [], []
    for i, (x, y) in enumerate(pts):
        if i == 0:
            dx, dy = pts[1][0] - x, pts[1][1] - y
        elif i == len(pts) - 1:
            dx, dy = x - pts[i - 1][0], y - pts[i - 1][1]
        else:
            dx, dy = pts[i + 1][0] - pts[i - 1][0], pts[i + 1][1] - pts[i - 1][1]
        L = math.hypot(dx, dy) or 1.0
        nx_, ny_ = -dy / L, dx / L
        hw = widths[i] / 2.0
        left.append(b.bm.verts.new(Vector((x + nx_ * hw, y + ny_ * hw, z))))
        right.append(b.bm.verts.new(Vector((x - nx_ * hw, y - ny_ * hw, z))))
    for i in range(len(pts) - 1):
        f = b.bm.faces.new((left[i], right[i], right[i + 1], left[i + 1]))
        f.material_index = b._idx(mat)
        f.smooth = False
        # thin vertical skirt gives the river body at the near bank
        for va, vb in ((right[i], right[i + 1]),):
            pass


def ribbon_banks(b, pts, widths, bankmat, zwater=1.55, bank=1.8, z=0.12):
    """Sandy / grassy embankment strips just outside both river banks."""
    for sign in (-1.0, 1.0):
        edge, outer = [], []
        for i, (x, y) in enumerate(pts):
            if i == 0:
                dx, dy = pts[1][0] - x, pts[1][1] - y
            elif i == len(pts) - 1:
                dx, dy = x - pts[i - 1][0], y - pts[i - 1][1]
            else:
                dx, dy = pts[i + 1][0] - pts[i - 1][0], pts[i + 1][1] - pts[i - 1][1]
            L = math.hypot(dx, dy) or 1.0
            nx_, ny_ = -dy / L, dx / L
            hw = widths[i] / 2.0
            edge.append(b.bm.verts.new(Vector((x + sign * nx_ * hw, y + sign * ny_ * hw, z))))
            outer.append(b.bm.verts.new(Vector((x + sign * nx_ * (hw + bank), y + sign * ny_ * (hw + bank), z))))
        for i in range(len(pts) - 1):
            corners = (edge[i], outer[i], outer[i + 1], edge[i + 1]) if sign > 0 else (edge[i], edge[i + 1], outer[i + 1], outer[i])
            f = b.bm.faces.new(corners)
            f.material_index = b._idx(bankmat)
            f.smooth = False


def arch_bridge(b, x, y, z, span, width, rise, deckmat, stone):
    """Low-poly arched stone bridge over a river, deck across X."""
    # deck as shallow camber of 5 segments
    n = 6
    half = span / 2.0
    pts = []
    for i in range(n + 1):
        dx = -half + span * i / n
        zz = z + rise * (1.0 - (dx / half) ** 2)
        pts.append((dx, zz))
    for i in range(n):
        x1, z1 = pts[i]
        x2, z2 = pts[i + 1]
        b.bar((x + x1, y, z1), (x + x2, y, z2), width, 1.3, deckmat)
    # piers down into the water, including two prominent abutment piers
    for i in (0, 1, 2, 4, 5, 6):
        px, pz = pts[i]
        b.cube((span * 0.065, width * 0.84, pz - 0.3), (x + px, y, 0.3 + (pz - 0.3) / 2.0), mat=stone)
    # parapet rail posts
    for i in range(n + 1):
        px, pz = pts[i]
        b.cube((0.7, 0.7, 1.3), (x + px, y - width * 0.41, pz + 0.65), mat=stone)


def pine(b, x, y, h, leaf, trunk="root_bark", z=0.0, tiers=3, rot=0.0):
    b.cyl(h * 0.060, h * 0.36, (x, y, z + h * 0.18), segments=5, mat=trunk, r2=h * 0.035)
    specs = [(0.165, 0.57, 0.270), (0.420, 0.79, 0.212), (0.650, 1.02, 0.152)][:tiers] if tiers == 3 else [(0.18, 0.62, 0.255), (0.49, 1.02, 0.185)][:tiers]
    for bottom, top, rr in specs:
        b.cyl(h * rr, h * (top - bottom), (x, y, z + h * (bottom + top) / 2.0), segments=6, rot=(0, 0, rot), mat=leaf, r2=0.02)


def birch(b, x, y, h, bark="birch_pale", leaf="moss_mid", leaf2="moss_light", z=0.0, lean=0.0):
    top = (x + lean, y + lean * 0.3, z + h)
    b.limb((x, y, z), top, h * 0.035, h * 0.017, segments=5, mat=bark)
    tx, ty, tz = top
    b.ico(1, (h * 0.20, h * 0.17, h * 0.23), (tx - h * 0.06, ty, tz - h * 0.05), (rad(8), rad(-11), rad(20)), mat=leaf)
    b.ico(1, (h * 0.145, h * 0.14, h * 0.185), (tx + h * 0.13, ty + h * 0.015, tz - h * 0.15), (rad(-7), rad(15), rad(33)), mat=leaf2)
    b.ico(1, (h * 0.12, h * 0.115, h * 0.16), (tx - h * 0.125, ty - h * 0.03, tz + h * 0.02), (rad(6), rad(-18), rad(-22)), mat=leaf)


def broadleaf(b, x, y, h, leaf, leaf2, trunk="rootwood", z=0.0, r=1.0):
    b.cyl(h * 0.070 * r, h * 0.52, (x, y, z + h * 0.26), segments=6, mat=trunk, r2=h * 0.044 * r)
    b.ico(1, (h * 0.29 * r, h * 0.27 * r, h * 0.30 * r), (x, y, z + h * 0.69), (rad(3), rad(-5), rad(12)), mat=leaf)
    b.ico(1, (h * 0.20 * r, h * 0.19 * r, h * 0.23 * r), (x - h * 0.16 * r, y - h * 0.025, z + h * 0.61), (rad(-4), rad(11), rad(31)), mat=leaf2)
    b.ico(1, (h * 0.17 * r, h * 0.16 * r, h * 0.20 * r), (x + h * 0.17 * r, y + h * 0.02, z + h * 0.73), (rad(5), rad(-6), rad(-16)), mat=leaf)


def bush(b, x, y, rx, rz, mat, z=0.0, ry=None):
    b.ico(1, (rx, ry if ry else rx * 0.82, rz), (x, y, z + rz * 0.72), (rad(6), rad(-4), rad(18)), mat=mat)


def rock(b, x, y, rx, ry, rz, mat, z=0.0, rot=(8, -7, 20)):
    b.ico(1, (rx, ry, rz), (x, y, z + rz * 0.78), tuple(rad(v) for v in rot), mat=mat)


def stack(b, x, y, w, d, h, mat, topmat=None, z=0.0, rot=(4, -8, 22), lean=0.0):
    """Tall faceted sea stack / cliff pillar."""
    if topmat:
        # two merged lobes: massive lower body and a rising crown
        b.ico(1, (w * 0.56, d * 0.52, h * 0.37), (x, y, z + h * 0.35), (rad(4 + rot[0]), rad(rot[1]), rad(rot[2])), mat=mat)
        b.ico(1, (w * 0.33, d * 0.32, h * 0.35), (x + lean * h * 0.24, y + lean * h * 0.1, z + h * 0.665), (rad(-6), rad(rot[1] + 6), rad(rot[2] + 15)), mat=topmat)
    else:
        b.ico(1, (w * 0.52, d * 0.50, h * 0.50), (x, y, z + h * 0.48), (rad(4 + rot[0]), rad(rot[1]), rad(rot[2])), mat=mat)


def lighthouse(b, x, y, h, z=0.0, bands=("offwhite", "harbor_red"), lamp="emit_coast_lantern", dark="iron"):
    b.cyl(h * 0.115, h * 0.22, (x, y, z + h * 0.11), segments=8, mat="stone_cool", r2=h * 0.095)
    n = len(bands)
    base = 0.20
    body_top = 0.82
    seg = (body_top - base) / n
    for i, mat in enumerate(bands):
        z0 = h * (base + seg * i)
        r0 = h * (0.080 - 0.036 * (base + seg * i))
        r1 = h * (0.080 - 0.036 * (base + seg * (i + 1)))
        b.cyl(r0, h * seg, (x, y, z + z0 + h * seg / 2.0), segments=8, mat=mat, r1=None) if False else b.cyl(r0, h * seg, (x, y, z + z0 + h * seg / 2.0), segments=8, mat=mat, r2=r1)
    b.cyl(h * 0.065, h * 0.032, (x, y, z + h * 0.835), segments=8, mat=dark)
    b.cyl(h * 0.052, h * 0.085, (x, y, z + h * 0.892), segments=8, mat=lamp, r2=h * 0.045)
    b.cyl(h * 0.068, h * 0.060, (x, y, z + h * 0.963), segments=8, mat=bands[-1], r2=h * 0.012)
    b.limb((x, y, z + h * 0.985), (x, y, z + h * 1.055), h * 0.012, h * 0.006, segments=5, mat=dark)


def turbine(b, x, y, h, z, mat="offwhite", rotor_mat="steel_light", yaw=0.0, phase=0.0):
    b.cyl(h * 0.035, h, (x, y, z + h / 2.0), segments=6, mat=mat, r2=h * 0.016)
    hubz = z + h
    b.ico(1, (h * 0.028, h * 0.028, h * 0.028), (x, y - h * 0.015, hubz), mat=rotor_mat)
    for k in range(3):
        a = rad(yaw) + k * 2.0 * PI / 3.0 + phase
        tip = (x + math.sin(a) * h * 0.42, y - h * 0.035, hubz + math.cos(a) * h * 0.42)
        b.limb((x, y - h * 0.035, hubz), tip, h * 0.014, h * 0.005, segments=4, mat=rotor_mat)


def sailboat(b, x, y, z, length, mat_hull="marble_dark", mat_sail="offwhite", mat_mast="walnut_warm", yaw=0.0, heel=0.0):
    R = Matrix.Rotation(rad(yaw), 3, "Z")
    T = Vector((x, y, z))
    profile = [(-length * 0.5, 0.0, -length * 0.10), (length * 0.32, 0.0, -length * 0.12), (length * 0.5, 0.0, 0.0),
               (length * 0.32, 0.0, length * 0.07), (-length * 0.45, 0.0, length * 0.08)]
    top = [R @ Vector((p[0], p[2], p[1] + length * 0.085)) + T for p in profile]
    bot = [R @ Vector((p[0], p[2] * 0.60, p[1] - length * 0.035)) + T for p in profile]
    b.loft(top, bot, mat_hull, mat_hull, mat_hull)
    deck_z = z + length * 0.085
    mast = R @ Vector((length * 0.02, 0.0, 0.0)) + T
    h = length * 1.20
    b.limb((mast.x, mast.y, deck_z), (mast.x + heel * h, mast.y, deck_z + h), length * 0.022, length * 0.012, segments=5, mat=mat_mast)
    tx, ty = mast.x + heel * h, mast.y
    # main triangular sail and smaller jib, as two thin prisms
    for side, sm in ((-1.0, mat_sail), (1.0, "curtain_seafoam")):
        root = (mast.x, mast.y, deck_z + h * 0.15)
        sail = [(root[0] - length * 0.03, root[2]), (root[0] + side * length * 0.42, root[2] + h * 0.07), (tx, deck_z + h * 0.95)]
        b.prism(sail, length * 0.012, mat=sm, loc=(0, ty, 0), rot=(0, 0, rad(yaw)))


def crane(b, x, y, h, z, mat="gym_mustard", dark="iron", yaw=0.0):
    b.cube((h * 0.10, h * 0.10, h), (x, y, z + h / 2), (0, 0, rad(yaw)), mat=mat)
    dx, dy = math.cos(rad(yaw)), math.sin(rad(yaw))
    # lattice jib and counter-jib, cab and hanging hook
    b.bar((x, y, z + h), (x + dx * h * 0.95, y + dy * h * 0.95, z + h * 1.08), h * 0.06, h * 0.065, mat)
    b.bar((x, y, z + h), (x - dx * h * 0.32, y - dy * h * 0.32, z + h * 1.03), h * 0.085, h * 0.08, dark)
    b.bar((x, y, z + h * 0.74), (x + dx * h * 0.70, y + dy * h * 0.70, z + h * 1.05), h * 0.020, h * 0.022, dark)
    b.cube((h * 0.115, h * 0.115, h * 0.11), (x + dx * h * 0.07, y + dy * h * 0.07, z + h * 0.925), (0, 0, rad(yaw)), mat=dark)
    b.cube((h * 0.14, h * 0.14, h * 0.12), (x - dx * h * 0.25, y - dy * h * 0.25, z + h * 0.84), (0, 0, rad(yaw)), mat=dark)
    hx, hy = x + dx * h * 0.78, y + dy * h * 0.78
    b.limb((hx, hy, z + h * 1.06), (hx, hy, z + h * 0.64), h * 0.009, h * 0.009, segments=4, mat=dark)
    b.cube((h * 0.047, h * 0.047, h * 0.07), (hx, hy, z + h * 0.61), mat="rust")


def crystal(b, p, q, r1, mat, seg=5):
    b.limb(p, q, r1, r1 * 0.085, segments=seg, mat=mat)


def monolith(b, x, y, w, d, h, mat, topmat=None, z=0.0, yaw=0.0, lean=0.0):
    """Tall standing slab / datum pin at landscape scale."""
    if topmat:
        b.cube((w, d, h * 0.78), (x + lean * h * 0.1, y, z + h * 0.39), (rad(-3.0), rad(lean * 12.0), rad(yaw)), mat=mat)
        b.ico(1, (w * 0.56, d * 0.90, h * 0.15), (x + lean * h * 0.3, y, z + h * 0.842), (rad(4), rad(lean * 16.0), rad(22)), mat=topmat)
    else:
        b.cube((w, d, h), (x, y, z + h * 0.5), (rad(-2.0), rad(lean * 9.0), rad(yaw)), mat=mat)


def city(b, spec, base=0.3, win="amber_glass", strips=3, spire_k=0.0):
    """spec rows: (x, y, w, d, h, body_material, roof_material)."""
    for x, y, w, d, h, mat, top in spec:
        mid(b, x, y, w, d, h, mat, top, h * spire_k if h > 17 else 0.0, base=base)
        if win and h > 11:
            n = strips if h < 28 else strips + 1
            for k in range(n):
                b.cube((w * 0.075, 0.33, h * 0.55), (x - w * 0.31 + k * w * 0.62 / max(1, n - 1), y - d / 2 - 0.10, base + h * 0.49), mat=win)


def rocks(b, spec, mat):
    """spec rows: (x, y, rx, ry, rz)."""
    for x, y, rx, ry, rz in spec:
        rock(b, x, y, rx, ry, rz, mat)


def finish_horizon(b, item, col):
    compass = COMPASS[item["ldd_cardinal"]]
    # Local -Y is the viewing/front side. Turn it to face the parent stage.
    turn = -compass["bearing_deg"]
    rotation = Matrix.Rotation(rad(turn), 3, "Z")
    for v in b.bm.verts:
        v.co = rotation @ v.co
    meta = {
        "ldd_level": item["ldd_level"], "ldd_level_id": item["ldd_level_id"],
        "ldd_cardinal": compass["cardinal"], "ldd_anchor_id": item["ldd_anchor_id"],
        "ldd_motif": item["ldd_motif"], "ldd_kind": "midr_environment",
        "ldd_description": item["description"], "ldd_version": "v1",
    }
    return b.finish(item["asset"], col, meta, center_xy=True)


# ===========================================================================
# 01 LVL_ride - motorcycle highway. Pass, canyon services, sunrise lake city,
# dusk windfarm coast.
# ===========================================================================

@scene("ride_n_north_pass_marker")
def hz_ride_n(item, col):
    b = HB()
    ground(b, 300, 160, "stone_cool")
    ridge(b, 300, 160, [(-110, 30, 72, 48, 38), (-48, 42, 96, 36, 34), (20, 31, 56, 38, 30), (72, 39, 104, 37, 34), (126, 24, 68, 44, 32)], 20, "cold_slate", "ice_pale", 57, nx=16, ny=8, seed=1.3)
    ribbon(b, [(-150, -62), (-85, -48), (-20, -58), (48, -46), (150, -56)], [22, 17, 15, 18, 24], "sea_teal", z=1.3)
    # long alpine viaduct sweeping across the valley
    for i in range(11):
        px = -125 + i * 25
        pz = 21 + 2.4 * math.cos(i * 0.55)
        b.cube((3.8, 6.5, pz + 4), (px, -34, (pz + 4) / 2), mat="stone_cool")
    for i in range(8):
        x1, x2 = -137.5 + i * 35, -102.5 + i * 35
        z1, z2 = 23.3 + 1.8 * math.cos((i + 0.5) * 0.63), 23.3 + 1.8 * math.cos((i + 1.5) * 0.63)
        b.bar((x1, -34, z1), (x2, -34, z2), 6.4, 2.3, "concrete")
    for x in (-137, -65, -7, 58, 128):
        b.cube((0.7, 0.65, 4.3), (x, -36.6, 27.0), mat="steel_light")
        b.cube((0.85, 0.42, 0.42), (x, -36.8, 29.1), mat="emit_ride_cyanish")
    for x, y, h, leaf in [(-132, -54, 14, "needle_deep"), (-115, -46, 11, "needle_pine"), (-98, -52, 16, "needle_deep"), (-72, -55, 9, "needle_pine"), (62, -51, 12, "needle_deep"), (85, -48, 16, "needle_pine"), (107, -53, 12, "needle_deep"), (132, -46, 15, "needle_pine"), (142, -59, 10, "needle_deep")]:
        pine(b, x, y, h, leaf, z=0.0, rot=x * 0.17)
    # low stone waymarker gate at the foot of the pass
    for x in (-6, 6):
        b.cyl(0.85, 7.5, (x, -76, 3.75), segments=6, mat="concrete", r2=0.62)
    b.bar((-7.2, -76, 7.0), (7.2, -76, 7.0), 2.1, 1.25, "steel_light")
    b.ico(1, (0.75, 0.65, 1.15), (0, -76.5, 8.5), mat="emit_ride_cyanish")
    return finish_horizon(b, item, col)


@scene("ride_s_southern_exit_reflector")
def hz_ride_s(item, col):
    b = HB()
    ground(b, 300, 160, "stone_warm")
    ridge(b, 300, 160, [(-118, 25, 44, 44, 30), (-74, 38, 56, 28, 30), (-34, 18, 34, 23, 26), (46, 26, 62, 34, 28), (98, 34, 49, 26, 26), (134, 16, 37, 34, 25)], 13, "terracotta", "sunlit_rim", 44, nx=15, ny=7, rough=0.10, seed=2.7)
    # flat pink mesas at the left and right shoulders, built as stepped rock terraces
    for x, y, w, h in ((-116, 9, 46, 23), (112, 15, 52, 28)):
        b.ico(1, (w * 0.5, 14, h * 0.55), (x, y, h * 0.55), (0, 0, rad(12)), mat="dune_mauve")
        b.ico(1, (w * 0.38, 11, h * 0.26), (x + 4, y, h * 1.10), (0, rad(4), rad(-8)), mat="terracotta")
    # roadside ribbon and apron
    b.cube((300, 11, 0.85), (0, -55, 0.23), mat="asphalt")
    for x in range(-140, 141, 14):
        b.cube((5.4, 0.55, 0.90), (x, -55, 0.26), mat="sunlit_rim")
    ground(b, 150, 50, "asphalt", z=0.55, x=5, y=-33)
    # southern exit service stop: garage, motel row, diner, canopy, tall sign
    for i, (x, w, d, h, wall, roof) in enumerate([(-69, 24, 14, 6.0, "sunlit_rim", "enamel_teal"), (-42, 17, 13, 4.6, "terracotta", "dusk_plum"), (-22, 14, 12, 5.3, "offwhite", "rust")]):
        house(b, x, -30, w, d, h, wall, roof, yaw=0.0, base=0.3)
    # garage doors and window bands
    for dx in (-8, 1, 9):
        b.cube((5.6, 0.45, 3.8), (-69 + dx, -37.15, 2.3), mat="iron")
    for dx in (-5, 0, 5):
        b.cube((2.1, 0.35, 2.0), (-42 + dx, -36.6, 2.45), mat="amber_glass")
    for i in range(4):
        b.cube((2.4, 0.4, 2.3), (-27 + i * 3.4, -36.1, 2.6), mat="amber_glass")
    # forecourt canopy on four slim steel columns
    for sx in (-3.8, 3.8):
        for sy in (-3.0, 3.0):
            b.cyl(0.34, 6.2, (29 + sx, -28 + sy, 3.4), segments=6, mat="steel_light")
    b.cube((13.5, 10.5, 1.15), (29, -28, 6.95), mat="concrete")
    b.cube((13.9, 0.45, 1.22), (29, -33.35, 6.95), mat="rust")
    b.cube((7, 0.45, 0.5), (29, -28, 6.13), mat="amber_glass")
    # small exit sign totem with one amber reflector face
    b.cube((1.15, 1.25, 12.5), (4, -40, 6.55), mat="concrete")
    b.cube((6.0, 1.25, 4.7), (4, -40, 12.1), mat="rust")
    b.cube((4.6, 0.52, 0.85), (4, -40.78, 13.3), mat="emit_ride_amber")
    b.cube((3.6, 0.52, 0.55), (4, -40.78, 11.85), mat="offwhite")
    for x, h in [(78, 7.6), (86, 9.0), (95, 6.8)]:
        pine(b, x, -30, h, "moss_mid", trunk="sand_dark", rot=x, tiers=2)
    return finish_horizon(b, item, col)


@scene("ride_e_sunrise_shoulder_pylon")
def hz_ride_e(item, col):
    b = HB()
    ground(b, 310, 165, "moss_mid")
    ridge(b, 310, 165, [(-122, 24, 45, 48, 34), (-65, 34, 58, 41, 36), (16, 46, 64, 52, 34), (92, 35, 53, 43, 32), (138, 18, 39, 36, 28)], 13, "moss_dark" if False else "stone_cool", "sunlit_rim", 38, nx=16, ny=8, rough=0.055, seed=3.1)
    # sun rising behind the ridge, opaque warm disk with a thin halo
    b.cyl(11.5, 0.8, (18, 48, 46), segments=16, rot=(PI / 2, 0, 0), mat="sun_coral")
    b.torus(14.0, 0.55, (18, 47.4, 46), (PI / 2, 0, 0), major=16, minor=3, mat="sunrise_sand")
    # broad morning lake with causeway bridge
    water(b, 295, 115, "sea_teal", z=1.25, y=-23)
    water(b, 0, 0, "sea_mint", z=1.26, y=-23) if False else None
    arch_bridge(b, -6, -19, 5.8, 66, 6.0, 3.2, "sunrise_sand", "stone_cool")
    # lakeshore city district: podium blocks, stepped offices and three landmarks
    skyline = [(-130, -3, 16, 9, 13, "cold_slate", "dusk_plum", 0), (-110, -4, 14, 9, 20, "gym_slate", "sunrise_sand", 3), (-91, -6, 12, 8, 11, "offwhite", "dusk_plum", 0),
               (-74, -4, 17, 9, 26, "cold_slate", "sunrise_sand", 5), (-56, -7, 11, 8, 15, "court_stone", "enamel_teal", 0), (-40, -3, 13, 9, 33, "gym_slate", "amber_glass", 4),
               (38, -4, 16, 9, 28, "cold_slate", "enamel_teal", 4), (55, -7, 12, 8, 16, "offwhite", "dusk_plum", 0), (72, -4, 15, 9, 37, "gym_slate", "sunrise_sand", 5),
               (90, -6, 14, 8, 22, "court_stone", "dusk_plum", 3), (108, -4, 18, 9, 31, "cold_slate", "amber_glass", 4), (127, -6, 15, 8, 18, "gym_slate", "enamel_teal", 0)]
    for x, y, w, d, h, mat, top, count in skyline:
        mid(b, x, y, w, d, h + 3, mat, top, h * 0.09, base=0.3)
        if count:
            for k in range(count):
                b.cube((w * 0.07, 0.35, h * 0.61), (x - w * 0.32 + k * w * 0.64 / max(1, count - 1), y - d / 2 - 0.12, 0.3 + h * 0.53), mat="amber_glass")
    # tall sunrise spire at the foot of the shoulder, reads at long range
    tower(b, 3, -5, 10.5, 47, "gym_slate", "dusk_plum", spire=10.0, stripes=3, stripe_mat="amber_glass", base=0.3)
    # green foreshore trees, left and right of the district
    for x, y, h, leaf in [(-144, -37, 12, "needle_deep"), (-126, -36, 15, "needle_pine"), (136, -35, 13, "needle_pine"), (147, -40, 10, "needle_deep")]:
        pine(b, x, y, h, leaf, rot=x * 0.11)
    for x, y, h, m in [(-143, -45, 8, "moss_light"), (-135, -41, 7, "moss_mid"), (135, -46, 8, "moss_mid"), (124, -44, 7, "moss_light")]:
        broadleaf(b, x, y, h, "moss_mid", "moss_light", trunk="rootwood")
    return finish_horizon(b, item, col)


@scene("ride_w_dusk_crosswind_baffle")
def hz_ride_w(item, col):
    b = HB()
    ground(b, 300, 160, "dusk_plum")
    ridge(b, 300, 160, [(-126, 20, 36, 51, 30), (-65, 26, 46, 44, 32), (-8, 37, 61, 47, 34), (60, 24, 42, 45, 32), (120, 18, 48, 46, 30)], 12, "dusk_plum", "dusk_mauve", 29, nx=16, ny=7, rough=0.07, seed=4.2)
    # darkening sea in front of headland
    water(b, 298, 118, "wet_teal", z=1.35, y=-23)
    water(b, 0, 0, "sea_teal", z=1.34, y=-23) if False else None
    # slate sea stacks and a low islet on the horizon
    for x, y, w, d, h, top in [(-124, -18, 27, 19, 21, "dusk_mauve"), (-112, -10, 18, 15, 29, "dusk_heather"), (-93, -25, 15, 13, 12, None), (106, -17, 29, 21, 24, "dusk_mauve"), (127, -8, 20, 16, 31, "dusk_heather"), (86, -26, 17, 14, 11, None)]:
        stack(b, x, y, w, d, h, "stone_blue" if top is None else "basalt_wet", top, z=1.0, rot=(6, -9, 24))
    # headland ridge wind farm: four turbines, slightly varied heights and rotor phases
    for x, y, h, z, yy, ph in [(-100, -35, 36, 7.0, 4, 0.2), (-77, -42, 41, 8.0, -6, 1.2), (63, -40, 39, 7.0, -2, 2.1), (88, -35, 35, 6.0, 3, 0.7)]:
        b.ico(1, (15, 11, 6.5), (x, y, z), (0, rad(4), rad(10)), mat="dusk_plum")
        turbine(b, x, y, h, z + 4.5, "offwhite", "steel_light", yaw=ph * 25, phase=ph)
        b.ico(1, (0.55, 0.50, 0.55), (x, y - h * 0.035 - 0.45, z + 4.5 + h), mat="emit_ride_dusk")
    # long crosswind baffle wall along the near shore with dusk-lilac vanes
    for i in range(7):
        x = -24 + i * 11.4
        b.bar((x, -63, 0), (x - 1.2, -63, 10.5), 1.10, 2.1, "dusk_mauve" if i % 2 else "dusk_heather")
        b.cube((1.4, 2.6, 0.8), (x - 0.05, -63, 10.6), mat="dusk_lilac")
    # two weathered pylon reflectors at the leeward shoulder
    for x in (-8, 9):
        b.cyl(0.52, 12.0, (x, -76, 6.0), segments=6, mat="steel", r2=0.35)
        b.ico(1, (0.62, 0.58, 0.75), (x, -76, 12.2), mat="emit_ride_dusk")
    return finish_horizon(b, item, col)


# ===========================================================================
# 02 LVL_barNight - late-bar worlds become nightlife districts and riverside quarters.
# ===========================================================================

@scene("bar_n_backbar_neon_column")
def hz_bar_n(item, col):
    b = HB()
    ground(b, 300, 160, "dusk_plum")
    ridge(b, 300, 160, [(-112, 29, 34, 54, 30), (-38, 35, 43, 50, 34), (42, 27, 38, 46, 30), (108, 33, 46, 45, 32)], 10, "dusk_plum", "dusk_mauve", None, nx=14, ny=6, seed=5.1)
    water(b, 297, 112, "wet_teal", z=1.25, y=-22)
    arch_bridge(b, 0, -24, 4.2, 72, 6.3, 3.6, "steel", "stone_blue")
    spec = [(-128,-7,16,9,23,"iron_blue","dusk_plum"),(-108,-5,13,8,34,"gym_slate","dusk_mauve"),(-89,-8,12,9,18,"court_stone","dusk_plum"),(-68,-5,15,9,41,"iron_blue","dusk_heather"),(-49,-8,12,8,26,"espresso","dusk_plum"),(53,-7,16,9,31,"gym_slate","dusk_mauve"),(73,-6,12,8,44,"iron_blue","dusk_lilac"),(93,-8,15,9,27,"court_stone","dusk_plum"),(113,-5,14,8,36,"gym_slate","dusk_heather"),(133,-7,14,9,21,"espresso","dusk_mauve")]
    city(b, spec, win="emit_bar_amber", strips=3, spire_k=0.11)
    # colossal vertical neon column hotel on the waterfront
    tower(b, 7, -2, 15, 58, "espresso", "dusk_plum", spire=7.0, stripes=4, stripe_mat="emit_bar_neon", base=0.3)
    b.torus(17.5, 0.85, (7, -12.3, 29), (PI/2,0,0), major=16, minor=3, mat="emit_bar_neon")
    b.torus(12.0, 0.55, (7, -12.9, 29), (PI/2,0,0), major=12, minor=3, mat="amber_glass")
    b.cube((2.2, 1.2, 41), (7, -10.1, 29), mat="burgundy_dark")
    for x,y,h,leaf in [(-144,-37,11,"needle_deep"),(-136,-42,9,"needle_pine"),(140,-36,10,"needle_deep"),(148,-43,8,"needle_pine")]:
        pine(b, x, y, h, leaf, trunk="walnut_dark", rot=x)
    return finish_horizon(b, item, col)

@scene("bar_s_threshold_mat_step")
def hz_bar_s(item, col):
    b = HB()
    ground(b, 300, 160, "rootwood")
    ridge(b, 300, 160, [(-115,26,37,54,30),(-46,32,47,44,32),(28,24,33,44,28),(103,30,44,51,32)], 9, "marble_dark", "dusk_plum", None, nx=14, ny=6, seed=6.3)
    water(b, 294, 102, "sea_teal", z=1.30, y=-15)
    # brick warehouse district with saw-tooth roofs beside a canal
    for i, (x,w,d,h,wall,roof) in enumerate([(-119,25,13,9,"terracotta","rust"),(-88,20,13,8,"court_stone","dusk_plum"),(-59,24,13,10,"terracotta","dusk_mauve"),(58,22,13,9,"granite_warm","rust"),(88,20,13,10,"terracotta","dusk_plum"),(118,25,13,8,"court_stone","dusk_mauve")]):
        mid(b, x, -7, w, d, h, wall, roof, base=0.3)
        for k in range(3 if w>21 else 2):
            xx = x - w*0.29 + k*w*0.29
            house(b, xx, -7, w*0.26, d+0.5, h+0.5, wall, roof, roof_h=3.0, base=0.4)
        for k in range(3):
            b.cube((w*0.12,0.32,3.8),(x-w*0.26+k*w*0.26,-13.85,4.8),mat="amber_glass")
    # tall brewery chimneys and water tower anchors
    for x,h,mat in [(-100,39,"terracotta"),(-72,46,"court_stone"),(101,43,"terracotta")]:
        b.cyl(3.4,h,(x,5,h/2+0.3),segments=8,mat=mat,r2=2.1)
        b.cyl(3.8,1.4,(x,5,h+0.9),segments=8,mat="dusk_plum")
        b.cube((1.2,0.35,2.4),(x,-3.12,h-4),mat="amber_glass")
    b.cyl(4.2,6.2,(77,7,25),segments=8,mat="walnut_dark")
    b.cyl(9.0,2.8,(77,7,29.5),segments=10,mat="walnut_warm",r2=1.6)
    for dx,dy in [(-6,0),(6,0),(0,-6),(0,6)]:
        b.bar((77+dx,7+dy,0.3),(77+dx*0.55,7+dy*0.55,25),0.8,0.8,"iron")
    # warm threshold quay and a pub door lantern at the water
    b.cube((290,4.5,1.4),(0,-58,0.95),mat="walnut_dark")
    for x in (-74,-37,0,37,74):
        b.cyl(0.48,6.4,(x,-58,4.45),segments=6,mat="iron_blue")
        b.cyl(0.95,1.35,(x,-58,8.2),segments=8,mat="amber_glass",r2=0.68)
        b.cyl(0.54,0.5,(x,-58,9.08),segments=6,mat="brass")
    return finish_horizon(b, item, col)

@scene("bar_e_tap_rail_halo")
def hz_bar_e(item, col):
    b = HB()
    ground(b, 305, 164, "marble_dark")
    ridge(b, 305, 164, [(-126,25,37,51,31),(-60,35,48,48,34),(14,29,35,45,28),(80,38,53,46,34),(134,24,37,44,28)], 11, "iron_blue", "dusk_mauve", None, nx=15, ny=7, seed=7.1)
    water(b, 300, 128, "glass_deep", z=1.35, y=-24)
    # grand amphitheatre-cum-distillery of copper stills and a glowing halo gateway
    for x,w,d,h,wall,roof in [(-122,17,10,16,"court_stone","teal_roof" if False else "enamel_teal"),(-98,16,10,23,"granite_warm","dusk_plum"),(-76,14,9,15,"terracotta","dusk_mauve"),(63,15,10,22,"granite_warm","enamel_teal"),(86,16,10,18,"court_stone","dusk_plum"),(111,19,10,25,"terracotta","dusk_mauve")]:
        mid(b, x, -4, w, d, h, wall, roof, base=0.3)
        for k in range(3):
            b.cube((w*0.12,0.32,h*0.33),(x-w*0.27+k*w*0.27,-d/2-4.1,0.3+h*0.63),mat="amber_glass")
    tower(b, 0, 3, 10, 43, "marble_dark", "brass_aged", spire=6.5, stripes=3, stripe_mat="emit_bar_amber", base=0.3)
    b.torus(20.0, 1.15, (0, -8, 27), (PI/2,0,0), major=16, minor=4, mat="brass")
    b.torus(15.8, 0.42, (0, -8.6, 27), (PI/2,0,0), major=14, minor=3, mat="emit_bar_amber")
    # copper tap-rail aqueduct fed from hillside and a paddle steamer ferry at the quay
    for x in (-136,-95,-54,-13,28,69,110,136):
        b.bar((x,-36,12+2.5*math.cos(x*0.02)),(x+50,-36,12+2.5*math.cos((x+50)*0.02)),1.3,1.4,"copper")
    for x in (-130,-90,-50,-10,34,78,118):
        b.cyl(1.1,13.4,(x,-36,6.9),segments=6,mat="brass_aged",r2=0.8)
    sailboat(b, -46, -50, 1.3, 18.5, "walnut_dark", "parchment", "walnut_warm", yaw=-12, heel=0.0)
    sailboat(b, 50, -55, 1.3, 11.0, "burgundy", "ivory", "walnut_warm", yaw=17)
    return finish_horizon(b, item, col)

@scene("bar_w_booth_corner_sconce")
def hz_bar_w(item, col):
    b = HB()
    ground(b, 300, 160, "espresso")
    ridge(b, 300, 160, [(-126,29,40,53,32),(-61,36,52,46,34),(8,27,34,43,28),(77,35,48,49,34),(138,26,40,43,30)], 10, "walnut_dark", "dusk_plum", None, nx=15, ny=7, seed=8.4)
    water(b, 296, 86, "glass_deep", z=1.3, y=-35)
    # old quarter row houses leaning around a canal, amber sconces on the quay
    for side,x0,step,cols in [(-1,-123,13.6,["burgundy","walnut_warm","court_stone","terracotta","burgundy_dark","granite_warm","burgundy","court_stone"]),(1,40,14.2,["court_stone","burgundy","walnut_warm","terracotta","burgundy_dark","granite_warm","burgundy","walnut_warm"])]:
        for i in range(8):
            x=x0+i*step; h=7.5+2.4*math.sin(i*1.7+side)+ (2.2 if i%3==0 else 0); wall=cols[i]
            house(b,x,-25+(i%3)*1.5,9.4,8.0,h,wall,"dusk_plum" if i%2 else "burgundy_dark",roof_h=3.3,base=0.3)
            # stepped gable shoulders and lit sconce by each door
            b.cube((2.0,0.7,2.3),(x,-30.5+(i%3)*1.5,2.2),mat="walnut_dark")
            b.cyl(0.33,2.7,(x+3.4,-30.2+(i%3)*1.5,3.0),segments=6,mat="brass_aged")
            b.ico(1,(0.62,0.55,0.82),(x+3.4,-30.2+(i%3)*1.5,4.6),mat="emit_bar_amber")
            for dx in (-2.8,0.0,2.8):
                b.cube((1.3,0.3,1.8),(x+dx,-29.05+(i%3)*1.5,3.9),mat="amber_glass")
    # monumental copper sconce lantern suspended over the quarter on a stone column
    tower(b, -5, -10, 7.5, 45, "granite_warm", "court_bronze", spire=0.0, base=0.3)
    b.bar((-5,-10,39),(-5,-20,47),2.2,2.0,"court_bronze")
    b.ico(1,(4.8,4.2,7.5),(-5,-21,48),mat="emit_bar_amber")
    b.cyl(5.2,1.1,(-5,-21,55.6),segments=8,mat="brass")
    # arched footbridge across the canal
    arch_bridge(b, 0, -35, 5.0, 68, 5.4, 3.8, "walnut_warm", "espresso")
    for x in (-28,-14,0,14,28):
        b.cyl(0.36,2.0,(x,-37.8,9.0+3.8*(1-(x/34)**2)-1.3),segments=6,mat="brass_aged")
        b.ico(1,(0.42,0.42,0.58),(x,-37.8,9.0+3.8*(1-(x/34)**2)-0.05),mat="emit_bar_amber")
    return finish_horizon(b, item, col)


# ===========================================================================
# 03 LVL_coastSun - coast/recovery. Harbours, dunes, marinas, sea stacks.
# ===========================================================================

@scene("coast_n_outer_skerry_beacon")
def hz_coast_n(item, col):
    b = HB()
    ground(b, 305, 164, "bleached_granite")
    ridge(b, 305, 164, [(-123,28,37,54,31),(-63,36,44,46,34),(17,29,33,39,28),(83,35,48,51,34),(138,22,35,43,30)], 11, "bleached_granite", "stone_warm", None, nx=15, ny=7, seed=9.1)
    water(b, 303, 135, "sea_teal", z=1.55, y=-24)
    # outer skerries forming a rugged breakwater chain
    for x,y,w,d,h,top in [(-132,-14,35,25,27,"bleached_granite"),(-112,-6,27,22,36,"granite_warm"),(-88,-25,28,21,19,None),(-71,-16,22,18,24,"bleached_granite"),(74,-20,34,25,24,"bleached_granite"),(97,-12,29,22,33,"granite_warm"),(122,-24,33,23,18,None),(140,-8,25,21,29,"bleached_granite")]:
        stack(b,x,y,w,d,h,"stone_cool" if top is None else "stone_warm",top,z=0.8,rot=(4,-8,22))
    # main lighthouse on a stout rock promontory with keeper's cottages
    rock(b,-17,-4,25,19,9,"granite_warm")
    rock(b,-24,-10,15,12,6,"stone_warm")
    lighthouse(b,-18,-4,45,z=6.5,bands=("offwhite","harbor_red","offwhite"),lamp="emit_coast_lantern")
    for x,y,w,d,h,wall,roof in [(-41,-19,9,7,5.4,"offwhite","harbor_red"),(-29,-23,8,6.5,4.8,"snow_white" if False else "offwhite","harbor_red"),(-5,-21,10,7,6.0,"offwhite","harbor_red"),(9,-16,7.5,6,4.5,"bleached_granite","stone_warm")]:
        house(b,x,y,w,d,h,wall,roof,base=2.4)
        b.cube((1.3,0.3,1.5),(x,y-d/2-0.06,2.4+h*0.55),mat="amber_glass")
    # tiny harbour village along right-hand cove: jetty, boats, net sheds
    for x in range(63,142,11):
        b.cyl(0.48,8.5,(x,-54,2.3),segments=6,mat="teak_dark",r2=0.4)
    b.bar((57,-53,4.4),(144,-53,4.4),2.5,1.3,"teak_warm")
    for x,h,wall,roof in [(60,5.2,"offwhite","harbor_red"),(72,4.6,"seafoam","enamel_teal"),(88,6.3,"bleached_granite","terracotta"),(105,4.9,"offwhite","harbor_red"),(125,5.8,"seafoam","enamel_teal")]:
        house(b,x,-43,h,h*0.42,3.4+ h*0.17,wall,roof,base=0.3)
        b.cube((1.1,0.3,1.2),(x,-43-h*0.21-0.06,2.45),mat="amber_glass")
    sailboat(b,38,-52,1.5,13,"offwhite","harbor_red","teak_dark",yaw=-15,heel=-0.05)
    sailboat(b,132,-61,1.5,10,"harbor_green","ivory","teak_dark",yaw=25,heel=0.05)
    for x in (-147,-64,52,146):
        pine(b,x,-52,8+abs(x)%3,"moss_mid",trunk="teak_dark",rot=x,tiers=2)
    return finish_horizon(b, item, col)

@scene("coast_s_beach_path_cairn")
def hz_coast_s(item, col):
    b = HB()
    ground(b, 305, 164, "stone_warm")
    ridge(b, 305, 164, [(-127,26,43,55,33),(-62,35,55,48,35),(10,30,38,47,30),(82,38,59,53,35),(139,24,39,43,29)], 13, "granite_warm", "sunlit_rim", None, nx=15, ny=7, seed=10.2)
    water(b, 304, 128, "sea_mint", z=1.35, y=-24)
    water(b, 263, 100, "sea_teal", z=1.33, y=-20)
    # sweeping golden dunes with marram mounds and pale sandbars
    for x,y,rx,ry,rz,mat in [(-118,-41,42,20,8,"sunlit_rim"),(-62,-49,35,15,6.4,"sand_dark"),(21,-45,43,19,7.8,"sunrise_sand"),(86,-44,38,18,7.1,"sunlit_rim"),(134,-39,33,18,6.5,"sand_dark")]:
        rock(b,x,y,rx,ry,rz,mat,z=0.4,rot=(2,3,16))
    # beach hamlet: surf shack, lifeguard tower, canvas-roofed cabanas along the boardwalk
    for i,(x,wall,roof) in enumerate([(-91,"seafoam","terracotta"),(-73,"offwhite","sun_coral"),(-55,"sunrise_sand","enamel_teal"),(48,"offwhite","sun_coral"),(67,"seafoam","fabric_coral" if False else "fab_coral"),(86,"sunrise_sand","terracotta"),(106,"offwhite","enamel_teal")]):
        y=-26-(i%2)*2.5
        house(b,x,y,11.5,7.2,4.3+ (i%3)*0.6,wall,roof,base=1.0)
        b.cube((2.0,0.35,1.4),(x,y-3.65,3.8),mat="amber_glass")
        b.cube((0.36,0.36,5.2),(x,y-5.6,3.0),mat="teak_warm")
    # lifeguard lookout tower on stilts, coral shutters
    for dx,dy in [(-3.4,-2.6),(3.4,-2.6),(-3.4,2.6),(3.4,2.6)]:
        b.cyl(0.5,7.4,(-24+dx,-36+dy,3.7),segments=6,mat="teak_dark")
    b.cube((9.5,7.4,4.0),(-24,-36,9.8),mat="offwhite")
    hip(b,-24,-36,11.4,9.2,3.4,"sun_coral",rotz=0)
    gable(b,-24,-36,11.8,11.4,0,0,"sun_coral","sun_coral") if False else None
    b.cube((4.6,0.45,1.7),(-24,-40.05,10.4),mat="monitor_glass")
    b.bar((-31,-33,8.0),(-17,-44,3.0),1.2,2.0,"teak_warm")
    # trailhead cairn rocks at the near dune pass and beach grass tufts
    for x,y,rx,ry,rz,mat in [(-44,-53,3.6,3.0,3.2,"granite_warm"),(-42,-55,2.6,2.2,2.2,"bleached_granite"),(-46,-55,2.2,2.0,1.8,"stone_warm"),(17,-51,2.8,2.3,2.0,"granite_warm")]:
        rock(b,x,y,rx,ry,rz,mat,z=0.55,rot=(6,10,22))
    for x in (-132,-112,-101,-82,8,36,122,141):
        for dx in (-1.4,0,1.6):
            b.limb((x+dx,-48+(x%4),0.8),(x+dx*1.7,-48+(x%4),4.4+abs(dx)*1.2),0.22,0.04,segments=4,mat="moss_light")
    for x,y,h,m in [(-142,-32,8,"moss_mid"),(-132,-36,6.5,"moss_light"),(145,-31,7.5,"moss_mid")]:
        broadleaf(b,x,y,h,"moss_mid","sunlit_rim","teak_warm",z=1.0,r=.8)
    return finish_horizon(b, item, col)

@scene("coast_e_morning_tide_buoy")
def hz_coast_e(item, col):
    b = HB()
    ground(b, 305, 164, "moss_mid")
    ridge(b, 305, 164, [(-124,27,43,55,33),(-56,34,54,48,36),(18,30,41,49,30),(85,36,58,50,35),(139,24,41,44,30)], 12, "moss_dark", "moss_light", None, nx=15, ny=7, seed=11.4)
    water(b, 304, 139, "sea_teal", z=1.35, y=-23)
    # sunrise glint behind hills as an opaque low disk
    b.cyl(9.0,0.7,(-9,45,43),segments=16,rot=(PI/2,0,0),mat="sun_coral")
    b.torus(11.3,0.5,(-9,44.4,43),(PI/2,0,0),major=16,minor=3,mat="sunrise_sand")
    # bright corniche town on the bay: pastel hotels, clock kiosk, palms and marina
    spec=[(-131,-7,15,9,15,"offwhite","sun_coral"),(-113,-5,13,9,23,"seafoam","terracotta"),(-94,-8,15,9,19,"sunrise_sand","enamel_teal"),(-73,-5,13,9,29,"offwhite","terracotta"),(-53,-8,16,9,16,"seafoam","sun_coral"),(48,-6,15,9,24,"offwhite","terracotta"),(68,-8,15,9,18,"sunrise_sand","enamel_teal"),(89,-5,13,9,32,"seafoam","sun_coral"),(110,-7,16,9,21,"offwhite","terracotta"),(132,-6,14,9,17,"sunrise_sand","enamel_teal")]
    city(b,spec,win="emit_court_lamp",strips=2,spire_k=0.0)
    tower(b,-9,-5,9,33,"offwhite","sun_coral",spire=0.0,stripes=3,stripe_mat="seafoam",base=0.3)
    b.cyl(4.4,8.5,(-9,-7,37.5),segments=8,mat="offwhite",r2=3.2)
    b.cyl(4.4,0.45,(-9,-11.25,38.0),segments=12,rot=(PI/2,0,0),mat="ivory")
    b.cube((0.35,0.25,2.4),(-9,-11.5,38.3),mat="dusk_plum")
    b.cyl(4.8,2.1,(-9,-7,42.7),segments=8,mat="terracotta",r2=0.5)
    # marina pontoons, sailboats and a coral-hulled buoy tender
    for x in range(27,43,5):
        pass
    b.bar((-5,-52,3.2),(48,-49,3.2),3.0,1.1,"teak_warm")
    for x in range(-2,49,7):
        b.cyl(0.55,7.3,(x,-51+(x%3),2.1),segments=6,mat="teak_dark")
    sailboat(b,14,-55,1.4,18,"offwhite","sun_coral","teak_dark",yaw=-18)
    sailboat(b,30,-59,1.4,12,"seafoam","ivory","teak_dark",yaw=12,heel=0.04)
    sailboat(b,43,-54,1.4,15,"sunrise_sand","terracotta","teak_dark",yaw=-4)
    # buoy anchored mid-bay with coral body and mint lantern
    b.cyl(3.0,1.6,(61,-57,1.16),segments=8,mat="sea_teal",r2=3.6)
    b.cyl(2.8,3.0,(61,-57,4.2),segments=8,mat="sun_coral",r2=1.9)
    b.cyl(1.8,1.5,(61,-57,6.35),segments=8,mat="offwhite",r2=0.8)
    b.ico(1,(0.9,0.9,1.3),(61,-57,7.7),mat="emit_coast_lantern")
    # palms / broadleaf groves on the flanking promenades
    for x,y,h,m,m2 in [(-145,-31,10,"moss_mid","sunlit_rim"),(-137,-37,8,"moss_light","sunrise_sand"),(144,-31,11,"moss_mid","sunlit_rim"),(136,-39,8,"moss_light","sunrise_sand"),(149,-40,7,"moss_mid","sunlit_rim")]:
        broadleaf(b,x,y,h,m,m2,trunk="teak_warm",z=0.4,r=.86)
    return finish_horizon(b, item, col)

@scene("coast_w_sunset_horizon_rock_fin")
def hz_coast_w(item, col):
    b = HB()
    ground(b, 310, 168, "stone_warm")
    ridge(b, 310, 168, [(-128,25,34,53,30),(-62,29,43,46,33),(15,35,49,47,33),(89,28,37,49,31),(140,21,32,43,29)], 9, "terracotta", "sunlit_rim", None, nx=15, ny=7, seed=12.6)
    water(b, 308, 140, "sea_teal", z=1.35, y=-24)
    water(b, 275, 118, "wet_teal", z=1.32, y=-21)
    # sunset disk and its long reflection on the water
    b.cyl(12.5,0.8,(-5,44,33),segments=18,rot=(PI/2,0,0),mat="sun_coral")
    b.cyl(3.0,0.35,(-5,-20,1.48),segments=10,rot=(PI/2,0,0) if False else (0,0,0),mat="sunlit_rim") if False else None
    for i,(yy,ww) in enumerate([(-14,47),(-22,39),(-31,31),(-40,23),(-49,17)]):
        b.cube((ww,2.6,0.18),(-5,yy,1.72),mat="sunlit_rim" if i%2==0 else "terracotta")
    # giant terracotta sea-stack fins, the setting sun silhouetting their ribs
    for x,y,w,d,h,mat,top,lean in [(-125,-15,47,28,67,"dune_mauve","sunlit_rim",-0.08),(-95,-9,33,24,45,"terracotta","sun_coral",0.10),(-72,-22,28,20,26,"basalt_wet",None,0.0),(66,-18,34,24,35,"terracotta","dune_mauve",-0.06),(88,-8,50,29,76,"dune_mauve","sunlit_rim",0.06),(118,-17,34,25,48,"terracotta","sunset_rim" if False else "sun_coral",-0.07),(139,-24,27,20,24,"basalt_wet",None,0.0)]:
        stack(b,x,y,w,d,h,"stone_warm" if mat=="terracotta" else mat,top,z=0.9,rot=(4,-9,20),lean=lean)
    # weathered teak stilt village at the edge of the tidal flats
    for i,(x,wall,roof) in enumerate([(-59,"teak_warm","dune_mauve"),(-43,"teak_dark","terracotta"),(-28,"teak_warm","rust"),(-12,"teak_dark","terracotta"),(22,"teak_warm","rust"),(38,"teak_dark","dune_mauve"),(55,"teak_warm","terracotta")]):
        y=-36-(i%3)*1.4
        b.cube((8.6,6.4,3.6),(x,y,6.1+(i%2)*0.5),mat=wall)
        gable(b,x,y,7.9+(i%2)*0.5,8.6,6.4,2.8,roof,wall)
        for dx in (-3.2,3.2):
            b.cyl(0.43,4.8,(x+dx,y,2.5),segments=6,mat="teak_dark")
        b.cube((1.6,0.32,1.35),(x,y-3.25,6.6),mat="amber_glass")
    b.bar((-66,-47,4.8),(61,-46,4.8),2.3,1.0,"teak_warm")
    for x in range(-63,63,13):
        b.cyl(0.5,5.2,(x,-46.5,2.6),segments=6,mat="teak_dark")
    sailboat(b,-90,-51,1.4,15,"teak_dark","sun_coral","teak_warm",yaw=-22,heel=0.06)
    sailboat(b,96,-55,1.4,11,"terracotta","sunrise_sand","teak_warm",yaw=18,heel=-0.05)
    for x in (-143,-108,-78,-64,61,78,127,144):
        pine(b,x,-44,8+abs(x)%4,"moss_mid",trunk="teak_dark",rot=x,tiers=2)
    return finish_horizon(b, item, col)


def civic(b, x, y, w, d, h, stone="court_stone", roof="verdigris", base=0.3, cols=8, win="emit_court_lamp"):
    """Columned civic hall with a broad pediment, steps and lit clerestory."""
    b.cube((w*1.30,d*1.35,1.3),(x,y,base+0.65),mat="stone_cool")
    b.cube((w*1.14,d*1.16,0.9),(x,y,base+1.6),mat=stone)
    b.cube((w,d,h),(x,y,base+2.2+h/2),mat=stone)
    for i in range(cols):
        cx=x-w*0.44+i*w*0.88/max(1,cols-1)
        b.cyl(w*0.032,h*1.02,(cx,y-d/2-1.4,base+2.2+h/2),segments=6,mat=stone if i%2 else "ivory",r2=w*0.028)
        b.cube((w*0.085,w*0.085,h*0.05),(cx,y-d/2-1.4,base+2.2+h*1.015),mat=stone)
    b.cube((w*1.06,3.2,h*0.10),(x,y-d/2-1.4,base+2.2+h*1.055),mat=stone)
    # low triangular pediment across the portico
    b.prism([(-w*0.55,0),(w*0.55,0),(0,h*0.18)],d*0.82,mat=roof,loc=(x,y,base+2.2+h*1.10))
    b.cube((w*0.58,0.22,h*0.06),(x,y-d/2-3.02,base+2.2+h*1.10+h*0.045),mat="ivory")
    for i in range(cols):
        cx=x-w*0.39+i*w*0.78/max(1,cols-1)
        b.cube((w*0.028,0.3,h*0.27),(cx,y-d/2-0.1,base+2.2+h*0.62),mat=win)
    hip(b,x+w*0.20,y+h*0.0-d*0.27,w*0.19,d*0.40,h*0.15,roof)


def stadium(b, x, y, r, h, wall="cold_slate", band="gym_teal", rim="steel_light", base=0.3):
    # tiered oval arena: stacked elliptical drums, ribbed buttress fins and floodlight masts
    for k,(rr,hh,mat) in enumerate([(r,h*0.38,wall),(r*0.93,h*0.30,band),(r*0.86,h*0.24,wall),(r*0.78,h*0.16,rim)]):
        b.cyl(rr*(k+1) if False else rr,hh,(x,y,base+hh/2+sum([h*0.38,h*0.30,h*0.24][:k] if k<3 else [h*0.38,h*0.30,h*0.24,h*0.16][:k])),segments=14,mat=mat)
    for i in range(11):
        a=rad(i*32.7)
        px=x+r*1.012*math.cos(a); py=y+r*0.965*math.sin(a)
        b.cube((1.5,1.4,h*0.86),(px,py,base+h*0.43),(0,0,a),mat=wall)
    for i in range(6):
        a=rad(18+i*58.0); px=x+r*0.84*math.cos(a); py=y+r*0.84*math.sin(a)
        b.cyl(0.55,h*2.0,(px,py,base+h*0.85),segments=6,mat=steel_light if False else rim,r2=0.35)
        b.cube((3.8,1.3,1.8),(px,py,base+h*1.85),(0,0,a),mat=rim)


# ===========================================================================
# 04 LVL_court - civic institutions, formal galleries, law quarter and carved valley courts.
# ===========================================================================

@scene("court_n_bench_crest_pillar")
def hz_court_n(item, col):
    b=HB()
    ground(b,320,174,"court_green")
    ridge(b,320,174,[(-131,28,49,55,34),(-62,38,62,48,36),(13,30,43,48,31),(87,39,65,53,36),(143,24,43,45,29)],16,"walnut_dark" if False else "court_green","stone_cool",None,nx=15,ny=7,seed=13.2)
    # mountainous benches behind a terraced civic acropolis and a dense hill town
    for step,(w,d,z) in enumerate([(240,76,0),(205,58,4.5),(172,44,8.6)]):
        b.cube((w,d,4.6),(0,-8+(2-step)*8,z+2.5),mat="court_stone" if step!=1 else "stone_cool")
    civic(b,0,5,84,27,22,"court_stone","verdigris",base=10.2,cols=12)
    tower(b,0,9,17,35,"court_stone","verdigris",spire=6.5,stripes=2,stripe_mat="ivory",base=32.0)
    # lower town: stone and walnut houses with teal copper roofs
    spec=[(-141,-30,15,9,14,"court_stone","verdigris"),(-122,-27,13,8,20,"granite_warm","court_bronze"),(-103,-30,15,9,16,"court_stone","verdigris"),(-84,-27,12,9,24,"granite_warm","court_bronze"),(84,-27,12,9,23,"granite_warm","court_bronze"),(103,-30,15,9,17,"court_stone","verdigris"),(122,-27,13,8,21,"granite_warm","court_bronze"),(141,-30,15,9,15,"court_stone","verdigris")]
    city(b,spec,base=2 if False else 0.3,win="emit_court_lamp",strips=2)
    # broad processional stair and flanking obelisk lamps
    for i in range(12):
        b.cube((34-i*0.7,3.4,1.6),(0,-52+i*3.1,0.8+i*0.82),mat="court_stone" if i%2 else "stone_cool")
    for side in (-1,1):
        for k in range(6):
            yy=-47+k*5.3
            b.cyl(0.42,6.4,(side*(24+k*0.4),yy,4.2+k*0.62),segments=6,mat="court_bronze")
            b.ico(1,(0.68,0.68,0.95),(side*(24+k*0.4),yy,7.8+k*0.62),mat="emit_court_lamp")
    for side in (-1,1):
        b.cyl(2.7,27,(side*58,-42,13.7),segments=6,mat="court_stone",r2=1.2)
        b.ico(1,(1.9,1.9,2.5),(side*58,-42,29.2),mat="verdigris")
    for x,y,h,leaf in [(-149,-39,13,"needle_deep"),(-110,-41,11,"walnut_dark"),(110,-41,11,"walnut_dark"),(149,-39,13,"needle_deep"),(-134,-46,9,"verdigris"),(132,-45,10,"verdigris")]:
        pine(b,x,y,h,leaf,trunk="walnut_dark",rot=x)
    return finish_horizon(b,item,col)

@scene("court_s_gallery_door_rail")
def hz_court_s(item, col):
    b=HB()
    ground(b,320,174,"court_green")
    ridge(b,320,174,[(-130,29,43,56,34),(-65,34,52,46,35),(12,27,36,43,29),(82,35,55,49,34),(141,25,41,43,29)],13,"stone_cool","verdigris",None,nx=15,ny=7,seed=14.6)
    water(b,301,100,"sea_teal",z=1.25,y=-15)
    # mirrored gallery palace: long colonnaded wings around a formal garden
    for side in (-1,1):
        x=side*57
        b.cube((92,16,17),(x,-11,8.8),mat="court_stone")
        b.cube((96,20,1.3),(x,-11,17.8),mat="stone_cool")
        b.cube((94,17,4.0),(x,-11,20.4),mat="verdigris")
        for k in range(9):
            cx=x-40+k*10
            b.cyl(1.0,15.6,(cx,-20.4,8.8),segments=6,mat="ivory",r2=0.86)
            b.cube((2.5,0.3,5.8),(cx+5,-19.08,11.4),mat="emit_court_lamp" if k%2 else "marble_dark")
        # rounded gallery pavilion at each outer end
        b.cyl(13,22,(x+side*46,-11,11.3),segments=10,mat="court_stone",r2=11.4)
        hip(b,x+side*46,-11,26.5,26.5,8.5,"verdigris")
    # central arched doorway / gatehouse at the garden axis
    civic(b,0,-8,28,17,16,"court_stone","verdigris",base=0.3,cols=6)
    tower(b,0,-8,9.5,27,"court_stone","verdigris",spire=6.0,stripes=1,stripe_mat="ivory",base=17.5)
    # formal hedges, clipped trees, reflecting basin and fountain sprays
    for side in (-1,1):
        for k in range(8):
            x=side*(17+k*6.2)
            yy=-30-(k%2)*1.6
            b.cube((4.4,3.6,2.7),(x,yy,1.65),mat="court_green")
        for k in range(4):
            x=side*(22+k*13.2)
            b.cyl(0.65,5.0,(x,-43,2.8),segments=6,mat="walnut_dark",r2=0.46)
            hip(b,x,-43,7.3,6.5,2.6,"verdigris") if False else b.ico(1,(3.8,3.4,3.1),(x,-43,6.2),mat="verdigris")
    b.slab([(-10,0),(10,0),(12,-5),(11,-27),(-11,-27),(-12,-5)],0.55,mat="sea_mint",loc=(0,-31,1.4))
    b.cyl(4.2,0.9,(0,-34,1.9),segments=10,mat="court_stone")
    for dx,dz in [(-4.5,6.0),(4.5,6.0),(0,8.4),(-2.0,7.0),(2.0,7.0)]:
        b.limb((dx*0.24,-34,2.6),(dx,-34,dz),0.22,0.08,segments=5,mat="seafoam")
    for side in (-1,1):
        for k in range(6):
            xx=side*(13.2+k*3.1)
            b.bar((xx,-50,4.0),(xx+side*2.0,-50,6.6),0.55,0.65,"court_green")
    return finish_horizon(b,item,col)

@scene("court_e_docket_lamp_ring")
def hz_court_e(item, col):
    b=HB()
    ground(b,320,174,"court_stone")
    ridge(b,320,174,[(-132,29,47,57,34),(-66,35,58,48,36),(12,29,39,44,30),(86,37,60,51,35),(143,24,43,43,29)],14,"stone_cool","verdigris",None,nx=15,ny=7,seed=15.5)
    water(b,307,130,"wet_teal",z=1.3,y=-24)
    # grand circular law library rotunda with verdigris dome and a huge warm lamp ring
    b.cyl(22,4.0,(0,-5,2.3),segments=16,mat="stone_cool")
    b.cyl(18.5,19,(0,-5,13.8),segments=16,mat="court_stone")
    for i in range(16):
        a=i*2*PI/16
        b.cyl(1.05,18.5,(18.9*math.cos(a),-5+18.9*math.sin(a),14.0),segments=6,mat="ivory",r2=0.92)
        b.cube((1.2,0.34,6.0),(17.5*math.cos(a+0.196),-5+17.5*math.sin(a+0.196),14.0),(0,0,a),mat="emit_court_lamp" if i%2==0 else "amber_glass")
    b.cyl(19.7,2.1,(0,-5,23.9),segments=16,mat="stone_cool")
    b.ico(1,(17.0,17.0,11.5),(0,-5,32.8),(0,0,rad(11)),mat="verdigris")
    b.cyl(3.0,11,(0,-5,46),segments=8,mat="court_bronze",r2=1.3)
    b.ico(1,(2.0,2.0,2.3),(0,-5,52.2),mat="emit_court_lamp")
    b.torus(30.5,1.15,(0,-10,44),(PI/2,0,0),major=18,minor=4,mat="court_bronze")
    b.torus(28.9,0.42,(0,-10.6,44),(PI/2,0,0),major=18,minor=3,mat="emit_court_lamp")
    # lateral wings and law-quarter blocks mirrored along the canal
    spec=[(-142,-7,17,10,15,"granite_warm","verdigris"),(-121,-5,13,9,22,"court_stone","court_bronze"),(-101,-8,16,9,18,"granite_warm","verdigris"),(-82,-6,13,8,25,"court_stone","verdigris"),(82,-6,13,8,25,"court_stone","verdigris"),(101,-8,16,9,18,"granite_warm","verdigris"),(121,-5,13,9,22,"court_stone","court_bronze"),(142,-7,17,10,15,"granite_warm","verdigris")]
    city(b,spec,win="amber_glass",strips=3)
    for side in (-1,1):
        house(b,side*48,-6,26,14,10,"court_stone","verdigris",roof_h=4.4,base=0.3)
        for k in range(5):
            b.cube((2.4,0.32,6.0),(side*48-10+k*5,-13.3,6.0),mat="amber_glass")
    arch_bridge(b,0,-25,3.8,54,7.0,4.2,"court_stone","walnut_dark")
    for x in (-25,-15,-5,5,15,25):
        b.cyl(0.42,5.3,(x,-27.3,7.6+4.2*(1-(x/27)**2)),segments=6,mat="court_bronze")
        b.ico(1,(0.67,0.62,0.82),(x,-27.3,10.9+4.2*(1-(x/27)**2)),mat="emit_court_lamp")
    for x in (-73,73,-40,40):
        b.cyl(0.5,7.8,(x,-46,4.2),segments=6,mat="walnut_dark",r2=0.35)
        b.ico(1,(1.72,1.58,1.9),(x,-46,8.85),mat="walnut_dark")
    return finish_horizon(b,item,col)

@scene("court_w_recess_wall_fins")
def hz_court_w(item, col):
    b=HB()
    ground(b,316,172,"court_green")
    ridge(b,316,172,[(-133,26,57,55,35),(-75,31,72,43,34),(-19,16,38,35,28),(42,32,78,43,34),(95,34,61,42,33),(144,24,51,45,31)],14,"stone_cool","granite_warm",None,nx=15,ny=7,rough=0.09,seed=16.7)
    water(b,263,100,"sea_teal",z=1.28,y=-24)
    # verdant mountain valley with a memorial colonnade carved into the cliff wall
    for k in range(9):
        x=-70+k*17.5; hh=24+7*math.sin(k*0.8)
        b.cube((3.7,8.0,hh),(x,7,hh/2),mat="verdigris" if k%2 else "court_bronze")
        b.cube((4.6,9.0,1.1),(x,6.2,hh+0.5),mat="court_stone")
    b.cube((164,11,3.8),(-1,2,31.5),mat="court_stone")
    for side in (-1,1):
        for k in range(5):
            x=side*(18+k*8.5)
            b.cyl(0.95,15,(x,-15,8.0),segments=6,mat="ivory",r2=0.83)
            b.cube((2.4,0.3,4.8),(x+side*4,-14.1,10.1),mat="amber_glass")
    # reflecting basin ran the length of the court, with stepping stones and lanterns
    b.slab([(-91,-20),(91,-20),(96,-27),(79,-42),(-82,-42),(-96,-27)],0.55,mat="sea_mint",loc=(0,0,1.4))
    for i,x in enumerate(range(-78,79,13)):
        b.cyl(4.1,0.8,(x,-31+(i%2)*4,1.25),segments=8,mat="court_stone")
        b.ico(1,(1.05,0.95,1.1),(x+2.4,-31+(i%2)*4,2.6),mat="emit_court_lamp")
    # groves of broadleaf and soft conifers on both flanks
    for x,y,h,m,m2 in [(-143,-37,17,"moss_mid","moss_light"),(-129,-42,14,"moss_dark","moss_mid"),(-116,-36,19,"moss_mid","verdigris"),(-102,-46,12,"moss_light","moss_mid"),(102,-45,13,"moss_mid","moss_light"),(118,-38,18,"moss_dark","moss_mid"),(132,-43,14,"moss_mid","moss_light"),(146,-36,16,"moss_mid","verdigris")]:
        broadleaf(b,x,y,h,m,m2,trunk="walnut_dark",r=.95)
    for x,y,h in [(-140,-47,12),(-122,-49,10),(-90,-48,11),(89,-48,12),(110,-49,10),(141,-48,11)]:
        pine(b,x,y,h,"needle_pine",trunk="walnut_dark",rot=x)
    return finish_horizon(b,item,col)


# ===========================================================================
# 05 LVL_forestRun - night-trail forests, ridges, lodges, lakes and ranger stations.
# ===========================================================================

@scene("forest_n_ridge_line_birch_post")
def hz_forest_n(item, col):
    b=HB()
    ground(b,320,174,"soil")
    ridge(b,320,174,[(-128,27,68,57,36),(-66,36,88,48,37),(4,30,54,41,31),(72,38,92,50,36),(140,24,58,45,31)],16,"moss_dark","ice_pale",60,nx=15,ny=7,rough=0.08,seed=17.1)
    # pale moon and a hillside birch forest with a ranger hut on a knoll
    b.cyl(9.5,0.6,(28,44,73),segments=16,rot=(PI/2,0,0),mat="mist_pale")
    for x,y,h,leaf,leaf2,lean in [(-137,-30,19,"moss_dark","moss_mid",1.2),(-122,-37,15,"moss_mid","moss_light",-0.8),(-107,-31,22,"needle_deep","moss_mid",0.5),(-92,-43,13,"moss_mid","moss_light",-1.4),(-73,-37,17,"moss_dark","verdigris",0.9),(72,-40,18,"moss_dark","moss_mid",-1.0),(90,-31,22,"moss_mid","moss_light",1.1),(108,-41,15,"needle_deep","moss_mid",-0.6),(126,-32,20,"moss_mid","moss_light",1.3),(142,-37,14,"moss_dark","verdigris",-1.2)]:
        birch(b,x,y,h,"birch_pale",leaf,leaf2,z=0.3,lean=lean)
    rock(b,0,-34,28,16,9,"moss_dark")
    rock(b,0,-39,15,10,5.5,"moss_mid")
    house(b,2,-34,14,8.5,5.8,"rootwood","root_bark",roof_h=4.2,base=7.5)
    for x in (-2,2,6):
        b.cube((2.0,0.3,1.8),(x+2,-38.35,10.3),mat="amber_glass")
    b.cube((1.4,1.4,4.5),(8,-34,16),mat="stone_cool")
    b.cyl(1.1,0.45,(8,-34,18.0),segments=8,mat="iron")
    for x,y,h in [(-150,-45,11),(-48,-48,9),(-28,-45,11),(35,-49,10),(53,-45,9),(149,-46,12)]:
        pine(b,x,y,h,"needle_pine",rot=x)
    for x,y,h,m in [(-59,-45,6,"moss_light"),(-35,-49,5,"moss_mid"),(43,-46,6,"moss_mid"),(59,-48,5,"moss_light")]:
        broadleaf(b,x,y,h,m,"moss_light",trunk="root_bark",r=.8)
    ribbon(b,[(-150,-55),(-92,-50),(-38,-56),(16,-51),(77,-57),(150,-52)],[11,8,9,7,10,13],"sea_teal",z=1.45)
    return finish_horizon(b,item,col)

@scene("forest_s_trailhead_root_step")
def hz_forest_s(item, col):
    b=HB()
    ground(b,320,174,"moss_dark")
    ridge(b,320,174,[(-131,26,55,57,34),(-63,33,69,48,35),(4,27,44,42,30),(75,36,76,50,35),(142,23,48,43,30)],14,"moss_dark","moss_mid",None,nx=15,ny=7,rough=0.08,seed=18.4)
    water(b,275,116,"glass_deep",z=1.3,y=-24)
    # trailhead clearing: timber lodge cluster, trail gate and a zigzag boardwalk across the creek
    for x,y,w,d,h,wall,roof in [(-27,-19,20,11,7.0,"rootwood","needle_deep"),(-4,-25,14,9,5.3,"root_bark","rootwood"),(22,-18,17,10,6.0,"rootwood","needle_pine"),(44,-26,12,8,4.5,"rootwood","needle_deep")]:
        house(b,x,y,w,d,h,wall,roof,roof_h=4.2,base=0.4)
        for k in range(3):
            b.cube((2.1,0.32,2.0),(x+(k-1)*w*0.26,y-d/2-0.05,2.4+h*0.35),mat="amber_glass")
        b.cyl(0.45,3.2+abs(y)*0.06,(x+w*0.22,y+d*0.12,5+abs(y)*0.07),segments=5,mat="stone_cool",r2=0.39)
    # main cabin porch and steps
    b.cube((20,3.0,0.7),(-27,-28.4,3.6),mat="rootwood")
    for x in (-35,-19):
        for y in (-29.2,-26.8):
            b.cyl(0.32,3.8,(x,y,2.3),segments=5,mat="root_bark")
    for i in range(3):
        b.cube((8.6,2.6,0.46),(-27,-11-i*1.1,2.2-i*0.6),mat="rootwood")
    # trailhead portal arch of bent birch trunks with a hanging lantern
    for side in (-1,1):
        b.limb((side*4.5,-45,0.3),(side*2.8,-45,8.6),0.72,0.50,segments=6,mat="birch_pale")
        b.limb((side*2.8,-45,8.6),(side*0.2,-45,10.0),0.50,0.36,segments=6,mat="birch_pale")
    b.limb((-2.4,-45,8.75),(-0.4,-45,8.6),0.09,0.09,segments=4,mat="root_bark")
    b.ico(1,(0.72,0.65,0.92),(0,-45,8.05),mat="emit_forest_mist")
    # boardwalk winding along the water toward a little footbridge
    for i in range(14):
        x=-54+i*8.6; y=-46-5.2*math.sin(i*0.47)
        b.cube((7.8,3.2,0.55),(x,y,2.1+0.8*math.sin(i*0.31)),(0,rad(4),rad(18*math.cos(i*0.47))),mat="rootwood")
        for side in (-1,1):
            b.cyl(0.24,3.8,(x+side*3.2,y,1.4),segments=5,mat="root_bark")
    for x,y,h,leaf in [(-144,-30,19,"needle_deep"),(-124,-38,16,"needle_pine"),(-104,-29,21,"needle_deep"),(76,-31,21,"needle_pine"),(96,-39,17,"needle_deep"),(119,-30,20,"needle_pine"),(143,-41,16,"needle_deep"),(-67,-36,15,"needle_pine"),(61,-43,14,"needle_deep")]:
        pine(b,x,y,h,leaf,rot=x)
    for x,y,h,m,m2 in [(-146,-46,13,"moss_mid","moss_light"),(-135,-42,11,"moss_light","moss_mid"),(135,-47,13,"moss_mid","moss_light"),(150,-42,11,"moss_light","moss_mid"),(62,-31,10,"moss_mid","moss_light")]:
        birch(b,x,y,h,"birch_pale",m,m2,z=0.3,lean=(x%5)*0.25)
    return finish_horizon(b,item,col)

@scene("forest_e_mist_lit_moss_ring")
def hz_forest_e(item, col):
    b=HB()
    ground(b,320,174,"moss_dark")
    ridge(b,320,174,[(-130,27,51,55,34),(-63,33,65,47,35),(7,29,45,44,31),(78,35,68,50,35),(141,25,50,44,31)],13,"moss_dark","mist_pale",53,nx=15,ny=7,rough=0.07,seed=19.2)
    water(b,294,138,"wet_teal",z=1.35,y=-22)
    # mist-lit meres ringed with mossy boulders, reeds and firefly pools
    for i in range(11):
        a=rad(i*32.8)
        x=72*math.cos(a)*0.61; y=-24+52*math.sin(a)*0.58; rr=7.5+(i%3)*1.7
        rock(b,x,y,rr,rr*0.72,rr*(0.46+(i%4)*0.04),"moss_mid" if i%2 else "moss_dark",z=1.25,rot=(i*4%13-6,i*3%9-4,i*19))
    for i in range(5):
        a=rad(i*72+18)
        b.cyl(4.6-i*0.42,0.22,(72*math.cos(a)*0.32,-26+52*math.sin(a)*0.3,1.39),segments=10,mat="emit_forest_mist")
    # winding fen boardwalk with lily pads on either side
    for i in range(20):
        t=i/19.0; a=rad(-55+t*285); x=103*math.cos(a); y=-27+72*math.sin(a)
        if y>-51: continue
        b.cube((7.0,2.6,0.42),(x,y,2.05+0.45*math.sin(i*0.7)),(0,rad(3),a+PI/2),mat="rootwood")
        if i%3==0:
            b.cyl(0.26,3.3,(x+2.5*math.cos(a),y+2.5*math.sin(a),1.4),segments=5,mat="root_bark")
    for x,y in [(-15,-44),(9,-40),(-33,-48),(24,-52),(-2,-56),(38,-44),(-21,-39)]:
        b.cyl(2.4+(abs(x)%3)*0.4,0.18,(x,y,1.40),segments=8,mat="moss_light")
        if x%2==0:
            b.ico(1,(0.64,0.58,0.48),(x+1.2,y-0.4,1.74),mat="mist_pale")
    for x,y,h,leaf in [(-146,-31,20,"needle_deep"),(-128,-39,16,"needle_pine"),(-111,-30,23,"needle_deep"),(-94,-40,15,"needle_pine"),(-77,-32,19,"needle_deep"),(78,-34,20,"needle_pine"),(97,-31,24,"needle_pine"),(117,-40,16,"needle_deep"),(135,-32,21,"needle_pine"),(150,-41,15,"needle_deep")]:
        pine(b,x,y,h,leaf,rot=x)
    for x,y,h,m,m2 in [(-140,-45,13,"moss_mid","moss_light"),(-120,-47,11,"moss_light","moss_mid"),(-101,-44,13,"moss_mid","moss_light"),(102,-45,12,"moss_mid","moss_light"),(123,-46,14,"moss_light","moss_mid"),(142,-46,11,"moss_mid","moss_light")]:
        birch(b,x,y,h,"birch_pale",m,m2,z=0.3,lean=(x%5)*0.2)
    for i in range(11):
        x=-68+i*6.8
        b.limb((x,-52,0.6),(x+(i%3-1)*0.9,-52,4.8+(i%3)*1.2),0.21,0.06,segments=4,mat="moss_light")
        b.cube((0.16,4.0,0.16),(x,-52.5,2.5+(i%3)*0.6),(rad(-15),rad(8),0),mat="moss_mid")
        b.cube((0.16,4.0,0.16),(x+0.3,-51.5,2.8+(i%3)*0.6),(rad(15),rad(-9),0),mat="moss_mid")
    return finish_horizon(b,item,col)

@scene("forest_w_windfall_pine_birch_baffle")
def hz_forest_w(item, col):
    b=HB()
    ground(b,318,174,"moss_dark")
    ridge(b,318,174,[(-131,27,61,56,35),(-65,35,78,48,36),(6,29,51,44,31),(77,36,83,51,36),(142,24,55,44,31)],15,"moss_dark","needle_pine",None,nx=15,ny=7,rough=0.09,seed=20.3)
    ribbon(b,[(-95,-12),(-48,-3),(8,-12),(52,4),(97,-7),(127,-12)],[8,13,20,25,23,34],"sea_teal",z=1.35)
    ribbon_banks(b,[(-95,-12),(-48,-3),(8,-12),(52,4),(97,-7),(127,-12)],[8,13,20,25,23,34],"moss_mid",zwater=1.35,bank=3.0,z=0.38)
    # beaver dam/river jam as stacked fan of pale limbs and dark timber on the right
    for i in range(15):
        x=99+(i%5)*4.2-8; yy=-24+(i//5)*2.2+i%3*1.3
        b.limb((x-9,yy-2.0,0.8+(i%3)*0.6),(x+11,yy+1.8,3.8+(i%4)*1.6),0.62,0.45,segments=5,mat="birch_pale" if i%2 else "root_bark")
    for i in range(9):
        x=86+(i%3)*4.5; y=-20+(i//3)*2.5
        b.limb((x+7,y-4,0.5),(104+(i%4)*5,y+3,10.5+(i%3)*1.7),0.95,0.45,segments=5,mat="birch_pale")
    # dense pine and birch night forest, with a windfall giant leaning over a wooden ranger station
    for x,y,h,leaf in [(-147,-31,22,"needle_deep"),(-130,-39,18,"needle_pine"),(-114,-31,25,"needle_deep"),(-98,-41,17,"needle_pine"),(-81,-34,21,"needle_deep"),(-63,-42,16,"needle_pine"),(-46,-34,23,"needle_deep"),(-28,-41,18,"needle_pine"),(-9,-33,20,"needle_deep"),(10,-42,16,"needle_pine")]:
        pine(b,x,y,h+2.5*math.sin(x*0.2),leaf,rot=x)
    for x,y,h,m,m2,lean in [(-140,-47,17,"moss_mid","moss_light",1.1),(-123,-46,15,"moss_light","moss_mid",-1.3),(-104,-48,18,"moss_mid","moss_light",0.7),(-86,-47,14,"moss_dark","moss_mid",-0.9),(-69,-49,17,"moss_mid","moss_light",1.4),(-50,-47,13,"moss_light","moss_mid",-0.7),(-30,-48,17,"moss_mid","moss_light",1.0),(-12,-49,13,"moss_light","moss_mid",-1.2)]:
        birch(b,x,y,h,"birch_pale",m,m2,z=0.3,lean=lean)
    # ranger lookout tower: timber legs, cabin, pitched roof and warm lit windows
    for dx in (-3.2,3.2):
        for dy in (-2.6,2.6):
            b.bar((45+dx,-42+dy,0.4),(45+dx*0.76,-42+dy*0.76,13.0),0.72,0.72,"rootwood")
    b.cube((8.2,6.8,0.65),(45,-42,13.0),mat="rootwood")
    house(b,45,-42,6.9,5.4,4.1,"rootwood","needle_deep",roof_h=2.8,base=13.3)
    for dx in (-2.1,2.1):
        b.cube((1.6,0.3,1.9),(45+dx,-44.77,15.7),mat="amber_glass")
    b.bar((41.5,-39.4,13.2),(45,-42,22.8),0.75,0.75,"root_bark")
    b.bar((48.5,-44.6,13.2),(45,-42,22.8),0.75,0.75,"root_bark")
    # blue mist pools between roots
    for rx,ry,rz,x,y in [(14,8,1.1,-73,-34),(10,7,0.9,-37,-38),(16,7,1.0,27,-36),(10,6,0.8,70,-29)]:
        b.cyl(rx,0.24,(x,y,1.46),segments=10,mat="emit_forest_mist")
    return finish_horizon(b,item,col)


# ===========================================================================
# 06 LVL_gasRain - wet industrial forecourts, freight yards, lit boulevards, hydro works.
# ===========================================================================

@scene("gas_n_canopy_edge_mast")
def hz_gas_n(item, col):
    b=HB()
    ground(b,324,176,"concrete_wet")
    ridge(b,324,176,[(-132,28,43,56,35),(-65,35,54,48,36),(12,28,37,44,31),(86,36,57,52,36),(143,24,41,44,30)],12,"steel","galvanized",None,nx=15,ny=7,seed=21.4)
    # giant highway service plaza: three canopy sails on slim masts, garage bays, shops and hotel towers
    for cx,w,d,h in [(-58,52,26,10.5),(4,66,30,12),(66,46,24,10)]:
        for dx in (-w*0.38,0,w*0.38):
            b.cyl(0.92,h,(cx+dx,-20,4+h/2),segments=8,mat="stainless",r2=0.63)
        b.cube((w,d,2.2),(cx,-20,h+3.2),mat="enamel_teal")
        b.cube((w+0.6,d+0.4,0.9),(cx,-20,h+1.8),mat="enamel_cool")
        b.cube((w*0.86,0.42,1.0),(cx,-20-d/2-0.05,h+3.2),mat="hazard_yellow")
        b.cube((w*0.53,0.42,0.5),(cx,-20,h+2.0),mat="emit_gas_cool")
        for dx in (-w*0.25,-w*0.08,w*0.12,w*0.28):
            b.cube((2.1,4.6,4.4),(cx+dx,-23,2.4),mat="enamel_cool")
            b.cube((1.3,0.3,1.6),(cx+dx,-25.32,3.0),mat="monitor_glass")
    # wet forecourt apron puddles reflecting teal and cool light
    for x,y,rx,ry in [(-29,-44,14,3.8),(21,-48,18,3.3),(77,-42,12,2.8),(-71,-49,10,2.5)]:
        b.cyl(rx,0.16,(x,y,0.05),segments=12,mat="glass_deep") if False else b.cyl(rx,0.10,(x,y,0.06),segments=12,mat="wet_teal")
    # background motorway viaduct with toll gantry
    for i in range(10):
        x=-135+i*30
        b.cyl(2.1,27+3.0*math.sin(i*0.55),(x,-3,13.5+1.5*math.sin(i*0.55)),segments=8,mat="concrete_dark",r2=1.6)
    for i in range(9):
        b.bar((-146+i*31,-2,29+2*math.sin(i*0.55)),(-115+i*31,-2,29+2*math.sin((i+1)*0.55)),8.0,2.8,"steel")
    spec=[(-132,16,17,10,26,"enamel_cool","rain_teal_dark"),(-110,20,15,10,39,"gym_slate","enamel_teal"),(-88,17,17,9,23,"court_stone","rain_teal_dark"),(88,17,16,9,37,"gym_slate","enamel_teal"),(110,20,15,10,30,"enamel_cool","enamel_teal"),(133,16,17,9,41,"gym_slate","rain_teal_dark")]
    city(b,spec,win="emit_gas_cool",strips=3,spire_k=0.08)
    for x,y,h,leaf in [(-148,-46,11,"needle_pine"),(-148,-39,9,"needle_deep"),(149,-45,10,"needle_pine"),(147,-38,9,"needle_deep")]:
        pine(b,x,y,h,leaf,trunk="concrete_dark",rot=x)
    return finish_horizon(b,item,col)

@scene("gas_s_apron_drain_curb")
def hz_gas_s(item, col):
    b=HB()
    ground(b,324,176,"concrete_wet")
    ridge(b,324,176,[(-130,29,39,55,34),(-63,36,49,47,35),(10,27,34,43,30),(83,36,51,51,35),(142,25,38,44,30)],10,"concrete_dark","steel",None,nx=15,ny=7,seed=22.1)
    water(b,318,108,"wet_teal",z=1.35,y=-19)
    # flooded rail freight basin with quay walls, container stacks and warehouse sheds
    for side in (-1,1):
        b.cube((300,6,3.2),(0,-44 if side<0 else -4,1.8),mat="wet_concrete_blue")
        b.cube((300,0.8,0.8),(0,-47 if side<0 else -7,3.7),mat="hazard_yellow")
    for i in range(3):
        x=-118+i*116
        b.cube((104,29,16),(x,13,8.3),mat="concrete_wet")
        gable(b,x,13,16.3,104,29,7.0,"galvanized","concrete_wet",over=0.6)
        for k in range(5):
            b.cube((9,0.5,11),(x-38+k*19,-1.75,7.5),mat="rain_teal_dark")
    # rail gantry cranes straddling the flooded quay
    for x,h in [(-101,35),(-43,39),(0,37),(45,42),(103,36)]:
        for dx in (-12,12):
            for dy in (-9,9):
                b.bar((x+dx,-34+dy,3.8),(x+dx,-34+dy,h),1.65,1.65,"gym_mustard" if False else "hazard_yellow")
        b.cube((31,23,2.5),(x,-34,h+0.8),mat="hazard_yellow")
        b.bar((x-11,-34,h+1.0),(x+23,-34,h+4.3),3.1,2.0,"galvanized")
        b.bar((x+9,-34,h+1.0),(x+22,-34,h+11.0),1.0,1.0,"galvanized")
        b.bar((x+22,-34,h+11.0),(x-6,-34,h+2.0),0.7,0.7,"steel")
        b.limb((x+18,-34,h+1),(x+18,-34,h-9),0.36,0.30,segments=5,mat="iron")
        b.cube((6.5,5.8,3.6),(x+18,-34,h-12),mat="enamel_teal")
    # containers on quay and rail vans along the front apron
    cols=["harbor_red","enamel_teal","gym_mustard","galvanized","rust","harbor_green"]
    for i in range(19):
        x=-142+i*15.2
        b.cube((14.2,6.2,6.0),(x,-56-(i%3)*1.2,4.2+(i%2)*0.6),(0,0,rad((i%3-1)*3)),mat=cols[i%len(cols)])
        if i%2: b.cube((9.8,0.35,2.1),(x,-59.2-(i%3)*1.2,4.3+(i%2)*0.6),mat="rain_teal_dark")
    for x in (-112,-70,52,94):
        b.cube((30,5.0,5.4),(x,-24,4.05),mat="enamel_cool")
        b.cube((30.4,5.2,0.8),(x,-24,6.9),mat="harbor_red")
        for k in range(3): b.cube((3.0,0.35,1.8),(x-9+k*9,-26.6,4.7),mat="amber_glass")
    return finish_horizon(b,item,col)

@scene("gas_e_pump_island_ring")
def hz_gas_e(item, col):
    b=HB()
    ground(b,324,176,"rain_teal_dark")
    ridge(b,324,176,[(-132,28,39,55,34),(-64,35,51,47,35),(10,28,35,44,30),(84,36,53,51,35),(142,25,39,44,30)],10,"gym_slate","rain_teal_dark",None,nx=15,ny=7,seed=23.3)
    water(b,315,128,"wet_teal",z=1.3,y=-23)
    # neon-wet boulevard district: oval roundabout plaza with a glowing safety ring above
    spec=[(-141,-7,17,10,26,"gym_slate","enamel_teal"),(-120,-5,14,9,38,"rain_teal_dark","enamel_cool"),(-100,-8,16,9,29,"enamel_cool","rain_teal_dark"),(-80,-6,13,9,44,"gym_slate","enamel_teal"),(80,-6,13,9,44,"gym_slate","enamel_teal"),(100,-8,16,9,29,"enamel_cool","rain_teal_dark"),(120,-5,14,9,38,"rain_teal_dark","enamel_cool"),(141,-7,17,10,26,"gym_slate","enamel_teal")]
    city(b,spec,win="emit_gas_cool",strips=4,spire_k=0.10)
    tower(b,0,0,14,50,"enamel_teal","enamel_cool",spire=0.0,stripes=4,stripe_mat="emit_gas_cool",base=0.3)
    b.torus(22.0,1.35,(0,-10,34),(PI/2,0,0),major=18,minor=4,mat="hazard_yellow")
    b.torus(19.7,0.58,(0,-10.6,34),(PI/2,0,0),major=16,minor=3,mat="emit_gas_cool")
    for side in (-1,1):
        b.bar((side*22,-10,1),(side*22,-10,29),0.8,0.8,"steel") if False else None
    # roundabout deck, pump-island pylons, wet medians and elevated transit ring
    b.cyl(46,1.2,(0,-27,0.95),segments=20,mat="concrete_wet")
    b.cyl(12,1.5,(0,-27,1.1),segments=12,mat="wet_concrete_blue")
    for i in range(8):
        a=i*PI/4
        x=27*math.cos(a); y=-27+27*math.sin(a)
        b.cyl(2.8,6.0,(x,y,4.2),segments=8,mat="safety_green")
        b.cyl(3.3,1.3,(x,y,8.1),segments=8,mat="enamel_cool",r2=0.8)
        b.ico(1,(0.68,0.62,0.81),(x,y,9.2),mat="emit_gas_cool")
    b.torus(37,0.55,(0,-27,17.5),(0,0,0),major=20,minor=3,mat="steel") if False else None
    # wet boulevard flanks with small park fountains
    for x in (-142,-127,128,143):
        b.ico(1,(10,9,7),(x,-42,3.2),mat="moss_dark")
        b.cyl(4.1,0.22,(x,-39,4.3),segments=10,mat="emit_gas_cool") if x in (-142,143) else None
    return finish_horizon(b,item,col)

@scene("gas_w_rain_gutter_louvers")
def hz_gas_w(item, col):
    b=HB()
    ground(b,330,180,"concrete_dark")
    ridge(b,330,180,[(-135,27,72,55,35),(-73,35,97,46,36),(-6,28,62,42,31),(66,37,104,50,36),(137,24,67,45,31)],20,"stone_blue","concrete_wet",None,nx=15,ny=7,rough=0.09,seed=24.6)
    water(b,222,86,"wet_teal",z=1.3,y=0.0)
    # colossal hydroelectric dam wedged between wet cliffs: battered concrete wall, six spillway chutes
    b.prism([(-116,0),(116,0),(92,48),(78,59),(-78,59),(-92,48)],15.0,mat="concrete_wet",loc=(0,4,6.0))
    b.prism([(-112,0),(112,0),(112,3.0),(-112,3.0)],22.0,mat="wet_concrete_blue",loc=(0,4,7.5)) if False else None
    b.cube((184,5.8,2.8),(0,-3.0,56.0),mat="galvanized")
    for i in range(7):
        x=-72+i*24
        b.cube((15.0,4.0,44.0),(x,-4.0,32.0),mat="rain_teal_dark")
        b.cube((10.5,3.6,41.0),(x,-4.6,33.0),(rad(-6),0,0),mat="seafoam")
        b.cube((12.8,2.5,1.2),(x,-3.5,11.4),mat="emit_gas_cool" if i%2==0 else "wet_teal")
    # spillway foam plumes at the foot of each chute and a powerhouse district on the right bank
    for i in range(7):
        x=-72+i*24
        b.ico(1,(11.5,5.4,3.1),(x,-4.5,5.7),(rad(-8),rad(4),rad(10+i*3)),mat="offwhite")
    for i,(x,w,d,h,wall,roof) in enumerate([(75,24,15,12,"wet_concrete_blue","galvanized"),(98,19,13,10,"concrete_wet","enamel_teal"),(117,17,13,13,"wet_concrete_blue","galvanized")]):
        b.cube((w,d,h),(x,16,4.8+h/2),mat=wall)
        gable(b,x,16,4.8+h,w,d,h*0.38,roof,wall)
        for k in range(3): b.cube((2.1,0.32,3.3),(x+(k-1)*w*0.27,16-d/2-0.06,4.8+h*0.52),mat="emit_gas_cool" if k%2 else "amber_glass")
    # three huge penstocks descending from the dam to turbines, and transmission pylons carrying power out
    for x,z0,z1 in [(62,50,13),(83,44,12),(105,54,13)]:
        b.limb((x-24,14,z0),(x,22,z1),2.25,2.1,segments=8,mat="galvanized")
        b.cyl(3.1,1.4,(x,22,z1),segments=8,mat="steel")
    for x,y,h in [(-112,-41,36),(-91,-45,42),(-66,-43,38),(135,-44,40),(-134,-40,33)]:
        b.limb((x,y,0.3),(x,y,h),1.35,0.6,segments=6,mat="steel")
        for dz,w in [(h*0.74,11),(h*0.88,8.5)]:
            b.bar((x-w/2,y,dz),(x+w/2,y,dz),1.2,1.1,"galvanized")
    for i in range(5):
        b.limb((-112+i*20,-41+i*0.3,36-i*0.6),(-91+i*20,-44+i*0.4,42-i*0.8),0.24,0.19,segments=4,mat="steel")
    # rain-slick pipe bridge crossing the tailwater
    for x in (-70,-34,2,38):
        b.cyl(1.25,10,(x,-45,5.8),segments=6,mat="galvanized")
    b.bar((-72,-45,10.4),(40,-45,10.4),2.5,2.3,"rain_teal_dark")
    for x,y,h,leaf in [(-144,-34,14,"needle_deep"),(-127,-41,12,"needle_pine"),(-112,-32,10,"needle_deep"),(146,-34,13,"needle_pine"),(133,-32,11,"needle_deep")]:
        pine(b,x,y,h,leaf,trunk="concrete_dark",rot=x)
    return finish_horizon(b,item,col)


# ===========================================================================
# 07 LVL_gym - arenas, athletics campuses, timer plazas, strength institutes.
# ===========================================================================

@scene("gym_n_rack_wall_totem")
def hz_gym_n(item, col):
    b=HB()
    ground(b,324,176,"gym_slate")
    ridge(b,324,176,[(-130,28,47,55,34),(-63,36,59,48,36),(12,29,40,45,31),(84,37,62,51,35),(142,24,45,44,30)],14,"gym_charcoal","gym_slate",None,nx=15,ny=7,seed=25.1)
    stadium(b,0,-8,46,33,"gym_slate","gym_teal","steel_light")
    # arena crown masts with teal/mustard banners like a totem of bumper plates
    for i in range(5):
        a=rad(-60+i*30); x=44*math.cos(a); y=-8+30*math.sin(a); hh=38+i*3
        b.cyl(4.8-i*0.45,2.4,(x,y,hh),segments=10,mat="gym_mustard" if i%2==0 else "gym_oxblood",r2=4.2-i*0.45)
        b.cyl(2.4-i*0.15,3.5,(x,y,hh+3.0),segments=8,mat="gym_teal" if i%2 else "bronze",r2=1.6)
    # sports district on either side: training halls, hotels, fitness towers in team colours
    spec=[(-143,-7,18,10,19,"gym_charcoal","gym_oxblood"),(-120,-5,15,9,28,"gym_slate","gym_mustard"),(-98,-8,15,9,22,"court_stone","gym_teal"),(-79,-5,12,8,31,"gym_charcoal","gym_mustard"),(79,-5,12,8,31,"gym_charcoal","gym_mustard"),(98,-8,15,9,22,"court_stone","gym_teal"),(120,-5,15,9,28,"gym_slate","gym_mustard"),(143,-7,18,10,19,"gym_charcoal","gym_oxblood")]
    city(b,spec,win="gym_mustard",strips=3,spire_k=0.09)
    for side in (-1,1):
        b.cube((33,12,9),(side*62,-28,4.8),mat="gym_teal_dark" if side>0 else "gym_oxblood")
        gable(b,side*62,-28,9.3,33,12,4.2,"steel_light","gym_teal_dark",over=.5)
        for k in range(5): b.cube((3.0,0.32,3.4),(side*62+(k-2)*5.5,-34.06,5.6),mat="ivory")
    # row of giant dumbbell / barbell street lamps framing the arena approach
    for side in (-1,1):
        for k in range(7):
            x=side*(16+k*6.3); yy=-47+abs(k-3)*1.1
            b.limb((x-2.2,yy,2.3),(x+2.2,yy,2.3),0.44,0.44,segments=6,mat="steel")
            for dx in (-2.0,2.0): b.cyl(1.45,1.1,(x+dx,yy,2.3),segments=8,rot=(0,PI/2,0),mat="gym_mustard" if k%2 else "gym_teal")
    for x,y,h,leaf in [(-151,-45,11,"needle_deep"),(-151,-38,9,"needle_pine"),(151,-45,11,"needle_deep"),(151,-38,9,"needle_pine")]:
        pine(b,x,y,h,leaf,trunk="gym_charcoal",rot=x)
    return finish_horizon(b,item,col)

@scene("gym_s_chalk_bench_block")
def hz_gym_s(item, col):
    b=HB()
    ground(b,324,176,"gym_slate")
    ridge(b,324,176,[(-130,28,53,55,34),(-63,36,67,48,36),(7,29,46,45,31),(80,37,70,51,35),(142,24,52,44,30)],15,"gym_slate","moss_mid",None,nx=15,ny=7,seed=26.4)
    # outdoor athletics campus: oval track as concentric flattened ellipses, infield, low grandstands
    for rr,mat,zz in [(66,"gym_oxblood",0.55),(55,"moss_mid",0.62),(33,"gym_mustard" if False else "gym_ply",0.66)]:
        b.cyl(rr,0.65,(0,-25,zz),segments=24,mat=mat)
    for rr,mat in [(65.2,"ivory"),(55.8,"ivory"),(33.2,"ivory")]:
        b.torus(rr,0.22,(0,-25,0.95),major=24,minor=3,mat=mat)
    # lane markings on the track surface
    for rr in (58.5,61.8,63.4):
        b.torus(rr,0.085,(0,-25,0.885),major=24,minor=3,mat="chalk")
    # infield lines and hurdles
    b.cube((48,0.28,0.14),(0,-25,0.97),mat="chalk")
    for x in (-27,-13.5,0,13.5,27):
        b.cube((0.28,26,0.14),(x,-25,0.97),mat="chalk")
    for x in (-24,-16,-8,0,8,16,24):
        b.cube((3.2,0.24,1.7),(x,-44,2.2),mat="ivory")
        b.cube((0.3,0.3,1.2),(x,-44,1.6),mat="gym_mustard")
    # grandstands on the far side and a scoreboard totem
    for tier,(w,d,z) in enumerate([(116,9,3.2),(106,8,7.0),(92,7,10.7)]):
        b.cube((w,d,3.7),(0,19+tier*0.0+tier*5,z),mat="court_stone" if tier%2 else "ivory")
        for k in range(12):
            b.cube((6.4,2.8,1.2),( -46.5+k*8.45,15+tier*4.8,z+2.0),mat="gym_teal" if k%2 else "gym_mustard")
    b.cube((24,4.2,15),(0,34,18.2),mat="gym_charcoal")
    b.cube((18.5,0.5,10.5),(0,31.6,19.5),mat="gym_teal")
    for k in range(3):
        b.cube((8.2-k*1.7,0.25,1.6),(0,31.25,22.8-k*3.2),mat="monitor_glass")
    # gymnasium halls and climbing wall towers flanking the track
    for x,wall,roof,mat in [(-105,"gym_ply","gym_teal_dark","gym_teal"),(-80,"court_stone","gym_oxblood","gym_mustard"),(80,"court_stone","gym_mustard","gym_teal"),(105,"gym_ply","gym_teal_dark","gym_oxblood")]:
        b.cube((21,22,16),(x,8,8.3),mat=wall)
        gable(b,x,8,16.3,21,22,7.0,roof,wall,over=.5,yaw=90)
        for k in range(3):
            b.cube((3.4,0.32,5.4),(x-6+k*6,-3.06,8.5),mat=mat if k%2 else "ivory")
    for x,h,w in [(-88,23,11),(88,26,13)]:
        b.cube((w,9,h),(x,20,4+h/2),mat="gym_charcoal")
        for k in range(5):
            b.ico(1,(1.6,0.65,1.5),(x-w*0.3+k*w*0.15,15.3,7+k*3.4%h),mat=["gym_mustard","gym_teal","gym_oxblood","ivory"][k%4])
    # equipment sheds and chalk-white bollards around the near apron
    for x in range(-118,119,13):
        b.cyl(1.25,2.5,(x,-51 if x%2 else -55,1.55),segments=8,mat="chalk" if x%3 else "chalk_shadow")
    return finish_horizon(b,item,col)

@scene("gym_e_clock_timer_ring")
def hz_gym_e(item, col):
    b=HB()
    ground(b,324,176,"gym_slate")
    ridge(b,324,176,[(-131,28,45,55,34),(-64,36,56,48,36),(10,29,38,44,30),(84,36,59,51,35),(142,24,43,44,30)],13,"gym_charcoal","gym_slate",None,nx=15,ny=7,seed=27.2)
    water(b,318,126,"wet_teal",z=1.3,y=-24)
    # championship square: giant interval-timer tower with a visible mustard bezel and hand
    b.cyl(15.5,5.0,(0,-5,2.8),segments=16,mat="gym_charcoal")
    b.cyl(11.5,43,(0,-5,26.8),segments=12,mat="gym_teal_dark")
    for k in range(4): b.cube((3.1,0.4,34),( -4.5+k*3,-16.3,27.0),mat="gym_mustard" if k%2 else "ivory")
    b.cyl(24.5,4.2,(0,-11,52.5),segments=24,rot=(PI/2,0,0),mat="gym_charcoal")
    b.torus(20.3,2.0,(0,-13.6,52.5),(PI/2,0,0),major=20,minor=4,mat="gym_mustard")
    b.cyl(19.0,1.5,(0,-14.0,52.5),segments=24,rot=(PI/2,0,0),mat="gym_teal_dark")
    for i in range(12):
        a=i*PI/6; rr=15.0
        b.cube((1.9 if i%3==0 else 1.1,0.8,3.8 if i%3==0 else 2.7),(rr*math.sin(a),-15.2,52.5+rr*math.cos(a)),(0,a,0),mat="ivory" if i%3==0 else "chalk")
    a=rad(120); L=14.0
    b.bar((-L/2*math.sin(a),-15.8,52.5-L/2*math.cos(a)),(L/2*math.sin(a),-15.8,52.5+L/2*math.cos(a)),2.4,1.1,"gym_mustard")
    b.cyl(3.4,1.7,(0,-16.4,52.5),segments=10,rot=(PI/2,0,0),mat="ivory")
    b.cyl(4.7,2.3,(0,-11,80.5),segments=10,mat="steel",r2=4.0)
    # surrounding timer district: hotels, sports stores, broadcaster towers with mustard accents
    spec=[(-142,-7,17,10,22,"gym_slate","gym_mustard"),(-121,-5,14,9,33,"gym_charcoal","gym_teal"),(-100,-8,16,9,25,"court_stone","gym_oxblood"),(-80,-6,13,9,39,"gym_slate","gym_mustard"),(80,-6,13,9,39,"gym_slate","gym_mustard"),(100,-8,16,9,25,"court_stone","gym_oxblood"),(121,-5,14,9,33,"gym_charcoal","gym_teal"),(142,-7,17,10,22,"gym_slate","gym_mustard")]
    city(b,spec,win="emit_court_lamp",strips=3,spire_k=0.10)
    for x in (-61,61):
        tower(b,x,-8,10,46,"gym_charcoal","gym_mustard",spire=4.0,stripes=2,stripe_mat="gym_mustard",base=0.3)
    arch_bridge(b,0,-25,4.2,60,6.5,3.6,"gym_mustard","gym_charcoal")
    # giant decorative stopwatch crowns / ring pylons at the river banks
    for x in (-36,36):
        b.cyl(4.4,16,(x,-43,8.4),segments=8,mat="steel",r2=1.9)
        b.torus(9.0,0.85,(x,-43,22.0),(PI/2,0,0),major=16,minor=4,mat="gym_mustard" if x<0 else "gym_teal")
    return finish_horizon(b,item,col)

@scene("gym_w_plate_tree_fins")
def hz_gym_w(item, col):
    b=HB()
    ground(b,326,178,"gym_slate")
    ridge(b,326,178,[(-131,27,52,55,34),(-66,35,67,48,36),(5,28,44,44,30),(81,36,69,51,35),(140,24,51,44,30)],13,"gym_charcoal","gym_slate",None,nx=15,ny=7,seed=28.1)
    water(b,294,128,"wet_teal",z=1.3,y=-22)
    # strength institute industrial district: foundry sheds and a grand plate-tree totem complex
    for side in (-1,1):
        for k,(x,w,d,h,wall,roof) in enumerate([(52,27,16,16,"gym_charcoal","gym_oxblood"),(80,24,15,20,"court_stone","gym_teal_dark"),(106,25,16,15,"gym_slate","gym_mustard"),(131,20,14,23,"gym_charcoal","gym_teal")]):
            xx=side*x; yy=7+(k%2)*4
            b.cube((w,d,h),(xx,yy,0.5+h/2),mat=wall)
            gable(b,xx,yy,0.5+h,w,d,5.2+(k%2)*1.2,roof,wall,over=.5)
            for j in range(3): b.cube((3.1,0.34,h*0.40),(xx+(j-1)*w*0.29,yy-d/2-0.1,0.5+h*0.52),mat="amber_glass" if j%2 else "gym_mustard")
        # three tall brick foundry stacks per side
        for k,(x,h,mat) in enumerate([(69,49,"gym_oxblood"),(93,57,"gym_charcoal"),(119,46,"gym_oxblood")]):
            xx=side*x; yy=19+k*3
            b.cyl(3.8,h,(xx,yy,h/2+0.5),segments=8,mat=mat,r2=2.4)
            b.cyl(4.2,1.7,(xx,yy,h+1.2),segments=8,mat="steel")
            b.cyl(3.0,1.1,(xx,yy,h+2.6),segments=8,mat="gym_teal" if k%2 else "gym_mustard")
    # colossal plate-tree: eight huge bumper discs threaded on fanned steel horns around a central iron trunk
    b.cyl(15.5,3.4,(0,-12,2.3),segments=12,mat="gym_charcoal")
    b.cyl(6.8,76,(0,-12,42.0),segments=10,mat="gym_charcoal",r2=3.8)
    b.ico(1,(5.2,5.2,5.2),(0,-12,82.0),mat="steel")
    horns=[(-1,68,"gym_mustard",15.0),(-2,45,"gym_oxblood",12.5),(-3,71,"gym_teal",16.0),(-4,56,"gym_slate",13.5),(1,64,"gym_teal",16.0),(2,49,"gym_mustard",13.0),(3,72,"gym_oxblood",15.5),(4,55,"gym_slate",12.0)]
    for s,ang,mat,r in horns:
        a=rad(ang); base=(0,-12,18+abs(s)*6.8)
        tip=(s*38*math.cos(min(1,abs(s)/4)*0.75),-12,44+abs(s)*11.0)
        b.limb(base,tip,3.6,2.1,segments=8,mat="steel")
        midp=((base[0]+tip[0])/2,(base[1]+tip[1])/2,(base[2]+tip[2])/2)
        b.cyl(r,3.4,midp,segments=12,rot=(rad(8),rad(s*12),rad(s*8)),mat=mat)
        b.cyl(r*0.34,4.2,midp,segments=8,rot=(rad(8),rad(s*12),rad(s*8)),mat="bronze")
    # lakeside promenade with giant dumbbell lamp posts
    b.cube((300,5.2,1.8),(0,-49,1.15),mat="concrete_wet")
    for x in range(-137,138,14):
        b.limb((x-2.7,-49,3.6),(x+2.7,-49,3.6),0.56,0.56,segments=6,mat="steel")
        for dx in (-2.3,2.3): b.cyl(1.75,1.3,(x+dx,-49,3.6),segments=8,rot=(0,PI/2,0),mat="gym_teal" if x%2 else "gym_mustard")
    return finish_horizon(b,item,col)


# ===========================================================================
# 08 LVL_icu - serene medical campuses, therapeutic gardens, sanatoria, mountain clinics.
# ===========================================================================

@scene("icu_n_headwall_monitor_mast")
def hz_icu_n(item, col):
    b=HB()
    ground(b,324,176,"concrete_wet")
    ridge(b,324,176,[(-132,28,43,55,34),(-65,35,54,48,36),(12,29,38,44,30),(86,36,57,51,35),(142,24,41,44,30)],12,"stone_cool","medical_mint",None,nx=15,ny=7,seed=29.1)
    # regional medical campus: ivory towers with mint bands around a central monitor tower
    spec=[(-142,-6,18,10,20,"medical_ivory","medical_blue"),(-120,-4,14,9,31,"medical_mint","stainless"),(-98,-7,16,9,24,"medical_ivory","medical_teal" if False else "medical_deep"),(-79,-4,13,8,38,"offwhite","medical_mint"),(79,-4,13,8,38,"offwhite","medical_mint"),(98,-7,16,9,24,"medical_ivory","medical_deep"),(120,-4,14,9,31,"medical_mint","stainless"),(142,-6,18,10,20,"medical_ivory","medical_blue")]
    city(b,spec,win="emit_gas_cool",strips=3,spire_k=0.05)
    # central monitor mast: tall ivory tower with dark glass face and mint trace zig-zag
    tower(b,0,-3,18,54,"medical_ivory","medical_mint",spire=4.0,base=0.3)
    b.cube((12.8,0.55,20),(0,-12.3,38.0),mat="monitor_glass")
    pts=[(-5.3,38),(-3.6,38),(-2.3,39.8),(-1.0,34.0),(0.8,44.6),(2.2,36.0),(3.1,38.2),(5.3,38)]
    for (x1,z1),(x2,z2) in zip(pts[:-1],pts[1:]): b.limb((x1,-12.75,z1),(x2,-12.75,z2),0.18,0.18,segments=4,mat="emit_icu_trace")
    # low clinic wings and sensor-dot ring plaza
    for side in (-1,1):
        b.cube((42,18,8.5),(side*38,-34,4.55),mat="medical_mint")
        b.cube((44,19,1.2),(side*38,-34,9.1),mat="medical_ivory")
        for k in range(7): b.cube((3.4,0.35,3.4),(side*38+(k-3)*5.2,-43.05,5.0),mat="medical_blue" if k%2 else "monitor_glass")
    b.torus(22,0.55,(0,-17,0.45),major=20,minor=3,mat="medical_mint")
    b.cyl(17,0.45,(0,-17,0.38),segments=16,mat="glass_deep" if False else "medical_blue")
    for i in range(6):
        a=i*PI/3; b.cyl(1.8,0.22,(10.5*math.cos(a),-17+10.5*math.sin(a),0.72),segments=8,mat="emit_icu_mint")
    for x,y,h,m,m2 in [(-146,-39,12,"moss_mid","moss_light"),(-130,-45,10,"moss_light","moss_mid"),(131,-44,10,"moss_light","moss_mid"),(147,-39,12,"moss_mid","moss_light"),(-111,-35,8,"medical_mint","moss_light"),(112,-35,8,"medical_mint","moss_light")]:
        broadleaf(b,x,y,h,m,m2,trunk="walnut_dark",z=0.3,r=.9)
    return finish_horizon(b,item,col)

@scene("icu_s_foot_of_bed_rail")
def hz_icu_s(item, col):
    b=HB()
    ground(b,324,176,"concrete_wet")
    ridge(b,324,176,[(-132,28,47,55,34),(-65,35,58,48,36),(11,29,41,44,30),(85,36,61,51,35),(142,24,45,44,30)],14,"stone_cool","moss_mid",None,nx=15,ny=7,seed=30.2)
    water(b,304,118,"sea_mint",z=1.28,y=-21)
    # low-slung rehabilitation pavilions opening onto formal therapy gardens and a long footbridge
    for side in (-1,1):
        for k,(x,w,d,h) in enumerate([(58,37,15,8.5),(99,31,14,10.0),(131,24,14,9.0)]):
            xx=side*x; yy=-3-(k%2)*3
            b.cube((w,d,h),(xx,yy,0.5+h/2),mat="medical_ivory")
            b.cube((w+2,d+2,1.0),(xx,yy,0.5+h+0.5),mat="medical_mint")
            for j in range(2 if w<35 else 3):
                b.cube((w/(4 if w<35 else 5),0.34,h*0.55),(xx+(j-(1 if w<35 else 1))*w*0.31,yy-d/2-0.08,0.5+h*0.52),mat="monitor_glass")
            # slim stainless bed-rail colonnade
            for j in range(6):
                cx=xx-w*0.42+j*w*0.84/5
                b.cyl(0.42,h*0.94,(cx,yy-d/2-2.3,0.5+h*0.47),segments=6,mat="stainless")
            b.limb((xx-w*0.45,yy-d/2-2.3,0.5+h*0.96),(xx+w*0.45,yy-d/2-2.3,0.5+h*0.96),0.48,0.48,segments=6,mat="medical_blue")
    arch_bridge(b,0,-22,4.6,54,5.2,3.0,"medical_ivory","stainless")
    b.torus(38,0.33,(0,-22,9.0),(0,0,0),major=24,minor=3,mat="stainless") if False else None
    # therapy garden: clipped hedges, stately trees, flower beds and a central fountain
    for side in (-1,1):
        for k in range(5):
            b.cube((8.2,2.3,1.5),(side*(19+k*4.1),-40-(k%2)*1.6,0.95),mat="moss_mid")
            b.ico(1,(1.2,1.1,0.9),(side*(19+k*4.1),-40-(k%2)*1.6,1.94),mat="medical_mint" if k%2 else "fab_coral")
    b.cyl(6.4,0.8,(0,-36,0.9),segments=12,mat="medical_ivory")
    b.cyl(5.2,0.16,(0,-36,1.32),segments=12,mat="sea_mint")
    b.cyl(0.8,5.0,(0,-36,3.3),segments=8,mat="stainless",r2=0.45)
    b.ico(1,(1.25,1.18,1.25),(0,-36,5.8),mat="emit_icu_mint")
    for side in (-1,1):
        for k in range(4):
            x=side*(104+k*13.2); y=-37-(k%2)*4
            broadleaf(b,x,y,12+ (k%3)*2,"moss_mid","moss_light",trunk="walnut_dark",z=0.3,r=.9)
    for x in (-142,-127,127,143):
        b.cyl(0.45,4.5,(x,-47,2.6),segments=6,mat="stainless")
        b.ico(1,(1.15,1.1,1.35),(x,-47,5.1),mat="medical_mint")
    return finish_horizon(b,item,col)

@scene("icu_e_vitals_light_ring")
def hz_icu_e(item, col):
    b=HB()
    ground(b,324,176,"concrete_wet")
    ridge(b,324,176,[(-133,28,49,55,34),(-65,35,61,48,36),(12,29,42,44,30),(86,36,63,51,35),(142,24,46,44,30)],15,"stone_cool","medical_mint",None,nx=15,ny=7,seed=31.4)
    water(b,316,130,"sea_mint",z=1.3,y=-23)
    # domed sanatorium on a circular podium, crowned by a huge softly glowing mint halo
    b.cyl(37,4.0,(0,-5,2.3),segments=20,mat="medical_mint")
    b.cyl(31,19,(0,-5,13.8),segments=20,mat="medical_ivory")
    for i in range(20):
        a=i*2*PI/20
        b.cyl(0.85,17.5,(32.4*math.cos(a),-5+32.4*math.sin(a),14.2),segments=6,mat="stainless")
        if i%2==0: b.cube((5.0,0.4,7.2),(31.8*math.cos(a+0.157),-5+31.8*math.sin(a+0.157),13.7),(0,0,a),mat="monitor_glass")
    b.cyl(33.5,2.6,(0,-5,25.1),segments=20,mat="medical_mint")
    b.ico(1,(29.5,29.5,17.5),(0,-5,35.7),(0,0,rad(8)),mat="medical_ivory")
    b.cyl(4.2,8.0,(0,-5,55),segments=8,mat="stainless",r2=2.8)
    b.torus(37.0,2.1,(0,-9,54.0),(PI/3,0,0),major=24,minor=4,mat="medical_ivory")
    b.torus(35.3,0.82,(0,-9.8,54.0),(PI/3,0,0),major=24,minor=3,mat="emit_icu_mint")
    # wings, garden pavilions and glass conservatories flanking the sanctuary
    spec=[(-143,-8,18,10,16,"medical_ivory","medical_mint"),(-123,-6,14,9,24,"medical_mint","medical_ivory"),(-105,-9,13,9,18,"medical_ivory","medical_blue"),(105,-9,13,9,18,"medical_ivory","medical_blue"),(123,-6,14,9,24,"medical_mint","medical_ivory"),(143,-8,18,10,16,"medical_ivory","medical_mint")]
    city(b,spec,win="emit_icu_mint",strips=2)
    for side in (-1,1):
        b.cyl(11.5,8.5,(side*66,-25,4.6),segments=10,mat="medical_ivory",r2=9.8)
        b.ico(1,(11.6,11.6,7.5),(side*66,-25,11.3),mat="glass_deep" if False else "monitor_glass")
        for k in range(11):
            a=k*2*PI/11; b.limb((side*66+10.8*math.cos(a),-25+10.8*math.sin(a),8.9),(side*66+9.2*math.cos(a),-25+9.2*math.sin(a),13.9+2*math.sin(a*2)),0.22,0.17,segments=4,mat="medical_ivory")
    # round healing-garden pond with lily and stepping stones, surrounded by blossom trees
    b.cyl(23,0.2,(0,-46,1.38),segments=16,mat="sea_teal")
    b.torus(23,0.55,(0,-46,1.45),major=16,minor=3,mat="medical_mint")
    for i in range(9):
        a=i*0.71; rr=4+i*2.0
        b.cyl(1.55,0.24,(rr*math.cos(a),-46+rr*math.sin(a)*0.55,1.52),segments=8,mat="moss_light")
    for x in (-39,-32,32,39):
        b.cyl(0.52,6.0,(x,-43,3.2),segments=6,mat="stainless")
        b.ico(1,(2.3,2.0,1.6),(x,-43,7.0),mat="emit_icu_mint" if abs(x)<35 else "mist_pale")
    for x,y,h,m in [(-148,-41,13,"moss_mid"),(-136,-45,10,"moss_light"),(136,-45,10,"moss_light"),(148,-41,13,"moss_mid"),(-114,-39,9,"mist_pale"),(115,-39,9,"mist_pale")]:
        broadleaf(b,x,y,h,m,"medical_mint" if m=="moss_mid" else "mist_pale",trunk="walnut_dark",z=0.3,r=.9)
    return finish_horizon(b,item,col)

@scene("icu_w_curtain_track_fins")
def hz_icu_w(item, col):
    b=HB()
    ground(b,326,178,"concrete_wet")
    ridge(b,326,178,[(-131,27,57,55,35),(-67,34,74,47,36),(-4,21,43,36,29),(56,35,79,49,36),(123,30,59,47,34)],14,"stone_cool","mist_pale",57,nx=16,ny=8,rough=0.08,seed=32.6)
    water(b,320,114,"sea_mint",z=1.32,y=-52)
    # cascading mountain waterfall between the peaks, opaque pale ribbon and mist pool
    b.prism([(-5.5,-8.0),(5.5,-8.0),(4.2,-42.0),(7.2,-60),(-8.2,-60),(-4.0,-42.0)],0.8,mat="mist_pale",loc=(0,0,31),rot=(rad(-2),0,0)) if False else None
    ribbon(b,[(2,22),(5,6),(1,-8),(4,-24),(1,-40),(0,-54)],[3.2,4.0,4.8,4.4,5.8,8.0],"mist_pale",z=40.0)
    for j in range(3):
        ribbon(b,[(2+ j*0.3,22-j*2),(5+j*0.4,6),(1+j*0.3,-8),(4+j*0.3,-24),(1+j*0.3,-40),(0+j*0.8,-54)],[3.2,4.0,4.8,4.4,5.8,8.0],"seafoam" if j%2 else "offwhite",z=40.6-j*1.25)
    for x,y,rx,rz in [(0,-47,12,3.2),(-6,-49,8,2.4),(7,-48,9,2.6)]:
        b.ico(1,(rx,6,rz),(x,y,1.85),(rad(5),rad(-4),rad(18+j*9 if False else 12)),mat="offwhite")
    # hillside convalescent refuge: terraced ivory & glass wards stepping down the slope, linked by covered bridge
    for side in (-1,1):
        for k in range(4):
            x=side*(39+k*24); y=0+k*4.0; z=4+k*4.6; w=26-k*2.2
            b.cube((w,15,7.5),(x,y,z+3.75),mat="medical_ivory" if k%2 else "medical_mint")
            b.cube((w+2.2,16.4,1.0),(x,y,z+7.6),mat="medical_ivory")
            for j in range(4):
                b.cube((w*0.15,0.40,4.6),(x-w*0.30+j*w*0.20,y-7.6,z+3.9),mat="monitor_glass" if j%2 else "medical_blue")
            for j in range(5):
                cx=x-w*0.44+j*w*0.22
                b.cyl(0.39,8.2,(cx,y-10.2,z+4.0),segments=6,mat="stainless")
            b.limb((x-w*0.47,y-10.2,z+8.0),(x+w*0.47,y-10.2,z+8.0),0.46,0.46,segments=6,mat="medical_blue")
    b.bar((-110,3,30),(-38,0,23),3.1,2.3,"medical_ivory")
    b.bar((38,0,23),(110,3,30),3.1,2.3,"medical_ivory")
    for i in range(8):
        x=-105+i*6.6; b.cube((3.7,0.3,1.8),(x,1.95,26.0+i*0.48),mat="monitor_glass")
        x=105-i*6.6; b.cube((3.7,0.3,1.8),(x,1.95,26.0+i*0.48),mat="monitor_glass")
    # pleated privacy-screen curtain motifs as vast folded seafoam canopies along the near terrace
    for i in range(13):
        x=-115+i*19.2
        b.bar((x,-39,1.8),(x+5.3,-39,12.0+2.2*math.sin(i*1.1)),1.1,2.6,"curtain_seafoam" if i%2 else "curtain_shadow")
        b.cyl(0.52,14.0,(x,-39,8.0),segments=6,mat="stainless")
    for x,y,h,m,m2 in [(-149,-29,13,"moss_mid","moss_light"),(-124,-30,11,"moss_light","moss_mid"),(-101,-32,10,"moss_mid","moss_light"),(101,-32,10,"moss_mid","moss_light"),(124,-30,11,"moss_light","moss_mid"),(149,-29,13,"moss_mid","moss_light")]:
        pine(b,x,y,h,m if m=="moss_mid" else "moss_light",trunk="walnut_dark",rot=x)
    return finish_horizon(b,item,col)


# ===========================================================================
# 09 LVL_marina - Bensern dock: island beacon town, busy port, marina city, breakwater wilds.
# ===========================================================================

@scene("marina_n_fairway_light_post")
def hz_marina_n(item, col):
    b=HB()
    ground(b,324,176,"wet_concrete_blue")
    ridge(b,324,176,[(-132,28,44,55,34),(-65,36,56,48,36),(12,29,40,44,30),(86,36,58,51,35),(142,24,42,44,30)],13,"stone_blue","wet_teal",None,nx=15,ny=7,seed=33.1)
    water(b,321,140,"sea_teal",z=1.35,y=-23)
    # island harbour town rising to a fairway beacon hill
    rock(b,-13,-3,30,24,10,"teak_dark" if False else "stone_cool")
    rock(b,24,-5,22,18,7,"basalt_wet")
    lighthouse(b,-12,-3,49,z=8.2,bands=("offwhite","harbor_green","teal_band" if False else "harbor_red","offwhite"),lamp="emit_harbor_green")
    # crescent of colourful quay houses hugging the island shore
    for i,(x,h,wall,roof) in enumerate([(-49,7,"harbor_red","teak_dark"),(-40,9,"offwhite","harbor_red"),(-30,7.5,"teak_warm","enamel_teal"),(-20,10,"seafoam","terracotta"),(1,8,"harbor_green","teak_dark"),(11,11,"offwhite","harbor_red"),(21,8,"teak_warm","enamel_teal"),(32,9.5,"harbor_red","teak_dark"),(43,7,"offwhite","harbor_green"),(52,8.5,"teal_band" if False else "seafoam","terracotta")]):
        yy=-33+abs(i-4.5)*1.0; base=1.4-abs(i-4.5)*0.22
        house(b,x,yy,8.4,7.0,h+3.0,wall,roof,base=base)
        for dx in (-1.8,1.8): b.cube((1.25,0.3,1.45),(x+dx,yy-3.56,base+h*0.84),mat="amber_glass")
    # harbour office / clocktower and church spire
    tower(b,-67,-24,9.5,31,"offwhite","harbor_red",spire=6.0,stripes=2,stripe_mat="harbor_green",base=1.0)
    b.cyl(4.3,8.5,(-67,-24,37.6),segments=8,mat="offwhite",r2=3.2)
    b.ico(1,(4.6,4.6,10.5),(-67,-24,49.5),mat="harbor_green")
    # stone breakwater curling out to a red fairway beacon; two tiers of moored boats
    pts=[(71,-11),(87,-24),(108,-33),(131,-33),(149,-25)]
    for i in range(len(pts)-1):
        x1,y1=pts[i]; x2,y2=pts[i+1]
        b.bar((x1,y1,2.4),(x2,y2,2.4),8.0,4.2,"stone_cool")
        b.bar((x1,y1,4.9),(x2,y2,4.9),5.6,2.6,"granite_warm")
    for x,y,z in [(133,-33,7.0),(135,-30,7.0)]:
        b.cyl(2.2,6.5,(x,y,z+2.3),segments=8,mat="iron")
    b.cyl(2.7,5.0,(134,-31,15.5),segments=8,mat="harbor_red",r2=1.85)
    b.ico(1,(2.4,2.4,2.1),(134,-31,18.8),mat="emit_harbor_red")
    b.cyl(3.0,1.2,(134,-31,21.0),segments=8,mat="iron",r2=0.5)
    for x,y,L,yaw,heel,hm,sm in [(-85,-54,18,-14,0.0,"offwhite","harbor_red"),(-55,-61,13,18,0.04,"harbor_green","parchment"),(-28,-55,21,3,-0.04,"teak_warm","offwhite"),(12,-59,16,-21,0.04,"harbor_red","parchment"),(45,-56,20,12,-0.03,"offwhite","harbor_green"),(77,-61,12,24,0.02,"seafoam","offwhite"),(112,-56,17,-11,0.03,"harbor_red","ivory")]:
        sailboat(b,x,y,1.4,L,hm,sm,"teak_dark",yaw=yaw,heel=heel)
    for x,y,w,hh in [(-147,-34,17,7.5),(146,-44,15,6.5)]:
        rock(b,x,y,w,w*.82,hh,"stone_cool",z=0.8)
        pine(b,x,y,9,"needle_deep",trunk="teak_dark",rot=x,tiers=2)
    return finish_horizon(b,item,col)

@scene("marina_s_gangway_bumper")
def hz_marina_s(item, col):
    b=HB()
    ground(b,324,176,"wet_concrete_blue")
    ridge(b,324,176,[(-132,28,42,55,34),(-65,35,54,48,36),(11,28,37,44,30),(85,36,55,51,35),(142,24,40,44,30)],11,"stone_blue","concrete_wet",None,nx=15,ny=7,seed=34.3)
    water(b,321,134,"wet_teal",z=1.35,y=-23)
    # working port: container quay, warehouses, transit warehouse clock tower and four harbor cranes
    b.cube((306,6.0,4.2),(0,-37,2.4),mat="concrete_wet")
    b.cube((306,0.8,0.9),(0,-40.1,4.9),mat="rust")
    for i,(x,w,d,h,wall,roof) in enumerate([(-120,27,16,11,"teak_dark","enamel_teal"),(-88,23,15,13,"concrete_wet","harbor_red"),(-57,25,16,10,"teak_warm","rust"),(59,24,15,12,"concrete_wet","enamel_teal"),(89,25,16,11,"teak_dark","harbor_red"),(119,22,15,14,"teak_warm","enamel_teal")]):
        mid(b,x,12,w,d,h,wall,roof,base=0.4)
        for k in range(3): b.cube((w*0.11,0.36,h*0.45),(x-w*0.25+k*w*0.25,12-d/2-0.11,0.4+h*0.55),mat="amber_glass" if k%2 else "monitor_glass")
    for x,h,yaw in [(-96,42,0),(-34,46,12),(39,43,-8),(103,47,6)]:
        crane(b,x,-8,h,0.4,"harbor_red" if x in (-96,39) else "rust","iron",yaw)
    # tall port control tower with green fairway lamp and cargo ship moored at quay
    tower(b,0,20,11,38,"concrete_wet","enamel_teal",spire=0.0,stripes=3,stripe_mat="emit_harbor_green",base=0.4)
    b.cyl(9.0,6,(0,20,42),segments=12,mat="monitor_glass" if False else "glass_deep")
    b.cyl(10.3,1.5,(0,20,46.0),segments=12,mat="harbor_green",r2=8.2)
    b.limb((0,20,46.5),(0,20,55),0.5,0.32,segments=6,mat="steel")
    b.ico(1,(1.05,1.05,1.2),(0,20,55.1),mat="emit_harbor_green")
    # cargo vessel broadside: long hull, layered containers, bridge and funnel
    R=Matrix.Rotation(rad(18),3,"Z"); T=Vector((-8,-19,1.35))
    prof=[(-34,-5),(-27,-7),(27,-7),(37,0),(27,7),(-29,6)]
    top=[R@Vector((p[0],p[1],3.6))+T for p in prof]; bot=[R@Vector((p[0],p[1]*0.64,0.0))+T for p in prof]
    b.loft(top,bot,"harbor_red","rust","harbor_red")
    cols=["enamel_teal","harbor_red","rust","gym_mustard","galvanized"]
    for i in range(6):
        for j in range(3):
            if (i+j)%4==0: continue
            px=-22+i*6.7; b.cube((6.4,5.0,2.8),(px,-19+j*0.15,-3.8+j*3.25),(0,0,rad(18)),mat=cols[(i+j)%len(cols)])
    b.cube((8.5,8.2,10.5),(22,-15,8.7),(0,0,rad(18)),mat="offwhite")
    b.cube((5.4,8.6,3.6),(22.5,-15,11.4),(0,0,rad(18)),mat="monitor_glass")
    b.cyl(1.7,6.5,(25,-9,13),segments=8,mat="iron",r2=1.35)
    # weathered timber jetty with gangway bumper tyres
    b.bar((-68,-53,4.5),(37,-49,4.5),3.2,1.2,"teak_warm")
    for x in range(-64,39,12):
        b.cyl(0.9,6.0,(x,-51+(x%5)*0.5,2.8),segments=6,mat="teak_dark")
        b.torus(1.6,0.45,(x+4,-52+(x%5)*0.5,4.0),(PI/2,0,0),major=8,minor=3,mat="rubber")
    sailboat(b,66,-55,1.4,13,"harbor_green","parchment","teak_dark",yaw=-13)
    sailboat(b,100,-57,1.4,10,"offwhite","harbor_red","teak_dark",yaw=21,heel=.04)
    for x,y,h,leaf in [(-148,-43,10,"needle_pine"),(147,-42,10,"needle_deep")]:
        pine(b,x,y,h,leaf,trunk="teak_dark",rot=x,tiers=2)
    return finish_horizon(b,item,col)

@scene("marina_e_slipway_ring")
def hz_marina_e(item, col):
    b=HB()
    ground(b,324,176,"wet_concrete_blue")
    ridge(b,324,176,[(-132,28,47,55,34),(-65,36,59,48,36),(12,29,41,44,30),(86,36,62,51,35),(142,24,44,44,30)],14,"stone_blue","moss_mid",None,nx=15,ny=7,seed=35.2)
    water(b,320,137,"sea_teal",z=1.35,y=-23)
    # waterfront marina city: pastel hotels, boardwalk, a huge bronze slipway mooring ring sculpture
    spec=[(-144,-5,18,10,18,"seafoam","terracotta"),(-122,-3,15,9,28,"offwhite","enamel_teal"),(-100,-6,16,9,22,"teak_warm","harbor_red"),(-80,-4,13,9,34,"offwhite","harbor_green"),(80,-4,13,9,34,"offwhite","harbor_green"),(100,-6,16,9,22,"teak_warm","harbor_red"),(122,-3,15,9,28,"offwhite","enamel_teal"),(144,-5,18,10,18,"seafoam","terracotta")]
    city(b,spec,win="emit_court_lamp",strips=2,spire_k=0.06)
    # ring monument on a flared stone pedestal at the harbour head
    b.cyl(15.5,4.2,(0,-5,2.6),segments=14,mat="stone_cool")
    b.cyl(10.5,22,(0,-5,15.5),segments=10,mat="teak_dark",r2=7.2)
    b.cyl(12.0,2.1,(0,-5,27.5),segments=10,mat="harbor_green")
    for side in (-1,1): b.cyl(3.2,13,(side*13,-7,9),segments=8,mat="marble_dark",r2=2.4)
    b.torus(25.0,2.35,(0,-5,43.0),(PI/2,0,0),major=20,minor=4,mat="brass_aged")
    b.torus(25.0,0.75,(0,-8.2,43.0),(PI/2,0,0),major=20,minor=3,mat="harbor_green")
    b.cyl(6.8,3.2,(0,-5,68.0),segments=8,mat="harbor_red",r2=0.8) if False else None
    # big marina docks with finger pontoons and sailboats in three slips
    for row,(yy,x0) in enumerate([(-42,-105),(-51,-76),(-60,-38)]):
        b.bar((x0,yy,3.3),(x0+175,yy,3.3),3.2,0.72,"teak_warm")
        for x in range(x0,x0+176,11):
            b.cyl(0.72,6.5,(x,yy,2.4),segments=6,mat="teak_dark")
            b.bar((x+3,yy,2.5),(x+3,yy-10,2.5),0.6,0.72,"teak_warm")
    for x,y,L,yaw,heel,hm,sm in [(-88,-49,17,19,0.04,"offwhite","harbor_red"),(-66,-55,14,-14,-.04,"seafoam","parchment"),(-42,-46,20,10,0.03,"teak_warm","offwhite"),(-22,-52,13,24,0,"offwhite","enamel_teal"),(1,-48,18,-8,-.04,"harbor_red","ivory"),(23,-59,15,17,.04,"offwhite","harbor_green"),(48,-49,21,-15,-.03,"seafoam","parchment"),(72,-57,13,12,.03,"teak_warm","harbor_red"),(99,-47,17,-20,0,"offwhite","enamel_teal"),(126,-52,14,16,-.04,"harbor_green","ivory")]:
        sailboat(b,x,y,1.4,L,hm,sm,"teak_dark",yaw=yaw,heel=heel)
    for x,y,h,m,m2 in [(-148,-43,13,"moss_mid","moss_light"),(-132,-45,10,"moss_light","moss_mid"),(132,-45,10,"moss_mid","moss_light"),(148,-43,13,"moss_mid","moss_light")]:
        broadleaf(b,x,y,h,m,m2,trunk="teak_dark",z=0.3,r=.86)
    return finish_horizon(b,item,col)

@scene("marina_w_breakwater_fins")
def hz_marina_w(item, col):
    b=HB()
    ground(b,324,176,"wet_concrete_blue")
    ridge(b,324,176,[(-133,27,38,54,33),(-66,34,47,47,35),(10,25,32,43,29),(84,34,49,50,34),(142,23,37,43,29)],9,"stone_blue","wet_teal",None,nx=15,ny=7,seed=36.1)
    water(b,322,145,"sea_teal",z=1.35,y=-21)
    water(b,286,114,"wet_teal",z=1.32,y=-28)
    # outer archipelago: dramatic wet sea stacks, a long angled stone breakwater and remote lighthouse
    for x,y,w,d,h,top,lean in [(-139,-12,41,28,48,"bleached_granite",-0.06),(-111,-9,35,24,66,"granite_warm",0.07),(-82,-21,36,25,35,"bleached_granite",-0.05),(-53,-13,27,21,24,None,0.0),(91,-19,38,25,43,"granite_warm",0.05),(119,-10,45,28,72,"bleached_granite",-0.07),(146,-22,32,22,37,"granite_warm",0.06),(34,-24,23,19,17,None,0.0)]:
        stack(b,x,y,w,d,h,"basalt_wet" if top is None else "stone_cool",top,z=0.85,rot=(5,-8,22),lean=lean)
        if top:
            for j in range(2): b.ico(1,(w*0.29, d*0.27, h*0.085),(x+lean*h*0.15+(j*2-1)*w*0.19,y+2,h*0.25+j*h*0.04),(rad(6),rad((j*2-1)*13),rad(20+j*27)),mat="salt_crust" if j==0 else "moss_mid")
    pts=[(-71,-32),(-46,-41),(-13,-46),(24,-45),(60,-39),(86,-34)]
    for i in range(len(pts)-1):
        x1,y1=pts[i]; x2,y2=pts[i+1]
        b.bar((x1,y1,2.2),(x2,y2,2.2),11.0,4.5,"stone_cool")
        b.bar((x1,y1,4.9),(x2,y2,4.9),8.0,2.7,"granite_warm")
        b.bar((x1,y1+3.8,4.9),(x2,y2+3.8,3.3),2.2,0.85,"wet_teal")
    # remote beacon on the low middle islet with keeper hut and tiny mooring
    lighthouse(b,-38,-33,32,z=4.4,bands=("offwhite","harbor_red","offwhite"),lamp="emit_coast_lantern")
    house(b,-52,-30,10,6.8,4.2,"offwhite","harbor_red",base=2.0)
    for k in range(4):
        b.torus(1.8,0.52,(-38+k*1.5,-29.9,5.7),(PI/2,0,0),major=8,minor=3,mat="rubber") if k==0 else None
    for dx,dy,hh in [(-1,-1,-14),(-1,1,16),(1,-1,19),(1,1,15)]:
        b.limb((-38+dx*2.8,-33+dy*2.7,5.8),(-38+dx*5.9,-33+dy*5.9,5.8+hh),0.76,0.56,segments=5,mat="birch_pale")
    for x,y,L,yaw,heel,hm,sm in [(-99,-48,19,-14,0.05,"harbor_red","parchment"),(-70,-59,13,21,-.04,"offwhite","harbor_red"),(57,-59,17,14,.04,"harbor_green","ivory"),(104,-54,14,-19,-.03,"offwhite","harbor_green")]:
        sailboat(b,x,y,1.4,L,hm,sm,"teak_dark",yaw=yaw,heel=heel)
    for x,y,h,m,m2 in [(-150,-44,12,"moss_mid","moss_light"),(-134,-48,10,"moss_light","moss_mid"),(132,-47,11,"moss_mid","moss_light"),(149,-44,12,"moss_light","moss_mid")]:
        pine(b,x,y,h,"needle_deep",trunk="teak_dark",rot=x) if m=="moss_mid" else broadleaf(b,x,y,h,m,m2,trunk="teak_dark",z=0.3,r=.86)
    return finish_horizon(b,item,col)


# ===========================================================================
# 10 LVL_shatter - crystal ranges, fallen megastructure plain, refraction portal, splinter canyon.
# ===========================================================================

@scene("shatter_n_high_shard_spire")
def hz_shatter_n(item, col):
    b=HB(); ground(b,326,178,"obsidian")
    ridge(b,326,178,[(-133,28,74,54,34),(-71,36,105,47,35),(-12,29,62,35,29),(55,37,111,49,35),(124,32,86,48,34),(150,20,51,26,25)],18,"glass_deep","crystal_pale",71,nx=16,ny=8,rough=.13,seed=37.1)
    # giant upright crystal spire cluster at the front of the range: five main needles + satellites
    for deg,r,h,mat,tilt in [(-36,9.5,93,"glass_violet",-11),(-15,13.5,119,"glass_sky",-4),(5,16.5,141,"glass_aqua",3),(25,12.0,104,"glass_deep",9),(47,8.4,81,"glass_rose",14),(-55,5.0,48,"glass_sky",-18),(61,4.5,44,"glass_violet",19)]:
        a=rad(-90+deg); bx=16*math.cos(a); by=-31+8*math.sin(a); top=(bx+math.sin(rad(tilt))*h,by+3,h*math.cos(rad(tilt)))
        crystal(b,(bx,by,0.8),top,r,h if False else mat) if False else crystal(b,(bx,by,0.8),top,r,mat,seg=6)
        b.ico(1,(r*.48,r*.42,r*.24),(bx,by,1.15),(rad(4),rad(-5),a),mat="obsidian")
    for x,y,r,h,mat,lean in [(-71,-41,4.2,34,"glass_sky",-0.12),(-52,-38,3.1,22,"glass_violet",0.1),(51,-42,4.5,39,"glass_aqua",0.14),(67,-37,3.2,25,"glass_deep",-0.1),(-94,-45,2.5,17,"glass_rose",0.08),(93,-45,2.7,19,"glass_violet",-0.09)]:
        crystal(b,(x,y,0.6),(x+lean*h,y+2,h),r,mat)
    for i in range(19):
        x=-151+i*16.7; y=-50-(i%3)*4.1; r=1.2+(i%4)*0.7
        crystal(b,(x,y,0.5),(x+(i%3-1)*3.4,y+1.2,5.0+r*4.2),r,"crystal_pale" if i%3 else "glass_aqua")
    return finish_horizon(b,item,col)

@scene("shatter_s_fallen_glass_slab")
def hz_shatter_s(item, col):
    b=HB(); ground(b,326,178,"obsidian")
    ridge(b,326,178,[(-134,29,55,54,34),(-72,36,72,48,36),(-8,23,40,37,29),(55,36,76,50,35),(122,34,60,46,33),(149,22,42,29,27)],13,"glass_deep","glass_violet",58,nx=16,ny=8,rough=.11,seed=38.4)
    # fallen megastructure plain: colossal tilted slab districts, shear-broken floor plates and crystal rubble
    for x,y,w,d,h,yaw,roll,pitch,mat in [(-77,-5,86,49,7.8,14,11,-13,"glass_deep"),(-47,-29,54,29,4.3,-22,-15,8,"glass_sky"),(36,-3,94,54,8.6,-17,9,16,"glass_rose"),(78,-26,62,34,5.4,24,-12,-9,"glass_deep"),(-105,-34,35,22,3.0,-9,17,-14,"glass_violet"),(112,-40,41,23,3.6,12,15,10,"glass_aqua")]:
        b.cube((w,d,h),(x,y,6.0+abs(roll)*0.60),(rad(pitch),rad(roll),rad(yaw)),mat=mat)
        # exposed structural rib grid on the capsized deck surface
        for k in range(4):
            off=(k-1.5)*w*0.22
            b.cube((w*0.035,d*1.03,h*0.32),(x+off*math.cos(rad(yaw)),y+off*math.sin(rad(yaw)),6.5+abs(roll)*0.61),(rad(pitch),rad(roll),rad(yaw)),mat="obsidian")
    # collapsed arcology skeleton: leaning paired pylons and broken skybridges
    for x,y,h,lean,yaw,mat in [(-28,10,72,-9,4,"glass_violet"),(-9,13,91,10,-3,"glass_sky"),(12,12,64,-12,6,"glass_aqua"),(54,21,83,-8,-5,"glass_rose"),(68,24,55,11,7,"glass_deep"),(-91,15,58,12,-6,"glass_sky")]:
        b.bar((x,y,1),(x+math.sin(rad(lean))*h,y+2,h*math.cos(rad(lean))),7.8,yaw if False else 9.4,mat) if False else b.cube((7.8,9.4,h),(x+math.sin(rad(lean))*h*0.5,y,h*0.5),(rad(-lean*0.22),rad(-lean),rad(yaw)),mat=mat)
        for k in range(5):
            b.cube((8.2,9.8,h*0.035),(x+math.sin(rad(lean))*h*(0.12+k*0.16),y,h*(0.12+k*0.16)),(rad(-lean*0.22),rad(-lean),rad(yaw)),mat="obsidian")
    b.bar((-20,11,49),(4,12,56),7.0,4.6,"glass_deep")
    b.bar((8,12,46),(54,21,65),4.8,3.6,"glass_violet")
    b.bar((-94,15,36),(-30,10,52),4.6,3.4,"glass_sky")
    for i in range(34):
        x=-154+(i*37)%309; y=-49+(i*13)%27; sx=2.0+(i%5)*1.37; sz=1.4+(i%4)*1.55
        b.ico(1,(sx,sx*.76,sz),(x,y,0.35+sz*.65),(rad((i*7)%23-11),rad((i*5)%17-8),rad((i*29)%70)),mat=["glass_deep","glass_sky","glass_aqua","glass_violet","glass_rose","glass_deep","glass_deep","obsidian"][i%8])
    for i in range(13):
        x=-146+(i*47)%292; y=-54+(i*11)%18; h=7+(i%5)*3.2
        crystal(b,(x,y,0.6),(x+(i%3-1)*h*.22,y+2,h),1.1+(i%3)*0.55,"glass_aqua" if i%3==0 else ("glass_violet" if i%2 else "glass_sky"))
    return finish_horizon(b,item,col)

@scene("shatter_e_refraction_ring")
def hz_shatter_e(item, col):
    b=HB(); ground(b,326,178,"obsidian")
    ridge(b,326,178,[(-133,28,50,54,33),(-70,35,65,47,35),(0,26,42,40,30),(66,35,71,50,35),(129,32,57,46,33),(150,21,39,26,25)],13,"obsidian","glass_deep",56,nx=16,ny=8,rough=.11,seed=39.2)
    water(b,320,142,"glass_deep",z=1.35,y=-23)
    # monumental refraction portal: titanic segmented torus hovering over an obsidian plinth, spectral prism facets
    b.cyl(34,4.0,(0,-20,2.3),segments=20,mat="obsidian")
    b.cyl(27,6.0,(0,-20,7.2),segments=16,mat="glass_deep",r2=23)
    for i,(mat,ang) in enumerate([("emit_prism_rose",0),("emit_prism_amber",90),("emit_prism_aqua",180),("emit_prism_violet",270)]):
        b.torus(37.5,4.6,(0,-20,50),(PI/2,0,0),major=6,minor=4,arc=(rad(ang)+0.018,rad(ang+80)-0.018),mat=mat,cap=True)
    for ang in (0,90,180,270):
        a=rad(ang); b.ico(1,(4.8,5.2,4.2),(37.5*math.cos(a),-20,50+37.5*math.sin(a)),(0,-a,0),mat="obsidian")
    # prismatic rays as slender shards exploding from portal at diagonal axes
    for deg,R,mat in [(-22,47,"glass_rose"),(19,52,"glass_aqua"),(43,48,"glass_violet"),(66,51,"glass_sky"),(112,49,"glass_aqua"),(137,53,"glass_rose"),(159,47,"glass_violet"),(205,50,"glass_sky"),(228,48,"glass_aqua"),(252,52,"glass_rose"),(334,49,"glass_violet")]:
        a=rad(deg); x=R*math.cos(a); z=50+R*math.sin(a); L=17+(deg%5)*2.5
        crystal(b,(x,-20,z),(x+L*math.cos(a),-20,z+L*math.sin(a)),1.5+(deg%3)*0.46,mat,seg=4)
    # crystal causeway leading to the portal and tall flanking refraction spires
    for i in range(7):
        y=-8-i*5.4
        b.cube((13-i*0.6,4.6,1.1),(0,y,2.0-i*0.08),mat="monorail_gray" if False else "marble_dark")
        b.cube((2.0,0.52,0.45),(-3.4,y,2.7-i*0.08),mat="emit_prism_aqua" if i%2 else "emit_prism_rose")
        b.cube((2.0,0.52,0.45),(3.4,y,2.7-i*0.08),mat="emit_prism_amber" if i%2 else "emit_prism_violet")
    for side in (-1,1):
        for k in range(5):
            x=side*(51+k*16); y=-15+(k%2)*7; h=45+(k*17)%39; rr=3.5+(k%3)*0.8
            crystal(b,(x,y,0.8),(x+side*h*.18,y+2,h+4),rr,"glass_sky" if k%2 else "glass_violet",seg=5)
        crystal(b,(side*24,-38,0.8),(side*36,-30,31 if side>0 else 25),2.6,"glass_aqua" if side>0 else "glass_rose")
    for i in range(21):
        x=-152+(i*53)%305; y=-46+(i*19)%27; h=5+(i%4)*2.6
        crystal(b,(x,y,1.4),(x+(i%3-1)*h*.4,y,h+2.6),1.0+(i%3)*.48,"crystal_pale" if i%3==0 else "glass_aqua",seg=4)
    return finish_horizon(b,item,col)

@scene("shatter_w_angled_splinter_fins")
def hz_shatter_w(item, col):
    b=HB(); ground(b,328,180,"obsidian")
    ridge(b,328,180,[(-134,28,62,55,34),(-69,35,81,48,36),(-9,21,49,35,29),(51,35,87,50,36),(124,32,68,49,34),(151,20,45,25,24)],15,"obsidian","glass_violet",61,nx=16,ny=8,rough=.15,seed=40.3)
    # glass canyon: rows of colossal splinter fins leaning across one another on both walls
    def fin(x,y,w,h,thick,lean,yaw,mat):
        b.cube((w,thick,h),(x+math.sin(rad(lean))*h*.5,y,h*.5*.985),(0,rad(lean),rad(yaw)),mat=mat)
        # pale refractive edge along its sharpened tip
        b.cube((w*.18,thick*1.06,h*.96),(x+math.sin(rad(lean))*h*.51,y-0.01,h*.5*.985),(0,rad(lean),rad(yaw)),mat="crystal_pale" if mat in ("glass_violet","glass_deep") else "glass_sky")
    for side in (-1,1):
        for k in range(8):
            x=side*(22+k*16.6); y=-2+(k%3)*8; h=45+(k*29)%67; w=13+(k%4)*3.7; mat=["glass_violet","glass_aqua","glass_sky","glass_deep","glass_rose","glass_violet","glass_aqua","glass_sky"][(k+(0 if side>0 else 3))%8]
            fin(x,y,w,h,5.2+(k%3)*1.5,(-1 if (k%2==0) else 1)*side*(9+k%4*4),(-1 if side>0 else 1)*(12+(k%3)*5),mat)
    # low crystal teeth scattered across the floor and a shattered mirror-glass causeway
    for i in range(35):
        x=-154+(i*61)%311; y=-54+(i*17)%39; rr=1.4+(i%5)*0.9; h=8+(i%5)*3.9
        crystal(b,(x,y,0.6),(x+(i%3-1)*h*.37,y+(i%2)*2,h),rr,[ "glass_violet","glass_aqua","glass_sky","glass_deep","glass_rose","glass_sky","glass_aqua","glass_violet"][i%8],seg=5)
    for i in range(9):
        x=-119+i*29.7; y=-37-(i%3)*3.4
        b.slab([(-10,0),(9.5,-2.8),(12,2.1),(4,7.4),(-8.8,4.6)],0.55,mat="glass_deep" if i%2 else "glass_violet",loc=(x,y,1.42),rot=(0,rad(-2+i%3),rad(8+i*9)))
        b.limb((x-8,y,1.8),(x+10,y+2.0,3.0),0.36,0.14,segments=4,mat="crystal_pale")
    for x,y,h,r,m in [(-52,-42,29,5.7,"glass_rose"),(-30,-35,24,4.4,"glass_aqua"),(7,-43,33,6.0,"glass_violet"),(38,-39,26,4.8,"glass_sky"),(66,-45,35,6.3,"glass_deep"),(88,-37,22,4.0,"glass_rose")]:
        crystal(b,(x,y,0.7),(x+(x%3-1)*h*.25,y+3,h+5),r,m,seg=6)
    return finish_horizon(b,item,col)


# ===========================================================================
# 11 LVL_blank - the unplaced void: sparse, quiet monochrome landmarks at impossible scale.
# ===========================================================================

@scene("blank_n_faint_north_datum_pin")
def hz_blank_n(item, col):
    b=HB(); ground(b,332,184,"void_stone_dark")
    ridge(b,332,184,[(-136,29,52,56,34),(-69,36,64,48,36),(9,26,43,43,30),(83,36,68,52,36),(143,24,49,44,30)],12,"void_graphite","void_slate",None,nx=15,ny=7,rough=.055,seed=41.2)
    # plain of datum pins: a forest of slender graphite needles aligned north-south, various heights, one colossal central survey pin
    specs=[(-135,-19,5.4,69,"void_slate"),(-111,-39,4.2,47,"void_graphite"),(-91,-12,7.0,83,"void_slate"),(-71,-47,4.5,38,"void_pewter"),(-48,-21,8.0,96,"void_slate"),(-26,-44,4.9,55,"void_graphite"),(29,-36,5.1,62,"void_graphite"),(55,-15,8.6,102,"void_slate"),(82,-43,4.7,49,"void_pewter"),(104,-13,7.3,86,"void_slate"),(128,-39,5.8,64,"void_slate"),(147,-18,4.1,42,"void_graphite")]
    for x,y,w,h,mat in specs:
        b.cube((w,w*0.86,h*0.965),(x,y,h*.965/2),(rad(-3.5),rad((x%7-3)*0.82),rad(x%19)),mat=mat)
        b.ico(1,(w*.42,w*.40,h*.024),(x+(x%7-3)*h*.004,y,h*.967),(rad(3),rad((x%5-2)*2),rad(20)),mat="emit_void_lavender" if h>80 else "void_pewter")
        b.cube((w*1.55,w*1.42,0.8),(x,y,0.42),mat="void_graphite")
    # colossal cental datum pin and its hollow pewter collar
    b.cyl(17,3.0,(0,-20,2.0),segments=8,mat="void_graphite")
    b.cyl(12.8,5.2,(0,-20,6.1),segments=8,mat="void_slate",r2=10.6)
    b.cyl(6.7,146,(0,-20,79.5),segments=8,mat="void_graphite",r2=4.1)
    b.torus(14.0,2.8,(0,-20,30.0),major=16,minor=4,mat="void_pewter")
    b.torus(9.7,1.6,(0,-20,82.0),major=14,minor=3,mat="void_slate")
    b.cyl(6.2,5.0,(0,-20,153.0),segments=8,mat="void_pewter",r2=4.8)
    b.ico(1,(7.8,7.8,12.0),(0,-20,166.5),(rad(4),rad(8),rad(18)),mat="emit_void_lavender")
    # rows of tiny reference stakes on the plain
    for i in range(26):
        x=-158+(i*43)%315; y=-51+(i*17)%39; h=3.2+(i%5)*1.35
        b.cyl(0.42,h,(x,y,h/2),segments=5,mat="void_slate" if i%3 else "void_pewter")
        if i%4==0: b.ico(1,(0.55,0.55,0.65),(x,y,h+0.25),mat="emit_void_lavender")
    return finish_horizon(b,item,col)

@scene("blank_s_south_baseline_block")
def hz_blank_s(item, col):
    b=HB(); ground(b,334,186,"void_stone_dark")
    ridge(b,334,186,[(-137,28,38,56,34),(-69,35,48,48,35),(10,24,30,44,30),(85,36,51,52,36),(144,24,40,44,30)],9,"void_graphite","void_slate",None,nx=15,ny=7,rough=.04,seed=42.5)
    # colossal stepped baseline plinth: a terraced monolith plateau with datum markings reading like a ruler
    tiers=[(252,112,0,2.4,"void_slate"),(229,93,2.4,3.0,"void_stone_mid"),(203,77,5.4,3.4,"void_stone_dark"),(176,61,8.8,3.8,"void_stone_mid"),(144,47,12.6,4.2,"void_slate"),(108,34,16.8,4.6,"void_graphite")]
    for w,d,z,hh,mat in tiers:
        b.cube((w,d,hh+0.8),(0,-8,z+hh/2),mat=mat)
    # central baseline block tower and calibrated slots on the steps
    b.cube((44,27,62),(0,-5,52),(0,0,0),mat="void_slate")
    b.cube((36,22,5.2),(0,-5,86),mat="void_stone_dark")
    b.cube((27,16,4.0),(0,-5,90.6),mat="void_stone_mid")
    b.cube((16.5,.5,2.0),(0,-18.62,62),mat="void_graphite")
    for i in range(15):
        x=-98+i*14.0; h=10.0 if i==7 else (5.3 if i%5==0 else 3.4); z0=17.0 if abs(x)<54 else (13.0 if abs(x)<72 else (9.2 if abs(x)<88 else 0.2))
        if abs(x)<54: z0=17.0
        elif abs(x)<72: z0=13.0
        elif abs(x)<88: z0=9.2
        else: z0=0.2
        b.cube((3.2,1.4,h),(x,-22.0 if abs(x)<54 else (-38.5 if abs(x)<72 else (-49.5 if abs(x)<88 else 0)),z0+h/2),mat="void_graphite")
    # flanking satellite calibration blocks stepping into the plain
    for side in (-1,1):
        for k,(x,y,w,h,mat) in enumerate([(94,-14,19,17,"void_stone_mid"),(113,-22,15,11,"void_stone_dark"),(133,-13,24,26,"void_slate"),(146,-29,12,8,"void_pewter"),(78,-42,10,5.5,"void_stone_mid")]):
            xx=side*x
            b.cube((w,w*0.72,h),(xx,y,h/2+0.3),(0,0,rad(side*(k*3-4))),mat=mat)
            b.cube((w*.52,.35,0.55),(xx,y-w*.36-0.15,h*.62),mat="void_graphite")
        for k in range(4):
            x=side*(61+k*9.4); b.cube((4.8,1.2,1.6),(x,-36-(k%2)*1.5,17.0+0.8),mat="void_graphite") if False else None
    for i in range(16):
        x=-155+(i*59)%314; y=-52+(i*23)%27; h=2.2+(i%4)*1.45
        b.cube((1.6,1.4,h),(x,y,h/2+0.25),(0,0,rad(i*11)),mat="void_graphite" if i%2 else "void_pewter")
    return finish_horizon(b,item,col)

@scene("blank_e_east_hairline_ring")
def hz_blank_e(item, col):
    b=HB(); ground(b,334,186,"void_stone_dark")
    ridge(b,334,186,[(-137,28,43,56,34),(-70,35,55,48,36),(8,26,35,44,30),(81,35,58,52,36),(144,24,45,44,30)],11,"void_graphite","void_slate",None,nx=15,ny=7,rough=.035,seed=43.1)
    water(b,330,151,"marble_dark",z=1.35,y=-24)
    # impossible hairline ring floating over a mirror-dark datum lake, on a needle pedestal
    b.cyl(33,4.0,(0,-18,2.3),segments=20,mat="void_slate")
    b.cyl(25,3.4,(0,-18,5.8),segments=16,mat="void_pewter",r2=21)
    b.cyl(8.5,22,(0,-18,18.5),segments=10,mat="void_graphite",r2=5.0)
    b.torus(13.8,2.1,(0,-18,31.0),major=16,minor=4,mat="void_pewter")
    b.torus(64.0,2.1,(0,-18,66.0),(PI/2,0,0),major=32,minor=4,mat="emit_void_hairline")
    b.torus(63.0,0.82,(0,-18,66.0),(PI/2,0,0),major=32,minor=3,mat="void_pewter")
    b.cyl(2.2,5.5,(0,-18,36.0),segments=8,mat="void_pewter",r2=1.2)
    # sparse needle pylons frame the ring in pairs, datum shards cast on water
    for side in (-1,1):
        for k,(x,h,w) in enumerate([(34,59,4.1),(73,87,5.3),(112,68,4.5),(146,49,3.4)]):
            xx=side*x; y=-17+(k%2)*10
            b.cyl(w,h,(xx,y,0.8+h/2),segments=7,mat="void_graphite",r2=w*.42)
            b.cyl(w*1.7,2.3,(xx,y,1.7),segments=8,mat="void_slate",r2=w*1.3)
            b.torus(w*1.55,0.52,(xx,y,18+k*9),major=12,minor=3,mat="void_pewter")
            b.ico(1,(w*.49,w*.46,w*.78),(xx,y,h+0.8+w*.1),mat="emit_void_hairline" if k==1 else "emit_void_lavender")
            b.cube((w*.32,w*.45,h*.96),(xx+w*.1,y+10,0.8+h*.48),(0,rad(side*3.5),0),mat="glass_sky" if False else "void_slate")
    for i in range(17):
        x=-155+(i*61)%312; y=-49+(i*23)%24
        b.cyl(0.32+(i%3)*0.22,2.0+(i%4)*1.1,(x,y,1.5),segments=5,mat="void_pewter" if i%3 else "void_graphite")
    return finish_horizon(b,item,col)

@scene("blank_w_west_mute_fins")
def hz_blank_w(item, col):
    b=HB(); ground(b,334,186,"void_stone_dark")
    ridge(b,334,186,[(-137,28,48,56,34),(-71,35,60,48,36),(7,26,39,44,30),(80,35,62,52,36),(143,24,48,44,30)],11,"void_graphite","void_slate",None,nx=15,ny=7,rough=.035,seed=44.2)
    water(b,290,104,"marble_dark",z=1.3,y=-24)
    # basin of giant sound-mute acoustic fins: 22 tapering blades in six quiet staggered ranks, desaturated sage/mist/mauve/slate
    mats=["void_slate","void_fin_sage","void_fin_mist","void_fin_mauve","void_fin_sage","void_slate"]
    for side in (-1,1):
        for row in range(3):
            for k in range(4):
                x=side*(28+row*35+k*15.2); y=-8-row*15-(k%2)*8; h=58+(row*19+k*23)%57; w=17+(k%3)*4.2+(2-row)*2.4; shift=side*(5.5+row*2.0+k%3*2)
                mat=mats[(row*4+k+(0 if side>0 else 2))%len(mats)]
                # tapered blade: wide rooted base, leaning apex, thick dimpled acoustic flank
                pts=[(-w/2,0),(w/2,0),(w*.27+shift,h*.62),(w*.15+shift,h),(-w*.14+shift,h),(-w*.25+shift,h*.56)]
                b.prism(pts,4.4+(row%2)*1.4,mat=mat,loc=(x,y,0.3))
                b.cube((w*.24,4.9+(row%2)*1.4,h*.035),(x+shift*.44,y,h*.38),(0,rad(side*4.2),0),mat="void_pewter" if (k+row)%3==0 else "void_slate")
                # root shoe and pale top bevel
                b.cube((w*1.23,6.7+(row%2)*1.4,1.25),(x,y,0.82),mat="void_graphite")
                b.cube((w*.12,4.7+(row%2)*1.4,h*.022),(x+shift*.94,y,h*.985),(0,rad(side*4.2),0),mat="void_pewter" if mat!="void_slate" else "void_fin_mist")
    # single central mute blade on a circular plinth, tallest landmark, faint lavender apex
    b.cyl(22,3.4,(0,-16,2.1),segments=16,mat="void_slate")
    b.cyl(15.5,3.0,(0,-16,5.3),segments=12,mat="void_graphite",r2=12.6)
    pts=[(-16.5,0),(16.5,0),(9.3,43),(2.3,78),(-5.7,78),(-10.4,39)]
    b.prism(pts,7.8,mat="void_fin_mist",loc=(0,-16,6.8))
    b.prism([(-6.2,0),(6.2,0),(1.3,70),(-2.0,70)],0.65,mat="void_slate",loc=(-1.8,-20.25,7.4))
    b.ico(1,(1.45,1.6,2.25),(0,-16,86.6),mat="emit_void_lavender")
    # reeds of slate / pewter datum sticks along the mirror basin
    for i in range(22):
        x=-156+(i*53)%313; y=-48+(i*19)%25; h=3.4+(i%5)*1.55
        b.limb((x,y,1.4),(x+(i%3-1)*1.4,y+1,h+2.6),0.42,0.19,segments=4,mat="void_pewter" if i%4==0 else "void_slate")
    return finish_horizon(b,item,col)


# HORIZON_BUILDERS


def generate():
    os.makedirs(FBX_DIR, exist_ok=True)
    with open(MANIFEST_PATH, "r", encoding="utf-8") as fh:
        manifest = json.load(fh)
    if len(manifest) != 44:
        raise RuntimeError("Horizon manifest must contain 44 items")
    missing = [i["ldd_anchor_id"] for i in manifest if i["ldd_anchor_id"] not in BUILDERS]
    if missing:
        raise RuntimeError("Missing horizon builders: %s" % missing)
    previous_scene = bpy.context.window.scene if bpy.context.window is not None else None
    old = bpy.data.scenes.get(SCENE_NAME)
    if old is not None:
        for obj in list(old.objects):
            bpy.data.objects.remove(obj, do_unlink=True)
        bpy.data.scenes.remove(old)
    master = bpy.data.collections.get(ROOT_COLLECTION)
    if master is not None and master.users == 0:
        bpy.data.collections.remove(master)
    for it in manifest:
        mesh = bpy.data.meshes.get(it["asset"])
        if mesh is not None and mesh.users == 0:
            bpy.data.meshes.remove(mesh)
    scene_ = bpy.data.scenes.new(SCENE_NAME)
    bpy.context.window.scene = scene_
    scene_.unit_settings.system = "METRIC"
    scene_.unit_settings.scale_length = 1.0
    scene_.unit_settings.length_unit = "METERS"
    scene_.render.fps = 30
    root = bpy.data.collections.new(ROOT_COLLECTION)
    scene_.collection.children.link(root)
    cols = {}
    for it in manifest:
        lvl = it["ldd_level"]
        if lvl not in cols:
            col = bpy.data.collections.new(lvl + "_HORIZONS")
            root.children.link(col)
            cols[lvl] = col
    objs = []
    for it in manifest:
        objs.append(BUILDERS[it["ldd_anchor_id"]](it, cols[it["ldd_level"]]))
    bpy.context.view_layer.update()
    report = {"schema": "ldd.eleven_worlds_horizons.report.v1", "generated_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
              "blender": bpy.app.version_string, "scene": SCENE_NAME, "blend": BLEND_PATH, "fbx_dir": FBX_DIR, "props": []}
    for it, obj in zip(manifest, objs):
        mesh = obj.data
        mesh.calc_loop_triangles()
        xs = [v.co.x for v in mesh.vertices]
        ys = [v.co.y for v in mesh.vertices]
        zs = [v.co.z for v in mesh.vertices]
        emissive = []
        for mat in mesh.materials:
            bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
            strength = float(bsdf.inputs["Emission Strength"].default_value)
            if strength > 0.0:
                emissive.append({"material": mat.name, "strength": round(strength, 4)})
        report["props"].append({
            "index": it["index"], "asset": obj.name, "ldd_level": it["ldd_level"], "ldd_level_short": it["ldd_level_short"],
            "ldd_cardinal": it["ldd_cardinal"], "ldd_bearing_deg": it["ldd_bearing_deg"], "ldd_anchor_id": it["ldd_anchor_id"],
            "ldd_motif": it["ldd_motif"], "description": it["description"], "vertices": len(mesh.vertices), "triangles": len(mesh.loop_triangles),
            "flat_shaded": not any(p.use_smooth for p in mesh.polygons), "material_slots": len(mesh.materials),
            "materials": [m.name for m in mesh.materials], "emissive_materials": emissive,
            "max_emission_strength": max([e["strength"] for e in emissive], default=0.0),
            "bounds_min_m": [round(min(xs), 3), round(min(ys), 3), round(min(zs), 3)],
            "bounds_max_m": [round(max(xs), 3), round(max(ys), 3), round(max(zs), 3)],
            "size_m": [round(max(xs) - min(xs), 3), round(max(ys) - min(ys), 3), round(max(zs) - min(zs), 3)],
        })
    total_tris = sum(p["triangles"] for p in report["props"])
    # Arrange the gallery 4 columns (N,S,E,W) x 11 level rows, scaled spacing for ~200 m assets.
    for idx, obj in enumerate(objs):
        row, colidx = divmod(idx, 4)
        obj.location = ((colidx - 1.5) * 260.0, (5.0 - row) * 320.0, 0.0)
    for other in bpy.context.view_layer.objects:
        other.select_set(False)
    objs[0].select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.context.view_layer.update()
    for obj, entry in zip(objs, report["props"]):
        obj.location = (0.0, 0.0, 0.0)
        for other in bpy.context.view_layer.objects:
            other.select_set(False)
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        bpy.context.view_layer.update()
        fbx_path = os.path.join(FBX_DIR, obj.name + ".fbx")
        bpy.ops.export_scene.fbx(filepath=fbx_path, use_selection=True, object_types={"MESH"}, axis_forward="-Z", axis_up="Y",
                                 apply_unit_scale=True, apply_scale_options="FBX_SCALE_ALL", bake_space_transform=False, global_scale=1.0,
                                 use_mesh_modifiers=True, mesh_smooth_type="FACE", use_tspace=False, use_custom_props=True,
                                 add_leaf_bones=False, bake_anim=False, path_mode="AUTO", embed_textures=False)
        entry["fbx"] = fbx_path
        entry["fbx_bytes"] = os.path.getsize(fbx_path)
    for idx, obj in enumerate(objs):
        row, colidx = divmod(idx, 4)
        obj.location = ((colidx - 1.5) * 260.0, (5.0 - row) * 320.0, 0.0)
    bpy.context.view_layer.update()
    report["totals"] = {"horizons": len(report["props"]), "triangles": total_tris, "fbx_files": len(report["props"]),
                        "min_triangles": min(p["triangles"] for p in report["props"]), "max_triangles": max(p["triangles"] for p in report["props"]),
                        "all_flat_shaded": all(p["flat_shaded"] for p in report["props"]),
                        "max_emission_strength": max(p["max_emission_strength"] for p in report["props"]),
                        "unique_materials": len({m for p in report["props"] for m in p["materials"]})}
    if os.path.exists(BLEND_PATH):
        os.remove(BLEND_PATH)
    bpy.data.libraries.write(BLEND_PATH, {scene_}, path_remap="NONE", fake_user=False, compress=True)
    report["blend_bytes"] = os.path.getsize(BLEND_PATH)
    with open(REPORT_PATH, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(report, fh, indent=2, ensure_ascii=False)
        fh.write("\n")
    if previous_scene is not None and previous_scene != scene_ and previous_scene.name in bpy.data.scenes:
        try:
            bpy.context.window.scene = previous_scene
        except Exception:
            pass
    print("ELEVEN_WORLDS_HORIZONS_OK", len(objs), "horizons", total_tris, "tris")
    return report


if __name__ == "__main__":
    generate()
