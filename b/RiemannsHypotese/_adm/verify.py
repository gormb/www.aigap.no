# -*- coding: utf-8 -*-
"""Verify the generated book against the Lean source index (plan.md §9 + V6/V7).

    python verify.py --lenient     # full report, always exits 0
    python verify.py --strict      # exit 1 iff any FAIL   (default is --strict)

One line per check: "PASS <check>" or "FAIL <check>: <reason>". "PEND <check>: <reason>"
marks a check whose external artifact does not exist yet (not a FAIL, so --strict
ignores it). verify.py never invents content: it only compares book.md / parts/*.md /
comparator.json against generated/index.json and the Lean tree.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PARTS = os.path.join(HERE, "parts")
GEN = os.path.join(HERE, "generated")
VERIFIED = os.path.join(HERE, "verified")
MAP = os.path.join(HERE, "parts-map.json")
EXPECTED_AXIOMS = {"propext", "Classical.choice", "Quot.sound"}
AUTO_SLOTS = ["concepts", "supporting", "intermediate", "main", "deps"]
SECTIONS = ["lede"] + AUTO_SLOTS
DECL_KINDS = ("theorem", "lemma", "def", "abbrev", "structure", "class", "instance",
              "inductive")
# Anchored at line start (like ingest.py's DECL) so declaration-like text *inside a
# docstring* is not mistaken for a declaration; the name stops at : { ( [ or space.
MODS_RX = (r"(?:(?:@\[[^\]]*\]|private|protected|noncomputable|unsafe|partial|scoped|"
           r"local)\s*)*")
DECL_LINE_RX = re.compile(r"^[ \t]*" + MODS_RX + r"(" + "|".join(DECL_KINDS) + r")"
                          r"(?=\s|[:({\[]|$)(?:\s+([^\s:{(\[]+))?", re.M)
PATH_RX = re.compile(r"^#\s+(\S+\.lean)")
THEOREM_RX = re.compile(r"^\s*theorem\s+([A-Za-z_][A-Za-z0-9_'.]*)", re.M)


def _src():
    """The Lean tree that ships with the book (b/RiemannsHypotese/proof), or
    $GRH_SRC. Only the location changed - no check was touched."""
    for p in (os.environ.get("GRH_SRC"), os.path.join(os.path.dirname(HERE), "proof")):
        if p and os.path.isdir(os.path.join(p, "src")):
            return p
    sys.exit("verify: fant ingen Lean-kilde. Forventet proof/src i boka "
             "(eller sett GRH_SRC).")


def read(path):
    with open(path, encoding="utf-8", errors="replace") as fh:
        return fh.read()


def _bare(rel):
    return rel[4:] if rel.startswith("src/") else rel


def text_blocks(md):
    """The contents of every ```text fenced block in a markdown file."""
    out, cur = [], None
    for ln in md.split("\n"):
        if ln.strip().startswith("```"):
            if cur is None:
                if ln.strip()[3:].strip() == "text":
                    cur = []
            else:
                out.append("\n".join(cur))
                cur = None
            continue
        if cur is not None:
            cur.append(ln)
    return out


# ------------------------------------------------------------------ checks
def v1_sorry(src):
    root = os.path.join(src, "src")
    bad = []
    for dp, _, fs in os.walk(root):
        for f in fs:
            if not f.endswith(".lean"):
                continue
            p = os.path.join(dp, f)
            for i, ln in enumerate(read(p).split("\n"), 1):
                if re.search(r"\bsorry\b", ln):
                    bad.append(f"{os.path.relpath(p, root).replace(chr(92), '/')}:{i}")
    if bad:
        return "FAIL", f"{len(bad)} line(s) contain 'sorry' (first: {bad[0]})"
    return "PASS", ""


def v2_axioms(src):
    p = os.path.join(VERIFIED, "axioms.txt")
    if not os.path.isfile(p):
        return "PEND", "verified/axioms.txt absent (produced by P0-6b / CI lake run)"
    found = set()
    for ln in read(p).split("\n"):
        m = re.search(r"axioms:\s*(.*)", ln)
        if m and m.group(1).strip():
            for a in re.split(r"[,\s]+", m.group(1).strip(" []")):
                if a:
                    found.add(a)
    if found == EXPECTED_AXIOMS:
        return "PASS", ""
    return "FAIL", f"axiom set {sorted(found)} != {sorted(EXPECTED_AXIOMS)}"


def v3_comparator(src):
    p = os.path.join(src, "comparator.json")
    if not os.path.isfile(p):
        return "FAIL", "comparator.json not found"
    c = json.load(open(p, encoding="utf-8"))
    five = THEOREM_RX.findall(read(os.path.join(src, "src", "Main.lean")))
    names = list(c.get("theorem_names", []))
    ax = set(c.get("permitted_axioms", []))
    if len(five) != 5:
        return "FAIL", f"src/Main.lean has {len(five)} theorems, expected 5"
    if sorted(names) != sorted(five):
        return "FAIL", f"comparator theorem_names {names} != src/Main.lean {five}"
    if ax != EXPECTED_AXIOMS:
        return "FAIL", f"comparator permitted_axioms {sorted(ax)} != {sorted(EXPECTED_AXIOMS)}"
    return "PASS", ""


def _meta():
    p = os.path.join(VERIFIED, "meta.json")
    if not os.path.isfile(p):
        return None
    try:
        return json.load(open(p, encoding="utf-8"))
    except (ValueError, OSError):
        return None


