#!/usr/bin/env python3
"""Detect and (optionally) run the Lean toolchain for the GRH book.

    python verify_lean.py --detect        # fast: probe toolchain + sources
    python verify_lean.py --run           # slow: lake build + audits
    python verify_lean.py --run --i-know-it-is-slow

--detect writes _adm/verified/meta.json (success stays null).

--run is what actually invokes Lean, and it is meant for CI (GitHub Actions),
where the multi-hour build budget lives; a local developer run must opt in
with --i-know-it-is-slow. See FIXPLAN P0-6a / P0-6b.
"""
import json
import os
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
VERIFIED = os.path.join(HERE, "verified")
META = os.path.join(VERIFIED, "meta.json")
BUILD_TXT = os.path.join(VERIFIED, "build.txt")
AXIOMS_TXT = os.path.join(VERIFIED, "axioms.txt")
COMPARATOR_TXT = os.path.join(VERIFIED, "comparator.txt")

BUILD_TAIL = 500      # lines of `lake build` output kept
SLOW_FLAG = "--i-know-it-is-slow"


def _src():
    """Resolve the Lean source tree.

    $GRH_SRC is authoritative — on CI the workflow sets it to the freshly
    cloned grh-compact. The D:\\ developer clone is a Windows-only
    convenience fallback, so a Linux runner never resolves to a Windows
    path. Last resort: the vendored _adm/upstream.
    """
    env = os.environ.get("GRH_SRC")
    if env and os.path.isdir(env):
        return env
    if os.name == "nt":
        win = r"D:\doc\grh-lean\grh-compact"
        if os.path.isdir(os.path.join(win, "src")):
            return win
    upstream = os.path.join(HERE, "upstream")
    if os.path.isdir(upstream):
        return upstream
    return None


def _comparator_exe(src):
    """True when the project's lakefile declares a `comparator` exe target."""
    if not src:
        return False
    lf = os.path.join(src, "lakefile.toml")
    if os.path.isfile(lf):
        try:
            with open(lf, encoding="utf-8") as f:
                return 'name = "comparator"' in f.read()
        except OSError:
            return False
    return False


def _comparator_available(src):
    """A `comparator` binary on PATH, or the project's own comparator exe."""
    return bool(_tool("comparator")) or _comparator_exe(src)


def _elan_dir():
    return os.path.join(os.path.expanduser("~"), ".elan", "bin")


def _tool(name):
    """Absolute path to `name`, searching PATH then elan's bin dir."""
    p = shutil.which(name)
    if p:
        return p
    for ext in (".exe", "", ".bat", ".cmd"):
        cand = os.path.join(_elan_dir(), name + ext)
        if os.path.isfile(cand):
            return cand
    return None


def _env():
    """PATH with elan's bin dir first, so lake can find lean/leanc."""
    env = dict(os.environ)
    elan = _elan_dir()
    if os.path.isdir(elan):
        env["PATH"] = elan + os.pathsep + env.get("PATH", "")
    return env


def _run(cmd, cwd=None, timeout=None):
    try:
        r = subprocess.run(cmd, cwd=cwd, env=_env(), capture_output=True,
                           text=True, timeout=timeout)
        return r.returncode, (r.stdout or "") + (r.stderr or "")
    except FileNotFoundError:
        return 127, f"not found: {cmd[0]}"
    except subprocess.TimeoutExpired:
        return 124, f"timed out: {' '.join(cmd)}"


def _load_meta():
    if os.path.isfile(META):
        try:
            with open(META, encoding="utf-8") as f:
                return json.load(f)
        except (OSError, ValueError):
            pass
    return {}


def _write_meta(d):
    os.makedirs(VERIFIED, exist_ok=True)
    with open(META, "w", encoding="utf-8") as f:
        json.dump(d, f, indent=2, ensure_ascii=False)
        f.write("\n")


