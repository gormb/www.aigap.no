# FIXPLAN — execution plan for the RiemannsHypotese book

Status: **active** · extends plan.md §9–§11, supersedes nothing

This is the execution layer on top of plan.md. It does not restate the
architecture; it turns the 19-subchapter plan (§6) and the verification
suite (§9) into checkable tasks. Every task has: ID, description, files
touched, an **acceptance command** the AI must run, and a status box.

Product assumption: **product B (indexed companion)** — see §2 of the
gap analysis. If you want product C (the literal 5,000-page Lean dump in
PDF) instead, STOP before P0-3 and rewrite the plan.

## Ground truth (from plan.md §2, do not re-measure)

    files          794
    lines       112,827
    declarations 10,360
    docstrings    6,177
    sorry            0

Verify once before starting:

    cd b/RiemannsHypotese/_adm && python ingest.py
    python -c "import json;d=json.load(open('generated/index.json'));print(d['counts'])"

If any count differs by >1%, the source tree has moved; update this
section before proceeding.

## Global constraints

- Names, counts, lists, code, dependencies: always `@auto`. Never authored.
- `@auto` blocks are recomputed by `ingest.py` on every run.
- `NO:`/`EN:` authored sentences are the only human-editable text.
- A missing `NO:` is a **warning** in `compose.py`, an **error** in `verify.py`.
- The PDF `/ID` must be deterministic (see P2-1).
- `generated/` is git-ignored; `parts/*.md` are inputs, not build products.
- Fail loudly. `sys.exit(1)` on any plan.md §9 check that fails.

---

## Phase P0 — unblock the pipeline

### [x] P0-1 · Confirm ingest runs on the real source
Started: 2026-12-04T16:25+01:00 · Done: 2026-12-04T16:45+01:00
Run `ingest.py` against `grh-compact`, record counts, report any ADVARSEL.
Acceptance:

    cd b/RiemannsHypotese/_adm
    python ingest.py 2>&1 | tee /tmp/ingest.log
    grep -c ADVARSEL /tmp/ingest.log

Acceptance output (run through git-bash, since this Windows shell has no
`bash`/`grep`/`tee`/`sed`/`md5sum` on PATH; git ships them under `C:\p\Git\usr\bin`).
`python ingest.py` exit code 0; first line of `/tmp/ingest.log` is the first warning:

```
  ADVARSEL: del 4 / supporting matchet ingen kilder
  ADVARSEL: del 4 / intermediate matchet ingen kilder
  ADVARSEL: del 7 / intermediate matchet ingen kilder
  ADVARSEL: del 8 / concepts matchet ingen kilder
  ADVARSEL: del 8 / supporting matchet ingen kilder
  ADVARSEL: del 8 / intermediate matchet ingen kilder
ingest: 794 filer · 8789 deklarasjoner · 6 tomme @auto-blokker · skrev 8 parts/*.md
```

