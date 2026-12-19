# Hat geometry → Blender → Unreal handoff

## What is controllable today

[`generate_hat_shapes.py`](./generate_hat_shapes.py) exposes the tile type (`H`, `T`, `P`, `F`), maximum hierarchy depth, 30° whole-node rotation, and optional requested width/height. It emits JSON coordinates; level 0 is a Hat, level 1 a metatile, level 2 a 1-supertile, and so on. Centering follows the recursively selected slot-0 child anchor down to the central Kite, not a bounding box. Composite placements remain **experimental, not all approved geometry**.

[`build_hat_blender_scene.py`](./build_hat_blender_scene.py) is the Blender `bpy` consumer. It creates a `.blend`, labels objects with hierarchy/type/child IDs, and stores numerical validation results as custom properties. Run it from this folder with Blender 5.3+:

```powershell
& 'D:\p\Blender 5.3\blender.exe' --background --python 'build_hat_blender_scene.py' -- `
  --center-stack --out 'hat_center_stack.blend' --render 'hat_center_stack.png'
```

The scene puts the central Kite above the Hat, then H/T/P/F metatiles below, all at shared XY `(0,0)` with display-only Z offsets. For Hat orientations, run `--hat-variants-only --rotation-step N` (0–11). This creates [`hat_variants_origin.blend`](./hat_variants_origin.blend) and puts all twelve alternatives in separate collections with pivots at the same world origin; the selected step is visible/rendered. The eight Kite objects use the manually verified local X offset `-0.5` (Kite 05 was the reference); the Hat outline uses that same offset. This preview also places the generated H metatile at `(0,0,-10)`. The H child-union boundary currently fails recovery, so no H outline is drawn or presented as valid. The preview is not a side-by-side geometry layout. `--include-2-super` adds a 2-supertile only in the diagnostic layout. A future Blender MCP can run this same script or inspect/import its `.blend`; no Blender MCP connection is currently exposed in this workspace.

## Current validation result — base unions partly recoverable, hierarchy still blocked

The published eight-Kite decomposition recovers the canonical 13-edge Hat with equal total area and a single boundary loop. Kite index 4 is the central Kite under the current midpoint-of-long-diagonal / nearest-to-mean rule. Rigid rotations pass numerical checks. Recovering a boundary loop from the actual Hat children (instead of trusting the recipe's outline) also gives a single, non-overlapping union for T, P, and F. Their stored source outlines do not agree with those child unions, so the scene labels those recovered boundaries explicitly. H and H 1-super do not produce a single simple boundary loop and remain failures:

| Sample | Current result |
| --- | --- |
| Eight Kites → Hat | PASS (area, containment, non-overlap, single boundary loop) |
| Hat rotations | PASS (rigid transforms of the canonical polygon) |
| H metatile | FAIL — child edges do not recover one simple boundary loop |
| T metatile | PASS as a one-Hat union; source outline disagrees |
| P metatile | PASS as a two-Hat union; source outline disagrees |
| F metatile | PASS as a two-Hat union; source outline disagrees |
| H 1-supertile | FAIL — child edges do not recover one simple boundary loop |

These are numerical float checks, not a formal exact-arithmetic proof. The centered stack [`hat_center_stack.png`](./hat_center_stack.png) uses Z = Kite +3, Hat 0, H -4, T -8, P -12, F -16; these offsets only separate layers visually. Its object metadata stores each center path and union status. Do not use H or any higher hierarchy for gameplay, baking, collision, or UE assets yet. The Blender scene records metric units; source lattice edge length is 1 and the base lattice spacing is `sqrt(3)/2`.

The next implementation step should replace the current composite recipe with a verified exact-coordinate substitution implementation, then convert its polygons to Blender meshes and rerun containment/edge/area validation at every recursive level. A useful reference implementation is [`einstein-tiling`](https://pypi.org/project/einstein-tiling/), which documents exact integer lattice coordinates and a `label_violations` check; its upstream rules are adapted from Kaplan's `hatviz`. This is a reference to port/compare, not yet wired into this workspace.

## Hierarchy is not Unreal render LOD

- **Hat → metatile → n-supertile** describes geometric grouping, addressability, and how many child shapes are represented. It is the *content hierarchy*.
- **UE Static Mesh LOD0/LOD1/...** describes progressively cheaper render meshes for the same represented object, selected by projected screen size/distance. Configure/import this separately in UE; do not map “1-supertile” to “LOD1.”
- Blender collections/custom properties (`hierarchy_level`, `tile_type`, `child_id`, `rotation_step_30deg`) can preserve source identity through the authoring stage. The project template's GLB route maps 1 Blender unit to 100 Unreal units, but asset import and mesh LOD setup still need an Unreal-side pass.
- In [`../Play_LifeDemandDeath.md`](../Play_LifeDemandDeath.md), `?tier=forward|deferred` means renderer path/tier, not geometric or mesh LOD. Keep these three axes distinct: tile hierarchy, mesh LOD, renderer tier.

Suggested eventual asset layout: one source mesh per certified tile/type and orientation where needed; generated n-super instances carry stable IDs and child transforms; UE creates screen-size LODs for each renderable representation independently. Avoid baking every hierarchy level as a separate runtime mesh until performance and navigation requirements justify it.
