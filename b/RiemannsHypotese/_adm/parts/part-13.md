---
part: 13
no: Del VI — OneSidedBound (ensidig kriterium)
en: Part VI — OneSidedBound
dirs: src/New/Endgame/OneSidedCriterion.lean
---

## lede
NO: Halvplans- og stripeestimater, feilleddet primeError, de tre teoremene A, B og C, og ulikheten (⋆) — hjertet av beviset.
EN: Half-plane and strip estimates, the error term primeError, the three theorems A, B and C, and the inequality (⋆) — the heart of the proof.

## concepts
NO: Underdelen er én fil (99 linjer, 3 deklarasjoner) uten egne definisjoner i @auto; kriteriet uttrykkes gjennom lemmaene, ikke gjennom nye grunnbegreper.
EN: The subchapter is a single file (99 lines, 3 declarations) with no definitions of its own in @auto; the criterion is expressed through its lemmas, not through new base notions.
AUTO
moduler: 1 filer · 99 linjer · deklarasjoner: 3
END

## supporting
NO: Støttel-emmaene er de tre lemmaene her: entireL_ne_zero_of_primeError_le (det ensidige kriteriet), IsPolar.eventually_moment_le og IsPolar.exists_window_sub_mul_le.
EN: The supporting lemmas are the three lemmas here: entireL_ne_zero_of_primeError_le (the one-sided criterion), IsPolar.eventually_moment_le and IsPolar.exists_window_sub_mul_le.
AUTO
lemmaer i denne delen: 3
  lemma     entireL_ne_zero_of_primeError_le  — One-sided criterion: let β > 1/2 and a be a unit mod M such that every prime d ≡ a is ≡ …
  lemma     IsPolar.eventually_moment_le  — For polar E, all R > 3 close to 3 and then all large t: |E(v)| ≤ t e^v for v ≥ 0, and fo…
  lemma     IsPolar.exists_window_sub_mul_le  — If E and E' are polar (`IsPolar`), then for all large t and every X in [0, e^t] there is…
END

## intermediate
NO: Ingen egne teoremer (0 teoremer). Kriteriet er formulert som et lemma og brukes direkte av hovedulikheten i neste underdel.
EN: No theorems of its own (0 theorems). The criterion is stated as a lemma and used directly by the main inequality in the next subchapter.
AUTO
teoremer i denne delen: 0
END

## main
NO: Hovedresultatet er lemmaet entireL_ne_zero_of_primeError_le: hvis feilleddet er lite nok, forsvinner ikke L-funksjonen — det ensidige kriteriet som hovedulikheten bygger på.
EN: The main result is the lemma entireL_ne_zero_of_primeError_le: if the error term is small enough, the L-function does not vanish — the one-sided criterion the main inequality rests on.
AUTO
END

## deps
NO: Bare to moduler: én i Lib og én i New. Kriteriet bygger på analysen fra Del III og fortsettelsen fra Del V.
EN: Only two modules: one in Lib and one in New. The criterion builds on the analysis of Part III and the continuation of Part V.
AUTO
importer fra denne delen: 2 moduler
  Lib:1
  New:1
END
