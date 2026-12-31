# Play_LifeDemandDeath — WASM on GitHub Pages

Short action plan for **UE 5.9 release** (installed at `C:\UE_5.9`, project `C:\doc\LifeDemandDeath\LifeDemandDeath.uproject`).

Two build files (keep it that way):
- **Build:** `Build_LifeDemandDeath.cmd` — full rerunnable build. The hosted folder `..\Wasm` is the UAT stage: [1] BC Shipping compile/cook/stage/package into `..\Wasm` (`-NoCleanStage`), [2] ASTC cook/stage/package into the transient `_m\tmp\astc`, [3] `patch_astc_meta.ps1` marks the ASTC stage as `texture-compression-astc`, [4] merge via `-WasmAddTextureSet` into `..\Wasm`, [5] `finalize_wasm.ps1` finishes `..\Wasm` in place (gzip `.wasm` → `.wasm.gz`, `wasm-gzshim.js`, `index.html`) → `release_check.py`. Before each staging run `reset_site.ps1` removes the previous generated files from `..\Wasm` (hand-authored files there are kept).
- **Clean:** `Build_LifeDemandDeath_Clean.cmd` — `reset_site.ps1` clears the generated files in `..\Wasm` (hand-authored files there are kept), then removes `_m\tmp` (transient ASTC stage), UAT cook caches (`Saved\Cooked\Wasm*`, `Saved\StagedBuilds\Wasm*`, `Saved\Temp\Wasm`), locks and `_build_run.log`. Leaves scripts, docs, `_plan`, `proto`, Config and Content alone. The build itself never cleans.
- **Play:** `Play_LifeDemandDeath.bat` / `play-lifedemanddeath.sh` serve the repo's `b\` root and open `LifeDemandedDeath/Wasm/index.html?ue-session=1` — the same hosted folder (`.wasm.gz` + `wasm-gzshim.js`) and the same relative `../../_r/music.js` path as the site.
- **Publish:** site folder `b\LifeDemandedDeath\Wasm` is checked in manually (GitHub Desktop/web); no auto-push.

**Old iPhones:** UE 5.9's Wasm renderer is WebGPU → iOS 26+. iOS ≤ 18 gets a clear "needs iOS 26" message.

---

## Hardware / performance tiers

Three tiers are planned. The site auto-selects one and exposes a query-string override.

### 1. PREMIUM — Desktop / high-performance devices
- Maximize UE 5.9 WASM capabilities.
- Use the best available renderer and graphics features supported by the device.
- Target desktop GPUs with working WebGPU support.
- Allow higher-quality textures, resolution, effects and rendering settings.
- Retain the existing BC texture pipeline.
- Do not impose mobile-oriented quality restrictions on this tier.

### 2. MID — Mobile / modern phones
- Adapt the existing UE 5.9 WASM implementation to the actual target phone identified in the project discussions.
- Preserve the existing BC + ASTC texture-set strategy.
- Optimize GPU load, memory consumption, texture resolution, download size, startup time and sustained performance.
- Use mobile-appropriate renderer settings.
- Do not assume that WebGPU availability means adequate GPU performance.
- Retain the existing iOS 26+ compatibility requirement where applicable.
- Identify the actual target phone and its GPU before prescribing specific limits. The iPhone that passed the iOS 26+ boot test is the current reference; record its exact model and GPU (for example A17 Pro / iPhone 15 Pro or newer) before setting numeric limits.

### 3. MINIMUM — Legacy hardware
- Support devices that cannot create a usable WebGPU device.
- Concrete test case: **NVIDIA GeForce GTX 760M, 2 GB VRAM, Kepler architecture, running Chromium** (and the old Mac reporting `nvidia kepler / WEBGPU ERROR device lost (4): Device creation failed`).
- Do not assume UE 5.9 WASM can run on this hardware.
- Investigate a separate WebGL 2 implementation or another technically viable fallback.
- Keep this tier lightweight and functional rather than attempting to reproduce premium graphics.
- Provide a clear capability check and graceful fallback.

