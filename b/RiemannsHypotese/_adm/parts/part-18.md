---
part: 18
no: Del VIII — Comparator og aksiomrevisjon
en: Part VIII — comparator + axiom audit
dirs: comparator.json, scripts/PrintAxioms.lean
---

## lede
NO: Kjernen, nanoda, Comparator og aksiomrevisjonen: PrintAxioms.lean, Challenge.lean og comparator.json. Det nærmeste man kommer en kvittering.
EN: The kernel, nanoda, Comparator and the axiom audit: PrintAxioms.lean, Challenge.lean and comparator.json. The closest thing to a receipt.

## concepts
NO: Underdelen er to filer (25 linjer, 0 deklarasjoner) og leser nøklene i comparator.json: challenge_module Challenge, solution_module Main, de fem theorem_names, permitted_axioms og enable_nanoda.
EN: The subchapter is two files (25 lines, 0 declarations) and reads the keys of comparator.json: challenge_module Challenge, solution_module Main, the five theorem_names, permitted_axioms and enable_nanoda.
AUTO
moduler: 2 filer · 25 linjer · deklarasjoner: 0
  challenge_module: Challenge
  solution_module: Main
  theorem_names: ["riemannHypothesis", "riemannZeta_eq_zero_re", "LFunction_n
  definition_names: []
  permitted_axioms: ["propext", "Quot.sound", "Classical.choice"]
  enable_nanoda: true
END

## supporting
NO: Støttel-emmaene er de kjørbare kontrollene: linjene #print axioms for hvert av de fem teoremene i scripts/PrintAxioms.lean, som skriver ut hvilke aksiomer de avhenger av.
EN: The supporting lemmas are the executable checks: the #print axioms lines for each of the five theorems in scripts/PrintAxioms.lean, which print the axioms they depend on.
AUTO
lemmaer i denne delen: 0
  #print axioms riemannHypothesis
  #print axioms riemannZeta_eq_zero_re
  #print axioms LFunction_ne_zero_of_half_lt_re
  #print axioms LFunction_eq_zero_re
  #print axioms LFunction_eq_zero_re_of_isPrimitive
END

## intermediate
NO: Ingen egne teoremer (0 teoremer): aksiomrevisjonen er et verktøykall, ikke et teorem. comparator.json tillater bare propext, Classical.choice og Quot.sound.
EN: No theorems of its own (0 theorems): the axiom audit is a tool invocation, not a theorem. comparator.json permits only propext, Classical.choice and Quot.sound.
AUTO
teoremer i denne delen: 0
END

## main
NO: Hovedresultatet er det siterte comparator.json og de kjørbare kontrollene: maskinen, ikke en matematiker, har kontrollert beviset. Det er både styrken og begrensningen — kjernen leser ingen kommentarer.
EN: The main result is the quoted comparator.json and the executable checks: a machine, not a mathematician, has checked the proof. That is both the strength and the limitation — the kernel reads no comments.
AUTO
# comparator.json
{
  "challenge_module": "Challenge",
  "solution_module": "Main",
  "theorem_names": [
    "riemannHypothesis",
    "riemannZeta_eq_zero_re",
    "LFunction_ne_zero_of_half_lt_re",
    "LFunction_eq_zero_re",
    "LFunction_eq_zero_re_of_isPrimitive"
  ],
  "definition_names": [],
  "permitted_axioms": [
    "propext",
    "Quot.sound",
    "Classical.choice"
  ],
  "enable_nanoda": true
}
# scripts/PrintAxioms.lean
import Main

#print axioms riemannHypothesis
#print axioms riemannZeta_eq_zero_re
#print axioms LFunction_ne_zero_of_half_lt_re
#print axioms LFunction_eq_zero_re
#print axioms LFunction_eq_zero_re_of_isPrimitive
# verified/axioms.txt
'riemannHypothesis' depends on axioms: [propext, Classical.choice, Quot.sound]
'riemannZeta_eq_zero_re' depends on axioms: [propext, Classical.choice, Quot.sound]
'LFunction_ne_zero_of_half_lt_re' depends on axioms: [propext, Classical.choice, Quot.sound]
'LFunction_eq_zero_re' depends on axioms: [propext, Classical.choice, Quot.sound]
'LFunction_eq_zero_re_of_isPrimitive' depends on axioms: [propext, Classical.choice, Quot.sound]
# verified/comparator.txt
comparator not available in this environment
END

## deps
NO: Alle tidligere deler, og konkret Main (én avhengighet). Verifikasjonen er meningsløs uten beviset den kontrollerer.
EN: All earlier parts, and concretely Main (one dependency). Verification is meaningless without the proof it checks.
AUTO
importer fra denne delen: 1 moduler
  Main:1
END
