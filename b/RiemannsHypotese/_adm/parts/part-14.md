---
part: 14
no: Del VI — MainInequality (hovedulikheten)
en: Part VI — MainInequality
dirs: src/New/Main.lean
---

## lede
NO: Halvplans- og stripeestimater, feilleddet primeError, de tre teoremene A, B og C, og ulikheten (⋆) — hjertet av beviset.
EN: Half-plane and strip estimates, the error term primeError, the three theorems A, B and C, and the inequality (⋆) — the heart of the proof.

## concepts
NO: Den kritiske stripa er området 0 < Re s < 1. Inne i den ligger de ikke-trivielle nullene, og de trivielle nullene ligger utenfor. Feilleddet primeError måler hvor langt den vektede tellingen av primtall avviker fra det forventede.
EN: The critical strip is the region 0 < Re s < 1. The non-trivial zeros lie inside it, the trivial ones outside. The error term primeError measures how far the weighted count of primes deviates from its expected value.
AUTO
moduler: 1 filer · 204 linjer · deklarasjoner: 5
END

## supporting
NO: Støttel-emmaene er stripe- og halvplansavgrensninger og estimater for feilleddet. Dataene er gjort tilgjengelige for hver stor x gjennom Data/DataExist, og skalaene er fastsatt slik at feilleddet kan kontrolleres.
EN: The supporting lemmas are strip and half-plane bounds and estimates for the error term. The data are made available at every large x through Data/DataExist, and the scales are fixed so that the error term can be controlled.
AUTO
lemmaer i denne delen: 5
  lemma     star_inequality  — The main inequality for admissible data D: m·rem ≤ (log b)²·𝓑, where rem is the remainde…
  lemma     eventually_primeError_le_rpow  — One-sided bound: for parameters N₀, d as in `Parameters` and 0 < ε < 1/100, the remainde…
  lemma     New.grh  — The generalised Riemann hypothesis for Dirichlet L-functions, in half-plane form: for ev…
  lemma     New.zeros_on_line  — Assume h: no Dirichlet L-function vanishes in Re s > 1/2 (the pole at s = 1 excepted). T…
  lemma     New.zeta_zeros_on_line  — Assume h: no Dirichlet L-function vanishes in Re s > 1/2 (the pole at s = 1 excepted). T…
END

## intermediate
NO: Mellomresultatene er de tre hovedteoremene A, B og C: korte former, nok former og integrale former. A og B er korte former i Endgame/ShortAndEnough, C er de lange integrale formene i Endgame/LongForms. Kort og lang viser til normene og kovolumet til theta-løftene.
EN: The intermediate results are the three main theorems A, B and C: short forms, enough forms, and integral forms. A and B are short forms in Endgame/ShortAndEnough, C is the long integral forms in Endgame/LongForms. Short and long refer to the norms and the covolume of the theta lifts.
AUTO
teoremer i denne delen: 0
END

## main
NO: Hovedresultatet er ulikheten (⋆), star_inequality, som kombinerer A, B og C, og den ensidige grensen eventually_primeError_le_rpow: for 0 < ε < 1/100 er feilleddet høyst x^(8ε − 1/2) for alle store x. Det er her halvplanet Re s > 1/2 vinnes.
EN: The main result is the inequality (⋆), star_inequality, which combines A, B and C, and the one-sided bound eventually_primeError_le_rpow: for 0 < ε < 1/100 the error term is at most x^(8ε − 1/2) for all large x. This is where the half-plane Re s > 1/2 is won.
AUTO
# src/New/Main.lean
lemma star_inequality {P} {D : Data P} : D.m * D.remainder ≤ D.logB ^ 2 * D.budget :=
# src/New/Main.lean
lemma eventually_primeError_le_rpow (P : Parameters) {ε : ℝ} (h : 0 < ε / 6 ∧ ε < 1 / 100) :
    ∀ᶠ x in atTop, primeError P.d P.N₀ x ≤ x ^ (8 * ε + 2⁻¹ - 1) := by
END

## deps
NO: Del I til V. De tre teoremene bygger på definisjonene i Del I, tallteorien i Del II, analysen i Del III og fortsettelsen i Del IV og V.
EN: Parts I to V. The three theorems build on the definitions of Part I, the number theory of Part II, the analysis of Part III and the continuation of Parts IV and V.
AUTO
importer fra denne delen: 3 moduler
  New:2
  Statements:1
END
