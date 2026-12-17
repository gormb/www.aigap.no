# EinsteinHatTiler — Basic Shader & Pipeline Specification

> **Terminology (following Smith, Myers, Kaplan & Goodman-Strauss, “An aperiodic monotile”, arXiv:2303.10798):**
> - **Level -1 — Kite:** the underlying kite decomposition of the hat (implementation convention used in this document).
> - **Level 0 — Hat:** the 13-sided hat polykite.
> - **Level 1 — Metatile:** one of the four clusters of hats: **H** (4 hats), **T** (1 hat), **P** (2 hats), **F** (2 hats).
> - **Level 2 and above — Supertile:** an **n-supertile** is the node at hierarchy level \(n+1\), with \(n \ge 1\). A **1-supertile** (level 2) is a substitution cluster of metatiles; a **2-supertile** (level 3) is a cluster of 1-supertiles; and so on. This is the paper’s “level-\(n\) supertile”.
>
> “Metahat”/“meta-hat”, “meta-metahat”/“meta-meta-hat”, and “m\(_n\)Hat” are not used: **metatile** is reserved for level 1 and **supertile** for levels 2 and above.

## Overview

`EinsteinHatTiler` renders aperiodic Einstein hat monotilings in **Unreal Engine** targeting **WebAssembly (Wasm)** with a single master material and per-instance custom data. Instead of compiling 24 material permutations or pre-baking 24× texture sets, the shader reads a compact per-instance state (`variant` `0..23`, fill/section IDs, and flags) and applies shared textures, procedural fills, or baked masks cleanly.

---

## Design Goals

* **Minimal shader permutations:** One master material drives all 24 variants (12 rotations in $30^\circ$ steps $\times$ 2 mirror states) and shared fill types.
* **No per-pixel edge loops:** Pre-bake hat silhouettes, kite masks, or SDFs into textures/masks rather than evaluating 13 edges per pixel in HLSL/material graphs.
* **Decoupled geometry and fill:** Keep 24-variant orientation/chirality separate from surface fills (textures, noise/patterns, or programmatically generated maps) so memory and Wasm/pak sizes stay small.
* **LOD-friendly:** Pair with screen-size/LOD gating in C++/Wasm so distant or sub-pixel clusters do not over-expand or waste fragment cycles.

---

## Per-Instance Shader Inputs

Pass compact per-instance data via **Custom Primitive Data** (or packed `uint32` / float slots) into the material:

| Input Field | Bit / Slot Layout | Purpose in Shader |
| :--- | :--- | :--- |
| `VariantIndex` | `0..23` (`rot_step = v % 12`, `is_mirrored = v >= 12`) | Selects $30^\circ \times \text{rot\_step}$ rotation and reflection state |
| `FillSectionId` | `uint8` / float slot | Selects grass chunk, pattern variation, or atlas cell at the hat/tile level |
| `RegionOrBorderId` | `uint8` / float slot | Indexes map contours, biome tint, or regional border rules |
| `FlagsAndLod` | `uint8` / float slot | Toggles border highlights, mirror tint, or simplified far-LOD shading |

---

## Basic Material / Shader Logic (Conceptual HLSL / Node Flow)

1. **Unpack Variant (`0..23`):**
   * Derive `k = VariantIndex % 12` (angle $= 30^\circ \cdot k$) and `bMirrored = (VariantIndex >= 12)`.
   * Apply reflection cleanly (matching UV/winding rules) and rotate local/kite UVs or offsets using precomputed $\cos(30^\circ k)$ and $\sin(30^\circ k)$:

     $$u' = u \cos(30^\circ k) - v \sin(30^\circ k)$$

     $$v' = u \sin(30^\circ k) + v \cos(30^\circ k)$$

2. **Sample Shared Masks & Fills:**
   * Sample a shared hat SDF / kite ID mask (or tileable fill texture/atlas) indexed by `FillSectionId` / `RegionOrBorderId`.
   * Keep branch divergence low—prefer uniform/per-instance parameters and simple math (`fwidth` / `ddx` / `ddy` for anti-aliased edge/border lines when needed).
3. **Output Base Color, Roughness, and Mask:**
   * Combine the chosen fill with optional border or chirality tinting, keeping instruction and register counts lean for smooth Wasm/web execution.

---

## HLSL Snippet Placeholder (Custom Node / Shader Reference)

```hlsl
// Placeholder: adapt inputs/outputs to your Unreal Material Custom node or HLSL include
float2 Rotate30Step(float2 uv, int step30)
{
    float angle = radians(30.0f * (float)step30);
    float c = cos(angle);
    float s = sin(angle);
    return float2(uv.x * c - uv.y * s, uv.x * s + uv.y * c);
}

// TODO: Wire VariantIndex (0..23), FillSectionId, RegionId, and UV/SDF inputs
```

---

## 3D Extension: Z-Plane Rotation, Elevation & Bending Inside Metatiles and Supertiles

To extend the 2D monotiling into a **3D story** without breaking aperiodic tessellation or inflating Wasm memory, keep the planar $(X, Y)$ tiling and $30^\circ$ yaw (`Z`-axis) rotation + mirror sign logic as the spatial ground truth, and introduce vertical variation along $Z$:

* **30° Rotation in the Z-Plane (Yaw):** All 24 states (`12` steps of $30^\circ$ around $Z$ $\times$ `2` mirror states) remain valid for 3D prisms, beveled hats, and height-mapped tiles because the $(X, Y)$ footprint stays aligned to the $30^\circ$ lattice.
* **Bending / Elevation Inside Hats, Sub-Clusters, Metatiles & Supertiles:**
  * **Hat & internal kite/sub-cluster level:** Apply local $Z$ offsets, crowns, or slopes across constituent kites/sub-parts while keeping shared edges consistent where continuity is desired.
  * **Metatile / n-supertile level:** Evaluate a smooth elevation curve, mound, or terrace profile across a metatile's or supertile's local $(X, Y)$ span (or from a shared world-space heightfield) so entire grassy sections rise or bend coherently. Metatiles are the level-1 H/T/P/F clusters of hats; n-supertiles are the higher-level clusters (level $n+1$) built recursively from lower-level nodes, starting with metatiles for $n=1$.
* **Vertical Skirts / Extrusions vs. "Extra Hats":** Rather than squeezing new hats into raised zones (which risks overlap or broken substitution rules), extrude vertical walls/skirts down to a base datum (`BaseZ`) for stepped terraces, or use smooth height functions across adjacent tiles for continuous turf bends.

---

## Plans to Extend Further

* `[PLACEHOLDER: Define multi-level metatile and supertile (H, T, P, F) 3D height/bend rules and depth caps]`
* `[PLACEHOLDER: Plan dynamic grass/foliage placement, wind sway, or decal projection over raised metatile and supertile sections]`
* `[PLACEHOLDER: Plan border/seam handling between adjacent metatiles and supertiles with different elevation profiles]`
* `[PLACEHOLDER: Plan runtime streaming / chunked generation for large worlds in Wasm]`

---

## Possibilities & Believed Limitations

### Possibilities
* **Coherent 3D Landforms & Architecture:** Smooth heightfields create rolling grassy mounds across metatiles and supertiles, while discrete $Z$ steps/skirts create terraced ruins, mesas, or modular 3D blocks from one shared mesh family.
* **Compact Hierarchical Encoding:** Combining 2-bit corner alphabets, substitution grammar IDs, and 24-variant transforms keeps memory small even when scaling up to higher supertile levels.
* **Unified Rendering Path:** Reusing one master material and instanced static meshes avoids 24× asset/shader duplication across both flat and 3D-extruded modes.

### Believed Limitations
* **Hard Cliff Stitching Complexity:** Sharp elevation jumps between neighboring hats, metatiles, or supertiles create stepped walls or require non-trivial boundary stitching if you try to force a single continuous bent surface across mismatched heights.
* **3D Mirror Winding Order:** Reflecting across an axis in 3D can flip triangle winding or normals; mirrored variants need outward-consistent normals or two-sided/winding-aware handling.
* **Wasm & Browser Constraints:** High triangle counts from tall extruded skirts, dense 3D meshes, or heavy per-pixel shader math can pressure Wasm linear memory and frame budgets—requiring LOD gating and lean shaders.

---

## Unreal Configuration & Instance Attributes

Configure the Unreal actor/component and material to pass compact per-instance attributes cleanly without per-tile object bloat:

* **Instanced Mesh Setup:** Use `UInstancedStaticMeshComponent` (or `UHierarchicalInstancedStaticMeshComponent` where appropriate) with `NumCustomDataFloats` configured to match your shader slots.
* **Recommended Custom Data / Packed Attributes:**
  * `CustomData[0]` (`VariantIndex` `0..23` or packed `uint32` decoded in material/HLSL)
  * `CustomData[1]` (`FillSectionId` / grass or pattern index)
  * `CustomData[2]` (`RegionOrBorderId` / biome or contour index)
  * `CustomData[3]` (`ZOffset` / `BendWeight` / `HeightScale` / `FlagsAndLod`)
* **Material Parameter & Attribute Wiring:**
  * Read `PerInstanceCustomData` (or vertex/instance attributes) in the master material.
  * Apply $30^\circ$ Z-rotation and mirror handling before sampling masks/textures or applying vertical offset/bend logic.
  * `[PLACEHOLDER: Specify exact CustomData index map, precision/packing format, and material function names]`

