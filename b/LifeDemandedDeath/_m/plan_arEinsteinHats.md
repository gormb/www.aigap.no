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