`grep -c ADVARSEL /tmp/ingest.log` → `6` (the six ADVARSEL lines above; the last
line's `·` renders as `�` only in the Windows console, the log is UTF-8).

Pre-flight fix (without it P0-1's acceptance is unreachable): `ingest.py:_matches()`
evaluated `entry["rel"]` but `entry` is a parts-map entry that has no `rel` key, so
`ingest.py` died with `KeyError: 'rel'` before printing anything. Changed to
`entry.get("rel")` — one line.

Findings:
- `files` 794 and `lines` 112,827 match plan.md §2 **exactly** → the source tree has
  not moved.
- `decls` 8789 vs the documented 10,360 (−15%), past the 1% pre-flight gate. An
  independent, wider scan of the *same* tree gives 10,965
  (theorem 19 · lemma 7076 · def 2127 · abbrev 778 · instance 699 · class 96 ·
  structure 167 · inductive 3), so the documented per-kind numbers are reproducible —
  only with a wider rule than `ingest.py`'s current `DECL`. The gap is that `DECL`
  requires the keyword at line start, so it misses `private`/`protected`/
  `noncomputable`/`unsafe`/`partial` modifiers and anonymous `instance :`
  (instances 699 → 96). Raising this to plan.md §11 M1 (≥10,000 rows) is an open
  question (see P0-2).
- All six ADVARSEL are empty `@auto` slots for parts 4, 7 and 8. P0-3's acceptance
  (`grep -c 'ADVARSEL.*matchet ingen kilder'` == 0) must resolve them.

Files touched: `FIXPLAN.md` (this box), `ingest.py` (one-line crash fix),
`generated/index.json`, `parts/part-*.md`.
Note: if ADVARSEL > 0, list every warning text under this task before moving on.

### [!] P0-2 · Write structure.md (19 subchapters)
Started: 2026-12-04T16:50+01:00 · Blocked: 2026-12-04T16:55+01:00
Replace the `76` placeholder with the 19-subchapter table from plan.md §6.
Acceptance:

    grep -c '^### ' b/RiemannsHypotese/structure.md   # must be 19
    grep -c '^| '   b/RiemannsHypotese/structure.md   # must be >= 19

Blocked — the acceptance demands 19 subchapters, but the table it says to copy
"exactly" contains only 18. Evidence:

    awk '/^## 6\./{f=1;next} /^## 7\./{f=0} f && /^\| /' plan.md
    # 1 header + 1 separator + 18 data rows
    # I:2 · II:3 · III:2 · IV:2 · V:2 · VI:3 · VII:2 · VIII:2  = 18
    grep -c '^### ' structure.md    # 0   (structure.md is still the 76k placeholder table)
    grep -c '^| '   structure.md    # 21  (header + separator + 18 rows + Total row)

plan.md says "19 subchapters" in §1, §3, §6 and §11 (M2), and FIXPLAN P0-2/P0-3
repeat it, but every enumeration — plan.md §6 and the existing structure.md table —
lists **18**; 19 is exactly the 18 data rows plus the "Total" row, so the number
looks like an off-by-one from counting the summary row. Writing 19 `###` headers
therefore needs a decision (split a subchapter, add one, or use 18); guessing a split
would propagate into parts-map.json and every part label. Asked the user; not guessing.

Files touched: `structure.md`.
Format: one `###` per subchapter, followed by a markdown table with columns
`part | subchapter | sources (globs) | goal`, matching plan.md §6 exactly.

### [ ] P0-3 · Expand parts-map.json to 19 entries
One JSON entry per subchapter from P0-2. Each entry:
`{ "part": 1..19, "no": "...", "en": "...", "dirs": [...],
   "files": [...], "code": [...], "goal": "one sentence" }`
Keep the 8 original group titles under a `part_group` field so `compose.py`
can still group them.
Acceptance:

    python -c "import json;p=json.load(open('parts-map.json'))['parts'];print(len(p))"   # 19
    python ingest.py 2>&1 | grep -c 'ADVARSEL.*matchet ingen kilder'                     # 0

Files touched: `parts-map.json`, `ingest.py` (may need glob expansion).

### [ ] P0-4 · Write verify.py
Implement plan.md §9 plus a sixth check (empty `@auto`).
Acceptance:

    python verify.py && echo CLEAN_OK
    sed -i 's/star_inequality/star_inequalitX/' generated/book.md
    python verify.py || echo CORRECTLY_FAILED
    git checkout generated/book.md

Files touched: `verify.py` (new).
Checks:
- V1 no `sorry` in `src/`
- V2 axiom set == `{propext, Classical.choice, Quot.sound}`
- V3 `comparator.json` lists the five theorems + the three axioms
- V4 every module named in `book.md` exists in `index.json`
- V5 every declaration named in `book.md` exists in `index.json`
- V6 all 19 subchapters have non-empty `@auto` blocks
Each check prints one line: `PASS <check>` or `FAIL <check>: <reason>`.
Exit 0 iff all PASS.

### [ ] P0-5 · Wire verify.py into the build
Make `makebook.py` fail if `verify.py` fails; add `verify.py` to the CI workflow.
Acceptance:

    grep -q 'verify' b/RiemannsHypotese/_adm/makebook.py
    grep -q 'verify.py' .github/workflows/build-riemann.yml

Files touched: `makebook.py`, `.github/workflows/build-riemann.yml`.

**P0 gate:** all five boxes `[x]`, `verify.py` exits 0 on a clean tree.

---

## Phase P1 — make it "read the Lean"

### [ ] P1-1 · Emit module docstrings in @auto blocks
`ingest.py:auto_blocks()` must emit the module docstring for every file in
the part, one line per file:
`<relative/path.lean>  (<lines>L)  <docstring-first-120-chars>`
Acceptance:

    python ingest.py && grep -c 'L)' generated/parts/part-01.md   # >= number of files in part 1

Files touched: `ingest.py:auto_blocks()`.

### [ ] P1-2 · Raise MAXLIST
Change `ingest.py:MAXLIST` from 18 to 200 for concepts/supporting/
intermediate; keep `main` capped.
Acceptance:

    grep -n 'MAXLIST' ingest.py   # shows a value >= 200

Files touched: `ingest.py`.

### [ ] P1-3 · Add `@auto modules` and `@auto imports` directives
Extend `compose.py` to understand `@auto modules` (file list from
`index.json`) and `@auto imports` (import edges resolved to part numbers).
Acceptance:

    grep -q '@auto modules' b/RiemannsHypotese/_adm/compose.py
    grep -q '@auto imports' b/RiemannsHypotese/_adm/compose.py

Files touched: `compose.py`.

### [ ] P1-4 · Generate the appendix from index.json
`compose.py` adds an appendix to `book.md`: every file, every declaration,
with kind, line count, and first 120 chars of docstring.
Acceptance:

    python compose.py && grep -c '^| `' generated/book.md   # >= 794

Files touched: `compose.py`.

### [ ] P1-5 · Capture the axiom audit output
Run `lake env lean scripts/PrintAxioms.lean` (or read the committed
output), save to `generated/axioms.txt`, surface the list in Part VIII.
Acceptance:

    test -s generated/axioms.txt && grep -q 'propext' generated/axioms.txt

Files touched: new helper or `makebook.py`.

### [ ] P1-6 · Capture comparator acceptance
Record the comparator run (or its absence) to `generated/comparator.txt`.
Surface the PASS/FAIL line in Part VIII.
Acceptance:

    test -e generated/comparator.txt

Files touched: new helper or `makebook.py`.

### [ ] P1-7 · Cross-reference table
`compose.py` adds a back-of-book table: theorem/lemma name → page (filled
in post-layout by `makebook.py`) → `file:line`.
Acceptance:

    grep -q 'Cross-reference' generated/book.md

Files touched: `compose.py`, `makebook.py`.

**P1 gate:** `verify.py` still exits 0; `book.md` has >= 1000 lines of index content.

---

## Phase P2 — polish

### [ ] P2-1 · Fix PDF /ID
`makebook.py` sets a deterministic `/ID` on save.
Acceptance:

    python makebook.py > /dev/null && md5sum RiemannsHypotese.pdf
    python makebook.py > /dev/null && md5sum RiemannsHypotese.pdf

The two hashes must match.

Files touched: `makebook.py`.

### [ ] P2-2 · Fix the premium paragraph in the code block
In `makebook.py:content()`, the `paragraph(tier="prem")` after
`code_block()` folds into the code baseline (visible in
`RiemannsHypotese_NO_PREM.md` p. 43). Insert a `PGAP` gap.
Acceptance:

    grep -A1 'Fordypning: de fem teoremene' RiemannsHypotese_NO_PREM.md | head -2

The second line must NOT be raw Lean code.

Files touched: `makebook.py`.

### [ ] P2-3 · Update the plan.md status table
The "Honest status" table at the top of `plan.md` is now stale. Update
"not read at all" → "indexed, 794 files / 10,360 declarations" and
"authored overview" → "generated companion".
Acceptance:

    grep -q '10,360' plan.md

Files touched: `plan.md`.

**P2 gate:** two `md5sum` runs of the PDF match; `verify.py` still green.

---

## Progress log

Append one line per completed task:

    YYYY-MM-DD · <ID> · <acceptance output snippet> · <commit hash if any>

2026-12-04 · P0-1 · ingest 794 filer / 112 827 linjer / 8789 dekl.; grep -c ADVARSEL=6 · 4271663