---

## Workflows: Unreal Engine & Blender (Manual & via MCP)

### Unreal Engine — Manual Workflow
1. Create or import the base hat static mesh (2D hat or 3D extruded/beveled hat) and assign the master material.
2. Place/configure the `EinsteinHatTiler` actor in the level, set hierarchy depth (how many metatile/supertile levels to generate), `VariantIndex` (`0..23`), fill/region IDs, and `Z`/bend parameters, and verify LOD switching.
3. `[PLACEHOLDER: Add project-specific Unreal editor steps, data assets, or world partition/level notes]`

### Unreal Engine — MCP (Model Context Protocol) Workflow
* Use Unreal MCP tools to inspect/spawn `EinsteinHatTiler` actors, set `UInstancedStaticMeshComponent` custom data values, adjust LOD/generation parameters, and query scene/profiling state programmatically.
* `[PLACEHOLDER: List exact Unreal MCP tool names, expected JSON payloads, and automated verification checks]`

### Blender — Manual Workflow
1. Author or inspect the canonical hat / kite / 3D extruded hat mesh and test $30^\circ$ Z-axis rotations and mirror states in edit/object mode (verifying face normals and UVs).
2. Prototype metatile/supertile bending and terracing, or export clean reference meshes/masks for Unreal.
3. `[PLACEHOLDER: Add Blender scale/unit conventions, axis conventions, and export settings for Unreal]`

### Blender — MCP Workflow
* Use Blender MCP tools to automate hat/kite mesh generation, verify $30^\circ$ rotational symmetry and normal orientation, batch-generate test metatile and supertile bend variants, and export assets to the Unreal pipeline.
* `[PLACEHOLDER: List exact Blender MCP tool calls, scripting hooks, and round-trip export steps to Unreal]`

---

## Use Cases & Placeholders

### LOD (Level of Detail)
* **Close / Near View:** `[PLACEHOLDER: Define full leaf-hat rendering, crisp borders, and high-detail fills]`
* **Mid-Range / Metatile and Supertile Clusters:** `[PLACEHOLDER: Define metatile/supertile grouping rules and when sub-hat detail simplifies]`
* **Far / Zoomed-Out View:** `[PLACEHOLDER: Define coarse proxies, chunk bounds, or LOD switch distances for Wasm]`

### Procedural Generation
* **Substitution & Supertile Expansion:** `[PLACEHOLDER: Reference C++/Wasm generator rules, H/T/P/F metatile and supertile type IDs, and expansion depth limits]`
* **Programmatic Maps & Borders:** `[PLACEHOLDER: Describe heightmaps, region ID maps, or contour generation feeding RegionOrBorderId]`
* **Randomized Fills (e.g., Grass / Terrain):** `[PLACEHOLDER: Describe how SectionIndex / seeds map to grass patches or procedural noise without 24x texture bloat]`

### Additional Placeholders
* **Wasm & Memory Budgets:** `[PLACEHOLDER: Record target Wasm linear memory cap, per-frame generation budget (ms), and texture atlas sizes]`
* **Visual Styling & Chirality:** `[PLACEHOLDER: Specify whether reflected hats (variant >= 12) use distinct colors, borders, or remain visually unified]`
* **Platform & Shader Notes:** `[PLACEHOLDER: Note Unreal version, target renderer/web path, and tested shader complexity / compile times]`



## MISC: Thoughts on coordinate systems
// 64-bit substitution hierarchy (low to high):
// 19-supertile -> ... -> 2-supertile -> 1-supertile -> metatile (H/T/P/F) -> hat
//
// Hierarchy level -> node stored in that level's slot:
//   level 0       = hat
//   level 1       = metatile (an H, T, P, or F cluster of hats)
//   level 2       = 1-supertile (a substitution cluster of metatiles)
//   level n >= 2  = (n-1)-supertile
//
// [63..62] Unused / Reserved (2 bits)
// [61..59] 19-supertile (3 bits) | [58..56] 18-supertile (3 bits) | [55..53] 17-supertile (3 bits)
// [52..50] 16-supertile (3 bits) | [49..47] 15-supertile (3 bits) | [46..44] 14-supertile (3 bits)
// [43..41] 13-supertile (3 bits) | [40..38] 12-supertile (3 bits) | [37..35] 11-supertile (3 bits)
// [34..32] 10-supertile (3 bits) | [31..29] 9-supertile  (3 bits) | [28..26] 8-supertile  (3 bits)
// [25..23] 7-supertile  (3 bits) | [22..20] 6-supertile  (3 bits) | [19..17] 5-supertile  (3 bits)
// [16..14] 4-supertile  (3 bits) | [13..11] 3-supertile  (3 bits) | [10..8]  2-supertile  (3 bits)
// [7..5]   1-supertile  (3 bits) | [4..2]   metatile     (3 bits) | [1..0]   hat          (2 bits)

struct HatHierarchyId {
    uint64_t raw;

    static constexpr uint64_t pack(const uint32_t hierarchySlots[20], uint32_t hatSlot) {
        uint64_t id = uint64_t(hatSlot & 0x3u);
        for (uint32_t i = 0; i < 20; ++i) {
            id |= uint64_t(hierarchySlots[i] & 0x7u) << (2u + i * 3u);
        }
        return id;
    }

    constexpr uint32_t hat() const {
        return uint32_t(raw & 0x3u);
    }

    // level 1 = metatile, level 2 = 1-supertile, ..., level 20 = 19-supertile
    constexpr uint32_t level(uint32_t lvl) const {
        return uint32_t((raw >> (2u + (lvl - 1u) * 3u)) & 0x7u);
    }

    constexpr uint32_t metatile() const { return level(1); }

    // n = 1..19; an n-supertile is stored at hierarchy level n + 1
    constexpr uint32_t supertile(uint32_t n) const { return level(n + 1u); }
};

// Pure 64-bit substitution hierarchy:
// 18-supertile -> ... -> 2-supertile -> 1-supertile -> metatile -> hat
// DragonInHat and flags live in separate variables/structs, not inside this key.
//
// [63..56] 18-supertile slot (8 bits -> 0..255)   // hierarchy level 19
// [55..53] 17-supertile slot (3 bits -> 0..7)
// [52..50] 16-supertile slot (3 bits -> 0..7)
// [49..47] 15-supertile slot (3 bits -> 0..7)
// [46..44] 14-supertile slot (3 bits -> 0..7)
// [43..41] 13-supertile slot (3 bits -> 0..7)
// [40..38] 12-supertile slot (3 bits -> 0..7)
// [37..35] 11-supertile slot (3 bits -> 0..7)
// [34..32] 10-supertile slot (3 bits -> 0..7)
// [31..29] 9-supertile  slot (3 bits -> 0..7)
// [28..26] 8-supertile  slot (3 bits -> 0..7)
// [25..23] 7-supertile  slot (3 bits -> 0..7)
// [22..20] 6-supertile  slot (3 bits -> 0..7)
// [19..17] 5-supertile  slot (3 bits -> 0..7)
// [16..14] 4-supertile  slot (3 bits -> 0..7)
// [13..11] 3-supertile  slot (3 bits -> 0..7)
// [10..8]  2-supertile  slot (3 bits -> 0..7)
// [7..5]   1-supertile  slot (3 bits -> 0..7)
// [4..2]   metatile     slot (3 bits -> 0..7)
// [1..0]   hat          slot (2 bits -> 0..3; selects one of the hats inside the parent metatile, which holds 4 hats for H, 1 for T, 2 for P, 2 for F)

struct HatHierarchyId {
    uint64_t raw;

    // level 0 = hat (2 bits); level 1 = metatile (3 bits);
    // levels 2..18 = 1-supertile..17-supertile (3 bits each); level 19 = 18-supertile (8 bits)
    static constexpr uint32_t slotOffset(uint32_t level) {
        if (level == 0) return 0;
        if (level <= 18) return 2u + (level - 1u) * 3u;
        return 56u;
    }

    static constexpr uint32_t slotMask(uint32_t level) {
        if (level == 0) return 0x3u;
        if (level <= 18) return 0x7u;
        return 0xFFu;
    }

    constexpr uint32_t getLevel(uint32_t level) const {
        return uint32_t((raw >> slotOffset(level)) & slotMask(level));
    }

    static constexpr uint64_t packLevels(const uint32_t slots[20]) {
        uint64_t id = uint64_t(slots[0] & 0x3u);
        for (uint32_t lvl = 1; lvl <= 18; ++lvl) {
            id |= uint64_t(slots[lvl] & 0x7u) << slotOffset(lvl);
        }
        id |= uint64_t(slots[19] & 0xFFu) << 56;
        return id;
    }

    uint32_t hat()      const { return getLevel(0); }
    uint32_t metatile() const { return getLevel(1); }

    // n = 1..18; an n-supertile is stored at hierarchy level n + 1
    uint32_t supertile(uint32_t n) const { return getLevel(n + 1u); }
};

// and/or maybe
uint32_t dragonInHat, flags = 0

//and/or
// 64-bit hierarchy ID with ... -> 4-supertile -> 3-supertile -> 2-supertile -> 1-supertile -> metatile -> hat
// [63..56] Region / Chunk Id      (8 bits  -> 0..255)
// [55..50] 4-supertile Slot       (6 bits  -> 0..63)

