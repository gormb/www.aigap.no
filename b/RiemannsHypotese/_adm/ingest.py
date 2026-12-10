# -*- coding: utf-8 -*-
"""Ingest the Lean source tree and (re)generate the description files that populate the book.

    python ingest.py            # uses $GRH_SRC, else the in-repo Lean tree (../proof)

Reads every .lean file under <src>/src (plus Challenge.lean, comparator.json,
scripts/PrintAxioms.lean), indexes its module docstring (/-!), its declarations
(theorem/lemma/def/abbrev/structure/class/instance/inductive) and their /-- docstrings,
and writes, per part:

    _adm/parts/part-01.md ... part-19.md     the editable descriptions (NO + EN + @auto)
    _adm/generated/index.json                the machine index (for verify.py)

The @auto blocks are recomputed from the source on every run; the NO:/EN: lines are
**preserved** if the file already exists, so hand-written sentences survive. The first
time a file is written, NO/EN are seeded from content.py so nothing authored is lost.
"""
import fnmatch
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BOOK = os.path.dirname(HERE)
PARTS = os.path.join(HERE, "parts")
GEN = os.path.join(HERE, "generated")

MODS = r"(?:(?:@\[[^\]]*\]|private|protected|noncomputable|unsafe|partial|scoped|local)\s*)*"
DECL = re.compile(r"^\s*" + MODS +
                  r"(theorem|lemma|def|abbrev|structure|class|instance|inductive)"
                  r"(?=\s|[:({\[]|$)(?:\s+([^\s:{(\[]+))?")
MODDOC = re.compile(r"^\s*/-!")
DOCSTART = re.compile(r"^\s*/--")
IMPORT = re.compile(r"^\s*import\s+(\S+)")
SLOTS = ["concepts", "supporting", "intermediate", "main", "deps"]
SLOT_HEAD = {
    "concepts": ("Begreper og definisjoner", "Concepts and definitions"),
    "supporting": ("Støttende lemmaer", "Supporting lemmas"),
    "intermediate": ("Mellomliggende teoremer", "Intermediate theorems"),
    "main": ("Hovedresultater", "Main results"),
    "deps": ("Avhengigheter til tidligere kapitler", "Dependencies on earlier chapters"),
}
MAXLIST = 200         # names listed per @auto block
DOCW = 88             # docstring characters kept per line


def _src():
    """The Lean tree is part of this book (b/RiemannsHypotese/proof), so every
    quoted declaration comes from a tree that is really here. There is
    deliberately no partial fallback: a stub would let the book quote Lean that
    was never compiled."""
    for p in (os.environ.get("GRH_SRC"), os.path.join(BOOK, "proof")):
        if p and os.path.isdir(os.path.join(p, "src")):
            return p
    sys.exit("ingest: fant ingen Lean-kilde. Forventet proof/src i boka "
             "(eller sett GRH_SRC til en tretopp med src/).")


_DASHES = {0x2012: "-", 0x2013: "-", 0x2014: "-", 0x2015: "-"}
_SPACES = {0x00A0: " ", 0x2002: " ", 0x2003: " ", 0x2007: " ",
           0x2009: " ", 0x200A: " ", 0x202F: " "}
_INVIS = {0x00AD: None, 0x200B: None, 0x200C: None, 0x200D: None, 0xFEFF: None}


def _dash(s):
    """Drop the typographic characters an LLM leaves behind: em/en dash, exotic
    spaces, soft hyphen, zero-width marks. U+2212 (minus sign) is left alone - it
    is real math notation in Lean, not a dash."""
    return s.translate({**_DASHES, **_SPACES, **_INVIS}) if s else s


def _clean(s):
    s = re.sub(r"\s+", " ", _dash(s)).strip()
    return s[:DOCW] + ("…" if len(s) > DOCW else "")


def _index_file(path, rel):
    """One {rel, dir, lines, moddoc, imports, decls} record for one source file."""
    moddoc, doc, decls, imports = "", "", [], []
    with open(path, encoding="utf-8", errors="replace") as fh:
        in_mod = in_doc = False
        for ln in fh:
            if in_mod:
                moddoc += ln.strip().rstrip("-/") + " "
                if ln.rstrip().endswith("-/"):
                    in_mod = False
                continue
            if in_doc:
                doc += " " + ln.strip().rstrip("-/")
                if ln.rstrip().endswith("-/"):
                    in_doc = False
                continue
            if MODDOC.match(ln):
                body = ln.strip().lstrip("/-!").strip()
                if body.endswith("-/"):
                    moddoc = body[:-2].strip() + " "
                else:
                    in_mod, moddoc = True, body.rstrip("-/")
                continue
            m = IMPORT.match(ln)
            if m:
                imports.append(m.group(1))
                continue
            if DOCSTART.match(ln):
                body = ln.strip().lstrip("/-").strip()
                if body.endswith("-/"):
                    doc = body[:-2].strip()
                else:
                    in_doc, doc = True, body.rstrip("-/")
                continue
            d = DECL.match(ln)
            if d:
                decls.append({"kind": d.group(1),
                              "name": d.group(2) or f"<anonym {d.group(1)}>",
                              "doc": _clean(doc)})
                doc = ""
            elif ln.strip():
                doc = ""
    with open(path, encoding="utf-8", errors="replace") as fh:
        nlines = sum(1 for _ in fh)
    return {"rel": rel, "dir": os.path.dirname(rel), "lines": nlines,
            "moddoc": _clean(moddoc), "imports": imports, "decls": decls}


