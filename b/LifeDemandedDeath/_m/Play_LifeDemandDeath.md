# Play_LifeDemandDeath — WASM on GitHub Pages

Short action plan for **UE 5.9 release** (installed at `C:\UE_5.9`, project `C:\doc\LifeDemandDeath\LifeDemandDeath.uproject`).

Two build files (keep it that way):
- **Build:** `Build_LifeDemandDeath.cmd` (currently `-skipbuild -installed`, archives `Wasm_ASTC` to `_m`, copies `Build_Overwrite\*.js|html`).
- **Clean:** `Build_LifeDemandDeath_Clean.cmd` (`rd /s /q Wasm_ASTC` + `Wasm_ASTC-Debug`; add `rd /s /q Wasm` when the publish folder exists).
- **Play:** `Play_LifeDemandDeath.bat` serves `_m\Wasm\` and opens `index.html?ue-session=1`.
- **Reference:** `b\Ue\` (LddMin) — `LddMin.cmd`, `publish_wasm.ps1`, `LddMin_Pack\Wasm2\index.html`, `wasm-*.js`, `wasm-gzshim.js`.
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
   - Clear `RequiredTextureFeatures`, sensible `MinLogicalCpus`/`MinDeviceMemoryGB` (0 = don't block devices), `BrotliQualityRelease=0/5` as desired.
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

## Step 3 — `publish_wasm.ps1` (compress + stage `_m\Wasm`)
- Mirror `_m\_archive\Wasm` → `_m\Wasm` (`robocopy /MIR`); delete `Wasm-Debug`, `*.symbols`, `*.psym`, `*.lock`, `*.tmp`, `*.br`.
- Gzip the `.wasm` to single-member `.wasm.gz`, then **delete the raw `.wasm`** (GitHub limit 100 MB/file; LddMin gz ≈ 26 MB vs 140 MB raw).
- Copy `index.html` + all `wasm-*.js` (with `wasm-gzshim.js` **before** `wasm-loader.js`) + `sw.js` + manifest/icons.
- Print size report; fail if any file ≥ 100 MB.

## Step 4 — `release_check.py` (before every check-in)
Fails if:
- any file in `_m\Wasm` ≥ 100 MB (warn ≥ 50 MB);
- raw `*.wasm`, `*.br`, `*.symbols`, `*.psym`, `Wasm-Debug`, logs or `C:\` paths present;
- required files/manifest entries missing or sha1/size mismatch;
- `.gz` not a single valid gzip member, or `.wasm.gz` not starting with `\0asm`;
- `index.html` references missing files, gzshim after loader, or not Shipping.

## Step 5 — Test locally, then check in to GitHub Pages manually
- Local: `Play_LifeDemandDeath.bat`; Chrome `?sw=0` and normal; no console errors; reaches ready state; canvas not black; phone sizes 852×393, 393×852, iPad 1024×768.
- Copy `_m\Wasm` into the repo; verify no file > 100 MB; commit/push via GitHub Desktop/web.
- Live `https://aigap.no/b/LifeDemandedDeath/Wasm/`: 200 for every file, correct MIME, `.nojekyll` works, range on containers 206, boots in Chrome.
- Real devices: iPhone iOS 26+ Safari (landscape, Shipping), iPad, Android Chrome 121+, Mac, Windows. Older iPhone shows the "needs iOS 26" message.

## Step 6 — iframe prototype
- Static `_m\proto\index.html` (+css/js) published at `.../proto/` with `proto/Wasm/`.
- Buttons: **iPhone** 852×393 / 393×852, **iPad** 1024×768, **VR-set** 1280×720 (sizing simulation only; no WebXR), **Mac** 1440×900, **PC** 1920×1080.
- Button sets iframe size, shows `W×H CSS px, DPR, aspect`; scale-to-fit via CSS `transform`, rotate, reload, background picker (solid/dark/checker/image/HTML behind).
- One live iframe at a time (load on click); pass `?tier=forward`, `?debug=1`, `?sw=0` through.
- Single-threaded = plain iframe. Test transparency over HTML; expect UE WebGPU canvas opaque → default rounded opaque frame over HTML and mark GO/NO-GO after testing.

## Next actions
1. **Step 0:** start UE + MCP, configure project via MCP, compile, run in UE.
2. Step 1 + Step 2: fix cmd lines, Clean → Build → inspect `_m\_archive\Wasm`.
3. Step 3 + Step 4: `publish_wasm.ps1` + `release_check.py` → `_m\Wasm` → run locally.
4. Manual GitHub check-in → live URL + iPhone test.
5. Step 6 prototype.

## Only decision needed now
- Forward-only cook (smaller, phone-first) or both forward+deferred tiers? Default: both until size/perf shows otherwise.