# Riemann structure

The 19 subchapters that carry the RiemannsHypotese book, one `###` per subchapter,
followed by the map to the Lean sources (plan.md §6).

### 1 · Part I - Statements.lean / target interface
### 2 · Part I - Lib/General baseline types
### 3 · Part II - arithmetic, primes, multiplicative
### 4 · Part II - Dirichlet characters, bounds
### 5 · Part II - Stepanov / theta-lift arithmetic
### 6 · Part III - complex analysis, norms
### 7 · Part III - growth/integral estimates
### 8 · Part IV - zeta / L setup
### 9 · Part IV - Euler products, properties
### 10 · Part V - continuation of ζ and L
### 11 · Part V - functional equations
### 12 · Part VI - strip / half-plane bounds
### 13 · Part VI - OneSidedBound
### 14 · Part VI - MainInequality
### 15 · Part VII - bridge lemmas
### 16 · Part VII - Main.lean closing proofs
### 17 · Part VIII - kernel / nanoda
### 18 · Part VIII - comparator + axiom audit
### 19 · Part VIII - limits of verification

## Subchapter → source map (plan.md §6)

| part | subchapter | sources (globs) | goal |
| --- | --- | --- | --- |
| I | Statements.lean / target interface | `src/Statements.lean`, `src/Main.lean`, `Lib/Speed.lean` | Fix the four statements, the notation, and the Mathlib target interface. |
| I | Lib/General baseline types | `src/Lib/General/**` | Baseline types and the `simp`/instance plumbing shared by later parts. |
| II | arithmetic, primes, multiplicative | `src/Lib/NumberTheory/**`, `src/Lib/{CM,Cyclotomic}` | Elementary arithmetic, primes, and multiplicative functions. |
| II | Dirichlet characters, bounds | `src/Lib/ClassField/**`, `src/Lib/GaloisRep/**` | Dirichlet characters and their arithmetic/character bounds. |
| II | Stepanov / theta-lift arithmetic | `src/New/Curve/**`, `src/New/TwistedHecke/**`, `src/New/Core/**` | Stepanov-style and theta-lift arithmetic background lemmas. |
| III | complex analysis, norms | `src/Lib/Analytic/**`, `src/Lib/General/{Cech,Green}**` | Complex analysis, norms, and bounds missing from Mathlib. |
| III | growth/integral estimates | `src/Lib/**` (glob `*Bound*.lean`, `*Integral*.lean`) | Analytic / integral / growth estimates supporting the proof. |
| IV | zeta / L setup | Mathlib + `src/Statements.lean` | Zeta series, convergence regions, and Dirichlet L-function setup. |
| IV | Euler products, properties | (Mathlib) + `src/Lib/NumberTheory/**` | Euler products, character L-functions, and core properties. |
| V | continuation of ζ and L | `src/Lib/Analytic/**` | Meromorphic / analytic continuation of ζ(s) and L(χ, s). |
| V | functional equations | `src/Lib/{Weil,Cohomology}/**` | Functional equations and symmetry relations. |
| VI | strip / half-plane bounds | `src/New/Heights/**,src/New/Exchange/**` | Critical-strip / half-plane bounds and error estimates. |
| VI | OneSidedBound | `src/New/Endgame/OneSidedCriterion.lean` | The one-sided criterion feeding the main inequality. |
| VI | MainInequality | `src/New/Main.lean` (`star_inequality`) | The main inequality, `star_inequality`. |
| VII | bridge lemmas | `src/New/Endgame/**`, `src/New/Data/**` | Bridge lemmas from the New reduction to the strip/half-plane claims. |
| VII | Main.lean closing proofs | `src/Main.lean` | Closing proofs of `riemannHypothesis` and the GRH theorems. |
| VIII | kernel / nanoda | `_adm/upstream/Challenge.lean`, comparator, `_adm/verified/{meta.json,build.txt}` | Kernel and nanoda proof-term checking; the recorded build receipt (`meta.json`, `build.txt`). |
| VIII | comparator + axiom audit | `comparator.json`, `scripts/PrintAxioms.lean`, `_adm/verified/{axioms.txt,comparator.txt}` | Comparator statement check and standard-axiom audit (`propext`, `Classical.choice`, `Quot.sound`); the recorded audit receipt. |
| VIII | limits of verification | `Challenge.lean`, `comparator.json`, `scripts/PrintAxioms.lean`, `_adm/verified/{meta.json,axioms.txt,comparator.txt}` | What the kernel does not establish: kernel blindness, incompleteness, and surveyability. |