# EinsteinHatTiler — Basic Shader & Pipeline Specification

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

## 3D Extension: Z-Plane Rotation, Elevation & Bending Inside Metahats

To extend the 2D monotiling into a **3D story** without breaking aperiodic tessellation or inflating Wasm memory, keep the planar $(X, Y)$ tiling and $30^\circ$ yaw (`Z`-axis) rotation + mirror sign logic as the spatial ground truth, and introduce vertical variation along $Z$:

* **30° Rotation in the Z-Plane (Yaw):** All 24 states (`12` steps of $30^\circ$ around $Z$ $\times$ `2` mirror states) remain valid for 3D prisms, beveled hats, and height-mapped tiles because the $(X, Y)$ footprint stays aligned to the $30^\circ$ lattice.
* **Bending / Elevation Inside Hats, Sub-Clusters & Metahats:**
  * **Hat & internal kite/sub-cluster level:** Apply local $Z$ offsets, crowns, or slopes across constituent kites/sub-parts while keeping shared edges consistent where continuity is desired.
  * **Metahat / meta-metahat level:** Evaluate a smooth elevation curve, mound, or terrace profile across a metahat's local $(X, Y)$ span (or from a shared world-space heightfield) so entire grassy sections rise or bend coherently.
* **Vertical Skirts / Extrusions vs. "Extra Hats":** Rather than squeezing new hats into raised zones (which risks overlap or broken substitution rules), extrude vertical walls/skirts down to a base datum (`BaseZ`) for stepped terraces, or use smooth height functions across adjacent tiles for continuous turf bends.

---

## Plans to Extend Further

* `[PLACEHOLDER: Define multi-level metahat (H, T, P, F) 3D height/bend rules and depth caps]`
* `[PLACEHOLDER: Plan dynamic grass/foliage placement, wind sway, or decal projection over raised metahat sections]`
* `[PLACEHOLDER: Plan border/seam handling between adjacent meta-metahats with different elevation profiles]`
* `[PLACEHOLDER: Plan runtime streaming / chunked generation for large worlds in Wasm]`

---

## Possibilities & Believed Limitations

### Possibilities
* **Coherent 3D Landforms & Architecture:** Smooth heightfields create rolling grassy mounds across meta-metahats, while discrete $Z$ steps/skirts create terraced ruins, mesas, or modular 3D blocks from one shared mesh family.
* **Compact Hierarchical Encoding:** Combining 2-bit corner alphabets, substitution grammar IDs, and 24-variant transforms keeps memory small even when scaling up to higher metahat levels.
* **Unified Rendering Path:** Reusing one master material and instanced static meshes avoids 24× asset/shader duplication across both flat and 3D-extruded modes.

### Believed Limitations
* **Hard Cliff Stitching Complexity:** Sharp elevation jumps between neighboring hats or meta-metahats create stepped walls or require non-trivial boundary stitching if you try to force a single continuous bent surface across mismatched heights.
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
2. Place/configure the `EinsteinHatTiler` actor in the level, set metahat depth, `VariantIndex` (`0..23`), fill/region IDs, and `Z`/bend parameters, and verify LOD switching.
3. `[PLACEHOLDER: Add project-specific Unreal editor steps, data assets, or world partition/level notes]`

### Unreal Engine — MCP (Model Context Protocol) Workflow
* Use Unreal MCP tools to inspect/spawn `EinsteinHatTiler` actors, set `UInstancedStaticMeshComponent` custom data values, adjust LOD/generation parameters, and query scene/profiling state programmatically.
* `[PLACEHOLDER: List exact Unreal MCP tool names, expected JSON payloads, and automated verification checks]`

### Blender — Manual Workflow
1. Author or inspect the canonical hat / kite / 3D extruded hat mesh and test $30^\circ$ Z-axis rotations and mirror states in edit/object mode (verifying face normals and UVs).
2. Prototype metahat bending/terracing or export clean reference meshes/masks for Unreal.
3. `[PLACEHOLDER: Add Blender scale/unit conventions, axis conventions, and export settings for Unreal]`

