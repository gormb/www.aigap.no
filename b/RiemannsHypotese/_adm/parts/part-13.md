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
NO: Den kritiske stripa er området 0 < Re s < 1. Inne i den ligger de ikke-trivielle nullene, og de trivielle nullene ligger utenfor. Feilleddet primeError måler hvor langt den vektede tellingen av primtall avviker fra det forventede.
EN: The critical strip is the region 0 < Re s < 1. The non-trivial zeros lie inside it, the trivial ones outside. The error term primeError measures how far the weighted count of primes deviates from its expected value.
AUTO
moduler: 1 filer · 99 linjer · deklarasjoner: 3
END

## supporting
NO: Støttel-emmaene er stripe- og halvplansavgrensninger og estimater for feilleddet. Dataene er gjort tilgjengelige for hver stor x gjennom Data/DataExist, og skalaene er fastsatt slik at feilleddet kan kontrolleres.
EN: The supporting lemmas are strip and half-plane bounds and estimates for the error term. The data are made available at every large x through Data/DataExist, and the scales are fixed so that the error term can be controlled.
AUTO
lemmaer i denne delen: 3
  lemma     entireL_ne_zero_of_primeError_le  — One-sided criterion: let β > 1/2 and a be a unit mod M such that every prime d ≡ a is ≡ …
  lemma     IsPolar.eventually_moment_le  — For polar E, all R > 3 close to 3 and then all large t: |E(v)| ≤ t e^v for v ≥ 0, and fo…
  lemma     IsPolar.exists_window_sub_mul_le  — If E and E' are polar (`IsPolar`), then for all large t and every X in [0, e^t] there is…
END

## intermediate
NO: Mellomresultatene er de tre hovedteoremene A, B og C: korte former, nok former og integrale former. A og B er korte former i Endgame/ShortAndEnough, C er de lange integrale formene i Endgame/LongForms. Kort og lang viser til normene og kovolumet til theta-løftene.
EN: The intermediate results are the three main theorems A, B and C: short forms, enough forms, and integral forms. A and B are short forms in Endgame/ShortAndEnough, C is the long integral forms in Endgame/LongForms. Short and long refer to the norms and the covolume of the theta lifts.
AUTO
teoremer i denne delen: 0
END

## main
NO: Hovedresultatet er ulikheten (⋆), star_inequality, som kombinerer A, B og C, og den ensidige grensen eventually_primeError_le_rpow: for 0 < ε < 1/100 er feilleddet høyst x^(8ε − 1/2) for alle store x. Det er her halvplanet Re s > 1/2 vinnes.
EN: The main result is the inequality (⋆), star_inequality, which combines A, B and C, and the one-sided bound eventually_primeError_le_rpow: for 0 < ε < 1/100 the error term is at most x^(8ε − 1/2) for all large x. This is where the half-plane Re s > 1/2 is won.
AUTO
END

## deps
NO: Del I til V. De tre teoremene bygger på definisjonene i Del I, tallteorien i Del II, analysen i Del III og fortsettelsen i Del IV og V.
EN: Parts I to V. The three theorems build on the definitions of Part I, the number theory of Part II, the analysis of Part III and the continuation of Parts IV and V.
AUTO
importer fra denne delen: 2 moduler
  Lib:1
  New:1
END
