# -*- coding: utf-8 -*-
"""Read _adm/parts/*.md (produced by ingest.py, edited by hand) into the structure the
layout expects, and write _adm/generated/book.md — the whole book as one Markdown file.

    python compose.py       # prints a short summary

Each part yields:

    {"no":…, "en":…, "lede":(no,en), "slots": {key: (no, en, auto_text or None)}}

`no`/`en` are the authored sentences (the only hand-written text);
`auto_text` is the verbatim, language-neutral block of real Lean names/code.
The composer never invents content: a missing @auto block or a missing NO:/EN: is a
warning, so the book cannot quietly become empty.
"""
import glob
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PARTS = os.path.join(HERE, "parts")
GEN = os.path.join(HERE, "generated")
SLOTS = ["concepts", "supporting", "intermediate", "main", "deps"]


def _parse(path):
    head = {"no": "", "en": "", "part": 0}
    sec = {}
    cur = state = None
    for ln in open(path, encoding="utf-8"):
        ln = ln.rstrip("\n")
        if ln.startswith("part: "):
            head["part"] = int(ln[6:] or 0)
        elif ln.startswith("no: "):
            head["no"] = ln[4:]
        elif ln.startswith("en: "):
            head["en"] = ln[4:]
        m = ln.startswith("## ") and ln[3:].strip()
        if m in SLOTS or m == "lede":
            cur = m
            sec[cur] = {"no": "", "en": "", "auto": []}
            state = None
            continue
        if cur is None:
            continue
        if ln.startswith("NO: "):
            sec[cur]["no"] = ln[4:].strip()
        elif ln.startswith("EN: "):
            sec[cur]["en"] = ln[4:].strip()
        elif ln.strip() == "AUTO":
            state = "auto"
        elif ln.strip() == "END":
            state = None
        elif state == "auto":
            sec[cur]["auto"].append(ln)
    return head, sec


def parts():
    files = sorted(glob.glob(os.path.join(PARTS, "part-*.md")))
    if not files:
        sys.exit("compose: ingen parts/*.md — kjør ingest.py først")
    out = []
    warned = 0
    for f in files:
        head, sec = _parse(f)
        slots = {}
        for k in SLOTS:
            s = sec.get(k, {"no": "", "en": "", "auto": []})
            auto = "\n".join(s["auto"]).strip("\n") or None
            if auto is None:
                warned += 1
                print(f"  ADVARSEL: {os.path.basename(f)} / {k}: ingen AUTO-blokk")
            if not s["no"]:
                warned += 1
                print(f"  ADVARSEL: {os.path.basename(f)} / {k}: mangler NO:")
            if not s["en"]:
                warned += 1
                print(f"  ADVARSEL: {os.path.basename(f)} / {k}: mangler EN:")
            slots[k] = (s["no"], s["en"], auto)
        lede = sec.get("lede", {"no": "", "en": ""})
        out.append({"part": head["part"], "no": head["no"], "en": head["en"],
                    "lede": (lede["no"], lede["en"]), "slots": slots})
    if warned:
        print(f"compose: {warned} advarsler")
    return out


def book_md(ps):
    lines = ["# Riemannhypotesen — The Riemann Hypothesis", ""]
    for p in ps:
        lines += [f"## {p['no']}", "", f"*{p['en']}*", ""]
        if p["lede"][0]:
            lines += [p["lede"][0], ""]
        if p["lede"][1]:
            lines += [f"*{p['lede'][1]}*", ""]
        for k in SLOTS:
            no, en, auto = p["slots"][k]
            lines += [f"### {k}", ""]
            if no:
                lines += [no, ""]
            if en:
                lines += [f"*{en}*", ""]
            if auto:
                lines += ["```text", auto, "```", ""]
    return "\n".join(lines) + "\n"


def appendix():
    """Markdown appendix: every indexed file and declaration (kind, name, docstring)."""
    path = os.path.join(GEN, "index.json")
    if not os.path.exists(path):
        print(f"  ADVARSEL: mangler {path} — hopper over vedlegg")
        return []
    idx = json.load(open(path, encoding="utf-8"))
    lines = ["## Vedlegg — The Lean index", "",
             f"{idx['counts']['files']} filer · {idx['counts']['lines']} linjer · "
             f"{idx['counts']['decls']} deklarasjoner.", "",
             "| fil | linjer | deklarasjoner |", "| --- | --- | --- |"]
    for f in idx["files"]:
        lines.append(f"| `{f['path']}` | {f['lines']} | {len(f['decls'])} |")
    lines += ["", "| fil | kind | navn | doc |", "| --- | --- | --- | --- |"]
    for f in idx["files"]:
        docs = f.get("docs") or []
        for i, d in enumerate(f["decls"]):
            kind, _, name = d.partition(":")
            doc = (docs[i] if i < len(docs) else "") or ""
            doc = doc[:120].replace("|", "\\|").replace("\n", " ")
            lines.append(f"| `{f['path']}` | {kind} | {name.replace('|', '/')} | {doc} |")
    return lines


def crossref():
    """Markdown cross-reference: every declaration as `name -> file path`."""
    path = os.path.join(GEN, "index.json")
    if not os.path.exists(path):
        print(f"  ADVARSEL: mangler {path} — hopper over kryssreferanse")
        return []
    idx = json.load(open(path, encoding="utf-8"))
    lines = ["## Cross-reference", "", "| navn | fil |", "| --- | --- |"]
    for f in idx["files"]:
        for d in f["decls"]:
            _, _, name = d.partition(":")
            lines.append(f"| `{name.replace('|', '/')}` | `{f['path']}` |")
    return lines


def main():
    ps = parts()
    os.makedirs(GEN, exist_ok=True)
    md = book_md(ps)
    app = appendix()
    if app:
        md += "\n".join(app) + "\n"
    ref = crossref()
    if ref:
        md += "\n".join(ref) + "\n"
    with open(os.path.join(GEN, "book.md"), "w", encoding="utf-8") as fh:
        fh.write(md)
    print(f"compose: {len(ps)} deler -> generated/book.md")


if __name__ == "__main__":
    main()