### Blender — MCP Workflow
* Use Blender MCP tools to automate hat/kite mesh generation, verify $30^\circ$ rotational symmetry and normal orientation, batch-generate test metahat/bend variants, and export assets to the Unreal pipeline.
* `[PLACEHOLDER: List exact Blender MCP tool calls, scripting hooks, and round-trip export steps to Unreal]`

---

## Use Cases & Placeholders

### LOD (Level of Detail)
* **Close / Near View:** `[PLACEHOLDER: Define full leaf-hat rendering, crisp borders, and high-detail fills]`
* **Mid-Range / Metahat Clusters:** `[PLACEHOLDER: Define metahat/supertile grouping rules and when sub-hat detail simplifies]`
* **Far / Zoomed-Out View:** `[PLACEHOLDER: Define coarse proxies, chunk bounds, or LOD switch distances for Wasm]`

### Procedural Generation
* **Substitution & Metahat Expansion:** `[PLACEHOLDER: Reference C++/Wasm generator rules, archetype IDs (H, T, P, F), and expansion depth limits]`
* **Programmatic Maps & Borders:** `[PLACEHOLDER: Describe heightmaps, region ID maps, or contour generation feeding RegionOrBorderId]`
* **Randomized Fills (e.g., Grass / Terrain):** `[PLACEHOLDER: Describe how SectionIndex / seeds map to grass patches or procedural noise without 24x texture bloat]`

### Additional Placeholders
* **Wasm & Memory Budgets:** `[PLACEHOLDER: Record target Wasm linear memory cap, per-frame generation budget (ms), and texture atlas sizes]`
* **Visual Styling & Chirality:** `[PLACEHOLDER: Specify whether reflected hats (variant >= 12) use distinct colors, borders, or remain visually unified]`
* **Platform & Shader Notes:** `[PLACEHOLDER: Note Unreal version, target renderer/web path, and tested shader complexity / compile times]`



## MISC: Thoughts on coordinate systems
// 64-bit substitution hierarchy: m20Hat -> ... -> m1Hat -> hat
// [63..62] Unused / Reserved (2 bits)
// [61..59] m20Hat (3 bits) | [58..56] m19Hat (3 bits) | [55..53] m18Hat (3 bits)
// [52..50] m17Hat (3 bits) | [49..47] m16Hat (3 bits) | [46..44] m15Hat (3 bits)
// [43..41] m14Hat (3 bits) | [40..38] m13Hat (3 bits) | [37..35] m12Hat (3 bits)
// [34..32] m11Hat (3 bits) | [31..29] m10Hat (3 bits) | [28..26] m9Hat  (3 bits)
// [25..23] m8Hat  (3 bits) | [22..20] m7Hat  (3 bits) | [19..17] m6Hat  (3 bits)
// [16..14] m5Hat  (3 bits) | [13..11] m4Hat  (3 bits) | [10..8]  m3Hat  (3 bits)
// [7..5]   m2Hat  (3 bits) | [4..2]   m1Hat  (3 bits) | [1..0]   hat    (2 bits)

struct HatHierarchyId {
    uint64_t raw;

    static constexpr uint64_t pack(const uint32_t mLevels[20], uint32_t hatSlot) {
        uint64_t id = uint64_t(hatSlot & 0x3u);
        for (uint32_t i = 0; i < 20; ++i) {
            id |= uint64_t(mLevels[i] & 0x7u) << (2u + i * 3u);
        }
        return id;
    }

    constexpr uint32_t hat() const {
        return uint32_t(raw & 0x3u);
    }

    // level 1 = m1Hat ... level 20 = m20Hat
    constexpr uint32_t level(uint32_t lvl) const {
        return uint32_t((raw >> (2u + (lvl - 1u) * 3u)) & 0x7u);
    }

