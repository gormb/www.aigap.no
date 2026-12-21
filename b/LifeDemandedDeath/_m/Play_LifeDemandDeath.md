# Play_LifeDemandDeath — WASM on GitHub Pages

Short action plan for **UE 5.9 release** (installed at `C:\UE_5.9`, project `C:\doc\LifeDemandDeath\LifeDemandDeath.uproject`).

Two build files (keep it that way):
- **Build:** `Build_LifeDemandDeath.cmd` — full rerunnable build: BC Shipping compile/cook/stage/package → ASTC cook/stage/package (`-cookflavor=ASTC`, same binaries) → `patch_astc_meta.ps1` marks ASTC stage as `texture-compression-astc` → merge via `-WasmAddTextureSet` → `publish_wasm.ps1` → `release_check.py`. Writes `_dual\Bc`, `_dual\Astc`, `_m\Wasm`, `..\Wasm`.
- **Clean:** `Build_LifeDemandDeath_Clean.cmd` — removes only generated outputs (`_m\Wasm`, `_m\Wasm_ASTC*`, `_m\_archive`, `_m\_dual`, `..\Wasm`, project `Saved\Cooked\Wasm*`, `Saved\StagedBuilds\Wasm*`, `Saved\Temp\Wasm`, locks and `_build_run.log`). Leaves scripts, docs, `_plan`, `proto`, Config and Content alone.
- **Play:** `Play_LifeDemandDeath.bat` serves `_m\Wasm\` and opens `index.html?ue-session=1` (local full stage: raw `.wasm` + `.br`).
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
- `Build_LifeDemandDeath.cmd` uses the fixed `BuildCookRun` flags (`-build`, `-iostore`, `-unattended`, `-utf8output`, `-map=/Game/FirstPerson/Lvl_FirstPerson`, no `-installed`), runs both texture-set cooks, patches the ASTC stage meta, merges with `-WasmAddTextureSet`, then calls publish and release check. Any failed step exits non-zero.
- `Build_LifeDemandDeath_Clean.cmd` deletes only generated outputs; `_dual` is recreated by the build script before cooking so reruns never reuse old stages.
- Prereqs already checked: `C:\emsdk` is 6.0.10, `EMSDK`/`WASM_EMSDK_ROOT` set, `C:\UE_5.9\Engine\Build\BatchFiles\RunUAT.bat` exists.

## Step 2 — Build once and run locally
1. Run `Build_LifeDemandDeath_Clean.cmd`.
2. Run `Build_LifeDemandDeath.cmd` (full clean build; BC cook ~10 min, ASTC cook ~8 min, merge ~8 min).
3. Check `_m\_dual\Bc\Wasm\` (dual stage: BC + ASTC containers), `_m\Wasm\` (local raw/br), `b\LifeDemandedDeath\Wasm\` (site with `.wasm.gz` + `wasm-gzshim.js`).
4. Run `Play_LifeDemandDeath.bat` or serve the site folder with a plain static server and confirm desktop boot.

## Step 3 — `publish_wasm.ps1` (publish site folder)
- Mirrors `_m\_dual\Bc\Wasm` (dual texture-set stage: BC for desktop + ASTC for phones in `Content/Paks/ASTC`) → `_m\Wasm` (full local stage for `Play_LifeDemandDeath.bat` / `serve.py`, raw `.wasm` kept) and → `..\Wasm` (GitHub Pages folder).
- GitHub Pages cannot send `Content-Encoding: br`, and browser `DecompressionStream` supports **gzip, not brotli** (tested: `DecompressionStream('br')` throws in Chrome). So the site copy gzips `LifeDemandDeath-Wasm-Shipping.wasm` to a single-member `.wasm.gz` (129.8 MB → 36.3 MB), removes raw `.wasm` and `.wasm.br`, copies `Build_Overwrite\wasm-gzshim.js`, and patches `index.html` to load the shim before `wasm-loader.js`.
- Local `serve.py` serves raw `.wasm` (with `Content-Encoding: br`) so `Play_LifeDemandDeath.bat` uses `_m\Wasm`; the site folder `b\LifeDemandedDeath\Wasm` is what to check in (no raw >100 MB `.wasm`).
- `release_check.py` validates the site folder: every file <100 MB, no raw `.wasm`/debug/symbols, required files, gzshim before loader, `.wasm.gz` decompresses to `\0asm` and matches manifest size/sha1.
- Dual texture sets (now scripted in `Build_LifeDemandDeath.cmd`): an ASTC-only stage fails on desktop GPUs without `texture-compression-astc`, and an ASTC stage with empty `RequiredTextureFeatures` defaults to BC and fails on iPhone. Site stage: BC cook → `_dual\Bc`, ASTC cook (`-cookflavor=ASTC`) → `_dual\Astc`, patch `_dual\Astc\Wasm_ASTC\index.html` `ue-texture-formats` to `texture-compression-astc`, merge `-skipbuild -skipcook -stagingdirectory=_dual\Bc -WasmAddTextureSet=_dual\Astc\Wasm_ASTC`. The page carries `<meta name="ue-texture-sets" content="bc=texture-compression-bc;astc=texture-compression-astc">`; phones/Apple GPUs select ASTC, desktop GPUs select BC. Site: 150 files, 146.3 MiB, largest 36.3 MiB; verified boot on plain static serve in Chrome 159 (BC set) to rendered level.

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
- `proto/Wasm/` — the real UE stage copied from `_m\Wasm\` when it exists. **Engine auto-detect:** each page does a `HEAD` on `../Wasm/index.html`; if it is published the page loads the real stage (passing `tier/debug/sw/compat/...` through), otherwise it loads `demo-frame.html`. Force with `?engine=ue|demo` or the engine dropdown.

**Bridge protocol** (flat objects, `{ldd:1, type, ...}`; everything is `postMessage(…,'*')` so it works cross-origin on Pages):
- parent → frame: `hello`, `activate{x,y}`, `pause`, `resume`, `mute{on}`, `volume{v}`, `music{playing,pos,dur,track{id,title,artist,bpm,hue,vol}}`, `page{book,page,total,mood,accent,hot,line,song}`, `theme{alpha,accent,seed}`, `command`, `ping{id,t}`.
- frame → parent: `ready{engine,caps}`, `progress{p,label}`, `started`, `state{…}`, `beat{pos}`, `ended{manual}`, `goto{page,song}`, `log`, `pong{re,t}`.
- **UE integration still to add (not built):** the stock UE page has no bridge. Until a tiny `wasm-ldd-bridge.js` (≈30 lines: `window.addEventListener('message', …)` mapping to the game's start/look/audio hooks and `parent.postMessage({ldd:1,type:'ready',…})`) is appended to the stage `index.html`, the real stage only works in the hub via `poke` (same-origin DOM events) or as a plain embedded frame. The prototype pages already speak the protocol, so the real stage becomes interactive as soon as that shim exists.

**Creative cases the prototypes implement**
1. **QR opens a door (`qr.html`).** The iframe sits exactly over the QR printed in the book page (slot rect), transparent, loaded only when tapped (no autoplay, no 40 MB download before the reader asks). Tap → frame fades in over the printed code → `activate` → the QR dissolves into particles and a world (demo) → `started` → the frame grows out of the QR slot into a centered stage while the rest of the page dims. `goto` from the frame turns the page; page turns send `page` + `theme{accent,mood}` back. Reset returns to the printed poster and destroys the iframe. This is the book-integrated version of the QR codes the real reader (`b/_r`) already shows in its Share panel.
2. **Wasm as a music player (`music.html`).** Square art area = transparent iframe (`mode=viz`). The parent owns the player clock and posts `music` four times a second; the frame posts `beat` (dot pulse) and `ended` when the art is clicked (→ play/pause). CSS cover art with big “Life Demanded Death” typography sits **under** the canvas and the track title **over** it; with **partly transparent** the visualizer glows over the HTML cover — the same layering the real build gets if alpha propagation works (see gap #7). Real audio source = `spotify-music.js` Spotify embed (or an `<audio>` track) added to the bar by the same code.
3. **Book + music + Wasm (`reader.html`).** A page flip posts `page{book,page,mood,accent,hot,line,song}` + `theme{accent}` and starts the song printed on that page (♪ line title is clickable); the stage posts `goto{page}` from its pulsing hotspot and the book turns to that page and starts its song. **“Wasm behind the text”** moves the transparent stage under the page text so the heartbeat/embers glow through as living ink (demo only; the opaque UE canvas is the GO/NO-GO test). Keyboard ◀ ▶ / Space.

**GO/NO-GO checks (real stage, once `_m\Wasm` is published)**
- Opaque UE canvas: overlaid text is hidden → keep the side-panel layouts (music/reader) and the QR portal's “grow out of the slot” end state; mark transparency NO-GO until #7 (`PropagateAlpha`) is tested.
- Real UE build is linked with `-pthread`/shared memory even when runtime threading is `single` (`wasm-compat.js` checks shared memory; `bInjectIsolationHeaders=True` + `sw.js` provide COOP/COEP on Pages). A plain iframe works only if the parent page is also cross-origin isolated (or the reader provides `allow="cross-origin-isolated"` and is isolated itself). The demo engine needs no isolation.
- Real stage in `proto/`: set engine `ue` (or publish `proto/Wasm/`); expect `ue · no bridge yet` in the console until `wasm-ldd-bridge.js` exists; `poke click` should trigger the UE “Tap to start” gate because the frame is same-origin.

## Next actions
1. Run `Build_LifeDemandDeath_Clean.cmd` → `Build_LifeDemandDeath.cmd`; both exit 0; release check PASS (150 files, 146.3 MiB, dual BC+ASTC).
2. Check in the updated `b\LifeDemandedDeath\Wasm` (no raw `.wasm`) via GitHub Desktop/web; confirm Pages URL loads.
3. Real-device check: iPhone iOS 26+ Safari (ASTC set), iPad, Android Chrome 121+, Windows/desktop GPU, Mac with WebGPU-capable GPU. A Mac reporting `nvidia kepler / WEBGPU ERROR device lost (4): Device creation failed` has no usable WebGPU device — not a site config issue.
4. Step 6 prototype, then ongoing iterations.

## Only decision needed now
- Forward-only cook (smaller, phone-first) or both forward+deferred tiers? Default: both until size/perf shows otherwise.