---
part: 16
no: Del VII — Avsluttende bevis i Main.lean
en: Part VII — Main.lean closing proofs
dirs: src/Main.lean
---

## lede
NO: 
EN: 

## concepts
NO: 
EN: 
AUTO
moduler: 1 filer · 13 linjer · deklarasjoner: 5
END

## supporting
NO: 
EN: 
AUTO
lemmaer i denne delen: 0
END

## intermediate
NO: 
EN: 
AUTO
teoremer i denne delen: 5
  theorem   riemannHypothesis
  theorem   riemannZeta_eq_zero_re
  theorem   LFunction_ne_zero_of_half_lt_re
  theorem   LFunction_eq_zero_re
  theorem   LFunction_eq_zero_re_of_isPrimitive
END

## main
NO: 
EN: 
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
NO: 
EN: 
AUTO
importer fra denne delen: 1 moduler
  New:1
END