    constexpr uint32_t m1Hat()  const { return level(1);  }
    constexpr uint32_t m2Hat()  const { return level(2);  }
    constexpr uint32_t m3Hat()  const { return level(3);  }
    constexpr uint32_t m4Hat()  const { return level(4);  }
    constexpr uint32_t m5Hat()  const { return level(5);  }
    constexpr uint32_t m6Hat()  const { return level(6);  }
    constexpr uint32_t m7Hat()  const { return level(7);  }
    constexpr uint32_t m8Hat()  const { return level(8);  }
    constexpr uint32_t m9Hat()  const { return level(9);  }
    constexpr uint32_t m10Hat() const { return level(10); }
    constexpr uint32_t m11Hat() const { return level(11); }
    constexpr uint32_t m12Hat() const { return level(12); }
    constexpr uint32_t m13Hat() const { return level(13); }
    constexpr uint32_t m14Hat() const { return level(14); }
    constexpr uint32_t m15Hat() const { return level(15); }
    constexpr uint32_t m16Hat() const { return level(16); }
    constexpr uint32_t m17Hat() const { return level(17); }
    constexpr uint32_t m18Hat() const { return level(18); }
    constexpr uint32_t m19Hat() const { return level(19); }
    constexpr uint32_t m20Hat() const { return level(20); }
};

// Pure 64-bit substitution hierarchy: m19Hat -> ... -> m1Hat -> hat
// DragonInHat and flags live in separate variables/structs, not inside this key.
//
// [63..56] m19Hat slot (8 bits -> 0..255)
// [55..53] m18Hat slot (3 bits -> 0..7)
// [52..50] m17Hat slot (3 bits -> 0..7)
// [49..47] m16Hat slot (3 bits -> 0..7)
// [46..44] m15Hat slot (3 bits -> 0..7)
// [43..41] m14Hat slot (3 bits -> 0..7)
// [40..38] m13Hat slot (3 bits -> 0..7)
// [37..35] m12Hat slot (3 bits -> 0..7)
// [34..32] m11Hat slot (3 bits -> 0..7)
// [31..29] m10Hat slot (3 bits -> 0..7)
// [28..26] m9Hat  slot (3 bits -> 0..7)
// [25..23] m8Hat  slot (3 bits -> 0..7)
// [22..20] m7Hat  slot (3 bits -> 0..7)
// [19..17] m6Hat  slot (3 bits -> 0..7)
// [16..14] m5Hat  slot (3 bits -> 0..7)
// [13..11] m4Hat  slot (3 bits -> 0..7)
// [10..8]  m3Hat  slot (3 bits -> 0..7)
// [7..5]   m2Hat  slot (3 bits -> 0..7)
// [4..2]   m1Hat  slot (3 bits -> 0..7)
// [1..0]   hat    slot (2 bits -> 0..3: H=4, T=1, P=2, F=2)

struct HatHierarchyId {
    uint64_t raw;

    // level 0 = hat (2 bits), level 1..18 = m1Hat..m18Hat (3 bits each), level 19 = m19Hat (8 bits)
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

    uint32_t hat()   const { return getLevel(0); }
    uint32_t m1Hat() const { return getLevel(1); }
    uint32_t m2Hat() const { return getLevel(2); }
    uint32_t m3Hat() const { return getLevel(3); }
    uint32_t m4Hat() const { return getLevel(4); }
    uint32_t m5Hat() const { return getLevel(5); }
    uint32_t m6Hat() const { return getLevel(6); }
    uint32_t m7Hat() const { return getLevel(7); }
    uint32_t m8Hat() const { return getLevel(8); }
};

// and/or maybe
uint32_t dragonInHat, flags = 0

//and/or
// 64-bit hierarchy ID with metaHat -> mmHat -> m3Hat -> m4Hat -> m5Hat
// [63..56] Region / Chunk Id      (8 bits  -> 0..255)
// [55..50] m5Hat Slot             (6 bits  -> 0..63)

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

- **Metatile frame** at level \( n \)  
  Local coordinates of a metatile of type \( \tau \in \{H,T,P,F\} \) (or higher-order analogues \( m_n \)).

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
where \( s_0 \) selects the leaf hat inside its parent metatile and \( s_n \) selects the child of type \( \tau_n \) inside the parent of type \( \tau_{n+1} \).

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

1. Identify the unique highest-level metatile that contains \( \mathbf{p}_w \).  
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
z = h_{\text{meta}}(\text{parent coordinates}).
\]
Vertical skirts or smooth bends are therefore decoupled from the aperiodic planar hierarchy.

