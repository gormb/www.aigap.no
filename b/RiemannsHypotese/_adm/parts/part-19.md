---
part: 19
no: Del VIII - Verifikasjonens grenser
en: Part VIII - limits of verification
dirs: comparator.json, scripts/PrintAxioms.lean
---

## lede
NO: Et bevist teorem og et forstått teorem er to forskjellige ting. Dette vedlegget handler om hva maskinkontrollen faktisk gir oss, og hva den ikke kan gi oss.
EN: A proved theorem and an understood theorem are two different things. This appendix is about what the machine check actually gives us, and what it cannot give us.

## concepts
NO: de Bruijn-kriteriet sier at et bevissystem er til å stole på hvis kjernen er liten nok til at et menneske kan lese den for hånd. Leans kjerne er noen tusen linjer, og nanoda er en uavhengig kontroll av de samme bevisene. Da vet vi at logikkens regler er fulgt. Men kjernen kontrollerer bare gyldighet: at konklusjonen følger av premissene. Den leser ingen kommentarer, ingen motivering, ingen guide. Den kan ikke skille et innsiktsfullt bevis fra en uleselig labyrint av utprøvinger.
EN: the de Bruijn criterion says a proof assistant is trustworthy if its kernel is small enough for a human to read by hand. Lean's kernel is a few thousand lines, and nanoda is an independent check of the same proofs. Then we know that the rules of logic were followed. But the kernel checks validity only: that the conclusion follows from the premises. It reads no comments, no motivation, no guide. It cannot tell an illuminating proof from an unreadable maze of brute force.
AUTO
src/Challenge.lean  (20L)  The five theorems of `src/Main.lean`, with `sorry` in place of their proofs, for the too…
moduler: 3 filer · 45 linjer · deklarasjoner: 5
END

## supporting
NO: To grenser ligger utenfor kjernen. Den første er blindsonen: kjernen sier ikke om dette er påstanden vi mente å bevise, og ikke om påstanden betyr noe. Den koblingen lages for hånd, av Comparator, som sammenlikner Challenge.lean med Main.lean. Den andre er ufullstendighet: et formelt system fanger ikke all sannhet, og kjernen avgjør bare hva som følger av de aksiomene vi selv har valgt. propext, Classical.choice og Quot.sound er antakelser, ikke bevis.
EN: Two limits lie outside the kernel. The first is blindness: the kernel does not say whether this is the statement we meant to prove, and not whether the statement means anything. That link is made by hand, by Comparator, which compares Challenge.lean with Main.lean. The second is incompleteness: a formal system does not capture all truth, and the kernel decides only what follows from the axioms we ourselves chose. propext, Classical.choice and Quot.sound are assumptions, not proofs.
AUTO
src/Challenge.lean  (20L)  The five theorems of `src/Main.lean`, with `sorry` in place of their proofs, for the too…
lemmaer i denne delen: 0
END

## intermediate
NO: Surveyability: i klassisk matematikk regnes et bevis først som avgjort når et menneskelig sinn kan gripe hvorfor det virker, og se at ingen skjult tankefeil eller degenerert grensetilfelle har sneket seg forbi intuisjonen. Et orakel som sier gyldig avgjør ikke det. Her ligger et Lean-tre med titusener av linjer: ingen leser dem i sin helhet. Det som lar seg overse, er påstanden, aksiomene og strukturen.
EN: Surveyability: in classical mathematics a proof counts as settled only when a human mind can grasp why it works, and see that no hidden conceptual flaw or degenerate edge case slipped past intuition. An oracle saying valid does not settle that. This tree holds tens of thousands of lines of Lean: nobody reads them in full. What can be surveyed is the statement, the axioms and the structure.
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
NO: Konklusjonen er todelt. de Bruijn-kriteriet løser maskintillit: datamaskinen gjorde ingen logisk feil. Det etterlater epistemisk tillit åpent: om vi faktisk forstår hva som er bevist, og hvorfor. Boka gir en maskinkontrollert påstand, to kjerner og en aksiomliste. Det siste spørsmålet er leserens: er dette de riktige fem påstandene, og forstår vi argumentet?
EN: The conclusion has two halves. The de Bruijn criterion solves machine trust: the computer made no logic error. It leaves epistemic trust open: whether we actually understand what was proved, and why. The book gives a machine-checked statement, two kernels and a list of axioms. The last question belongs to the reader: are these the right five statements, and do we understand the argument?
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
NO: Alle tidligere deler, og litteraturen om bevissystemers kjerne og om hva et bevis egentlig er. Verifikasjonen er meningsløs uten beviset den kontrollerer.
EN: All earlier parts, and the literature on proof-assistant kernels and on what a proof really is. Verification is meaningless without the proof it checks.
AUTO
importer fra denne delen: 2 moduler
  Main:1
  Statements:1
END
