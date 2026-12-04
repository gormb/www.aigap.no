---
part: 16
no: Del VII — Avsluttende bevis i Main.lean
en: Part VII — Main.lean closing proofs
dirs: src/Main.lean
---

## lede
NO: Brolemmaene fra New til Statements, de fem teoremene i Main.lean, og New.grh. Reduksjonen er gjort i New; Main.lean er bare oversettelsen.
EN: The bridge lemmas from New to Statements, the five theorems of Main.lean, and New.grh. The reduction is done in New; Main.lean is only the translation.

## concepts
NO: Brolemmaene knytter reduksjonen i New til de konkrete utsagnene i Statements: at L ikke er null for Re s > 1/2, og at nullene i stripa ligger på linja Re s = 1/2. Kommentaren øverst i New/Main.lean lister inngangene, hva som kansellerer, skalaene og feilleddene.
EN: The bridge lemmas connect the reduction in New to the concrete statements of Statements: that L is non-zero for Re s > 1/2, and that the zeros in the strip lie on the line Re s = 1/2. The comment at the top of New/Main.lean lists the inputs, what cancels, the scales and the errors.
AUTO
moduler: 1 filer · 13 linjer · deklarasjoner: 5
END

## supporting
NO: Støttel-emmaene er de siste hjelperesultatene rundt New.grh og omformingene av karakterer og moduler som gjør at det generelle tilfellet kan leses av halvplansutsagnet.
EN: The supporting lemmas are the last auxiliary results around New.grh and the transformations of characters and moduli that let the general case be read off the half-plane statement.
AUTO
lemmaer i denne delen: 0
END

## intermediate
NO: Mellomresultatene er New.grh, som sier at ingen Dirichlet-L-funksjon forsvinner for Re s > 1/2, med polen s = 1 for den prinsipale karakteren unntatt, samt New.zeros_on_line og New.zeta_zeros_on_line som utleder stripteoremene fra det.
EN: The intermediate results are New.grh, which says that no Dirichlet L-function vanishes for Re s > 1/2, with the pole s = 1 of the principal character excepted, plus New.zeros_on_line and New.zeta_zeros_on_line which derive the strip theorems from it.
AUTO
teoremer i denne delen: 5
  theorem   riemannHypothesis
  theorem   riemannZeta_eq_zero_re
  theorem   LFunction_ne_zero_of_half_lt_re
  theorem   LFunction_eq_zero_re
  theorem   LFunction_eq_zero_re_of_isPrimitive
END

## main
NO: Hovedresultatet er de fem teoremene i Main.lean: riemannHypothesis, riemannZeta_eq_zero_re, LFunction_ne_zero_of_half_lt_re, LFunction_eq_zero_re og LFunction_eq_zero_re_of_isPrimitive. Alle moduler og alle karakterer dekkes, primitive eller ikke.
EN: The main result is the five theorems of Main.lean: riemannHypothesis, riemannZeta_eq_zero_re, LFunction_ne_zero_of_half_lt_re, LFunction_eq_zero_re and LFunction_eq_zero_re_of_isPrimitive. All moduli and all characters are covered, primitive or not.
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
NO: Del I til VI, og særlig ulikheten (⋆) fra Del VI.
EN: Parts I to VI, and in particular the inequality (⋆) from Part VI.
AUTO
importer fra denne delen: 1 moduler
  New:1
END