## Hierarchical Spatial Representation for Deep Metahat Tilings

### Design Goal

Support arbitrarily deep hierarchies (20+ levels of meta-meta-… hats) while keeping memory and evaluation cost practical.  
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

You can treat the entire (possibly very deep) metahat hierarchy as a navigable coordinate system and freely convert between:
Discrete hierarchical path (which kite / hat / metahat you are standing on)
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
Query “which metahat am I inside?” at any depth for gameplay logic, LOD, streaming, biomes, etc.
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
- Level 1: Meta-hat.
- Level 2: Meta-meta-hat.
- Level N: Any further metahat construction.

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

This operation is independent of whether the current node is a kite, hat, meta-hat, or meta-meta-hat.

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
WorldToHierarchy(position,  1); // Meta-hat
WorldToHierarchy(position,  2); // Meta-meta-hat
WorldToHierarchy(position, 20); // Deep hierarchy
```

---

## 9. Operation F: Generalized parent-level neighbour finding

Finding a neighbouring kite is not necessarily the same as finding a neighbouring hat.

For example, a kite may share an edge with a kite belonging to another hat.

Therefore, neighbour lookup must support two approaches:

**Approach A: Leaf-first**

1. Find the neighbouring kite.
2. Read its parent hierarchy.
3. Derive the neighbouring hat, meta-hat, or higher-level ID.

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

- Generate meta-hats from hats.
- Derive their outer boundaries.
- Generate parent-level neighbour relationships.
- Repeat the exact same procedure for meta-meta-hats and all further levels.

Acceptance test: identical navigation code works at levels -1, 0, 1, 2, and 20.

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

A meta-hat is a node containing smaller nodes.

A meta-meta-hat is a node containing smaller nodes.

There is no maximum conceptual hierarchy level.

The same operations are used everywhere:

- Transform.
- Inverse transform.
- Point containment.
- Boundary crossing.
- Neighbour lookup.
- Parent lookup.
- Child lookup.

The game character does not need to understand what a meta-meta-hat is.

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

- At level 20, jump between neighbouring level-20 supertiles.
- At level 19, make smaller corrections.
- Continue descending through levels.
- At level -1, resolve the exact kite-level destination.

This is coarse-to-fine spatial navigation.

The algorithm must preserve the actual H, T, P and F geometries and their substitution rules. There is no assumed constant scale factor.

## 2. Store neighbour vectors

For every supertile, store its neighbours and the relative displacement to each neighbour.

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
    uint8_t type; // H, T, P, F

    Transform2D localTransform;

    std::vector<NeighbourLink> neighbours;
};
```

`originDisplacement` is the vector from the current node's origin to the neighbouring node's origin, expressed in the current node's coordinate frame.

The displacement is calculated from actual geometry, not estimated from population counts.

## 3. Generate neighbour vectors recursively

Neighbour vectors should be generated from the substitution geometry.

For each level:

1. Generate the H, T, P and F supertile configurations.
2. Calculate their actual boundary polygons.
3. Find which supertiles share boundary segments.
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

- Level 20 makes large jumps.
- Level 19 corrects the route.
- Level 18 makes smaller corrections.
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
    H20 -> P20 -> F20

Level 19:
    Refine the transition

Level 18:
    Refine further

...

Level 1:
    Meta-hat transitions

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

- H/T/P/F geometry.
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

1. Generate exact H/T/P/F level-0 geometry.
2. Generate level-1 substitution configurations.
3. Extract neighbour relationships and displacement vectors.
4. Validate that crossing an edge produces the correct neighbouring origin.
5. Generate level 2 using the same algorithm.
6. Implement destination lookup.
7. Implement high-level neighbour navigation.
8. Implement hierarchical route refinement.
9. Extend generation and navigation to level 20.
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

At intermediate levels, it moves between smaller supertiles.

At level 0, it moves between individual hats.

At level -1, it resolves individual kites.

The same vector-based navigation system operates at every level.

**The hierarchy provides scale; neighbour vectors provide movement; route refinement provides precision.**