# Plan: generate the book from the Lean source

## 0. Honest status (fixed, not hidden)

What is committed today under `b/RiemannsHypotese/` is **not** derived from the proof:

| part | today | honest label |
| --- | --- | --- |
| `RiemannsHypotese.pdf` + 4 editions | built by `_adm/makebook.py` | **authored** overview |
| the 8 parts × 5 slots prose | hand-written in `_adm/content.py` | **authored**, not generated |
| the Lean shown | 6 files vendored in `_adm/upstream/` | **real**, but only excerpts |
| the 79,000 lines of `grh-compact` | *not read at all* | missing |

So the PDF is real and it does contain real Lean, but the narrative is a hand-written
summary. Nothing walks the proof. That is the gap this plan closes: **the book must be
machine-generated from the Lean tree**, with hand-editing only where judgement is needed.

## 1. What "actual implementation" means

1. **Ingest** the Lean source tree (do not re-type it).
2. **Index** every file and declaration with its module docstring and docstring.
3. **Narrate** each of the 19 subchapters from that index (real module lists, real
   declaration names, real counts, real docstrings).
4. **Compose** the book (spread + 4 editions + `.md` + poster) from the generated
   description files.
5. **Verify** the claims that can be verified: no `sorry`, exactly three axioms,
   `comparator` acceptance; and that every module named in the book exists.

Everything above must run from one command, locally and in CI.

## 2. Ground truth (measured on `D:\doc\grh-lean\grh-compact`, `src/`)

```
files          794  (.lean)
lines       112,827
declarations 10,360   lemma 7068 · def 1704 · abbrev 647 · instance 656
                      structure 167 · class 96 · theorem 19 · inductive 3
module docs     794   (/-! ... -/ — every single file has one)
docstrings    6,177   (/-- ... -/)
`sorry`           0
Lib  573 files, 77,850 lines, 7,923 declarations
New  219 files, 34,948 lines, 2,428 declarations
```

Every file carries a `/-!` module docstring, so the book can be built from the authors'
own prose rather than invented text. This is the single most important fact for the plan.

## 3. Pipeline

```
grh-compact/src ──▶ ingest ──▶ _adm/generated/
      (Lean)          │           ├── index.json          (machine index, one row per decl)
                      │           ├── parts/part-01.md     (description file, NO+EN)
                      │           └── parts/part-06.md …   (19 subchapters)
                      ▼
               compose ──▶ RiemannsHypotese.md ──▶ layout ──▶ RiemannsHypotese.pdf
                      │                                     └── 4 editions (.md + .pdf)
                      └── verify (sorry / axioms / comparator / module existence)
```

Four stages, four files, each independently runnable:

| stage | file | in → out |
| --- | --- | --- |
| ingest | `_adm/ingest.py` | Lean tree → `_adm/generated/index.json` + `parts/*.md` |
| compose | `_adm/compose.py` | `parts/*.md` + `index.json` → `_adm/generated/book.md` |
| layout | `_adm/makebook.py` | `book.md` → spread `.pdf` (aigap format) |
| verify | `_adm/verify.py` | `.pdf` + `.md` + Lean tree → report (exit ≠ 0 on mismatch) |

`_adm/makebook.py` keeps the aigap layout code that already works (ABook template, two
columns, tier fonts); it loses the hardcoded prose and reads `book.md` instead.

## 4. Source layout to add

```
b/RiemannsHypotese/_adm/
  ingest.py            # NEW  walks the Lean tree
  compose.py           # NEW  parts/*.md -> book.md
  verify.py            # NEW  checks
  makebook.py          # KEEP layout; read book.md, drop content.py
  parts-map.json       # NEW  subchapter -> directories/globs (see §6)
  i18n/no.md           # NEW  Norwegian: slot headings + framing phrases (glossary)
  generated/           # git-ignored build products
    index.json
    parts/part-01..19.md
    book.md
  upstream/            # KEEP vendored excerpts (offline fallback)
```

`content.py` is deleted once `parts/*.md` replaces it. `upstream/` stays: CI has no clone,
and the excerpts are still what the book quotes verbatim.

## 5. Content model — the `.md` files that populate the descriptions

`parts/part-NN.md` is the editable unit. Format is plain Markdown plus a tiny header, so a
human can fix one paragraph without touching code:

