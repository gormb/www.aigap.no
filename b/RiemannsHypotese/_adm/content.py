# -*- coding: utf-8 -*-
"""Book content for RiemannsHypotese: 8 parts (main chapters) x 5 analytical slots
(sub chapters). Norwegian and English side by side. Structure follows the brief:

  ## Part I..VIII   ### Concepts and definitions / Supporting lemmas /
  Intermediate theorems / Main results / Dependencies on earlier chapters

The five sentences under each slot heading are the analytical slots the reader
fills while organising the 76,000-line compact proof (see structure.md).
"""


def P(no, en, code=None):
    return (no, en, code)


def parts(ex):
    return [
        dict(
            no="Del I — Grunnlaget", en="Part I — Foundations",
            lede=P(
                "Her legges utsagnene og notasjonen fast: src/Statements.lean og Mathlibs "
                "RiemannHypothesis, de tre aksiomene, og grunnlagstypene i Lib/General.",
                "Here the statements and notation are fixed: src/Statements.lean and Mathlib's "
                "RiemannHypothesis, the three axioms, and the base types in Lib/General."),
            slots={
                "concepts": P(
                    "Beviset er skrevet i Lean 4, et interaktivt bevissystem. Alt innhold er utsagn i "
                    "Leans typesystem. Fila Statements.lean importerer bare Mathlib og definerer de fire "
                    "utsagnene som beviset hviler på: RiemannZetaZerosOnLine, "
                    "DirichletLNonvanishingRightOfHalf, DirichletLZerosOnLine og "
                    "PrimitiveDirichletLZerosOnLine. Notasjonen er Mathlib sin: riemannZeta s er "
                    "Riemanns zeta-funksjon, DirichletCharacter.LFunction χ s er Dirichlet-L-funksjonen "
                    "for karakteren χ modulo N, og s.re er realdelen til det komplekse tallet s.",
                    "The proof is written in Lean 4, an interactive proof assistant. Everything is a "
                    "statement in Lean's type system. The file Statements.lean imports only Mathlib and "
                    "defines the four statements the proof rests on: RiemannZetaZerosOnLine, "
                    "DirichletLNonvanishingRightOfHalf, DirichletLZerosOnLine and "
                    "PrimitiveDirichletLZerosOnLine. The notation is Mathlib's: riemannZeta s is the "
                    "Riemann zeta function, DirichletCharacter.LFunction χ s is the Dirichlet "
                    "L-function of the character χ modulo N, and s.re is the real part of the complex "
                    "number s.",
                    ex["statements"]),
                "supporting": P(
                    "Grunnlaget er tre aksiomer: propext, Classical.choice og Quot.sound. Dette er Leans "
                    "standardaksiomer for ekstensjonalitet, utvalg og kvotienter — ikke matematiske "
                    "antakelser om primtall eller zeta-funksjonen. Utover dem bruker beviset bare "
                    "Mathlibs definisjoner. Filene Lib/Speed.lean og Lib/General/LinearAlgebra/Base.lean "
                    "setter simp-regler og instansprioriteter som gjelder for hele prosjektet; de legger "
                    "ikke til noe aksiom.",
                    "The foundation is three axioms: propext, Classical.choice and Quot.sound. These "
                    "are Lean's standard axioms for extensionality, choice and quotients — not "
                    "mathematical assumptions about primes or the zeta function. Beyond them the proof "
                    "uses only Mathlib's definitions. The files Lib/Speed.lean and "
                    "Lib/General/LinearAlgebra/Base.lean set simp lemmas and instance priorities that "
                    "hold for the whole project; they add no axiom."),
                "intermediate": P(
                    "Målet er allerede kjent for Lean: Mathlib har definert RiemannHypothesis. Beviset må "
                    "derfor produsere et ledd av nettopp den typen, ikke en egen variant. De fire "
                    "definisjonene i Statements.lean eksporterer resultatet i en form som kan "
                    "sammenlignes maskinelt, uavhengig av hvordan selve beviset er skrevet.",
                    "The goal is already known to Lean: Mathlib has defined RiemannHypothesis. The proof "
                    "must therefore produce a term of exactly that type, not a private variant. The four "
                    "definitions in Statements.lean export the result in a form that can be compared "
                    "mechanically, independently of how the proof itself is written."),
                "main": P(
                    "Hovedresultatet i grunnlaget er at problemet kan formuleres helt presist på forhånd. "
                    "Før man beviser noe, ser man nøyaktig hva som skal bevises, og hvilke ord som ikke "
                    "er tillatt å bruke uten definisjon. Det er denne adskillelsen mellom utsagn og "
                    "bevis som gjør den senere maskinkontrollen mulig.",
                    "The main result of the foundation is that the problem can be stated with complete "
                    "precision in advance. Before proving anything, one sees exactly what is to be "
                    "proved, and which words may not be used without a definition. It is this separation "
                    "of statement from proof that makes the later machine check possible."),
                "deps": P(
                    "Ingen. Dette er det første laget, og alt annet bygger på det. Mathlib er den eneste "
                    "eksterne avhengigheten, og den er låst til en bestemt commit slik at bygget er "
                    "reproduserbart.",
                    "None. This is the first layer, and everything else builds on it. Mathlib is the "
                    "only external dependency, pinned to a fixed commit so the build is reproducible."),
            },
            prem=P(
                "Fordypning: at utsagnet og beviset holdes fra hverandre, er ikke en formalitet. Det er "
                "det som gjør at en leser kan vurdere kravet uten å lese 76 000 linjer med bevis, og at "
                "et program kan avgjøre om kravet er innfridd.",
                "Deep dive: keeping the statement and the proof apart is not a formality. It is what "
                "lets a reader judge the claim without reading 76,000 lines of proof, and what lets a "
                "program decide whether the claim has been met."),
            free=P(
                "Gratisutgaven inneholder hele bevisets struktur, de faktiske Lean-utsagnene og "
                "maskinkontrollen. Premiumutgaven legger til fordypningstekstene.",
                "The free edition contains the whole structure of the proof, the actual Lean statements "
                "and the machine check. The premium edition adds the deep-dive notes."),
        ),
        dict(
            no="Del II — Tallteori", en="Part II — Number Theory",
            lede=P(
                "Dirichlet-karakterer, primtall og multiplikative funksjoner, og bakgrunnsresultatene i "
                "src/Lib som mangler i Mathlib: ClassField, Cyclotomic, GaloisRep og CM.",
                "Dirichlet characters, primes and multiplicative functions, and the background results "
                "in src/Lib missing from Mathlib: ClassField, Cyclotomic, GaloisRep and CM."),
            slots={
                "concepts": P(
                    "Dirichlet-karakterer modulo N, den multiplikative gruppen (Z/NZ)*, primtall og "
                    "multiplikative funksjoner. En karakter χ løftes til alle moduler som er multipla av "
                    "N, og en karakter er primitiv når den ikke faktoriserer gjennom en ekte divisor. "
                    "Disse begrepene er rammen rundt både zeta og L-funksjonene.",
                    "Dirichlet characters modulo N, the multiplicative group (Z/NZ)*, primes and "
                    "multiplicative functions. A character χ lifts to every modulus that is a multiple "
                    "of N, and a character is primitive when it does not factor through a proper "
                    "divisor. These notions frame both zeta and the L-functions."),
                "supporting": P(
                    "src/Lib samler bakgrunnsresultater som mangler i Mathlib, i den formen som trengs "
                    "her. Det spenner fra klasseteorifelt (ClassField, Cyclotomic, CM) til "
                    "Galoisrepresentasjoner av egenformer (GaloisRep), og videre til elementær tallteori "
                    "og multiplikative funksjoner. Lib er selvstendig: det importerer ingenting fra New.",
                    "src/Lib collects background results missing from Mathlib, in the form needed here. "
                    "It ranges from class field theory (ClassField, Cyclotomic, CM) to Galois "
                    "representations of eigenforms (GaloisRep), and on to elementary number theory and "
                    "multiplicative functions. Lib is self-contained: it imports nothing from New."),
                "intermediate": P(
                    "Mellomlaget består av karakterbegrensninger og aritmetiske lemmaer: begrensninger på "
                    "summer over enheter, på Steinberg-stil theta-løft, og på den aritmetiske "
                    "oppførselen til modulene som er involvert. De er kjent i litteraturen, men ikke i "
                    "Mathlib, og må derfor bevises her.",
                    "The intermediate layer consists of character bounds and arithmetic lemmas: bounds "
                    "on sums over units, on Stepanov-style theta lifts, and on the arithmetic behaviour "
                    "of the moduli involved. They are known in the literature but not in Mathlib, and so "
                    "must be proved here."),
                "main": P(
                    "Hovedresultatet er at alle moduler N ≥ 1 og alle karakterer dekkes, primitive eller "
                    "ikke. Beviset skiller ikke ut et spesialtilfelle for å slippe unna: den generelle "
                    "formen må holdes helt fram til det siste teoremet.",
                    "The main result is that all moduli N ≥ 1 and all characters are covered, primitive "
                    "or not. The proof does not carve out a special case to avoid work: the general form "
                    "is kept all the way to the final theorem."),
                "deps": P(
                    "Del I. Alt i denne delen bygger på utsagnene og notasjonen som ble fastsatt der.",
                    "Part I. Everything here builds on the statements and notation fixed there."),
            },
            prem=P(
                "Fordypning: skillet mellom primitive og ikke-primitive karakterer er et sted der mange "
                "framstillinger jukser. Her må løftet mellom moduler følges eksplisitt, fordi "
                "funksjonalikningen bare gjelder i den primitive formen.",
                "Deep dive: the distinction between primitive and non-primitive characters is a place "
                "where many expositions cut corners. Here the lifting between moduli must be followed "
                "explicitly, because the functional equation only holds in the primitive form."),
        ),
        dict(
            no="Del III — Analyse", en="Part III — Analysis",
            lede=P(
                "Komplekse tall, holomorfe funksjoner og de vekst- og avgrensningsestimatene beviset "
                "trenger, samlet i src/Lib/Analytic og nabofilene.",
                "Complex numbers, holomorphic functions and the growth and bound estimates the proof "
                "needs, gathered in src/Lib/Analytic and its neighbours."),
            slots={
                "concepts": P(
                    "Komplekse tall, holomorfe og meromorfe funksjoner, normer, vekst og avgrensning. "
                    "Realdelen s.re og imaginærdelen s.im bestemmer hvor i planet man står, og "
                    "konvergensområdene deles av linja Re s = 1 og den kritiske stripa 0 < Re s < 1.",
                    "Complex numbers, holomorphic and meromorphic functions, norms, growth and bounds. "
                    "The real part s.re and imaginary part s.im fix a point in the plane, and the "
                    "regions of convergence are separated by the line Re s = 1 and the critical strip "
                    "0 < Re s < 1."),
                "supporting": P(
                    "src/Lib/Analytic og nabofilene samler kompleksanalytiske resultater som Mathlib "
                    "mangler, i den formen beviset trenger. Det gjelder integrasjon langs konturer, "
                    "holomorfi på områder, og de eksakte vekstestimatene som senere skal summeres til et "
                    "feilledd.",
                    "src/Lib/Analytic and its neighbours collect complex-analytic results missing from "
                    "Mathlib, in the form the proof needs. This covers contour integration, holomorphy "
                    "on domains, and the exact growth estimates that are later summed into an error "
                    "term."),
                "intermediate": P(
                    "Mellomresultatene er analytiske og integrale vekstestimater som støtter argumentet. "
                    "De er ikke selvstendige teoremer om zeta, men verktøy: en funksjon som vokser "
                    "kontrollert kan fortsettes, og et integral som er lite kan ignoreres i grensen.",
                    "The intermediate results are analytic and integral growth estimates supporting the "
                    "argument. They are not standalone theorems about zeta but tools: a function that "
                    "grows in a controlled way can be continued, and an integral that is small can be "
                    "ignored in the limit."),
                "main": P(
                    "Hovedresultatet er et apparat som gjør vekst og størrelse målbart. Det er dette "
                    "apparatet som senere gjør det mulig å si at feilleddet er lite nok, uten å regne ut "
                    "nøyaktige verdier.",
                    "The main result is an apparatus that makes growth and size measurable. It is this "
                    "apparatus that later makes it possible to say that the error term is small enough, "
                    "without computing exact values."),
                "deps": P(
                    "Del I og II. Analysen bruker notasjonen fra Del I og de aritmetiske inngangsverdiene "
                    "fra Del II.",
                    "Parts I and II. The analysis uses the notation of Part I and the arithmetic inputs "
                    "of Part II."),
            },
            prem=P(
                "Fordypning: her ligger mye av den skjulte kostnaden. Det som i en artikkel er "
                "«velkjent», er i Lean ofte hundrevis av linjer, fordi hvert eneste vekstledd må "
                "begrunnes eksplisitt.",
                "Deep dive: much of the hidden cost lies here. What is 'well known' in a paper is often "
                "hundreds of lines in Lean, because every single growth term must be justified "
                "explicitly."),
        ),
        dict(
            no="Del IV — Riemanns zeta-funksjon", en="Part IV — The Riemann Zeta Function",
            lede=P(
                "Riemanns zeta-funksjon og Dirichlet-L-funksjonene: definisjoner, konvergens og "
                "Eulerprodukt, med objektene hentet fra Mathlib.",
                "The Riemann zeta function and the Dirichlet L-functions: definitions, convergence and "
                "the Euler product, with the objects taken from Mathlib."),
            slots={
                "concepts": P(
                    "Riemanns zeta-funksjon ζ(s) er definert ved rekka sum 1/n^s, som konvergerer for "
                    "Re s > 1. Dirichlet-L-funksjonen L(s, χ) er den tilsvarende rekka vektet med "
                    "karakteren χ. Begge er meromorfe med en enkel pol i s = 1.",
                    "The Riemann zeta function ζ(s) is defined by the series sum 1/n^s, which converges "
                    "for Re s > 1. The Dirichlet L-function L(s, χ) is the corresponding series weighted "
                    "by the character χ. Both are meromorphic with a simple pole at s = 1."),
                "supporting": P(
                    "Støttel-emmaene her er konvergens- og avgrensningsresultater: hvor rekka konvergerer, "
                    "hvordan den oppfører seg ved kanten av konvergensområdet, og hvordan Eulerproduktet "
                    "knytter rekka til primtallene.",
                    "The supporting lemmas here are convergence and bound results: where the series "
                    "converges, how it behaves at the edge of the region of convergence, and how the "
                    "Euler product ties the series to the primes."),
                "intermediate": P(
                    "Mellomresultatene inkluderer Eulerproduktet, som skriver ζ(s) som et produkt over "
                    "primtall, og de grunnleggende egenskapene til L-funksjonene: multiplikativitet, "
                    "avgrensning og oppførsel ved polen.",
                    "The intermediate results include the Euler product, which writes ζ(s) as a product "
                    "over the primes, and the basic properties of the L-functions: multiplicativity, "
                    "bounds, and behaviour at the pole."),
                "main": P(
                    "Hovedresultatet er at ζ og L-funksjonene er identifisert som de objektene resten av "
                    "beviset snakker om, med presise definisjoner hentet fra Mathlib. Ingenting er "
                    "omarbeidet til en privat variant.",
                    "The main result is that ζ and the L-functions are identified as the objects the "
                    "rest of the proof talks about, with precise definitions taken from Mathlib. Nothing "
                    "has been reworked into a private variant."),
                "deps": P(
                    "Del I til III. Definisjonene kommer fra Del I, inngangsverdiene fra Del II, "
                    "apparatet fra Del III.",
                    "Parts I to III. The definitions come from Part I, the inputs from Part II, the "
                    "apparatus from Part III."),
            },
            prem=P(
                "Fordypning: at ζ og L er Mathlib sine egne objekter, er en del av bevisets "
                "troverdighet. Man beviser ikke en funksjon som likner, men funksjonen selv, slik den er "
                "definert i et bibliotek mange andre også bruker.",
                "Deep dive: that ζ and L are Mathlib's own objects is part of the credibility of the "
                "proof. One does not prove a look-alike function but the function itself, as defined in "
                "a library many others use too."),
        ),
        dict(
            no="Del V — Analytisk fortsettelse", en="Part V — Analytic Continuation",
            lede=P(
                "Fortsettelsen av ζ og L til hele planet, og funksjonalikningen: symmetrien som knytter "
                "s til 1 − s, og som gjør halvplans-utsagnet ekvivalent med utsagnet om nullene.",
                "The continuation of ζ and L to the whole plane, and the functional equation: the "
                "symmetry relating s to 1 − s, which makes the half-plane statement equivalent to the "
                "statement about the zeros."),
            slots={
                "concepts": P(
                    "Analytisk fortsettelse betyr at en funksjon som er definert på et område, utvides "
                    "entydig til et større område, så lenge den forblir holomorf. Zeta fortsettes fra "
                    "Re s > 1 til hele planet, med bare polen i s = 1.",
                    "Analytic continuation means that a function defined on one region is extended "
                    "uniquely to a larger region, as long as it stays holomorphic. Zeta is continued "
                    "from Re s > 1 to the whole plane, with only the pole at s = 1."),
                "supporting": P(
                    "Støttel-emmaene her er meromorfe fortsettelsesargumenter og de symmetriene som "
                    "funksjonalikningen bygger på. De krever at man holder styr på hvilke områder "
                    "funksjonen er definert på, og hvorfor fortsettelsen er entydig.",
                    "The supporting lemmas here are meromorphic continuation arguments and the "
                    "symmetries the functional equation rests on. They require keeping track of the "
                    "regions on which the function is defined and of why the continuation is unique."),
                "intermediate": P(
                    "Mellomresultatene er funksjonalikningen og de komplette zeta-produktene: en symmetri "
                    "som knytter s til 1 − s, og som gjør at nullene utenfor den kritiske stripa kan "
                    "forklares som trivielle.",
                    "The intermediate results are the functional equation and the completed zeta "
                    "products: a symmetry relating s to 1 − s, which lets the zeros outside the critical "
                    "strip be accounted for as trivial ones."),
                "main": P(
                    "Hovedresultatet er at beviset har tilgang til ζ og L overalt hvor det trengs, "
                    "inkludert symmetrien rundt den kritiske linja. Uten denne symmetrien ville "
                    "halvplans-utsagnet ikke kunne oversettes til et utsagn om nullene.",
                    "The main result is that the proof has access to ζ and L everywhere it is needed, "
                    "including the symmetry about the critical line. Without this symmetry the "
                    "half-plane statement could not be translated into a statement about the zeros."),
                "deps": P(
                    "Del IV, og gjennom den Del I til III.",
                    "Part IV, and through it Parts I to III."),
            },
            prem=P(
                "Fordypning: funksjonalikningen er broen mellom de to formene for utsagnet. Den ene "
                "handler om hvor funksjonen ikke er null, den andre om hvor nullene ligger. At de er "
                "ekvivalente, er et teorem og ikke en definisjon.",
                "Deep dive: the functional equation is the bridge between the two forms of the "
                "statement. One is about where the function is non-zero, the other about where the "
                "zeros lie. That they are equivalent is a theorem, not a definition."),
        ),
        dict(
            no="Del VI — Den kritiske stripa", en="Part VI — The Critical Strip",
            lede=P(
                "Halvplans- og stripeestimater, feilleddet primeError, de tre teoremene A, B og C, og "
                "ulikheten (⋆) — hjertet av beviset.",
                "Half-plane and strip estimates, the error term primeError, the three theorems A, B and "
                "C, and the inequality (⋆) — the heart of the proof."),
            slots={
                "concepts": P(
                    "Den kritiske stripa er området 0 < Re s < 1. Inne i den ligger de ikke-trivielle "
                    "nullene, og de trivielle nullene ligger utenfor. Feilleddet primeError måler hvor "
                    "langt den vektede tellingen av primtall avviker fra det forventede.",
                    "The critical strip is the region 0 < Re s < 1. The non-trivial zeros lie inside it, "
                    "the trivial ones outside. The error term primeError measures how far the weighted "
                    "count of primes deviates from its expected value."),
                "supporting": P(
                    "Støttel-emmaene er stripe- og halvplansavgrensninger og estimater for feilleddet. "
                    "Dataene er gjort tilgjengelige for hver stor x gjennom Data/DataExist, og skalaene "
                    "er fastsatt slik at feilleddet kan kontrolleres.",
                    "The supporting lemmas are strip and half-plane bounds and estimates for the error "
                    "term. The data are made available at every large x through Data/DataExist, and the "
                    "scales are fixed so that the error term can be controlled."),
                "intermediate": P(
                    "Mellomresultatene er de tre hovedteoremene A, B og C: korte former, nok former og "
                    "integrale former. A og B er korte former i Endgame/ShortAndEnough, C er de lange "
                    "integrale formene i Endgame/LongForms. Kort og lang viser til normene og kovolumet "
                    "til theta-løftene.",
                    "The intermediate results are the three main theorems A, B and C: short forms, "
                    "enough forms, and integral forms. A and B are short forms in "
                    "Endgame/ShortAndEnough, C is the long integral forms in Endgame/LongForms. Short "
                    "and long refer to the norms and the covolume of the theta lifts.",
                    ex["star"]),
                "main": P(
                    "Hovedresultatet er ulikheten (⋆), star_inequality, som kombinerer A, B og C, og den "
                    "ensidige grensen eventually_primeError_le_rpow: for 0 < ε < 1/100 er feilleddet "
                    "høyst x^(8ε − 1/2) for alle store x. Det er her halvplanet Re s > 1/2 vinnes.",
                    "The main result is the inequality (⋆), star_inequality, which combines A, B and C, "
                    "and the one-sided bound eventually_primeError_le_rpow: for 0 < ε < 1/100 the error "
                    "term is at most x^(8ε − 1/2) for all large x. This is where the half-plane "
                    "Re s > 1/2 is won."),
                "deps": P(
                    "Del I til V. De tre teoremene bygger på definisjonene i Del I, tallteorien i Del II, "
                    "analysen i Del III og fortsettelsen i Del IV og V.",
                    "Parts I to V. The three theorems build on the definitions of Part I, the number "
                    "theory of Part II, the analysis of Part III and the continuation of Parts IV and V."),
            },
            prem=P(
                "Fordypning: dette er hjertet av beviset. De tre teoremene beskriver to måter å telle "
                "samme objekt på. At de to måtene møtes, er ulikheten (⋆), og hele resten av beviset er "
                "bare å lese ut av den hva den betyr for primtallene.",
                "Deep dive: this is the heart of the proof. The three theorems describe two ways of "
                "counting the same object. That the two ways meet is the inequality (⋆), and the whole "
                "rest of the proof is only to read off what it means for the primes."),
        ),
        dict(
            no="Del VII — Hovedteoremet", en="Part VII — The Main Theorem",
            lede=P(
                "Brolemmaene fra New til Statements, de fem teoremene i Main.lean, og New.grh. "
                "Reduksjonen er gjort i New; Main.lean er bare oversettelsen.",
                "The bridge lemmas from New to Statements, the five theorems of Main.lean, and New.grh. "
                "The reduction is done in New; Main.lean is only the translation."),
            slots={
                "concepts": P(
                    "Brolemmaene knytter reduksjonen i New til de konkrete utsagnene i Statements: at L "
                    "ikke er null for Re s > 1/2, og at nullene i stripa ligger på linja Re s = 1/2. "
                    "Kommentaren øverst i New/Main.lean lister inngangene, hva som kansellerer, skalaene "
                    "og feilleddene.",
                    "The bridge lemmas connect the reduction in New to the concrete statements of "
                    "Statements: that L is non-zero for Re s > 1/2, and that the zeros in the strip lie "
                    "on the line Re s = 1/2. The comment at the top of New/Main.lean lists the inputs, "
                    "what cancels, the scales and the errors.",
                    ex["header"]),
                "supporting": P(
                    "Støttel-emmaene er de siste hjelperesultatene rundt New.grh og omformingene av "
                    "karakterer og moduler som gjør at det generelle tilfellet kan leses av "
                    "halvplansutsagnet.",
                    "The supporting lemmas are the last auxiliary results around New.grh and the "
                    "transformations of characters and moduli that let the general case be read off the "
                    "half-plane statement."),
                "intermediate": P(
                    "Mellomresultatene er New.grh, som sier at ingen Dirichlet-L-funksjon forsvinner for "
                    "Re s > 1/2, med polen s = 1 for den prinsipale karakteren unntatt, samt "
                    "New.zeros_on_line og New.zeta_zeros_on_line som utleder stripteoremene fra det.",
                    "The intermediate results are New.grh, which says that no Dirichlet L-function "
                    "vanishes for Re s > 1/2, with the pole s = 1 of the principal character excepted, "
                    "plus New.zeros_on_line and New.zeta_zeros_on_line which derive the strip theorems "
                    "from it.",
                    ex["grh"]),
                "main": P(
                    "Hovedresultatet er de fem teoremene i Main.lean: riemannHypothesis, "
                    "riemannZeta_eq_zero_re, LFunction_ne_zero_of_half_lt_re, LFunction_eq_zero_re og "
                    "LFunction_eq_zero_re_of_isPrimitive. Alle moduler og alle karakterer dekkes, "
                    "primitive eller ikke.",
                    "The main result is the five theorems of Main.lean: riemannHypothesis, "
                    "riemannZeta_eq_zero_re, LFunction_ne_zero_of_half_lt_re, LFunction_eq_zero_re and "
                    "LFunction_eq_zero_re_of_isPrimitive. All moduli and all characters are covered, "
                    "primitive or not.",
                    ex["main"]),
                "deps": P(
                    "Del I til VI, og særlig ulikheten (⋆) fra Del VI.",
                    "Parts I to VI, and in particular the inequality (⋆) from Part VI."),
            },
            prem=P(
                "Fordypning: de fem teoremene er korte fordi alt arbeidet er gjort i New. Main.lean er "
                "en oversettelse, ikke et bevis. Det er meningen: et kort sluttstykke er lettere å "
                "etterprøve enn et langt.",
                "Deep dive: the five theorems are short because all the work is done in New. Main.lean "
                "is a translation, not a proof. That is deliberate: a short ending is easier to verify "
                "than a long one."),
        ),
        dict(
            no="Del VIII — Verifikasjon", en="Part VIII — Verification",
            lede=P(
                "Kjernen, nanoda, Comparator og aksiomrevisjonen: PrintAxioms.lean, Challenge.lean og "
                "comparator.json. Det nærmeste man kommer en kvittering.",
                "The kernel, nanoda, Comparator and the axiom audit: PrintAxioms.lean, Challenge.lean "
                "and comparator.json. The closest thing to a receipt."),
            slots={
                "concepts": P(
                    "Verifikasjon betyr her tre ting: at hver fil kompilerer med den låste Lean- og "
                    "Mathlib-versjonen uten feil og uten sorry, at hvert bevis er spilt gjennom Leans "
                    "kjerne, og at de fem teoremene bare avhenger av de tre aksiomene.",
                    "Verification here means three things: that every file compiles with the pinned Lean "
                    "and Mathlib versions without errors and without sorry, that every proof is replayed "
                    "through Lean's kernel, and that the five theorems depend only on the three axioms."),
                "supporting": P(
                    "Støttel-emmaene er de kjørbare kontrollene. Challenge.lean uttrykker de fem teoremene "
                    "med sorry i stedet for bevis, og comparator.json setter opp verktøyet Comparator, "
                    "som sammenlikner dem med Main.lean og kontrollerer bevisene på nytt. Ingenting "
                    "importerer Challenge.lean.",
                    "The supporting lemmas are the executable checks. Challenge.lean states the five "
                    "theorems with sorry in place of proofs, and comparator.json sets up the tool "
                    "Comparator, which compares them with Main.lean and checks the proofs again. Nothing "
                    "imports Challenge.lean.",
                    ex["challenge"]),
                "intermediate": P(
                    "Mellomresultatet er aksiomrevisjonen. Skriptet scripts/PrintAxioms.lean skriver ut "
                    "hvilke aksiomer hvert av de fem teoremene avhenger av. Det første svaret er at "
                    "riemannHypothesis avhenger av propext, Classical.choice og Quot.sound.",
                    "The intermediate result is the axiom audit. The script scripts/PrintAxioms.lean "
                    "prints which axioms each of the five theorems depends on. The first answer is that "
                    "riemannHypothesis depends on propext, Classical.choice and Quot.sound.",
                    ex["printaxioms"]),
                "main": P(
                    "Hovedresultatet er at maskinen, ikke en matematiker, har kontrollert beviset. Det er "
                    "både styrken og begrensningen: en kjerne kan ikke overses, men den leser ingen "
                    "kommentarer og ingen guide. Comparatorgodkjenningen og aksiomlista er det nærmeste "
                    "man kommer en kvittering.",
                    "The main result is that a machine, not a mathematician, has checked the proof. That "
                    "is both the strength and the limitation: a kernel cannot be fooled, but it reads no "
                    "comments and no guide. The Comparator acceptance and the axiom list are the closest "
                    "thing to a receipt.",
                    ex["comparator"]),
                "deps": P(
                    "Alle tidligere deler. Verifikasjonen er meningsløs uten beviset den kontrollerer.",
                    "All earlier parts. Verification is meaningless without the proof it checks."),
            },
            prem=P(
                "Fordypning: aksiomlista er kort, men den er ikke tom. Propext, Classical.choice og "
                "Quot.sound er ikke selvfølgelige; de er valg. At de er få og kjente, er det som gjør "
                "resultatet troverdig nok til å leses videre.",
                "Deep dive: the axiom list is short, but it is not empty. Propext, Classical.choice and "
                "Quot.sound are not self-evident; they are choices. That they are few and familiar is "
                "what makes the result credible enough to read on."),
        ),
    ]
