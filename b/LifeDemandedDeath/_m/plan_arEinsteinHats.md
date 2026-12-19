# EinsteinHatTiler — Basic Shader & Pipeline Specification

> **Terminology (following Smith, Myers, Kaplan & Goodman-Strauss, “An aperiodic monotile”, arXiv:2303.10798):**
> - **Level -1 — Kite:** the underlying kite decomposition of the hat (implementation convention used in this document).
> - **Level 0 — Hat:** the 13-sided hat polykite.
> - **Level 1 — Metatile:** one of the four clusters of hats: **H** (4 hats), **T** (1 hat), **P** (2 hats), **F** (2 hats).
> - **Level 2 and above — Supertile:** an **n-supertile** is the node at hierarchy level \(n+1\), with \(n \ge 1\). A **1-supertile** (level 2) is a substitution cluster of metatiles; a **2-supertile** (level 3) is a cluster of 1-supertiles; and so on. This is the paper’s “level-\(n\) supertile”.
>
> “Metahat”/“meta-hat”, “meta-metahat”/“meta-meta-hat”, and “m\(_n\)Hat” are not used: **metatile** is reserved for level 1 and **supertile** for levels 2 and above.

## Center anchors and Blender inspection stack

The origin of a Hat-family node is **not** its bounding-box midpoint, polygon centroid, or the mean of all its descendant vertices. It is chosen recursively from its children:

1. A **Kite center** is the midpoint of the Kite's two opposite tip vertices (the longer diagonal in the canonical four-vertex Kite). The Hat's eight Kite polygons and their stable local indices are the canonical level -1 data.
2. For any node, compute the arithmetic mean of its **immediate child centers**. Its center child is the child whose center is nearest to that mean. Equal-distance ties use the stable source child index in descending order for the H construction, preserving `H4 → H0`, `H3 → H1`, `H2 → H2`, `H1 → H3`.
3. The node's own center anchor is the center of that selected child; repeat down the tree. Thus a Hat's anchor is the center of its most-central Kite, a metatile's anchor is the recursively selected Hat anchor, and an n-supertile's anchor is recursively selected through its child tiles down to a Kite. Slot 0 denotes this center child at each level.
4. Translate the entire node by the negative of that recursive anchor so its anchor is exactly `(0,0)` in its local XY frame. Do not recenter separately by each level's outline or bounding box. Keep all planar child transforms unchanged relative to one another.

**Variant/rotation invariant:** every canonical Hat variant is expressed in this same anchor-relative frame. Its recursive center must be `(0,0)` before any orientation is applied. Apply rotation about that local origin (equivalently, rotate each child offset about `(0,0)`); never rotate around the world origin and then compensate with a bounding-box/centroid translation, and never lay alternative variants out at different X coordinates in the geometry asset. A preview may use a camera or separate display layer, but the geometry pivot remains at `(0,0,0)` for every variant. Store the discrete orientation as the transform/variant ID, rather than baking an unrelated translation into its vertices.

The Blender inspection stack is a visualization of that one shared XY anchor: show the selected Kite above its Hat at `(0,0,+3)`, the Hat at `(0,0,0)`, then H, T, P, and F metatiles at `(0,0,-4)`, `(0,0,-8)`, `(0,0,-12)`, and `(0,0,-16)` respectively. These are display-only separations; parent/child geometry remains 2D and Z does not participate in tiling, adjacency, or hierarchy math. In the scene, mark each recursive center path and show a vertical guide through XY `(0,0)`.

`E` is not one of the four Hat metatile types defined here; the fourth type is **F**. If a scene uses `E`, it must be explicitly documented as an alias or a new tile family, never silently substituted for F.

