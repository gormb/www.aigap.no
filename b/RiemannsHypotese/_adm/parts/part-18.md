---
part: 18
no: Del VIII — Comparator og aksiomrevisjon
en: Part VIII — comparator + axiom audit
dirs: comparator.json, scripts/PrintAxioms.lean
---

## lede
NO: 
EN: 

## concepts
NO: 
EN: 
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
NO: 
EN: 
AUTO
lemmaer i denne delen: 0
  #print axioms riemannHypothesis
  #print axioms riemannZeta_eq_zero_re
  #print axioms LFunction_ne_zero_of_half_lt_re
  #print axioms LFunction_eq_zero_re
  #print axioms LFunction_eq_zero_re_of_isPrimitive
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
END

## deps
NO: 
EN: 
AUTO
importer fra denne delen: 1 moduler
  Main:1
END
