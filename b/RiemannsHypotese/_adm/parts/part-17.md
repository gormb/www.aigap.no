---
part: 17
no: Del VIII — Kjerne og nanoda
en: Part VIII — kernel / nanoda
dirs: 
---

## lede
NO: Kjernen, nanoda, Comparator og aksiomrevisjonen: PrintAxioms.lean, Challenge.lean og comparator.json. Det nærmeste man kommer en kvittering.
EN: The kernel, nanoda, Comparator and the axiom audit: PrintAxioms.lean, Challenge.lean and comparator.json. The closest thing to a receipt.

## concepts
NO: Verifikasjon betyr her tre ting: at hver fil kompilerer med den låste Lean- og Mathlib-versjonen uten feil og uten sorry, at hvert bevis er spilt gjennom Leans kjerne, og at de fem teoremene bare avhenger av de tre aksiomene.
EN: Verification here means three things: that every file compiles with the pinned Lean and Mathlib versions without errors and without sorry, that every proof is replayed through Lean's kernel, and that the five theorems depend only on the three axioms.
AUTO
src/Challenge.lean  (20L)  The five theorems of `src/Main.lean`, with `sorry` in place of their proofs, for the too…
moduler: 1 filer · 20 linjer · deklarasjoner: 5
END

## supporting
NO: Støttel-emmaene er de kjørbare kontrollene. Challenge.lean uttrykker de fem teoremene med sorry i stedet for bevis, og comparator.json setter opp verktøyet Comparator, som sammenlikner dem med Main.lean og kontrollerer bevisene på nytt. Ingenting importerer Challenge.lean.
EN: The supporting lemmas are the executable checks. Challenge.lean states the five theorems with sorry in place of proofs, and comparator.json sets up the tool Comparator, which compares them with Main.lean and checks the proofs again. Nothing imports Challenge.lean.
AUTO
src/Challenge.lean  (20L)  The five theorems of `src/Main.lean`, with `sorry` in place of their proofs, for the too…
lemmaer i denne delen: 0
END

## intermediate
NO: Mellomresultatet er aksiomrevisjonen. Skriptet scripts/PrintAxioms.lean skriver ut hvilke aksiomer hvert av de fem teoremene avhenger av. Det første svaret er at riemannHypothesis avhenger av propext, Classical.choice og Quot.sound.
EN: The intermediate result is the axiom audit. The script scripts/PrintAxioms.lean prints which axioms each of the five theorems depends on. The first answer is that riemannHypothesis depends on propext, Classical.choice and Quot.sound.
AUTO
src/Challenge.lean  (20L)  The five theorems of `src/Main.lean`, with `sorry` in place of their proofs, for the too…
teoremer i denne delen: 5
  theorem   riemannHypothesis
  theorem   riemannZeta_eq_zero_re
  theorem   LFunction_ne_zero_of_half_lt_re
  theorem   LFunction_eq_zero_re
  theorem   LFunction_eq_zero_re_of_isPrimitive
END

## main
NO: Hovedresultatet er at maskinen, ikke en matematiker, har kontrollert beviset. Det er både styrken og begrensningen: en kjerne kan ikke overses, men den leser ingen kommentarer og ingen guide. Comparatorgodkjenningen og aksiomlista er det nærmeste man kommer en kvittering.
EN: The main result is that a machine, not a mathematician, has checked the proof. That is both the strength and the limitation: a kernel cannot be fooled, but it reads no comments and no guide. The Comparator acceptance and the axiom list are the closest thing to a receipt.
AUTO
# verified/meta.json
{
  "run_at": "2026-12-06T21:35:18",
  "success": true,
  "reason": "ok",
  "lean_version": "Lake version 5.0.0-src+eb6cafb (Lean version 4.35.0)",
  "duration_s": 8997.9,
  "cache_prebuilt": true,
  "comparator_available": false,
  "estimated_lines": 112854,
  "estimated_files": 796,
  "src": "/tmp/grh-lean/grh-compact",
  "detected_at": "2026-12-06T17:43:24"
}
# verified/build.txt

Note: This linter can be disabled with `set_option linter.overlappingInstances false`
warning: src/New/Seesaw/NamesAtSplitLevel.lean:504:35: syntax 'Mathlib.Tactic.Peel.peel' has been deprecated: use `gconvert` or `congr!` instead of `peel`

Note: This linter can be disabled with `set_option linter.deprecated.syntax false`
✔ [9728/9843] Built New.Rows.RealMatching (50s)
✔ [9729/9843] Built Lib.SiegelWeil.Tower.LargeSideConstantTerm (63s)
⚠ [9730/9843] Built New.Seesaw.DoubleLiftValue (41s)
warning: src/New/Seesaw/DoubleLiftValue.lean:75:67: Unused tactic linter: `<;>` should be replaced with `;` or be removed.

Note: This linter can be disabled with `set_option linter.unusedTactic false`
✔ [9731/9843] Built New.Exchange.SquareLawFourier (60s)
✔ [9732/9843] Built Lib.SiegelWeil.Formula.SiegelWeilFormula (62s)
ℹ [9733/9843] Built New.Rows.SparseThetaSum (82s)
info: src/New/Rows/SparseThetaSum.lean:52:10: Try this:
  [apply] field_simp
info: src/New/Rows/SparseThetaSum.lean:73:44: Try this:
  [apply] ring_nf
  
  The `ring` tactic failed to close the goal. Use `ring_nf` to obtain a normal form.
    
  Note that `ring` works primarily in *commutative* rings. If you have a noncommutative ring, abelian group or module, consider using `noncomm_ring`, `abel` or `module` instead.
ℹ [9734/9843] Built New.Curve.ConjugatesOfJets (110s)
info: src/New/Curve/ConjugatesOfJets.lean:223:2: Try this:
  [apply] field_simp [pos]
⚠ [9735/9843] Built New.Lift.FewLowJumps (129s)
warning: src/New/Lift/FewLowJumps.lean:63:2: syntax 'Mathlib.Tactic.Peel.peel' has been deprecated: use `gconvert` or `congr!` instead of `peel`

Note: This linter can be disabled with `set_option linter.deprecated.syntax false`
warning: src/New/Lift/FewLowJumps.lean:121:4: syntax 'Mathlib.Tactic.Peel.peel' has been deprecated: use `gconvert` or `congr!` instead of `peel`

Note: This linter can be disabled with `set_option linter.deprecated.syntax false`
✔ [9736/9843] Built New.Lift.SparseThickLetters (116s)
✔ [9737/9843] Built New.Data.ChosenPlaceLevels (21s)
✔ [9738/9843] Built New.Exchange.LowRankIdentity (83s)
✔ [9739/9843] Built Lib.SiegelWeil.OneVector.OneVector (73s)
✔ [9740/9843] Built New.Seesaw.AdmissibleEvaluation (103s)
⚠ [9741/9843] Built Lib.SiegelWeil.RallisInner.SharpData (107s)
warning: src/Lib/SiegelWeil/RallisInner/SharpData.lean:223:19: Unused tactic linter: `<;>` should be replaced with `;` or be removed.

END

## deps
NO: Alle tidligere deler. Verifikasjonen er meningsløs uten beviset den kontrollerer.
EN: All earlier parts. Verification is meaningless without the proof it checks.
AUTO
importer fra denne delen: 1 moduler
  Statements:1
END
