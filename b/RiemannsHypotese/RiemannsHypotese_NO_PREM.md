#### p. 1
# Riemannhypotesen
#### p. 2
## Del I - Statements.lean og
målgrensesnittet
Her legges utsagnene og notasjonen fast: src/Statements.lean og Mathlibs RiemannHypothesis, de tre aksiomene, og grunnlagstypene i Lib/General.
#### p. 3
### Begreper og definisjoner
Beviset er skrevet i Lean 4, et interaktivt bevissystem. Alt innhold er utsagn i Leans typesystem. Fila Statements.lean importerer bare Mathlib og definerer de fire utsagnene som beviset hviler på: RiemannZetaZerosOnLine, DirichletLNonvanishingRightOfHalf, DirichletLZerosOnLine og PrimitiveDirichletLZerosOnLine.
Notasjonen er Mathlib sin: riemannZeta s er Riemanns zeta-funksjon, DirichletCharacter.LFunction χ s er Dirichlet-L-funksjonen for karakteren χ modulo N, og s.re er realdelen til det komplekse tallet s.
moduler: 2 filer · 29 linjer · deklarasjoner: 9
def       RiemannZetaZerosOnLine
def       DirichletLNonvanishingRightOfHalf
def       DirichletLZerosOnLine
def       PrimitiveDirichletLZerosOnLine
#### p. 4
### Støttende lemmaer
Grunnlaget er tre aksiomer: propext, Classical.choice og Quot.sound. Dette er Leans standardaksiomer for ekstensjonalitet, utvalg og kvotienter - ikke matematiske antakelser om primtall eller zeta-funksjonen. Utover dem bruker beviset bare Mathlibs definisjoner. Filene Lib/Speed.lean og Lib/General/LinearAlgebra/Base.lean setter simp-regler og instansprioriteter som gjelder for hele prosjektet; de legger ikke til noe aksiom.
lemmaer i denne delen: 0
#### p. 5
### Mellomliggende teoremer
Målet er allerede kjent for Lean: Mathlib har definert RiemannHypothesis. Beviset må derfor produsere et ledd av nettopp den typen, ikke en egen variant. De fire definisjonene i Statements.lean eksporterer resultatet i en form som kan sammenlignes maskinelt, uavhengig av hvordan selve beviset er skrevet.
teoremer i denne delen: 5
theorem   riemannHypothesis
theorem   riemannZeta_eq_zero_re
theorem   LFunction_ne_zero_of_half_lt_re
theorem   LFunction_eq_zero_re
theorem   LFunction_eq_zero_re_of_isPrimitive
#### p. 6
### Hovedresultater
Hovedresultatet i grunnlaget er at problemet kan formuleres helt presist på forhånd. Før man beviser noe, ser man nøyaktig hva som skal bevises, og hvilke ord som ikke er tillatt å bruke uten definisjon.
Det er denne adskillelsen mellom utsagn og bevis som gjør den senere maskinkontrollen mulig.
#### p. 7
# src/Statements.lean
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
#### p. 8
### Avhengigheter til tidligere kapitler
Ingen. Dette er det første laget, og alt annet bygger på det. Mathlib er den eneste eksterne avhengigheten, og den er låst til en bestemt commit slik at bygget er reproduserbart.
importer fra denne delen: 2 moduler
Mathlib:1
New:1
#### p. 9
## Del I - Grunnlagstyper i Lib/General
Her legges utsagnene og notasjonen fast: src/Statements.lean og Mathlibs RiemannHypothesis, de tre aksiomene, og grunnlagstypene i Lib/General.
#### p. 10
### Begreper og definisjoner
Her ligger de grunnleggende strukturene og klassene i Lib/General - blant dem IsAIC, PadicField og PadicPlace - som fastsetter typene resten av beviset regner i. Underdelen rommer 82 filer med 1041 deklarasjoner.
#### p. 11
src/Lib/General/Algebra/AdicRingHomExt.lean (144L) General lemmas of
commutative and general algebra (textbook or folklore). This file: Abs…
src/Lib/General/Algebra/BlockFittingBound.lean (30L) General lemmas of
commutative and general algebra (textbook or folklore). This file: Fit…
src/Lib/General/Algebra/CechDescent.lean (220L) General lemmas of
commutative and general algebra (textbook or folklore). Part of: Desce…
src/Lib/General/Algebra/DepthBounds.lean (71L) General lemmas of
commutative and general algebra (textbook or folklore). A step of the …
src/Lib/General/Algebra/DisjointUnions.lean (17L) General lemmas of
commutative and general algebra (textbook or folklore).
src/Lib/General/Algebra/FaithfulChar.lean (19L) General lemmas of commutative
and general algebra (textbook or folklore). This file: A f…
src/Lib/General/Algebra/FittingDuality.lean (280L) General lemmas of
commutative and general algebra (textbook or folklore). This file: Rel…
src/Lib/General/Algebra/GeneralisedIndex.lean (41L) General lemmas of
commutative and general algebra (textbook or folklore). This file: Gen…
src/Lib/General/Algebra/InertResidue.lean (32L) A general count of the fixed
points of an involution on a finite field, applied to finit…
src/Lib/General/Algebra/JetChainRule.lean (43L) General lemmas of commutative
and general algebra (textbook or folklore). Chain rule for…
src/Lib/General/Algebra/JetRename.lean (12L) General lemmas of commutative
and general algebra (textbook or folklore). This file: The…
src/Lib/General/Algebra/LatticeComplement.lean (102L) General lemmas of
commutative and general algebra (textbook or folklore). Set-up used by…
src/Lib/General/Algebra/MultivariateHensel lean (24L) General lemmas of
#### p. 12
### Støttende lemmaer
Støttel-emmaene er de elementære lemmaene i Lib/General, 709 i alt, fra isAlgClosed og of_isIntegrallyClosedIn. De er det felles laget som gjør at senere deler kan importere én gang i stedet for å gjenta.
#### p. 13
src/Lib/General/Algebra/AdicRingHomExt.lean (144L) General lemmas of
commutative and general algebra (textbook or folklore). This file: Abs…
src/Lib/General/Algebra/BlockFittingBound.lean (30L) General lemmas of
commutative and general algebra (textbook or folklore). This file: Fit…
src/Lib/General/Algebra/CechDescent.lean (220L) General lemmas of
commutative and general algebra (textbook or folklore). Part of: Desce…
src/Lib/General/Algebra/DepthBounds.lean (71L) General lemmas of
commutative and general algebra (textbook or folklore). A step of the …
src/Lib/General/Algebra/DisjointUnions.lean (17L) General lemmas of
commutative and general algebra (textbook or folklore).
src/Lib/General/Algebra/FaithfulChar.lean (19L) General lemmas of commutative
and general algebra (textbook or folklore). This file: A f…
src/Lib/General/Algebra/FittingDuality.lean (280L) General lemmas of
commutative and general algebra (textbook or folklore). This file: Rel…
src/Lib/General/Algebra/GeneralisedIndex.lean (41L) General lemmas of
commutative and general algebra (textbook or folklore). This file: Gen…
src/Lib/General/Algebra/InertResidue.lean (32L) A general count of the fixed
points of an involution on a finite field, applied to finit…
src/Lib/General/Algebra/JetChainRule.lean (43L) General lemmas of commutative
and general algebra (textbook or folklore). Chain rule for…
src/Lib/General/Algebra/JetRename.lean (12L) General lemmas of commutative
and general algebra (textbook or folklore). This file: The…
src/Lib/General/Algebra/LatticeComplement.lean (102L) General lemmas of
commutative and general algebra (textbook or folklore). Set-up used by…
src/Lib/General/Algebra/MultivariateHensel lean (24L) General lemmas of
#### p. 14
### Mellomliggende teoremer
Denne underdelen har ingen teoremer av sine egne (0 teoremer).
Arbeidet er typer og lemmaer; det mellomliggende nivået er tomt fordi ingenting her er et selvstendig resultat.
#### p. 15
src/Lib/General/Algebra/AdicRingHomExt.lean (144L) General lemmas of
commutative and general algebra (textbook or folklore). This file: Abs…
src/Lib/General/Algebra/BlockFittingBound.lean (30L) General lemmas of
commutative and general algebra (textbook or folklore). This file: Fit…
src/Lib/General/Algebra/CechDescent.lean (220L) General lemmas of
commutative and general algebra (textbook or folklore). Part of: Desce…
src/Lib/General/Algebra/DepthBounds.lean (71L) General lemmas of
commutative and general algebra (textbook or folklore). A step of the …
src/Lib/General/Algebra/DisjointUnions.lean (17L) General lemmas of
commutative and general algebra (textbook or folklore).
src/Lib/General/Algebra/FaithfulChar.lean (19L) General lemmas of commutative
and general algebra (textbook or folklore). This file: A f…
src/Lib/General/Algebra/FittingDuality.lean (280L) General lemmas of
commutative and general algebra (textbook or folklore). This file: Rel…
src/Lib/General/Algebra/GeneralisedIndex.lean (41L) General lemmas of
commutative and general algebra (textbook or folklore). This file: Gen…
src/Lib/General/Algebra/InertResidue.lean (32L) A general count of the fixed
points of an involution on a finite field, applied to finit…
src/Lib/General/Algebra/JetChainRule.lean (43L) General lemmas of commutative
and general algebra (textbook or folklore). Chain rule for…
src/Lib/General/Algebra/JetRename.lean (12L) General lemmas of commutative
and general algebra (textbook or folklore). This file: The…
src/Lib/General/Algebra/LatticeComplement.lean (102L) General lemmas of
commutative and general algebra (textbook or folklore). Set-up used by…
src/Lib/General/Algebra/MultivariateHensel lean (24L) General lemmas of
#### p. 16
### Hovedresultater
Hovedresultatet er at basistypene og instansene står ferdig: en felles basis, med bare Lib selv (89 moduler) og Mathlib (1 modul) som avhengigheter.
#### p. 17
# src/Lib/General/LinearAlgebra/Base.lean
import Mathlib
/-! General lemmas of linear algebra and matrices (textbook or folklore).
This file: Instance priorities, shortcut instances, simp set-up; Mathlib matrix lemmas
restated with
classical decidability. -/
/-- The proposition that α is empty, that is, has no elements; a synonym for `IsEmpty
α`. -/
def IsVoid := IsEmpty
@[simp 1001] lemma isEmpty_iff_isVoid α : IsEmpty α ↔ IsVoid α := .rfl
attribute [instance 20] MonTypeEquivalenceMon.monMonoid
CommMonTypeEquivalenceCommMon.commMonCommMonoid
GrpTypeEquivalenceGrp.grpGroup
IsPurelyInseparable.isIntegral
NonUnitalNonAssocSemiring.toAddCommMonoid
IsDedekindDomain.toIsDomain SetLike.GradeZero.instCommSemiring
SetLike.GradeZero.instMonoid
SetLike.GradeZero.instSemiring SetLike.GradeZero.instRing
SetLike.GradeZero.instCommRing
SetLike.GradeZero.instCommMonoid MulSemiringAction.toDistribMulAction
AddQuantale.instAddLeftMono
AddQuantale instAddRightMono LieAdmissibleAlgebra toModule
#### p. 18
### Avhengigheter til tidligere kapitler
Ingen. Dette er det første laget i Lib, og alt annet bygger på det.
importer fra denne delen: 90 moduler
Lib:89
Mathlib:1
#### p. 19
## Del II - Aritmetikk, primtall,
multiplikative funksjoner
Dirichlet-karakterer, primtall og multiplikative funksjoner, og bakgrunnsresultatene i src/Lib som mangler i Mathlib: ClassField, Cyclotomic, GaloisRep og CM.
#### p. 20
### Begreper og definisjoner
Dirichlet-karakterer modulo N, den multiplikative gruppen (Z/NZ)*, primtall og multiplikative funksjoner. En karakter χ løftes til alle moduler som er multipla av N, og en karakter er primitiv når den ikke faktoriserer gjennom en ekte divisor. Disse begrepene er rammen rundt både zeta og L-funksjonene.
#### p. 21
src/Lib/CM/FormalGroup/FormalHeight.lean (204L) Known result: Height of the
formal group of a CM curve. Only upper bounds are given here…
src/Lib/CM/Genus/QuadraticZeta.lean (76L) Known result: the class number of
an imaginary quadratic field of prime discriminant is …
src/Lib/CM/KroneckerLimit/LogTheta.lean (178L) Known result: Kronecker's
first limit formula. It is stated here with the discriminant, …
src/Lib/CM/LocalHeight/EulerAdditionFormula.lean (50L) Part of: Local heights
and Tate's trick; integrality of CM theta functions and torsiontr…
src/Lib/CM/LocalHeight/IntegralParameter.lean (306L) Local heights and Tate's
trick, and integrality of CM theta functions and torsion transl…
src/Lib/CM/LocalHeight/IsogenyIntegrality.lean (165L) Supporting lemmas
(textbook or folklore). Part of: Local heights and Tate's trick; integ…
src/Lib/CM/MainTheorem/ConjugateCurve.lean (109L) Part of: Main theorem of
complex multiplication for elliptic curves, soft form (known re…
src/Lib/CM/Reciprocity/SemilinearWeilLaw.lean (79L) Known result: the Galois
action on CM theta functions and on the finite Weil representat…
src/Lib/CM/Sigma/CurveTheta.lean (390L) Known result: sigma and theta
functions of a lattice, addition and doubling formulas, an…
src/Lib/CM/Sigma/PadicSeriesDefs.lean (128L) Supporting lemmas (textbook or
folklore). Part of: Sigma and theta functions of a lattic…
src/Lib/CM/Sigma/SigmaFunction.lean (183L) Part of: Sigma and theta functions
of a lattice, addition and doubling formulas, uniform…
src/Lib/Cyclotomic/Kolyvagin/ComponentBound.lean (452L) Known result:
Stickelberger annihilation and the Kolyvagin-Rubin bound for odd twistedco…
src/Lib/Cyclotomic/Kolyvagin/Components lean (34L) Part of: Stickelberger
#### p. 22
### Støttende lemmaer
src/Lib samler bakgrunnsresultater som mangler i Mathlib, i den formen som trengs her. Det spenner fra klasseteorifelt (ClassField, Cyclotomic, CM) til Galoisrepresentasjoner av egenformer (GaloisRep), og videre til elementær tallteori og multiplikative funksjoner. Lib er selvstendig: det importerer ingenting fra New.
#### p. 23
src/Lib/CM/FormalGroup/FormalHeight.lean (204L) Known result: Height of the
formal group of a CM curve. Only upper bounds are given here…
src/Lib/CM/Genus/QuadraticZeta.lean (76L) Known result: the class number of
an imaginary quadratic field of prime discriminant is …
src/Lib/CM/KroneckerLimit/LogTheta.lean (178L) Known result: Kronecker's
first limit formula. It is stated here with the discriminant, …
src/Lib/CM/LocalHeight/EulerAdditionFormula.lean (50L) Part of: Local heights
and Tate's trick; integrality of CM theta functions and torsiontr…
src/Lib/CM/LocalHeight/IntegralParameter.lean (306L) Local heights and Tate's
trick, and integrality of CM theta functions and torsion transl…
src/Lib/CM/LocalHeight/IsogenyIntegrality.lean (165L) Supporting lemmas
(textbook or folklore). Part of: Local heights and Tate's trick; integ…
src/Lib/CM/MainTheorem/ConjugateCurve.lean (109L) Part of: Main theorem of
complex multiplication for elliptic curves, soft form (known re…
src/Lib/CM/Reciprocity/SemilinearWeilLaw.lean (79L) Known result: the Galois
action on CM theta functions and on the finite Weil representat…
src/Lib/CM/Sigma/CurveTheta.lean (390L) Known result: sigma and theta
functions of a lattice, addition and doubling formulas, an…
src/Lib/CM/Sigma/PadicSeriesDefs.lean (128L) Supporting lemmas (textbook or
folklore). Part of: Sigma and theta functions of a lattic…
src/Lib/CM/Sigma/SigmaFunction.lean (183L) Part of: Sigma and theta functions
of a lattice, addition and doubling formulas, uniform…
src/Lib/Cyclotomic/Kolyvagin/ComponentBound.lean (452L) Known result:
Stickelberger annihilation and the Kolyvagin-Rubin bound for odd twistedco…
src/Lib/Cyclotomic/Kolyvagin/Components lean (34L) Part of: Stickelberger
#### p. 24
### Mellomliggende teoremer
Mellomlaget består av karakterbegrensninger og aritmetiske lemmaer: begrensninger på summer over enheter, på Steinberg-stil theta-løft, og på den aritmetiske oppførselen til modulene som er involvert. De er kjent i litteraturen, men ikke i Mathlib, og må derfor bevises her.
#### p. 25
src/Lib/CM/FormalGroup/FormalHeight.lean (204L) Known result: Height of the
formal group of a CM curve. Only upper bounds are given here…
src/Lib/CM/Genus/QuadraticZeta.lean (76L) Known result: the class number of
an imaginary quadratic field of prime discriminant is …
src/Lib/CM/KroneckerLimit/LogTheta.lean (178L) Known result: Kronecker's
first limit formula. It is stated here with the discriminant, …
src/Lib/CM/LocalHeight/EulerAdditionFormula.lean (50L) Part of: Local heights
and Tate's trick; integrality of CM theta functions and torsiontr…
src/Lib/CM/LocalHeight/IntegralParameter.lean (306L) Local heights and Tate's
trick, and integrality of CM theta functions and torsion transl…
src/Lib/CM/LocalHeight/IsogenyIntegrality.lean (165L) Supporting lemmas
(textbook or folklore). Part of: Local heights and Tate's trick; integ…
src/Lib/CM/MainTheorem/ConjugateCurve.lean (109L) Part of: Main theorem of
complex multiplication for elliptic curves, soft form (known re…
src/Lib/CM/Reciprocity/SemilinearWeilLaw.lean (79L) Known result: the Galois
action on CM theta functions and on the finite Weil representat…
src/Lib/CM/Sigma/CurveTheta.lean (390L) Known result: sigma and theta
functions of a lattice, addition and doubling formulas, an…
src/Lib/CM/Sigma/PadicSeriesDefs.lean (128L) Supporting lemmas (textbook or
folklore). Part of: Sigma and theta functions of a lattic…
src/Lib/CM/Sigma/SigmaFunction.lean (183L) Part of: Sigma and theta functions
of a lattice, addition and doubling formulas, uniform…
src/Lib/Cyclotomic/Kolyvagin/ComponentBound.lean (452L) Known result:
Stickelberger annihilation and the Kolyvagin-Rubin bound for odd twistedco…
src/Lib/Cyclotomic/Kolyvagin/Components lean (34L) Part of: Stickelberger
#### p. 26
### Hovedresultater
Hovedresultatet er at alle moduler N ≥ 1 og alle karakterer dekkes, primitive eller ikke. Beviset skiller ikke ut et spesialtilfelle for å slippe unna: den generelle formen må holdes helt fram til det siste teoremet.
#### p. 27
# src/Lib/General/NumberTheory/QuadField.lean
import Lib.General.Analysis.ZpowSum
import Lib.General.NumberTheory.Embeddings
/-! General lemmas of algebraic number theory (textbook or folklore).
This file: Imaginary quadratic field Q(√-d): degree, CM structure, integers, different,
quadratic
character. -/
noncomputable section
open NumberField Complex Polynomial InfinitePlace Module IntermediateField
AddChar
instance (d : Nat.Primes) : Fact d.1.Prime := ⟨d.2⟩
variable {N} [NeZero N] (χ : DirichletCharacter ℂ N) (d : ℕ ) [Fact d.Prime]
/-- The Legendre symbol (·/d) as an integer-valued Dirichlet character modulo the
prime d; for d
≡ 3 mod 4 it is the character χ_K of K = ℚ (√−d). -/
def chiK : DirichletCharacter ℤ d := open Calc in quadraticChar _
#### p. 28
### Avhengigheter til tidligere kapitler
Del I. Alt i denne delen bygger på utsagnene og notasjonen som ble fastsatt der.
importer fra denne delen: 38 moduler
Lib:38
#### p. 29
## Del II - Dirichlet-karakterer og grenser
Dirichlet-karakterer, primtall og multiplikative funksjoner, og bakgrunnsresultatene i src/Lib som mangler i Mathlib: ClassField, Cyclotomic, GaloisRep og CM.
#### p. 30
### Begreper og definisjoner
Underdelen bygger på karakter- og Frobenius-objektene i ClassField og GaloisRep: strukturen FrobeniusDatum, filtrene mostFrobenii og mostFrobeniiAt, og karakterene som løftes mellom moduler. 87 filer og 858 deklarasjoner.
#### p. 31
src/Lib/ClassField/Chebotarev/FrobeniusFilter.lean (83L) Known result:
Chebotarev's density theorem, existence form. Only existence is proved, na…
src/Lib/ClassField/GaloisCohomology/ContinuousCocycles.lean (63L) Part of:
Galois cohomology in degrees ≤ 2: Shapiro, Hilbert 90, Kummer, symbols,
Herbran…
src/Lib/ClassField/GaloisCohomology/CupProduct.lean (89L) Part of: Galois
cohomology in degrees ≤ 2: Shapiro, Hilbert 90, Kummer, symbols, Herbran…
src/Lib/ClassField/GaloisCohomology/CyclicClass.lean (49L) Part of: Galois
cohomology in degrees ≤ 2: Shapiro, Hilbert 90, Kummer, symbols, Herbran…
src/Lib/ClassField/GaloisCohomology/CyclicNorm.lean (167L) Known result:
Galois cohomology in degrees ≤ 2, covering Shapiro, Hilbert 90, Kummer, sy…
src/Lib/ClassField/GaloisCohomology/DiscreteUnits.lean (239L) Part of: Galois
cohomology in degrees ≤ 2: Shapiro, Hilbert 90, Kummer, symbols, Herbran…
src/Lib/ClassField/GaloisCohomology/SylowReduction.lean (175L) Part of:
Galois cohomology in degrees ≤ 2: Shapiro, Hilbert 90, Kummer, symbols,
Herbran…
src/Lib/ClassField/GaloisCohomology/TameCocycles.lean (84L) Part of: Galois
cohomology in degrees ≤ 2: Shapiro, Hilbert 90, Kummer, symbols, Herbran…
src/Lib/ClassField/Global/AlbertBrauerHasseNoether.lean (294L) Known result:
Global class field theory, covering Albert-Brauer-Hasse-Noether, reciproci…
src/Lib/ClassField/Global/ArtinReciprocity.lean (141L) Part of: Global class field
theory: Albert-Brauer-Hasse-Noether, reciprocity, existence,…
src/Lib/ClassField/Global/Avatars.lean (267L) Part of: Global class field theory:
Albert-Brauer-Hasse-Noether, reciprocity, existence,…
src/Lib/ClassField/Global/CMNorms lean (78L) Part of: Global class field theory:
#### p. 32
### Støttende lemmaer
Støttel-emmaene er de 614 lemmaene som bærer grenseargumentene, blant dem chebotarev og tendsto_mostFrobeniiAt. De gir fordelingen av Frobenius-elementer og de summerte grensene karakterene trenger.
#### p. 33
src/Lib/ClassField/Chebotarev/FrobeniusFilter.lean (83L) Known result:
Chebotarev's density theorem, existence form. Only existence is proved, na…
src/Lib/ClassField/GaloisCohomology/ContinuousCocycles.lean (63L) Part of:
Galois cohomology in degrees ≤ 2: Shapiro, Hilbert 90, Kummer, symbols,
Herbran…
src/Lib/ClassField/GaloisCohomology/CupProduct.lean (89L) Part of: Galois
cohomology in degrees ≤ 2: Shapiro, Hilbert 90, Kummer, symbols, Herbran…
src/Lib/ClassField/GaloisCohomology/CyclicClass.lean (49L) Part of: Galois
cohomology in degrees ≤ 2: Shapiro, Hilbert 90, Kummer, symbols, Herbran…
src/Lib/ClassField/GaloisCohomology/CyclicNorm.lean (167L) Known result:
Galois cohomology in degrees ≤ 2, covering Shapiro, Hilbert 90, Kummer, sy…
src/Lib/ClassField/GaloisCohomology/DiscreteUnits.lean (239L) Part of: Galois
cohomology in degrees ≤ 2: Shapiro, Hilbert 90, Kummer, symbols, Herbran…
src/Lib/ClassField/GaloisCohomology/SylowReduction.lean (175L) Part of:
Galois cohomology in degrees ≤ 2: Shapiro, Hilbert 90, Kummer, symbols,
Herbran…
src/Lib/ClassField/GaloisCohomology/TameCocycles.lean (84L) Part of: Galois
cohomology in degrees ≤ 2: Shapiro, Hilbert 90, Kummer, symbols, Herbran…
src/Lib/ClassField/Global/AlbertBrauerHasseNoether.lean (294L) Known result:
Global class field theory, covering Albert-Brauer-Hasse-Noether, reciproci…
src/Lib/ClassField/Global/ArtinReciprocity.lean (141L) Part of: Global class field
theory: Albert-Brauer-Hasse-Noether, reciprocity, existence,…
src/Lib/ClassField/Global/Avatars.lean (267L) Part of: Global class field theory:
Albert-Brauer-Hasse-Noether, reciprocity, existence,…
src/Lib/ClassField/Global/CMNorms lean (78L) Part of: Global class field theory:
#### p. 34
### Mellomliggende teoremer
Det ene mellomliggende teoremet er card_mul_pow_le, en grense på kardinaliteten til en modul som er uramifisert utenfor primtallene som deler N og fiksert av kompleks konjugasjon.
#### p. 35
src/Lib/ClassField/Chebotarev/FrobeniusFilter.lean (83L) Known result:
Chebotarev's density theorem, existence form. Only existence is proved, na…
src/Lib/ClassField/GaloisCohomology/ContinuousCocycles.lean (63L) Part of:
Galois cohomology in degrees ≤ 2: Shapiro, Hilbert 90, Kummer, symbols,
Herbran…
src/Lib/ClassField/GaloisCohomology/CupProduct.lean (89L) Part of: Galois
cohomology in degrees ≤ 2: Shapiro, Hilbert 90, Kummer, symbols, Herbran…
src/Lib/ClassField/GaloisCohomology/CyclicClass.lean (49L) Part of: Galois
cohomology in degrees ≤ 2: Shapiro, Hilbert 90, Kummer, symbols, Herbran…
src/Lib/ClassField/GaloisCohomology/CyclicNorm.lean (167L) Known result:
Galois cohomology in degrees ≤ 2, covering Shapiro, Hilbert 90, Kummer, sy…
src/Lib/ClassField/GaloisCohomology/DiscreteUnits.lean (239L) Part of: Galois
cohomology in degrees ≤ 2: Shapiro, Hilbert 90, Kummer, symbols, Herbran…
src/Lib/ClassField/GaloisCohomology/SylowReduction.lean (175L) Part of:
Galois cohomology in degrees ≤ 2: Shapiro, Hilbert 90, Kummer, symbols,
Herbran…
src/Lib/ClassField/GaloisCohomology/TameCocycles.lean (84L) Part of: Galois
cohomology in degrees ≤ 2: Shapiro, Hilbert 90, Kummer, symbols, Herbran…
src/Lib/ClassField/Global/AlbertBrauerHasseNoether.lean (294L) Known result:
Global class field theory, covering Albert-Brauer-Hasse-Noether, reciproci…
src/Lib/ClassField/Global/ArtinReciprocity.lean (141L) Part of: Global class field
theory: Albert-Brauer-Hasse-Noether, reciprocity, existence,…
src/Lib/ClassField/Global/Avatars.lean (267L) Part of: Global class field theory:
Albert-Brauer-Hasse-Noether, reciprocity, existence,…
src/Lib/ClassField/Global/CMNorms lean (78L) Part of: Global class field theory:
#### p. 36
### Hovedresultater
Hovedresultatet er at karaktergrensene holdes for alle moduler og alle karakterer, primitive eller ikke - det generelle tilfellet, ikke et spesialtilfelle.
#### p. 37
# src/Lib/ClassField/Global/AlbertBrauerHasseNoether.lean
import Lib.Adelic.Adeles.NormAbsValue
import Lib.ClassField.HeckeL.HeckeContinuation
import Lib.ClassField.Local.ArtinMapAtPlace
/-! Known result: Global class field theory, covering Albert-Brauer-Hasse-Noether,
reciprocity,
existence and norms. Only finite ideles are used, real places are handled by total
positivity, and
existence is proved only for totally complex fields. Reciprocity starts from
cyclotomic characters
of prime conductor, and the auxiliary character is chosen by B. H. Neumann's
covering lemma. Source:
J. S. Milne, Class Field Theory (v4.03, 2020), VI 4.9, VII 4-9, VIII 4; Tate, Global
class field
theory, in Cassels-Fröhlich 1967, ch. VII; H. Hasse, Die Struktur der R. Brauerschen
Algebrenklassengruppe, Math. Ann. 107 (1933) (reciprocity from the sum
formula).
Analytic second inequality for norm index; primes of degree one in every coset.
Global Artin map as
product of local symbols: continuity, norm compatibility, splitting of places.
Albert-Brauer-Hasse-Noether: locally trivial Brauer classes vanish; Artin symbol kills
norms. -/
#### p. 38
### Avhengigheter til tidligere kapitler
Del I. Alt her bygger på utsagnene og notasjonen som ble fastsatt der (138 avhengigheter, alle i Lib).
importer fra denne delen: 138 moduler
Lib:138
#### p. 39
## Del II - Stepanov- og theta-løft-aritmetikk
Dirichlet-karakterer, primtall og multiplikative funksjoner, og bakgrunnsresultatene i src/Lib som mangler i Mathlib: ClassField, Cyclotomic, GaloisRep og CM.
#### p. 40
### Begreper og definisjoner
Underdelen definerer det aritmetiske maskineriet for theta-løftene: IndexDvd, HasType og Kernel.raises. 22 filer, 2939 linjer, 158 deklarasjoner.
#### p. 41
src/New/Core/ClassCountBound.lean (37L) Part of: Reduction theory:
Mahler-Godement compactness, finite covolume, adelic Minkowsk…
src/New/Core/ModuleIndex.lean (73L) General lemmas on `IndexDvd` and
`HasType`: bookkeeping for the index of a submodule. Pa…
src/New/Curve/ConjugateGenerator.lean (85L) Known results stated on this
proof's data: Galois action on CM theta functions and on th…
src/New/Curve/ConjugatesOfJets.lean (225L) Also holds known results stated on
this proof's data: Galois action on CM theta function…
src/New/Curve/DepthPairs.lean (146L) Part of: Some jet is no more divisible than
predicted (see New.Rows.GluedFormTheta). Thi…
src/New/Curve/FormalParameter.lean (248L) Normal form of theta series at
non-split primes. For p inert or ramified in K, a rescale…
src/New/Curve/FrameSections.lean (126L) Tight frames and an integral standard
theta function. The lattice of the standard theta …
src/New/Curve/IntegralVacuum.lean (98L) Part of: Tight frames and an integral
standard theta function (see New.Curve.FrameSectio…
src/New/Curve/JetDivisibility.lean (111L) Divisibility of matrix jets at non-split
primes. The jet of a series Θ along a polynomia…
src/New/Curve/KatzDivisibility.lean (42L) Known results stated on this proof's
data: Sharpness of Katz's divisibility for invarian…
src/New/Curve/LiveSum.lean (102L) Part of: Divisibility of the chain of theta lifts
at each prime (seeNew.Columns.LocalSta…
src/New/Curve/PeriodDefs.lean (51L) Set-up for this proof: records of the data and
parameters of this proof, names for its o…
src/New/Curve/ThetaProducts lean (143L) Part of: Normal form of theta series at
#### p. 42
### Støttende lemmaer
Støttel-emmaene er 105 lemmaer om indekser og klasser, blant dem Space.card_classes_le, IndexDvd.comap og IndexDvd.trans. De viser at indeksbetingelsene arves og komponeres.
#### p. 43
src/New/Core/ClassCountBound.lean (37L) Part of: Reduction theory:
Mahler-Godement compactness, finite covolume, adelic Minkowsk…
src/New/Core/ModuleIndex.lean (73L) General lemmas on `IndexDvd` and
`HasType`: bookkeeping for the index of a submodule. Pa…
src/New/Curve/ConjugateGenerator.lean (85L) Known results stated on this
proof's data: Galois action on CM theta functions and on th…
src/New/Curve/ConjugatesOfJets.lean (225L) Also holds known results stated on
this proof's data: Galois action on CM theta function…
src/New/Curve/DepthPairs.lean (146L) Part of: Some jet is no more divisible than
predicted (see New.Rows.GluedFormTheta). Thi…
src/New/Curve/FormalParameter.lean (248L) Normal form of theta series at
non-split primes. For p inert or ramified in K, a rescale…
src/New/Curve/FrameSections.lean (126L) Tight frames and an integral standard
theta function. The lattice of the standard theta …
src/New/Curve/IntegralVacuum.lean (98L) Part of: Tight frames and an integral
standard theta function (see New.Curve.FrameSectio…
src/New/Curve/JetDivisibility.lean (111L) Divisibility of matrix jets at non-split
primes. The jet of a series Θ along a polynomia…
src/New/Curve/KatzDivisibility.lean (42L) Known results stated on this proof's
data: Sharpness of Katz's divisibility for invarian…
src/New/Curve/LiveSum.lean (102L) Part of: Divisibility of the chain of theta lifts
at each prime (seeNew.Columns.LocalSta…
src/New/Curve/PeriodDefs.lean (51L) Set-up for this proof: records of the data and
parameters of this proof, names for its o…
src/New/Curve/ThetaProducts lean (143L) Part of: Normal form of theta series at
#### p. 44
### Mellomliggende teoremer
Ingen egne teoremer (0 teoremer) - dette er bakgrunnslemmaer som senere deler bruker, ikke et selvstendig resultat.
#### p. 45
src/New/Core/ClassCountBound.lean (37L) Part of: Reduction theory:
Mahler-Godement compactness, finite covolume, adelic Minkowsk…
src/New/Core/ModuleIndex.lean (73L) General lemmas on `IndexDvd` and
`HasType`: bookkeeping for the index of a submodule. Pa…
src/New/Curve/ConjugateGenerator.lean (85L) Known results stated on this
proof's data: Galois action on CM theta functions and on th…
src/New/Curve/ConjugatesOfJets.lean (225L) Also holds known results stated on
this proof's data: Galois action on CM theta function…
src/New/Curve/DepthPairs.lean (146L) Part of: Some jet is no more divisible than
predicted (see New.Rows.GluedFormTheta). Thi…
src/New/Curve/FormalParameter.lean (248L) Normal form of theta series at
non-split primes. For p inert or ramified in K, a rescale…
src/New/Curve/FrameSections.lean (126L) Tight frames and an integral standard
theta function. The lattice of the standard theta …
src/New/Curve/IntegralVacuum.lean (98L) Part of: Tight frames and an integral
standard theta function (see New.Curve.FrameSectio…
src/New/Curve/JetDivisibility.lean (111L) Divisibility of matrix jets at non-split
primes. The jet of a series Θ along a polynomia…
src/New/Curve/KatzDivisibility.lean (42L) Known results stated on this proof's
data: Sharpness of Katz's divisibility for invarian…
src/New/Curve/LiveSum.lean (102L) Part of: Divisibility of the chain of theta lifts
at each prime (seeNew.Columns.LocalSta…
src/New/Curve/PeriodDefs.lean (51L) Set-up for this proof: records of the data and
parameters of this proof, names for its o…
src/New/Curve/ThetaProducts lean (143L) Part of: Normal form of theta series at
#### p. 46
### Hovedresultater
Hovedresultatet er at theta-løft-aritmetikken er tilgjengelig i den formen reduksjonen i New trenger.
#### p. 47
# src/New/Curve/FormalParameter.lean
import Lib.General.Algebra.DepthBounds
import Lib.CM.FormalGroup.FormalHeight
/-! Normal form of theta series at non-split primes. For p inert or ramified in K, a
rescaled
product of CM theta functions is integral wherever the couplings of Frobenius
powers of a variable
with its partners vanish modulo the prime, and for inert p it is an integral series times
one
exponential with unit couplings; this gives both bounds for jet valuations.
Denominators of theta
for one CM curve at inert p, led by degree p+1, are known. Related work:
Bannai-Kobayashi, Algebraic
theta functions and Eisenstein-Kronecker numbers (arXiv v1, Thm 4.1), 2006;
Bannai-Kobayashi-Yasuda,
Radius of convergence of the p-adic sigma function, 2017; Katz, Divisibilities,
congruences, and
Cartier duality, 1981.
This file: Jets of products of torsion translates of theta are integral after scaling.
Valuations of
coefficients of log theta: only two degrees keep a denominator. Property: series
integral on
substitutions killing the Frobenius couplings Good formal parameter and
#### p. 48
### Avhengigheter til tidligere kapitler
Del I, og aritmetikken bygger dels på New selv (21 moduler) og dels på Lib (12 moduler).
importer fra denne delen: 33 moduler
New:21
Lib:12
#### p. 49
## Del III - Kompleks analyse og normer
Komplekse tall, holomorfe funksjoner og de vekst- og avgrensningsestimatene beviset trenger, samlet i src/Lib/Analytic og nabofilene.
#### p. 50
### Begreper og definisjoner
Komplekse tall, holomorfe og meromorfe funksjoner, normer, vekst og avgrensning. Realdelen s.re og imaginærdelen s.im bestemmer hvor i planet man står, og konvergensområdene deles av linja Re s = 1 og den kritiske stripa 0 < Re s < 1.
#### p. 51
src/Lib/Analytic/DirichletTheta/MellinTheta.lean (178L) Known result: the
transformation formula and the Mellin transform of the theta series of…
src/Lib/Analytic/Landau/PolarLandau.lean (136L) Known result: Landau's lemma
on Dirichlet integrals of one sign. The form here allows re…
src/Lib/Analytic/PolyaVinogradov/PolyaVinogradov.lean (63L) Known result: the
Pólya-Vinogradov inequality for sums of a non-principal Dirichlet char…
src/Lib/Analytic/Primes/AuxiliaryPrimes.lean (119L) Known result: A prime in a
long window (weak form of the Siegel-Walfisz theorem). From a…
src/Lib/Analytic/QuadraticTwist/ZeroFreeTwist.lean (206L) Known result: Zero
density for quadratic twists by mean values over real characters. Thi…
src/Lib/General/Analysis/FundamentalDomain.lean (132L) General lemmas of real
and complex analysis (textbook or folklore). This file: Fourier i…
src/Lib/General/Analysis/HolomorphicIntegral.lean (123L) General lemmas of real
and complex analysis (textbook or folklore). This file: Holomorph…
src/Lib/General/Analysis/OstrowskiTaussky.lean (106L) General lemmas of real
and complex analysis (textbook or folklore). This file: Elementar…
src/Lib/General/Analysis/ZpowSum.lean (91L) General lemmas (textbook or
folklore) of algebraic number theory, commutative algebra an…
src/Lib/General/Measure/HaarModulus.lean (111L) General lemmas of measure
and integration (textbook or folklore). General lemmas of comm…
src/Lib/General/Measure/Place.lean (242L) General lemmas of measure and
integration (textbook or folklore). This file: Leray measu…
src/Lib/General/Measure/SubgroupIntegral.lean (75L) General lemmas of measure
and integration (textbook or folklore). Part of: Invariant int…
moduler: 12 filer 1582 linjer deklarasjoner: 152
#### p. 52
### Støttende lemmaer
src/Lib/Analytic og nabofilene samler kompleksanalytiske resultater som Mathlib mangler, i den formen beviset trenger. Det gjelder integrasjon langs konturer, holomorfi på områder, og de eksakte vekstestimatene som senere skal summeres til et feilledd.
#### p. 53
src/Lib/Analytic/DirichletTheta/MellinTheta.lean (178L) Known result: the
transformation formula and the Mellin transform of the theta series of…
src/Lib/Analytic/Landau/PolarLandau.lean (136L) Known result: Landau's lemma
on Dirichlet integrals of one sign. The form here allows re…
src/Lib/Analytic/PolyaVinogradov/PolyaVinogradov.lean (63L) Known result: the
Pólya-Vinogradov inequality for sums of a non-principal Dirichlet char…
src/Lib/Analytic/Primes/AuxiliaryPrimes.lean (119L) Known result: A prime in a
long window (weak form of the Siegel-Walfisz theorem). From a…
src/Lib/Analytic/QuadraticTwist/ZeroFreeTwist.lean (206L) Known result: Zero
density for quadratic twists by mean values over real characters. Thi…
src/Lib/General/Analysis/FundamentalDomain.lean (132L) General lemmas of real
and complex analysis (textbook or folklore). This file: Fourier i…
src/Lib/General/Analysis/HolomorphicIntegral.lean (123L) General lemmas of real
and complex analysis (textbook or folklore). This file: Holomorph…
src/Lib/General/Analysis/OstrowskiTaussky.lean (106L) General lemmas of real
and complex analysis (textbook or folklore). This file: Elementar…
src/Lib/General/Analysis/ZpowSum.lean (91L) General lemmas (textbook or
folklore) of algebraic number theory, commutative algebra an…
src/Lib/General/Measure/HaarModulus.lean (111L) General lemmas of measure
and integration (textbook or folklore). General lemmas of comm…
src/Lib/General/Measure/Place.lean (242L) General lemmas of measure and
integration (textbook or folklore). This file: Leray measu…
src/Lib/General/Measure/SubgroupIntegral.lean (75L) General lemmas of measure
and integration (textbook or folklore). Part of: Invariant int…
lemmaer i denne delen: 115
#### p. 54
### Mellomliggende teoremer
Mellomresultatene er analytiske og integrale vekstestimater som støtter argumentet. De er ikke selvstendige teoremer om zeta, men verktøy: en funksjon som vokser kontrollert kan fortsettes, og et integral som er lite kan ignoreres i grensen.
#### p. 55
src/Lib/Analytic/DirichletTheta/MellinTheta.lean (178L) Known result: the
transformation formula and the Mellin transform of the theta series of…
src/Lib/Analytic/Landau/PolarLandau.lean (136L) Known result: Landau's lemma
on Dirichlet integrals of one sign. The form here allows re…
src/Lib/Analytic/PolyaVinogradov/PolyaVinogradov.lean (63L) Known result: the
Pólya-Vinogradov inequality for sums of a non-principal Dirichlet char…
src/Lib/Analytic/Primes/AuxiliaryPrimes.lean (119L) Known result: A prime in a
long window (weak form of the Siegel-Walfisz theorem). From a…
src/Lib/Analytic/QuadraticTwist/ZeroFreeTwist.lean (206L) Known result: Zero
density for quadratic twists by mean values over real characters. Thi…
src/Lib/General/Analysis/FundamentalDomain.lean (132L) General lemmas of real
and complex analysis (textbook or folklore). This file: Fourier i…
src/Lib/General/Analysis/HolomorphicIntegral.lean (123L) General lemmas of real
and complex analysis (textbook or folklore). This file: Holomorph…
src/Lib/General/Analysis/OstrowskiTaussky.lean (106L) General lemmas of real
and complex analysis (textbook or folklore). This file: Elementar…
src/Lib/General/Analysis/ZpowSum.lean (91L) General lemmas (textbook or
folklore) of algebraic number theory, commutative algebra an…
src/Lib/General/Measure/HaarModulus.lean (111L) General lemmas of measure
and integration (textbook or folklore). General lemmas of comm…
src/Lib/General/Measure/Place.lean (242L) General lemmas of measure and
integration (textbook or folklore). This file: Leray measu…
src/Lib/General/Measure/SubgroupIntegral.lean (75L) General lemmas of measure
and integration (textbook or folklore). Part of: Invariant int…
teoremer i denne delen: 0
#### p. 56
### Hovedresultater
Hovedresultatet er et apparat som gjør vekst og størrelse målbart.
Det er dette apparatet som senere gjør det mulig å si at feilleddet er lite nok, uten å regne ut nøyaktige verdier.
#### p. 57
# src/Lib/Analytic/QuadraticTwist/ZeroFreeTwist.lean
import Lib.Analytic.Primes.AuxiliaryPrimes
/-! Known result: Zero density for quadratic twists by mean values over real
characters. This file
only finds one prime in a given class whose quadratic twists have no zero up to a
given height right
of a line beyond the critical line. The proof uses a three-lines argument and a
smoothed mean square
of Jacobi symbol sums. Source: Jutila, On mean values of Dirichlet polynomials
with real characters,
Acta Arith. 27 (1975) 191-198.
This file: Some prime in a class has quadratic twists zero-free on a half-strip; three
lines. -/
seal Finset.univ Finset.sum Finset.prod
open ArithmeticFunction DirichletCharacter Complex Moebius Finset Real ZMod
vonMangoldt LSeries
Filter jacobiSym legendreSym MeasureTheory Nat NumberTheorySymbols
variable {N : ℕ } [NeZero N] (ξ : DirichletCharacter ℂ N) (j : Fin 2) {η : ℝ }
omit [NeZero N] in
#### p. 58
### Avhengigheter til tidligere kapitler
Del I og II. Analysen bruker notasjonen fra Del I og de aritmetiske inngangsverdiene fra Del II.
importer fra denne delen: 14 moduler
Lib:14
#### p. 59
## Del III - Vekst- og integralestimater
Komplekse tall, holomorfe funksjoner og de vekst- og avgrensningsestimatene beviset trenger, samlet i src/Lib/Analytic og nabofilene.
#### p. 60
### Begreper og definisjoner
Underdelen definerer hjelpeobjektene for rekkeutvikling og p-adisk høyde, blant dem expSubst, CMLattice.naiveHeight og IsSeriesGenerator. 20 filer, 2638 linjer, 221 deklarasjoner.
#### p. 61
src/Lib/Adelic/Hecke/ClassSumBounds.lean (29L) Part of: Abstract Hecke
operators of a pair (G,K), level eigenspaces, weighted class sum…
src/Lib/CM/LocalHeight/IntegralParameter.lean (306L) Local heights and Tate's
trick, and integrality of CM theta functions and torsion transl…
src/Lib/CM/LocalHeight/IsogenyIntegrality.lean (165L) Supporting lemmas
(textbook or folklore). Part of: Local heights and Tate's trick; integ…
src/Lib/ClassField/GreenbergWiles/GreenbergWilesBound.lean (71L) Known
result: Greenberg-Wiles formula, as a lower bound for the dual side. Only this
low…
src/Lib/Cyclotomic/Kolyvagin/ComponentBound.lean (452L) Known result:
Stickelberger annihilation and the Kolyvagin-Rubin bound for odd twistedco…
src/Lib/Cyclotomic/OddSha/OddShaBound.lean (134L) Known result: Bound for
the odd part of a twisted Tate-Shafarevich group of an abelian C…
src/Lib/DiscreteSeries/Character/SectorBound.lean (170L) Part of: Discrete series
character on the compact Cartan by orbital integrals; formal de…
src/Lib/DiscreteSeries/CuspKernel/BesselSchurBound.lean (137L) General lemmas
of measure and integration (textbook or folklore). Part of: Schur orthogo…
src/Lib/DiscreteSeries/FlenstedJensen/TailBounds.lean (66L) Part of:
Flensted-Jensen's function: coefficient of the lowest K-type of a discrete seri…
src/Lib/DiscreteSeries/Haar/SphereFibreIntegral.lean (35L) Part of: Haar measure
of U(J) in Cayley coordinates, volume of U(n), polynomial volume g…
src/Lib/DiscreteSeries/Rigidity/CasimirBound.lean (185L) Part of: Lowest K-type
and Casimir value determine a discrete series coefficient; analyt…
src/Lib/General/Algebra/BlockFittingBound.lean (30L) General lemmas of
commutative and general algebra (textbook or folklore) This file: Fit
#### p. 62
### Støttende lemmaer
Støttel-emmaene er 163 vekst- og normestimater, blant dem weylGauge_classSum_le_one, sqrt_weylNormSq_classSum_le og constantCoeff_subst_mv. De gir de eksakte grensene som senere summeres til et feilledd.
#### p. 63
src/Lib/Adelic/Hecke/ClassSumBounds.lean (29L) Part of: Abstract Hecke
operators of a pair (G,K), level eigenspaces, weighted class sum…
src/Lib/CM/LocalHeight/IntegralParameter.lean (306L) Local heights and Tate's
trick, and integrality of CM theta functions and torsion transl…
src/Lib/CM/LocalHeight/IsogenyIntegrality.lean (165L) Supporting lemmas
(textbook or folklore). Part of: Local heights and Tate's trick; integ…
src/Lib/ClassField/GreenbergWiles/GreenbergWilesBound.lean (71L) Known
result: Greenberg-Wiles formula, as a lower bound for the dual side. Only this
low…
src/Lib/Cyclotomic/Kolyvagin/ComponentBound.lean (452L) Known result:
Stickelberger annihilation and the Kolyvagin-Rubin bound for odd twistedco…
src/Lib/Cyclotomic/OddSha/OddShaBound.lean (134L) Known result: Bound for
the odd part of a twisted Tate-Shafarevich group of an abelian C…
src/Lib/DiscreteSeries/Character/SectorBound.lean (170L) Part of: Discrete series
character on the compact Cartan by orbital integrals; formal de…
src/Lib/DiscreteSeries/CuspKernel/BesselSchurBound.lean (137L) General lemmas
of measure and integration (textbook or folklore). Part of: Schur orthogo…
src/Lib/DiscreteSeries/FlenstedJensen/TailBounds.lean (66L) Part of:
Flensted-Jensen's function: coefficient of the lowest K-type of a discrete seri…
src/Lib/DiscreteSeries/Haar/SphereFibreIntegral.lean (35L) Part of: Haar measure
of U(J) in Cayley coordinates, volume of U(n), polynomial volume g…
src/Lib/DiscreteSeries/Rigidity/CasimirBound.lean (185L) Part of: Lowest K-type
and Casimir value determine a discrete series coefficient; analyt…
src/Lib/General/Algebra/BlockFittingBound.lean (30L) General lemmas of
commutative and general algebra (textbook or folklore) This file: Fit
#### p. 64
### Mellomliggende teoremer
Ingen egne teoremer (0 teoremer). Estimatene her er verktøy, ikke teoremer om zeta: en funksjon som vokser kontrollert kan fortsettes, og et lite integral kan ignoreres i grensen.
#### p. 65
src/Lib/Adelic/Hecke/ClassSumBounds.lean (29L) Part of: Abstract Hecke
operators of a pair (G,K), level eigenspaces, weighted class sum…
src/Lib/CM/LocalHeight/IntegralParameter.lean (306L) Local heights and Tate's
trick, and integrality of CM theta functions and torsion transl…
src/Lib/CM/LocalHeight/IsogenyIntegrality.lean (165L) Supporting lemmas
(textbook or folklore). Part of: Local heights and Tate's trick; integ…
src/Lib/ClassField/GreenbergWiles/GreenbergWilesBound.lean (71L) Known
result: Greenberg-Wiles formula, as a lower bound for the dual side. Only this
low…
src/Lib/Cyclotomic/Kolyvagin/ComponentBound.lean (452L) Known result:
Stickelberger annihilation and the Kolyvagin-Rubin bound for odd twistedco…
src/Lib/Cyclotomic/OddSha/OddShaBound.lean (134L) Known result: Bound for
the odd part of a twisted Tate-Shafarevich group of an abelian C…
src/Lib/DiscreteSeries/Character/SectorBound.lean (170L) Part of: Discrete series
character on the compact Cartan by orbital integrals; formal de…
src/Lib/DiscreteSeries/CuspKernel/BesselSchurBound.lean (137L) General lemmas
of measure and integration (textbook or folklore). Part of: Schur orthogo…
src/Lib/DiscreteSeries/FlenstedJensen/TailBounds.lean (66L) Part of:
Flensted-Jensen's function: coefficient of the lowest K-type of a discrete seri…
src/Lib/DiscreteSeries/Haar/SphereFibreIntegral.lean (35L) Part of: Haar measure
of U(J) in Cayley coordinates, volume of U(n), polynomial volume g…
src/Lib/DiscreteSeries/Rigidity/CasimirBound.lean (185L) Part of: Lowest K-type
and Casimir value determine a discrete series coefficient; analyt…
src/Lib/General/Algebra/BlockFittingBound.lean (30L) General lemmas of
commutative and general algebra (textbook or folklore) This file: Fit
#### p. 66
### Hovedresultater
Hovedresultatet er at vekst og størrelse er blitt målbart, slik at et lite nok feilledd senere kan påvises uten å regne ut nøyaktige verdier.
#### p. 67
### Avhengigheter til tidligere kapitler
Del I og II: notasjonen fra Del I og de aritmetiske inngangsverdiene fra Del II (31 avhengigheter i Lib).
importer fra denne delen: 31 moduler
Lib:31
#### p. 68
## Del IV - Zeta- og L-oppsett
Riemanns zeta-funksjon og Dirichlet-L-funksjonene: definisjoner, konvergens og Eulerprodukt, med objektene hentet fra Mathlib.
#### p. 69
### Begreper og definisjoner
Riemanns zeta-funksjon ζ(s) er definert ved rekka sum 1/n^s, som konvergerer for Re s > 1. Dirichlet-L-funksjonen L(s, χ) er den tilsvarende rekka vektet med karakteren χ. Begge er meromorfe med en enkel pol i s = 1.
moduler: 1 filer · 16 linjer · deklarasjoner: 4
def       RiemannZetaZerosOnLine
def       DirichletLNonvanishingRightOfHalf
def       DirichletLZerosOnLine
def       PrimitiveDirichletLZerosOnLine
#### p. 70
### Støttende lemmaer
Støttel-emmaene her er konvergens- og avgrensningsresultater: hvor rekka konvergerer, hvordan den oppfører seg ved kanten av konvergensområdet, og hvordan Eulerproduktet knytter rekka til primtallene.
lemmaer i denne delen: 0
#### p. 71
### Mellomliggende teoremer
Mellomresultatene inkluderer Eulerproduktet, som skriver ζ(s) som et produkt over primtall, og de grunnleggende egenskapene til L-funksjonene: multiplikativitet, avgrensning og oppførsel ved polen.
teoremer i denne delen: 0
#### p. 72
### Hovedresultater
Hovedresultatet er at ζ og L-funksjonene er identifisert som de objektene resten av beviset snakker om, med presise definisjoner hentet fra Mathlib. Ingenting er omarbeidet til en privat variant.
#### p. 73
# src/Statements.lean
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
#### p. 74
### Avhengigheter til tidligere kapitler
Del I til III. Definisjonene kommer fra Del I, inngangsverdiene fra Del II, apparatet fra Del III.
importer fra denne delen: 1 moduler
Mathlib:1
#### p. 75
## Del IV - Eulerprodukter og egenskaper
Riemanns zeta-funksjon og Dirichlet-L-funksjonene: definisjoner, konvergens og Eulerprodukt, med objektene hentet fra Mathlib.
#### p. 76
### Begreper og definisjoner
Underdelen bygger på de konkrete L-funksjonsobjektene: chiK (Legendre-symbolet som Dirichlet-karakter), quadTwist (kvadratisk twist) og entireL (den hele funksjonen). 11 filer, 743 linjer, 86 deklarasjoner.
#### p. 77
src/Lib/General/NumberTheory/ClassNumberBound.lean (24L) General lemmas
of algebraic number theory (textbook or folklore). This file: Crude bound…
src/Lib/General/NumberTheory/Embeddings.lean (20L) General lemmas of
algebraic number theory (textbook or folklore). This file: Complex emb…
src/Lib/General/NumberTheory/FundamentalDomains.lean (74L) General
lemmas of algebraic number theory (textbook or folklore). Part of: Adeles of a n…
src/Lib/General/NumberTheory/LocalProduct.lean (25L) General lemmas of
algebraic number theory (textbook or folklore). This file: A finite pr…
src/Lib/General/NumberTheory/ProcyclicImage.lean (29L) General lemmas of
algebraic number theory (textbook or folklore). This file: Compact sub…
src/Lib/General/NumberTheory/QuadField.lean (139L) General lemmas of
algebraic number theory (textbook or folklore). This file: Imaginary q…
src/Lib/General/NumberTheory/QuadFieldSplitting.lean (114L) General lemmas
of algebraic number theory (textbook or folklore). This file: Primes and …
src/Lib/General/NumberTheory/StableLattice.lean (110L) General lemmas of
algebraic number theory (textbook or folklore). Part of: Pseudocharact…
src/Lib/General/NumberTheory/UpsilonValues.lean (103L) General lemmas of
algebraic number theory (textbook or folklore). Part of: Adelic Weil r…
src/Lib/General/NumberTheory/Valuation.lean (72L) General lemmas of algebraic
number theory (textbook or folklore). This file: Inertia at …
src/Lib/General/NumberTheory/ZeroSymmetry.lean (33L) General lemmas of
algebraic number theory (textbook or folklore). This file: Symmetry of…
moduler: 11 filer · 743 linjer · deklarasjoner: 108
abbrev    LocProd  - The product of the completions E_w over the places w in P.
def chiK The Legendre symbol ( /d) as an integer valued Dirichlet character
#### p. 78
### Støttende lemmaer
Støttel-emmaene er 61 konvergens- og avgrensningsresultater, blant dem conjugate_ne_self, prod_embeddings_eq_prod_pairs og roots_map_conjugate.
#### p. 79
src/Lib/General/NumberTheory/ClassNumberBound.lean (24L) General lemmas
of algebraic number theory (textbook or folklore). This file: Crude bound…
src/Lib/General/NumberTheory/Embeddings.lean (20L) General lemmas of
algebraic number theory (textbook or folklore). This file: Complex emb…
src/Lib/General/NumberTheory/FundamentalDomains.lean (74L) General
lemmas of algebraic number theory (textbook or folklore). Part of: Adeles of a n…
src/Lib/General/NumberTheory/LocalProduct.lean (25L) General lemmas of
algebraic number theory (textbook or folklore). This file: A finite pr…
src/Lib/General/NumberTheory/ProcyclicImage.lean (29L) General lemmas of
algebraic number theory (textbook or folklore). This file: Compact sub…
src/Lib/General/NumberTheory/QuadField.lean (139L) General lemmas of
algebraic number theory (textbook or folklore). This file: Imaginary q…
src/Lib/General/NumberTheory/QuadFieldSplitting.lean (114L) General lemmas
of algebraic number theory (textbook or folklore). This file: Primes and …
src/Lib/General/NumberTheory/StableLattice.lean (110L) General lemmas of
algebraic number theory (textbook or folklore). Part of: Pseudocharact…
src/Lib/General/NumberTheory/UpsilonValues.lean (103L) General lemmas of
algebraic number theory (textbook or folklore). Part of: Adelic Weil r…
src/Lib/General/NumberTheory/Valuation.lean (72L) General lemmas of algebraic
number theory (textbook or folklore). This file: Inertia at …
src/Lib/General/NumberTheory/ZeroSymmetry.lean (33L) General lemmas of
algebraic number theory (textbook or folklore). This file: Symmetry of…
lemmaer i denne delen: 70
lemma classNumber_le - The class number of a number field F of degree n over ℚ
is at most (2ⁿ |disc F|)^{n+1}
#### p. 80
### Mellomliggende teoremer
Ingen egne teoremer (0 teoremer): Eulerprodukt-stoffet ligger i lemmaene over, ikke i et eget teorem i denne underdelen.
#### p. 81
src/Lib/General/NumberTheory/ClassNumberBound.lean (24L) General lemmas
of algebraic number theory (textbook or folklore). This file: Crude bound…
src/Lib/General/NumberTheory/Embeddings.lean (20L) General lemmas of
algebraic number theory (textbook or folklore). This file: Complex emb…
src/Lib/General/NumberTheory/FundamentalDomains.lean (74L) General
lemmas of algebraic number theory (textbook or folklore). Part of: Adeles of a n…
src/Lib/General/NumberTheory/LocalProduct.lean (25L) General lemmas of
algebraic number theory (textbook or folklore). This file: A finite pr…
src/Lib/General/NumberTheory/ProcyclicImage.lean (29L) General lemmas of
algebraic number theory (textbook or folklore). This file: Compact sub…
src/Lib/General/NumberTheory/QuadField.lean (139L) General lemmas of
algebraic number theory (textbook or folklore). This file: Imaginary q…
src/Lib/General/NumberTheory/QuadFieldSplitting.lean (114L) General lemmas
of algebraic number theory (textbook or folklore). This file: Primes and …
src/Lib/General/NumberTheory/StableLattice.lean (110L) General lemmas of
algebraic number theory (textbook or folklore). Part of: Pseudocharact…
src/Lib/General/NumberTheory/UpsilonValues.lean (103L) General lemmas of
algebraic number theory (textbook or folklore). Part of: Adelic Weil r…
src/Lib/General/NumberTheory/Valuation.lean (72L) General lemmas of algebraic
number theory (textbook or folklore). This file: Inertia at …
src/Lib/General/NumberTheory/ZeroSymmetry.lean (33L) General lemmas of
algebraic number theory (textbook or folklore). This file: Symmetry of…
teoremer i denne delen: 0
#### p. 82
### Hovedresultater
Hovedresultatet er at ζ og L-funksjonene er identifisert som de objektene resten av beviset snakker om, med presise definisjoner fra Mathlib - ingenting er omarbeidet til en privat variant.
#### p. 83
# src/Lib/General/NumberTheory/LocalProduct.lean
import Lib.Adelic.Adeles.AdditiveCharDefs
import Lib.General.Topology.LocalDefs
/-! General lemmas of algebraic number theory (textbook or folklore).
This file: A finite product of completions is an instance of `SemilocalField`. -/
attribute [-simp] Subtype.forall
variable {E : Type} [Field E] [NumberField E] {P : Finset (FinPlace E)}
/-- The product of the completions E_w over the places w in P. -/
abbrev LocProd (P : Finset (FinPlace E)) := ∀ w : P, LocField w.1
open Valued
noncomputable instance :
SemilocalField (LocProd P) := by refine ⟨.copy ( ⨅ i, v.integer.comap
(Pi.evalRingHom _ i)) _
(by aesop), MulEquiv.piUnits.symm (uniformizer ·.1), (Subring.copy_eq ..).ge ?_,
isCompact_univ_pi
(isCompact_LocInt ·.1), (MeasureTheory.volume_pi_pi _).trans ?_,
isOpen_set_pi ?_ fun _ _ ↦
isOpen integer tendsto pi nhds 2 fun ↦ tendsto zero pow of v lt one ?
#### p. 84
### Avhengigheter til tidligere kapitler
Del I til III: definisjonene fra Del I, inngangsverdiene fra Del II, apparatet fra Del III (15 avhengigheter i Lib).
importer fra denne delen: 15 moduler
Lib:15
#### p. 85
## Del V - Fortsettelse av ζ og L
Fortsettelsen av ζ og L til hele planet, og funksjonalikningen: symmetrien som knytter s til 1 − s, og som gjør halvplans-utsagnet ekvivalent med utsagnet om nullene.
#### p. 86
### Begreper og definisjoner
Analytisk fortsettelse betyr at en funksjon som er definert på et område, utvides entydig til et større område, så lenge den forblir holomorf. Zeta fortsettes fra Re s > 1 til hele planet, med bare polen i s = 1.
#### p. 87
src/Lib/Analytic/DirichletTheta/MellinTheta.lean (178L) Known result: the
transformation formula and the Mellin transform of the theta series of…
src/Lib/Analytic/Landau/PolarLandau.lean (136L) Known result: Landau's lemma
on Dirichlet integrals of one sign. The form here allows re…
src/Lib/Analytic/PolyaVinogradov/PolyaVinogradov.lean (63L) Known result: the
Pólya-Vinogradov inequality for sums of a non-principal Dirichlet char…
src/Lib/Analytic/Primes/AuxiliaryPrimes.lean (119L) Known result: A prime in a
long window (weak form of the Siegel-Walfisz theorem). From a…
src/Lib/Analytic/QuadraticTwist/ZeroFreeTwist.lean (206L) Known result: Zero
density for quadratic twists by mean values over real characters. Thi…
moduler: 5 filer · 702 linjer · deklarasjoner: 41
def       gaussianMonomial  - The function g(x) = x^j e^{−πx²} of a real variable x.
def gaussianTheta - The theta series ∑_{n ≥ 1} c(n) g(nt) with coefficients c, where
g(x) = x^j e^{−πx²}.
abbrev thetaTailIntegral - The integral ∫_r^∞ |θ(t)| dt/√t, where θ(t) = ∑_{n ≥ 1}
c(n) g(nt), g(x) = x^j e^{−πx²},…
def gaussianMellin - The gamma factor Γ_j(s) = ∫_0^∞ g(t) t^{s−1} dt, the Mellin
transform of g(t) = t^j e^{−…
def IsPolar - E is measurable, O(e^v) on v ≥ 0; ∫₀^∞ E(v)e^{(1−s)v} dv continues
from re s > 2 to a me…
#### p. 88
### Støttende lemmaer
Støttel-emmaene her er meromorfe fortsettelsesargumenter og de symmetriene som funksjonalikningen bygger på. De krever at man holder styr på hvilke områder funksjonen er definert på, og hvorfor fortsettelsen er entydig.
#### p. 89
src/Lib/Analytic/DirichletTheta/MellinTheta.lean (178L) Known result: the
transformation formula and the Mellin transform of the theta series of…
src/Lib/Analytic/Landau/PolarLandau.lean (136L) Known result: Landau's lemma
on Dirichlet integrals of one sign. The form here allows re…
src/Lib/Analytic/PolyaVinogradov/PolyaVinogradov.lean (63L) Known result: the
Pólya-Vinogradov inequality for sums of a non-principal Dirichlet char…
src/Lib/Analytic/Primes/AuxiliaryPrimes.lean (119L) Known result: A prime in a
long window (weak form of the Siegel-Walfisz theorem). From a…
src/Lib/Analytic/QuadraticTwist/ZeroFreeTwist.lean (206L) Known result: Zero
density for quadratic twists by mean values over real characters. Thi…
lemmaer i denne delen: 36
lemma mellin_differentiableOn_and_bounded - If f is measurable and |f(t)| ≤ D
e^{−t} for t > 0, then its Mellin transform is holomor…
lemma     norm_gaussianMonomial_le
lemma summable_and_norm_gaussianTheta_le - The trivial bound: for j ∈ {0, 1},
|c(n)| ≤ 1 and t > 0, the series ∑_{n ≥ 1} c(n) g(nt)…
lemma     gaussianMellin_eq  - For Re s > 0, Γ_j(s) = ½ π^{−(s+j)/2} Γ((s+j)/2).
lemma mellin_gaussianTheta - Riemann's formula: if |c| ≤ 1 and Re s > 1, the
Mellin transform at s of t ↦ ∑_{n ≥ 1} c…
lemma two_mul_gaussianTheta - If Φ on ℤ /q satisfies Φ(−x) = (−1)^j Φ(x) and
Φ(0) = 0, and ∑_{n ∈ ℤ } Φ(n) g(nt) converg…
lemma poisson_summation_gaussianMonomial - Poisson summation for g =
`gaussianMonomial` j, j ≤ 1: for real a and t > 0, ∑_{n ∈ ℤ } g…
lemma     gaussianMellin_differentiableOn_and_bdd
lemma exists pos le norm gaussianMellin For j ≤1 |Γ j| has a positive lower
#### p. 90
### Mellomliggende teoremer
Mellomresultatene er funksjonalikningen og de komplette zeta-produktene: en symmetri som knytter s til 1 − s, og som gjør at nullene utenfor den kritiske stripa kan forklares som trivielle.
src/Lib/Analytic/DirichletTheta/MellinTheta.lean (178L) Known result: the
transformation formula and the Mellin transform of the theta series of…
src/Lib/Analytic/Landau/PolarLandau.lean (136L) Known result: Landau's lemma
on Dirichlet integrals of one sign. The form here allows re…
src/Lib/Analytic/PolyaVinogradov/PolyaVinogradov.lean (63L) Known result: the
Pólya-Vinogradov inequality for sums of a non-principal Dirichlet char…
src/Lib/Analytic/Primes/AuxiliaryPrimes.lean (119L) Known result: A prime in a
long window (weak form of the Siegel-Walfisz theorem). From a…
src/Lib/Analytic/QuadraticTwist/ZeroFreeTwist.lean (206L) Known result: Zero
density for quadratic twists by mean values over real characters. Thi…
teoremer i denne delen: 0
#### p. 91
### Hovedresultater
Hovedresultatet er at beviset har tilgang til ζ og L overalt hvor det trengs, inkludert symmetrien rundt den kritiske linja. Uten denne symmetrien ville halvplans-utsagnet ikke kunne oversettes til et utsagn om nullene.
#### p. 92
# src/Lib/Analytic/Landau/PolarLandau.lean
import Lib.General.NumberTheory.QuadFieldSplitting
/-! Known result: Landau's lemma on Dirichlet integrals of one sign. The form here
allows real
simple poles of non-negative residue. It concludes that no pole lies right of the
exponent of the
one-sided bound. Source: Montgomery and Vaughan, Multiplicative Number
Theory I, 2007, Lemma 15.1
(Widder, The Laplace Transform, 1941, II Thm 5b).
This file: Landau's lemma for one-sided bounds; Laplace transforms of
powers; logarithmic derivatives of
L-functions. -/
open ArithmeticFunction DirichletCharacter Complex Set Filter MeasureTheory
Metric ProbabilityTheory
Nat Topology ComplexOrder AnalyticOnNhd Real Calc
variable {N} (χ : DirichletCharacter ℂ N) (d : ℕ ) [Fact d.Prime]
/-- For a Dirichlet character χ mod N, a prime d and every integer n, the character
`quadTwist` χ d
mod Nd takes at n the value χ(n) (n/d) where (n/d) is the Legendre symbol /
#### p. 93
### Avhengigheter til tidligere kapitler
Del IV, og gjennom den Del I til III.
importer fra denne delen: 6 moduler
Lib:6
#### p. 94
## Del V - Funksjonalligninger
Fortsettelsen av ζ og L til hele planet, og funksjonalikningen: symmetrien som knytter s til 1 − s, og som gjør halvplans-utsagnet ekvivalent med utsagnet om nullene.
#### p. 95
### Begreper og definisjoner
Underdelen definerer de kohomologiske objektene symmetriargumentet hviler på: tensorPoint, lerayHirsch og IsLerayHirschBasis. 112 filer, 16626 linjer, 1716 deklarasjoner - den største underdelen i boken.
#### p. 96
src/Lib/Cohomology/Duality/Contraction.lean (527L) Known result: Cup
product with a degree-two class and closed supports, for mod-ℓ cohomol…
src/Lib/Cohomology/Etale/AcyclicTests.lean (124L) Part of: Descent of torsion
étale cohomology along v-covers; excision, transfer, limits …
src/Lib/Cohomology/Etale/BijectiveComparisons.lean (216L) Part of: Descent of
torsion étale cohomology along v-covers; excision, transfer, limits …
src/Lib/Cohomology/Etale/ClosedClasses.lean (31L) Part of: Descent of torsion
étale cohomology along v-covers; excision, transfer, limits …
src/Lib/Cohomology/Etale/ConnectedComponents.lean (195L) Part of: Descent
of torsion étale cohomology along v-covers; excision, transfer, limits …
src/Lib/Cohomology/Etale/ContinuityAtlas.lean (120L) Known result: Descent of
torsion étale cohomology along v-covers, with excision, transfe…
src/Lib/Cohomology/Etale/Defs.lean (209L) Part of: Descent of torsion étale
cohomology along v-covers; excision, transfer, limits …
src/Lib/Cohomology/Etale/EllAdicCohomology.lean (94L) Part of: Descent of
torsion étale cohomology along v-covers; excision, transfer, limits …
src/Lib/Cohomology/Etale/FilteredColimits.lean (68L) Part of: Descent of torsion
étale cohomology along v-covers; excision, transfer, limits …
src/Lib/Cohomology/Etale/Functoriality.lean (105L) Part of: Descent of torsion
étale cohomology along v-covers; excision, transfer, limits …
src/Lib/Cohomology/Etale/GluingWithSupports.lean (54L) Part of: Descent of
torsion étale cohomology along v-covers; excision, transfer, limits …
src/Lib/Cohomology/Etale/Partitions.lean (153L) Part of: Descent of torsion étale
cohomology along v-covers; excision, transfer, limits …
src/Lib/Cohomology/Etale/ProperFunctors lean (82L) Part of: Descent of torsion
#### p. 97
### Støttende lemmaer
Støttel-emmaene er 1142 lemmaer om kohomologi og tensorstruktur, blant dem exists_tensor_class, lerayHirsch_single og lerayHirsch_naturality. De holder styr på hvilke områder objektene er definert på, og hvorfor fortsettelsen er entydig.
#### p. 98
src/Lib/Cohomology/Duality/Contraction.lean (527L) Known result: Cup
product with a degree-two class and closed supports, for mod-ℓ cohomol…
src/Lib/Cohomology/Etale/AcyclicTests.lean (124L) Part of: Descent of torsion
étale cohomology along v-covers; excision, transfer, limits …
src/Lib/Cohomology/Etale/BijectiveComparisons.lean (216L) Part of: Descent of
torsion étale cohomology along v-covers; excision, transfer, limits …
src/Lib/Cohomology/Etale/ClosedClasses.lean (31L) Part of: Descent of torsion
étale cohomology along v-covers; excision, transfer, limits …
src/Lib/Cohomology/Etale/ConnectedComponents.lean (195L) Part of: Descent
of torsion étale cohomology along v-covers; excision, transfer, limits …
src/Lib/Cohomology/Etale/ContinuityAtlas.lean (120L) Known result: Descent of
torsion étale cohomology along v-covers, with excision, transfe…
src/Lib/Cohomology/Etale/Defs.lean (209L) Part of: Descent of torsion étale
cohomology along v-covers; excision, transfer, limits …
src/Lib/Cohomology/Etale/EllAdicCohomology.lean (94L) Part of: Descent of
torsion étale cohomology along v-covers; excision, transfer, limits …
src/Lib/Cohomology/Etale/FilteredColimits.lean (68L) Part of: Descent of torsion
étale cohomology along v-covers; excision, transfer, limits …
src/Lib/Cohomology/Etale/Functoriality.lean (105L) Part of: Descent of torsion
étale cohomology along v-covers; excision, transfer, limits …
src/Lib/Cohomology/Etale/GluingWithSupports.lean (54L) Part of: Descent of
torsion étale cohomology along v-covers; excision, transfer, limits …
src/Lib/Cohomology/Etale/Partitions.lean (153L) Part of: Descent of torsion étale
cohomology along v-covers; excision, transfer, limits …
src/Lib/Cohomology/Etale/ProperFunctors lean (82L) Part of: Descent of torsion
#### p. 99
### Mellomliggende teoremer
Ingen egne teoremer (0 teoremer); funksjonalliknings-stoffet ligger i lemmaene og i kohomologikonstruksjonene, ikke i et eget teorem her.
#### p. 100
src/Lib/Cohomology/Duality/Contraction.lean (527L) Known result: Cup
product with a degree-two class and closed supports, for mod-ℓ cohomol…
src/Lib/Cohomology/Etale/AcyclicTests.lean (124L) Part of: Descent of torsion
étale cohomology along v-covers; excision, transfer, limits …
src/Lib/Cohomology/Etale/BijectiveComparisons.lean (216L) Part of: Descent of
torsion étale cohomology along v-covers; excision, transfer, limits …
src/Lib/Cohomology/Etale/ClosedClasses.lean (31L) Part of: Descent of torsion
étale cohomology along v-covers; excision, transfer, limits …
src/Lib/Cohomology/Etale/ConnectedComponents.lean (195L) Part of: Descent
of torsion étale cohomology along v-covers; excision, transfer, limits …
src/Lib/Cohomology/Etale/ContinuityAtlas.lean (120L) Known result: Descent of
torsion étale cohomology along v-covers, with excision, transfe…
src/Lib/Cohomology/Etale/Defs.lean (209L) Part of: Descent of torsion étale
cohomology along v-covers; excision, transfer, limits …
src/Lib/Cohomology/Etale/EllAdicCohomology.lean (94L) Part of: Descent of
torsion étale cohomology along v-covers; excision, transfer, limits …
src/Lib/Cohomology/Etale/FilteredColimits.lean (68L) Part of: Descent of torsion
étale cohomology along v-covers; excision, transfer, limits …
src/Lib/Cohomology/Etale/Functoriality.lean (105L) Part of: Descent of torsion
étale cohomology along v-covers; excision, transfer, limits …
src/Lib/Cohomology/Etale/GluingWithSupports.lean (54L) Part of: Descent of
torsion étale cohomology along v-covers; excision, transfer, limits …
src/Lib/Cohomology/Etale/Partitions.lean (153L) Part of: Descent of torsion étale
cohomology along v-covers; excision, transfer, limits …
src/Lib/Cohomology/Etale/ProperFunctors lean (82L) Part of: Descent of torsion
#### p. 101
### Hovedresultater
Hovedresultatet er at beviset har tilgang til symmetrien rundt den kritiske linja; uten den kunne ikke halvplans-utsagnet oversettes til et utsagn om nullene.
#### p. 102
# src/Lib/Weil/MixedModel/ZeroTerm.lean
import Lib.Weil.MixedModel.HyperbolicSpace
import Lib.Weil.MixedModel.NameWeilAction
/-! Part of: Schrödinger and mixed models of the Weil representation; action of
parabolic subgroups
(known result; see Lib.Weil.MixedModel.ZeroTermLaw).
This file: Splittings along isotropic subspaces, Levi and unipotent radical of the
parabolic,
adapted points. Heisenberg law in split coordinates; real vacuum becomes the
Gaussian of the mixed
model. Finite vacuum and Schwartz-Bruhat data in the mixed model: partial Fourier
transform. Zero
term and mixed Schrödinger model; theta expansion; vacuum is Gaussian times
lattice indicator. -/
noncomputable section
section
attribute [-simp] map_inv₀ smul_mul'
open NumberField Matrix WeilData Fintype G MatMul Function
#### p. 103
### Avhengigheter til tidligere kapitler
Del IV, og gjennom den Del I til III (161 avhengigheter, alle i Lib).
importer fra denne delen: 161 moduler
Lib:161
#### p. 104
## Del VI - Stripe- og halvplansgrenser
Halvplans- og stripeestimater, feilleddet primeError, de tre teoremene A, B og C, og ulikheten ( ⋆ ), som er kjernen i beviset.
#### p. 105
### Begreper og definisjoner
Den kritiske stripa er området 0 < Re s < 1. Inne i den ligger de ikke-trivielle nullene, og de trivielle nullene ligger utenfor.
Feilleddet primeError måler hvor langt den vektede tellingen av primtall avviker fra det forventede.
#### p. 106
src/New/Exchange/AlgebraicPartConjugates.lean (81L) This file: Galois conjugate
of the lift is the lift for the conjugate Hecke character. G…
src/New/Exchange/AlgebraicPartDefs.lean (255L) Set-up for this proof: general
results applied to the objects of this proof. This file: …
src/New/Exchange/BlockPartners.lean (108L) Part of: Exchange theorem for theta
integrals of complementary rank (seeNew.Exchange.Exc…
src/New/Exchange/ChainNorms.lean (55L) Part of: Injectivity and norm of a chain
of theta lifts (see New.Exchange.TriangleArrows…
src/New/Exchange/CharacterLiftNorm.lean (252L) Set-up for this proof: general
results applied to the objects of this proof. How the nor…
src/New/Exchange/CostOfSquares.lean (63L) Set-up for this proof: general results
applied to the objects of this proof. This file: …
src/New/Exchange/CrudeModularData.lean (139L) Set-up for this proof: records
of the data and parameters of this proof, names for its o…
src/New/Exchange/CrudeRows.lean (247L) Crude rows, with integral twisted lifts
and bounded conjugates. Forms of level g on thei…
src/New/Exchange/DeterminantVectors.lean (144L) Part of: Exchange theorem for
theta integrals of complementary rank (seeNew.Exchange.Exc…
src/New/Exchange/EqualRankValue.lean (209L) Part of: Exchange theorem for
theta integrals of complementary rank (seeNew.Exchange.Exc…
src/New/Exchange/ExchangeDifference.lean (60L) Part of: Exchange theorem for
theta integrals of complementary rank (seeNew.Exchange.Exc…
src/New/Exchange/ExchangeTheorem.lean (46L) Exchange theorem for theta
integrals of complementary rank. If the ranks and negative si…
src/New/Exchange/GridFirstColumns lean (272L) Part of: Crude rows: integral
#### p. 107
### Støttende lemmaer
Støttel-emmaene er stripe- og halvplansavgrensninger og estimater for feilleddet. Dataene er gjort tilgjengelige for hver stor x gjennom Data/DataExist, og skalaene er fastsatt slik at feilleddet kan kontrolleres.
#### p. 108
src/New/Exchange/AlgebraicPartConjugates.lean (81L) This file: Galois conjugate
of the lift is the lift for the conjugate Hecke character. G…
src/New/Exchange/AlgebraicPartDefs.lean (255L) Set-up for this proof: general
results applied to the objects of this proof. This file: …
src/New/Exchange/BlockPartners.lean (108L) Part of: Exchange theorem for theta
integrals of complementary rank (seeNew.Exchange.Exc…
src/New/Exchange/ChainNorms.lean (55L) Part of: Injectivity and norm of a chain
of theta lifts (see New.Exchange.TriangleArrows…
src/New/Exchange/CharacterLiftNorm.lean (252L) Set-up for this proof: general
results applied to the objects of this proof. How the nor…
src/New/Exchange/CostOfSquares.lean (63L) Set-up for this proof: general results
applied to the objects of this proof. This file: …
src/New/Exchange/CrudeModularData.lean (139L) Set-up for this proof: records
of the data and parameters of this proof, names for its o…
src/New/Exchange/CrudeRows.lean (247L) Crude rows, with integral twisted lifts
and bounded conjugates. Forms of level g on thei…
src/New/Exchange/DeterminantVectors.lean (144L) Part of: Exchange theorem for
theta integrals of complementary rank (seeNew.Exchange.Exc…
src/New/Exchange/EqualRankValue.lean (209L) Part of: Exchange theorem for
theta integrals of complementary rank (seeNew.Exchange.Exc…
src/New/Exchange/ExchangeDifference.lean (60L) Part of: Exchange theorem for
theta integrals of complementary rank (seeNew.Exchange.Exc…
src/New/Exchange/ExchangeTheorem.lean (46L) Exchange theorem for theta
integrals of complementary rank. If the ranks and negative si…
src/New/Exchange/GridFirstColumns lean (272L) Part of: Crude rows: integral
#### p. 109
### Mellomliggende teoremer
Mellomresultatene er de tre hovedteoremene A, B og C: korte former, nok former og integrale former. A og B er korte former i Endgame/ShortAndEnough, C er de lange integrale formene i Endgame/LongForms. Kort og lang viser til normene og kovolumet til theta-løftene.
#### p. 110
src/New/Exchange/AlgebraicPartConjugates.lean (81L) This file: Galois conjugate
of the lift is the lift for the conjugate Hecke character. G…
src/New/Exchange/AlgebraicPartDefs.lean (255L) Set-up for this proof: general
results applied to the objects of this proof. This file: …
src/New/Exchange/BlockPartners.lean (108L) Part of: Exchange theorem for theta
integrals of complementary rank (seeNew.Exchange.Exc…
src/New/Exchange/ChainNorms.lean (55L) Part of: Injectivity and norm of a chain
of theta lifts (see New.Exchange.TriangleArrows…
src/New/Exchange/CharacterLiftNorm.lean (252L) Set-up for this proof: general
results applied to the objects of this proof. How the nor…
src/New/Exchange/CostOfSquares.lean (63L) Set-up for this proof: general results
applied to the objects of this proof. This file: …
src/New/Exchange/CrudeModularData.lean (139L) Set-up for this proof: records
of the data and parameters of this proof, names for its o…
src/New/Exchange/CrudeRows.lean (247L) Crude rows, with integral twisted lifts
and bounded conjugates. Forms of level g on thei…
src/New/Exchange/DeterminantVectors.lean (144L) Part of: Exchange theorem for
theta integrals of complementary rank (seeNew.Exchange.Exc…
src/New/Exchange/EqualRankValue.lean (209L) Part of: Exchange theorem for
theta integrals of complementary rank (seeNew.Exchange.Exc…
src/New/Exchange/ExchangeDifference.lean (60L) Part of: Exchange theorem for
theta integrals of complementary rank (seeNew.Exchange.Exc…
src/New/Exchange/ExchangeTheorem.lean (46L) Exchange theorem for theta
integrals of complementary rank. If the ranks and negative si…
src/New/Exchange/GridFirstColumns lean (272L) Part of: Crude rows: integral
#### p. 111
### Hovedresultater
Hovedresultatet er ulikheten ( ⋆ ), star_inequality, som kombinerer A, B og C, og den ensidige grensen eventually_primeError_le_rpow: for 0 < ε < 1/100 er feilleddet høyst x^(8ε − 1/2) for alle store x. Det er her halvplanet Re s > 1/2 vinnes.
#### p. 112
# src/New/Heights/OneDeterminant.lean
import New.Heights.Heights
/-! Few translates nearly span; height of one Gram determinant. If translates of a
linear map spread
modulo every subspace, a logarithm times the least possible number of them nearly
span the target,
and for a family completed to a basis the ratio of twisted to untwisted volume has
height at most
the Gram size plus twice the index plus a cost per added vector. Greedy covering
with a logarithmic
loss and size-versus-divisibility bounds for a determinant are known. Related work:
Wolsey, Greedy
algorithm for the submodular set covering problem, 1982; Bost, Algebraic leaves of
algebraic
foliations over number fields, 2001; Laurent, Linear forms in two logarithms and
interpolation
determinants, 1994.
Part of: Second moment of the Poincaré series with constant one (see
New.Filling.Moments).
This file: Positive-type functions avoid singular minors; Hilbert-Schmidt variance
inequality giving
spread Few translates nearly span; height bound for a ratio of Gram determinants /
#### p. 113
### Avhengigheter til tidligere kapitler
Del I til V. De tre teoremene bygger på definisjonene i Del I, tallteorien i Del II, analysen i Del III og fortsettelsen i Del IV og V.
importer fra denne delen: 48 moduler
New:36
Lib:12
#### p. 114
## Del VI - OneSidedBound (ensidig
kriterium)
Halvplans- og stripeestimater, feilleddet primeError, de tre teoremene A, B og C, og ulikheten ( ⋆ ), som er kjernen i beviset.
#### p. 115
### Begreper og definisjoner
Underdelen er én fil (99 linjer, 3 deklarasjoner) uten egne definisjoner i @auto; kriteriet uttrykkes gjennom lemmaene, ikke gjennom nye grunnbegreper.
src/New/Endgame/OneSidedCriterion.lean (99L) A good second scale in every
long window. If E and E' are O(e^v) and their transforms∫E(…
moduler: 1 filer · 99 linjer · deklarasjoner: 3
#### p. 116
### Støttende lemmaer
Støttel-emmaene er de tre lemmaene her: entireL_ne_zero_of_primeError_le (det ensidige kriteriet), IsPolar.eventually_moment_le og IsPolar.exists_window_sub_mul_le.
src/New/Endgame/OneSidedCriterion.lean (99L) A good second scale in every
long window. If E and E' are O(e^v) and their transforms∫E(…
lemmaer i denne delen: 3
lemma entireL_ne_zero_of_primeError_le - One-sided criterion: let β > 1/2 and a
be a unit mod M such that every prime d ≡ a is ≡ …
lemma IsPolar.eventually_moment_le - For polar E, all R > 3 close to 3 and then all
large t: |E(v)| ≤ t e^v for v ≥ 0, and fo…
lemma IsPolar.exists_window_sub_mul_le - If E and E' are polar (`IsPolar`), then
for all large t and every X in [0, e^t] there is…
#### p. 117
### Mellomliggende teoremer
Ingen egne teoremer (0 teoremer). Kriteriet er formulert som et lemma og brukes direkte av hovedulikheten i neste underdel.
src/New/Endgame/OneSidedCriterion.lean (99L) A good second scale in every
long window. If E and E' are O(e^v) and their transforms∫E(…
teoremer i denne delen: 0
#### p. 118
### Hovedresultater
Hovedresultatet er lemmaet entireL_ne_zero_of_primeError_le: hvis feilleddet er lite nok, forsvinner ikke L-funksjonen - det ensidige kriteriet som hovedulikheten bygger på.
#### p. 119
# src/New/Endgame/OneSidedCriterion.lean
import New.Endgame.PrimeError
import Lib.Analytic.QuadraticTwist.ZeroFreeTwist
/-! A good second scale in every long window. If E and E' are O(e^v) and their
transforms
∫E(v)e^((1−s)v)dv continue with no pole in Re s ≥ 1, then for large t and any X in
[0, e^t] some u
in [t, t²] has E(u) − X E'(u) ≤ e^(−t), which replaces a pointwise prime number
theorem in
progressions when the second scale of ( ⋆ ) is chosen. Localised one-sided bounds and
sign changes for
prime-sum errors are known. Related work: Pintz, On the sign changes of π(x) −
li(x), 1976-78;
Kaczorowski, On sign-changes in the remainder-term of the prime-number formula,
1984.
One-sided bound for non-split primes gives a zero-free half-plane. If β > 1/2 and, for
every prime d
of a unit class mod M forcing d ≡ 7 mod 8, the normalised error at x in the weighted
count of
primes ≡ 1 mod M not split in Q(√−d) is eventually ≤ x^(β−1), then L(s,χ) has no
zero in Re s > β
for χ mod M, and this takes ( ⋆ ) to GRH. It is known that a one-sided bound for a
weighted sum over
#### p. 120
### Avhengigheter til tidligere kapitler
Bare to moduler: én i Lib og én i New. Kriteriet bygger på analysen fra Del III og fortsettelsen fra Del V.
importer fra denne delen: 2 moduler
Lib:1
New:1
#### p. 121
## Del VI - MainInequality
(hovedulikheten)
Halvplans- og stripeestimater, feilleddet primeError, de tre teoremene A, B og C, og ulikheten ( ⋆ ), som er kjernen i beviset.
#### p. 122
### Begreper og definisjoner
Underdelen er én fil (204 linjer, 5 deklarasjoner) uten egne definisjoner i @auto; innholdet er ulikhetene, ikke nye grunnbegreper.
src/New/Main.lean (204L) The inequality ( ⋆ ), an upper bound for weighted
non-split primes. For admissible data wi…
moduler: 1 filer · 204 linjer · deklarasjoner: 5
#### p. 123
### Støttende lemmaer
Støttel-emmaene er fem lemmaer, blant dem star_inequality selv, den ensidige grensen eventually_primeError_le_rpow og New.grh.
src/New/Main.lean (204L) The inequality ( ⋆ ), an upper bound for weighted
non-split primes. For admissible data wi…
lemmaer i denne delen: 5
lemma star_inequality - The main inequality for admissible data D: m·rem ≤ (log
b)²·B, where rem is the remainde…
lemma eventually_primeError_le_rpow - One-sided bound: for parameters N₀, d as
in `Parameters` and 0 < ε < 1/100, the remainde…
lemma New.grh - The generalised Riemann hypothesis for Dirichlet L-functions,
in half-plane form: for ev…
lemma New.zeros_on_line - Assume h: no Dirichlet L-function vanishes in Re s >
1/2 (the pole at s = 1 excepted). T…
lemma New.zeta_zeros_on_line - Assume h: no Dirichlet L-function vanishes in
Re s > 1/2 (the pole at s = 1 excepted). T…
#### p. 124
### Mellomliggende teoremer
Ingen egne teoremer (0 teoremer): hovedulikheten står som et lemma, ikke som et teorem.
src/New/Main.lean (204L) The inequality ( ⋆ ), an upper bound for weighted
non-split primes. For admissible data wi…
teoremer i denne delen: 0
#### p. 125
### Hovedresultater
Hovedresultatet er de siterte utdragene: star_inequality, ulikheten D.m * D.remainder ≤ D.logB ^ 2 * D.budget for tillatte data D, og den ensidige grensen eventually_primeError_le_rpow.
# src/New/Main.lean
lemma star_inequality {P} {D : Data P} : D.m * D.remainder ≤ D.logB ^ 2 *
D.budget :=
# src/New/Main.lean
lemma eventually_primeError_le_rpow (P : Parameters) {ε : ℝ } (h : 0 < ε / 6 ∧ ε < 1
/ 100) :
∀ ᶠ x in atTop, primeError P.d P.N₀ x ≤ x ^ (8 * ε + 2⁻¹ - 1) := by
#### p. 126
### Avhengigheter til tidligere kapitler
Del I til V. Tre avhengigheter: to moduler i New og én i Statements.
importer fra denne delen: 3 moduler
New:2
Statements:1
#### p. 127
## Del VII - Brolemmaer
Brolemmaene fra New til Statements, de fem teoremene i Main.lean, og New.grh. Reduksjonen er gjort i New; Main.lean er bare oversettelsen.
#### p. 128
### Begreper og definisjoner
Brolemmaene knytter reduksjonen i New til de konkrete utsagnene i Statements: at L ikke er null for Re s > 1/2, og at nullene i stripa ligger på linja Re s = 1/2. Kommentaren øverst i New/Main.lean lister inngangene, hva som kansellerer, skalaene og feilleddene.
#### p. 129
src/New/Data/AdmissibleData.lean (151L) Set-up for this proof: records of the
data and parameters of this proof, names for its o…
src/New/Data/ChosenPlaceLevels.lean (98L) Set-up for this proof: records of the
data and parameters of this proof, names for its o…
src/New/Data/DataExist.lean (108L) Set-up for this proof: records of the data and
parameters of this proof, names for its o…
src/New/Data/Different.lean (366L) Set-up for this proof: records of the data and
parameters of this proof, names for its o…
src/New/Data/Magnitudes.lean (213L) Set-up for this proof: size bookkeeping for
the data of this proof. This file: Logarithm…
src/New/Data/Weights.lean (54L) Set-up for this proof: size bookkeeping for the
data of this proof. This file: Size comp…
src/New/Data/WeilDataOfE.lean (243L) Set-up for this proof: records of the data
and parameters of this proof, names for its o…
src/New/Endgame/LongForms.lean (92L) Part of: The inequality ( ⋆ ): upper bound
for weighted non-split primes (see New.Main). T…
src/New/Endgame/OneSidedCriterion.lean (99L) A good second scale in every
long window. If E and E' are O(e^v) and their transforms∫E(…
src/New/Endgame/PrimeError.lean (111L) The remainder `primeError` written as
an exact finite prime sum. For an integer a and 0 …
src/New/Endgame/ShortAndEnough.lean (178L) Choice of the level prime. The
level is a prime N, found in a short window, whose logari…
moduler: 11 filer · 1713 linjer · deklarasjoner: 268
def Parameters.c - The constant C + 2d + 6 + N₀ + |`chowlaSelbergConst` d| + ∑_ξ
|log |P '(ξ)|| with C cho
#### p. 130
### Støttende lemmaer
Støttel-emmaene er de siste hjelperesultatene rundt New.grh og omformingene av karakterer og moduler som gjør at det generelle tilfellet kan leses av halvplansutsagnet.
#### p. 131
src/New/Data/AdmissibleData.lean (151L) Set-up for this proof: records of the
data and parameters of this proof, names for its o…
src/New/Data/ChosenPlaceLevels.lean (98L) Set-up for this proof: records of the
data and parameters of this proof, names for its o…
src/New/Data/DataExist.lean (108L) Set-up for this proof: records of the data and
parameters of this proof, names for its o…
src/New/Data/Different.lean (366L) Set-up for this proof: records of the data and
parameters of this proof, names for its o…
src/New/Data/Magnitudes.lean (213L) Set-up for this proof: size bookkeeping for
the data of this proof. This file: Logarithm…
src/New/Data/Weights.lean (54L) Set-up for this proof: size bookkeeping for the
data of this proof. This file: Size comp…
src/New/Data/WeilDataOfE.lean (243L) Set-up for this proof: records of the data
and parameters of this proof, names for its o…
src/New/Endgame/LongForms.lean (92L) Part of: The inequality ( ⋆ ): upper bound
for weighted non-split primes (see New.Main). T…
src/New/Endgame/OneSidedCriterion.lean (99L) A good second scale in every
long window. If E and E' are O(e^v) and their transforms∫E(…
src/New/Endgame/PrimeError.lean (111L) The remainder `primeError` written as
an exact finite prime sum. For an integer a and 0 …
src/New/Endgame/ShortAndEnough.lean (178L) Choice of the level prime. The
level is a prime N, found in a short window, whose logari…
lemmaer i denne delen: 136
lemma card_chosenPlace - For each i ∈ {0, 1}, the number of chosen places of E
above g i equals f the number of
#### p. 132
### Mellomliggende teoremer
Mellomresultatene er New.grh, som sier at ingen Dirichlet-L-funksjon forsvinner for Re s > 1/2, med polen s = 1 for den prinsipale karakteren unntatt, samt New.zeros_on_line og New.zeta_zeros_on_line som utleder stripteoremene fra det.
#### p. 133
src/New/Data/AdmissibleData.lean (151L) Set-up for this proof: records of the
data and parameters of this proof, names for its o…
src/New/Data/ChosenPlaceLevels.lean (98L) Set-up for this proof: records of the
data and parameters of this proof, names for its o…
src/New/Data/DataExist.lean (108L) Set-up for this proof: records of the data and
parameters of this proof, names for its o…
src/New/Data/Different.lean (366L) Set-up for this proof: records of the data and
parameters of this proof, names for its o…
src/New/Data/Magnitudes.lean (213L) Set-up for this proof: size bookkeeping for
the data of this proof. This file: Logarithm…
src/New/Data/Weights.lean (54L) Set-up for this proof: size bookkeeping for the
data of this proof. This file: Size comp…
src/New/Data/WeilDataOfE.lean (243L) Set-up for this proof: records of the data
and parameters of this proof, names for its o…
src/New/Endgame/LongForms.lean (92L) Part of: The inequality ( ⋆ ): upper bound
for weighted non-split primes (see New.Main). T…
src/New/Endgame/OneSidedCriterion.lean (99L) A good second scale in every
long window. If E and E' are O(e^v) and their transforms∫E(…
src/New/Endgame/PrimeError.lean (111L) The remainder `primeError` written as
an exact finite prime sum. For an integer a and 0 …
src/New/Endgame/ShortAndEnough.lean (178L) Choice of the level prime. The
level is a prime N, found in a short window, whose logari…
teoremer i denne delen: 0
#### p. 134
### Hovedresultater
Hovedresultatet er de fem teoremene i Main.lean: riemannHypothesis, riemannZeta_eq_zero_re, LFunction_ne_zero_of_half_lt_re, LFunction_eq_zero_re og LFunction_eq_zero_re_of_isPrimitive. Alle moduler og alle karakterer dekkes, primitive eller ikke.
#### p. 135
# src/New/Endgame/ShortAndEnough.lean
import New.Columns.LocalStatement
import New.Rows.RowVolume
import New.Seesaw.SeesawTheorem
/-! Choice of the level prime. The level is a prime N, found in a short window,
whose logarithm is
within a small error of the total excess of the lifts' size over their expected divisibility,
per
unit of order. This standard choice of data by an explicit formula makes the level pay
these
excesses, so the size bound for the chain is the main amount minus the prime sum,
up to a small
error.
Part of: The inequality ( ⋆ ): upper bound for weighted non-split primes (see
New.Main).
This file: Theorem A (`Data.short_forms`: projected Poincaré series of integral
forms have small
lifts and small index), Theorem B (`Data.enough_forms`: few translates nearly span),
the remainder
as prime sums. N itself is `Data.N` (New.Seesaw.IndexTypes). -/
open Finset Module Parameters Real Stirling Submodule LevelPlaces LevelForm
#### p. 136
### Avhengigheter til tidligere kapitler
Del I til VI, og særlig ulikheten ( ⋆ ) fra Del VI.
importer fra denne delen: 20 moduler
New:14
Lib:6
#### p. 137
## Del VII - Avsluttende bevis i Main.lean
Brolemmaene fra New til Statements, de fem teoremene i Main.lean, og New.grh. Reduksjonen er gjort i New; Main.lean er bare oversettelsen.
#### p. 138
### Begreper og definisjoner
Underdelen er én fil (13 linjer, 5 deklarasjoner): de fem teoremene, uten egne definisjoner i @auto. Kommentaren øverst i New/Main.lean lister inngangene, hva som kansellerer, skalaene og feilleddene.
moduler: 1 filer · 13 linjer · deklarasjoner: 5
#### p. 139
### Støttende lemmaer
Ingen egne støttel-emmaer i @auto (0 lemmaer) - denne underdelen er slutten, ikke en samling hjelperesultater.
lemmaer i denne delen: 0
#### p. 140
### Mellomliggende teoremer
De fem mellomliggende resultatene er teoremene selv: riemannHypothesis, riemannZeta_eq_zero_re, LFunction_ne_zero_of_half_lt_re, LFunction_eq_zero_re og LFunction_eq_zero_re_of_isPrimitive.
teoremer i denne delen: 5
theorem   riemannHypothesis
theorem   riemannZeta_eq_zero_re
theorem   LFunction_ne_zero_of_half_lt_re
theorem   LFunction_eq_zero_re
theorem   LFunction_eq_zero_re_of_isPrimitive
#### p. 141
### Hovedresultater
Hovedresultatet er de siterte utdragene: New.grh og Main.lean, der de fem teoremene avsluttes mot de konkrete utsagnene. Alle moduler og alle karakterer dekkes, primitive eller ikke.
#### p. 142
# src/New/Main.lean
lemma New.grh : DirichletLNonvanishingRightOfHalf := fun q _ χ ρ hρ pole zero
↦ by
# src/Main.lean
import New.Main
-- The proof is Levent Alpöge's, with Claude.
theorem riemannHypothesis : RiemannHypothesis := New.zeta_zeros_on_line
New.grh
theorem riemannZeta_eq_zero_re : RiemannZetaZerosOnLine :=
riemannHypothesis
theorem LFunction_ne_zero_of_half_lt_re : DirichletLNonvanishingRightOfHalf
:= New.grh
theorem LFunction_eq_zero_re : DirichletLZerosOnLine := New.zeros_on_line
New.grh
theorem LFunction_eq_zero_re_of_isPrimitive : PrimitiveDirichletLZerosOnLine
:=
fun N _ χ _ ↦ LFunction_eq_zero_re N χ
#### p. 143
### Avhengigheter til tidligere kapitler
Del I til VI, særlig hovedulikheten ( ⋆ ) fra Del VI. Én avhengighet, i New.
importer fra denne delen: 1 moduler
New:1
#### p. 144
## Del VIII - Kjerne og nanoda
Kjernen, nanoda, Comparator og aksiomrevisjonen: PrintAxioms.lean, Challenge.lean og comparator.json. Det nærmeste man kommer en kvittering.
#### p. 145
### Begreper og definisjoner
Verifikasjon betyr her tre ting: at hver fil kompilerer med den låste Lean- og Mathlib-versjonen uten feil og uten sorry, at hvert bevis er spilt gjennom Leans kjerne, og at de fem teoremene bare avhenger av de tre aksiomene.
src/Challenge.lean (20L) The five theorems of `src/Main.lean`, with `sorry` in place
of their proofs, for the too…
moduler: 1 filer · 20 linjer · deklarasjoner: 5
#### p. 146
### Støttende lemmaer
Støttel-emmaene er de kjørbare kontrollene. Challenge.lean uttrykker de fem teoremene med sorry i stedet for bevis, og comparator.json setter opp verktøyet Comparator, som sammenlikner dem med Main.lean og kontrollerer bevisene på nytt.
Ingenting importerer Challenge.lean.
src/Challenge.lean (20L) The five theorems of `src/Main.lean`, with `sorry` in place
of their proofs, for the too…
lemmaer i denne delen: 0
#### p. 147
### Mellomliggende teoremer
Mellomresultatet er aksiomrevisjonen. Skriptet scripts/PrintAxioms.lean skriver ut hvilke aksiomer hvert av de fem teoremene avhenger av. Det første svaret er at riemannHypothesis avhenger av propext, Classical.choice og Quot.sound.
src/Challenge.lean (20L) The five theorems of `src/Main.lean`, with `sorry` in place
of their proofs, for the too…
teoremer i denne delen: 5
theorem   riemannHypothesis
theorem   riemannZeta_eq_zero_re
theorem   LFunction_ne_zero_of_half_lt_re
theorem   LFunction_eq_zero_re
theorem   LFunction_eq_zero_re_of_isPrimitive
#### p. 148
### Hovedresultater
Hovedresultatet er at maskinen, ikke en matematiker, har kontrollert beviset. Det er både styrken og begrensningen: en kjerne kan ikke overses, men den leser ingen kommentarer og ingen guide.
Comparatorgodkjenningen og aksiomlista er det nærmeste man kommer en kvittering.
#### p. 149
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
Note that `ring` works primarily in *commutative* rings. If you have a
noncommutative ring, abelian group or module, consider using
`noncomm_ring`, `abel` or `module` instead.
⚠ [9734/9843] Replayed New.Exchange.CrudeRows
warning: src/New/Exchange/CrudeRows.lean:104:89: Unused tactic linter: `<;>`
should be replaced with `;` or be removed.
#### p. 150
### Avhengigheter til tidligere kapitler
Alle tidligere deler. Verifikasjonen er meningsløs uten beviset den kontrollerer.
importer fra denne delen: 1 moduler
Statements:1
#### p. 151
## Del VIII - Comparator og aksiomrevisjon
Kjernen, nanoda, Comparator og aksiomrevisjonen: PrintAxioms.lean, Challenge.lean og comparator.json. Det nærmeste man kommer en kvittering.
#### p. 152
### Begreper og definisjoner
Underdelen er to filer (25 linjer, 0 deklarasjoner) og leser nøklene i comparator.json: challenge_module Challenge, solution_module Main, de fem theorem_names, permitted_axioms og enable_nanoda.
moduler: 2 filer · 25 linjer · deklarasjoner: 0
challenge_module: Challenge
solution_module: Main
theorem_names: ["riemannHypothesis", "riemannZeta_eq_zero_re",
"LFunction_n
definition_names: []
permitted_axioms: ["propext", "Quot.sound", "Classical.choice"]
enable_nanoda: true
#### p. 153
### Støttende lemmaer
Støttel-emmaene er de kjørbare kontrollene: linjene #print axioms for hvert av de fem teoremene i scripts/PrintAxioms.lean, som skriver ut hvilke aksiomer de avhenger av.
lemmaer i denne delen: 0
#print axioms riemannHypothesis
#print axioms riemannZeta_eq_zero_re
#print axioms LFunction_ne_zero_of_half_lt_re
#print axioms LFunction_eq_zero_re
#print axioms LFunction_eq_zero_re_of_isPrimitive
#### p. 154
### Mellomliggende teoremer
Ingen egne teoremer (0 teoremer): aksiomrevisjonen er et verktøykall, ikke et teorem. comparator.json tillater bare propext, Classical.choice og Quot.sound.
teoremer i denne delen: 0
#### p. 155
### Hovedresultater
Hovedresultatet er det siterte comparator.json og de kjørbare kontrollene: maskinen, ikke en matematiker, har kontrollert beviset. Det er både styrken og begrensningen - kjernen leser ingen kommentarer.
#### p. 156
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
#print axioms LFunction ne zero of half lt re
#### p. 157
### Avhengigheter til tidligere kapitler
Alle tidligere deler, og konkret Main (én avhengighet).
Verifikasjonen er meningsløs uten beviset den kontrollerer.
importer fra denne delen: 1 moduler
Main:1
#### p. 158
## Del VIII - Verifikasjonens grenser
Et bevist teorem og et forstått teorem er to forskjellige ting. Dette vedlegget handler om hva maskinkontrollen faktisk gir oss, og hva den ikke kan gi oss.
#### p. 159
### Begreper og definisjoner
de Bruijn-kriteriet sier at et bevissystem er til å stole på hvis kjernen er liten nok til at et menneske kan lese den for hånd. Leans kjerne er noen tusen linjer, og nanoda er en uavhengig kontroll av de samme bevisene. Da vet vi at logikkens regler er fulgt. Men kjernen kontrollerer bare gyldighet: at konklusjonen følger av premissene.
Den leser ingen kommentarer, ingen motivering, ingen guide. Den kan ikke skille et innsiktsfullt bevis fra en uleselig labyrint av utprøvinger.
src/Challenge.lean (20L) The five theorems of `src/Main.lean`, with `sorry` in place
of their proofs, for the too…
moduler: 3 filer · 45 linjer · deklarasjoner: 5
#### p. 160
### Støttende lemmaer
To grenser ligger utenfor kjernen. Den første er blindsonen: kjernen sier ikke om dette er påstanden vi mente å bevise, og ikke om påstanden betyr noe. Den koblingen lages for hånd, av Comparator, som sammenlikner Challenge.lean med Main.lean.
Den andre er ufullstendighet: et formelt system fanger ikke all sannhet, og kjernen avgjør bare hva som følger av de aksiomene vi selv har valgt. propext, Classical.choice og Quot.sound er antakelser, ikke bevis.
src/Challenge.lean (20L) The five theorems of `src/Main.lean`, with `sorry` in place
of their proofs, for the too…
lemmaer i denne delen: 0
#### p. 161
### Mellomliggende teoremer
Surveyability: i klassisk matematikk regnes et bevis først som avgjort når et menneskelig sinn kan gripe hvorfor det virker, og se at ingen skjult tankefeil eller degenerert grensetilfelle har sneket seg forbi intuisjonen. Et orakel som sier gyldig avgjør ikke det. Her ligger et Lean-tre med titusener av linjer: ingen leser dem i sin helhet. Det som lar seg overse, er påstanden, aksiomene og strukturen.
src/Challenge.lean (20L) The five theorems of `src/Main.lean`, with `sorry` in place
of their proofs, for the too…
teoremer i denne delen: 5
theorem   riemannHypothesis
theorem   riemannZeta_eq_zero_re
theorem   LFunction_ne_zero_of_half_lt_re
theorem   LFunction_eq_zero_re
theorem   LFunction_eq_zero_re_of_isPrimitive
#### p. 162
### Hovedresultater
Konklusjonen er todelt. de Bruijn-kriteriet løser maskintillit: datamaskinen gjorde ingen logisk feil. Det etterlater epistemisk tillit åpent: om vi faktisk forstår hva som er bevist, og hvorfor. Boka gir en maskinkontrollert påstand, to kjerner og en aksiomliste. Det siste spørsmålet er leserens: er dette de riktige fem påstandene, og forstår vi argumentet?
#### p. 163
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
#print axioms LFunction ne zero of half lt re
#### p. 164
### Avhengigheter til tidligere kapitler
Alle tidligere deler, og litteraturen om bevissystemers kjerne og om hva et bevis egentlig er. Verifikasjonen er meningsløs uten beviset den kontrollerer.
importer fra denne delen: 2 moduler
Main:1
Statements:1
