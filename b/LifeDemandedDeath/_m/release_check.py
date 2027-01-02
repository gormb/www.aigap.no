#!/usr/bin/env python3
r"""Release check for the LifeDemandDeath GitHub Pages Wasm folder.

Usage: python release_check.py [site_dir]
Defaults to ..\Wasm beside this script (b\LifeDemandedDeath\Wasm).
Exits non-zero when a blocking problem is found.
"""
from __future__ import annotations

import gzip
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

MAX_BYTES = 100_000_000
WARN_BYTES = 50_000_000
REQUIRED = [
    "index.html", "wasm-loader.js", "wasm-compat.js", "wasm-play.js", "wasm-gzshim.js",
    "sw.js", "wasm-cache.json", "wasm-manifest.json", "wasm-tiers.json", "wasm-texture-sets.json",
]
FORBIDDEN_EXT = {".symbols", ".psym", ".lock", ".tmp"}
FORBIDDEN_DIRS = {"Wasm-Debug", "Wasm_ASTC-Debug"}


def sha1_file(path: Path) -> str:
    h = hashlib.sha1()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def brotli_info(paths: list[Path]) -> dict:
    node = shutil.which("node")
    if not node or not paths:
        return {}
    js = r"""
const fs = require('fs'), zlib = require('zlib'), crypto = require('crypto');
const out = {};
for (const file of process.argv.slice(1)) {
  try {
    const bytes = zlib.brotliDecompressSync(fs.readFileSync(file));
    out[file] = {
      ok: true,
      size: bytes.length,
      sha1: crypto.createHash('sha1').update(bytes).digest('hex'),
      magic: bytes.subarray(0, 4).toString('hex')
    };
  } catch (e) {
    out[file] = { ok: false, error: String(e) };
  }
}
process.stdout.write(JSON.stringify(out));
"""
    proc = subprocess.run([node, "-e", js, *[str(p) for p in paths]], capture_output=True, text=True)
    if proc.returncode != 0:
        return {}
    try:
        return json.loads(proc.stdout)
    except Exception:
        return {}


