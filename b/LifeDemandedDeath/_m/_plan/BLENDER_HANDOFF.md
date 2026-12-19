# Hat geometry → Blender → Unreal handoff

## What is controllable today

[`generate_hat_shapes.py`](./generate_hat_shapes.py) exposes the tile type (`H`, `T`, `P`, `F`), maximum hierarchy depth, 30° whole-node rotation, and optional requested width/height. It emits centered JSON coordinates; level 0 is a Hat, level 1 a metatile, level 2 a 1-supertile, and so on. Its current composite placements are **experimental, not approved geometry**.

[`build_hat_blender_scene.py`](./build_hat_blender_scene.py) is the Blender `bpy` consumer. It creates a `.blend`, labels objects with hierarchy/type/child IDs, and stores numerical validation results as custom properties. Run it from this folder with Blender 5.3+:

```powershell
& 'D:\p\Blender 5.3\blender.exe' --background --python 'build_hat_blender_scene.py' -- `
  --hat-variants-only --out 'verified_hat_variants.blend' --render 'verified_hat_variants.png'
```

For a composite diagnostic scene, omit `--hat-variants-only`; `--include-2-super` adds the 2-supertile sample. These samples are intentionally marked PASS/FAIL in their object names and metadata. A future Blender MCP can run this same script or inspect/import its `.blend`; no Blender MCP connection is currently exposed in this workspace.

## Current validation result — base unions partly recoverable, hierarchy still blocked

The isolated canonical Hat and its rigid rotations pass numerical checks. Recovering a boundary loop from the actual Hat children (instead of trusting the recipe's outline) also gives a single, non-overlapping union for T, P, and F. Their stored source outlines do not agree with those child unions, so the scene labels those recovered boundaries explicitly. H and H 1-super do not even produce a single simple boundary loop and remain failures:

| Sample | Current result |
| --- | --- |
| Hat + rotations | PASS (rigid transforms of the canonical 13-vertex polygon) |
| H metatile | FAIL — child edges do not recover one simple boundary loop |
| T metatile | PASS as a one-Hat union; source outline disagrees |
| P metatile | PASS as a two-Hat union; source outline disagrees |
| F metatile | PASS as a two-Hat union; source outline disagrees |
| H 1-supertile | FAIL — child edges do not recover one simple boundary loop |

These are numerical float checks, not a formal exact-arithmetic proof. The preview shows the recovered T/P/F unions and makes failed H/supertile samples visibly say FAIL. Do not use H or any higher hierarchy for gameplay, baking, collision, or UE assets yet. The isolated [`verified_hat_variants.png`](./verified_hat_variants.png) is the clean Hat-only preview. The Blender scene records metric scene units; its Hat edge is 1 source lattice unit and the base lattice spacing is `sqrt(3)/2`.

The next implementation step should replace the current composite recipe with a verified exact-coordinate substitution implementation, then convert its polygons to Blender meshes and rerun containment/edge/area validation at every recursive level. A useful reference implementation is [`einstein-tiling`](https://pypi.org/project/einstein-tiling/), which documents exact integer lattice coordinates and a `label_violations` check; its upstream rules are adapted from Kaplan's `hatviz`. This is a reference to port/compare, not yet wired into this workspace.

## Hierarchy is not Unreal render LOD

- **Hat → metatile → n-supertile** describes geometric grouping, addressability, and how many child shapes are represented. It is the *content hierarchy*.
- **UE Static Mesh LOD0/LOD1/...** describes progressively cheaper render meshes for the same represented object, selected by projected screen size/distance. Configure/import this separately in UE; do not map “1-supertile” to “LOD1.”
- Blender collections/custom properties (`hierarchy_level`, `tile_type`, `child_id`, `rotation_step_30deg`) can preserve source identity through the authoring stage. The project template's GLB route maps 1 Blender unit to 100 Unreal units, but asset import and mesh LOD setup still need an Unreal-side pass.
- In [`../Play_LifeDemandDeath.md`](../Play_LifeDemandDeath.md), `?tier=forward|deferred` means renderer path/tier, not geometric or mesh LOD. Keep these three axes distinct: tile hierarchy, mesh LOD, renderer tier.

Suggested eventual asset layout: one source mesh per certified tile/type and orientation where needed; generated n-super instances carry stable IDs and child transforms; UE creates screen-size LODs for each renderable representation independently. Avoid baking every hierarchy level as a separate runtime mesh until performance and navigation requirements justify it.