def index_tree(src):
    """[{rel, dir, lines, moddoc, imports, decls:[{kind,name,doc}]}] for every source file."""
    root = os.path.join(src, "src")
    recs = []
    for dp, _, fs in os.walk(root):
        for f in sorted(fs):
            if f.endswith(".lean"):
                path = os.path.join(dp, f)
                recs.append(_index_file(path, "src/" + os.path.relpath(path, root).replace("\\", "/")))
    # The verification files sit beside src/, not inside it: Challenge.lean,
    # comparator.json and scripts/PrintAxioms.lean. Index them too, keyed with the same
    # "src/" prefix as the walk and tagged origin=extra, so parts-map may name them with
    # or without that prefix. Part VIII selects and quotes them.
    for rel in ("Challenge.lean", "comparator.json", "scripts/PrintAxioms.lean"):
        path = os.path.join(src, rel)
        if os.path.isfile(path):
            rec = _index_file(path, "src/" + rel)
            rec["origin"] = "extra"
            recs.append(rec)
    return recs


def _bare(rel):
    return rel[4:] if rel.startswith("src/") else rel


def _glob_match(rel, pat):
    """fnmatch with match_on_double_star: "**/" spans zero or more directories, while a
    single "*" does not cross "/". So "src/Lib/**/*Bound*.lean" matches nested files
    (a plain fnmatch "*" would too, but this keeps the intent explicit)."""
    if "**" not in pat:
        return fnmatch.fnmatch(rel, pat)
    rx, i = "", 0
    while i < len(pat):
        if pat.startswith("**/", i):
            rx += "(?:[^/]+/)*"
            i += 3
        elif pat.startswith("**", i):
            rx += ".*"
            i += 2
        elif pat[i] == "*":
            rx += "[^/]*"
            i += 1
        elif pat[i] == "?":
            rx += "[^/]"
            i += 1
        else:
            rx += re.escape(pat[i])
            i += 1
    return re.match(rx + r"\Z", rel) is not None


def matches_one(rec, g):
    """True if one part token g (dir, file path or glob) selects rec.

    index.json keys every path with a "src/" prefix, but parts-map may name the same
    source with or without it; so g is tried against the full rel, the bare rel
    (no "src/") and against g with a "src/" prefix forced on.
    """
    rel, bare = rec["rel"], _bare(rec["rel"])
    if any(c in g for c in "*?["):
        return (_glob_match(rel, g) or _glob_match(bare, g)
                or _glob_match(rel, "src/" + g))
    return (rel == g or bare == g or rel == "src/" + g
            or rec["dir"] == g or rec["dir"] == "src/" + g
            or rec["dir"].startswith(g + "/") or rec["dir"].startswith("src/" + g + "/")
            or rel.startswith(g + "/") or bare.startswith(g + "/"))


def _matches(rec, entry):
    if entry.get("rel") == rec["rel"]:
        return True
    return any(matches_one(rec, g) for g in entry.get("dirs", [])
               + entry.get("files", []) + entry.get("globs", []))


def _lines(title, rows, total=None):
    out = [title + (f"  (totalt {total})" if total is not None else "")]
    out += [f"  {r}" for r in rows]
    if total is not None and total > len(rows):
        out.append(f"  … {total - len(rows)} flere")
    return out


def seed_slot(sd, src):
    """Lines that fill one otherwise-empty slot, from that slot's seed descriptor.

    "from_grep": the matching lines of a source file. "from_json": one line per top-level
    key, "key: preview-60-chars". Used by Part VIII (kernel / comparator).
    """
    if not sd:
        return []
    if "from_grep" in sd:
        g = sd["from_grep"]
        path = os.path.join(src, g["file"])
        if not os.path.isfile(path):
            return []
        with open(path, encoding="utf-8", errors="replace") as fh:
            return ["  " + ln.rstrip("\n") for ln in fh if g["pattern"] in ln]
    if "from_json" in sd:
        path = os.path.join(src, sd["from_json"]["file"])
        if not os.path.isfile(path):
            return []
        try:
            with open(path, encoding="utf-8", errors="replace") as fh:
                data = json.load(fh)
        except Exception:
            return []
        if isinstance(data, dict):
            out = []
            for k, v in data.items():
                preview = v if isinstance(v, str) else json.dumps(v, ensure_ascii=False)
                out.append(f"  {k}: {preview[:60]}")
            return out
        return ["  " + ln for ln in json.dumps(data, ensure_ascii=False, indent=2).split("\n")]
    return []