def _lean_files(src):
    """(count, total_lines) for .lean files under SRC, skipping .lake/.git."""
    n = lines = 0
    for root, dirs, files in os.walk(src):
        dirs[:] = [d for d in dirs if d not in (".lake", ".git", "build")]
        for fn in files:
            if fn.endswith(".lean"):
                n += 1
                try:
                    with open(os.path.join(root, fn), encoding="utf-8",
                              errors="replace") as f:
                        lines += sum(1 for _ in f)
                except OSError:
                    pass
    return n, lines


def _cache_oleans(src):
    lib = os.path.join(src, ".lake", "build", "lib", "lean")
    found = []
    for root, _dirs, files in os.walk(lib):
        found.extend(f for f in files if f.endswith(".olean"))
    return found


def detect():
    src = _src()
    meta = _load_meta()
    ok = True
    print(f"verify_lean --detect · SRC = {src or '(none found)'}")

    # 1. Lean toolchain
    lake = _tool("lake")
    lean = _tool("lean")
    code, out = (127, "lake not found")
    ver_used = None
    if lake:
        code, out = _run([lake, "--version"], timeout=120)
        ver_used = "lake --version"
    if code != 0 and lean:
        code, out = _run([lean, "--version"], timeout=120)
        ver_used = "elan run lean --version"
    lean_version = out.strip().splitlines()[0] if out.strip() else None
    if code == 0:
        print(f"1. toolchain      : OK   ({ver_used}) {lean_version}")
    else:
        ok = False
        print(f"1. toolchain      : FAIL ({ver_used or 'lake/lean'}) {out.strip()[:200]}")
    meta["lean_version"] = lean_version

    # 2. lakefile presence
    lakefile = None
    if src:
        for name in ("lakefile.lean", "lakefile.toml"):
            if os.path.isfile(os.path.join(src, name)):
                lakefile = name
                break
    if lakefile:
        print(f"2. lakefile       : OK   ({lakefile})")
    else:
        ok = False
        print("2. lakefile       : FAIL (no lakefile.lean or lakefile.toml)")

    # 3. pre-built cache
    oleans = _cache_oleans(src) if src else []
    cache_prebuilt = bool(oleans)
    print(f"3. prebuilt cache : {'OK  ' if cache_prebuilt else 'MISS'} "
          f"({len(oleans)} .olean under .lake/build/lib/lean/)")
    meta["cache_prebuilt"] = cache_prebuilt

    # 4. comparator
    comp = _tool("comparator")
    exe_in_lakefile = _comparator_exe(src)
    comparator_available = bool(comp) or exe_in_lakefile
    via = "binary" if comp else ("lake exe comparator" if exe_in_lakefile else "-")
    print(f"4. comparator     : {'OK  ' if comparator_available else 'MISS'} "
          f"({via})")
    meta["comparator_available"] = comparator_available

    # 5. estimate
    n, lines = _lean_files(src) if src else (0, 0)
    print(f"5. estimate       : {n} .lean files, {lines} lines")
    meta["estimated_lines"] = lines
    meta["estimated_files"] = n
    meta["src"] = src
    meta["detected_at"] = time.strftime("%Y-%m-%dT%H:%M:%S")
    if meta.get("success") is None and not meta.get("reason"):
        meta["reason"] = "P0-6b not yet run"
    _write_meta(meta)
    print(f"wrote {META}")
    return 0 if ok else 1


