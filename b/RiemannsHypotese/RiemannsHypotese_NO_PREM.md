#### p. 1
# Riemannhypotesen
#### p. 2
## Del I — Grunnlaget
Her legges utsagnene og notasjonen fast: src/Statements.lean og Mathlibs RiemannHypothesis, de tre aksiomene, og grunnlagstypene i Lib/General.
#### p. 3
### Begreper og definisjoner
Beviset er skrevet i Lean 4, et interaktivt bevissystem. Alt innhold er utsagn i Leans typesystem. Fila Statements.lean importerer bare Mathlib og definerer de fire utsagnene som beviset hviler på: RiemannZetaZerosOnLine, DirichletLNonvanishingRightOfHalf, DirichletLZerosOnLine og PrimitiveDirichletLZerosOnLine.
Notasjonen er Mathlib sin: riemannZeta s er Riemanns zeta-funksjon, DirichletCharacter.LFunction χ s er Dirichlet-L-funksjonen for karakteren χ modulo N, og s.re er realdelen til det komplekse tallet s.
#### p. 4
import Mathlib
def RiemannZetaZerosOnLine : Prop :=
∀ s : ℂ , riemannZeta s = 0 → (¬ ∃ n : ℕ , s = -2 * ((n : ℂ ) + 1)) → s ≠ 1 → s.re = 1 / 2
def DirichletLNonvanishingRightOfHalf : Prop :=
∀ (N : ℕ ) [NeZero N] (χ : DirichletCharacter ℂ N) (s : ℂ ),
1 / 2 < s.re → (χ ≠ 1 ∨ s ≠ 1) → DirichletCharacter.LFunction χ s ≠ 0
def DirichletLZerosOnLine : Prop :=
∀ (N : ℕ ) [NeZero N] (χ : DirichletCharacter ℂ N) (s : ℂ ),
0 < s.re → s.re < 1 → DirichletCharacter.LFunction χ s = 0 → s.re = 1 / 2
def PrimitiveDirichletLZerosOnLine : Prop :=
∀ (N : ℕ ) [NeZero N] (χ : DirichletCharacter ℂ N), χ.IsPrimitive →
∀ s : ℂ , 0 < s.re → s.re < 1 → DirichletCharacter.LFunction χ s = 0 → s.re = 1 / 2
#### p. 5
### Støttende lemmaer
Grunnlaget er tre aksiomer: propext, Classical.choice og Quot.sound. Dette er Leans standardaksiomer for ekstensjonalitet, utvalg og kvotienter — ikke matematiske antakelser om primtall eller zeta-funksjonen. Utover dem bruker beviset bare Mathlibs definisjoner. Filene Lib/Speed.lean og Lib/General/LinearAlgebra/Base.lean setter simp-regler og instansprioriteter som gjelder for hele prosjektet; de legger ikke til noe aksiom.
#### p. 6
### Mellomliggende teoremer
Målet er allerede kjent for Lean: Mathlib har definert RiemannHypothesis. Beviset må derfor produsere et ledd av nettopp den typen, ikke en egen variant. De fire definisjonene i Statements.lean eksporterer resultatet i en form som kan sammenlignes maskinelt, uavhengig av hvordan selve beviset er skrevet.
#### p. 7
### Hovedresultater
Hovedresultatet i grunnlaget er at problemet kan formuleres helt presist på forhånd. Før man beviser noe, ser man nøyaktig hva som skal bevises, og hvilke ord som ikke er tillatt å bruke uten definisjon.
Det er denne adskillelsen mellom utsagn og bevis som gjør den senere maskinkontrollen mulig.
Fordypning: at utsagnet og beviset holdes fra hverandre, er ikke en formalitet. Det er det som gjør at en leser kan vurdere kravet uten å lese 76 000 linjer med bevis, og at et program kan avgjøre om kravet er innfridd.
#### p. 8
### Avhengigheter til tidligere kapitler
Ingen. Dette er det første laget, og alt annet bygger på det. Mathlib er den eneste eksterne avhengigheten, og den er låst til en bestemt commit slik at bygget er reproduserbart.
#### p. 9
## Del II — Tallteori
Dirichlet-karakterer, primtall og multiplikative funksjoner, og bakgrunnsresultatene i src/Lib som mangler i Mathlib: ClassField, Cyclotomic, GaloisRep og CM.
#### p. 10
### Begreper og definisjoner
Dirichlet-karakterer modulo N, den multiplikative gruppen (Z/NZ)*, primtall og multiplikative funksjoner. En karakter χ løftes til alle moduler som er multipla av N, og en karakter er primitiv når den ikke faktoriserer gjennom en ekte divisor. Disse begrepene er rammen rundt både zeta og L-funksjonene.
#### p. 11
### Støttende lemmaer
src/Lib samler bakgrunnsresultater som mangler i Mathlib, i den formen som trengs her. Det spenner fra klasseteorifelt (ClassField, Cyclotomic, CM) til Galoisrepresentasjoner av egenformer (GaloisRep), og videre til elementær tallteori og multiplikative funksjoner. Lib er selvstendig: det importerer ingenting fra New.
#### p. 12
### Mellomliggende teoremer
Mellomlaget består av karakterbegrensninger og aritmetiske lemmaer: begrensninger på summer over enheter, på Steinberg-stil theta-løft, og på den aritmetiske oppførselen til modulene som er involvert. De er kjent i litteraturen, men ikke i Mathlib, og må derfor bevises her.
#### p. 13
### Hovedresultater
Hovedresultatet er at alle moduler N ≥ 1 og alle karakterer dekkes, primitive eller ikke. Beviset skiller ikke ut et spesialtilfelle for å slippe unna: den generelle formen må holdes helt fram til det siste teoremet.
Fordypning: skillet mellom primitive og ikke-primitive karakterer er et sted der mange framstillinger jukser. Her må løftet mellom moduler følges eksplisitt, fordi funksjonalikningen bare gjelder i den primitive formen.
#### p. 14
### Avhengigheter til tidligere kapitler
Del I. Alt i denne delen bygger på utsagnene og notasjonen som ble fastsatt der.
#### p. 15
## Del III — Analyse
Komplekse tall, holomorfe funksjoner og de vekst- og avgrensningsestimatene beviset trenger, samlet i src/Lib/Analytic og nabofilene.
#### p. 16
### Begreper og definisjoner
Komplekse tall, holomorfe og meromorfe funksjoner, normer, vekst og avgrensning. Realdelen s.re og imaginærdelen s.im bestemmer hvor i planet man står, og konvergensområdene deles av linja Re s = 1 og den kritiske stripa 0 < Re s < 1.
#### p. 17
### Støttende lemmaer
src/Lib/Analytic og nabofilene samler kompleksanalytiske resultater som Mathlib mangler, i den formen beviset trenger. Det gjelder integrasjon langs konturer, holomorfi på områder, og de eksakte vekstestimatene som senere skal summeres til et feilledd.
#### p. 18
### Mellomliggende teoremer
Mellomresultatene er analytiske og integrale vekstestimater som støtter argumentet. De er ikke selvstendige teoremer om zeta, men verktøy: en funksjon som vokser kontrollert kan fortsettes, og et integral som er lite kan ignoreres i grensen.
#### p. 19
### Hovedresultater
Hovedresultatet er et apparat som gjør vekst og størrelse målbart.
Det er dette apparatet som senere gjør det mulig å si at feilleddet er lite nok, uten å regne ut nøyaktige verdier.
Fordypning: her ligger mye av den skjulte kostnaden. Det som i en artikkel er «velkjent», er i Lean ofte hundrevis av linjer, fordi hvert eneste vekstledd må begrunnes eksplisitt.
#### p. 20
### Avhengigheter til tidligere kapitler
Del I og II. Analysen bruker notasjonen fra Del I og de aritmetiske inngangsverdiene fra Del II.
#### p. 21
## Del IV — Riemanns zeta-funksjon
Riemanns zeta-funksjon og Dirichlet-L-funksjonene: definisjoner, konvergens og Eulerprodukt, med objektene hentet fra Mathlib.
#### p. 22
### Begreper og definisjoner
Riemanns zeta-funksjon ζ(s) er definert ved rekka sum 1/n^s, som konvergerer for Re s > 1. Dirichlet-L-funksjonen L(s, χ) er den tilsvarende rekka vektet med karakteren χ. Begge er meromorfe med en enkel pol i s = 1.
#### p. 23
### Støttende lemmaer
Støttel-emmaene her er konvergens- og avgrensningsresultater: hvor rekka konvergerer, hvordan den oppfører seg ved kanten av konvergensområdet, og hvordan Eulerproduktet knytter rekka til primtallene.
#### p. 24
### Mellomliggende teoremer
Mellomresultatene inkluderer Eulerproduktet, som skriver ζ(s) som et produkt over primtall, og de grunnleggende egenskapene til L-funksjonene: multiplikativitet, avgrensning og oppførsel ved polen.
#### p. 25
### Hovedresultater
Hovedresultatet er at ζ og L-funksjonene er identifisert som de objektene resten av beviset snakker om, med presise definisjoner hentet fra Mathlib. Ingenting er omarbeidet til en privat variant.
Fordypning: at ζ og L er Mathlib sine egne objekter, er en del av bevisets troverdighet. Man beviser ikke en funksjon som likner, men funksjonen selv, slik den er definert i et bibliotek mange andre også bruker.
#### p. 26
### Avhengigheter til tidligere kapitler
Del I til III. Definisjonene kommer fra Del I, inngangsverdiene fra Del II, apparatet fra Del III.
#### p. 27
## Del V — Analytisk fortsettelse
Fortsettelsen av ζ og L til hele planet, og funksjonalikningen: symmetrien som knytter s til 1 − s, og som gjør halvplans-utsagnet ekvivalent med utsagnet om nullene.
#### p. 28
### Begreper og definisjoner
Analytisk fortsettelse betyr at en funksjon som er definert på et område, utvides entydig til et større område, så lenge den forblir holomorf. Zeta fortsettes fra Re s > 1 til hele planet, med bare polen i s = 1.
#### p. 29
### Støttende lemmaer
Støttel-emmaene her er meromorfe fortsettelsesargumenter og de symmetriene som funksjonalikningen bygger på. De krever at man holder styr på hvilke områder funksjonen er definert på, og hvorfor fortsettelsen er entydig.
#### p. 30
### Mellomliggende teoremer
Mellomresultatene er funksjonalikningen og de komplette zeta-produktene: en symmetri som knytter s til 1 − s, og som gjør at nullene utenfor den kritiske stripa kan forklares som trivielle.
#### p. 31
### Hovedresultater
Hovedresultatet er at beviset har tilgang til ζ og L overalt hvor det trengs, inkludert symmetrien rundt den kritiske linja. Uten denne symmetrien ville halvplans-utsagnet ikke kunne oversettes til et utsagn om nullene.
Fordypning: funksjonalikningen er broen mellom de to formene for utsagnet. Den ene handler om hvor funksjonen ikke er null, den andre om hvor nullene ligger. At de er ekvivalente, er et teorem og ikke en definisjon.
#### p. 32
### Avhengigheter til tidligere kapitler
Del IV, og gjennom den Del I til III.
#### p. 33
## Del VI — Den kritiske stripa
Halvplans- og stripeestimater, feilleddet primeError, de tre teoremene A, B og C, og ulikheten ( ⋆ ) — hjertet av beviset.
#### p. 34
### Begreper og definisjoner
Den kritiske stripa er området 0 < Re s < 1. Inne i den ligger de ikke-trivielle nullene, og de trivielle nullene ligger utenfor.
Feilleddet primeError måler hvor langt den vektede tellingen av primtall avviker fra det forventede.
#### p. 35
### Støttende lemmaer
Støttel-emmaene er stripe- og halvplansavgrensninger og estimater for feilleddet. Dataene er gjort tilgjengelige for hver stor x gjennom Data/DataExist, og skalaene er fastsatt slik at feilleddet kan kontrolleres.
#### p. 36
### Mellomliggende teoremer
Mellomresultatene er de tre hovedteoremene A, B og C: korte former, nok former og integrale former. A og B er korte former i Endgame/ShortAndEnough, C er de lange integrale formene i Endgame/LongForms. Kort og lang viser til normene og kovolumet til theta-løftene.
lemma star_inequality {P} {D : Data P} : D.m * D.remainder ≤ D.logB ^ 2 * D.budget :=
#### p. 37
### Hovedresultater
Hovedresultatet er ulikheten ( ⋆ ), star_inequality, som kombinerer A, B og C, og den ensidige grensen eventually_primeError_le_rpow: for 0 < ε < 1/100 er feilleddet høyst x^(8ε − 1/2) for alle store x. Det er her halvplanet Re s > 1/2 vinnes.
Fordypning: dette er hjertet av beviset. De tre teoremene beskriver to måter å telle samme objekt på. At de to måtene møtes, er ulikheten ( ⋆ ), og hele resten av beviset er bare å lese ut av den hva den betyr for primtallene.
#### p. 38
### Avhengigheter til tidligere kapitler
Del I til V. De tre teoremene bygger på definisjonene i Del I, tallteorien i Del II, analysen i Del III og fortsettelsen i Del IV og V.
#### p. 39
## Del VII — Hovedteoremet
Brolemmaene fra New til Statements, de fem teoremene i Main.lean, og New.grh. Reduksjonen er gjort i New; Main.lean er bare oversettelsen.
#### p. 40
### Begreper og definisjoner
Brolemmaene knytter reduksjonen i New til de konkrete utsagnene i Statements: at L ikke er null for Re s > 1/2, og at nullene i stripa ligger på linja Re s = 1/2. Kommentaren øverst i New/Main.lean lister inngangene, hva som kansellerer, skalaene og feilleddene.
/-! The inequality ( ⋆ ), an upper bound for weighted non-split primes. For admissible data with
scales x and x₁, the product formula and height bounds for twisted volumes show that the normalised
error of the weighted count of non-split primes ≡ 1 mod N₀ at x, minus that at x₁, plus a weight
times the error over all classes at x₁, is at most x^(−1/2+O(ε)), and a good choice of x₁ gives the
one-sided bound x^(8ε−1/2) for the error at x alone. Prime sums bounded by size against divisibility
are known (Chebyshev-order bounds, conditional CM heights, curves over F_q). Related work: Pritsker,
The Gelfond–Schnirelman method in prime number theory, 2005; Granville–Stark, ABC implies no Siegel
zeros, 2000; Bombieri, Counting points on curves over finite fields, Sém. Bourbaki 430, 1973; van
Frankenhuijsen, The Riemann hypothesis for function fields over a finite field, 2008.
No Dirichlet L-function vanishes in Re s > 1/2. For every Dirichlet character χ of any modulus,
L(s,χ) ≠ 0 when Re s > 1/2 (with s ≠ 1 if χ is principal), so by the functional equation the
non-trivial zeros of ζ and of all Dirichlet L-functions lie on Re s = 1/2, which is the Riemann
hypothesis and its generalisation and the final result of the argument. Related work: Bombieri,
#### p. 41
### Støttende lemmaer
Støttel-emmaene er de siste hjelperesultatene rundt New.grh og omformingene av karakterer og moduler som gjør at det generelle tilfellet kan leses av halvplansutsagnet.
#### p. 42
### Mellomliggende teoremer
Mellomresultatene er New.grh, som sier at ingen Dirichlet-L-funksjon forsvinner for Re s > 1/2, med polen s = 1 for den prinsipale karakteren unntatt, samt New.zeros_on_line og New.zeta_zeros_on_line som utleder stripteoremene fra det.
lemma New.grh : DirichletLNonvanishingRightOfHalf := fun q _ χ ρ hρ pole zero ↦ by
#### p. 43
### Hovedresultater
Hovedresultatet er de fem teoremene i Main.lean: riemannHypothesis, riemannZeta_eq_zero_re, LFunction_ne_zero_of_half_lt_re, LFunction_eq_zero_re og LFunction_eq_zero_re_of_isPrimitive. Alle moduler og alle karakterer dekkes, primitive eller ikke.
import New.Main
-- The proof is Levent Alpöge's, with Claude.
theorem riemannHypothesis : RiemannHypothesis := New.zeta_zeros_on_line New.grh
theorem riemannZeta_eq_zero_re : RiemannZetaZerosOnLine := riemannHypothesis
theorem LFunction_ne_zero_of_half_lt_re : DirichletLNonvanishingRightOfHalf := New.grh
theorem LFunction_eq_zero_re : DirichletLZerosOnLine := New.zeros_on_line New.grh
theorem LFunction_eq_zero_re_of_isPrimitive : PrimitiveDirichletLZerosOnLine :=
fun N _ χ _ ↦ LFunction_eq_zero_re N χ Fordypning: de fem teoremene er korte fordi alt arbeidet er gjort i New. Main.lean er en oversettelse, ikke et bevis. Det er meningen: et kort sluttstykke er lettere å etterprøve enn et langt.
#### p. 45
### Avhengigheter til tidligere kapitler
Del I til VI, og særlig ulikheten ( ⋆ ) fra Del VI.
#### p. 46
## Del VIII — Verifikasjon
Kjernen, nanoda, Comparator og aksiomrevisjonen: PrintAxioms.lean, Challenge.lean og comparator.json. Det nærmeste man kommer en kvittering.
#### p. 47
### Begreper og definisjoner
Verifikasjon betyr her tre ting: at hver fil kompilerer med den låste Lean- og Mathlib-versjonen uten feil og uten sorry, at hvert bevis er spilt gjennom Leans kjerne, og at de fem teoremene bare avhenger av de tre aksiomene.
#### p. 48
### Støttende lemmaer
Støttel-emmaene er de kjørbare kontrollene. Challenge.lean uttrykker de fem teoremene med sorry i stedet for bevis, og comparator.json setter opp verktøyet Comparator, som sammenlikner dem med Main.lean og kontrollerer bevisene på nytt.
Ingenting importerer Challenge.lean.
#### p. 49
import Statements
/-! The five theorems of `src/Main.lean`, with `sorry` in place of their proofs, for the tool
Comparator. This file imports only `src/Statements.lean`, which imports only Mathlib. Nothing
imports this file. -/
theorem riemannHypothesis : RiemannHypothesis := by
sorry
theorem riemannZeta_eq_zero_re : RiemannZetaZerosOnLine := by
sorry
theorem LFunction_ne_zero_of_half_lt_re : DirichletLNonvanishingRightOfHalf := by
sorry
theorem LFunction_eq_zero_re : DirichletLZerosOnLine := by
sorry
theorem LFunction_eq_zero_re_of_isPrimitive : PrimitiveDirichletLZerosOnLine := by
sorry
#### p. 50
### Mellomliggende teoremer
Mellomresultatet er aksiomrevisjonen. Skriptet scripts/PrintAxioms.lean skriver ut hvilke aksiomer hvert av de fem teoremene avhenger av. Det første svaret er at riemannHypothesis avhenger av propext, Classical.choice og Quot.sound.
import Main
#print axioms riemannHypothesis
#print axioms riemannZeta_eq_zero_re
#print axioms LFunction_ne_zero_of_half_lt_re
#print axioms LFunction_eq_zero_re
#print axioms LFunction_eq_zero_re_of_isPrimitive
#### p. 51
### Hovedresultater
Hovedresultatet er at maskinen, ikke en matematiker, har kontrollert beviset. Det er både styrken og begrensningen: en kjerne kan ikke overses, men den leser ingen kommentarer og ingen guide.
Comparatorgodkjenningen og aksiomlista er det nærmeste man kommer en kvittering.
#### p. 52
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
} Fordypning: aksiomlista er kort, men den er ikke tom. Propext, Classical.choice og Quot.sound er ikke selvfølgelige; de er valg. At de er få og kjente, er det som gjør resultatet troverdig nok til å leses videre.
#### p. 54
### Avhengigheter til tidligere kapitler
Alle tidligere deler. Verifikasjonen er meningsløs uten beviset den kontrollerer.
