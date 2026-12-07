---
part: 14
no: Del VI - MainInequality (hovedulikheten)
en: Part VI - MainInequality
dirs: src/New/Main.lean
---

## lede
NO: Halvplans- og stripeestimater, feilleddet primeError, de tre teoremene A, B og C, og ulikheten (⋆), som er kjernen i beviset.
EN: Half-plane and strip estimates, the error term primeError, the three theorems A, B and C, and the inequality (⋆), which is the heart of the proof.

## concepts
NO: Underdelen er én fil (204 linjer, 5 deklarasjoner) uten egne definisjoner i @auto; innholdet er ulikhetene, ikke nye grunnbegreper.
EN: The subchapter is a single file (204 lines, 5 declarations) with no definitions of its own in @auto; the content is the inequalities, not new base notions.
AUTO
src/New/Main.lean  (204L)  The inequality (⋆), an upper bound for weighted non-split primes. For admissible data wi…
moduler: 1 filer · 204 linjer · deklarasjoner: 5
END

## supporting
NO: Støttel-emmaene er fem lemmaer, blant dem star_inequality selv, den ensidige grensen eventually_primeError_le_rpow og New.grh.
EN: The supporting lemmas are five lemmas, among them star_inequality itself, the one-sided bound eventually_primeError_le_rpow and New.grh.
AUTO
src/New/Main.lean  (204L)  The inequality (⋆), an upper bound for weighted non-split primes. For admissible data wi…
lemmaer i denne delen: 5
  lemma     star_inequality  - The main inequality for admissible data D: m·rem ≤ (log b)²·𝓑, where rem is the remainde…
  lemma     eventually_primeError_le_rpow  - One-sided bound: for parameters N₀, d as in `Parameters` and 0 < ε < 1/100, the remainde…
  lemma     New.grh  - The generalised Riemann hypothesis for Dirichlet L-functions, in half-plane form: for ev…
  lemma     New.zeros_on_line  - Assume h: no Dirichlet L-function vanishes in Re s > 1/2 (the pole at s = 1 excepted). T…
  lemma     New.zeta_zeros_on_line  - Assume h: no Dirichlet L-function vanishes in Re s > 1/2 (the pole at s = 1 excepted). T…
END

## intermediate
NO: Ingen egne teoremer (0 teoremer): hovedulikheten står som et lemma, ikke som et teorem.
EN: No theorems of its own (0 theorems): the main inequality stands as a lemma, not a theorem.
AUTO
src/New/Main.lean  (204L)  The inequality (⋆), an upper bound for weighted non-split primes. For admissible data wi…
teoremer i denne delen: 0
END

## main
NO: Hovedresultatet er de siterte utdragene: star_inequality, ulikheten D.m * D.remainder ≤ D.logB ^ 2 * D.budget for tillatte data D, og den ensidige grensen eventually_primeError_le_rpow.
EN: The main result is the quoted excerpts: star_inequality, the inequality D.m * D.remainder ≤ D.logB ^ 2 * D.budget for admissible data D, and the one-sided bound eventually_primeError_le_rpow.
AUTO
# src/New/Main.lean
lemma star_inequality {P} {D : Data P} : D.m * D.remainder ≤ D.logB ^ 2 * D.budget :=
# src/New/Main.lean
lemma eventually_primeError_le_rpow (P : Parameters) {ε : ℝ} (h : 0 < ε / 6 ∧ ε < 1 / 100) :
    ∀ᶠ x in atTop, primeError P.d P.N₀ x ≤ x ^ (8 * ε + 2⁻¹ - 1) := by
END

## deps
NO: Del I til V. Tre avhengigheter: to moduler i New og én i Statements.
EN: Parts I to V. Three dependencies: two modules in New and one in Statements.
AUTO
importer fra denne delen: 3 moduler
  New:2
  Statements:1
END
