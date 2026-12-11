# -*- coding: utf-8 -*-
"""Build the Lean tree in this book one module at a time (dependency chains).

    python build_serial.py --plan              # show the chains and the estimate
    python build_serial.py --run               # build them (hours)
    python build_serial.py --run --limit-modules 3

Why: this machine cannot hold Lake's own build wave. `lake build` starts every
target that is currently ready, which is 8-12 Lean processes; each one needs
several GB of commit, and when commit runs out a process dies with
"failed to read file <...>.olean.private". Lake has no job-count option
(`lake -j 2` is rejected, and no LAKE_*/LEAN_* variable controls it).

So we hand Lake a dependency chain per invocation: `lake build A B C ...` where
each element imports only the one before it. Only one target is ever ready, so
only one Lean process runs, and the per-invocation startup cost (~100 s) is
amortised over the whole chain. Afterwards a plain `lake build` finds everything
up to date and exits 0 - which is what verify_lean.py --run requires.
"""
import os
import re
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
BOOK = os.path.dirname(HERE)
OVERHEAD = 100.0      # seconds of `lake` startup/config cost per invocation
PER_MODULE = 50.0     # measured seconds per module (single process, warm cache)


def _src():
    """Same resolution as ingest.py: the tree is in this book, no stub fallback."""
    for p in (os.environ.get("GRH_SRC"), os.path.join(BOOK, "proof")):
        if p and os.path.isdir(os.path.join(p, "src")):
            return p
    sys.exit("build_serial: fant ingen Lean-kilde. Forventet proof/src i boka "
             "(eller sett GRH_SRC til en tretopp med src/).")


def _env():
    """elan's bin dir first, so `lake` finds lean/leanc."""
    elan = os.path.join(os.path.expanduser("~"), ".elan", "bin")
    env = dict(os.environ)
    env["PATH"] = elan + os.pathsep + env.get("PATH", "")
    env["PYTHONIOENCODING"] = "utf-8"
    return env


def _read_tree(src):
    """{module: [imported modules]} for every .lean file under <src>/src."""
    root = os.path.join(src, "src")
    out = {}
    for dirpath, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in (".lake", ".git", "build")]
        for f in files:
            if not f.endswith(".lean"):
                continue
            rel = os.path.relpath(os.path.join(dirpath, f), root)
            name = rel.replace("\\", "/")[:-5].replace("/", ".")
            imports = []
            with open(os.path.join(dirpath, f), encoding="utf-8", errors="replace") as fh:
                for line in fh:
                    m = re.match(r"\s*import\s+([\w.]+)", line)
                    if m:
                        imports.append(m.group(1))
            out[name] = imports
    return out


def _olean(src, mod):
    return os.path.join(src, ".lake", "build", "lib", "lean",
                        *mod.split(".")) + ".olean"


def _plan(mods, src):
    """Split the unbuilt GRH modules into dependency chains.

    A chain is a path: element k+1 imports element k and has no other unbuilt
    import, so exactly one target is ready inside the invocation.
    """
    graph = {m: [d for d in deps if d in mods] for m, deps in mods.items()}
    built = {m for m in graph if os.path.isfile(_olean(src, m))}
    todo = {m: graph[m] for m in graph if m not in built}
    chains = []
    while todo:
        ready = [m for m in todo
                 if all(d in built or d not in graph for d in todo[m])]
        if not ready:
            sys.exit("build_serial: syklus eller manglende modul blant "
                     + ", ".join(sorted(todo)))
        # grow the chain from the element with the longest run of dependents
        kids = {}
        for m, ds in todo.items():
            for d in ds:
                kids.setdefault(d, []).append(m)
        memo = {}

        def height(m, seen=frozenset()):
            if m in memo:
                return memo[m]
            if m in seen:
                return 0
            seen = seen | {m}
            h = max([height(k, seen) for k in kids.get(m, []) if k in todo] or [0])
            memo[m] = 1 + h
            return memo[m]

        head = max(ready, key=height)
        chain = [head]
        while True:
            tail = chain[-1]
            nxt = [m for m in todo if m not in chain and tail in todo[m]
                   and all(d in built or d == tail for d in todo[m])]
            if not nxt:
                break
            chain.append(max(nxt, key=height))
        for m in chain:
            built.add(m)
            todo.pop(m, None)
        chains.append(chain)
    return chains


def main(argv):
    src = _src()
    mods = _read_tree(src)
    default = {m for m in mods
               if m.startswith(("Lib.", "New.")) or m in ("Statements", "Main")}
    extra = sorted(set(mods) - default)
    chains = _plan({m: mods[m] for m in default}, src)
    total = sum(len(c) for c in chains)
    todo_mods = [m for c in chains for m in c]
    est = len(chains) * OVERHEAD + total * PER_MODULE
    print(f"build_serial: {len(mods)} modules, {len(default)} in default targets")
    if extra:
        print(f"  not in lakefile default targets (left to `lake build`): {extra}")
    print(f"  already built: {len(default) - total}, to build: {total}")
    print(f"  chains: {len(chains)} (lengths "
          f"min={min((len(c) for c in chains), default=0)}, "
          f"max={max((len(c) for c in chains), default=0)})")
    print(f"  estimate: {est/3600:.1f} h "
          f"({len(chains)} x {OVERHEAD:.0f}s startup + {total} x {PER_MODULE:.0f}s)")
    if "--plan" in argv:
        for i, c in enumerate(chains[:5], 1):
            print(f"  chain {i} ({len(c)}): {c[0]} ... {c[-1]}")
        return 0
    if "--run" not in argv:
        print("  (nothing done; pass --run)")
        return 0

    limit = None
    if "--limit-modules" in argv:
        limit = int(argv[argv.index("--limit-modules") + 1])
    log = os.path.join(os.environ.get("TEMP", "."), "build_serial.log")
    t0 = time.time()
    done = 0
    with open(log, "w", encoding="utf-8") as lf:
        for i, chain in enumerate(chains, 1):
            if limit is not None and done >= limit:
                print("  limit reached, stopping")
                break
            if limit is not None and done + len(chain) > limit:
                chain = chain[:limit - done]
            lf.write(f"=== chain {i}/{len(chains)}: {len(chain)} modules\n")
            lf.flush()
            cmd = ["lake", "build"] + list(chain)
            sw = time.time()
            r = subprocess.run(cmd, cwd=src, env=_env(), capture_output=True,
                               text=True, encoding="utf-8", errors="replace")
            took = time.time() - sw
            lf.write(r.stdout or "")
            lf.write(r.stderr or "")
            lf.flush()
            done += len(chain)
            built_now = sum(1 for m in chain if os.path.isfile(_olean(src, m)))
            rest = len(chains) - i
            print(f"  chain {i}/{len(chains)}: {len(chain)} modules, "
                  f"exit={r.returncode}, {took:.0f}s, oleans={built_now}/{len(chain)}, "
                  f"elapsed={(time.time()-t0)/3600:.2f}h, "
                  f"eta={(rest*OVERHEAD + (total-done)*PER_MODULE)/3600:.2f}h left",
                  flush=True)
            if r.returncode != 0:
                for line in (r.stdout or "").splitlines()[-25:]:
                    print("    " + line)
                sys.exit(f"build_serial: chain {i} failed (exit {r.returncode}), "
                         f"full log {log}")
    print(f"build_serial: done, {done} modules, {(time.time()-t0)/3600:.2f} h, log {log}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