def auto_blocks(part, recs, src):
    """The five @auto texts for one part, from the real declarations."""
    sel = [r for r in recs if _matches(r, part)]
    files = len(sel)
    lines = sum(r["lines"] for r in sel)
    decls = [d for r in sel for d in r["decls"]]
    by_kind = {}
    for d in decls:
        by_kind.setdefault(d["kind"], []).append(d)

    def rows(kinds):
        seen, out = set(), []
        for r in sel:
            for d in r["decls"]:
                if d["kind"] in kinds and d["name"] not in seen:
                    seen.add(d["name"])
                    out.append(f"{d['kind']:9s} {d['name']}" + (f"  - {d['doc']}" if d["doc"] else ""))
        return out

    # One line per source module, before the declaration list, so the reader
    # sees which files this subchapter draws on before their contents.
    modlines = [f"{r['rel']}  ({r['lines']}L)  {r['moddoc'][:120]}"
                for r in sel if r.get("moddoc")]

    concepts = modlines + _lines(f"moduler: {files} filer · {lines} linjer · deklarasjoner: {len(decls)}",
                                 rows({"def", "structure", "class", "abbrev", "inductive"}))
    supporting = modlines + _lines(f"lemmaer i denne delen: {len(by_kind.get('lemma', []))}",
                                   rows({"lemma"}))
    intermediate = modlines + _lines(f"teoremer i denne delen: {len(by_kind.get('theorem', []))}",
                                     rows({"theorem"}))
    main = list(code_blocks(part, src))
    imports = sorted({i for r in sel for i in r["imports"]})
    roots = {}
    for i in imports:
        k = i.split(".")[0]
        roots[k] = roots.get(k, 0) + 1
    deps = [f"importer fra denne delen: {len(imports)} moduler"] + \
           [f"  {k}:{v}" for k, v in sorted(roots.items(), key=lambda kv: -kv[1])]
    out = {"concepts": concepts, "supporting": supporting, "intermediate": intermediate,
           "main": main, "deps": deps}
    # A slot that matched no declarations is filled from part['seed'][slot] (Part VIII),
    # so the three analytical slots never ship as a bare header line.
    for k in ("concepts", "supporting", "intermediate"):
        if len(out[k]) <= 1:
            out[k] = out[k] + seed_slot((part.get("seed") or {}).get(k), src)
    return out


def code_blocks(part, src):
    for c in part.get("code", []):
        p = os.path.join(src, c["path"])
        if not os.path.isfile(p):
            yield f"- mangler {c['path']}"
            continue
        text = open(p, encoding="utf-8", errors="replace").read().rstrip("\n")
        if "decl" in c:
            body = _find_decl(text, c["decl"])
            yield f"# {c['path']}  ({c['decl']})" if body is None else f"# {c['path']}\n{body}"
        else:
            yield f"# {c['path']}\n" + "\n".join(text.split("\n")[:40])
    for c in part.get("files", []):
        p = os.path.join(src, c)
        if os.path.isfile(p):
            text = open(p, encoding="utf-8", errors="replace").read().rstrip("\n")
            yield f"# {c}\n" + "\n".join(text.split("\n")[:40])
    for r in part.get("receipts", []):
        p = os.path.join(HERE, "verified", r)
        if os.path.isfile(p):
            text = open(p, encoding="utf-8", errors="replace").read().rstrip("\n")
            yield f"# verified/{r}\n" + "\n".join(text.split("\n")[:40])
        else:
            yield f"# verified/{r}\n- mangler {r} (produced by P0-6b / CI lake run)"


def _find_decl(text, needle):
    lines = text.split("\n")
    for i, ln in enumerate(lines):
        if needle in ln:
            out = []
            for j in range(i, min(len(lines), i + 6)):
                out.append(lines[j])
                if ":=" in lines[j] or (j > i and not lines[j].strip()):
                    break
            return "\n".join(out)
    return None


