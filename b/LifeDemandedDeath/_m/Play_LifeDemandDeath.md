# Play_LifeDemandDeath — WASM on GitHub Pages

KISS plan. Work is done in small steps; each step ends with something that runs.

**Facts on disk:**
- Game project: `C:\doc\LifeDemandDeath\LifeDemandDeath.uproject` (module `LifeDemandDeath`; UE 5.9 at `C:\UE_5.9`; emsdk at `C:\emsdk`).
- `Config\Wasm\WasmEngine.ini` starts with a stray `qwe` before `[/Script/Engine.RendererSettings]` — delete it.
- `Play_LifeDemandDeath.bat` serves `_m\Wasm\` with `serve.py` and opens `index.html?ue-session=1`. `_m\Wasm\` does not exist yet.
- `Build_LifeDemandDeath.cmd` uses `-skipbuild -installed`, archives to `Wasm_ASTC` (not `Wasm`), has no `-iostore`, and copies `Build_Overwrite\index.html` which is missing from `_m\Build_Overwrite` (only `wasm-br-worker.js` and `coi-serviceworker.js` are there).
- **Manual handling (owner's):** `Build_LifeDemandDeath_Clean.cmd` deletes `Wasm_ASTC` + `Wasm_ASTC-Debug` before a clean build. Keep it in sync when output folder names change. Never remove or rewrite `REM`/`@REM` lines in the build `.cmd` files — they are the owner's manual switches. Any automated clean must go through a separate script, not by editing them out.
- Working reference: `b\Ue\` (LddMin): `LddMin.cmd`, `publish_wasm.ps1`, `Build\Wasm\Template\wasm-*.js`, `LddMin_Pack\Wasm2\index.html`. Published `.wasm.gz` ≈ 26 MB (raw `.wasm` 140 MB > GitHub's 100 MB limit).
- GitHub Pages: repo `gormb/www.aigap.no`, domain `aigap.no`, `.nojekyll` present, no custom headers, 100 MB per-file hard limit, no Git LFS.

**Reality check (older iPhones):** UE 5.9 Wasm uses WebGPU. Apple only has WebGPU from iOS 26 / Safari 26, and every iOS browser is WebKit. So iOS ≤ 18 cannot run a stock UE 5.9 build. Ship iOS 26+ (Shipping build, Memory64 lowered) with a clear "needs iOS 26" message for older phones, and decide separately whether to add a non-UE fallback for older iPhones.

---

## Step 1 — Make UE build, bake and package

1. Fix `Config\Wasm\WasmEngine.ini`: remove `qwe`; keep `MobileDevices=Allow`, `RequiredTextureFeatures=`; start single-threaded (`DesktopThreadingMode=SingleThreaded`, `AndroidThreadingMode=SingleThreaded`, `IOSThreadingMode=SingleThreaded`) so GitHub Pages needs no COOP/COEP; set `bInjectIsolationHeaders=True` anyway as a safety net.
2. Check prerequisites: `C:\emsdk\upstream\emscripten\emscripten-version.txt` must read `6.0.10`; `EMSDK` or `WASM_EMSDK_ROOT` must point at `C:\emsdk`. Restart the terminal after activating. MSVC + Python 3 needed.
3. Run the build (compile → cook/bake → stage → pak/iostore → package → archive):

```bat
"C:\UE_5.9\Engine\Build\BatchFiles\RunUAT.bat" BuildCookRun ^
 -project="C:\doc\LifeDemandDeath\LifeDemandDeath.uproject" -noP4 ^
 -platform=Wasm -clientconfig=Shipping -serverconfig=Shipping -cookflavor=ASTC ^
 -build -cook -allmaps -stage -pak -iostore -package -nodebuginfo ^
 -archive -archivedirectory="C:\doc\www.aigap.no\b\LifeDemandedDeath\_m\_archive" ^
 -unattended -utf8output
