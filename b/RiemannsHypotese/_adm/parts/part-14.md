---
part: 14
no: Del VI — MainInequality (hovedulikheten)
en: Part VI — MainInequality
dirs: src/New/Main.lean
---

## lede
NO: 
EN: 

## concepts
NO: 
EN: 
AUTO
moduler: 1 filer · 204 linjer · deklarasjoner: 5
END

## supporting
NO: 
EN: 
AUTO
lemmaer i denne delen: 5
  lemma     star_inequality  — The main inequality for admissible data D: m·rem ≤ (log b)²·𝓑, where rem is the remainde…
  lemma     eventually_primeError_le_rpow  — One-sided bound: for parameters N₀, d as in `Parameters` and 0 < ε < 1/100, the remainde…
  lemma     New.grh  — The generalised Riemann hypothesis for Dirichlet L-functions, in half-plane form: for ev…
  lemma     New.zeros_on_line  — Assume h: no Dirichlet L-function vanishes in Re s > 1/2 (the pole at s = 1 excepted). T…
  lemma     New.zeta_zeros_on_line  — Assume h: no Dirichlet L-function vanishes in Re s > 1/2 (the pole at s = 1 excepted). T…
END

## intermediate
NO: 
EN: 
AUTO
teoremer i denne delen: 0
END

## main
NO: 
EN: 
AUTO
# src/New/Main.lean
lemma star_inequality {P} {D : Data P} : D.m * D.remainder ≤ D.logB ^ 2 * D.budget :=
# src/New/Main.lean
lemma eventually_primeError_le_rpow (P : Parameters) {ε : ℝ} (h : 0 < ε / 6 ∧ ε < 1 / 100) :
    ∀ᶠ x in atTop, primeError P.d P.N₀ x ≤ x ^ (8 * ε + 2⁻¹ - 1) := by
END

## deps
NO: 
EN: 
AUTO
importer fra denne delen: 3 moduler
  New:2
  Statements:1
END
