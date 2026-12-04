#Riemann structure

# Riemann Structure

76,000-line condensed Lean formalization organization (50 lines per page estimate = 1,520 pages), mapped across `Part I` through `Part VIII` with subchapters grounded in the `src/Lib`, `src/New`, `Statements.lean`, `Main.lean`, and verification layout.

| main chapter | sub chapter | lines (est) | pages (est) |
| :--- | :--- | ---: | ---: |
| **Part I — Foundations** | `Statements.lean` and Mathlib `RiemannHypothesis` target interface | 1,200 | 24 |
| **Part I — Foundations** | `Lib/Speed.lean` (`simp` rules, instance priorities) and baseline types | 1,800 | 36 |
| **Part II — Number Theory** | `src/Lib` elementary arithmetic, primes, and multiplicative functions | 3,500 | 70 |
| **Part II — Number Theory** | Dirichlet characters and arithmetic/character bounds | 3,500 | 70 |
| **Part II — Number Theory** | Stepanov-style integer / theta-lift arithmetic background lemmas | 4,000 | 80 |
| **Part III — Analysis** | `src/Lib` complex analysis, norms, and bounds missing from Mathlib | 4,500 | 90 |
| **Part III — Analysis** | Analytic/integral/growth estimates supporting the proof | 4,500 | 90 |
| **Part IV — The Riemann Zeta Function** | Zeta series, convergence regions, and Dirichlet $L$-function setup | 3,000 | 60 |
| **Part IV — The Riemann Zeta Function** | Euler products, character $L$-functions, and core properties | 2,500 | 50 |
| **Part V — Analytic Continuation** | Meromorphic / analytic continuation of $\zeta(s)$ and $L(\chi, s)$ | 3,500 | 70 |
| **Part V — Analytic Continuation** | Functional equations and symmetry relations | 2,500 | 50 |
| **Part VI — The Critical Strip** | Critical strip / half-plane bounds and error/bound estimates | 6,000 | 120 |
| **Part VI — The Critical Strip** | `src/New/Reduction/OneSidedBound.lean` | 6,000 | 120 |
| **Part VI — The Critical Strip** | `src/New/Reduction/MainInequality.lean` | 8,500 | 170 |
| **Part VII — The Main Theorem** | Bridge lemmas connecting `src/New` reduction to strip/half-plane claims | 7,000 | 140 |
| **Part VII — The Main Theorem** | `src/Main.lean` closing proofs for `riemannHypothesis` and GRH theorems | 7,000 | 140 |
| **Part VIII — Verification** | Kernel and `nanoda` proof-term checking | 1,700 | 34 |
| **Part VIII — Verification** | `comparator` statement check and standard-axiom audit (`propext`, `Classical.choice`, `Quot.sound`) | 1,800 | 36 |
| **Total** | **All main chapters and subchapters (76K compact proof)** | **76,000** | **1,520** |

## Per-Chapter Analytical Slots

For each subchapter during reading/organization:

1. **Concepts and definitions**
2. **Supporting lemmas**
3. **Intermediate theorems**
4. **Main results**
5. **Dependencies on earlier chapters**