```

- `-cook` is the bake: cooks maps/assets, translates shaders to WGSL (`ShaderArchive-*WEBGPU*`), ASTC textures, IoStore containers.
- No `-skipbuild`, no `-installed` (project is built from source).
- Output: `_m\_archive\Wasm\` (index.html, wasm-*.js, sw.js, `LifeDemandDeath\Binaries\Wasm\*.js|.wasm`, `LifeDemandDeath\Content\Paks\*.ucas|.utoc|.pak`, manifests). Keep `_archive` and `Wasm-Debug` out of git.
- First build is slow (incremental afterwards). If emscripten/cook fails, fix that before step 2.

## Step 2 — Redeploy cmd (build + bake + compress + publish)

Create `Build_And_Publish.cmd` + adapted `publish_wasm.ps1`:

- Modes: `full` (default: UAT build/cook/package + publish), `publish` (skip UAT, republish existing stage), `recook` (add `-AdditionalCookerOptions=-forcerecook`), `local` (publish then run `Play_LifeDemandDeath.bat`), `--push` (git add/commit/push `_m\Wasm` after gate passes).
- Publish: robocopy `_archive\Wasm` → `_m\Wasm` /MIR; drop `Wasm-Debug`, `*.symbols`, `*.psym`, `*.lock`, `*.tmp`, `*.br`.
- Compress: gzip `.wasm` to a single-member `.wasm.gz` (and other big text files if lazy), then delete raw `.wasm`. Reuse `wasm-gzshim.js` (`b\Ue\LddMin_Pack\Wasm2\wasm-gzshim.js`) on the page so the browser decodes `.gz`; load it before the loader. No file in `_m\Wasm` over 100 MB.
- Page: reuse LddMin's proven `index.html` + `wasm-*.js` set, pointed at `LifeDemandDeath` (or copy the template into `Build\Wasm\Template\`). Fix `Build_Overwrite` (add `index.html` or drop the copy) and fail loudly if a copy source is missing.
- Extend `.gitignore` for `_archive`, logs, raw `*.wasm`, `*.br`, `Wasm-Debug`.
- End with a size report (top 10 files, compressed total).
- `--push`: `git pull --rebase` first (tree was 1 behind), commit, push `main`.

## Step 3 — Test (no >100 MB, no incompatible device)

`tools\release_check.py` runs in the cmd before any commit; fails the build on:
- Any file in `_m\Wasm` ≥ 100,000,000 bytes (or already tracked at ≥ 100 MB); warn ≥ 50 MB.
- Raw `*.wasm`, `*.br`, `*.symbols`, `*.psym`, `Wasm-Debug`, `*.lock`, logs, build-machine paths in public files.
- Missing required files (index.html, scripts, sw.js, binaries, Paks, wasm-manifest.json, wasm-cache.json); manifest sha1/size mismatch.
- `.gz` not a single valid gzip member, or not decompressing to `\0asm` / valid JS/JSON.
- `index.html` references missing files; `wasm-gzshim.js` not before loader; not Shipping; no absolute `C:\`/`file://` paths.

After push, check the live URL `https://aigap.no/b/LifeDemandedDeath/Wasm/`:
- Every file 200, correct MIME, none >100 MB, `.nojekyll` working (underscore dirs served), HTTPS ok.
- Byte range on a container returns `206` with `Content-Range` (if host returns 200 body, loader must handle it — verify).
- Real boot in Chrome (Playwright or engine's `webrun.py`, `?sw=0` and cached); no console errors, reaches ready state, canvas not black.
- Mobile emulation: iPhone landscape/portrait (393×852, 852×393), iPad (1024×768) — touch reaches canvas, correct aspect, no stretch.
- Real devices: iPhone on iOS 26+ Safari (Shipping; home-screen too), iPad, Android Chrome 121+, Mac Safari/Chrome, Windows Chrome/Edge. Older iPhone (iOS ≤ 18) must show the branded "needs iOS 26" message, not hang/black screen. Update compat minimums from results.

## Step 4 — Prototype iframe harness

Static page in `_m\proto\index.html` (+css/js), published at `https://aigap.no/b/LifeDemandedDeath/proto/` with the game under `proto/Wasm/` so one scope covers both.

- Buttons: **iPhone** (852×393 landscape, 393×852 portrait), **iPad** (1024×768), **VR-set** (1280×720 sizing sim only; UE Wasm has no WebXR), **Mac** (1440×900), **PC** (1920×1080). Each button sets iframe CSS width/height and shows `W×H CSS px, DPR, aspect`.
- Fit-to-window: CSS `transform: scale()` when the frame is bigger than the page; rotation toggle; reload; maximize; background picker (solid / dark / checker / image / HTML text page behind).
- One live iframe at a time — creating it only on button click/reload, so mobile memory and WebGPU contexts don't pile up.
- Pass-through query (`?tier=forward`, `?debug=1`, `?threads=0`) for diagnosis; status line from frame `postMessage`.
- Threading: single-threaded build runs in a plain iframe. If threaded is needed later, parent page must be cross-origin isolated too (service worker at `proto/` scope, `iframe allow="cross-origin-isolated"`), verified via `window.crossOriginIsolated` inside the frame.
- Transparency over HTML: try `background: transparent` on the iframe/canvas first; UE's WebGPU canvas is expected to be opaque, so default to an opaque rounded device frame over HTML content and mark true transparency GO/NO-GO after testing. Don't promise it.
- Done when every button shows the game at the right size/aspect, switching devices 5× leaks nothing, and it works from the GitHub Pages URL.

## Order

1. Fix ini + verify emsdk → Step 1 build.
2. `Build_And_Publish.cmd` + publish → run locally with `Play_LifeDemandDeath.bat`.
3. Release gate + Playwright smoke → push → check live URL.
4. Real-device check (iOS 26+ playable; older iPhone shows message) → tune compat settings.
5. Prototype iframe page with device buttons + transparency test.

## Decisions (only these block work)

1. Older iPhones: OK to support iOS 26+ only with a clear message on iOS ≤ 18, or want a non-UE fallback (video page / pixel streaming needs its own server)?
2. Forward-only cook (smaller, phone-first) vs both forward+deferred tiers?
3. Auto `--push` in the cmd, or build/publish locally and push manually?