def run(assume_slow_ok=False):
    src = _src()
    if not src:
        sys.exit("verify_lean --run: no Lean source tree found (set GRH_SRC)")
    meta = _load_meta()

    # On CI (ubuntu-latest) the multi-hour budget is the point, so the cold-cache
    # gate is a local-developer guard only.
    on_ci = os.environ.get("GITHUB_ACTIONS") == "true"
    if meta.get("cache_prebuilt") is False and not assume_slow_ok and not on_ci:
        print("verify_lean --run: no pre-built cache (.lake/build/lib/lean/*.olean).")
        print("A cold `lake build` can take tens of minutes (or hours) because it")
        print("must elaborate every dependency from source. Re-run with")
        print("--i-know-it-is-slow to proceed anyway (CI runs it unconditionally).")
        sys.exit(2)

    lake = _tool("lake")
    if not lake:
        sys.exit("verify_lean --run: lake not found (install elan, or add "
                 f"{_elan_dir()} to PATH)")

    os.makedirs(VERIFIED, exist_ok=True)
    run_at = time.strftime("%Y-%m-%dT%H:%M:%S")

    # Fresh probe so meta never carries a stale verdict from --detect.
    _, ver = _run([lake, "--version"], cwd=src, timeout=120)
    lean_version = ver.strip().splitlines()[0] if ver.strip() else None
    comparator_available = _comparator_available(src)
    cache_prebuilt = bool(_cache_oleans(src))
    print(f"verify_lean --run · SRC = {src}")
    print(f"  lean      : {lean_version}")
    print(f"  cache     : {'prebuilt' if cache_prebuilt else 'cold'}")
    print(f"  comparator: {'available' if comparator_available else 'unavailable'}")

    # (0) Mathlib cache — the documented fast path. Best-effort: a project
    # without a Mathlib cache dependency may legitimately fail here.
    code, out = _run([lake, "exe", "cache", "get"], cwd=src, timeout=3600)
    print(f"  lake exe cache get exit={code} "
          f"({out.strip().splitlines()[-1] if out.strip() else ''})")

    # (a) the build
    t0 = time.time()
    print(f"  lake build (this is the slow step) …")
    code, out = _run([lake, "build"], cwd=src)
    tail = "\n".join(out.splitlines()[-BUILD_TAIL:])
    with open(BUILD_TXT, "w", encoding="utf-8") as f:
        f.write(tail + ("\n" if tail and not tail.endswith("\n") else ""))
    duration = round(time.time() - t0, 1)
    print(f"  lake build exit={code}, {duration}s, log -> {BUILD_TXT}")

    meta.update({"run_at": run_at, "duration_s": duration,
                 "lean_version": lean_version,
                 "cache_prebuilt": bool(_cache_oleans(src)),
                 "comparator_available": comparator_available,
                 "src": src})

    # (b) a failed build is the one hard failure — build.txt is the evidence.
    if code != 0:
        meta.update({"success": False, "reason": "lake build failed"})
        _write_meta(meta)
        sys.exit(1)

    # (c) axiom audit — recorded, but a failure here is evidence, not a gate.
    axioms_rel = os.path.join("scripts", "PrintAxioms.lean")
    if os.path.isfile(os.path.join(src, axioms_rel)):
        acode, aout = _run([lake, "env", "lean", axioms_rel], cwd=src)
        with open(AXIOMS_TXT, "w", encoding="utf-8") as f:
            f.write(aout)
        print(f"  axiom audit exit={acode} -> {AXIOMS_TXT}")
    else:
        with open(AXIOMS_TXT, "w", encoding="utf-8") as f:
            f.write(f"missing: {axioms_rel}\n")
        print(f"  axiom audit skipped ({axioms_rel} not found)")

    # (d) comparator
    comp = _tool("comparator")
    if comp:
        ccode, cout = _run([comp], cwd=src)
    elif comparator_available:
        ccode, cout = _run([lake, "exe", "comparator"], cwd=src)
    else:
        ccode, cout = None, "comparator not available in this environment\n"
    with open(COMPARATOR_TXT, "w", encoding="utf-8") as f:
        f.write(cout)
    print(f"  comparator exit={ccode} -> {COMPARATOR_TXT}")

    meta.update({"success": True, "reason": "ok"})
    _write_meta(meta)
    print(f"verify_lean --run: success=True in {duration}s")
    return 0


def main(argv):
    if "--detect" in argv:
        return detect()
    if "--run" in argv:
        return run(assume_slow_ok=SLOW_FLAG in argv)
    print(__doc__.strip())
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
