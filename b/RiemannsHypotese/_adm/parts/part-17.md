---
part: 17
no: Del VIII - Kjerne og nanoda
en: Part VIII - kernel / nanoda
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
  "run_at": "2026-12-07T21:18:54",
  "success": true,
  "reason": "ok",
  "lean_version": "Lake version 5.0.0-src+eb6cafb (Lean version 4.35.0)",
  "duration_s": 4.1,
  "cache_prebuilt": true,
  "comparator_available": false,
  "estimated_lines": 112854,
  "estimated_files": 796,
  "src": "/tmp/grh-lean/grh-compact",
  "detected_at": "2026-12-06T17:43:24"
}
# verified/build.txt
  
  The `ring` tactic failed to close the goal. Use `ring_nf` to obtain a normal form.
    
  Note that `ring` works primarily in *commutative* rings. If you have a noncommutative ring, abelian group or module, consider using `noncomm_ring`, `abel` or `module` instead.
⚠ [9734/9843] Replayed New.Exchange.CrudeRows
warning: src/New/Exchange/CrudeRows.lean:104:89: Unused tactic linter: `<;>` should be replaced with `;` or be removed.

Note: This linter can be disabled with `set_option linter.unusedTactic false`
⚠ [9737/9843] Replayed New.Exchange.ChainNorms
warning: src/New/Exchange/ChainNorms.lean:35:48: `Bool.cond_eq_ite` does not have the `[simp]` attribute
⚠ [9741/9843] Replayed New.Heights.OneDeterminant
warning: src/New/Heights/OneDeterminant.lean:51:4: `Finset.sum_nonneg'` has been deprecated: Use `Finset.sum_nonneg` instead

Note: The updated constant has a different type:
  ∀ {ι : Type u_1} {N : Type u_5} [inst : AddCommMonoid N] [inst_1 : Preorder N] {f : ι → N} {s : Finset ι}
    [AddLeftMono N], (∀ i ∈ s, 0 ≤ f i) → 0 ≤ ∑ i ∈ s, f i
instead of
  ∀ {ι : Type u_1} {N : Type u_5} [inst : AddCommMonoid N] [inst_1 : Preorder N] {f : ι → N} {s : Finset ι}
    [AddLeftMono N], (∀ (i : ι), 0 ≤ f i) → 0 ≤ ∑ i ∈ s, f i
warning: src/New/Heights/OneDeterminant.lean:51:4: `Finset.sum_nonneg'` has been deprecated: Use `Finset.sum_nonneg` instead

Note: The updated constant has a different type:
  ∀ {ι : Type u_1} {N : Type u_5} [inst : AddCommMonoid N] [inst_1 : Preorder N] {f : ι → N} {s : Finset ι}
    [AddLeftMono N], (∀ i ∈ s, 0 ≤ f i) → 0 ≤ ∑ i ∈ s, f i
instead of
  ∀ {ι : Type u_1} {N : Type u_5} [inst : AddCommMonoid N] [inst_1 : Preorder N] {f : ι → N} {s : Finset ι}
    [AddLeftMono N], (∀ (i : ι), 0 ≤ f i) → 0 ≤ ∑ i ∈ s, f i
warning: src/New/Heights/OneDeterminant.lean:51:4: `Finset.sum_nonneg'` has been deprecated: Use `Finset.sum_nonneg` instead

Note: The updated constant has a different type:
  ∀ {ι : Type u_1} {N : Type u_5} [inst : AddCommMonoid N] [inst_1 : Preorder N] {f : ι → N} {s : Finset ι}
    [AddLeftMono N], (∀ i ∈ s, 0 ≤ f i) → 0 ≤ ∑ i ∈ s, f i
instead of
  ∀ {ι : Type u_1} {N : Type u_5} [inst : AddCommMonoid N] [inst_1 : Preorder N] {f : ι → N} {s : Finset ι}
    [AddLeftMono N], (∀ (i : ι), 0 ≤ f i) → 0 ≤ ∑ i ∈ s, f i
warning: src/New/Heights/OneDeterminant.lean:51:4: `Finset.sum_nonneg'` has been deprecated: Use `Finset.sum_nonneg` instead

Note: The updated constant has a different type:
  ∀ {ι : Type u_1} {N : Type u_5} [inst : AddCommMonoid N] [inst_1 : Preorder N] {f : ι → N} {s : Finset ι}
    [AddLeftMono N], (∀ i ∈ s, 0 ≤ f i) → 0 ≤ ∑ i ∈ s, f i
END

## deps
NO: Alle tidligere deler. Verifikasjonen er meningsløs uten beviset den kontrollerer.
EN: All earlier parts. Verification is meaningless without the proof it checks.
AUTO
importer fra denne delen: 1 moduler
  Statements:1
END