### Architecture and build implications
1. **Shared build vs separate runtime:** PREMIUM and MID can share the existing UE 5.9 WASM build — the dual BC+ASTC stage already has mobile forward/deferred tiers and the page's tier pick (`?tier=forward|deferred`). MINIMUM cannot use the UE 5.9 WASM runtime on GTX 760M/Kepler; it requires a separate lightweight WebGL 2 implementation or another viable fallback runtime. Keep the existing UE build as the UE tier for PREMIUM/MID; do not attempt to force UE WebGPU on MINIMUM.
2. **Texture pipeline:** keep the existing BC/ASTC dual-texture pipeline; do not change it without a demonstrable reason.
3. **Automatic selection + override:** the page performs the existing capability checks, then selects the hardware tier; extend the existing query-string switches with `?perf=premium|mid|minimum` (keep `?tier=forward|deferred` for renderer tier and `?textures=bc|astc` for texture set). The override must work from the existing query-string mechanism, including via the prototype's pass-through.
4. **Unsupported devices:** preflight WebGPU device creation before downloading the game; if `navigator.gpu` exists but `requestDevice()` fails (Kepler/GTX 760M case), route to MINIMUM or show a clear explanation/fallback link — never an unexplained GPU crash or black screen. Current page already shows the engine's device-lost card; make the capability check catch this earlier.
5. **Graphics vs capability:** distinguish hardware capability tier (what can run) from user-selectable graphics quality preset (how good it looks). Do not impose mobile-oriented restrictions on PREMIUM; do not treat WebGPU availability as adequate GPU performance on MID; MINIMUM targets lightweight/functional, not premium graphics.

---

## Step 0 — Configure and verify the project inside UE 5.9 (via Unreal Engine MCP)

Do this **first**, using the Unreal Engine MCP server (`http://localhost:8000/mcp`). Start the UE editor with the project and make sure the MCP server is up; if the tools cannot connect, nothing else here can be automated. *(At the time this step was added, the MCP endpoint refused connection — start it before running Step 0.)*

Using the MCP toolsets (list/describe the available tools first and use those, not blind ini edits):
1. **Inspect the project via MCP:** engine version, modules, plugins, maps, game modes, assets, current project settings. Confirm UE reports 5.9 release.
2. **Configure content/maps via MCP:**
   - Game default map + editor startup map = the LDD level(s) that ship; `GlobalDefaultGameMode` set; no missing map references.
   - Trim plugins not needed for web (e.g. editor-only/AI tools), keep the module `LifeDemandDeath`.
   - Set renderer options for the web/mobile renderer: no Lumen, no ray tracing, no virtual shadow maps, no Nanite; clean up content if any map/assets rely on them.