def main() -> int:
    site = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else (Path(__file__).resolve().parent.parent / "Wasm").resolve()
    print(f"release_check: site = {site}")
    if not site.is_dir():
        print(f"FAIL: site folder not found: {site}")
        return 1

    fails: list[str] = []
    warns: list[str] = []
    files = [p for p in site.rglob("*") if p.is_file()]
    rels = {p.relative_to(site).as_posix(): p for p in files}

    # 1. File size limit (GitHub rejects files >= 100 MB; stay under 100,000,000 bytes here).
    for p in files:
        n = p.stat().st_size
        rel = p.relative_to(site).as_posix()
        if n >= MAX_BYTES:
            fails.append(f"file >= 100 MB: {rel} ({n:,} bytes)")
        elif n >= WARN_BYTES:
            warns.append(f"file >= 50 MB: {rel} ({n / 1_048_576:.1f} MiB)")

    # 2. Forbidden files / raw modules in the publish folder.
    for rel, p in rels.items():
        if p.suffix.lower() in FORBIDDEN_EXT:
            fails.append(f"forbidden file present: {rel}")
        if p.suffix.lower() == ".wasm":
            fails.append(f"raw .wasm must not be published (use .wasm.gz): {rel}")
        if any(part in FORBIDDEN_DIRS for part in Path(rel).parts):
            fails.append(f"debug folder present: {rel}")
    if any(rel.endswith("UECommandLine.txt") for rel in rels):
        warns.append("UECommandLine.txt is public; review its contents")

    # 3. Required page files and module.
    for name in REQUIRED:
        if name not in rels:
            fails.append(f"required file missing: {name}")
    wasm_gz = next((p for p in files if p.name.lower().endswith(".wasm.gz") and "Binaries/Wasm" in p.relative_to(site).as_posix()), None)
    if not wasm_gz:
        fails.append("Binaries/Wasm/*.wasm.gz missing")

    # 4. The gzip shim must load before wasm-loader.js in index.html.
    idx = rels.get("index.html")
    if idx:
        page = idx.read_text(encoding="utf-8", errors="replace")
        shim_tag = '<script src="wasm-gzshim.js"></script>'
        loader_tag = '<script src="wasm-loader.js"></script>'
        a = page.find(shim_tag)
        b = page.find(loader_tag)
        if a < 0:
            fails.append("index.html does not load wasm-gzshim.js")
        elif b >= 0 and a > b:
            fails.append("wasm-gzshim.js must load before wasm-loader.js")
    else:
        fails.append("index.html missing")

    # 4b. The service worker must translate its own .wasm fetches to the .wasm.gz sibling as well.
    sw = rels.get("sw.js")
    if sw:
        if "UE_SW_GZ_SHIM" not in sw.read_text(encoding="utf-8", errors="replace"):
            fails.append("sw.js lacks the .wasm.gz fetch shim (run finalize_wasm.ps1)")
    else:
        fails.append("sw.js missing")

    # 5. Validate every .br sibling decompresses; the wasm must be a valid module and match the manifest.
    br_paths = [p for p in files if p.suffix.lower() == ".br"]
    if not br_paths:
        fails.append("no .br files found")
    else:
        info = brotli_info(br_paths)
        if not info:
            warns.append("node/Brotli check unavailable; .br decompression not verified")
        else:
            for p in br_paths:
                rec = info.get(str(p), {})
                if not rec.get("ok"):
                    fails.append(f"invalid Brotli: {p.relative_to(site).as_posix()}: {rec.get('error', 'unknown')}")
    try:
        manifest = json.loads(rels["wasm-manifest.json"].read_text(encoding="utf-8"))
    except Exception as e:
        manifest = []
        fails.append(f"wasm-manifest.json unreadable: {e}")

    manifest_by_url = {x.get("url", "").replace("\\", "/").lstrip("/"): x for x in manifest if isinstance(x, dict)}
    for url, rec in manifest_by_url.items():
        p = rels.get(url)
        if p is not None:
            if p.stat().st_size != rec.get("size"):
                fails.append(f"manifest size mismatch: {url} ({p.stat().st_size} != {rec.get('size')})")
            if "sha1" in rec and sha1_file(p) != rec["sha1"]:
                fails.append(f"manifest sha1 mismatch: {url}")
            continue
        gz = rels.get(url + ".gz")
        if gz is not None:
            try:
                data = gzip.decompress(gz.read_bytes())
                if rec.get("size") is not None and len(data) != rec["size"]:
                    fails.append(f"manifest size mismatch after gzip: {url} ({len(data)} != {rec.get('size')})")
                if rec.get("sha1") and hashlib.sha1(data).hexdigest() != rec["sha1"]:
                    fails.append(f"manifest sha1 mismatch after gzip: {url}")
                if url.lower().endswith(".wasm") and data[:4] != b"\x00asm":
                    fails.append(f"{gz.name} does not decompress to a WebAssembly module")
            except Exception as e:
                fails.append(f"invalid gzip: {gz.relative_to(site).as_posix()}: {e}")
            continue
        fails.append(f"manifest file missing from site: {url}")

    if wasm_gz:
        try:
            data = gzip.decompress(wasm_gz.read_bytes())
            if data[:4] != b"\x00asm":
                fails.append(f"{wasm_gz.name} does not decompress to a WebAssembly module")
        except Exception as e:
            fails.append(f"{wasm_gz.name} is not valid gzip: {e}")

    # 5b. Dual texture-set stage: BC for desktop, ASTC for phones/Apple GPUs.
    try:
        ts = json.loads(rels["wasm-texture-sets.json"].read_text(encoding="utf-8"))
        sets = {s.get("name"): s for s in ts.get("sets", []) if isinstance(s, dict)}
        if "bc" not in sets or "astc" not in sets:
            fails.append(f"dual texture sets incomplete: found {sorted(sets)} (need bc and astc)")
        else:
            if "texture-compression-bc" not in sets["bc"].get("features", []):
                fails.append("bc texture set missing texture-compression-bc feature")
            if "texture-compression-astc" not in sets["astc"].get("features", []):
                fails.append("astc texture set missing texture-compression-astc feature")
            for name, s in sets.items():
                for rel in s.get("only", []) + s.get("files", []):
                    if rel not in rels:
                        fails.append(f"texture set {name} file missing from site: {rel}")
        if idx:
            page = idx.read_text(encoding="utf-8", errors="replace")
            if 'name="ue-texture-sets"' not in page or "texture-compression-astc" not in page:
                fails.append("index.html lacks the dual ue-texture-sets meta (bc + astc)")
    except Exception as e:
        fails.append(f"wasm-texture-sets.json unreadable: {e}")

    # 6. Report.
    top = sorted(files, key=lambda p: p.stat().st_size, reverse=True)[:8]
    print(f"files: {len(files)}, total: {sum(p.stat().st_size for p in files) / 1_048_576:.1f} MiB")
    print("largest:")
    for p in top:
        print(f"  {p.stat().st_size / 1_048_576:8.2f} MiB  {p.relative_to(site).as_posix()}")
    for w in warns:
        print("WARN: " + w)
    for f in fails:
        print("FAIL: " + f)
    if fails:
        print(f"RESULT: FAIL ({len(fails)} blocking issue(s))")
        return 1
    print("RESULT: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
