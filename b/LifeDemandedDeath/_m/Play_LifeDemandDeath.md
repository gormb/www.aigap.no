# Play_LifeDemandDeath — WASM on GitHub Pages

Short action plan for **UE 5.9 release** (installed at `C:\UE_5.9`, project `C:\doc\LifeDemandDeath\LifeDemandDeath.uproject`).

Two build files (keep it that way):
- **Build:** `Build_LifeDemandDeath.cmd` (currently `-skipbuild -installed`, archives `Wasm_ASTC` to `_m`, copies `Build_Overwrite\*.js|html`).
- **Clean:** `Build_LifeDemandDeath_Clean.cmd` (`rd /s /q Wasm_ASTC` + `Wasm_ASTC-Debug`; add `rd /s /q Wasm` when the publish folder exists).
- **Play:** `Play_LifeDemandDeath.bat` serves `_m\Wasm\` and opens `index.html?ue-session=1`.
- **Reference:** `b\Ue\` (LddMin) — `LddMin.cmd`, `LddMin_Pack\Wasm2\index.html`, `wasm-*.js`; `.br` files are served locally by `serve.py` (`Content-Encoding: br`) and decoded on GitHub Pages by `wasm-br-worker.js` / a `br` shim.
- **Publish:** manual check-in to GitHub Pages via GitHub Desktop/web (for now).

**Old iPhones:** UE 5.9's Wasm renderer is WebGPU → iOS 26+. iOS ≤ 18 gets a clear "needs iOS 26" message.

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
   - Clear `RequiredTextureFeatures`, sensible `MinLogicalCpus`/`MinDeviceMemoryGB` (0 = don't block devices), `BrotliQualityRelease=11` (final Brotli quality; keep `BrotliQualityDevelopment=0`).
   - Remove the stray `qwe` before `[/Script/Engine.RendererSettings]` in `Config\Wasm\WasmEngine.ini` (or make the MCP write fix it) so only the correct Wasm config applies.
4. **Compile and run inside UE:**
   - Build `LifeDemandDeathEditor Win64 Development` and the game target `LifeDemandDeath Wasm Shipping` (MCP build/compile tool or `Build.bat`), fix compile errors.
   - Open the project in UE 5.9, play in editor/standalone: level loads, content renders, player controls work, no errors in the log.
   - Only after it works in UE do the packaging steps below.

## Step 1 — Fix the build command (`Build_LifeDemandDeath.cmd`, minimal line edits only)
- Change `-skipbuild` → `-build`; remove `-installed`; add `-iostore -unattended -utf8output`.
- Archive to `_m\_archive` instead of `_m`, so the raw `.wasm` never lands in the site folder.
- Keep the three `copy` lines but remove `>nul` so missing files are visible; fix `Build_Overwrite\index.html` (currently missing — take LddMin's page and point it at LifeDemandDeath) or drop that copy line.
- Prereqs already checked: `C:\emsdk` is 6.0.10, `EMSDK`/`WASM_EMSDK_ROOT` set, `C:\UE_5.9\Engine\Build\BatchFiles\RunUAT.bat` exists.

## Step 2 — Build once and run locally
1. Run `Build_LifeDemandDeath_Clean.cmd`.
2. Run `Build_LifeDemandDeath.cmd` (first cook 15+ min).
3. Check `_m\_archive\Wasm\` has `index.html`, `wasm-*.js`, `sw.js`, `LifeDemandDeath\Binaries\Wasm\*.js|.wasm`, `LifeDemandDeath\Content\Paks\*.ucas|.utoc|.pak`, `wasm-manifest.json`, `wasm-cache.json`.
4. Put it in `_m\Wasm\`, run `Play_LifeDemandDeath.bat`, confirm it starts in desktop Chrome.

## Step 3 — `publish_wasm.ps1` (stage + convert to `.br` before check-in)
- Mirror `_m\_archive\Wasm` → `_m\Wasm` (`robocopy /MIR`); delete `Wasm-Debug`, `*.symbols`, `*.psym`, `*.lock`, `*.tmp`, logs. Keep raw files locally for `serve.py`.
- **Convert to `.br` before check-in:** Brotli-compress at quality 11 (set `BrotliQualityRelease=11` so UAT's own `.br` is final quality, or recompress in the publish script and overwrite UAT's quality-5 `.br`). Required: `LifeDemandDeath-Wasm-Shipping.wasm` → `.wasm.br` (single Brotli stream). Also compress large `.js/.json/.html/.ucas/.pak` where the decoder/server supports it.
- **Check-in rule:** track `.wasm.br`, **not** the raw >100 MB `.wasm` (add raw `*.wasm` to `.gitignore`; keep raw locally). Raw small page files (`index.html`, `wasm-*.js`, `sw.js`, JSON, icons) stay raw for Pages — a `.js.br` alone cannot be loaded on Pages without an HTTP header or JS loader. Any file ≥100 MB must be compressed + client-decoded or trimmed.
- **Wire the decoder:** local `serve.py` already serves `<file>.br` with `Content-Encoding: br` to Brotli-capable browsers (and refuses raw `.br` URLs), so `Play_LifeDemandDeath.bat` works unchanged. GitHub Pages sends no custom headers → register `_m\Build_Overwrite\wasm-br-worker.js` in the page (it intercepts `.wasm`, fetches `.wasm.br`, decompresses via `DecompressionStream('br')`, returns `application/wasm`) or adapt `wasm-gzshim.js` to `.br`. `Build_Overwrite\index.html` is currently missing, so this registration is not wired yet.
- **Validate every `.br`:** decompress and compare size/hash with the raw file; `.wasm.br` must start with `\0asm` (WebAssembly magic). Fail if any file in `_m\Wasm` is ≥100 MB.
- Copy `index.html` + all `wasm-*.js` (`br` shim/worker registration before `wasm-loader.js`) + `sw.js` + manifest/icons. Print a size report (top 10 files).

## Step 4 — `release_check.py` (before every check-in)
Fails if:
- any file in `_m\Wasm` ≥ 100 MB (warn ≥ 50 MB), or raw `*.wasm` is tracked;
- `.wasm.br` missing, not valid Brotli, or does not decompress to the staged `.wasm` (magic `\0asm`, same size/hash);
- `.br` files are stale (older mtime than raw) or `*.symbols`, `*.psym`, `Wasm-Debug`, logs or `C:\` paths are present;
- required files/manifest entries are missing or sha1/size mismatch;
- `index.html` references missing files, the `.br` decoder/worker is not registered before the loader, or the build is not Shipping.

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
- `proto/index.html` — iframe prototype with iPhone/iPad/VR-set/Mac/PC buttons (Step 6).
- Direct payload/manifests: `…/LifeDemandDeath/Binaries/Wasm/LifeDemandDeath-Wasm-Shipping.wasm.br`, `wasm-manifest.json`, `wasm-cache.json`, `sw.js`; containers under `…/LifeDemandDeath/Content/Paks/` (Range test 206).
- Query switches come from the LddMin `wasm-*.js` template that must be brought over with `index.html`; if not copied they are ignored.

**Real devices:** iPhone iOS 26+ Safari (landscape, Shipping), iPad, Android Chrome 121+, Mac, Windows. Older iPhone shows the "needs iOS 26" message, not a black screen.
## Step 6 — iframe prototype
- Static `_m\proto\index.html` (+css/js) published at `.../proto/` with `proto/Wasm/`.
- Buttons: **iPhone** 852×393 / 393×852, **iPad** 1024×768, **VR-set** 1280×720 (sizing simulation only; no WebXR), **Mac** 1440×900, **PC** 1920×1080.
- Button sets iframe size, shows `W×H CSS px, DPR, aspect`; scale-to-fit via CSS `transform`, rotate, reload, background picker (solid/dark/checker/image/HTML behind).
- One live iframe at a time (load on click); pass `?tier=forward`, `?debug=1`, `?sw=0` through.
- Single-threaded = plain iframe. Test transparency over HTML; expect UE WebGPU canvas opaque → default rounded opaque frame over HTML and mark GO/NO-GO after testing.

## Next actions
1. **Step 0:** start UE + MCP, configure project via MCP, compile, run in UE.
2. Step 1 + Step 2: fix cmd lines, Clean → Build → inspect `_m\_archive\Wasm`.
3. Step 3 + Step 4: `publish_wasm.ps1` (+ `.br` q11) + `release_check.py` → `_m\Wasm` → run locally (Play bat).
4. Manual GitHub check-in (`.wasm.br` tracked) → GitHub Pages test list + iPhone test.
5. Step 6 prototype.

## Only decision needed now
- Forward-only cook (smaller, phone-first) or both forward+deferred tiers? Default: both until size/perf shows otherwise.