```markdown
---
part: 6
no_title: Del VI — Den kritiske stripa
en_title: Part VI — The Critical Strip
dirs: [New/Endgame, New/Data, New/Heights]
---

## concepts
@auto modules            <!-- generated block; recomputed, do not edit -->
@auto counts

<!-- human: -->
NO: Her møtes A, B og C.
EN: Here A, B and C meet.

## intermediate
@auto decl-theorems
@code upstream/src/New/Main.lean#star_inequality
NO: …
EN: …

## deps
@auto imports
```

Directives the composer understands:

| directive | meaning |
| --- | --- |
| `@auto modules` | the real module list for this part, with line counts |
| `@auto counts` | lemma / def / theorem counts from `index.json` |
| `@auto decl-theorems` | `theorem`/`lemma` names **in order**, each with its `/--` docstring |
| `@auto imports` | the part's `import` edges to earlier parts (from parsing `import`) |
| `@code <file>#<decl>` | the verbatim declaration body from the Lean file |
| `NO:` / `EN:` | authored sentences (the only hand-written parts) |

Rule: **names, counts, lists, code and dependencies are always `@auto`** (they cannot lie
about the proof). Only the connective sentences are authored. That is what makes this not
smoke: regenerate and the facts come back from the source.

## 6. Subchapter → source map

From `structure.md`, the 19 subchapters map to directories/globs (`parts-map.json`):

| part | subchapter | sources |
| --- | --- | --- |
| I | Statements.lean / target interface | `src/Statements.lean`, `src/Main.lean`, `Lib/Speed.lean` |
| I | Lib/General baseline types | `src/Lib/General/**` |
| II | arithmetic, primes, multiplicative | `src/Lib/NumberTheory/**`, `src/Lib/{CM,Cyclotomic}` |
| II | Dirichlet characters, bounds | `src/Lib/ClassField/**`, `src/Lib/GaloisRep/**` |
| II | Stepanov / theta-lift arithmetic | `src/New/Curve/**`, `src/New/TwistedHecke/**`, `src/New/Core/**` |
| III | complex analysis, norms | `src/Lib/Analytic/**`, `src/Lib/General/{Cech,Green}**` |
| III | growth/integral estimates | `src/Lib/**` (glob `*Bound*.lean`, `*Integral*.lean`) |
| IV | zeta / L setup | Mathlib + `src/Statements.lean` |
| IV | Euler products, properties | (Mathlib) + `src/Lib/NumberTheory/**` |
| V | continuation of ζ and L | `src/Lib/Analytic/**` |
| V | functional equations | `src/Lib/{Weil,Cohomology}/**` |
| VI | strip / half-plane bounds | `src/New/Heights/**,src/New/Exchange/**` |
| VI | OneSidedBound | `src/New/Endgame/OneSidedCriterion.lean` |
| VI | MainInequality | `src/New/Main.lean` (`star_inequality`) |
| VII | bridge lemmas | `src/New/Endgame/**`, `src/New/Data/**` |
| VII | Main.lean closing proofs | `src/Main.lean` |
| VIII | kernel / nanoda | `_adm/upstream/Challenge.lean`, comparator |
| VIII | comparator + axiom audit | `comparator.json`, `scripts/PrintAxioms.lean` |

The exact globs are data in `parts-map.json`; `ingest.py` resolves them and warns on any
glob that matches nothing (a silent empty part is a bug, not a feature).

## 7. The five analytical slots (per subchapter)

Ordered as the brief states, derived automatically:

1. **Concepts and definitions** — `def`/`structure`/`class`/`abbrev` names + their docstrings.
2. **Supporting lemmas** — `lemma` names + docstrings (count + representative list).
3. **Intermediate theorems** — `theorem` declarations + docstrings.
4. **Main results** — the part's terminus: `statements`/`star_inequality`/`New.grh`/`Main.*`.
5. **Dependencies on earlier chapters** — `import` edges resolved to parts, plus the
   Mathlib-only boundary stated explicitly.

## 8. Bilingual

The Lean is English and stays verbatim in **both** columns (per the brief: do not translate
the proof). Three layers:

* `@auto`/`@code` — verbatim, language-neutral.
* slot headings + framing — `i18n/no.md` (Norwegian) and inline English.
* authored sentences — `NO:`/`EN:` pairs in `parts/*.md`.

A missing `NO:` is a **build warning**, not a silent fallback (no English text masquerading
as Norwegian). Optional machine translation is a hook, never authoritative.