The eight Kite coordinates are adapted from the [Hat-from-kites SVG](https://github.com/christianp/aperiodic-monotile/blob/main/hat-monotile-kites.svg) and rotated 180° to match the local Hat vertex order. The current Python/Blender scene is a development asset: it must pass exact child-union/edge checks before any H or supertile is described as a valid tiling. Centering correctness does not certify a parent's outline or substitution placement.

## Overview

`EinsteinHatTiler` renders aperiodic Einstein hat monotilings in **Unreal Engine** targeting **WebAssembly (Wasm)** with a single master material and per-instance custom data. Instead of compiling 24 material permutations or pre-baking 24× texture sets, the shader reads a compact per-instance state (`variant` `0..23`, fill/section IDs, and flags) and applies shared textures, procedural fills, or baked masks cleanly.

---

## Design Goals

* **Minimal shader permutations:** One master material drives all 24 variants (12 rotations in $30^\circ$ steps $\times$ 2 mirror states) and shared fill types.
* **No per-pixel edge loops:** Pre-bake hat silhouettes, kite masks, or SDFs into textures/masks rather than evaluating 13 edges per pixel in HLSL/material graphs.
* **Decoupled geometry and fill:** Keep 24-variant orientation/chirality separate from surface fills (textures, noise/patterns, or programmatically generated maps) so memory and Wasm/pak sizes stay small.
* **LOD-friendly:** Pair with screen-size/LOD gating in C++/Wasm so distant or sub-pixel clusters do not over-expand or waste fragment cycles.
* **Exact hierarchical core:** Hierarchy addresses use mixed-radix `uint64_t` encoding and all CPU-side tiling geometry uses lossless exact integer lattice coordinates; floats appear only at the Unreal conversion boundaries.

## Optional Spectre Output Backend

The Spectre is a separate output path from the Hat H/T/P/F hierarchy. Do not treat it as a Hat polygon with a cosmetic outline change, and do not apply the H/T/P/F substitution rules to Spectre tiles.

### Conversion and generation stages

1. **Keep the Hat-family canonical model.** Store the Hat's 13-sided polygon and its underlying `Tile(a,b)` edge-family representation separately. The Hat is `Tile(1, sqrt(3))`; it is not already the Spectre.
2. **Construct the equilateral intermediate.** Build `Tile(1,1)` from the canonical 14-edge boundary representation, including its collinear split vertex. Change the two edge-length classes according to the published Hat/turtle continuum construction; preserve the vertex and edge correspondence instead of applying an arbitrary uniform scale to the Hat.
3. **Apply a Spectre edge rule.** Replace the 14 unit edges of `Tile(1,1)` with oriented copies of a selected smooth, non-straight curve. The published construction alternates the curve orientation at the two alternating vertex-angle classes (multiples of 90 degrees and multiples of 120 degrees). Reject curves that self-intersect or fail to produce a topological disk. Preserve the 14 distinguished vertices as tiling vertices.
4. **Switch to the Spectre substitution grammar.** Use two parent kinds: one Spectre (`S`) and the two-Spectre Mystic compound (`M`). The published substitutions are `S -> M + 7 S` and `M -> M + 6 S` (nine and eight individual Spectres respectively when the two Spectres in each Mystic are counted). These are new rules with four key boundary points; they are not H/T/P/F children or H/T/P/F metatiles.
5. **Generate placement from key points.** Carry the four key points on each Spectre/Mystic parent through substitution. Place the closed chain of neighboring Spectres and Mystics by matching shared key points and their required orientations, then derive the next cluster's four key points. Do not infer a single scale factor or construct higher nodes by uniformly scaling a prior outline: the paper notes these cluster rules are not rigid motions plus uniform scaling.
6. **Validate the output correspondence.** Check non-overlap and boundary closure; confirm the curved-edge patch has the same tiling vertices as its `Tile(1,1)` proxy; and confirm the resulting tilings correspond to chiral `Tile(1,1)` tilings. A Spectre tiling is strictly chiral: allowing reflections does not introduce mixed-handed tilings.

### Hierarchy and size trade-off

The Spectre grammar has **two substitution parent kinds** (`S` and `M`) compared with the Hat grammar's four (`H`, `T`, `P`, `F`). This reduces the number of parent categories the Spectre backend must represent. It does **not** establish fewer individual tile instances or fewer hierarchy generations: the two substitutions produce different child counts, and the Spectre cluster shapes are not related by one uniform scale. Keep separate type tags, substitution tables, key-point data, and hierarchy-ID encoding for Spectre/Mystic; the existing H/T/P/F 2-bit root type cannot identify them safely.

For rendering, use the `Tile(1,1)` polygon as the topological placement proxy and apply the chosen curved edge profile at the mesh boundary. This keeps hierarchy lookup and shared-vertex checks on a finite canonical representation while allowing the displayed Spectre edge to be curved. The curve/profile identifier and chirality orientation belong in the tile instance data.

**Primary sources:** [Smith, Myers, Kaplan & Goodman-Strauss, *A chiral aperiodic monotile*, especially Sections 2 and Appendix A](https://arxiv.org/abs/2305.17743); [the authors' Spectre resources and source-code link](https://cs.uwaterloo.ca/~csk/spectre/). The Hat-family edge continuum is introduced in [*An aperiodic monotile*](https://arxiv.org/abs/2303.10798).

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



## C++ Architecture: Mixed-Radix IDs and Lossless Exact Coordinates

This section is the authoritative C++ design for hierarchy identity and tiling geometry. It replaces the earlier fixed-bit-field sketches. All tiling logic uses integer arithmetic only. Floating point appears only at two engine boundaries: `ExactToWorldFTransform` (exact -> Unreal) and `WorldToExactLattice` (Unreal query -> quantized exact grid point).

The snippets assume `<cstdint>`, `<cassert>`, `<cmath>`, `<cfloat>`, `<limits>`, `<optional>`, and `<boost/multiprecision/cpp_int.hpp>` (`boost::multiprecision::int256_t`).

### 1. Shared H/T/P/F type and radices

`ESupertileType` is the 2-bit H/T/P/F type code shared by both metatiles and supertiles: at level 1 it is the metatile type, and at level 2 and above it is the supertile type. Hat is not an H/T/P/F type; it is the level-0 child selected by a metatile's radix.

```cpp
enum class ESupertileType : uint8_t
{
    H = 0,
    T = 1,
    P = 2,
    F = 3
};

// Level L >= 2 -> level L - 1: number of children of a supertile parent.
constexpr uint32_t SupertileRadix(ESupertileType ParentType)
{
    switch (ParentType)
    {
    case ESupertileType::H: return 10;
    case ESupertileType::T: return 1;   // single child: multiply by 1, consume 0 bits
    case ESupertileType::P: return 5;
    case ESupertileType::F: return 6;
    }
    return 0;
}

// Level 1 -> level 0: number of hats in a metatile parent.
constexpr uint32_t MetatileRadix(ESupertileType ParentType)
{
    switch (ParentType)
    {
    case ESupertileType::H: return 4;
    case ESupertileType::T: return 1;
    case ESupertileType::P: return 2;
    case ESupertileType::F: return 2;
    }
    return 0;
}

// Level is the hierarchy level of the parent node.
constexpr uint32_t RadixForParent(ESupertileType ParentType, int32_t ParentLevel)
{
    return ParentLevel >= 2 ? SupertileRadix(ParentType)
                            : MetatileRadix(ParentType);
}
```

A validated substitution table must supply the children in a fixed slot order `0 .. Radix-1`:

```cpp
struct ExactLatticeVec2
{
    int64_t hx, kx, hy, ky;
    // x = (hx + kx*sqrt(3)) / 2
    // y = (hy + ky*sqrt(3)) / 2
};

struct FExactChildPlacement
{
    ESupertileType ChildType;         // type at the child level (unused for a hat child)
    uint8_t RelativeVariant;          // 0..23: child frame expressed in the parent frame
    ExactLatticeVec2 OriginInParent;  // exact child origin in parent canonical coordinates
};

class FExactSubstitutionTable
{
public:
    uint32_t NumChildren(ESupertileType ParentType, int32_t ParentLevel) const;
    const FExactChildPlacement& Get(ESupertileType ParentType, int32_t ParentLevel, uint32_t Slot) const;
};
```

For a parent at level `>= 2`, the entry counts are H = 10, T = 1, P = 5, F = 6, and `ChildType` is the metatile/supertile type of the selected child. For a parent at level 1, the entry counts are H = 4, T = 1, P = 2, F = 2, and the selected child is a hat whose orientation/placement is in `RelativeVariant` / `OriginInParent`.

### 2. Mixed-radix 64-bit `HatHierarchyId`

`HatHierarchyId` is one `uint64_t raw` with this layout:

```text
bits [1:0]    RootType    2 bits   ESupertileType of the root node
bit  [2]      bEndsAtHat  1 bit    1 = final digit is metatile->hat; 0 = path stops at level >= 1
bits [7:3]    Depth       5 bits   number of encoded mixed-radix digits (0..31)
bits [63:8]   Payload     56 bits  mixed-radix digits, root choice least-significant
```

The payload is 56 bits (`MaxPayload = (1ULL << 56) - 1`). The single `bEndsAtHat` bit disambiguates a complete root-to-hat address from a partial root-to-node prefix (without it, a prefix ending at a metatile could be mistaken for a full leaf address with missing lower digits). Two interpretations share this one representation:

- **Full leaf address:** root at hierarchy level `N >= 1`, `Depth = N`, `bEndsAtHat = 1`. The `N` digits select the child at each step from the root down to a hat at level 0. `EvaluateHierarchyToExact` accepts only full leaf addresses.
- **Partial node address:** root at level `RootLevel` down to `TargetLevel >= 1`, `Depth = RootLevel - TargetLevel`, `bEndsAtHat = 0`. All steps are supertile->child steps (the last parent is at level 2 selecting a level-1 metatile). `Depth = 0` addresses the root node itself.

The `Depth` limit is 31. The payload capacity is path-dependent because T contributes radix 1: a T step consumes zero payload bits. An all-H leaf path fits 17 digits in 56 bits (`4 * 10^16 = 40000000000000000`); many mixed H/T/P/F paths fit 22+ levels depending on their radix product, and T-heavy paths can use the full 31-level depth field with little or no payload. The encoder must reject overflow instead of wrapping, so every representable ID decodes with zero overflow.

#### Encoding and decoding order

Because the radix at each step depends on the parent type, and the parent type is determined by the slot chosen at that step, the root-child choice must be the least-significant mixed-radix digit. Over digits `Slot[0]` (root step) through `Slot[D-1]` (deepest step), with radices `R[0..D-1]`:

```cpp
// Top-down place-value form:
uint64_t Key = 0;
uint64_t Place = 1;
for (uint32_t i = 0; i < Depth; ++i)
{
    if (Radix[i] > 1 && Place > (MaxPayload - Slot[i]) / Radix[i]) return false; // overflow
    Key += uint64_t(Slot[i]) * Place;
    Place *= uint64_t(Radix[i]);
}

// Equivalent Horner form, folding from the deepest step back to the root:
// for (int32_t i = Depth - 1; i >= 0; --i) Key = Key * Radix[i] + Slot[i];
```

Decoding top-down is then exactly the requested rule:

```cpp
uint64_t Key = Payload;
for each step from root down:
    if (Radix > 1)
    {
        Slot = uint32_t(Key % Radix);
        Key  /= Radix;
    }
    else
    {
        Slot = 0; // T: multiply by 1 and consume 0 bits; Key unchanged
    }
```

This gives root-first slots without needing a type table for the lower levels, and leaves `Key == 0` after the final step of a valid ID.

#### `HatHierarchyId` interface

```cpp
struct HatHierarchyId
{
    static constexpr uint64_t kInvalidRaw = ~uint64_t(0);
    static constexpr uint32_t kPayloadBits = 56;
    static constexpr uint64_t kMaxPayload = (uint64_t(1) << kPayloadBits) - 1;

    uint64_t raw = kInvalidRaw;

    constexpr ESupertileType RootType() const { return ESupertileType(raw & 0x3u); }
    constexpr bool bEndsAtHat() const { return ((raw >> 2) & 0x1u) != 0; }
    constexpr uint32_t Depth() const { return uint32_t((raw >> 3) & 0x1Fu); }
    constexpr uint64_t Payload() const { return raw >> 8; }
    constexpr bool IsValid() const { return raw != kInvalidRaw; }

    static constexpr HatHierarchyId Pack(ESupertileType RootType, bool bEndsAtHat,
                                         uint32_t Depth, uint64_t Payload)
    {
        return HatHierarchyId{
            uint64_t(RootType) | (uint64_t(bEndsAtHat) << 2) |
            (uint64_t(Depth) << 3) | (Payload << 8)};
    }
};
```

### 3. Exact lattice coordinates: half-step counts with a parity invariant

All tile vertices, child origins, edge vectors, and polygon tests live in the ring `Z[zeta]`, `zeta = exp(i*pi/6) = sqrt(3)/2 + i/2`, which is closed under 30-degree rotation and reflection. It is represented losslessly by the integer half-step counts of `ExactLatticeVec2` (defined above so that `FExactChildPlacement` can store it by value):

- `x = (hx + kx*sqrt(3)) / 2`
- `y = (hy + ky*sqrt(3)) / 2`

A valid canonical coordinate must satisfy the parity invariant

```cpp
constexpr bool IsCanonical(const ExactLatticeVec2& P)
{
    return ((P.hx - P.ky) % 2 == 0) && ((P.hy - P.kx) % 2 == 0);
}
```

The invariant is mandatory, not optional. It reflects that `x` and `y` are coupled components of one point in `Z[zeta]`. If the four integers were independent, `Z + Z*sqrt(3)` would be dense in the plane and would not be a discrete lattice at all. Together with the parity invariant, the representation is a genuine exact lattice closed under all 12 rotations and reflections. Quarter-step counts are equivalent (multiply all four integers by 2); the half-step form is kept because it matches the Unreal boundary formula directly.

Exact addition and subtraction are component-wise integer operations. Variant application rotates by repeated exact 30-degree steps:

```cpp
inline ExactLatticeVec2 AddExact(const ExactLatticeVec2& A, const ExactLatticeVec2& B)
{
    return {A.hx + B.hx, A.kx + B.kx, A.hy + B.hy, A.ky + B.ky};
}

inline ExactLatticeVec2 SubExact(const ExactLatticeVec2& A, const ExactLatticeVec2& B)
{
    return {A.hx - B.hx, A.kx - B.kx, A.hy - B.hy, A.ky - B.ky};
}

using Wide = boost::multiprecision::int256_t;

inline int64_t ToInt64Checked(const Wide& V)
{
    assert(V >= std::numeric_limits<int64_t>::min() &&
           V <= std::numeric_limits<int64_t>::max());
    // In production, replace assert with an error/overflow result instead of truncating.
    return static_cast<int64_t>(V);
}

inline int64_t HalfExact(const Wide& N)
{
    assert(N % 2 == 0); // exact because IsCanonical(P) holds
    return ToInt64Checked(N / 2);
}

inline ExactLatticeVec2 Rotate30Exact(const ExactLatticeVec2& P)
{
    // cos(30) = sqrt(3)/2, sin(30) = 1/2.
    // Numerators are always even when IsCanonical(P) holds.
    const Wide N_hx = Wide(3) * P.kx - P.hy;
    const Wide N_kx = Wide(P.hx) - P.ky;
    const Wide N_hy = Wide(P.hx) + Wide(3) * P.ky;
    const Wide N_ky = Wide(P.kx) + P.hy;
    return {HalfExact(N_hx), HalfExact(N_kx), HalfExact(N_hy), HalfExact(N_ky)};
}

// Mirror across the Y axis: (x, y) -> (-x, y), matching the existing Variant>=12 convention.
inline ExactLatticeVec2 MirrorYExact(const ExactLatticeVec2& P)
{
    return {-P.hx, -P.kx, P.hy, P.ky};
}

// Variant 0..11: R(30*k) counter-clockwise. Variant 12..23: mirror Y, then R(30*k).
inline ExactLatticeVec2 ApplyVariantExact(ExactLatticeVec2 P, uint8_t Variant)
{
    if (Variant >= 12) P = MirrorYExact(P);
    const uint8_t K = Variant % 12;
    for (uint8_t i = 0; i < K; ++i) P = Rotate30Exact(P);
    return P;
}
```

For `x = (hx + kx*sqrt(3))/2`, `y = (hy + ky*sqrt(3))/2`, the 30-degree step above expands to `x' = x*sqrt(3)/2 - y/2`, `y' = x/2 + y*sqrt(3)/2`; the `sqrt(3)*sqrt(3) = 3` terms resolve to the integer numerators shown, and parity guarantees exact halving. No `float`, `double`, `sin`, or `cos` occurs anywhere in this code.

Variant composition is the dihedral group `D12` (12 rotations x 2 mirror states). With `v = k + 12*m`, `k in 0..11`, `m in {0,1}`:

```cpp
inline uint8_t ComposeVariant(uint8_t A, uint8_t B) // A after B
{
    const int ka = A % 12, kb = B % 12;
    const bool ma = A >= 12, mb = B >= 12;
    int k = (ka + (ma ? -kb : kb)) % 12;
    if (k < 0) k += 12;
    return uint8_t(k + ((ma ^ mb) ? 12 : 0));
}

inline uint8_t InverseVariant(uint8_t V)
{
    const int k = V % 12;
    return V >= 12 ? V : uint8_t((12 - k) % 12);
}
```

### 4. Exact arithmetic for half-plane tests

Containment tests compare exact quantities in `Q(sqrt(3))`. For vectors `U` and `V` in half-step coordinates:

```text
cross(U, V) = Ux*Vy - Uy*Vx = (A + B*sqrt(3)) / 4
A = U.hx*V.hy + 3*U.kx*V.ky - U.hy*V.hx - 3*U.ky*V.kx
B = U.hx*V.ky + U.kx*V.hy - U.hy*V.kx - U.ky*V.hx
```

The positive denominator 4 is irrelevant to the sign. Use wide integers for `A` and `B`, then an exact sign test for `A + B*sqrt(3)`:

```cpp
inline int SignExact(Wide A, Wide B)
{
    if (A == 0 && B == 0) return 0;
    if (A >= 0 && B >= 0) return 1;
    if (A <= 0 && B <= 0) return -1;
    const Wide AA = A * A;
    const Wide BB3 = 3 * B * B;
    if (A > 0) return (AA > BB3) ? 1 : -1; // A > 0, B < 0
    return (AA < BB3) ? 1 : -1;            // A < 0, B > 0
}

inline int CrossSignExact(const ExactLatticeVec2& U, const ExactLatticeVec2& V)
{
    const Wide A = Wide(U.hx) * V.hy + Wide(3) * U.kx * V.ky
                 - Wide(U.hy) * V.hx - Wide(3) * U.ky * V.kx;
    const Wide B = Wide(U.hx) * V.ky + Wide(U.kx) * V.hy
                 - Wide(U.hy) * V.kx - Wide(U.ky) * V.hx;
    return SignExact(A, B);
}
```

`SignExact` is exact because `sqrt(3)` is irrational: when `A` and `B` have opposite signs, `A + B*sqrt(3)` has the sign of `A^2 - 3B^2` (flipped when `A < 0`). This is the only numeric predicate needed for exact point-in-polygon tests. No epsilon tolerance is used.

Every canonical polygon (Hat, H/T/P/F metatile, or supertile) is stored as exact `ExactLatticeVec2` vertices and pre-triangulated into counter-clockwise exact triangles:

```cpp
struct FExactTriangle { ExactLatticeVec2 A, B, C; };
struct FExactPolygon { TArray<FExactTriangle> Triangles; };

// Canonical exact polygons, generated/validated with the substitution data.
const FExactPolygon& CanonicalHatPolygon();                              // level 0 hat (or kite sub-triangles)
const FExactPolygon& CanonicalTilePolygon(int32_t Level, ESupertileType Type); // level 1 metatile, level >= 2 supertile

inline bool ContainsExactCCW(const FExactTriangle& T, const ExactLatticeVec2& P)
{
    return CrossSignExact(SubExact(T.B, T.A), SubExact(P, T.A)) >= 0 &&
           CrossSignExact(SubExact(T.C, T.B), SubExact(P, T.B)) >= 0 &&
           CrossSignExact(SubExact(T.A, T.C), SubExact(P, T.C)) >= 0;
}

inline bool ContainsExact(const FExactPolygon& Poly, const ExactLatticeVec2& P)
{
    for (const FExactTriangle& T : Poly.Triangles)
        if (ContainsExactCCW(T, P)) return true;
    return false;
}
```

Boundary points belong to several polygons; the inverse lookup resolves them deterministically by choosing the lowest slot index (or by layering the movement-direction/previous-node tie-break described in the navigation sections).

### 5. `EvaluateHierarchyToExact` - deterministic top-down forward evaluation

World positions are never stored per tile. The exact leaf origin and orientation are derived directly from the root-to-leaf `HatHierarchyId` by walking top-down and accumulating the precomputed child origins from the substitution table.

```cpp
bool EvaluateHierarchyToExact(const HatHierarchyId& Id,
                              ExactLatticeVec2& OutPos,
                              uint8_t& OutVariant)
{
    if (!Id.IsValid() || !Id.bEndsAtHat()) return false;

    const uint32_t N = Id.Depth();
    if (N == 0 || N > 31) return false;

    uint64_t Key = Id.Payload();
    ESupertileType Parent = Id.RootType();

    ExactLatticeVec2 Pos{0, 0, 0, 0}; // canonical root origin
    uint8_t Orient = 0;               // canonical root frame, variant identity

    for (int32_t Level = int32_t(N); Level >= 1; --Level)
    {
        const uint32_t Radix = RadixForParent(Parent, Level);

        uint32_t Slot = 0;
        if (Radix > 1)
        {
            Slot = uint32_t(Key % Radix);
            Key /= Radix;
        }
        // Radix == 1 (T): Slot is 0, multiply by 1, consume 0 bits.

        const FExactChildPlacement& Child = SubstitutionTable.Get(Parent, Level, Slot);

        // Child origin is expressed in the parent's canonical frame; rotate it by the
        // accumulated parent orientation, then add it in the root frame.
        Pos = AddExact(Pos, ApplyVariantExact(Child.OriginInParent, Orient));
        Orient = ComposeVariant(Orient, Child.RelativeVariant);

        if (Level > 1)
            Parent = Child.ChildType; // level-1 children are terminal hats
    }

    if (Key != 0) return false; // malformed payload for this depth

    OutPos = Pos;
    OutVariant = Orient; // 0..23
    return true;
}
```

Properties:

- **Deterministic:** starts at the canonical root origin and identity orientation, and each level uses the fixed child order from the validated substitution table.
- **Top-down:** the root-child slot is peeled with `Key % Radix` first; `T` steps leave `Key` unchanged.
- **Storage-free:** no world-space or per-tile position cache is needed. Only the fixed per-level substitution placements (`OriginInParent`, `RelativeVariant`) are precomputed.
- **Leaf-kite extension:** when kite-level detail is required, the final hat's canonical kite list is stored as exact child placements too; the same walk continues for the extra kite sub-level, returning `OutPos`/`OutVariant` of that kite. `Variant` still describes the containing hat orientation.

### 6. `ExactToWorldFTransform` - the only exact-to-real boundary

This is the only place where real arithmetic and Unreal types are allowed. It converts the exact root-frame origin to Unreal world units and builds the transform for `UInstancedStaticMeshComponent`.

```cpp
FTransform ExactToWorldFTransform(const ExactLatticeVec2& Pos,
                                  uint8_t Variant,
                                  double BaseScale)
{
    static constexpr double kSqrt3 = 1.7320508075688772935274463415058723669;
    const double Half = 0.5 * BaseScale;
    const double HalfSqrt3 = 0.5 * kSqrt3 * BaseScale;

    const double X = double(Pos.hx) * Half + double(Pos.kx) * HalfSqrt3;
    const double Y = double(Pos.hy) * Half + double(Pos.ky) * HalfSqrt3;

    const uint32_t K = Variant % 12;
    const bool bMirrored = Variant >= 12;

    const FQuat Rotation(FVector::UpVector, (UE_PI / 6.0) * double(K));
    const FVector Translation(X, Y, 0.0);
    const FVector Scale(bMirrored ? -1.0 : 1.0, 1.0, 1.0); // negative X scale = mirror Y before rotation

    return FTransform(Rotation, Translation, Scale);
}
```

`FTransform` composition applies scale, then rotation, then translation, which reproduces `R(30*k) * MirrorY` for `Variant = 12 + k`. Negative scale reverses winding/normal orientation; use the mirrored mesh variant or winding-aware material handling already described for chirality. All loss of exactness is confined to this function.

### 7. `WorldToExactLattice` - quantization boundary for Unreal query points

`ExactLatticeVec2` is the exact representation of tiling vertices and origins. An arbitrary `FVector2D` from Unreal is a floating-point value; it is not an element of `Q(sqrt(3))` and cannot be recovered losslessly as one. `WorldToExactLattice` is therefore a documented quantization boundary, not an inverse of `ExactToWorldFTransform`.

The canonical kite grid is the discrete triangular lattice `Lambda = Z*e0 + Z*e60`, with `e0 = (1, 0)` and `e60 = (1/2, sqrt(3)/2)` in lattice units. Snapping is done to the nearest vertex of `Lambda`, using double only to choose the integer grid vertex; the returned coordinate is exact and satisfies the parity invariant.

```cpp
ExactLatticeVec2 WorldToExactLattice(const FVector2D& WorldXY, double BaseScale)
{
    static constexpr double kSqrt3 = 1.7320508075688772935274463415058723669;
    const double InvScale = 1.0 / BaseScale;
    const double X = double(WorldXY.X) * InvScale;
    const double Y = double(WorldXY.Y) * InvScale;

    // Oblique coordinates: (X,Y) = a*e0 + b*e60 = (a + b/2, b*sqrt(3)/2)
    const double bReal = (2.0 / kSqrt3) * Y;
    const double aReal = X - 0.5 * bReal;
    const int64_t a0 = std::llround(aReal);
    const int64_t b0 = std::llround(bReal);

    // Check the 3x3 neighbourhood to obtain the true nearest Euclidean vertex.
    double BestDist2 = DBL_MAX;
    int64_t BestA = 0, BestB = 0;
    for (int64_t da = -1; da <= 1; ++da)
    for (int64_t db = -1; db <= 1; ++db)
    {
        const int64_t a = a0 + da, b = b0 + db;
        const double dx = (double(a) + 0.5 * double(b)) - X;
        const double dy = (0.5 * kSqrt3 * double(b)) - Y;
        const double D2 = dx * dx + dy * dy;
        // lexicographic tie-break makes the result deterministic
        if (D2 < BestDist2 || (D2 == BestDist2 &&
            (a < BestA || (a == BestA && b < BestB))))
        {
            BestDist2 = D2; BestA = a; BestB = b;
        }
    }

    // Exact half-step form of a*e0 + b*e60:
    // x = a + b/2 = (2a + b)/2, y = b*sqrt(3)/2 = (0 + b*sqrt(3))/2
    return ExactLatticeVec2{2 * BestA + BestB, 0, 0, BestB};
}
```

Important properties and limits:

- The returned `ExactLatticeVec2` is exact and canonical; from this point onward every operation is lossless integer arithmetic.
- This is a nearest-vertex snap to the canonical kite grid, not an arbitrary point in `Z[zeta]`. The full ring `Z[zeta]` is dense in the plane, so "nearest element of `Z[zeta]`" is not well-defined; quantization must always target a chosen discrete grid such as `Lambda`.
- A world query that is not exactly a grid vertex loses its sub-vertex offset at this boundary. For continuous movement or interior point interaction, keep the exact containing-kite origin plus a local offset (e.g. rational barycentric coordinates inside that kite triangle) instead of pretending one snapped vertex preserves arbitrary real precision.
- For queries issued in a rotated/reflected local frame, rotate the snapped exact vector back to that frame with `ApplyVariantExact`; do not re-snap in floating point.

### 8. `ExactToHierarchyId` - top-down inverse recognition in exact integers

This is the inverse of `EvaluateHierarchyToExact` restricted to exact lattice points. It assumes `ExactPos` is expressed in the canonical frame of the root `(RootLevel, RootType)` and lies in the tiling region addressed by that root. It never uses epsilon tests: every containment test is an exact integer sign check from Section 4.

```cpp
std::optional<HatHierarchyId> TryExactToHierarchyId(const ExactLatticeVec2& ExactPos,
                                                    int32_t RootLevel,
                                                    ESupertileType RootType,
                                                    int32_t TargetLevel)
{
    if (RootLevel < 1 || RootLevel > 31 || TargetLevel < 0 || TargetLevel > RootLevel)
        return std::nullopt;

    const uint32_t NumDigits = uint32_t(RootLevel - TargetLevel);
    const bool bEndsAtHat = (TargetLevel == 0);

    uint8_t Slots[32];
    uint8_t Radices[32];
    uint32_t DigitCount = 0;

    ExactLatticeVec2 PLocal = ExactPos; // point in current parent's canonical frame
    ESupertileType Parent = RootType;

    for (int32_t Level = RootLevel; Level > TargetLevel; --Level)
    {
        const uint32_t Radix = RadixForParent(Parent, Level);
        int32_t ChosenSlot = -1;
        ExactLatticeVec2 ChosenLocal{0, 0, 0, 0};
        ESupertileType ChosenType = Parent;

        for (uint32_t Slot = 0; Slot < Radix; ++Slot)
        {
            const FExactChildPlacement& Child = SubstitutionTable.Get(Parent, Level, Slot);

            // Exact transform of the query point into the child's canonical frame:
            // P_child = R_child^-1 * (P_parent - OriginInParent)
            const ExactLatticeVec2 Delta = SubExact(PLocal, Child.OriginInParent);
            const ExactLatticeVec2 PInChild =
                ApplyVariantExact(Delta, InverseVariant(Child.RelativeVariant));

            // Test against the child's canonical exact polygon (triangulated, no epsilon).
            // Level == 1 selects a hat child; otherwise the child is a metatile/supertile.
            const FExactPolygon& Poly = (Level == 1)
                ? CanonicalHatPolygon()
                : CanonicalTilePolygon(Level - 1, Child.ChildType);

            if (ContainsExact(Poly, PInChild))
            {
                ChosenSlot = int32_t(Slot);
                ChosenLocal = PInChild;
                ChosenType = Child.ChildType;
                break; // deterministic lowest-slot tie-break on shared boundaries
            }
        }

        if (ChosenSlot < 0) return std::nullopt; // query point is not in this root

        Slots[DigitCount] = uint8_t(ChosenSlot);
        Radices[DigitCount] = uint8_t(Radix);
        ++DigitCount;

        PLocal = ChosenLocal;
        if (Level > 1) Parent = ChosenType;
    }

    // Mixed-radix encode root choice as least-significant digit, with overflow check.
    uint64_t Key = 0;
    uint64_t Place = 1;
    for (uint32_t i = 0; i < DigitCount; ++i)
    {
        if (Radices[i] > 1)
        {
            if (Slots[i] >= Radices[i]) return std::nullopt;
            if (Place > (HatHierarchyId::kMaxPayload - Slots[i]) / Radices[i]) return std::nullopt;
            Key += uint64_t(Slots[i]) * Place;
            Place *= uint64_t(Radices[i]);
        }
        else if (Slots[i] != 0)
        {
            return std::nullopt; // T has only slot 0
        }
    }

    return HatHierarchyId::Pack(RootType, bEndsAtHat, DigitCount, Key);
}

// Required convenience signature: returns an invalid ID when recognition fails.
HatHierarchyId ExactToHierarchyId(const ExactLatticeVec2& ExactPos,
                                  int32_t RootLevel,
                                  ESupertileType RootType,
                                  int32_t TargetLevel)
{
    const auto Result = TryExactToHierarchyId(ExactPos, RootLevel, RootType, TargetLevel);
    return Result.value_or(HatHierarchyId{HatHierarchyId::kInvalidRaw});
}
```

Recognition logic:

1. Start at the given root `(RootLevel, RootType)` with the point in the root's canonical frame.
2. At each level compute the parent's radix from `ESupertileType` and the level.
3. For each child slot `0 .. Radix-1`, subtract the child origin, apply the exact inverse child variant, and test the point against the child's canonical triangulated exact polygon.
4. Record the first containing slot (lowest-slot deterministic tie-break on shared boundaries), descend one level, and continue until `TargetLevel`.
5. Encode the root-to-target slot sequence with the same mixed-radix scheme. `TargetLevel == 0` produces a full leaf address with `bEndsAtHat = 1`; `TargetLevel >= 1` produces a partial node address with `bEndsAtHat = 0`.

For a point on a shared edge or vertex, the lowest-slot result is deterministic but may differ from the movement-dependent choice; navigation callers can apply the previous-node/direction tie-break on top of the exact candidate set (collect all containing slots rather than stopping at the first). The exact candidate set has no numerical ambiguity.

### 9. Precision rules summary

1. `HatHierarchyId::raw` is the mixed-radix `uint64_t` above; do not use fixed 2/3-bit fields or separate duplicate bit-layout structs.
2. `ExactLatticeVec2` is the only internal coordinate type; all origins, offsets, rotations, reflections, edge matching, and containment tests are exact integer operations.
3. Variants are composed with exact dihedral-group arithmetic; no trigonometry is used in tiling math.
4. World positions are never stored per tile. `EvaluateHierarchyToExact` reconstructs them top-down from `HatHierarchyId` and the validated substitution table.
5. `double` exists only in `ExactToWorldFTransform` and `WorldToExactLattice`; those are conversion/quantization boundaries, not internal representations.
6. `WorldToExactLattice` snaps to a discrete kite-grid vertex; sub-vertex real precision is not recoverable from a single exact vertex.
7. Polygons are pre-triangulated and tested with exact `Q(sqrt(3))` sign predicates; never use an epsilon tolerance for tiling adjacency or containment.


How the Pieces Split in Unreal EngineMaterial Editor (Nodes $\rightarrow$ HLSL): When you build a material graph in Unreal, the engine translates those nodes into HLSL and compiles that into target GPU/web shader bytecode. You can use a Custom node to drop raw HLSL directly inside a material (or #include a .ush file from a mapped shader directory).   HLSL (.usf / .ush): The actual GPU code that runs per vertex, pixel, or compute thread.   C++ (Glue, Parameters & Render Passes): C++ does not become the per-pixel GPU program. Instead, C++ (and your Wasm/tiler logic) feeds instance data/parameters into materials or registers Global Shaders / Render Dependency Graph (RDG) passes when you want custom compute or render-pass scheduling beyond standard materials.   


What Makes the Most Sense for EinsteinHatTiler
Keep it simple first:

Do your 24-variant / SoA / arena math in C++ / Wasm and push per-instance data (VariantIndex, FillSectionId, RegionOrBorderId, FlagsAndLod, or height/bend parameters) to your instanced mesh/material.

Use a single Material Graph (plus a small Custom HLSL node / .ush include if needed) for base color, roughness, masks, and world-space height/bend shading—rather than jumping straight to custom C++ global shaders unless profiling proves you need a custom compute or RDG pass.

### Some math

## Hierarchical Coordinate Transforms for the Einstein Hat

> The authoritative C++ types and functions are in **C++ Architecture: Mixed-Radix IDs and Lossless Exact Coordinates** above. This section states the exact mathematics behind them. No planar tiling coordinate in this document is a floating-point value.

### 1. Local Coordinate Frames

We work with three nested exact frames:

- **Local hat frame** at level 0  
  Canonical exact coordinates of a single hat (or of a kite from its level -1 decomposition).

- **Metatile / supertile frame** at hierarchy level \( n \)  
  Local exact coordinates of the node of type \( \tau \in \{H,T,P,F\} \) at level \( n \): a **metatile** when \( n=1 \), and an **\((n-1)\)-supertile** when \( n \ge 2 \) (the paper’s “level-\((n-1)\) supertile”).

- **Root frame**  
  Canonical frame of the root node addressed by `HatHierarchyId`; the root origin is fixed and anchored once. There is no per-tile world-space storage.

Every planar coordinate in every frame is an `ExactLatticeVec2`:
\[
x=\frac{h_x+k_x\sqrt{3}}{2},\qquad y=\frac{h_y+k_y\sqrt{3}}{2},\qquad h_x,k_x,h_y,k_y\in\mathbb{Z},
\]
subject to the canonical parity invariant
\[
h_x\equiv k_y\pmod 2,\qquad h_y\equiv k_x\pmod 2.
\]
This is the exact lattice \( \mathbb{Z}[\zeta] \) with \( \zeta=e^{i\pi/6}=\frac{\sqrt{3}}{2}+\frac{i}{2} \). The invariant is what makes the representation closed under \(30^\circ\) rotations and reflections.

### 2. Elementary Orientation Map (Variant \(0\dots 23\))

Let \(v\in\{0,\dots,23\}\). Decompose
\[
k=v\bmod 12,\qquad m=\begin{cases}0&v<12\\1&v\ge 12.\end{cases}
\]
Variant \(v\) applies the reflection \(M_y:(x,y)\mapsto(-x,y)\) when \(m=1\), followed by a counter-clockwise rotation by \(k\cdot30^\circ\).

On exact lattice coefficient vectors \(P=(h_x,k_x,h_y,k_y)\), one exact \(30^\circ\) step is
\[
\begin{aligned}
h_x' &= (3k_x-h_y)/2,\\
k_x' &= (h_x-k_y)/2,\\
h_y' &= (h_x+3k_y)/2,\\
k_y' &= (k_x+h_y)/2.
\end{aligned}
\]
These expressions follow from \(\cos30^\circ=\sqrt{3}/2\), \(\sin30^\circ=1/2\), and \(\sqrt{3}\cdot\sqrt{3}=3\). When \(P\) satisfies the parity invariant every numerator is even, so the division is exact integer division with zero rounding. The reflection is
\[
M_y(h_x,k_x,h_y,k_y)=(-h_x,-k_x,h_y,k_y).
\]
`ApplyVariantExact(P,v)` applies the reflection and then the exact 30-degree step \(k\) times. No floating-point trigonometry occurs.

Variants compose in the exact dihedral group \(D_{12}\): with \(v=k+12m\),
\[
(k_a,m_a)\circ(k_b,m_b)=\bigl(k_a+(-1)^{m_a}k_b \bmod 12,\ m_a\oplus m_b\bigr).
\]
This is `ComposeVariant(A,B)` (A after B). The inverse is `InverseVariant(v)`.

### 3. Hierarchical Composition

A full leaf hierarchy identifier encodes a root-to-leaf sequence of slots
\[
(s_{N-1}, s_{N-2}, \dots, s_1, s_0),
\]
where \(N\) is the root hierarchy level (`Depth = N`, `bEndsAtHat = 1` for a full leaf address). Each slot selects a child in the validated substitution table:

- the root is a node of type `RootType` at level \(N\);
- for parent level \(L\ge2\), \(s_{L-1}\) selects a child of type \(c=\text{ChildType}[L,\tau,s]\) using radix `SupertileRadix(τ)`; the child is a metatile when \(L=2\) and an \((L-2)\)-supertile when \(L>2\);
- the final slot \(s_0\) is selected from a level-1 metatile using radix `MetatileRadix(τ)`; its child is a hat orientation/placement at level 0.

Each table entry stores a precomputed exact child transform relative to its parent:
\[
C=(\text{OriginInParent}\in\text{ExactLatticeVec2},\ \text{RelativeVariant}\in0..23).
\]
There is no affine matrix of floats. The exact top-down recurrence is:
\[
\begin{aligned}
\mathbf{P}_{\text{root}}&=(0,0,0,0), & O_{\text{root}}&=0,\\
\mathbf{P}_{L-1}&=\mathbf{P}_{L}+\operatorname{ApplyVariantExact}(\text{OriginInParent},O_L),\\
O_{L-1}&=\operatorname{ComposeVariant}(O_L,\text{RelativeVariant}).
\end{aligned}
\]
Here \(\mathbf{P}_L\) and \(O_L\) are the accumulated exact root-frame origin and orientation of the current parent. The leaf result is \(\mathbf{P}_0\) and \(O_0\). This is the deterministic accumulation of precomputed level basis offsets performed by `EvaluateHierarchyToExact`; no world positions are stored per tile.

### 4. Inverse Direction (Exact Root Frame \(\to\) Hierarchy)

Given an exact root-frame lattice point \(\mathbf{p}\):

1. Start at the root node `(RootLevel, RootType)` with \(\mathbf{p}\) in the root canonical frame.
2. At each level, for each child slot in `0 .. Radix-1`, subtract the child's `OriginInParent` and apply `InverseVariant(RelativeVariant)` to the point. This expresses the point exactly in the child's canonical frame.
3. Test the exact point against the child's canonical triangulated polygon using the integer `Q(sqrt(3))` orientation predicates (`CrossSignExact`), with no epsilon tolerance.
4. Select the containing child deterministically (lowest slot on shared boundaries), record its slot, and descend until `TargetLevel`.
5. Encode the slot sequence with the mixed-radix `HatHierarchyId`. This is `ExactToHierarchyId`.

Because every legal tiling admits a unique hierarchical decomposition, the sequence of slots is well-defined away from shared boundaries, and boundary ownership is resolved by the deterministic tie-break rule.

### 5. Compact 64-bit Encoding

The old independent 2-bit/3-bit fixed fields are replaced by the mixed-radix layout defined in the architecture section:
\[
\text{raw}_{64}=(\text{Payload}\ll8)\;|\;(\text{Depth}\ll3)\;|\;(\text{bEndsAtHat}\ll2)\;|\;\text{RootType}.
\]
`RootType` is 2 bits, `bEndsAtHat` is 1 bit, `Depth` is 5 bits, and `Payload` is 56 bits. The payload is a mixed-radix integer driven by the parent `ESupertileType` with supertile radices H=10, T=1, P=5, F=6 and metatile-to-hat radices H=4, T=1, P=2, F=2. T steps multiply by 1 and consume zero payload bits. Encoding checks for overflow; no valid ID can wrap or alias another ID. The root choice is the least-significant mixed-radix digit so that top-down decoding peels it first with `slot = key % radix; key /= radix;`.

### 6. Z-Elevation (Optional)

The planar hierarchy is exact and independent of height. Once the planar placement and orientation are known, height may be applied separately for presentation:
\[
z = h\bigl(T^{-1}\mathbf{p}_w\bigr)
\quad\text{or}\quad
z = h_{\text{node}}(\text{parent coordinates}).
\]
Here the node may be a metatile (level 1) or a supertile (level 2 or above). Any smooth heightfield, bend, or terrace evaluation is a rendering/gameplay boundary operation and must not feed rounded values back into the exact planar tiling math. Vertical skirts or smooth bends are therefore decoupled from the aperiodic planar hierarchy.


## Hierarchical Spatial Representation for Deep Hierarchical Tilings

### Design Goal

Support arbitrarily deep hierarchies (20+ levels: hats, metatiles, and 1-, 2-, … supertiles) while keeping memory and evaluation cost practical.  
All geometry is stored **relatively**. World-space positions are never stored for intermediate levels; they are reconstructed by composition.

### Core Data Model

Every node in the hierarchy (regardless of depth) uses the same substitution-placement structure, with exact integer geometry:

```cpp
struct ChildTransform
{
    ESupertileType Type;              // child type at the level below (H/T/P/F)
    uint8_t Variant;                  // 0..23: child orientation relative to parent
    ExactLatticeVec2 OriginInParent;  // exact child origin in parent canonical coordinates
};

struct HierarchyNode
{
    ChildTransform Children[MAX_CHILDREN]; // max radix: 10 for H supertile, 4 for H metatile
    uint8_t ChildCount;                    // equals RadixForParent(Type, Level)
};
```

There are no stored world positions and no stored floating-point transforms. The hierarchy is reconstructed top-down from `HatHierarchyId` with `EvaluateHierarchyToExact`. You can freely convert between:

- **Discrete hierarchy address:** `HatHierarchyId` (mixed-radix root-to-leaf slot sequence, root type, depth).
- **Exact local coordinates inside a leaf:** `ExactLatticeVec2`, or an exact rational offset within the containing kite/hat when sub-vertex precision is needed.
- **Exact root-frame placement:** `(ExactLatticeVec2 OutPos, uint8_t OutVariant)` returned by `EvaluateHierarchyToExact`.
- **Engine world coordinates:** only at the `ExactToWorldFTransform` / `WorldToExactLattice` boundaries, with Z supplied independently by Unreal.

### Practical movement loop

Character state stores:

- The current mixed-radix hierarchy address.
- An exact local offset inside the current leaf (kite or hat).

When the character moves:

1. Update the local offset.
2. If it leaves the current kite/hat, determine which neighbouring kite/hat it entered using exact edge/crossing predicates.
3. Update the hierarchy address accordingly.
4. Re-evaluate `EvaluateHierarchyToExact` to obtain the exact root-frame origin and orientation.
5. Convert to Unreal presentation coordinates only at `ExactToWorldFTransform`.

World position for rendering is produced only at the boundary:

```cpp
ExactLatticeVec2 ExactPos; uint8_t Variant;
EvaluateHierarchyToExact(Id, ExactPos, Variant);
FTransform World = ExactToWorldFTransform(ExactPos, Variant, BaseScale);
double WorldZ = EngineHeightQuery(World.GetLocation());
```

Because forward evaluation is a short top-down chain of exact integer operations, it is fast enough to run every frame for one or many characters.

Key capabilities this enables:

- Walk continuously across kite boundaries while the hierarchy updates exactly.
- Jump or teleport to another place by setting a new `HatHierarchyId` plus exact local offset.
- Query which metatile or supertile contains a location at any depth for gameplay logic, LOD, streaming, and biomes.
- Keep character/feet orientation exact through the variant index.
- Use the same system for NPCs, projectiles, decals, and grass placement.

What you still need to implement:

- Neighbour finding at the leaf level (which kite shares an edge with the current one); pure local exact geometry.
- A deterministic “exit local bounds → enter neighbour” routine that updates the mixed-radix address.
- Optional caching of the last evaluated exact placement, invalidated when the hierarchy ID or local offset changes.
- Optional exact containing-kite coordinates for sub-vertex world queries; `WorldToExactLattice` is only a vertex-quantization boundary.

Once those pieces exist, the hierarchical system is a full exact navigation space: it recovers lossless root-frame coordinates and orientation from `HatHierarchyId`, with conversion to Unreal world units confined to the transform boundary.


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

- An `ESupertileType` type code (H/T/P/F at metatile and supertile levels).
- A hierarchy level.
- A list of children in stable mixed-radix slot order.
- An exact relative placement (`OriginInParent`, `RelativeVariant`).
- An exact triangulated boundary polygon.
- A reference to its parent.

A node is described in its parent's exact canonical coordinate system.

```cpp
using NodeId = uint64_t; // stable table key derived from HatHierarchyId::raw or canonical content hash

struct ExactLatticeTransform
{
    ExactLatticeVec2 Translation; // exact origin in parent frame
    uint8_t Variant;              // 0..23 relative orientation
};

struct HierarchyNode
{
    NodeId Id;
    int32_t Level;
    ESupertileType Type;

    NodeId ParentId;
    std::vector<NodeId> Children;

    ExactLatticeTransform RelativeTransform;
    FExactPolygon LocalBoundary; // ExactLatticeVec2 vertices, pre-triangulated
};
```

The same conceptual structure is used at every level.

The canonical hierarchy identifier is the mixed-radix `HatHierarchyId` defined in the architecture section: `RootType` (2 bits), `bEndsAtHat` (1 bit), `Depth` (5 bits), and a 56-bit mixed-radix payload. It uses the parent-type radices H=10, T=1, P=5, F=6 for supertile levels and H=4, T=1, P=2, F=2 for metatile-to-hat steps. Encoding is overflow-checked; it never wraps silently.

For offline tools that need depths beyond the 64-bit payload capacity, keep the same radix rules in a variable-length path:

```cpp
struct DeepHierarchyId
{
    ESupertileType RootType;
    uint32_t RootLevel;
    std::vector<uint8_t> Slots; // root-first slots, each < RadixForParent(parent type, level)
};
```

`DeepHierarchyId` is an offline overflow fallback only; runtime tiling evaluation uses `HatHierarchyId` and the functions in the architecture section.

---

## 3. Geometry representation

All geometry is defined in exact local lattice coordinates.

A kite or hat has an exact polygon boundary. Higher-level nodes have boundaries derived from their exact child placements.

```cpp
using ExactPolygon = FExactPolygon;

struct NodeGeometry
{
    ExactPolygon Boundary;            // exact triangles in canonical local frame
    ExactLatticeVec2 Center;          // exact if representable, or a rational centroid record
    int64_t BoundingRadiusUpperBound; // integer broad-phase bound in scalar lattice steps
};
```

The geometry must support:

- Exact point-in-polygon tests using `CrossSignExact` / `ContainsExact`.
- Exact point-on-edge tests via exact collinearity and bounding comparisons.
- Exact segment intersection tests.
- Exact polygon edge matching by integer endpoints/orientations.
- Exact transforms between local, parent, and root frames via `ApplyVariantExact` and integer addition.

Use a consistent counter-clockwise winding convention for all polygon triangles.

Shared edges are compared with exact integer equality of endpoints and exact direction predicates. No epsilon tolerance is used, and no floating-point error can affect adjacency or containment.

---

## 4. Operation A: Forward hierarchy evaluation

Input:

- `HatHierarchyId Id` (full leaf address, `bEndsAtHat = 1`).

Output:

- Exact root-frame origin `ExactLatticeVec2 OutPos`.
- Exact accumulated orientation `uint8_t OutVariant` (`0..23`).

Algorithm: `EvaluateHierarchyToExact` peels the mixed-radix digits top-down, accumulates exact child origins rotated by the parent orientation, and composes the exact variants. No local/world floating-point position is needed.

```cpp
ExactLatticeVec2 ExactPos;
uint8_t Variant = 0;
if (!EvaluateHierarchyToExact(Id, ExactPos, Variant)) return false;

// Only at the Unreal presentation boundary:
FTransform WorldTransform = ExactToWorldFTransform(ExactPos, Variant, BaseScale);
```

If a caller needs a local point inside the leaf, keep it as an exact `ExactLatticeVec2` offset and rotate it with `ApplyVariantExact(LocalOffset, Variant)` before adding to `ExactPos`; do not convert intermediate values to float. The engine independently calculates Z from terrain height, physics, or a height function.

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

## 7. Operation D: Unreal world XY to hierarchy ID (two-stage boundary)

This operation maps an Unreal-space query point to a hierarchy address. It is split at the exact boundary defined in the architecture section:

1. **Quantization boundary:** `WorldToExactLattice(WorldXY, BaseScale)` converts the Unreal `FVector2D` into a nearest exact kite-grid vertex `ExactLatticeVec2` (the only real-to-exact step; sub-vertex real precision is intentionally discarded).
2. **Exact recognition:** `ExactToHierarchyId(ExactPos, RootLevel, RootType, TargetLevel)` performs top-down exact containment against the root's child polygons using `ContainsExact` / `CrossSignExact`, with no epsilon tolerance, and encodes the recovered slots with the mixed-radix `HatHierarchyId`.

Convenience wrapper at the engine boundary:

```cpp
HatHierarchyId WorldToHierarchy(
    const FVector2D& WorldPosition,
    double BaseScale,
    int32_t RootLevel,
    ESupertileType RootType,
    int32_t TargetLevel)
{
    const ExactLatticeVec2 ExactPos = WorldToExactLattice(WorldPosition, BaseScale);
    return ExactToHierarchyId(ExactPos, RootLevel, RootType, TargetLevel);
}
```

- `TargetLevel == 0` returns a full leaf address (`bEndsAtHat = 1`), directly consumable by `EvaluateHierarchyToExact`.
- `TargetLevel >= 1` returns a partial node address (`bEndsAtHat = 0`) for the containing metatile/supertile at that level.
- Kite-level resolution (`level -1`) is performed after the leaf hat is identified, using the hat-local canonical kite table in exact integer arithmetic; `HatHierarchyId` itself addresses the leaf hat.

### 7.1 Exact hierarchical point lookup

Start at the root and descend top-down.

At each level:

1. Convert the root-frame exact point into each candidate child's canonical frame: subtract `OriginInParent`, then apply `InverseVariant(RelativeVariant)` exactly.
2. Test the result against the child's canonical triangulated polygon using `CrossSignExact` / `ContainsExact`.
3. Select the containing child in deterministic slot order.
4. Append its slot to the mixed-radix payload and descend.
5. Continue until `TargetLevel` is reached, then pack `HatHierarchyId`.

This is exactly `TryExactToHierarchyId` in the architecture section. No floating-point local transform and no tolerance comparison appears in the loop.

### 7.2 Multiple boundary matches

A point exactly on a shared edge or vertex may belong to two or more exact child polygons. `CrossSignExact` returns zero for on-boundary predicates, so the exact candidate set is available without ambiguity.

For nested tile sets, use this deterministic tie-breaking rule:

- First, collect every child whose exact polygon contains the point.
- Prefer the candidate containing the movement direction, if a direction is supplied.
- Otherwise prefer the candidate with the lowest slot index.
- Preserve the previous node if the character is already standing on that boundary.

This prevents oscillation between neighbouring nodes. It never needs an epsilon tolerance because the candidate set itself is exact.

---

## 8. Operation E: World movement to destination hierarchy ID

For simple discrete destination queries (teleports, NPC placement, picking), quantize Unreal's destination XY once and recover the exact leaf address:

```cpp
HatHierarchyId LocateDestinationLeaf(
    const FVector2D& DestinationWorld,
    double BaseScale,
    int32_t RootLevel,
    ESupertileType RootType)
{
    const ExactLatticeVec2 ExactDestination = WorldToExactLattice(DestinationWorld, BaseScale);
    return ExactToHierarchyId(ExactDestination, RootLevel, RootType, 0); // full leaf address
}
```

For continuous character movement, do not re-quantize the character position every frame. Track the character's position as an exact `ExactLatticeVec2` origin plus an exact local offset within the current leaf, use Operation C's exact edge-crossing predicates to update the containing leaf/neighbour address, and call `ExactToWorldFTransform` only when producing the Unreal presentation transform. The engine Z height remains independent.

The destination address can be returned at any requested target level:

```cpp
const ExactLatticeVec2 ExactPos = WorldToExactLattice(worldPosition, BaseScale);

ExactToHierarchyId(ExactPos, RootLevel, RootType, 0);         // Hat leaf (full address)
ExactToHierarchyId(ExactPos, RootLevel, RootType, 1);         // Metatile (partial address)
ExactToHierarchyId(ExactPos, RootLevel, RootType, 2);         // 1-supertile
ExactToHierarchyId(ExactPos, RootLevel, RootType, 3);         // 2-supertile
ExactToHierarchyId(ExactPos, RootLevel, RootType, RootLevel); // Root node (empty path)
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

The exact lattice architecture removes numerical tolerances from tiling topology. The implementation must still address:

- Wide-integer overflow in rotation, cross-product, and exact-sign intermediates; use `boost::multiprecision::int256_t` or checked 128-bit arithmetic.
- Exact shared-edge ownership.
- Corner crossings.
- Multiple boundaries crossed in one movement step.
- Partial edge matches.
- Mirrored transforms.
- Rotated child coordinate systems.
- Very deep transform chains and mixed-radix payload capacity.

Recommended rules:

1. Use `ExactLatticeVec2` with its parity invariant for every internal coordinate, origin, offset, rotation, reflection, edge, and polygon test.
2. Never use `float`, `double`, `sin()`, or `cos()` inside tiling math; `double` is allowed only inside `ExactToWorldFTransform` and `WorldToExactLattice`.
3. Normalize a point into a candidate child's frame with exact subtraction and `ApplyVariantExact(..., InverseVariant(...))` before testing.
4. Use `CrossSignExact` / `ContainsExact` for point-in-polygon and edge orientation; never use an epsilon tolerance.
5. Use deterministic exact ownership for shared edges and vertices (lowest slot, or previous-node/movement-direction tie-break).
6. Cache exact placements keyed by `HatHierarchyId`; invalidate when the ID changes. Re-evaluate with `EvaluateHierarchyToExact` as the correctness reference.
7. Check mixed-radix encoding for overflow; return `HatHierarchyId::kInvalidRaw` (or use `TryExactToHierarchyId`) rather than wrapping.
8. Convert to real numbers only at the `ExactToWorldFTransform` boundary; treat `WorldToExactLattice` as a documented vertex-quantization boundary, not a lossless inverse.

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

### Milestone 4: Exact coordinate lookup

- Implement `EvaluateHierarchyToExact` top-down mixed-radix evaluation.
- Implement `ExactToHierarchyId` / `TryExactToHierarchyId` with exact `CrossSignExact` containment.
- Support arbitrary target levels from the root down to hat level.
- Implement `ExactToWorldFTransform` and `WorldToExactLattice` as the only real-number boundaries.
- Validate exact round-trip accuracy on grid vertices and tile origins.

Acceptance test:

```cpp
// Build an exact test address whose leaf origin is known.
HatHierarchyId id = GenerateTestHierarchy();

ExactLatticeVec2 expectedOrigin{ /* known exact (hx,kx,hy,ky) */ };
ExactLatticeVec2 exactPos; uint8_t variant = 0;
assert(EvaluateHierarchyToExact(id, exactPos, variant));
assert(IsCanonical(exactPos));
assert(exactPos == expectedOrigin);

HatHierarchyId recovered =
    ExactToHierarchyId(expectedOrigin, id.Depth(), id.RootType(), 0);
assert(recovered.raw == id.raw);

// Boundary checks only: real conversion must not be used for adjacency decisions.
FTransform world = ExactToWorldFTransform(exactPos, variant, BaseScale);
ExactLatticeVec2 snapped = WorldToExactLattice(FVector2D(world.GetLocation()), BaseScale);
// snapped is exact; for a grid-vertex origin the original exactPos is expected.
```

### Milestone 5: Game-engine integration

Expose the exact architecture API at the boundary:

```cpp
bool EvaluateHierarchyToExact(
    const HatHierarchyId& Id,
    ExactLatticeVec2& OutPos,
    uint8_t& OutVariant
);

FTransform ExactToWorldFTransform(
    const ExactLatticeVec2& Pos,
    uint8_t Variant,
    double BaseScale
);

ExactLatticeVec2 WorldToExactLattice(
    const FVector2D& WorldXY,
    double BaseScale
);

HatHierarchyId ExactToHierarchyId(
    const ExactLatticeVec2& ExactPos,
    int32_t RootLevel,
    ESupertileType RootType,
    int32_t TargetLevel
);

NodeId FindNeighbour(
    NodeId current,
    uint8_t crossedEdge
);
```

The game engine receives Unreal XY only at the conversion boundary and supplies Z independently; all hierarchy, geometry, and containment logic remains integer-exact.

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

    ExactLatticeVec2 originDisplacement;

    uint8_t targetRotation;
    bool targetMirrored;

    EdgeMapping edgeMapping;
};

struct HierarchyNode {
    NodeId id;

    int level;
    ESupertileType type; // H, T, P, F (metatile/supertile type)

    ExactLatticeTransform localTransform;

    std::vector<NeighbourLink> neighbours;
};
```

`originDisplacement` is the exact integer vector from the current node's origin to the neighbouring node's origin, expressed in the current node's canonical coordinate frame as an `ExactLatticeVec2`.

The displacement is calculated from actual exact geometry, not estimated from population counts and never stored as a float.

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

All internal coordinates use the exact `ExactLatticeVec2` representation from the architecture section:

```cpp
struct ExactLatticeVec2 {
    int64_t hx, kx, hy, ky; // x=(hx+kx*sqrt(3))/2, y=(hy+ky*sqrt(3))/2
};
```

The canonical parity invariant `hx == ky (mod 2)`, `hy == kx (mod 2)` is enforced. This is the ring `Z[zeta]`, `zeta = exp(i*pi/6)`, which is closed under 30-degree rotations and reflections. It replaces the earlier `ExactPoint { Rational a,b; }` sketch.

Exact addition, subtraction, variant rotation/reflection, variant composition, and exact `Q(sqrt(3))` cross-product signs are defined in the architecture section. Rotations and translations are composed with integer operations without accumulating floating-point error. Vector dot products and norm comparisons used for route scoring are likewise evaluated in `Q(sqrt(3))` with wide integers; only the final presentation transform or external query quantization uses `double`, at `ExactToWorldFTransform` / `WorldToExactLattice`.

## 5. Multiscale movement

The character has a current hierarchy ID and an exact root-frame destination.

```cpp
struct NavigationState {
    HatHierarchyId current;

    ExactLatticeVec2 position;

    int activeLevel;
};
```

The destination is:

```cpp
ExactLatticeVec2 destination;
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
    ExactLatticeVec2 destination)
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

            state.position =
                AddExact(state.position, next.originDisplacement);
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
// destination is already an exact root-frame ExactLatticeVec2.
HatHierarchyId target20 =
    ExactToHierarchyId(destination, RootLevel, RootType, 20);

HatHierarchyId target19 =
    ExactToHierarchyId(destination, RootLevel, RootType, 19);

HatHierarchyId target18 =
    ExactToHierarchyId(destination, RootLevel, RootType, 18);

// Continue down to the leaf hat; kite-level sub-resolution uses the hat-local exact table.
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

    ExactLatticeVec2 displacement;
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
- Exact integer coordinate calculations with no floating-point drift.
- Mixed-radix `HatHierarchyId` encoding with overflow checks and zero wraparound.
- Reuse of substitution templates and precomputed exact child placements.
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
    ESupertileType Type;
    uint8_t Orientation; // variant 0..23 relative to parent

    ExactLatticeVec2 RelativeOrigin; // exact placement in parent canonical frame
    FExactPolygon LocalBoundary;     // exact triangulated polygon

    TArray<int64> ChildNodeIds;

    int64 ParentNodeId;
};
```

`ESupertileType` identifies the applicable H, T, P, or F type: at level 1 it is the metatile type; at level 2 and above it is the corresponding supertile type.

The actual child count and child transforms are determined by the substitution rules, not by a fixed array size. The child count equals `RadixForParent(Type, HierarchyLevel)`: H=10, T=1, P=5, F=6 for a supertile parent and H=4, T=1, P=2, F=2 for a metatile parent. No floating-point transform is stored on the node; exact placement is reconstructed top-down by `EvaluateHierarchyToExact`.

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
    ESupertileType ChildType;
    uint8_t RelativeVariant;          // 0..23: child orientation in parent frame
    ExactLatticeVec2 OriginInParent;  // exact child origin in parent canonical frame
};

struct FSubstitutionRule
{
    ESupertileType ParentType;
    int32 ParentOrientation;

    // Ordered by mixed-radix slot 0..RadixForParent(ParentType, ParentLevel)-1.
    // Length is 10/1/5/6 for H/T/P/F supertiles and 4/1/2/2 for H/T/P/F metatiles.
    TArray<FChildPlacement> Children;
};
```

The exact data must come from a validated Einstein Hat substitution construction. Slot order is part of the ID contract: changing the order changes every encoded `HatHierarchyId`.

### 3.4 Geometry representation

Each node (hat, metatile, or supertile) needs:

- A canonical polygon boundary.
- A stable orientation identifier.
- A local coordinate frame.
- An ordered set of boundary edges.
- Edge adjacency information.
- A transform into its parent coordinate frame.

Use a consistent winding order for polygon boundaries.

Represent all construction and adjacency coordinates as `ExactLatticeVec2` half-step integers with the parity invariant. Exact geometry is authoritative through the entire hierarchy and adjacency system; convert to `double` only at `ExactToWorldFTransform` for rendering/runtime presentation and at `WorldToExactLattice` for incoming world queries.

Never allow accumulated floating-point error to determine whether two edges match; edge matching is exact integer endpoint/orientation equality.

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

    ExactLatticeVec2 Start;
    ExactLatticeVec2 End;

    int64 NeighbourNodeId;
    int32 NeighbourEdgeIndex;

    bool bReversed;
};
```

Edges and endpoints are exact lattice vectors. Canonical edge identifiers may be used for fast lookup, but equality and orientation are always exact integer comparisons; no floating-point endpoint comparison is permitted.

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

    ExactLatticeTransform RelativeTransform; // exact translation + variant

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

A hierarchy location is represented by the mixed-radix `HatHierarchyId` defined in the architecture section:

- `RootType` (2 bits) and `Depth` (5 bits) plus the `bEndsAtHat` flag identify the root node type, path length, and whether the address is a full leaf address.
- The 56-bit mixed-radix payload encodes the root-to-leaf child selections with parent-type radices H=10, T=1, P=5, F=6 (supertiles) and H=4, T=1, P=2, F=2 (metatile-to-hat).
- `EvaluateHierarchyToExact` and `ExactToHierarchyId` provide the forward and inverse mappings.

A production implementation may also keep stable node IDs/cache keys derived from the exact `HatHierarchyId::raw` and spatial indices to avoid traversing the tree for every query.

### 5.3 World-to-hierarchy lookup

Provide:

```cpp
bool FindHierarchyNodeAtPosition(
    const FVector2D& WorldPosition,
    double BaseScale,
    int32_t RootLevel,
    ESupertileType RootType,
    int32_t TargetLevel,
    HatHierarchyId& OutAddress
);
```

The lookup should:

1. Quantize the Unreal query once at the boundary: `const ExactLatticeVec2 P = WorldToExactLattice(WorldPosition, BaseScale);`.
2. Find a suitable high-level root region using a spatial index (exact bounds).
3. Descend with `TryExactToHierarchyId(P, RootLevel, RootType, TargetLevel)`, which subtracts each child origin and applies the exact inverse child variant before testing the child's canonical exact polygon.
4. Test containment with `CrossSignExact` / `ContainsExact` (zero epsilon).
5. Stop at `TargetLevel` or the finest available geometry and return the mixed-radix `HatHierarchyId`.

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
    ExactLatticeVec2 Direction;        // exact direction derived from neighbour/edge geometry
    ExactLatticeVec2 NeighbourOffset;  // exact centre/edge displacement
    int64_t AvailableSteps;            // integer steps available along the local edge/chain

    int64 NeighbourNodeId;
    int32 SourceEdgeIndex;
};
```

The movement controller can combine valid local directions, subject to collision, reachability, and character constraints.

### 7.3 Character state

Track exact hierarchy-space state as the source of truth and Unreal presentation state only as a derived cache.

```cpp
struct FTilingCharacterState
{
    HatHierarchyId CurrentLocation; // exact mixed-radix hierarchy address

    ExactLatticeVec2 ExactLocalOffset; // exact offset inside the current leaf/local frame

    // Presentation cache only; always produced through ExactToWorldFTransform.
    FVector WorldPosition;
    FRotator WorldOrientation;

    TArray<FLocalMovementDirection> LocalDirections;
};
```

The local movement directions should be refreshed when the character enters a new relevant region or when nearby geometry changes. World-space cache values must never be fed back into containment, edge-crossing, or ID decisions; use exact local coordinates and `WorldToExactLattice` at the query boundary instead.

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

Use the exact lattice architecture throughout the CPU-side tiling system.

Recommended approach:

- `ExactLatticeVec2` (int64 half-step counts plus canonical parity invariant) is the only representation for tile vertices, child origins, translations, rotations/reflections, edge endpoints, and containment tests.
- Variant transformations use exact integer rotation/reflection formulas; variants compose with the exact dihedral group. No `float`, `double`, `sin()`, or `cos()` appears in tiling math.
- Geometry, adjacency, and inverse lookup use exact `Q(sqrt(3))` sign predicates with wide integers (`int256_t` or checked 128-bit intermediates), never epsilon tolerances.
- `ExactToWorldFTransform` is the single exact-to-real boundary for GPU/Unreal presentation. Convert only the final leaf origin and orientation there; use the resulting `FTransform` values only as presentation data.
- `WorldToExactLattice` is the incoming real-to-exact quantization boundary. It snaps a query to the nearest canonical kite-grid vertex and documents the discarded sub-vertex precision.
- Use camera-relative or local coordinates for GPU rendering and Unreal's large-world coordinate facilities for presentation only.

Never make single-precision or double-precision world coordinates the source of truth for hierarchy identity, containment, or adjacency.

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


## How to Keep Halves Exact Without Rounding

The authoritative design is **C++ Architecture: Mixed-Radix IDs and Lossless Exact Coordinates** at the top of this document. The practical rules are:

- **Store half-step counts as integers:** an `ExactLatticeVec2` stores `hx, kx, hy, ky` with
  `x = (hx + kx*sqrt(3))/2` and `y = (hy + ky*sqrt(3))/2`.
  Addition and subtraction are component-wise integer operations with zero rounding.

- **Enforce the parity invariant:** a canonical point must satisfy
  `hx == ky (mod 2)` and `hy == kx (mod 2)`. This is the ring `Z[zeta]`, `zeta = exp(i*pi/6)`, which is closed under all 30-degree rotations and reflections. Without the invariant the four integers would describe a dense non-discrete set, not a lattice.

- **Use exact rotation/reflection formulas:** for `Rotate30Exact`,
  `hx'=(3*kx-hy)/2`, `kx'=(hx-ky)/2`, `hy'=(hx+3*ky)/2`, `ky'=(kx+hy)/2`.
  The parity invariant guarantees every numerator is even, so division by 2 is exact and never truncates. Because `sqrt(3)*sqrt(3)=3`, all `sqrt(3)` terms resolve to integers; no `float`, `double`, `sin()`, or `cos()` occurs. Variants compose with `ComposeVariant` (the exact D12 dihedral group).

- **Derive, do not store, world positions:** `EvaluateHierarchyToExact(Id, OutPos, OutVariant)` walks the mixed-radix `HatHierarchyId` top-down and accumulates precomputed exact `OriginInParent` values rotated by the accumulated variant. `ExactToHierarchyId` performs the inverse top-down recognition with exact integer containment predicates (`CrossSignExact`, no epsilon).

- **Pack the hierarchy as mixed radix, not fixed bit fields:** `HatHierarchyId::raw` stores 2-bit `RootType`, 1-bit `bEndsAtHat`, 5-bit `Depth` (number of digits), and a 56-bit mixed-radix payload. Supertile parent radices are H=10, T=1, P=5, F=6; metatile-to-hat radices are H=4, T=1, P=2, F=2. Encoding checks overflow; T multiplies by 1 and consumes zero payload bits.

- **Convert only at the boundaries:** `ExactToWorldFTransform` is the only place where exact coordinates become real Unreal units:
  `double X = (0.5*Pos.hx + 0.5*Pos.kx*Sqrt3) * BaseScale;`
  `double Y = (0.5*Pos.hy + 0.5*Pos.ky*Sqrt3) * BaseScale;`
  and the transform rotation is built from `Variant` (30-degree steps plus mirror state). `WorldToExactLattice` is the incoming real-to-exact quantization boundary: it snaps an Unreal query to the nearest canonical kite-grid vertex and returns exact integers. Neither boundary may feed rounded values back into hierarchy, adjacency, or containment logic.

Remember: keep the half-step and half-sqrt3 counts as integers with the parity invariant, and keep all real arithmetic outside the tiling math.