//possibly
// [32..29] Corner / Edge / Kite     (4 bits  -> 0..15: 0..12 corners/edges, 0..7 kites)
// [28..21] Prop / Entity Slot       (8 bits  -> 0..255)

// Maybe

// Precomputed LUTs in .ush or uniform buffer: COS30[12], SIN30[12]
float2 ApplyVariant2D(float2 p, uint variant, float cos30[12], float sin30[12])
{
    uint rot = variant % 12u;
    bool mirrored = variant >= 12u;

    // Mirror across X before rotating (flip winding in index buffer if solid 3D)
    p.x = mirrored ? -p.x : p.x;

    float c = cos30[rot];
    float s = sin30[rot];
    return float2(p.x * c - p.y * s, p.x * s + p.y * c);
}


How the Pieces Split in Unreal EngineMaterial Editor (Nodes $\rightarrow$ HLSL): When you build a material graph in Unreal, the engine translates those nodes into HLSL and compiles that into target GPU/web shader bytecode. You can use a Custom node to drop raw HLSL directly inside a material (or #include a .ush file from a mapped shader directory).   HLSL (.usf / .ush): The actual GPU code that runs per vertex, pixel, or compute thread.   C++ (Glue, Parameters & Render Passes): C++ does not become the per-pixel GPU program. Instead, C++ (and your Wasm/tiler logic) feeds instance data/parameters into materials or registers Global Shaders / Render Dependency Graph (RDG) passes when you want custom compute or render-pass scheduling beyond standard materials.   


What Makes the Most Sense for EinsteinHatTiler
Keep it simple first:

Do your 24-variant / SoA / arena math in C++ / Wasm and push per-instance data (VariantIndex, FillSectionId, RegionOrBorderId, FlagsAndLod, or height/bend parameters) to your instanced mesh/material.

Use a single Material Graph (plus a small Custom HLSL node / .ush include if needed) for base color, roughness, masks, and world-space height/bend shading—rather than jumping straight to custom C++ global shaders unless profiling proves you need a custom compute or RDG pass.

### Some math

## Hierarchical Coordinate Transforms for the Einstein Hat

### 1. Local Coordinate Systems

We work with three nested frames:

- **Local hat frame** \( \mathbf{p}_\ell = (x_\ell, y_\ell) \)  
  Canonical coordinates of a single hat (or its kite decomposition).

- **Metatile / supertile frame** at hierarchy level \( n \)  
  Local coordinates of the node of type \( \tau \in \{H,T,P,F\} \) at level \( n \): a **metatile** when \( n=1 \), and an **\((n-1)\)-supertile** when \( n \ge 2 \) (the paper’s “level-\((n-1)\) supertile”).

- **World frame** \( \mathbf{p}_w = (x_w, y_w) \)  
  Final embedding in the plane.

All orientation changes occur in multiples of \( 30^\circ \) about the \( z \)-axis, optionally combined with a reflection.

### 2. Elementary Orientation Map (Variant \( 0\dots 23 \))

Let \( v \in \{0,1,\dots,23\} \).  
Decompose
\[
k = v \bmod 12, \qquad
\mu = \begin{cases}
0 & \text{if } v < 12,\\
1 & \text{if } v \ge 12.
\end{cases}
\]

The elementary orientation operator is the affine map
\[
R_v(\mathbf{p}) =
\begin{pmatrix}
\cos\theta_k & -\sin\theta_k \\
\sin\theta_k &  \cos\theta_k
\end{pmatrix}
\begin{pmatrix}
(-1)^\mu & 0 \\
0 & 1
\end{pmatrix}
\mathbf{p},
\]
where
\[
\theta_k = 30^\circ\cdot k = \frac{\pi k}{6}.
\]

Equivalently, in complex form with \( z = x + iy \),
\[
R_v(z) = e^{i\theta_k}\, \overline{z}^\mu\, z^{1-\mu}.
\]

### 3. Hierarchical Composition

A hierarchy identifier encodes a sequence of slots
\[
(s_N, s_{N-1}, \dots, s_1, s_0),
\]
where \( s_0 \) selects the leaf hat inside its parent metatile, and for \( k \ge 1 \), \( s_k \) selects the child of type \( \tau_k \in \{H,T,P,F\} \) at hierarchy level \( k \) inside its parent at level \( k+1 \). That child is a metatile when \( k=1 \) and a \((k-1)\)-supertile when \( k \ge 2 \); its parent is a \(k\)-supertile.

Associate to each pair \( (\tau,s) \) a fixed affine transform
\[
A_{\tau,s}(\mathbf{p}) = M_{\tau,s}\,\mathbf{p} + \mathbf{t}_{\tau,s},
\]
with linear part \( M_{\tau,s}\in\mathrm{O}(2) \) (rotation or reflection) and translation \( \mathbf{t}_{\tau,s} \).

The full map from the canonical local hat to world coordinates is the ordered composition
\[
\mathbf{p}_w
=
A_{\tau_N,s_N}
\circ
A_{\tau_{N-1},s_{N-1}}
\circ
\cdots
\circ
A_{\tau_1,s_1}
\circ
R_v
(\mathbf{p}_\ell).
\]

In matrix form this is a single \( 3\times 3 \) homogeneous matrix
\[
T = A_{\tau_N,s_N}\cdots A_{\tau_1,s_1}\, R_v.
\]

### 4. Inverse Direction (World \(\to\) Hierarchy)

Given a world point \( \mathbf{p}_w \) that is known to be the origin of a leaf hat, recover the hierarchy by successive recognition:

1. Identify the unique highest-level node that contains \( \mathbf{p}_w \): a supertile at level 2 or above, or a metatile at level 1.  
2. Apply the inverse of the corresponding child transform \( A_{\tau,s}^{-1} \).  
3. Descend one level and repeat until the leaf is reached.  

Because every legal tiling admits a unique hierarchical decomposition, the sequence of slots \( (s_N,\dots,s_0) \) is well-defined. The final residual orientation after all parent transforms have been removed yields the variant index \( v \).

### 5. Compact 64-bit Encoding

A practical packing stores the hierarchy as a single machine word:
\[
\begin{align*}
&\text{bits }[1:0] &&\text{leaf slot }s_0\ (2\text{ bits}),\\
&\text{bits }[4:2],\ [7:5],\ \dots &&\text{successive }3\text{-bit slots }s_1,s_2,\dots,\\
&\text{highest bits} &&\text{top-level type / region identifier}.
\end{align*}
\]

The forward evaluation then becomes a pure bit-field walk:
\[
T \leftarrow I,
\quad
\text{for } n = N \dots 1:
\quad
T \leftarrow T\cdot A_{\tau_n,\, \mathrm{extract}(s_n)}.
\]

### 6. Z-Elevation (Optional)

Once the planar transform \( T \) is known, a height function may be applied independently:
\[
z = h\bigl(T^{-1}\mathbf{p}_w\bigr)
\quad\text{or}\quad
z = h_{\text{node}}(\text{parent coordinates}).
\]
Here the node may be a metatile (level 1) or a supertile (level 2 or above). Vertical skirts or smooth bends are therefore decoupled from the aperiodic planar hierarchy.

## Hierarchical Spatial Representation for Deep Hierarchical Tilings

### Design Goal

Support arbitrarily deep hierarchies (20+ levels: hats, metatiles, and 1-, 2-, … supertiles) while keeping memory and evaluation cost practical.  
All geometry is stored **relatively**. World-space positions are never stored for intermediate levels; they are reconstructed by composition.

### Core Data Model

Every node in the hierarchy (regardless of depth) uses the same structure:

```text
struct ChildTransform {
    uint8_t  type;          // node type at this level
    uint8_t  variant;       // 0..23  (12 rotations × 2 mirror states)
    float2   translation;   // origin relative to parent
};

struct HierarchyNode {
    ChildTransform children[MAX_CHILDREN];  // MAX_CHILDREN ≈ 32
    uint8_t        childCount;
    // optional: AABB / radius / spatial hash for fast inverse queries
};

You can treat the entire (possibly very deep) hierarchy of hats, metatiles, and supertiles as a navigable coordinate system and freely convert between:
Discrete hierarchical path (which kite, hat, metatile, or supertile you are standing on)
Continuous local coordinates inside the current kite or hat
World X,Y (and then let the engine supply Z)
This gives you a clean way to move a character across the aperiodic surface.Practical movement loop
Character state stores:
Current hierarchy path (the slot sequence)
Local offset inside the current leaf (kite or hat), usually in $[0,1]^2$ or in the kite’s own metric

When the character moves:
Update the local offset
If the offset leaves the current kite/hat, determine which neighbouring kite/hat it entered
Update the hierarchy path accordingly (this is the only slightly non-trivial step)
Re-evaluate the forward transform to obtain the new world X,Y

World position:TextworldXY = ForwardEvaluate(path) * localOffset
worldZ  = engine height query / terrain / your own height function
Because the forward evaluation is just a short chain of relative transforms, it is fast enough to run every frame for one (or even many) characters.Key capabilities this enables
Walk continuously across kite boundaries while the hierarchy quietly updates
Jump or teleport to any other place in the tiling by setting a new path + local offset
Query “which metatile or supertile am I inside?” at any depth for gameplay logic, LOD, streaming, biomes, etc.
Keep the character’s feet correctly oriented (you already have the variant / rotation)
Use the same system for NPCs, projectiles, decals, grass placement, etc.
What you still need to implement
Neighbour finding at the leaf level (which kite shares an edge with the current one). This is pure local geometry of the hat/kite and does not require the deep hierarchy.
A small “exit local bounds → enter neighbour” routine that updates the path.
Optional: cache the current world transform so you only recompute when the path changes.
Once those pieces exist, the hierarchical system becomes a full navigation space: you can move a character around on the kites and always recover accurate world X,Y (Z comes from the engine or your height function).So yes — this is directly usable for character movement on the aperiodic tiling.

# MVP: Hierarchical Neighbour Finding and World-to-Hierarchy Navigation

## 1. Objective

Implement a navigation system for an arbitrarily deep hierarchical aperiodic tiling.

The system must support:

- Level -1: Kite.
- Level 0: Hat.
- Level 1: Metatile (an H, T, P, or F cluster of hats).
- Level 2: 1-supertile (a substitution cluster of metatiles).
- Level N for N ≥ 2: (N−1)-supertile (the paper’s “level-(N−1) supertile”).

The system must allow a character to move continuously across the tiling while maintaining its hierarchical location.

It must support two fundamental operations:

1. Find the neighbouring hierarchy node when crossing a boundary.
2. Convert a world-space XY position into the hierarchy ID of the containing node.

All algorithms must be generic and independent of hierarchy depth.

---

## 2. Coordinate and hierarchy model

Every node has:

- A type.
- A hierarchy level.
- A list of children.
- A relative transform for each child.
- A geometric boundary.
- A reference to its parent.

A node is described in its parent's coordinate system.

```cpp
using NodeId = uint64_t;

struct Transform2D {
    float tx;
    float ty;
    float rotation;
    bool mirrored;
};

struct HierarchyNode {
    NodeId id;
    int level;

    NodeId parentId;

    std::vector<NodeId> children;

    Transform2D relativeTransform;

    Polygon localBoundary;
};
```

The same conceptual structure is used at every level.

The hierarchy ID must support arbitrary depth. A fixed 64-bit integer is therefore not a universal solution.

Use a variable-length path or a packed identifier with an overflow mechanism.

```cpp
struct HierarchyId {
    std::vector<uint8_t> slots;
};
```

Each slot identifies a child within its parent.

---

## 3. Geometry representation

All geometry is defined in local coordinates.

A kite or hat has a polygon describing its boundary.

Higher-level nodes have boundaries derived from their children.

```cpp
struct Polygon {
    std::vector<Vec2> vertices;
};

struct NodeGeometry {
    Polygon boundary;

    Vec2 center;

    float boundingRadius;
};
```

The geometry must support:

- Point-in-polygon tests.
- Point-on-edge tests.
- Segment intersection tests.
- Polygon edge matching.
- Transforming local points into parent or world coordinates.

Use a consistent winding convention for all polygons.

Shared edges should be represented with a tolerance to accommodate floating-point error.

---

## 4. Operation A: Forward hierarchy evaluation

Input:

- Hierarchy ID.
- Local position within the leaf.

Output:

- World XY position.
- World orientation.

Algorithm:

```cpp
Transform2D world = Identity();

NodeId current = root;

for (uint8_t slot : hierarchyId.slots)
{
    NodeId child = GetChild(current, slot);

    Transform2D relative =
        GetRelativeTransform(child);

    world = Compose(world, relative);

    current = child;
}

Vec2 worldPosition =
    Apply(world, localPosition);
```

The output is:

```cpp
struct WorldPosition {
    double x;
    double y;
};
```

Use double precision for world coordinates when large hierarchy depths or large world extents make float precision insufficient.

The game engine can independently calculate Z using terrain height, physics, or another height function.

---

## 5. Operation B: Find neighbours

This is the central MVP feature.

A node can have several neighbours, depending on which edge is crossed.

The algorithm must work at every hierarchy level.

### 5.1 Neighbour data

```cpp
struct EdgeNeighbour {
    NodeId neighbourId;

    uint8_t localEdge;

    uint8_t neighbourEdge;

    bool reversed;
};

struct NeighbourTable {
    std::vector<EdgeNeighbour> neighbours;
};
```

The table describes which node shares a particular boundary edge.

The edge correspondence also records whether the two edge orientations are reversed.

### 5.2 Building neighbour tables

When generating a level, examine the boundaries of its nodes.

For every pair of nodes:

1. Transform their boundaries into the same coordinate system.
2. Compare their edges.
3. Detect matching shared edges.
4. Record the neighbour relationship.
5. Record the corresponding edge indices and orientation.

For larger levels, avoid comparing every polygon against every other polygon.

Use a spatial hash or bounding-box index to find candidate neighbours first.

Important: partial edge matches must also be supported if the tiling contains subdivided boundaries.

### 5.3 Finding a neighbour

```cpp
NodeId FindNeighbour(
    NodeId current,
    uint8_t crossedEdge)
{
    const auto& table =
        GetNeighbourTable(current);

    for (const auto& entry : table.neighbours)
    {
        if (entry.localEdge == crossedEdge)
            return entry.neighbourId;
    }

    return INVALID_NODE;
}
```

This operation is independent of whether the current node is a kite, hat, metatile, or supertile (at any hierarchy level).

### 5.4 Finding which edge was crossed

Given a movement segment:

```cpp
Vec2 oldPosition;
Vec2 newPosition;
```

Test the segment against the current node's polygon edges.

Find the first boundary intersection.

Return:

```cpp
struct BoundaryCrossing {
    bool crossed;

    uint8_t edgeIndex;

    Vec2 intersection;

    float movementFraction;
};
```

The movement fraction identifies where along the movement segment the crossing occurred.

---

## 6. Operation C: Movement across hierarchy boundaries

Character movement is represented in world XY coordinates.

```cpp
struct CharacterState {
    HierarchyId hierarchy;

    Vec2 localPosition;

    Vec2 worldPosition;
};
```

When the character moves:

1. Calculate its proposed world position.
2. Check whether it remains inside its current leaf.
3. If it crosses a boundary, identify the crossed edge.
4. Find the neighbouring leaf.
5. Convert the crossing point into the neighbour's local coordinates.
6. Continue the remaining movement in the neighbour.
7. Repeat if necessary.

Pseudocode:

```cpp
void MoveCharacter(
    CharacterState& character,
    Vec2 worldMovement)
{
    Vec2 remaining = worldMovement;

    while (LengthSquared(remaining) > EPSILON)
    {
        Vec2 destination =
            character.worldPosition + remaining;

        auto crossing = FindFirstBoundaryCrossing(
            character.hierarchy,
            character.worldPosition,
            destination
        );

        if (!crossing.crossed)
        {
            character.worldPosition = destination;
            UpdateLocalPosition(character);
            return;
        }

        NodeId neighbour = FindNeighbour(
            CurrentNode(character.hierarchy),
            crossing.edgeIndex
        );

        if (neighbour == INVALID_NODE)
            return;

        Vec2 unusedMovement =
            remaining * (1.0f - crossing.movementFraction);

        character.hierarchy =
            ReplaceLeaf(character.hierarchy, neighbour);

        character.worldPosition =
            crossing.intersection;

        character.localPosition =
            WorldToLocal(
                character.hierarchy,
                crossing.intersection
            );

        remaining = unusedMovement;
    }
}
```

For the MVP, movement can be restricted to a single connected tiling layer. Collision, jumping, and vertical movement are separate systems.

---

## 7. Operation D: World XY to hierarchy ID

This operation finds the hierarchy node containing a given world position.

Input:

```cpp
Vec2 worldPosition;
int targetLevel;
```

Output:

```cpp
HierarchyId hierarchy;
```

### 7.1 Hierarchical point lookup

Start at the root.

At each level:

1. Transform the world position into the current node's local coordinate system.
2. Examine the children.
3. Find the child whose polygon contains the point.
4. Append its slot to the hierarchy ID.
5. Continue until the requested level is reached.

Pseudocode:

```cpp
HierarchyId WorldToHierarchy(
    Vec2 worldPosition,
    int targetLevel)
{
    HierarchyId result;

    NodeId current = root;

    Vec2 localPosition = worldPosition;

    while (GetLevel(current) > targetLevel)
    {
        NodeId child =
            FindContainingChild(
                current,
                localPosition
            );

        if (child == INVALID_NODE)
            return INVALID_HIERARCHY;

        result.slots.push_back(
            GetChildSlot(current, child)
        );

        Transform2D transform =
            GetRelativeTransform(child);

        localPosition =
            InverseApply(transform, localPosition);

        current = child;
    }

    return result;
}
```

The exact direction of the level comparison depends on the chosen root-level convention. The important property is that traversal continues until the requested level is reached.

### 7.2 Multiple boundary matches

A point exactly on a shared edge may belong to two nodes.

Define a deterministic tie-breaking rule:

- Prefer the node containing the movement direction.
- Otherwise prefer the lowest stable node ID.
- Preserve the previous node if the character is already standing on that boundary.

This prevents characters from oscillating between neighbouring nodes.

---

## 8. Operation E: World movement to destination hierarchy ID

This is the main interface for gameplay.

Input:

```cpp
HierarchyId currentHierarchy;
Vec2 worldMovement;
```

Output:

```cpp
HierarchyId destinationHierarchy;
Vec2 destinationLocalPosition;
```

Implementation:

```cpp
MovementResult MoveInWorld(
    HierarchyId current,
    Vec2 currentWorldPosition,
    Vec2 movement)
{
    Vec2 destination =
        currentWorldPosition + movement;

    HierarchyId destinationHierarchy =
        WorldToHierarchy(
            destination,
            -1
        );

    return {
        destinationHierarchy,
        WorldToLocal(
            destinationHierarchy,
            destination
        ),
        destination
    };
}
```

For simple movement, this direct world-position lookup is sufficient.

For continuous collision-aware movement, use Operation C and traverse each boundary crossed.

The destination hierarchy can be returned at any requested level:

```cpp
WorldToHierarchy(position, -1); // Kite
WorldToHierarchy(position,  0); // Hat
WorldToHierarchy(position,  1); // Metatile (H, T, P, or F cluster of hats)
WorldToHierarchy(position,  2); // 1-supertile
WorldToHierarchy(position,  3); // 2-supertile
WorldToHierarchy(position, 20); // 19-supertile (deep hierarchy)
```

---

## 9. Operation F: Generalized parent-level neighbour finding

Finding a neighbouring kite is not necessarily the same as finding a neighbouring hat.

For example, a kite may share an edge with a kite belonging to another hat.

Therefore, neighbour lookup must support two approaches:

**Approach A: Leaf-first**

1. Find the neighbouring kite.
2. Read its parent hierarchy.
3. Derive the neighbouring hat, metatile, or supertile ID at the requested level.

**Approach B: Parent-level**

1. Find which child boundary was crossed.
2. If the crossing is internal to the parent, remain inside that parent.
3. If it is on the parent's outer boundary, find the neighbouring parent.
4. Repeat recursively at higher levels if required.

Approach A is recommended for the first MVP because it provides a simple correctness reference.

Approach B can be optimized later.

---

## 10. Data structures for efficient lookup

Use a spatial index for each expanded node.

```cpp
struct SpatialIndex {
    BoundingBox bounds;

    SpatialHash childIndex;
};
```

Each node can cache:

- Its children.
- Child relative transforms.
- Child boundaries.
- Neighbour tables.
- Spatial lookup structures.

Only expanded or active nodes need to be resident in memory.

The hierarchy depth is not a fixed limit.

Use lazy generation and caching to avoid expanding the entire infinite hierarchy.

---

## 11. Numerical robustness

The implementation must address:

- Floating-point tolerances.
- Shared-edge ownership.
- Corner crossings.
- Multiple boundaries crossed in one movement step.
- Partial edge matches.
- Mirrored transforms.
- Rotated child coordinate systems.
- Very deep transform chains.

Recommended rules:

1. Use double precision for world-space position and accumulated transforms where needed.
2. Use local coordinates for geometric tests.
3. Normalize coordinates relative to the current node before testing.
4. Use deterministic edge ownership.
5. Never rely on exact floating-point equality for polygon edges.
6. Cache composed transforms and periodically validate them against a full hierarchy evaluation.

---

## 12. MVP implementation milestones

### Milestone 1: Kite navigation

- Define kite polygon geometry.
- Generate kite neighbour tables.
- Implement point-in-polygon.
- Implement edge crossing.
- Move a point between neighbouring kites.

Acceptance test: a point can cross every kite edge and correctly identify its new kite.

### Milestone 2: Hat navigation

- Define hat-to-kite hierarchy.
- Construct hat boundaries.
- Derive hat neighbours from kite adjacency.
- Convert kite IDs into hat IDs.

Acceptance test: crossing between hats updates the hat hierarchy ID correctly.

### Milestone 3: Generic higher levels

- Generate metatiles (level 1: H, T, P, F) from hats.
- Derive their outer boundaries.
- Generate parent-level neighbour relationships.
- Generate 1-supertiles (level 2) from metatiles, then repeat the exact same procedure for 2-supertiles (level 3) and all further levels.

Acceptance test: identical navigation code works at levels -1 (kite), 0 (hat), 1 (metatile), 2 (1-supertile), and 20 (19-supertile).

### Milestone 4: World-coordinate lookup

- Implement forward hierarchy evaluation.
- Implement inverse world-to-hierarchy lookup.
- Support arbitrary target levels.
- Validate round-trip accuracy.

Acceptance test:

```cpp
HierarchyId id = GenerateTestHierarchy();

Vec2 local = { 0.25, 0.40 };

Vec2 world = HierarchyToWorld(id, local);

HierarchyId recovered =
    WorldToHierarchy(world, -1);

assert(recovered == ExpectedLeaf(id));
```

### Milestone 5: Game-engine integration

Expose:

```cpp
Vec2 HierarchyToWorld(
    HierarchyId id,
    Vec2 localPosition
);

HierarchyId WorldToHierarchy(
    Vec2 worldPosition,
    int targetLevel
);

MovementResult MoveInWorld(
    HierarchyId current,
    Vec2 currentWorldPosition,
    Vec2 movement
);

NodeId FindNeighbour(
    NodeId current,
    uint8_t crossedEdge
);
```

The game engine receives world XY and supplies Z independently.

---

## 13. Final architectural principle

The entire system is a recursive spatial navigation system.

A kite is a node.

A hat is a node containing smaller nodes.

A metatile (level 1) is a node containing hats: H, T, P, or F.

A 1-supertile (level 2) is a node containing metatiles; an n-supertile (level n+1, n ≥ 2) is a node containing (n−1)-supertiles.

There is no maximum conceptual hierarchy level.

The same operations are used everywhere:

- Transform.
- Inverse transform.
- Point containment.
- Boundary crossing.
- Neighbour lookup.
- Parent lookup.
- Child lookup.

The game character does not need to understand what a metatile or an n-supertile is.

It only needs:

1. Its current hierarchy ID.
2. Its local position.
3. Its movement vector.

The navigation system handles the rest.


# Algorithm: Multiscale Navigation for the Einstein Hat Tiling

## 1. Core idea

Use a hierarchical vector navigation system.

Instead of moving one kite or hat at a time, the character navigates using the largest available supertile level.

For example:

- At level 20, jump between neighbouring 19-supertiles.
- At level 19, make smaller corrections using 18-supertiles.
- Continue descending through n-supertiles (stored at level n+1) until level 2 (1-supertiles), then level 1 (metatiles) and level 0 (hats).
- At level -1, resolve the exact kite-level destination.

This is coarse-to-fine spatial navigation.

The algorithm must preserve the actual H, T, P, and F metatile geometries and the substitution rules that build supertiles from them. There is no assumed constant scale factor.

## 2. Store neighbour vectors

For every node above hat level (metatiles at level 1 and n-supertiles at level n+1), store its neighbours and the relative displacement to each neighbour.

```cpp
struct NeighbourLink {
    NodeId neighbourId;

    uint8_t sourceEdge;
    uint8_t targetEdge;

    Vec2 originDisplacement;

    uint8_t targetRotation;
    bool targetMirrored;

    EdgeMapping edgeMapping;
};

struct HierarchyNode {
    NodeId id;

    int level;
    uint8_t type; // H, T, P, F (metatile/supertile type)

    Transform2D localTransform;

    std::vector<NeighbourLink> neighbours;
};
```

`originDisplacement` is the vector from the current node's origin to the neighbouring node's origin, expressed in the current node's coordinate frame.

The displacement is calculated from actual geometry, not estimated from population counts.

## 3. Generate neighbour vectors recursively

Neighbour vectors should be generated from the substitution geometry.

For each hierarchy level (metatiles at level 1; n-supertiles at level n+1, n ≥ 1):

1. Generate the H, T, P, and F configurations for that level: metatiles at level 1, and supertiles of the corresponding type at higher levels.
2. Calculate their actual boundary polygons.
3. Find which metatiles/supertiles at that level share boundary segments.
4. Identify corresponding edges and edge orientations.
5. Calculate the relative displacement between their origins.
6. Store the neighbour relationship.

```cpp
void GenerateNeighbourLinks(
    HierarchyLevel& level)
{
    for (Node& a : level.nodes)
    {
        for (Node& b : FindNearbyCandidates(a))
        {
            auto match = FindSharedBoundary(a, b);

            if (!match.valid)
                continue;

            NeighbourLink link;

            link.neighbourId = b.id;

            link.sourceEdge = match.edgeA;
            link.targetEdge = match.edgeB;

            link.originDisplacement =
                b.origin - a.origin;

            link.edgeMapping = match.mapping;

            a.neighbours.push_back(link);
        }
    }
}
```

Use spatial indexing to find candidates rather than comparing every node with every other node.

For correctness, shared boundaries may consist of multiple segments. Store those segments individually or as an edge interval mapping.

## 4. Coordinate representation

Use exact coordinates internally wherever possible.

The Einstein Hat tiling has a useful triangular-lattice representation.

A point can be represented as:

```cpp
struct ExactPoint {
    Rational a;
    Rational b;
};
```

Representing the point as:

\[
z=a+b\omega,\qquad \omega=e^{i\pi/3}
\]

allows exact lattice arithmetic.

Rotations and translations can be composed without accumulating ordinary floating-point errors.

Convert to double-precision XY only when communicating with the game engine.

This is particularly valuable at deep hierarchy levels.

## 5. Multiscale movement

The character has a current hierarchy ID and a world-space destination.

```cpp
struct NavigationState {
    HierarchyId current;

    ExactPoint position;

    int activeLevel;
};
```

The destination is:

```cpp
ExactPoint destination;
```

Calculate the movement vector:

\[
D=destination-position
\]

Start at the highest useful hierarchy level.

At that level, find a neighbour whose displacement makes progress towards the destination.

For every candidate neighbour:

\[
V_i = \text{neighbour origin} - \text{current origin}
\]

Calculate its progress:

\[
P_i=\frac{D\cdot V_i}{|V_i|}
\]

This measures how much the candidate jump advances towards the destination along the desired direction.

A more useful score also penalizes sideways movement:

\[
S_i =
\frac{D\cdot V_i}{|V_i|^2}
\]

The candidate with the highest positive score is a potential next jump.

However, greedy selection alone is not guaranteed to find the shortest route. For reliable navigation, use a small beam search or A* over neighbouring supertiles.

## 6. Coarse-to-fine traversal

The main navigation procedure:

```cpp
NavigationResult Navigate(
    NavigationState state,
    ExactPoint destination)
{
    for (int level = MAX_LEVEL;
         level >= -1;
         --level)
    {
        while (!DestinationInCurrentNode(
            state.current,
            destination,
            level))
        {
            auto candidates =
                GetNeighbourCandidates(
                    state.current,
                    level
                );

            auto next =
                SelectBestRouteCandidate(
                    candidates,
                    destination
                );

            if (!next.valid)
                break;

            state.current =
                next.neighbourId;

            state.position +=
                next.originDisplacement;
        }
    }

    return {
        state.current,
        destination
    };
}
```

Conceptually:

- Level 20 (19-supertiles) makes large jumps.
- Level 19 (18-supertiles) corrects the route.
- Level 18 (17-supertiles) makes smaller corrections.
- Continue until the destination is resolved at kite level.

**Important:** The level transition is not necessarily a simple change of node ID. When descending, determine the child containing the destination using the actual child polygons and transforms.

## 7. Better strategy: hierarchical destination descent

There is an even better way to use the hierarchy.

Rather than always choosing a neighbour based on a greedy directional score, first determine the destination's containing node at each level.

For example:

```cpp
HierarchyId target20 =
    WorldToHierarchy(destination, 20);

HierarchyId target19 =
    WorldToHierarchy(destination, 19);

HierarchyId target18 =
    WorldToHierarchy(destination, 18);

// Continue down to kite level.
```

Then navigate towards the target node.

This separates two problems:

1. Where is the destination?
2. How do I get there?

The first is a spatial lookup problem.

The second is a graph traversal problem.

Use A* or hierarchical routing to find a sequence of neighbouring nodes.

This also allows the system to plan routes without generating every intermediate kite.

## 8. Hierarchical route planning

Define a route:

```cpp
struct RouteStep {
    NodeId from;
    NodeId to;

    int level;

    Vec2 displacement;
};

struct NavigationRoute {
    std::vector<RouteStep> steps;
};
```

At high levels, route planning uses supertile adjacency.

At lower levels, it uses finer adjacency.

A route can therefore look like:

```text
Level 20:
    19-supertiles: H -> P -> F

Level 19:
    Refine the transition using 18-supertiles

Level 18:
    Refine further using 17-supertiles

...

Level 2:
    1-supertile transitions

Level 1:
    Metatile transitions (H, T, P, F)

Level 0:
    Hat transitions

Level -1:
    Kite transitions
```

The route need not contain every lower-level node in advance. It can be refined lazily as the character approaches its destination.

## 9. Avoid unnecessary jumps

The system should not descend all the way to kite level just to move a long distance.

If the destination is sufficiently far away, remain at a high level.

Only refine when:

- The destination approaches the current supertile boundary.
- A more precise movement direction is needed.
- Collision detection requires lower-level geometry.
- The character enters an area requiring detailed rendering or interaction.

This makes navigation independent of the total number of hats represented by the hierarchy.

## 10. Runtime architecture

Separate the implementation into four systems:

### A. Geometry database

Stores:

- Hat geometry (level 0).
- H/T/P/F metatile geometry (level 1).
- Supertile geometry (level 2 and above).
- Child placements.
- Relative transforms.
- Boundary polygons.
- Exact coordinate definitions.

### B. Neighbour database

Stores:

- Neighbour IDs.
- Boundary correspondences.
- Relative displacement vectors.
- Rotation and mirror transformations.

### C. Navigation engine

Handles:

- Destination lookup.
- Neighbour selection.
- Route planning.
- Coarse-to-fine refinement.
- Movement execution.

### D. Game engine interface

Receives:

```cpp
struct GamePosition {
    double x;
    double y;
    double z;
};
```

XY comes from the tiling navigation system.

Z comes from the game engine's height function, terrain, or physics system.

## 11. Critical optimization: cache vector transitions

Neighbour displacement vectors are generated once per unique substitution configuration and orientation.

They can then be reused across many instances.

For example:

```cpp
struct TransitionTemplate {
    uint8_t sourceType;
    uint8_t sourceOrientation;

    uint8_t crossedEdge;

    uint8_t targetType;
    uint8_t targetOrientation;

    ExactPoint displacement;
};
```

An instance references the appropriate transition template.

This avoids storing large amounts of duplicated geometry.

## 12. MVP implementation order

1. Generate exact hat (level 0) geometry from its kite decomposition (level -1).
2. Generate the H/T/P/F metatiles (level 1) from hats.
3. Extract neighbour relationships and displacement vectors between metatiles.
4. Validate that crossing an edge produces the correct neighbouring origin.
5. Generate 1-supertiles (level 2) using the same algorithm, then repeat for 2-supertiles (level 3) and higher.
6. Implement destination lookup.
7. Implement high-level neighbour navigation.
8. Implement hierarchical route refinement.
9. Extend generation and navigation to level 20 (19-supertiles).
10. Integrate character movement into the game engine.

## 13. Performance objectives

The system should aim for:

- No expansion of the entire tiling.
- No iteration over all original hats during high-level navigation.
- Exact or controlled-precision coordinate calculations.
- Reuse of substitution templates.
- Lazy generation of deeper levels.
- Cached neighbour vectors.
- Route refinement only where necessary.

The complexity of navigation should depend primarily on the number of hierarchy transitions explored, not on the total number of hats represented.

## 14. Final principle

The character should be able to explore the Einstein Hat tiling at multiple resolutions.

At high levels, it moves between large supertiles.

At intermediate levels, it moves between smaller supertiles (1-supertiles at level 2, 2-supertiles at level 3, and so on).

At level 1, it moves between metatiles (H, T, P, F).

At level 0, it moves between individual hats.

At level -1, it resolves individual kites.

The same vector-based navigation system operates at every level.

**The hierarchy provides scale; neighbour vectors provide movement; route refinement provides precision.**


##design try
# Einstein Hat Tiling Engine — Unreal Engine 5.9
## Hierarchical Geometry, GPU Rendering, Navigation, and Tiling-Aware Character Movement

**Project target:** Unreal Engine 5.9  
**Primary implementation:** C++ and custom HLSL shaders  
**Browser target:** Unreal Engine 5.9 experimental WebAssembly/WebGPU  
**Core geometry:** Einstein Hat aperiodic monotile and its hierarchical metatile and supertile structure

---

## 1. Project objective

Build an interactive Einstein Hat tiling environment in Unreal Engine 5.9.

The project must support:

1. Constructing and navigating the actual hierarchical Einstein Hat tiling.
2. Representing the H, T, P, and F metatile and supertile types and their orientations.
3. Finding neighbouring tiles and calculating exact geometric displacement vectors.
4. Navigating between distant regions through hierarchical levels.
5. Rendering large portions of the tiling using custom GPU shaders.
6. Rendering fine detail around the player, down to approximately levels 5–8 in the local character vicinity.
7. Making character movement, hand placement, foot placement, and body orientation respond to the irregular local directions of the tiling.
8. Supporting a future browser build through the UE 5.9 WebAssembly/WebGPU target, subject to its experimental limitations.

The hierarchy must represent the actual Einstein Hat construction. It must not be approximated as a conventional grid or as a hierarchy with an assumed constant scale factor.

## 2. Architectural separation

The implementation is divided into four cooperating systems.

| System | Responsibility |
|---|---|
| Geometry and substitution | Actual Hat geometry, metatile and supertile construction, orientation, adjacency |
| Hierarchical navigation | Neighbour lookup, displacement vectors, coordinate conversion, routing |
| GPU rendering | Procedural geometry, custom HLSL, level-of-detail selection |
| Character and animation | Local movement directions, foot placement, hand placement, body orientation |

These systems should communicate through stable data structures rather than duplicate the tiling logic.

The geometry system is authoritative. Navigation and rendering must derive their data from it.

## 3. Hierarchical geometry system

### 3.1 Hierarchy

Represent the hierarchy recursively:

- Level -1: individual kite or other underlying geometric component, according to the chosen Hat decomposition.
- Level 0: Hat (the 13-sided polykite).
- Level 1: Metatile — an H, T, P, or F cluster of hats.
- Level 2: 1-supertile — a substitution cluster of metatiles.
- Level n ≥ 3: (n−1)-supertile — recursively constructed from (n−2)-supertiles.

The H, T, P, and F types must be represented explicitly. At level 1 they are the four metatile types; at level 2 and above they label the corresponding supertile types. This matches the paper’s terminology, where an n-supertile is called a “level-n supertile”.

Do not assume every level has the same scale ratio, shape, number of children, or orientation pattern.

### 3.2 Generic node structure

Use a generic recursive node representation. The node type should not contain special-case logic for metatiles or particular supertile depths (1-supertiles, 2-supertiles, …).

Conceptual C++ structure:

```cpp
struct FTileNode
{
    int64 NodeId;

    int32 HierarchyLevel;
    ETileType Type;
    int32 Orientation;

    FTransform LocalTransform;
    FBox2D LocalBounds;

    TArray<int64> ChildNodeIds;

    int64 ParentNodeId;
};
```

`ETileType` should identify the applicable geometric type: H, T, P, or F. At level 1 this is the metatile type; at level 2 and above it is the corresponding supertile type.

The actual child count and child transforms are determined by the substitution rules, not by a fixed array size.

### 3.3 Substitution data

Keep substitution rules in data-driven definitions rather than hardcoding each hierarchy level.

A substitution definition describes how a node at one hierarchy level is composed of child nodes at the level below. At the first step, the parent is a 1-supertile (level 2) and its children are metatiles (level 1). At each later step, an n-supertile (level n+1, n ≥ 2) has (n−1)-supertiles (level n) as children.

A substitution definition must describe:

- Parent type (H, T, P, or F).
- Parent orientation.
- Child types (H, T, P, or F).
- Child orientations.
- Child placements relative to the parent.
- Shared boundaries and edge correspondences.
- Any required geometric transformation.

Conceptual structure:

```cpp
struct FChildPlacement
{
    ETileType ChildType;
    int32 ChildOrientation;

    FTransform2D RelativeTransform;
};

struct FSubstitutionRule
{
    ETileType ParentType;
    int32 ParentOrientation;

    TArray<FChildPlacement> Children;
};
```

The exact data must come from a validated Einstein Hat substitution construction.

### 3.4 Geometry representation

Each node (hat, metatile, or supertile) needs:

- A canonical polygon boundary.
- A stable orientation identifier.
- A local coordinate frame.
- An ordered set of boundary edges.
- Edge adjacency information.
- A transform into its parent coordinate frame.

Use a consistent winding order for polygon boundaries.

Where the geometry permits it, retain exact or symbolic coordinates for construction and adjacency. Use floating-point transforms for rendering and runtime presentation.

Avoid allowing accumulated floating-point error to determine whether two edges match.

## 4. Adjacency and neighbour system

### 4.1 Edge-based adjacency

Neighbour relationships must be derived from actual shared boundaries.

Two tiles are neighbours when their geometric boundaries share a matching edge segment under the relevant transformations.

An edge record should include:

```cpp
struct FTileEdge
{
    int64 OwnerNodeId;

    int32 EdgeIndex;

    FVector2D Start;
    FVector2D End;

    int64 NeighbourNodeId;
    int32 NeighbourEdgeIndex;

    bool bReversed;
};
```

The final implementation may use canonical edge identifiers instead of repeatedly comparing floating-point endpoints.

### 4.2 Neighbour lookup

Provide queries such as:

```cpp
bool FindNeighbour(
    int64 NodeId,
    int32 EdgeIndex,
    int64& OutNeighbourId
);
```

Also provide directional queries that identify neighbours in relation to a requested movement direction.

Do not assume that every tile has the same number of neighbours.

### 4.3 Geometric displacement vectors

For every valid neighbour relationship, calculate a displacement vector from the actual geometry.

At minimum, store:

- Source node and neighbour node.
- Source and destination hierarchy levels.
- Relative translation.
- Relative orientation.
- Shared edge correspondence.
- Optional centre-to-centre displacement.
- Optional edge-crossing transform.

Conceptual structure:

```cpp
struct FNeighbourTransform
{
    int64 SourceNodeId;
    int64 DestinationNodeId;

    FTransform2D RelativeTransform;

    int32 SourceEdgeIndex;
    int32 DestinationEdgeIndex;

    bool bReversed;
};
```

The displacement must be derived from the actual H/T/P/F metatile and supertile construction.

**Important:** A metatile or supertile population count, Fibonacci relationship, square root, or estimated scale factor is not a substitute for a geometric displacement calculation.

The authoritative displacement comes from the transformed geometry.

## 5. Hierarchical navigation

### 5.1 Navigation goals

The navigation system must support:

- Finding the hierarchy node containing a world-space position.
- Moving across a tile boundary.
- Identifying the destination hierarchy node.
- Navigating to distant regions using higher-level neighbours.
- Refining a high-level route into lower-level transitions.

### 5.2 Hierarchical identity

A hierarchy location can be represented by a root identifier and a sequence of child selections.

Conceptually:

```cpp
struct FHierarchyAddress
{
    int64 RootNodeId;
    TArray<int32> ChildPath;
};
```

This path identifies a node through the recursive substitution tree.

A production implementation should also support stable node IDs and efficient lookup, so it does not need to traverse the entire tree for every query.

### 5.3 World-to-hierarchy lookup

Provide:

```cpp
bool FindHierarchyNodeAtPosition(
    const FVector2D& WorldPosition,
    int32 TargetLevel,
    FHierarchyAddress& OutAddress
);
```

The lookup should:

1. Find a suitable high-level region using a spatial index.
2. Transform the position into the candidate region's local coordinates.
3. Test containment against its actual child geometry.
4. Descend through the hierarchy.
5. Stop at the requested level or the finest available geometry.

Use spatial indexing to avoid testing every tile.

### 5.4 Hierarchical navigation vectors

Store neighbour displacement information at multiple levels.

A high-level movement may cross a large region. Lower-level movement then refines the route.

The system should be able to:

1. Identify the current high-level supertile.
2. Select a neighbouring supertile or sequence of supertiles.
3. Use the stored geometric displacement and transform information to establish a coarse route.
4. Descend into the selected region.
5. Refine the route using its actual child geometry.
6. Continue until the destination is resolved at the requested level.

This is hierarchical route refinement, not a shortcut that assumes every lower-level movement is a scaled copy of a higher-level movement.

### 5.5 Route versus physical movement

Keep route planning separate from continuous movement.

- Route planning selects a sequence of hierarchy nodes and boundaries.
- Physical movement interpolates the character through world space.
- Boundary crossing uses the actual edge correspondence.
- The hierarchy address updates when the character crosses into the neighbouring region.

Do not teleport the character from one tile centre to another simply because a neighbour vector exists.

## 6. Unreal Engine 5.9 rendering system

### 6.1 Rendering objectives

The renderer must support a large aperiodic tiling without requiring every tile to exist as an individual heavyweight Unreal Actor.

The preferred architecture is:

- CPU-side C++ geometry and hierarchy management.
- GPU-side procedural rendering.
- Custom HLSL for tile appearance and geometric detail.
- Hierarchical level-of-detail selection.
- Local high-detail rendering around the player.

### 6.2 Shader development

Use Unreal's shader development infrastructure.

Recommended shader assets and concepts:

- `.usf` files for shader programs.
- `.ush` files for reusable shader declarations and functions.
- Global shaders where direct control over the rendering pipeline is required.
- Compute shaders for suitable GPU-side generation or processing tasks.
- Material Custom nodes for smaller shader experiments and material-level effects.

Keep reusable geometry and transformation functions in shared shader includes where practical.

Do not put the entire hierarchy-generation system inside a material shader. The CPU-side geometry system should remain the authoritative source of the tiling.

### 6.3 GPU data

Prepare compact GPU buffers containing the information required to render visible tiles.

Potential data includes:

- Tile type.
- Orientation.
- Local transform.
- Parent or hierarchy identifier.
- Polygon or edge data.
- Detail level.
- Material or visual classification.

The exact buffer layout should be designed around the rendering method selected for the project.

### 6.4 Rendering strategies

Evaluate these approaches:

**Procedural mesh generation**

Useful for an initial implementation and for validating actual tile geometry.

**Instanced rendering**

Useful when many tiles share compatible geometry and material structure.

**Custom vertex factory**

A candidate for a more advanced renderer where geometry is generated or transformed efficiently on the GPU.

**Compute-assisted rendering**

Useful for visibility, tile expansion, or other GPU tasks when profiling demonstrates a benefit.

Start with the simplest method that validates the geometry and hierarchy. Do not commit to a custom vertex factory before measuring the simpler alternatives.

### 6.5 Level of detail

LOD must follow the actual hierarchy and its geometry.

Initial working bands:

| Purpose | Target hierarchy level |
|---|---:|
| Distant world representation | 15–20 |
| Regional landscape | 10–14 |
| Character vicinity | 5–8 |
| Detailed body and limb interactions | 3–5 |
| Fine tile and surface interactions | 0–3 |
| Underlying geometric detail | -1 |

These are engineering targets, not claims about fixed physical sizes. The physical extent of each level must be measured from the actual substitution geometry.

The renderer should select detail based on projected screen size, camera distance, visibility, and the importance of the region to the player.

The character's local vicinity should retain enough hierarchy information to expose the irregular movement directions at levels 5–8.

## 7. Tiling-aware character movement

### 7.1 Objective

The character must not behave as though the world is a conventional square grid.

Its movement and articulation should respond to the actual local directions and geometry of the Einstein Hat tiling.

This includes:

- Root movement.
- Body orientation.
- Walking direction.
- Foot placement.
- Hand placement.
- Reaching and climbing.
- Contact with tile boundaries and surfaces.

Conventional skeletal animation can remain the underlying animation system. The tiling should influence its movement constraints, contact targets, and local directional basis.

### 7.2 Local movement basis

At the character's current hierarchy location, obtain nearby geometric directions from the actual neighbour relationships.

Potential inputs:

- Centre-to-centre neighbour vectors.
- Edge tangent directions.
- Edge normal directions.
- Local tile orientation.
- Nearby tile boundaries.
- Contact surface geometry.

Do not assume that the resulting directions form an orthogonal basis or a regular lattice.

A movement request can be expressed using available local directions.

Conceptually:

```cpp
struct FLocalMovementDirection
{
    FVector2D Direction;
    float AvailableDistance;

    int64 NeighbourNodeId;
    int32 SourceEdgeIndex;
};
```

The movement controller can combine valid local directions, subject to collision, reachability, and character constraints.

### 7.3 Character state

Track both world-space and hierarchy-space state.

```cpp
struct FTilingCharacterState
{
    FHierarchyAddress CurrentLocation;

    FVector WorldPosition;
    FRotator WorldOrientation;

    FVector2D LocalPosition;

    TArray<FLocalMovementDirection> LocalDirections;
};
```

The local movement directions should be refreshed when the character enters a new relevant region or when nearby geometry changes.

### 7.4 Root movement

The root controller should:

1. Read the current local movement directions.
2. Interpret player input relative to the available directions.
3. Resolve the requested movement against collision and local geometry.
4. Move continuously in world space.
5. Detect boundary crossings.
6. Update the hierarchy address.
7. Rebuild the local movement basis when needed.

The character should be able to move through the irregular geometry without snapping to tile centres.

### 7.5 Foot placement

Foot placement should be informed by nearby tile surfaces and boundaries.

For each foot:

- Find valid local contact surfaces.
- Evaluate possible support positions.
- Prefer stable contact locations.
- Orient the foot relative to the local surface and relevant edge directions.
- Avoid placements that intersect invalid geometry or unsupported gaps.

The goal is not to force every foot onto an edge. The geometry should determine whether a surface interior, edge, or vertex is the appropriate contact.

### 7.6 Hand placement

Hand targets should be generated from reachable local geometry.

Potential targets include:

- Suitable edge segments.
- Vertices.
- Surface contact points.
- Neighbouring tile boundaries.

The hand IK system should consider:

- Reach distance.
- Local tile orientation.
- Surface normal.
- Edge tangent.
- Collision.
- Body balance.

This allows climbing, bracing, reaching, and other movements to respond to the actual tiling.

### 7.7 Body orientation and balance

The character's body orientation should be influenced by:

- Current movement direction.
- Support foot positions.
- Hand contacts.
- Local surface orientation.
- Nearby tile boundaries.

Use Unreal's existing animation and IK systems where useful. The tiling-aware system should supply constraints and targets rather than replace every animation component.

## 8. Data and runtime performance

### 8.1 Separate persistent geometry from visible geometry

The full mathematical hierarchy may be much larger than the currently visible region.

Do not instantiate every hierarchy node as an Actor.

Use compact data structures for geometry and hierarchy. Create rendering or collision representations only where required.

### 8.2 Caching

Cache:

- Substitution results.
- Child transforms.
- Neighbour relationships.
- Edge correspondences.
- World-space bounds.
- Hierarchy lookup results.
- Local character movement directions.

Cache keys should include the relevant tile type, orientation, hierarchy level, and stable identity.

### 8.3 Precision

Use a consistent coordinate strategy.

Recommended approach:

- Exact or symbolic geometry for substitution and edge matching wherever feasible.
- Double-precision CPU calculations for large-scale world transforms where needed.
- Camera-relative or local coordinates for GPU rendering.
- Unreal's large-world coordinate facilities where appropriate.

Avoid using ordinary single-precision world coordinates as the only source of truth for a very large hierarchical world.

## 9. WebAssembly and WebGPU target

Unreal Engine 5.9 introduces an experimental browser deployment path using WebAssembly and WebGPU.

Treat browser deployment as a secondary target during initial development.

Important constraints:

- The browser target is experimental.
- Supported rendering features differ from desktop rendering.
- Some advanced UE rendering features are unavailable.
- Browser memory and GPU limits need to be considered.
- Performance must be profiled independently from the desktop build.

The CPU-side C++ project is compiled for the WebAssembly target. HLSL shaders are handled through Unreal's shader compilation and rendering pipeline for the target graphics API.

Do not assume that custom HLSL is itself compiled into WebAssembly.

Keep the geometry and navigation systems independent of platform-specific rendering code.

## 10. Implementation milestones

### Milestone 1 — Validate the actual Hat geometry

- Implement canonical Hat geometry.
- Implement H/T/P/F metatile definitions (level 1).
- Implement validated supertile substitution rules (1-supertiles at level 2 and above).
- Verify child placement and orientation.
- Render several hierarchy levels.
- Test shared-edge matching.

**Acceptance:** Adjacent tiles match geometrically, and the generated hierarchy agrees with the selected reference construction.

### Milestone 2 — Neighbour and displacement engine

- Build edge adjacency.
- Identify neighbouring nodes.
- Calculate actual relative transforms.
- Calculate geometric displacement vectors.
- Test transformations across multiple metatile (H/T/P/F) and supertile types and orientations.

**Acceptance:** Neighbour transitions and displacement vectors are derived from geometry and pass consistency tests.

### Milestone 3 — Hierarchical location and navigation

- Implement hierarchy addresses.
- Implement world-to-hierarchy lookup.
- Implement spatial indexing.
- Implement high-level neighbour navigation.
- Implement coarse-to-fine route refinement.
- Test boundary crossing.

**Acceptance:** A world-space destination can be mapped to a hierarchy address, and a route can be refined through the hierarchy without relying on a regular grid.

### Milestone 4 — Unreal GPU renderer

- Integrate the geometry data with Unreal Engine 5.9.
- Implement an initial procedural renderer.
- Create custom HLSL shaders.
- Add hierarchical LOD.
- Profile CPU and GPU costs.
- Evaluate instancing or custom vertex factory approaches.

**Acceptance:** A large tiling region renders correctly, with higher detail around the camera.

### Milestone 5 — Tiling-aware character

- Implement local movement direction queries.
- Connect movement input to local directions.
- Implement continuous movement and boundary crossing.
- Add foot contact queries.
- Add hand contact queries.
- Add IK targets and body orientation constraints.

**Acceptance:** The character can move and articulate in response to actual local tiling geometry, including irregular directions in the level 5–8 vicinity.

### Milestone 6 — Browser deployment

- Build the simplest working WebAssembly/WebGPU version.
- Validate custom shader compatibility.
- Measure browser memory and rendering performance.
- Reduce detail and workload where necessary.
- Test character interaction in the browser build.

**Acceptance:** A reduced but functional version runs in a supported browser environment.

## 11. Core engineering rules

1. The actual Einstein Hat construction is the source of truth.
2. Do not assume a constant scale factor between hierarchy levels.
3. Do not infer geometric displacement from tile population counts.
4. Derive neighbours from shared boundaries and validated transforms.
5. Keep hierarchy generation, navigation, rendering, and character movement separate.
6. Keep the hierarchy recursive and generic.
7. Use high-level navigation for large movements and refine routes through actual lower-level geometry.
8. Use levels 5–8 as the important local character vicinity target.
9. Use finer geometry to refine hand and foot contacts where needed.
10. Let actual tiling geometry determine movement directions and contact constraints.
11. Keep C++ geometry authoritative; use HLSL for GPU rendering and suitable GPU-side processing.
12. Validate each stage against geometric tests before optimizing it.

## 12. First implementation priority

The first deliverable should be a small, independently testable Einstein Hat geometry and adjacency module.

It should generate a known patch of the actual tiling, identify its metatile and supertile hierarchy, match shared edges, and calculate neighbour transforms.

Only after those results are validated should the project build its navigation vectors, GPU renderer, and character movement system on top of them.

This avoids building the rendering and animation systems around an incorrect assumption about the underlying geometry.


How to Keep Halves Exact Without Rounding
Count half-steps directly as integers (h, k): If 1 step in your counter equals 0.5 (for h) or 0.5 * sqrt(3) (for k), then h = 3 means $\frac{3}{2} = 1.5$ with zero rounding—no division needed during addition, subtraction, or exact equality checks (h1 == h2 && k1 == k2).
Watch the parity when multiplying/rotating: Because $\sqrt{3} \cdot \sqrt{3} = 3$, multiplying two expressions with half-$\sqrt{3}$ terms produces integer multiples of $\frac{3}{2}$ or $\frac{1}{4}$ if you aren't careful with denominators. Keeping the denominator fixed (e.g., half-units vs. quarter-units if needed) prevents accidental truncation.
Convert once at the FTransform boundary: Only when building the float transform for UInstancedStaticMeshComponent do you scale into Unreal world units:
float coord = (0.5f * h + 0.5f * k * Sqrt3) * BaseScale; (or precompute 0.5f * BaseScale and 0.5f * Sqrt3 * BaseScale).

#Important note about coordinates:
Remember this! Keep the number of halves and sqrt3 halves to keep the lossless precision. Either pack some ints or on a bit level to ensure this happens!