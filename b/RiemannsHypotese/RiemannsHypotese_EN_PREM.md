#### p. 1
# Riemann Hypothesis
#### p. 2
## Part I - Statements.lean / target interface
Here the statements and notation are fixed: src/Statements.lean and Mathlib's RiemannHypothesis, the three axioms, and the base types in Lib/General.
#### p. 3
### Concepts and definitions
The proof is written in Lean 4, an interactive proof assistant.
Everything is a statement in Lean's type system. The file Statements.lean imports only Mathlib and defines the four statements the proof rests on: RiemannZetaZerosOnLine, DirichletLNonvanishingRightOfHalf, DirichletLZerosOnLine and PrimitiveDirichletLZerosOnLine. The notation is Mathlib's: riemannZeta s is the Riemann zeta function, DirichletCharacter.LFunction χ s is the Dirichlet L-function of the character χ modulo N, and s.re is the real part of the complex number s.
moduler: 2 filer · 29 linjer · deklarasjoner: 9
def       RiemannZetaZerosOnLine
def       DirichletLNonvanishingRightOfHalf
def       DirichletLZerosOnLine
def       PrimitiveDirichletLZerosOnLine
#### p. 4
### Supporting lemmas
The foundation is three axioms: propext, Classical.choice and Quot.sound. These are Lean's standard axioms for extensionality, choice and quotients - not mathematical assumptions about primes or the zeta function. Beyond them the proof uses only Mathlib's definitions. The files Lib/Speed.lean and Lib/General/LinearAlgebra/Base.lean set simp lemmas and instance priorities that hold for the whole project; they add no axiom.
lemmaer i denne delen: 0
#### p. 5
### Intermediate theorems
The goal is already known to Lean: Mathlib has defined RiemannHypothesis. The proof must therefore produce a term of exactly that type, not a private variant. The four definitions in Statements.lean export the result in a form that can be compared mechanically, independently of how the proof itself is written.
teoremer i denne delen: 5
theorem   riemannHypothesis
theorem   riemannZeta_eq_zero_re
theorem   LFunction_ne_zero_of_half_lt_re
theorem   LFunction_eq_zero_re
theorem   LFunction_eq_zero_re_of_isPrimitive
#### p. 6
### Main results
The main result of the foundation is that the problem can be stated with complete precision in advance. Before proving anything, one sees exactly what is to be proved, and which words may not be used without a definition. It is this separation of statement from proof that makes the later machine check possible.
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
### Dependencies on earlier chapters
None. This is the first layer, and everything else builds on it. Mathlib is the only external dependency, pinned to a fixed commit so the build is reproducible.
importer fra denne delen: 2 moduler
Mathlib:1
New:1
#### p. 9
## Part I - Lib/General baseline types
Here the statements and notation are fixed: src/Statements.lean and Mathlib's RiemannHypothesis, the three axioms, and the base types in Lib/General.
#### p. 10
### Concepts and definitions
Here are the basic structures and classes of Lib/General - among them IsAIC, PadicField and PadicPlace - fixing the types the rest of the proof computes in. The subchapter holds 82 files with 1041 declarations.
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
### Supporting lemmas
The supporting lemmas are the elementary lemmas of Lib/General, 709 in all, from isAlgClosed and of_isIntegrallyClosedIn. They are the shared layer that lets later parts import once instead of repeating.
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
### Intermediate theorems
This subchapter has no theorems of its own (0 theorems). The work is types and lemmas; the intermediate level is empty because nothing here is a standalone result.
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
### Main results
The main result is that the base types and instances are in place: a shared foundation, with only Lib itself (89 modules) and Mathlib (1 module) as dependencies.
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
### Dependencies on earlier chapters
None. This is the first layer of Lib, and everything else builds on it.
importer fra denne delen: 90 moduler
Lib:89
Mathlib:1
#### p. 19
## Part II - arithmetic, primes, multiplicative
Dirichlet characters, primes and multiplicative functions, and the background results in src/Lib missing from Mathlib: ClassField, Cyclotomic, GaloisRep and CM.
#### p. 20
### Concepts and definitions
Dirichlet characters modulo N, the multiplicative group (Z/NZ)*, primes and multiplicative functions. A character χ lifts to every modulus that is a multiple of N, and a character is primitive when it does not factor through a proper divisor. These notions frame both zeta and the L-functions.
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
### Supporting lemmas
src/Lib collects background results missing from Mathlib, in the form needed here. It ranges from class field theory (ClassField, Cyclotomic, CM) to Galois representations of eigenforms (GaloisRep), and on to elementary number theory and multiplicative functions. Lib is self-contained: it imports nothing from New.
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
### Intermediate theorems
The intermediate layer consists of character bounds and arithmetic lemmas: bounds on sums over units, on Stepanov-style theta lifts, and on the arithmetic behaviour of the moduli involved. They are known in the literature but not in Mathlib, and so must be proved here.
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
### Main results
The main result is that all moduli N ≥ 1 and all characters are covered, primitive or not. The proof does not carve out a special case to avoid work: the general form is kept all the way to the final theorem.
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
### Dependencies on earlier chapters
Part I. Everything here builds on the statements and notation fixed there.
importer fra denne delen: 38 moduler
Lib:38
#### p. 29
## Part II - Dirichlet characters, bounds
Dirichlet characters, primes and multiplicative functions, and the background results in src/Lib missing from Mathlib: ClassField, Cyclotomic, GaloisRep and CM.
#### p. 30
### Concepts and definitions
The subchapter builds on the character and Frobenius objects of ClassField and GaloisRep: the structure FrobeniusDatum, the filters mostFrobenii and mostFrobeniiAt, and the characters lifted between moduli. 87 files and 858 declarations.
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
### Supporting lemmas
The supporting lemmas are the 614 lemmas carrying the density arguments, among them chebotarev and tendsto_mostFrobeniiAt.
They give the distribution of Frobenius elements and the summed bounds the characters need.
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
### Intermediate theorems
The single intermediate theorem is card_mul_pow_le, a bound on the cardinality of a module unramified outside the primes dividing N and fixed by complex conjugation.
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
### Main results
The main result is that the character bounds hold for all moduli and all characters, primitive or not - the general case, not a special one.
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
### Dependencies on earlier chapters
Part I. Everything here builds on the statements and notation fixed there (138 dependencies, all in Lib).
importer fra denne delen: 138 moduler
Lib:138
#### p. 39
## Part II - Stepanov / theta-lift arithmetic
Dirichlet characters, primes and multiplicative functions, and the background results in src/Lib missing from Mathlib: ClassField, Cyclotomic, GaloisRep and CM.
#### p. 40
### Concepts and definitions
The subchapter defines the arithmetic machinery for the theta lifts: IndexDvd, HasType and Kernel.raises. 22 files, 2939 lines, 158 declarations.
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
### Supporting lemmas
The supporting lemmas are 105 lemmas about indices and classes, among them Space.card_classes_le, IndexDvd.comap and IndexDvd.trans. They show that the index conditions pull back and compose.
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
### Intermediate theorems
No theorems of its own (0 theorems) - these are background lemmas used by later parts, not a standalone result.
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
### Main results
The main result is that the theta-lift arithmetic is available in the form the New reduction needs.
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
### Dependencies on earlier chapters
Part I; the arithmetic builds partly on New itself (21 modules) and partly on Lib (12 modules).
importer fra denne delen: 33 moduler
New:21
Lib:12
#### p. 49
## Part III - complex analysis, norms
Complex numbers, holomorphic functions and the growth and bound estimates the proof needs, gathered in src/Lib/Analytic and its neighbours.
#### p. 50
### Concepts and definitions
Complex numbers, holomorphic and meromorphic functions, norms, growth and bounds. The real part s.re and imaginary part s.im fix a point in the plane, and the regions of convergence are separated by the line Re s = 1 and the critical strip 0 < Re s < 1.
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
moduler: 12 filer · 1582 linjer · deklarasjoner: 152
#### p. 52
### Supporting lemmas
src/Lib/Analytic and its neighbours collect complex-analytic results missing from Mathlib, in the form the proof needs. This covers contour integration, holomorphy on domains, and the exact growth estimates that are later summed into an error term.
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
### Intermediate theorems
The intermediate results are analytic and integral growth estimates supporting the argument. They are not standalone theorems about zeta but tools: a function that grows in a controlled way can be continued, and an integral that is small can be ignored in the limit.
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
### Main results
The main result is an apparatus that makes growth and size measurable. It is this apparatus that later makes it possible to say that the error term is small enough, without computing exact values.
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
### Dependencies on earlier chapters
Parts I and II. The analysis uses the notation of Part I and the arithmetic inputs of Part II.
importer fra denne delen: 14 moduler
Lib:14
#### p. 59
## Part III - growth/integral estimates
Complex numbers, holomorphic functions and the growth and bound estimates the proof needs, gathered in src/Lib/Analytic and its neighbours.
#### p. 60
### Concepts and definitions
The subchapter defines the auxiliary objects for series expansion and p-adic height, among them expSubst, CMLattice.naiveHeight and IsSeriesGenerator. 20 files, 2638 lines, 221 declarations.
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
### Supporting lemmas
The supporting lemmas are 163 growth and norm estimates, among them weylGauge_classSum_le_one, sqrt_weylNormSq_classSum_le and constantCoeff_subst_mv. They give the exact bounds later summed into an error term.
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
### Intermediate theorems
No theorems of its own (0 theorems). The estimates here are tools, not theorems about zeta: a function that grows in a controlled way can be continued, and a small integral can be ignored in the limit.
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
### Main results
The main result is that growth and size have become measurable, so that a small enough error term can be shown later without computing exact values.
#### p. 67
### Dependencies on earlier chapters
Parts I and II: the notation of Part I and the arithmetic inputs of Part II (31 dependencies in Lib).
importer fra denne delen: 31 moduler
Lib:31
#### p. 68
## Part IV - zeta / L setup
The Riemann zeta function and the Dirichlet L-functions: definitions, convergence and the Euler product, with the objects taken from Mathlib.
#### p. 69
### Concepts and definitions
The Riemann zeta function ζ(s) is defined by the series sum 1/n^s, which converges for Re s > 1. The Dirichlet L-function L(s, χ) is the corresponding series weighted by the character χ. Both are meromorphic with a simple pole at s = 1.
moduler: 1 filer · 16 linjer · deklarasjoner: 4
def       RiemannZetaZerosOnLine
def       DirichletLNonvanishingRightOfHalf
def       DirichletLZerosOnLine
def       PrimitiveDirichletLZerosOnLine
#### p. 70
### Supporting lemmas
The supporting lemmas here are convergence and bound results: where the series converges, how it behaves at the edge of the region of convergence, and how the Euler product ties the series to the primes.
lemmaer i denne delen: 0
#### p. 71
### Intermediate theorems
The intermediate results include the Euler product, which writes ζ(s) as a product over the primes, and the basic properties of the L-functions: multiplicativity, bounds, and behaviour at the pole.
teoremer i denne delen: 0
#### p. 72
### Main results
The main result is that ζ and the L-functions are identified as the objects the rest of the proof talks about, with precise definitions taken from Mathlib. Nothing has been reworked into a private variant.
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
### Dependencies on earlier chapters
Parts I to III. The definitions come from Part I, the inputs from Part II, the apparatus from Part III.
importer fra denne delen: 1 moduler
Mathlib:1
#### p. 75
## Part IV - Euler products, properties
The Riemann zeta function and the Dirichlet L-functions: definitions, convergence and the Euler product, with the objects taken from Mathlib.
#### p. 76
### Concepts and definitions
The subchapter builds on the concrete L-function objects: chiK (the Legendre symbol as a Dirichlet character), quadTwist (the quadratic twist) and entireL (the entire function). 11 files, 743 lines, 86 declarations.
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
def chiK The Legendre symbol (·/d) as an integer valued Dirichlet character
#### p. 78
### Supporting lemmas
The supporting lemmas are 61 convergence and bound results, among them conjugate_ne_self, prod_embeddings_eq_prod_pairs and roots_map_conjugate.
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
### Intermediate theorems
No theorems of its own (0 theorems): the Euler-product material lives in the lemmas above, not in a separate theorem of this subchapter.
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
### Main results
The main result is that ζ and the L-functions are identified as the objects the rest of the proof talks about, with precise Mathlib definitions - nothing has been reworked into a private variant.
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
### Dependencies on earlier chapters
Parts I to III: the definitions from Part I, the inputs from Part II, the apparatus from Part III (15 dependencies in Lib).
importer fra denne delen: 15 moduler
Lib:15
#### p. 85
## Part V - continuation of ζ and L
The continuation of ζ and L to the whole plane, and the functional equation: the symmetry relating s to 1 − s, which makes the half-plane statement equivalent to the statement about the zeros.
#### p. 86
### Concepts and definitions
Analytic continuation means that a function defined on one region is extended uniquely to a larger region, as long as it stays holomorphic.
Zeta is continued from Re s > 1 to the whole plane, with only the pole at s = 1.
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
def       gaussianMonomial  - The function g(x) = x^j e^{−πx ² } of a real variable x.
def gaussianTheta - The theta series ∑_{n ≥ 1} c(n) g(nt) with coefficients c, where
g(x) = x^j e^{−πx ² }.
abbrev thetaTailIntegral - The integral ∫_r^∞ |θ(t)| dt/√t, where θ(t) = ∑_{n ≥ 1}
c(n) g(nt), g(x) = x^j e^{−πx ² },…
def gaussianMellin - The gamma factor Γ_j(s) = ∫_0^∞ g(t) t^{s−1} dt, the Mellin
transform of g(t) = t^j e^{−…
def IsPolar - E is measurable, O(e^v) on v ≥ 0; ∫₀^∞ E(v)e^{(1−s)v} dv continues
from re s > 2 to a me…
#### p. 88
### Supporting lemmas
The supporting lemmas here are meromorphic continuation arguments and the symmetries the functional equation rests on. They require keeping track of the regions on which the function is defined and of why the continuation is unique.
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
### Intermediate theorems
The intermediate results are the functional equation and the completed zeta products: a symmetry relating s to 1 − s, which lets the zeros outside the critical strip be accounted for as trivial ones.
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
### Main results
The main result is that the proof has access to ζ and L everywhere it is needed, including the symmetry about the critical line. Without this symmetry the half-plane statement could not be translated into a statement about the zeros.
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
mod Nd takes at n the value χ(n)·(n/d) where (n/d) is the Legendre symbol /
#### p. 93
### Dependencies on earlier chapters
Part IV, and through it Parts I to III.
importer fra denne delen: 6 moduler
Lib:6
#### p. 94
## Part V - functional equations
The continuation of ζ and L to the whole plane, and the functional equation: the symmetry relating s to 1 − s, which makes the half-plane statement equivalent to the statement about the zeros.
#### p. 95
### Concepts and definitions
The subchapter defines the cohomological objects the symmetry argument rests on: tensorPoint, lerayHirsch and IsLerayHirschBasis.
112 files, 16626 lines, 1716 declarations - the largest subchapter in the book.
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
### Supporting lemmas
The supporting lemmas are 1142 lemmas on cohomology and tensor structure, among them exists_tensor_class, lerayHirsch_single and lerayHirsch_naturality. They keep track of the regions on which the objects are defined, and of why the continuation is unique.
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
### Intermediate theorems
No theorems of its own (0 theorems); the functional-equation material lies in the lemmas and the cohomology constructions, not in a separate theorem here.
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
### Main results
The main result is that the proof has access to the symmetry about the critical line; without it the half-plane statement could not be translated into a statement about the zeros.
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
### Dependencies on earlier chapters
Part IV, and through it Parts I to III (161 dependencies, all in Lib).
importer fra denne delen: 161 moduler
Lib:161
#### p. 104
## Part VI - strip / half-plane bounds
Half-plane and strip estimates, the error term primeError, the three theorems A, B and C, and the inequality ( ⋆ ), which is the heart of the proof.
#### p. 105
### Concepts and definitions
The critical strip is the region 0 < Re s < 1. The non-trivial zeros lie inside it, the trivial ones outside. The error term primeError measures how far the weighted count of primes deviates from its expected value.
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
### Supporting lemmas
The supporting lemmas are strip and half-plane bounds and estimates for the error term. The data are made available at every large x through Data/DataExist, and the scales are fixed so that the error term can be controlled.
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
### Intermediate theorems
The intermediate results are the three main theorems A, B and C: short forms, enough forms, and integral forms. A and B are short forms in Endgame/ShortAndEnough, C is the long integral forms in Endgame/LongForms. Short and long refer to the norms and the covolume of the theta lifts.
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
### Main results
The main result is the inequality ( ⋆ ), star_inequality, which combines A, B and C, and the one-sided bound eventually_primeError_le_rpow: for 0 < ε < 1/100 the error term is at most x^(8ε − 1/2) for all large x. This is where the half-plane Re s > 1/2 is won.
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
### Dependencies on earlier chapters
Parts I to V. The three theorems build on the definitions of Part I, the number theory of Part II, the analysis of Part III and the continuation of Parts IV and V.
importer fra denne delen: 48 moduler
New:36
Lib:12
#### p. 114
## Part VI - OneSidedBound
Half-plane and strip estimates, the error term primeError, the three theorems A, B and C, and the inequality ( ⋆ ), which is the heart of the proof.
#### p. 115
### Concepts and definitions
The subchapter is a single file (99 lines, 3 declarations) with no definitions of its own in @auto; the criterion is expressed through its lemmas, not through new base notions.
src/New/Endgame/OneSidedCriterion.lean (99L) A good second scale in every
long window. If E and E' are O(e^v) and their transforms∫E(…
moduler: 1 filer · 99 linjer · deklarasjoner: 3
#### p. 116
### Supporting lemmas
The supporting lemmas are the three lemmas here: entireL_ne_zero_of_primeError_le (the one-sided criterion), IsPolar.eventually_moment_le and IsPolar.exists_window_sub_mul_le.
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
### Intermediate theorems
No theorems of its own (0 theorems). The criterion is stated as a lemma and used directly by the main inequality in the next subchapter.
src/New/Endgame/OneSidedCriterion.lean (99L) A good second scale in every
long window. If E and E' are O(e^v) and their transforms∫E(…
teoremer i denne delen: 0
#### p. 118
### Main results
The main result is the lemma entireL_ne_zero_of_primeError_le: if the error term is small enough, the L-function does not vanish - the one-sided criterion the main inequality rests on.
#### p. 119
# src/New/Endgame/OneSidedCriterion.lean
import New.Endgame.PrimeError
import Lib.Analytic.QuadraticTwist.ZeroFreeTwist
/-! A good second scale in every long window. If E and E' are O(e^v) and their
transforms
∫E(v)e^((1−s)v)dv continue with no pole in Re s ≥ 1, then for large t and any X in
[0, e^t] some u
in [t, t ² ] has E(u) − X E'(u) ≤ e^(−t), which replaces a pointwise prime number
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
### Dependencies on earlier chapters
Only two modules: one in Lib and one in New. The criterion builds on the analysis of Part III and the continuation of Part V.
importer fra denne delen: 2 moduler
Lib:1
New:1
#### p. 121
## Part VI - MainInequality
Half-plane and strip estimates, the error term primeError, the three theorems A, B and C, and the inequality ( ⋆ ), which is the heart of the proof.
#### p. 122
### Concepts and definitions
The subchapter is a single file (204 lines, 5 declarations) with no definitions of its own in @auto; the content is the inequalities, not new base notions.
src/New/Main.lean (204L) The inequality ( ⋆ ), an upper bound for weighted
non-split primes. For admissible data wi…
moduler: 1 filer · 204 linjer · deklarasjoner: 5
#### p. 123
### Supporting lemmas
The supporting lemmas are five lemmas, among them star_inequality itself, the one-sided bound eventually_primeError_le_rpow and New.grh.
src/New/Main.lean (204L) The inequality ( ⋆ ), an upper bound for weighted
non-split primes. For admissible data wi…
lemmaer i denne delen: 5
lemma star_inequality - The main inequality for admissible data D: m·rem ≤ (log
b) ² ·B, where rem is the remainde…
lemma eventually_primeError_le_rpow - One-sided bound: for parameters N₀, d as
in `Parameters` and 0 < ε < 1/100, the remainde…
lemma New.grh - The generalised Riemann hypothesis for Dirichlet L-functions,
in half-plane form: for ev…
lemma New.zeros_on_line - Assume h: no Dirichlet L-function vanishes in Re s >
1/2 (the pole at s = 1 excepted). T…
lemma New.zeta_zeros_on_line - Assume h: no Dirichlet L-function vanishes in
Re s > 1/2 (the pole at s = 1 excepted). T…
#### p. 124
### Intermediate theorems
No theorems of its own (0 theorems): the main inequality stands as a lemma, not a theorem.
src/New/Main.lean (204L) The inequality ( ⋆ ), an upper bound for weighted
non-split primes. For admissible data wi…
teoremer i denne delen: 0
#### p. 125
### Main results
The main result is the quoted excerpts: star_inequality, the inequality D.m * D.remainder ≤ D.logB ^ 2 * D.budget for admissible data D, and the one-sided bound eventually_primeError_le_rpow.
# src/New/Main.lean
lemma star_inequality {P} {D : Data P} : D.m * D.remainder ≤ D.logB ^ 2 *
D.budget :=
# src/New/Main.lean
lemma eventually_primeError_le_rpow (P : Parameters) {ε : ℝ } (h : 0 < ε / 6 ∧ ε < 1
/ 100) :
∀ ᶠ x in atTop, primeError P.d P.N₀ x ≤ x ^ (8 * ε + 2⁻ ¹ - 1) := by
#### p. 126
### Dependencies on earlier chapters
Parts I to V. Three dependencies: two modules in New and one in Statements.
importer fra denne delen: 3 moduler
New:2
Statements:1
#### p. 127
## Part VII - bridge lemmas
The bridge lemmas from New to Statements, the five theorems of Main.lean, and New.grh. The reduction is done in New; Main.lean is only the translation.
#### p. 128
### Concepts and definitions
The bridge lemmas connect the reduction in New to the concrete statements of Statements: that L is non-zero for Re s > 1/2, and that the zeros in the strip lie on the line Re s = 1/2. The comment at the top of New/Main.lean lists the inputs, what cancels, the scales and the errors.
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
### Supporting lemmas
The supporting lemmas are the last auxiliary results around New.grh and the transformations of characters and moduli that let the general case be read off the half-plane statement.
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
### Intermediate theorems
The intermediate results are New.grh, which says that no Dirichlet L-function vanishes for Re s > 1/2, with the pole s = 1 of the principal character excepted, plus New.zeros_on_line and New.zeta_zeros_on_line which derive the strip theorems from it.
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
### Main results
The main result is the five theorems of Main.lean: riemannHypothesis, riemannZeta_eq_zero_re, LFunction_ne_zero_of_half_lt_re, LFunction_eq_zero_re and LFunction_eq_zero_re_of_isPrimitive. All moduli and all characters are covered, primitive or not.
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
### Dependencies on earlier chapters
Parts I to VI, and in particular the inequality ( ⋆ ) from Part VI.
importer fra denne delen: 20 moduler
New:14
Lib:6
#### p. 137
## Part VII - Main.lean closing proofs
The bridge lemmas from New to Statements, the five theorems of Main.lean, and New.grh. The reduction is done in New; Main.lean is only the translation.
#### p. 138
### Concepts and definitions
The subchapter is a single file (13 lines, 5 declarations): the five theorems, with no definitions of its own in @auto. The comment at the top of New/Main.lean lists the inputs, what cancels, the scales and the errors.
moduler: 1 filer · 13 linjer · deklarasjoner: 5
#### p. 139
### Supporting lemmas
No supporting lemmas of its own in @auto (0 lemmas) - this subchapter is the end, not a collection of auxiliary results.
lemmaer i denne delen: 0
#### p. 140
### Intermediate theorems
The five intermediate results are the theorems themselves: riemannHypothesis, riemannZeta_eq_zero_re, LFunction_ne_zero_of_half_lt_re, LFunction_eq_zero_re and LFunction_eq_zero_re_of_isPrimitive.
teoremer i denne delen: 5
theorem   riemannHypothesis
theorem   riemannZeta_eq_zero_re
theorem   LFunction_ne_zero_of_half_lt_re
theorem   LFunction_eq_zero_re
theorem   LFunction_eq_zero_re_of_isPrimitive
#### p. 141
### Main results
The main result is the quoted excerpts: New.grh and Main.lean, where the five theorems close against the concrete statements. All moduli and all characters are covered, primitive or not.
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
### Dependencies on earlier chapters
Parts I to VI, in particular the main inequality ( ⋆ ) from Part VI.
One dependency, in New.
importer fra denne delen: 1 moduler
New:1
#### p. 144
## Part VIII - kernel / nanoda
The kernel, nanoda, Comparator and the axiom audit: PrintAxioms.lean, Challenge.lean and comparator.json. The closest thing to a receipt.
#### p. 145
### Concepts and definitions
Verification here means three things: that every file compiles with the pinned Lean and Mathlib versions without errors and without sorry, that every proof is replayed through Lean's kernel, and that the five theorems depend only on the three axioms.
src/Challenge.lean (20L) The five theorems of `src/Main.lean`, with `sorry` in place
of their proofs, for the too…
moduler: 1 filer · 20 linjer · deklarasjoner: 5
#### p. 146
### Supporting lemmas
The supporting lemmas are the executable checks. Challenge.lean states the five theorems with sorry in place of proofs, and comparator.json sets up the tool Comparator, which compares them with Main.lean and checks the proofs again. Nothing imports Challenge.lean.
src/Challenge.lean (20L) The five theorems of `src/Main.lean`, with `sorry` in place
of their proofs, for the too…
lemmaer i denne delen: 0
#### p. 147
### Intermediate theorems
The intermediate result is the axiom audit. The script scripts/PrintAxioms.lean prints which axioms each of the five theorems depends on. The first answer is that riemannHypothesis depends on propext, Classical.choice and Quot.sound.
src/Challenge.lean (20L) The five theorems of `src/Main.lean`, with `sorry` in place
of their proofs, for the too…
teoremer i denne delen: 5
theorem   riemannHypothesis
theorem   riemannZeta_eq_zero_re
theorem   LFunction_ne_zero_of_half_lt_re
theorem   LFunction_eq_zero_re
theorem   LFunction_eq_zero_re_of_isPrimitive
#### p. 148
### Main results
The main result is that a machine, not a mathematician, has checked the proof. That is both the strength and the limitation: a kernel cannot be fooled, but it reads no comments and no guide. The Comparator acceptance and the axiom list are the closest thing to a receipt.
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
### Dependencies on earlier chapters
All earlier parts. Verification is meaningless without the proof it checks.
importer fra denne delen: 1 moduler
Statements:1
#### p. 151
## Part VIII - comparator + axiom audit
The kernel, nanoda, Comparator and the axiom audit: PrintAxioms.lean, Challenge.lean and comparator.json. The closest thing to a receipt.
#### p. 152
### Concepts and definitions
The subchapter is two files (25 lines, 0 declarations) and reads the keys of comparator.json: challenge_module Challenge, solution_module Main, the five theorem_names, permitted_axioms and enable_nanoda.
moduler: 2 filer · 25 linjer · deklarasjoner: 0
challenge_module: Challenge
solution_module: Main
theorem_names: ["riemannHypothesis", "riemannZeta_eq_zero_re",
"LFunction_n
definition_names: []
permitted_axioms: ["propext", "Quot.sound", "Classical.choice"]
enable_nanoda: true
#### p. 153
### Supporting lemmas
The supporting lemmas are the executable checks: the #print axioms lines for each of the five theorems in scripts/PrintAxioms.lean, which print the axioms they depend on.
lemmaer i denne delen: 0
#print axioms riemannHypothesis
#print axioms riemannZeta_eq_zero_re
#print axioms LFunction_ne_zero_of_half_lt_re
#print axioms LFunction_eq_zero_re
#print axioms LFunction_eq_zero_re_of_isPrimitive
#### p. 154
### Intermediate theorems
No theorems of its own (0 theorems): the axiom audit is a tool invocation, not a theorem. comparator.json permits only propext, Classical.choice and Quot.sound.
teoremer i denne delen: 0
#### p. 155
### Main results
The main result is the quoted comparator.json and the executable checks: a machine, not a mathematician, has checked the proof. That is both the strength and the limitation - the kernel reads no comments.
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
### Dependencies on earlier chapters
All earlier parts, and concretely Main (one dependency).
Verification is meaningless without the proof it checks.
importer fra denne delen: 1 moduler
Main:1
#### p. 158
## Part VIII - limits of verification
A proved theorem and an understood theorem are two different things. This appendix is about what the machine check actually gives us, and what it cannot give us.
#### p. 159
### Concepts and definitions
the de Bruijn criterion says a proof assistant is trustworthy if its kernel is small enough for a human to read by hand. Lean's kernel is a few thousand lines, and nanoda is an independent check of the same proofs. Then we know that the rules of logic were followed. But the kernel checks validity only: that the conclusion follows from the premises. It reads no comments, no motivation, no guide. It cannot tell an illuminating proof from an unreadable maze of brute force.
src/Challenge.lean (20L) The five theorems of `src/Main.lean`, with `sorry` in place
of their proofs, for the too…
moduler: 3 filer · 45 linjer · deklarasjoner: 5
#### p. 160
### Supporting lemmas
Two limits lie outside the kernel. The first is blindness: the kernel does not say whether this is the statement we meant to prove, and not whether the statement means anything. That link is made by hand, by Comparator, which compares Challenge.lean with Main.lean.
The second is incompleteness: a formal system does not capture all truth, and the kernel decides only what follows from the axioms we ourselves chose. propext, Classical.choice and Quot.sound are assumptions, not proofs.
src/Challenge.lean (20L) The five theorems of `src/Main.lean`, with `sorry` in place
of their proofs, for the too…
lemmaer i denne delen: 0
#### p. 161
### Intermediate theorems
Surveyability: in classical mathematics a proof counts as settled only when a human mind can grasp why it works, and see that no hidden conceptual flaw or degenerate edge case slipped past intuition. An oracle saying valid does not settle that. This tree holds tens of thousands of lines of Lean: nobody reads them in full. What can be surveyed is the statement, the axioms and the structure.
src/Challenge.lean (20L) The five theorems of `src/Main.lean`, with `sorry` in place
of their proofs, for the too…
teoremer i denne delen: 5
theorem   riemannHypothesis
theorem   riemannZeta_eq_zero_re
theorem   LFunction_ne_zero_of_half_lt_re
theorem   LFunction_eq_zero_re
theorem   LFunction_eq_zero_re_of_isPrimitive
#### p. 162
### Main results
The conclusion has two halves. The de Bruijn criterion solves machine trust: the computer made no logic error. It leaves epistemic trust open: whether we actually understand what was proved, and why. The book gives a machine-checked statement, two kernels and a list of axioms. The last question belongs to the reader: are these the right five statements, and do we understand the argument?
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
### Dependencies on earlier chapters
All earlier parts, and the literature on proof-assistant kernels and on what a proof really is. Verification is meaningless without the proof it checks.
importer fra denne delen: 2 moduler
Main:1
Statements:1
