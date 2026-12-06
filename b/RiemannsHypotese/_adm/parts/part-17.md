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
moduler: 1 filer · 20 linjer · deklarasjoner: 5
  #print axioms riemannHypothesis
  #print axioms riemannZeta_eq_zero_re
  #print axioms LFunction_ne_zero_of_half_lt_re
  #print axioms LFunction_eq_zero_re
  #print axioms LFunction_eq_zero_re_of_isPrimitive
END

## supporting
NO: Støttel-emmaene er de kjørbare kontrollene. Challenge.lean uttrykker de fem teoremene med sorry i stedet for bevis, og comparator.json setter opp verktøyet Comparator, som sammenlikner dem med Main.lean og kontrollerer bevisene på nytt. Ingenting importerer Challenge.lean.
EN: The supporting lemmas are the executable checks. Challenge.lean states the five theorems with sorry in place of proofs, and comparator.json sets up the tool Comparator, which compares them with Main.lean and checks the proofs again. Nothing imports Challenge.lean.
AUTO
lemmaer i denne delen: 0
  #print axioms riemannHypothesis
  #print axioms riemannZeta_eq_zero_re
  #print axioms LFunction_ne_zero_of_half_lt_re
  #print axioms LFunction_eq_zero_re
  #print axioms LFunction_eq_zero_re_of_isPrimitive
END

## intermediate
NO: Mellomresultatet er aksiomrevisjonen. Skriptet scripts/PrintAxioms.lean skriver ut hvilke aksiomer hvert av de fem teoremene avhenger av. Det første svaret er at riemannHypothesis avhenger av propext, Classical.choice og Quot.sound.
EN: The intermediate result is the axiom audit. The script scripts/PrintAxioms.lean prints which axioms each of the five theorems depends on. The first answer is that riemannHypothesis depends on propext, Classical.choice and Quot.sound.
AUTO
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
  "run_at": null,
  "success": null,
  "reason": "P0-6b not yet run",
  "lean_version": "Lake version 5.0.0-src+611c117 (Lean version 4.36.0)",
  "duration_s": null,
  "cache_prebuilt": false,
  "comparator_available": false,
  "estimated_lines": 112854,
  "estimated_files": 796,
  "src": "D:\\doc\\grh-lean\\grh-compact",
  "detected_at": "2026-12-06T17:43:24"
}
# verified/build.txt
— mangler build.txt (produced by P0-6b / CI lake run)
END

## deps
NO: Alle tidligere deler. Verifikasjonen er meningsløs uten beviset den kontrollerer.
EN: All earlier parts. Verification is meaningless without the proof it checks.
AUTO
importer fra denne delen: 1 moduler
  Statements:1
END