## 9. Verify (`_adm/verify.py`)

Fail the build unless:

* `0` lines contain `sorry` in `src/`;
* the five theorems depend on exactly `{propext, Classical.choice, Quot.sound}` — compared
  against the recorded Lean build receipts under `_adm/verified/` (`axioms.txt`, `meta.json`,
  `comparator.txt`), not the local working tree;
* `comparator.json` lists the five theorem names and the same three axioms;
* every module and declaration named in `generated/book.md` exists in `index.json`;
* every entry in `parts-map.json` produced a `parts/part-NN.md`, and every part's lede and
  slots carry a non-empty `NO:`/`EN:` pair.

The checks are `V1`–`V9`. `verify.py` is **read-only** and has two modes: `--lenient` prints
the full report and always exits 0; `--strict` exits 1 on any `FAIL`. A check whose receipt
file is absent (pre-build checkout) reports `PEND`, not `FAIL`, so the tree is buildable
before Lean has run. `makebook.py` invokes `verify.py --strict` and refuses to build on a
non-zero exit.

## 10. Determinism & CI

* Fix the PDF `/ID` so an unchanged input produces byte-identical output, otherwise every
  CI run commits a diff. Until then, `verify` compares the extracted `.md` (stable) and the
  workflow only commits when the `.md` or a real content field changed.
* Fonts: default OFL (EB Garamond + Carlito renamed via fontTools) so local and CI agree;
  `AIGAP_LOCAL=1` opts into Windows Garamond/Calibri.
* Workflow `build-riemann.yml` (manual `workflow_dispatch` only), in order:
  1. checkout → `pip install pymupdf pillow fonttools`;
  2. clone the Lean source: `git clone --depth 1 https://github.com/lsernau/grh-lean.git /tmp/grh-lean`
     (the Lean project is the `grh-compact/` **subdirectory** — `GRH_SRC=/tmp/grh-lean/grh-compact`);
  3. install `elan`;
  4. add swap on `/mnt/extra-swapfile` (never recreate the runner's active `/swapfile`);
  5. `lake exe cache get` in `GRH_SRC` (non-fatal — the project may not depend on a Mathlib cache);
  6. `python verify_lean.py --run` (writes `_adm/verified/{build,axioms,comparator}.txt` + `meta.json`);
  7. `python3 b/<book>/_adm/makebook.py` (runs `verify.py --strict` first, then builds the PDF);
  8. commit `b/<book>` back to `main` when anything changed (picks up the receipts).
* Lean is **only** built in CI. Locally the pipeline runs `ingest.py → compose.py →
  verify.py --strict → makebook.py`; with no receipts present `V2/V8/V9` report `PEND` and
  the cover carries a "Verifikasjonsrapport mangler" banner instead of claiming a verified build.
* `generated/` is git-ignored; the committed products are the `.pdf`/`.md`/`.jpg`, the
  `parts/*.md` (inputs, because humans edit them), and `_adm/verified/*` (the receipts).

## 11. Milestones & acceptance

| # | milestone | acceptance |
| --- | --- | --- |
| M1 | ingest | `index.json` has ≥10,000 rows; every `.lean` file present; 0 parse errors |
| M2 | parts | 18 `parts/*.md` (one per `parts-map.json` entry); every glob resolved |
| M3 | compose+layout | `book.md` regenerated with real names/counts; spread + 4 editions build |
| M4 | verify | `verify.py` exits 0; deliberately corrupting a name makes it exit ≠ 0 |
| M5 | bilingual | every subchapter has `NO:` and `EN:`; build warns on any missing |
| M6 | CI | one dispatch builds the Lean source, writes the receipts, rebuilds the PDF, and commits them |
| M7 | scale | parts VI–VII list the real `New` modules (Endgame, Data, Heights, …) |

## 12. Risks / non-goals

* **Lean comments and docstrings are not machine-checked.** The narrative is a layer over
  verified code; `verify.py` proves *the code* is real, not that the prose is wise.
* **Not** reproducing 76,000 lines: the book quotes the spine (statements, main inequality,
  closing proofs) and indexes the rest. Full text stays in the repo.
* **Not** a mathematical exposition; it is a system support for reading the proof on a phone.
* Ingestion is regex-based on a stable style (`/-!`, `/--`, `^(theorem|lemma|…)`); if the
  upstream style changes, `ingest.py` warns rather than guessing.