def parse_md(path):
    """Existing file -> {key: {'no','en','auto'}} plus header (part/no/en)."""
    if not os.path.isfile(path):
        return None
    cur, out, head = None, {}, {"no": "", "en": ""}
    state = None
    for ln in open(path, encoding="utf-8"):
        ln = ln.rstrip("\n")
        if ln.startswith("no: "):
            head["no"] = ln[4:]
            continue
        if ln.startswith("en: "):
            head["en"] = ln[4:]
            continue
        m = re.match(r"^## (\w+)", ln)
        if m and (m.group(1) == "lede" or m.group(1) in SLOTS):
            cur = m.group(1)
            out[cur] = {"no": "", "en": "", "auto": []}
            state = None
            continue
        if ln.startswith("lede:"):
            cur, out["lede"] = "lede", {"no": "", "en": "", "auto": []}
            continue
        if cur is None:
            continue
        if ln.startswith("NO: "):
            out[cur]["no"] = ln[4:]
        elif ln.startswith("EN: "):
            out[cur]["en"] = ln[4:]
        elif ln.strip() == "AUTO":
            state = "auto"
        elif ln.strip() == "END":
            state = None
        elif state == "auto":
            out[cur]["auto"].append(ln)
    return {"head": head, "sections": out}


def write_md(path, part, seeded, blocks):
    """Write one part file. Authored NO:/EN: come from the existing file if any, else the seed."""
    old = parse_md(path)
    lines = ["---", f"part: {part['part']}", f"no: {part['no']}", f"en: {part['en']}",
             "dirs: " + ", ".join(part.get("dirs", []) + part.get("files", [])), "---"]

    def authored(key, idx):
        if old and key in old["sections"] and old["sections"][key]["no"]:
            s = old["sections"][key]
            return s["no"], s["en"]
        if key == "lede":
            return seeded["lede"]
        return seeded["slots"].get(key, ("", ""))[:2]

    for key in ["lede"] + SLOTS:
        no, en = authored(key, None)
        lines.append("")
        lines.append("## " + key)
        lines.append("NO: " + (no or ""))
        lines.append("EN: " + (en or ""))
        if key in blocks:
            lines.append("AUTO")
            lines += blocks[key]
            lines.append("END")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(_dash("\n".join(lines)) + "\n")


def main():
    src = _src()
    parts = json.load(open(os.path.join(HERE, "parts-map.json"), encoding="utf-8"))["parts"]
    recs = index_tree(src)
    os.makedirs(PARTS, exist_ok=True)
    os.makedirs(GEN, exist_ok=True)

    # seed authored text from content.py (so the first ingest loses nothing)
    try:
        import content
        import makebook
        seed_parts = content.parts(makebook.excerpts())
    except Exception as e:                       # content.py may already be gone
        print("ingest: ingen seed fra content.py:", e)
        seed_parts = [{"lede": ("", ""), "slots": {}} for _ in parts]

    groups = {sp.get("no"): sp for sp in seed_parts
              if isinstance(sp, dict) and sp.get("no")}
    empty = 0
    for part in parts:
        blocks = auto_blocks(part, recs, src)
        if not [r for r in recs if _matches(r, part)]:
            empty += 1
            print(f"  ADVARSEL: del {part['part']} matchet ingen kilder")
        for k in ("concepts", "supporting", "intermediate"):
            if len(blocks[k]) <= 1:
                print(f"  ADVARSEL: del {part['part']} / {k} tom")
        for g in part.get("dirs", []) + part.get("files", []) + part.get("globs", []):
            if not any(matches_one(r, g) for r in recs):
                print(f"  ADVARSEL: del {part['part']}: kilde uten treff: {g}")
        grp_no = (part.get("part_group") or {}).get("no") or part.get("no")
        sp = groups.get(grp_no, {"lede": ("", ""), "slots": {}})
        if grp_no not in groups:
            print(f"  ADVARSEL: del {part['part']} mangler seed-gruppe: {grp_no}")
        seed = {"lede": sp.get("lede", ("", ""))[:2],
                "slots": {k: sp["slots"][k][:2] for k in SLOTS if k in sp.get("slots", {})}}
        write_md(os.path.join(PARTS, f"part-{part['part']:02d}.md"), part, seed, blocks)

    idx = {"src": src, "files": [{"path": r["rel"], "lines": r["lines"],
                                  "decls": [f"{d['kind']}:{d['name']}" for d in r["decls"]],
                                  "docs": [d["doc"] for d in r["decls"]]}
                                 for r in recs],
           "counts": {"files": len(recs), "lines": sum(r["lines"] for r in recs),
                      "decls": sum(len(r["decls"]) for r in recs)}}
    json.dump(idx, open(os.path.join(GEN, "index.json"), "w", encoding="utf-8"))
    print(f"ingest: {len(recs)} filer · {idx['counts']['decls']} deklarasjoner · "
          f"{empty} deler uten kilder · skrev {len(parts)} parts/*.md")


if __name__ == "__main__":
    main()