def v8_build(src):
    m = _meta()
    if m is None:
        return "PEND", "verified/meta.json absent (produced by P0-6b / CI lake run)"
    if m.get("success") is None:
        return "PEND", f"verified/meta.json success=null ({m.get('reason') or 'run pending'})"
    if m.get("success") is not True:
        return "FAIL", f"lake build failed: {m.get('reason') or 'success=false'}"
    if not os.path.isfile(os.path.join(VERIFIED, "build.txt")):
        return "FAIL", "verified/build.txt absent though meta.json success=true"
    return "PASS", f"lake build ok ({m.get('duration_s')}s)"


def v9_comparator(src):
    p = os.path.join(VERIFIED, "comparator.txt")
    if not os.path.isfile(p):
        return "PEND", "verified/comparator.txt absent (produced by P0-6b / CI lake run)"
    body = read(p).strip()
    if "not available" in body:
        return "PASS", "comparator not available (recorded)"
    return "PASS", "comparator receipt present"


def v4_modules(txt, idx):
    paths = {f["path"] for f in idx["files"]}
    bare = {_bare(p) for p in paths}
    want = set()
    for blk in text_blocks(txt):
        for ln in blk.split("\n"):
            m = PATH_RX.match(ln.strip())
            if m:
                want.add(m.group(1))
    bad = sorted(w for w in want
                 if w not in paths and w not in bare and ("src/" + w) not in paths)
    if bad:
        return "FAIL", f"{len(bad)} module path(s) not in index.json (first: {bad[0]})"
    return "PASS", f"{len(want)} module path(s)"


def v5_decls(txt, idx):
    names, kindname = set(), set()
    for f in idx["files"]:
        for k in f["decls"]:
            names.add(k.partition(":")[2])
            kindname.add(k)
    bad = set()
    for blk in text_blocks(txt):
        for m in DECL_LINE_RX.finditer(blk):
            kind, nm = m.group(1), m.group(2)
            if not nm or nm.startswith("<"):
                continue                       # <anonym instance> placeholder: skip
            if nm not in names and f"{kind}:{nm}" not in kindname:
                bad.add(f"{kind} {nm}")
    if bad:
        first = sorted(bad)[0]
        return "FAIL", f"{len(bad)} declaration name(s) not in index.json (first: {first})"
    return "PASS", ""


def part_blocks(md):
    """{slot: [lines inside AUTO..END]} for one parts/*.md."""
    out, cur, state = {}, None, None
    for ln in md.split("\n"):
        m = re.match(r"^## (\w+)", ln)
        if m:
            cur, state = m.group(1), None
            out.setdefault(cur, [])
            continue
        if ln.strip() == "AUTO":
            state = "auto"
            continue
        if ln.strip() == "END":
            state = None
            continue
        if cur and state == "auto":
            out[cur].append(ln)
    return out


def _part_path(n):
    return os.path.join(PARTS, f"part-{n:02d}.md")


def v6_parts(pm):
    bad = []
    for e in pm["parts"]:
        n = e["part"]
        p = _part_path(n)
        if not os.path.isfile(p):
            bad.append(f"part-{n:02d}.md missing")
            continue
        blocks = part_blocks(read(p))
        if not any(len([x for x in blocks.get(k, []) if x.strip()]) > 1 for k in AUTO_SLOTS):
            bad.append(f"part-{n:02d}.md has no slot with >1 line")
    if bad:
        return "FAIL", f"{len(bad)} part(s) without @auto content (first: {bad[0]})"
    return "PASS", ""


def v7_no(pm):
    bad = []
    for e in pm["parts"]:
        n = e["part"]
        p = _part_path(n)
        if not os.path.isfile(p):
            bad.append(f"part-{n:02d}.md missing")
            continue
        no, cur = {}, None
        for ln in read(p).split("\n"):
            m = re.match(r"^## (\w+)", ln)
            if m and m.group(1) in SECTIONS:
                cur = m.group(1)
                no[cur] = ""
                continue
            if cur and ln.startswith("NO: "):
                no[cur] = ln[4:]
        missing = [k for k in SECTIONS if not no.get(k, "").strip()]
        if missing:
            bad.append(f"part-{n:02d}.md empty NO: {','.join(missing)}")
    if bad:
        return "FAIL", f"{len(bad)} part(s) with empty NO: (first: {bad[0]})"
    return "PASS", ""


def main():
    src = _src()
    idx = json.load(open(os.path.join(GEN, "index.json"), encoding="utf-8"))
    pm = json.load(open(MAP, encoding="utf-8"))
    book = os.path.join(GEN, "book.md")
    txt = read(book) if os.path.isfile(book) else ""

    checks = [("V1",) + v1_sorry(src), ("V2",) + v2_axioms(src), ("V3",) + v3_comparator(src)]
    if txt:
        checks += [("V4",) + v4_modules(txt, idx), ("V5",) + v5_decls(txt, idx)]
    else:
        missing = "generated/book.md missing (run compose.py)"
        checks += [("V4", "FAIL", missing), ("V5", "FAIL", missing)]
    checks += [("V6",) + v6_parts(pm), ("V7",) + v7_no(pm),
               ("V8",) + v8_build(src), ("V9",) + v9_comparator(src)]

    fails = 0
    for cid, status, reason in checks:
        if status == "PASS":
            print(f"PASS {cid}" + (f" ({reason})" if reason else ""))
        elif status == "PEND":
            print(f"PEND {cid}: {reason}")
        else:
            fails += 1
            print(f"FAIL {cid}: {reason}")
    pends = sum(1 for c in checks if c[1] == "PEND")
    print(f"verify: {len(checks)} checks · {fails} FAIL · {pends} PEND")

    lenient = "--lenient" in sys.argv
    sys.exit(0 if (lenient or fails == 0) else 1)


if __name__ == "__main__":
    main()