3. **Configure Wasm platform settings via MCP** (Project Settings → Platforms → Wasm, persisted to `Platforms\Wasm\Config\WasmEngine.ini`):
   - `PageTitle=LDD`, `AppShortName=LDD`, `MobileDevices=Allow`, `bInjectIsolationHeaders=True`.
   - Single-threaded for first deploy: `DesktopThreadingMode=SingleThreaded`, `AndroidThreadingMode=SingleThreaded`, `IOSThreadingMode=SingleThreaded` (plain iframes + GitHub Pages without custom headers).
   - `RequiredTextureFeatures=texture-compression-bc` for the base page (the dual stage carries both BC and ASTC via merge), sensible `MinLogicalCpus`/`MinDeviceMemoryGB` (0 = don't block devices), `BrotliQualityRelease=11` (final Brotli quality; keep `BrotliQualityDevelopment=0`).
   - Remove the stray `qwe` before `[/Script/Engine.RendererSettings]` in `Config\Wasm\WasmEngine.ini` (or make the MCP write fix it) so only the correct Wasm config applies.
4. **Compile and run inside UE:**
   - Build `LifeDemandDeathEditor Win64 Development` and the game target `LifeDemandDeath Wasm Shipping` (MCP build/compile tool or `Build.bat`), fix compile errors.
   - Open the project in UE 5.9, play in editor/standalone: level loads, content renders, player controls work, no errors in the log.
   - Only after it works in UE do the packaging steps below.

## Step 1 — Build and clean scripts (current state)
- `Build_LifeDemandDeath.cmd` uses the fixed `BuildCookRun` flags (`-build`, `-iostore`, `-unattended`, `-utf8output`, `-map=/Game/FirstPerson/Lvl_FirstPerson`, no `-installed`), runs both texture-set cooks, patches the ASTC stage meta, merges with `-WasmAddTextureSet` into the hosted folder `..\Wasm` and finalizes it in place; release check runs last. Any failed step exits non-zero. UAT is always given `-NoCleanStage` (its default is to delete the whole stage directory, which now holds hand-authored pages and docs); `reset_site.ps1` clears only generated files before each staging run because UnrealPak cannot overwrite existing paks.
- `Build_LifeDemandDeath_Clean.cmd` deletes only generated outputs (see above) and is never called by the build. Build outputs live in exactly one folder, the hosted `b\LifeDemandedDeath\Wasm`; the only transient directory is `_m\tmp` (ASTC stage), deleted after the merge.
- Prereqs already checked: `C:\emsdk` is 6.0.10, `EMSDK`/`WASM_EMSDK_ROOT` set, `C:\UE_5.9\Engine\Build\BatchFiles\RunUAT.bat` exists.

## Touch navigation (always visible)
- `Source/LifeDemandDeath/LddTouchControls.*` (`ULddTouchControlsSubsystem`, a `UWorldSubsystem`) adds the shipped touch UI `/Game/Input/Touch/UI_TouchSimple` to the viewport in every game world (PIE, Standalone, WASM/iPhone). The template's `BP_FirstPersonPlayerController` only creates it when `GetPlatformName()` is `IOS`/`Android`, and a Wasm build reports `Wasm`, so phones in the browser got no joysticks.
- Left thumbstick moves, right thumbstick looks, jump button jumps; the widget talks to `BP_FirstPersonCharacter` through `BPI_TouchInterface` as the template intended. If the template's own path already created the widget, the subsystem leaves it alone (no duplicate).
- Wasm touch arrives as touch events (`WasmApplication.cpp` `OnTouch` → `OnTouchStarted/Moved/Ended`), so only the Wasm binary + cook/publish need rebuilding; no page change.
- Rebuild: `Build.bat LifeDemandDeath Wasm Shipping`, then `BuildCookRun ... -skipbuild -cook ...` for BC and ASTC, patch, merge and `finalize_wasm.ps1` (or simply run `Build_LifeDemandDeath.cmd`). `-skipbuild` is needed when the Editor target cannot be built because Live Coding is active in an open editor.

## Step 2 — Build once and run locally
1. (Optional, for a full rebuild) Run `Build_LifeDemandDeath_Clean.cmd`.
2. Run `Build_LifeDemandDeath.cmd` (BC cook ~8 min, ASTC cook ~8 min, merge/package ~8 min).
3. Check `b\LifeDemandedDeath\Wasm\` — it is both the UAT stage and the hosted site (dual texture sets BC + ASTC, `.wasm.gz` + `wasm-gzshim.js`). Hand-authored files there (`index_useframe.html`, `index_inframe.html`, `LddWasm.md`, `LddWasm.yaml`) are kept: `reset_site.ps1` removes only generated files and UAT runs with `-NoCleanStage`; UAT does add `.br` siblings for those files, which are harmless.
4. Run `Play_LifeDemandDeath.bat` (serves repo `b\`, opens `LifeDemandedDeath/Wasm/index.html?ue-session=1`) or serve the site folder with a plain static server and confirm desktop boot.

## Step 3 — `finalize_wasm.ps1` (in-place finalize of the hosted folder)
- There is no mirror/publish copy: `b\LifeDemandedDeath\Wasm` is the only output folder. `reset_site.ps1` removes the previous generated files there before each UAT staging run (authored files are kept); UAT stages directly into it with `-NoCleanStage`. The ASTC flavour stages into the transient `_m\tmp\astc`, is merged with `-WasmAddTextureSet` into `..\Wasm`, and `_m\tmp` is deleted afterwards.
- GitHub Pages cannot send `Content-Encoding: br`, and browser `DecompressionStream` supports **gzip, not brotli** (tested: `DecompressionStream('br')` throws in Chrome). So `finalize_wasm.ps1` gzips `LifeDemandDeath-Wasm-Shipping.wasm` to a single-member `.wasm.gz` (129.8 MB → 36.3 MB), removes raw `.wasm` and `.wasm.br`, copies `Build_Overwrite\wasm-gzshim.js`, and patches `index.html` to load the shim before `wasm-loader.js`.
- `release_check.py` validates the folder: every file <100 MB, no raw `.wasm`/debug/symbols, required files, gzshim before loader, `.wasm.gz` decompresses to `\0asm` and matches manifest size/sha1.
- Dual texture sets (scripted in `Build_LifeDemandDeath.cmd`): an ASTC-only stage fails on desktop GPUs without `texture-compression-astc`, and an ASTC stage with empty `RequiredTextureFeatures` defaults to BC and fails on iPhone. ASTC cook (`-cookflavor=ASTC`) → `_m\tmp\astc\Wasm_ASTC`, patch `index.html` `ue-texture-formats` to `texture-compression-astc`, merge `-skipbuild -skipcook -stagingdirectory=<deployment root> -WasmAddTextureSet=_m\tmp\astc\Wasm_ASTC`. The page carries `<meta name="ue-texture-sets" content="bc=texture-compression-bc;astc=texture-compression-astc">`; phones/Apple GPUs select ASTC, desktop GPUs select BC.

## Step 4 — `release_check.py` (before check-in)
Run `py -3 _m\release_check.py` (default site `..\Wasm`). Current result: PASS — 150 files, 146.3 MiB, largest 36.3 MiB (warning: `UECommandLine.txt` is public: `-project="../../../LifeDemandDeath/LifeDemandDeath.uproject"`).

## Step 5 — View the Wasm and test inside GitHub Pages
**Local ways:**
- UE Editor PIE / Standalone — content check only (Step 0), not Wasm.
- UE **Platforms > Wasm > Local Browser** / UAT `-run` — staged Wasm opened with isolation headers (desktop check).
- `Play_LifeDemandDeath.bat` / `play-lifedemanddeath.sh` — runs `serve.py --root Wasm --port 8980 --open "index.html?ue-session=1"` → opens `http://127.0.0.1:8980/index.html?ue-session=1`; `serve.py` serves `.br` with `Content-Encoding: br` and byte ranges. Best local check with `.br` siblings present.
- Manual/LAN: `python serve.py --root Wasm --port 8980 --open index.html`; for a phone add `--bind 0.0.0.0 --tls-cert <cert.pem> --tls-key <key.pem>` (HTTPS secure context required) and optionally `--net 50mbit --log-json <file>`.
- Direct `file://` does not work (no headers/secure context).

**GitHub Pages test list** (after manual check-in; base `https://aigap.no/b/LifeDemandedDeath/Wasm/`):
- `…/` or `/index.html` — normal public page; cover → game.
- `?sw=0` — bypass service-worker/data cache (diagnose stale deploys).
- `?debug=1` — debug overlay (`wasm-debug.js`).
- `?compat=1` — compatibility card/diagnostics; check older iPhone gets the "needs iOS 26" message.
- `?gpucheck=1` — GPU adapter probe (desktop diagnostic).
- `?tier=forward` / `?tier=deferred` — force renderer tier (deferred only if both tiers cooked).
- `?threads=0` / `?threads=1` — force single/threaded; with `SingleThreaded` config use 0; threaded needs isolated parent/page.
- `?startgate=off|auto|tap|focus` — start-gate control.
- `?harness=1` — no cover/no hint harness page (automated smoke; when LddMin template is carried over).
- `index_notest.html` — start-up list hidden + compat gate neutralized; **test only**, don't make it the public entry page.
- `proto/index.html` — device-frame hub with iPhone/iPad/VR-set/Mac/PC buttons, transparent-over-HTML toggle, query-switch pass-through and a postMessage **bridge console** (Step 6).
- `proto/qr.html` — **tap-the-QR portal**: the frame lives exactly where the QR is printed on a book page; no load until tapped, transparent over the paper, then the QR dissolves into a world and the frame grows out of the slot.
- `proto/music.html` — **Wasm as music player / visualiser**: the stage is the album art under CSS cover typography + track title; parent owns the clock and posts `music`, the frame answers `beat`/`ended`.
- `proto/reader.html?page=2` — **book + music + Wasm together**: flipping pages posts `page`+`theme` and starts the song printed on that page; clicking the stage hotspot posts `goto` and turns the book; “Wasm behind the text” overlays the transparent stage under the page text.
- `proto/demo-frame.html`, `proto/ldd-bridge.js` — shared transparent demo stage and bridge used by all `proto/` pages until `proto/Wasm/index.html` is published (auto-detected per request; force with `?engine=demo|ue`). The demo stage implements the protocol; the real UE page has no bridge yet, so `proto/` also offers a same-origin DOM `poke` fallback for an opaque frame.
- Direct payload/manifests: `…/LifeDemandDeath/Binaries/Wasm/LifeDemandDeath-Wasm-Shipping.wasm.gz`, `wasm-manifest.json`, `wasm-cache.json`, `sw.js`; containers under `…/LifeDemandDeath/Content/Paks/` (Range test 206).
- Query switches come from the LddMin `wasm-*.js` template that must be brought over with `index.html`; if not copied they are ignored.

**Real devices:** iPhone iOS 26+ Safari (landscape, Shipping), iPad, Android Chrome 121+, Mac, Windows. Older iPhone shows the "needs iOS 26" message, not a black screen.
## Step 6 — iframe prototype (device frame + creative embedding cases)
Publish `_m\proto\` → `.../proto/` and the Wasm stage → `.../proto/Wasm/` (same-origin; a `proto/Wasm/index.html` relative to the prototype folder). The prototypes are static HTML/JS, open them locally with any static server (`python -m http.server --directory _m` → `http://127.0.0.1:8000/proto/`), no build step.

**Files**
- `proto/index.html` — device-frame hub. Buttons: **iPhone** 393×852 / 852×393, **iPad** 1024×768, **VR-set** 1280×720 (sizing only; no WebXR), **Mac** 1440×900, **PC** 1920×1080, **Fit window**. Shows `W×H CSS px, DPR, aspect × scale`, rotate, reload, background picker (dark/checker/paper/none), **Transparent over HTML** (rounded clear frame over an HTML page behind), query pass-through (`tier=forward`, `debug=1`, `sw=0`, `compat=1`) and a **bridge console**: send `hello/activate/pause/resume/mute/volume/music/page/theme/ping`, see every `p2f`/`f2i` message and the ping RTT; `poke click` / `poke Esc` synthesize DOM events into a same-origin opaque UE frame.
- `proto/qr.html` — QR portal (see below).
- `proto/music.html` — music player / visualiser (see below).
- `proto/reader.html?page=2` — reader + music + Wasm (see below).
- `proto/demo-frame.html` — transparent canvas **demo stage** implementing the child side of the bridge in three modes: `qr` (pseudo-QR tile that dissolves into a starfield + heartbeat), `viz` (radial spectrum from `music` messages, posts `beat`), `page` (mood-tinted embers + heartbeat; click posts `goto`), `idle` (ambient heartbeat).
- `proto/ldd-bridge.js` — the shared bridge (`LddBridge.parent(frame)` / `LddBridge.child()` / `LddBridge.engine({mode})`), deterministic pseudo-QR tile drawing, and `passKeys`.
- `proto/Wasm/` — the real UE stage copied from the hosted folder `b\LifeDemandedDeath\Wasm\` when it is staged. **Engine auto-detect:** each page does a `HEAD` on `../Wasm/index.html`; if it is published the page loads the real stage (passing `tier/debug/sw/compat/...` through), otherwise it loads `demo-frame.html`. Force with `?engine=ue|demo` or the engine dropdown.

**Bridge protocol** (flat objects, `{ldd:1, type, ...}`; everything is `postMessage(…,'*')` so it works cross-origin on Pages):
- parent → frame: `hello`, `activate{x,y}`, `pause`, `resume`, `mute{on}`, `volume{v}`, `music{playing,pos,dur,track{id,title,artist,bpm,hue,vol}}`, `page{book,page,total,mood,accent,hot,line,song}`, `theme{alpha,accent,seed}`, `command`, `ping{id,t}`.
- frame → parent: `ready{engine,caps}`, `progress{p,label}`, `started`, `state{…}`, `beat{pos}`, `ended{manual}`, `goto{page,song}`, `log`, `pong{re,t}`.
- **UE integration still to add (not built):** the stock UE page has no bridge. Until a tiny `wasm-ldd-bridge.js` (≈30 lines: `window.addEventListener('message', …)` mapping to the game's start/look/audio hooks and `parent.postMessage({ldd:1,type:'ready',…})`) is appended to the stage `index.html`, the real stage only works in the hub via `poke` (same-origin DOM events) or as a plain embedded frame. The prototype pages already speak the protocol, so the real stage becomes interactive as soon as that shim exists.

**Creative cases the prototypes implement**
1. **QR opens a door (`qr.html`).** The iframe sits exactly over the QR printed in the book page (slot rect), transparent, loaded only when tapped (no autoplay, no 40 MB download before the reader asks). Tap → frame fades in over the printed code → `activate` → the QR dissolves into particles and a world (demo) → `started` → the frame grows out of the QR slot into a centered stage while the rest of the page dims. `goto` from the frame turns the page; page turns send `page` + `theme{accent,mood}` back. Reset returns to the printed poster and destroys the iframe. This is the book-integrated version of the QR codes the real reader (`b/_r`) already shows in its Share panel.
2. **Wasm as a music player (`music.html`).** Square art area = transparent iframe (`mode=viz`). The parent owns the player clock and posts `music` four times a second; the frame posts `beat` (dot pulse) and `ended` when the art is clicked (→ play/pause). CSS cover art with big “Life Demanded Death” typography sits **under** the canvas and the track title **over** it; with **partly transparent** the visualizer glows over the HTML cover — the same layering the real build gets if alpha propagation works (see gap #7). Real audio source = `spotify-music.js` Spotify embed (or an `<audio>` track) added to the bar by the same code.
3. **Book + music + Wasm (`reader.html`).** A page flip posts `page{book,page,mood,accent,hot,line,song}` + `theme{accent}` and starts the song printed on that page (♪ line title is clickable); the stage posts `goto{page}` from its pulsing hotspot and the book turns to that page and starts its song. **“Wasm behind the text”** moves the transparent stage under the page text so the heartbeat/embers glow through as living ink (demo only; the opaque UE canvas is the GO/NO-GO test). Keyboard ◀ ▶ / Space.

**GO/NO-GO checks (real stage, once `b\LifeDemandedDeath\Wasm` is staged)**
- Opaque UE canvas: overlaid text is hidden → keep the side-panel layouts (music/reader) and the QR portal's “grow out of the slot” end state; mark transparency NO-GO until #7 (`PropagateAlpha`) is tested.
- Real UE build is linked with `-pthread`/shared memory even when runtime threading is `single` (`wasm-compat.js` checks shared memory; `bInjectIsolationHeaders=True` + `sw.js` provide COOP/COEP on Pages). A plain iframe works only if the parent page is also cross-origin isolated (or the reader provides `allow="cross-origin-isolated"` and is isolated itself). The demo engine needs no isolation.
- Real stage in `proto/`: set engine `ue` (or publish `proto/Wasm/`); expect `ue · no bridge yet` in the console until `wasm-ldd-bridge.js` exists; `poke click` should trigger the UE “Tap to start” gate because the frame is same-origin.

## Spatial foundations — Geometry, Topology, Hierarchy, Operations

The Einstein Hat environment is not simply a two-dimensional tiling rendered inside a three-dimensional game engine. It is a spatial system in which geometry, topology, hierarchy and operations jointly define the structure and behaviour of a virtual world.

These four foundations describe different aspects of the same environment:

- **Geometry:** Where things are.
- **Topology:** How things relate.
- **Hierarchy:** How things are ordered and organized.
- **Operations:** What can be done within the world.

They must be understood separately, but implemented as cooperating systems.

The distinction is fundamental. Two objects can occupy different geometric positions while sharing the same topological relationship. A hierarchy can organize millions of geometric objects without storing their individual world positions. An operation can be valid at one hierarchical level but unavailable or meaningless at another.

The result is a world whose spatial organization is not dependent on a conventional regular grid.

### 1. Geometry — Where something is

Geometry describes the actual spatial existence of objects. It answers questions such as:

- Where is a Hat?
- What is its shape?
- Where are its vertices and edges?
- What is its orientation?
- How far apart are two objects?
- Where does one region end and another begin?

In EinsteinHatTiler, the fundamental geometric representation is the two-dimensional XY plane.

The Hat is a 13-sided polygon. Its underlying kite decomposition provides a finer geometric structure. Hats combine into metatiles (H, T, P and F), which in turn combine recursively into supertiles.

Each level has its own geometry, but all levels ultimately refer to the same underlying spatial system.

The geometry must preserve actual coordinates and transformations. It cannot assume that every higher-level structure is a uniformly scaled version of the lower level.

**Geometric properties.** The geometric system is responsible for exact coordinates, polygon boundaries, vertices and edges, distances and displacement vectors, rotations and reflections, relative positioning, point containment, and geometric intersections.

The implementation uses exact integer lattice representations internally, with floating-point conversion reserved for the Unreal Engine presentation boundary.

**Geometric transformation.** The geometry can change its presentation without changing the underlying identity of the spatial structure: rotate a Hat, reflect a Hat, combine several Hats into a metatile, combine metatiles into a supertile, introduce elevation, bend or extrude a region into three dimensions. These transformations must preserve the applicable geometric constraints.

**Geometry establishes the spatial ground truth.**

### 2. Topology — How things relate

Topology describes relationships between objects independently of their precise geometric measurements. It answers different questions:

- Which Hats are neighbours?
- Which regions share a boundary?
- Which objects are connected?
- Can one region be reached from another?
- What happens when a boundary is crossed?
- Does a connection remain valid after a geometric transformation?

Two regions can have very different shapes and still have the same relevant topological relationship. For example, two neighbouring Hats remain neighbours whether their shared boundary is viewed at one scale or as part of a much larger supertile.

This distinction is especially important in an aperiodic tiling. A conventional rectangular grid provides predictable neighbours and regular directions. The Einstein Hat tiling does not provide that same regularity. Neighbour relationships must be derived from actual shared boundaries and validated geometric transformations.

**Topological properties.** The topological system is responsible for adjacency, connectivity, boundary relationships, neighbour identification, region containment relationships, connected paths, boundary crossing, and preservation of relationships through valid transformations.

Topology allows the navigation system to understand the structure of the world without repeatedly calculating everything from raw polygon coordinates.

**Geometry versus topology.** Consider two Hats sharing an edge. Geometry tells us where the Hats are, where their shared edge is, and what its length and orientation are. Topology tells us that the Hats are neighbours, that crossing the shared edge changes the current region, and which region is reached by crossing it. The distinction allows the world to change geometrically without necessarily changing its connectivity.

**Topology establishes the relational ground truth.**

### 3. Hierarchy — How things are ordered and organized

Hierarchy introduces a recursive organization of spatial structures. Instead of treating every Hat as an independent object, EinsteinHatTiler organizes the world into increasingly larger structures:

| Level | Structure |
|---|---|
| -1 | Kite |
| 0 | Hat |
| 1 | Metatile (H, T, P or F) |
| 2 | 1-supertile |
| 3 | 2-supertile |
| 4 | 3-supertile |
| 5 | 4-supertile |
| 6 | 5-supertile |

Each higher level contains lower-level structures. This is not simply a visual grouping mechanism or a conventional level-of-detail system. It is an actual structural organization of the tiling.

A supertile has its own identity, geometry, orientation, children and neighbours. Its children retain their own identities and relationships.

**Hierarchical dimensional collapse.** In a conventional two-dimensional coordinate system, a position is expressed using two coordinates: `P=(x,y)`. In the hierarchical representation, a location can instead be identified by its path through the hierarchy: `H=(s_0,s_1,s_2,…,s_n)`, where each `s_i` identifies a child within its parent structure. This path can be encoded as a single mixed-radix integer, as implemented by `HatHierarchyId`.

The important conceptual change is that the system no longer needs to use an independent pair of coordinates as the primary identity of every spatial object. Instead, identity can be established through hierarchical membership.

This is a form of **dimensional collapse in spatial representation**: two-dimensional spatial organization is accessed through a single hierarchical address. It does not eliminate the underlying XY geometry; it changes the representation through which the world is addressed, navigated and manipulated.

The hierarchy and geometry therefore coexist:

- The hierarchy identifies an object.
- The geometry establishes its actual spatial position.
- The transformation system establishes its orientation and relative placement.
- The topology establishes its relationships with neighbouring objects.

**Hierarchical properties.** The hierarchical system is responsible for parent-child relationships, recursive grouping, hierarchical identity, child selection, parent lookup, hierarchical addressing, level-dependent operations, and coarse-to-fine spatial resolution.

**Hierarchy is not just scale.** A higher-level object is not necessarily a simple enlargement of a lower-level object. Different metatile and supertile types have different child counts, shapes and substitution rules. Consequently, the hierarchy must preserve the actual structure rather than assume a constant scale factor.

**Hierarchy establishes the organizational ground truth.**

### 4. Operations — What can be done within the world

Operations define the actions that are meaningful and permitted within the virtual world. This is where the previous three foundations become an operational environment. An operation can depend on geometry, topology, hierarchy, or a combination of all three.

For example, moving between two neighbouring Hats requires:

1. Geometry to determine the current position and movement.
2. Topology to identify the shared boundary and neighbouring Hat.
3. Hierarchy to update the object's spatial identity.
4. An operation to execute the transition.

**Operations are representation-dependent.** Not every operation available in a conventional XY coordinate system must remain available in the hierarchical representation. Likewise, the hierarchy makes operations possible that would otherwise require substantial spatial searching:

| Operation | Geometric requirement | Topological requirement | Hierarchical requirement |
|---|---|---|---|
| Rotate | Position and orientation | None necessarily | Update transform |
| Find neighbour | Shared boundary geometry | Adjacency | Identify neighbouring node |
| Move across boundary | Continuous position | Boundary crossing | Update hierarchy address |
| Find parent | None necessarily | Containment relationship | Parent lookup |
| Find child | Geometric region | Containment | Child lookup |
| Navigate long distances | Displacement | Connectivity | High-level route |
| Refine a route | Local geometry | Local adjacency | Descend hierarchy |
| Change elevation | XY position | Seam continuity where required | Select applicable level |

Some operations are only meaningful at particular levels. For example, a kite-level operation may be unnecessarily expensive or meaningless when the system is operating on a large supertile. Conversely, a high-level operation cannot necessarily resolve the exact position of a character's foot on an individual Hat. The system should therefore support operations at multiple hierarchical levels.

**Operational constraints.** Operations must respect the structure of the world:

- A boundary crossing must lead to an actual neighbouring region.
- A rotation must preserve the relevant geometric relationships.
- A parent-child transition must respect the substitution structure.
- A route must follow valid connections.
- A high-level movement must be refinable into valid lower-level movements.
- Elevation and bending must not invalidate planar tiling relationships.

These restrictions are not merely implementation limitations. They are part of the rules defining the virtual world.

**New operations through hierarchy.** The hierarchy also creates opportunities for operations that are difficult to implement efficiently using conventional spatial representations:

- Navigating between large regions without expanding every individual Hat.
- Identifying entire regions through compact hierarchical addresses.
- Performing operations on a complete supertile.
- Changing the representation level without changing the underlying spatial identity.
- Refining a high-level operation into increasingly precise local operations.
- Applying procedural properties to entire hierarchical regions.

**Operations establish the behavioural ground truth.**

### 5. How the four foundations work together

The four foundations should not be implemented as competing representations of the world. They are complementary descriptions of the same underlying environment.

Consider a character moving through the Einstein Hat world:

1. **Geometry** determines the character's actual position and the boundaries of the current Hat.
2. **Topology** identifies the neighbouring Hat when the character crosses a boundary.
3. **Hierarchy** updates the character's hierarchical address and identifies the containing metatile and supertile.
4. **Operations** determine how the movement is executed, how the next region is selected and when higher or lower levels are used.

The same logic applies to much larger operations. A character can navigate between distant supertiles without expanding every intervening Hat. As the destination approaches, the navigation system can progressively refine the route.

The hierarchy provides scale; topology provides connectivity; geometry provides precision; operations provide behaviour.

**How the four foundations cooperate.** A character moves through the world:

- **Geometry** supplies the continuous position and the exact polygon of the current leaf.
- **Topology** identifies the neighbouring leaf when a boundary is crossed.
- **Hierarchy** updates the single hierarchical address that now represents the new location.
- **Operations** decide whether the movement stays at the current level or jumps to a coarser or finer level.

The same pattern scales. A long-distance journey is planned at high hierarchical levels using topological neighbour vectors. As the destination approaches, geometry and topology at lower levels refine the route.

Geometry gives precision. Topology gives connectivity. Hierarchy gives identity and scale. Operations give behaviour. No foundation is allowed to invent information that belongs to another.

When they remain distinct and consistent, the continuous plane can be addressed by a single integer while remaining geometrically exact and topologically coherent at every scale.

**Separation of responsibilities:**

| Foundation | Primary question | Authoritative information |
|---|---|---|
| Geometry | Where is it? | Exact coordinates and shapes |
| Topology | How is it connected? | Adjacency and boundaries |
| Hierarchy | Where does it belong? | Recursive identity and structure |
| Operations | What can happen? | Rules, constraints and transformations |

Each foundation must have a clear responsibility. No subsystem should silently substitute its own approximation for information owned by another.

### 6. The resulting world model

The combination of these four foundations establishes a virtual world that is not dependent on a conventional grid. It has:

- A geometrically exact underlying spatial structure.
- A relational structure derived from actual connectivity.
- A recursive hierarchy that can extend to arbitrary conceptual depth.
- An operational model that supports actions at different levels of abstraction.

The distinction between spatial position and spatial identity is particularly important. A conventional world often treats coordinates as the primary means of identifying objects. EinsteinHatTiler can instead use hierarchical identity as the primary means of addressing spatial objects, while retaining exact geometry for positioning and interaction.

This makes it possible to represent and navigate a very large world without requiring every object to exist as an independently stored world-space position.

**The fundamental design principle is that geometry, topology, hierarchy and operations must remain distinct, but must always agree.**

### 7. Mapping to this plan

- This world model is the design foundation for the Einstein Hat content/terrain/placements referenced in [`plan.md`](plan.md) (`PTheOldIsNoMore`) and detailed in [`plan_arEinsteinHats.md`](plan_arEinsteinHats.md); the existing `_m\_plan` prototype (`index.html`, `js\hierarchy.js`, `hat-outline.svg`) is the first running expression of it.
- **Geometry** maps to the exact integer/half-step lattice and `ExactToWorldFTransform` / `WorldToExactLattice` boundaries in `plan_arEinsteinHats.md` (float only at the Unreal presentation boundary).
- **Topology** maps to edge-based adjacency and neighbour tables; adjacency comes from shared boundaries, not grid directions.
- **Hierarchy** maps to the mixed-radix 64-bit `HatHierarchyId` and `EvaluateHierarchyToExact` top-down evaluation; `HatHierarchyId` is the primary spatial address, with geometry kept for exact position and interaction.
- **Operations** maps to the MVP operations (forward evaluation, find neighbours, move across boundary, world XY → hierarchy ID, destination descent) and to coarse-to-fine routing at multiple levels.
- Keep this work separate from the WASM build/tier pipeline above: spatial foundations proceed on the UE/WASM target once the existing package boots, and must not impose extra cost on PREMIUM/MID/MINIMUM runtime tiers or the BC/ASTC texture pipeline.

## Next actions
1. Run `Build_LifeDemandDeath_Clean.cmd` → `Build_LifeDemandDeath.cmd`; both exit 0; release check PASS (150 files, 146.3 MiB, dual BC+ASTC).
2. Check in the updated `b\LifeDemandedDeath\Wasm` (no raw `.wasm`) via GitHub Desktop/web; confirm Pages URL loads.
3. Real-device check: iPhone iOS 26+ Safari (ASTC set), iPad, Android Chrome 121+, Windows/desktop GPU, Mac with WebGPU-capable GPU. A Mac reporting `nvidia kepler / WEBGPU ERROR device lost (4): Device creation failed` has no usable WebGPU device — not a site config issue.
4. Implement the spatial foundations above for the Einstein Hat world (geometry + topology + hierarchy + operations), starting from the `plan_arEinsteinHats.md` MVP milestones and the existing `_m\_plan` prototype; validate exact coordinates, adjacency and hierarchical addressing before GPU/material/terrain work.
5. Step 6 prototype, then ongoing iterations.

## Only decision needed now
- Forward-only cook (smaller, phone-first) or both forward+deferred tiers? Default: both until size/perf shows otherwise.