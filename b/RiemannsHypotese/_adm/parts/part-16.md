---
part: 16
no: Del VII - Avsluttende bevis i Main.lean
en: Part VII - Main.lean closing proofs
dirs: src/Main.lean
---

## lede
NO: Brolemmaene fra New til Statements, de fem teoremene i Main.lean, og New.grh. Reduksjonen er gjort i New; Main.lean er bare oversettelsen.
EN: The bridge lemmas from New to Statements, the five theorems of Main.lean, and New.grh. The reduction is done in New; Main.lean is only the translation.

## concepts
NO: Underdelen er én fil (13 linjer, 5 deklarasjoner): de fem teoremene, uten egne definisjoner i @auto. Kommentaren øverst i New/Main.lean lister inngangene, hva som kansellerer, skalaene og feilleddene.
EN: The subchapter is a single file (13 lines, 5 declarations): the five theorems, with no definitions of its own in @auto. The comment at the top of New/Main.lean lists the inputs, what cancels, the scales and the errors.
AUTO
moduler: 1 filer · 13 linjer · deklarasjoner: 5
END

## supporting
NO: Ingen egne støttel-emmaer i @auto (0 lemmaer) — denne underdelen er slutten, ikke en samling hjelperesultater.
EN: No supporting lemmas of its own in @auto (0 lemmas) — this subchapter is the end, not a collection of auxiliary results.
AUTO
lemmaer i denne delen: 0
END

## intermediate
NO: De fem mellomliggende resultatene er teoremene selv: riemannHypothesis, riemannZeta_eq_zero_re, LFunction_ne_zero_of_half_lt_re, LFunction_eq_zero_re og LFunction_eq_zero_re_of_isPrimitive.
EN: The five intermediate results are the theorems themselves: riemannHypothesis, riemannZeta_eq_zero_re, LFunction_ne_zero_of_half_lt_re, LFunction_eq_zero_re and LFunction_eq_zero_re_of_isPrimitive.
AUTO
teoremer i denne delen: 5
  theorem   riemannHypothesis
  theorem   riemannZeta_eq_zero_re
  theorem   LFunction_ne_zero_of_half_lt_re
  theorem   LFunction_eq_zero_re
  theorem   LFunction_eq_zero_re_of_isPrimitive
END

## main
NO: Hovedresultatet er de siterte utdragene: New.grh og Main.lean, der de fem teoremene avsluttes mot de konkrete utsagnene. Alle moduler og alle karakterer dekkes, primitive eller ikke.
EN: The main result is the quoted excerpts: New.grh and Main.lean, where the five theorems close against the concrete statements. All moduli and all characters are covered, primitive or not.
AUTO
# src/New/Main.lean
lemma New.grh : DirichletLNonvanishingRightOfHalf := fun q _ χ ρ hρ pole zero ↦ by
# src/Main.lean
import New.Main
-- The proof is Levent Alpöge's, with Claude.

theorem riemannHypothesis : RiemannHypothesis := New.zeta_zeros_on_line New.grh

theorem riemannZeta_eq_zero_re : RiemannZetaZerosOnLine := riemannHypothesis

theorem LFunction_ne_zero_of_half_lt_re : DirichletLNonvanishingRightOfHalf := New.grh

theorem LFunction_eq_zero_re : DirichletLZerosOnLine := New.zeros_on_line New.grh

theorem LFunction_eq_zero_re_of_isPrimitive : PrimitiveDirichletLZerosOnLine :=
  fun N _ χ _ ↦ LFunction_eq_zero_re N χ
END

## deps
NO: Del I til VI, særlig hovedulikheten (⋆) fra Del VI. Én avhengighet, i New.
EN: Parts I to VI, in particular the main inequality (⋆) from Part VI. One dependency, in New.
AUTO
importer fra denne delen: 1 moduler
  New:1
END
