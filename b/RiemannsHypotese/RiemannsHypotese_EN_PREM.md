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
src/Lib/General/Algebra/AdicRingHomExt.lean  (144L)  General lemmas of commutative
src/Lib/General/Algebra/BlockFittingBound.lean  (30L)  General lemmas of commutative
src/Lib/General/Algebra/CechDescent.lean  (220L)  General lemmas of commutative and g
src/Lib/General/Algebra/DepthBounds.lean  (71L)  General lemmas of commutative and g
src/Lib/General/Algebra/DisjointUnions.lean  (17L)  General lemmas of commutative and
src/Lib/General/Algebra/FaithfulChar.lean  (19L)  General lemmas of commutative and g
src/Lib/General/Algebra/FittingDuality.lean  (280L)  General lemmas of commutative an
src/Lib/General/Algebra/GeneralisedIndex.lean  (41L)  General lemmas of commutative a
src/Lib/General/Algebra/InertResidue.lean  (32L)  A general count of the fixed points of an
src/Lib/General/Algebra/JetChainRule.lean  (43L)  General lemmas of commutative and g
src/Lib/General/Algebra/JetRename.lean  (12L)  General lemmas of commutative and gen
src/Lib/General/Algebra/LatticeComplement.lean  (102L)  General lemmas of commutati
src/Lib/General/Algebra/MultivariateHensel.lean  (24L)  General lemmas of commutativ
src/Lib/General/Algebra/RingActions.lean  (83L)  General lemmas of commutative and ge
src/Lib/General/Algebra/SuccessiveApprox.lean  (34L)  General lemmas of commutative an
src/Lib/General/Algebra/SumOverUnits.lean  (9L)  General lemmas of commutative and g
src/Lib/General/Algebra/TangentNakayama.lean  (25L)  General lemmas of commutativ
src/Lib/General/Algebra/TensorCohomology.lean  (72L)  General lemmas of commutative
src/Lib/General/Algebra/ZerosCostDegree.lean  (313L)  Known result: Combinatorial Nul
src/Lib/General/Analysis/FundamentalDomain.lean  (132L)  General lemmas of real and
src/Lib/General/Analysis/HolomorphicIntegral.lean  (123L)  General lemmas of real and
src/Lib/General/Analysis/OstrowskiTaussky.lean  (106L)  General lemmas of real and com
src/Lib/General/Analysis/ZpowSum.lean  (91L)  General lemmas (textbook or folklore) of a
src/Lib/General/Combinatorics/Average.lean  (120L)  General lemmas of combinatorics (te
src/Lib/General/Geometry/ChartedSchemes lean Part of: Descent of torsion (33L) General lemmas of algebraic geom
#### p. 12
### Supporting lemmas
The supporting lemmas are the elementary lemmas of Lib/General, 709 in all, from isAlgClosed and of_isIntegrallyClosedIn. They are the shared layer that lets later parts import once instead of repeating.
#### p. 13
src/Lib/General/Algebra/AdicRingHomExt.lean  (144L)  General lemmas of commutative
src/Lib/General/Algebra/BlockFittingBound.lean  (30L)  General lemmas of commutative
src/Lib/General/Algebra/CechDescent.lean  (220L)  General lemmas of commutative and g
src/Lib/General/Algebra/DepthBounds.lean  (71L)  General lemmas of commutative and g
src/Lib/General/Algebra/DisjointUnions.lean  (17L)  General lemmas of commutative and
src/Lib/General/Algebra/FaithfulChar.lean  (19L)  General lemmas of commutative and g
src/Lib/General/Algebra/FittingDuality.lean  (280L)  General lemmas of commutative an
src/Lib/General/Algebra/GeneralisedIndex.lean  (41L)  General lemmas of commutative a
src/Lib/General/Algebra/InertResidue.lean  (32L)  A general count of the fixed points of an
src/Lib/General/Algebra/JetChainRule.lean  (43L)  General lemmas of commutative and g
src/Lib/General/Algebra/JetRename.lean  (12L)  General lemmas of commutative and gen
src/Lib/General/Algebra/LatticeComplement.lean  (102L)  General lemmas of commutati
src/Lib/General/Algebra/MultivariateHensel.lean  (24L)  General lemmas of commutativ
src/Lib/General/Algebra/RingActions.lean  (83L)  General lemmas of commutative and ge
src/Lib/General/Algebra/SuccessiveApprox.lean  (34L)  General lemmas of commutative an
src/Lib/General/Algebra/SumOverUnits.lean  (9L)  General lemmas of commutative and g
src/Lib/General/Algebra/TangentNakayama.lean  (25L)  General lemmas of commutativ
src/Lib/General/Algebra/TensorCohomology.lean  (72L)  General lemmas of commutative
src/Lib/General/Algebra/ZerosCostDegree.lean  (313L)  Known result: Combinatorial Nul
src/Lib/General/Analysis/FundamentalDomain.lean  (132L)  General lemmas of real and
src/Lib/General/Analysis/HolomorphicIntegral.lean  (123L)  General lemmas of real and
src/Lib/General/Analysis/OstrowskiTaussky.lean  (106L)  General lemmas of real and com
src/Lib/General/Analysis/ZpowSum.lean  (91L)  General lemmas (textbook or folklore) of a
src/Lib/General/Combinatorics/Average.lean  (120L)  General lemmas of combinatorics (te
src/Lib/General/Geometry/ChartedSchemes lean Part of: Descent of torsion (33L) General lemmas of algebraic geom
#### p. 14
### Intermediate theorems
This subchapter has no theorems of its own (0 theorems). The work is types and lemmas; the intermediate level is empty because nothing here is a standalone result.
#### p. 15
src/Lib/General/Algebra/AdicRingHomExt.lean  (144L)  General lemmas of commutative
src/Lib/General/Algebra/BlockFittingBound.lean  (30L)  General lemmas of commutative
src/Lib/General/Algebra/CechDescent.lean  (220L)  General lemmas of commutative and g
src/Lib/General/Algebra/DepthBounds.lean  (71L)  General lemmas of commutative and g
src/Lib/General/Algebra/DisjointUnions.lean  (17L)  General lemmas of commutative and
src/Lib/General/Algebra/FaithfulChar.lean  (19L)  General lemmas of commutative and g
src/Lib/General/Algebra/FittingDuality.lean  (280L)  General lemmas of commutative an
src/Lib/General/Algebra/GeneralisedIndex.lean  (41L)  General lemmas of commutative a
src/Lib/General/Algebra/InertResidue.lean  (32L)  A general count of the fixed points of an
src/Lib/General/Algebra/JetChainRule.lean  (43L)  General lemmas of commutative and g
src/Lib/General/Algebra/JetRename.lean  (12L)  General lemmas of commutative and gen
src/Lib/General/Algebra/LatticeComplement.lean  (102L)  General lemmas of commutati
src/Lib/General/Algebra/MultivariateHensel.lean  (24L)  General lemmas of commutativ
src/Lib/General/Algebra/RingActions.lean  (83L)  General lemmas of commutative and ge
src/Lib/General/Algebra/SuccessiveApprox.lean  (34L)  General lemmas of commutative an
src/Lib/General/Algebra/SumOverUnits.lean  (9L)  General lemmas of commutative and g
src/Lib/General/Algebra/TangentNakayama.lean  (25L)  General lemmas of commutativ
src/Lib/General/Algebra/TensorCohomology.lean  (72L)  General lemmas of commutative
src/Lib/General/Algebra/ZerosCostDegree.lean  (313L)  Known result: Combinatorial Nul
src/Lib/General/Analysis/FundamentalDomain.lean  (132L)  General lemmas of real and
src/Lib/General/Analysis/HolomorphicIntegral.lean  (123L)  General lemmas of real and
src/Lib/General/Analysis/OstrowskiTaussky.lean  (106L)  General lemmas of real and com
src/Lib/General/Analysis/ZpowSum.lean  (91L)  General lemmas (textbook or folklore) of a
src/Lib/General/Combinatorics/Average.lean  (120L)  General lemmas of combinatorics (te
src/Lib/General/Geometry/ChartedSchemes lean Part of: Descent of torsion (33L) General lemmas of algebraic geom
#### p. 16
### Main results
The main result is that the base types and instances are in place: a shared foundation, with only Lib itself (89 modules) and Mathlib (1 module) as dependencies.
#### p. 17
# src/Lib/General/LinearAlgebra/Base.lean
import Mathlib
/-! General lemmas of linear algebra and matrices (textbook or folklore).
This file: Instance priorities, shortcut instances, simp set-up; Mathlib matrix lemmas restat
classical decidability. -/
/-- The proposition that α is empty, that is, has no elements; a synonym for `IsEmpty α`. -/
def IsVoid := IsEmpty
@[simp 1001] lemma isEmpty_iff_isVoid α : IsEmpty α ↔ IsVoid α := .rfl
attribute [instance 20] MonTypeEquivalenceMon.monMonoid
CommMonTypeEquivalenceCommMon.commMonCommMonoid GrpTypeEquivalence
IsPurelyInseparable.isIntegral NonUnitalNonAssocSemiring.toAddCommMonoid
IsDedekindDomain.toIsDomain SetLike.GradeZero.instCommSemiring SetLike.GradeZ
SetLike.GradeZero.instSemiring SetLike.GradeZero.instRing SetLike.GradeZero.instCom
SetLike.GradeZero.instCommMonoid MulSemiringAction.toDistribMulAction AddQu
AddQuantale.instAddRightMono LieAdmissibleAlgebra.toModule RightPreLieAlgebra
LeftPreLieAlgebra.toModule LieAlgebra.toModule LieRing.toAddCommGroup
Action.FintypeCat.instMulActionObjFiniteOf NonarchimedeanRing.toIsTopologicalRin
NonarchimedeanAddGroup.toIsTopologicalAddGroup LieRinehartAlgebra.toIsScalarTo
GroupConeClass.toSubmonoidClass IsAffineAddMonoid.toHasUniqueDiv IsAffineAddM
instNontrivialOfCharZero MeasureTheory.instSFiniteOfCountable
CategoryTheory.Limits.instHasProductsOfShapeOfHasCountableProductsOfCountable
CategoryTheory Limits instHasCoproductsOfShapeOfHasCountableCoproductsOfCounta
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
src/Lib/CM/FormalGroup/FormalHeight.lean  (204L)  Known result: Height of the forma
src/Lib/CM/Genus/QuadraticZeta.lean  (76L)  Known result: the class number of an imag
src/Lib/CM/KroneckerLimit/LogTheta.lean  (178L)  Known result: Kronecker's first limit
src/Lib/CM/LocalHeight/EulerAdditionFormula.lean  (50L)  Part of: Local heights and T
src/Lib/CM/LocalHeight/IntegralParameter.lean  (306L)  Local heights and Tate's trick, a
src/Lib/CM/LocalHeight/IsogenyIntegrality.lean  (165L)  Supporting lemmas (textbook or
src/Lib/CM/MainTheorem/ConjugateCurve.lean  (109L)  Part of: Main theorem of compl
src/Lib/CM/Reciprocity/SemilinearWeilLaw.lean  (79L)  Known result: the Galois action
src/Lib/CM/Sigma/CurveTheta.lean  (390L)  Known result: sigma and theta functions of a
src/Lib/CM/Sigma/PadicSeriesDefs.lean  (128L)  Supporting lemmas (textbook or folklore)
src/Lib/CM/Sigma/SigmaFunction.lean  (183L)  Part of: Sigma and theta functions of a la
src/Lib/Cyclotomic/Kolyvagin/ComponentBound.lean  (452L)  Known result: Stickelberger
src/Lib/Cyclotomic/Kolyvagin/Components.lean  (34L)  Part of: Stickelberger annihilation
src/Lib/Cyclotomic/OddSha/OddShaBound.lean  (134L)  Known result: Bound for the odd
src/Lib/Cyclotomic/Stickelberger/GaussSums.lean  (138L)  Known result: Stickelberger's fac
src/Lib/Cyclotomic/Voronoi/StickelbergerInteger.lean  (117L)  Known result: Voronoi's cong
src/Lib/General/NumberTheory/ClassNumberBound.lean  (24L)  General lemmas of alge
src/Lib/General/NumberTheory/Embeddings.lean  (20L)  General lemmas of algebraic nu
src/Lib/General/NumberTheory/FundamentalDomains.lean  (74L)  General lemmas of a
src/Lib/General/NumberTheory/LocalProduct.lean  (25L)  General lemmas of algebraic nu
src/Lib/General/NumberTheory/ProcyclicImage.lean  (29L)  General lemmas of algebraic
src/Lib/General/NumberTheory/QuadField.lean  (139L)  General lemmas of algebraic nu
src/Lib/General/NumberTheory/QuadFieldSplitting.lean  (114L)  General lemmas of alge
src/Lib/General/NumberTheory/StableLattice.lean  (110L)  General lemmas of algebraic n
src/Lib/General/NumberTheory/UpsilonValues lean Part of: Adelic Weil r (103L) General lemmas of algebraic
#### p. 22
### Supporting lemmas
src/Lib collects background results missing from Mathlib, in the form needed here. It ranges from class field theory (ClassField, Cyclotomic, CM) to Galois representations of eigenforms (GaloisRep), and on to elementary number theory and multiplicative functions. Lib is self-contained: it imports nothing from New.
#### p. 23
src/Lib/CM/FormalGroup/FormalHeight.lean  (204L)  Known result: Height of the forma
src/Lib/CM/Genus/QuadraticZeta.lean  (76L)  Known result: the class number of an imag
src/Lib/CM/KroneckerLimit/LogTheta.lean  (178L)  Known result: Kronecker's first limit
src/Lib/CM/LocalHeight/EulerAdditionFormula.lean  (50L)  Part of: Local heights and T
src/Lib/CM/LocalHeight/IntegralParameter.lean  (306L)  Local heights and Tate's trick, a
src/Lib/CM/LocalHeight/IsogenyIntegrality.lean  (165L)  Supporting lemmas (textbook or
src/Lib/CM/MainTheorem/ConjugateCurve.lean  (109L)  Part of: Main theorem of compl
src/Lib/CM/Reciprocity/SemilinearWeilLaw.lean  (79L)  Known result: the Galois action
src/Lib/CM/Sigma/CurveTheta.lean  (390L)  Known result: sigma and theta functions of a
src/Lib/CM/Sigma/PadicSeriesDefs.lean  (128L)  Supporting lemmas (textbook or folklore)
src/Lib/CM/Sigma/SigmaFunction.lean  (183L)  Part of: Sigma and theta functions of a la
src/Lib/Cyclotomic/Kolyvagin/ComponentBound.lean  (452L)  Known result: Stickelberger
src/Lib/Cyclotomic/Kolyvagin/Components.lean  (34L)  Part of: Stickelberger annihilation
src/Lib/Cyclotomic/OddSha/OddShaBound.lean  (134L)  Known result: Bound for the odd
src/Lib/Cyclotomic/Stickelberger/GaussSums.lean  (138L)  Known result: Stickelberger's fac
src/Lib/Cyclotomic/Voronoi/StickelbergerInteger.lean  (117L)  Known result: Voronoi's cong
src/Lib/General/NumberTheory/ClassNumberBound.lean  (24L)  General lemmas of alge
src/Lib/General/NumberTheory/Embeddings.lean  (20L)  General lemmas of algebraic nu
src/Lib/General/NumberTheory/FundamentalDomains.lean  (74L)  General lemmas of a
src/Lib/General/NumberTheory/LocalProduct.lean  (25L)  General lemmas of algebraic nu
src/Lib/General/NumberTheory/ProcyclicImage.lean  (29L)  General lemmas of algebraic
src/Lib/General/NumberTheory/QuadField.lean  (139L)  General lemmas of algebraic nu
src/Lib/General/NumberTheory/QuadFieldSplitting.lean  (114L)  General lemmas of alge
src/Lib/General/NumberTheory/StableLattice.lean  (110L)  General lemmas of algebraic n
src/Lib/General/NumberTheory/UpsilonValues lean Part of: Adelic Weil r (103L) General lemmas of algebraic
#### p. 24
### Intermediate theorems
The intermediate layer consists of character bounds and arithmetic lemmas: bounds on sums over units, on Stepanov-style theta lifts, and on the arithmetic behaviour of the moduli involved. They are known in the literature but not in Mathlib, and so must be proved here.
#### p. 25
src/Lib/CM/FormalGroup/FormalHeight.lean  (204L)  Known result: Height of the forma
src/Lib/CM/Genus/QuadraticZeta.lean  (76L)  Known result: the class number of an imag
src/Lib/CM/KroneckerLimit/LogTheta.lean  (178L)  Known result: Kronecker's first limit
src/Lib/CM/LocalHeight/EulerAdditionFormula.lean  (50L)  Part of: Local heights and T
src/Lib/CM/LocalHeight/IntegralParameter.lean  (306L)  Local heights and Tate's trick, a
src/Lib/CM/LocalHeight/IsogenyIntegrality.lean  (165L)  Supporting lemmas (textbook or
src/Lib/CM/MainTheorem/ConjugateCurve.lean  (109L)  Part of: Main theorem of compl
src/Lib/CM/Reciprocity/SemilinearWeilLaw.lean  (79L)  Known result: the Galois action
src/Lib/CM/Sigma/CurveTheta.lean  (390L)  Known result: sigma and theta functions of a
src/Lib/CM/Sigma/PadicSeriesDefs.lean  (128L)  Supporting lemmas (textbook or folklore)
src/Lib/CM/Sigma/SigmaFunction.lean  (183L)  Part of: Sigma and theta functions of a la
src/Lib/Cyclotomic/Kolyvagin/ComponentBound.lean  (452L)  Known result: Stickelberger
src/Lib/Cyclotomic/Kolyvagin/Components.lean  (34L)  Part of: Stickelberger annihilation
src/Lib/Cyclotomic/OddSha/OddShaBound.lean  (134L)  Known result: Bound for the odd
src/Lib/Cyclotomic/Stickelberger/GaussSums.lean  (138L)  Known result: Stickelberger's fac
src/Lib/Cyclotomic/Voronoi/StickelbergerInteger.lean  (117L)  Known result: Voronoi's cong
src/Lib/General/NumberTheory/ClassNumberBound.lean  (24L)  General lemmas of alge
src/Lib/General/NumberTheory/Embeddings.lean  (20L)  General lemmas of algebraic nu
src/Lib/General/NumberTheory/FundamentalDomains.lean  (74L)  General lemmas of a
src/Lib/General/NumberTheory/LocalProduct.lean  (25L)  General lemmas of algebraic nu
src/Lib/General/NumberTheory/ProcyclicImage.lean  (29L)  General lemmas of algebraic
src/Lib/General/NumberTheory/QuadField.lean  (139L)  General lemmas of algebraic nu
src/Lib/General/NumberTheory/QuadFieldSplitting.lean  (114L)  General lemmas of alge
src/Lib/General/NumberTheory/StableLattice.lean  (110L)  General lemmas of algebraic n
src/Lib/General/NumberTheory/UpsilonValues lean Part of: Adelic Weil r (103L) General lemmas of algebraic
#### p. 26
### Main results
The main result is that all moduli N ≥ 1 and all characters are covered, primitive or not. The proof does not carve out a special case to avoid work: the general form is kept all the way to the final theorem.
#### p. 27
# src/Lib/General/NumberTheory/QuadField.lean
import Lib.General.Analysis.ZpowSum
import Lib.General.NumberTheory.Embeddings
/-! General lemmas of algebraic number theory (textbook or folklore).
This file: Imaginary quadratic field Q(√-d): degree, CM structure, integers, different, quad
character. -/
noncomputable section
open NumberField Complex Polynomial InfinitePlace Module IntermediateField AddCha
instance (d : Nat.Primes) : Fact d.1.Prime := ⟨d.2⟩
variable {N} [NeZero N] (χ : DirichletCharacter ℂ N) (d : ℕ ) [Fact d.Prime]
/-- The Legendre symbol (·/d) as an integer-valued Dirichlet character modulo the prime d;
≡ 3 mod 4 it is the character χ_K of K = ℚ (√−d). -/
def chiK : DirichletCharacter ℤ d := open Calc in quadraticChar _
lemma chiK_eq_legendreSym (n : ℕ ) : chiK d n = legendreSym d n := by simp [chiK, legen
/ For a Dirichlet character χ mod N and a prime d the character mod Nd that is the prod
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
src/Lib/ClassField/Chebotarev/FrobeniusFilter.lean  (83L)  Known result: Chebotarev's den
src/Lib/ClassField/GaloisCohomology/ContinuousCocycles.lean  (63L)  Part of: Galois cohom
src/Lib/ClassField/GaloisCohomology/CupProduct.lean  (89L)  Part of: Galois cohomology
src/Lib/ClassField/GaloisCohomology/CyclicClass.lean  (49L)  Part of: Galois cohomology in
src/Lib/ClassField/GaloisCohomology/CyclicNorm.lean  (167L)  Known result: Galois coho
src/Lib/ClassField/GaloisCohomology/DiscreteUnits.lean  (239L)  Part of: Galois cohomolog
src/Lib/ClassField/GaloisCohomology/SylowReduction.lean  (175L)  Part of: Galois cohomo
src/Lib/ClassField/GaloisCohomology/TameCocycles.lean  (84L)  Part of: Galois cohomolog
src/Lib/ClassField/Global/AlbertBrauerHasseNoether.lean  (294L)  Known result: Global c
src/Lib/ClassField/Global/ArtinReciprocity.lean  (141L)  Part of: Global class field theory:
src/Lib/ClassField/Global/Avatars.lean  (267L)  Part of: Global class field theory: Albert-B
src/Lib/ClassField/Global/CMNorms.lean  (78L)  Part of: Global class field theory: Albert-
src/Lib/ClassField/Global/NormTheorems.lean  (73L)  Part of: Global class field theory: Al
src/Lib/ClassField/GreenbergWiles/EquivariantUnits.lean  (81L)  General lemmas of alge
src/Lib/ClassField/GreenbergWiles/ExtendCharacter.lean  (131L)  Part of: Greenberg-Wi
src/Lib/ClassField/GreenbergWiles/GreenbergWilesBound.lean  (71L)  Known result: Gre
src/Lib/ClassField/GreenbergWiles/ProjectiveCount.lean  (81L)  Part of: Greenberg-Wiles
src/Lib/ClassField/GreenbergWiles/SelmerBasic.lean  (157L)  Part of: Greenberg-Wiles for
src/Lib/ClassField/GreenbergWiles/SelmerMembership.lean  (25L)  Part of: Greenberg-W
src/Lib/ClassField/GreenbergWiles/SelmerRelations.lean  (141L)  Part of: Greenberg-Wil
src/Lib/ClassField/GreenbergWiles/SplitPrimeReciprocity.lean  (124L)  Part of: Greenberg
src/Lib/ClassField/Grunwald/Grunwald.lean  (64L)  Part of: Grunwald-Wang theorem i
src/Lib/ClassField/HeckeCharacter/CharOfDet.lean  (25L)  Part of: Algebraic Hecke chara
src/Lib/ClassField/HeckeCharacter/CharacterConjugates.lean  (154L)  Part of: Algebraic H
src/Lib/ClassField/HeckeCharacter/CharacterDefs lean (59L) Part of: Algebraic Hecke ch
#### p. 32
### Supporting lemmas
The supporting lemmas are the 614 lemmas carrying the density arguments, among them chebotarev and tendsto_mostFrobeniiAt.
They give the distribution of Frobenius elements and the summed bounds the characters need.
#### p. 33
src/Lib/ClassField/Chebotarev/FrobeniusFilter.lean  (83L)  Known result: Chebotarev's den
src/Lib/ClassField/GaloisCohomology/ContinuousCocycles.lean  (63L)  Part of: Galois cohom
src/Lib/ClassField/GaloisCohomology/CupProduct.lean  (89L)  Part of: Galois cohomology
src/Lib/ClassField/GaloisCohomology/CyclicClass.lean  (49L)  Part of: Galois cohomology in
src/Lib/ClassField/GaloisCohomology/CyclicNorm.lean  (167L)  Known result: Galois coho
src/Lib/ClassField/GaloisCohomology/DiscreteUnits.lean  (239L)  Part of: Galois cohomolog
src/Lib/ClassField/GaloisCohomology/SylowReduction.lean  (175L)  Part of: Galois cohomo
src/Lib/ClassField/GaloisCohomology/TameCocycles.lean  (84L)  Part of: Galois cohomolog
src/Lib/ClassField/Global/AlbertBrauerHasseNoether.lean  (294L)  Known result: Global c
src/Lib/ClassField/Global/ArtinReciprocity.lean  (141L)  Part of: Global class field theory:
src/Lib/ClassField/Global/Avatars.lean  (267L)  Part of: Global class field theory: Albert-B
src/Lib/ClassField/Global/CMNorms.lean  (78L)  Part of: Global class field theory: Albert-
src/Lib/ClassField/Global/NormTheorems.lean  (73L)  Part of: Global class field theory: Al
src/Lib/ClassField/GreenbergWiles/EquivariantUnits.lean  (81L)  General lemmas of alge
src/Lib/ClassField/GreenbergWiles/ExtendCharacter.lean  (131L)  Part of: Greenberg-Wi
src/Lib/ClassField/GreenbergWiles/GreenbergWilesBound.lean  (71L)  Known result: Gre
src/Lib/ClassField/GreenbergWiles/ProjectiveCount.lean  (81L)  Part of: Greenberg-Wiles
src/Lib/ClassField/GreenbergWiles/SelmerBasic.lean  (157L)  Part of: Greenberg-Wiles for
src/Lib/ClassField/GreenbergWiles/SelmerMembership.lean  (25L)  Part of: Greenberg-W
src/Lib/ClassField/GreenbergWiles/SelmerRelations.lean  (141L)  Part of: Greenberg-Wil
src/Lib/ClassField/GreenbergWiles/SplitPrimeReciprocity.lean  (124L)  Part of: Greenberg
src/Lib/ClassField/Grunwald/Grunwald.lean  (64L)  Part of: Grunwald-Wang theorem i
src/Lib/ClassField/HeckeCharacter/CharOfDet.lean  (25L)  Part of: Algebraic Hecke chara
src/Lib/ClassField/HeckeCharacter/CharacterConjugates.lean  (154L)  Part of: Algebraic H
src/Lib/ClassField/HeckeCharacter/CharacterDefs lean (59L) Part of: Algebraic Hecke ch
#### p. 34
### Intermediate theorems
The single intermediate theorem is card_mul_pow_le, a bound on the cardinality of a module unramified outside the primes dividing N and fixed by complex conjugation.
#### p. 35
src/Lib/ClassField/Chebotarev/FrobeniusFilter.lean  (83L)  Known result: Chebotarev's den
src/Lib/ClassField/GaloisCohomology/ContinuousCocycles.lean  (63L)  Part of: Galois cohom
src/Lib/ClassField/GaloisCohomology/CupProduct.lean  (89L)  Part of: Galois cohomology
src/Lib/ClassField/GaloisCohomology/CyclicClass.lean  (49L)  Part of: Galois cohomology in
src/Lib/ClassField/GaloisCohomology/CyclicNorm.lean  (167L)  Known result: Galois coho
src/Lib/ClassField/GaloisCohomology/DiscreteUnits.lean  (239L)  Part of: Galois cohomolog
src/Lib/ClassField/GaloisCohomology/SylowReduction.lean  (175L)  Part of: Galois cohomo
src/Lib/ClassField/GaloisCohomology/TameCocycles.lean  (84L)  Part of: Galois cohomolog
src/Lib/ClassField/Global/AlbertBrauerHasseNoether.lean  (294L)  Known result: Global c
src/Lib/ClassField/Global/ArtinReciprocity.lean  (141L)  Part of: Global class field theory:
src/Lib/ClassField/Global/Avatars.lean  (267L)  Part of: Global class field theory: Albert-B
src/Lib/ClassField/Global/CMNorms.lean  (78L)  Part of: Global class field theory: Albert-
src/Lib/ClassField/Global/NormTheorems.lean  (73L)  Part of: Global class field theory: Al
src/Lib/ClassField/GreenbergWiles/EquivariantUnits.lean  (81L)  General lemmas of alge
src/Lib/ClassField/GreenbergWiles/ExtendCharacter.lean  (131L)  Part of: Greenberg-Wi
src/Lib/ClassField/GreenbergWiles/GreenbergWilesBound.lean  (71L)  Known result: Gre
src/Lib/ClassField/GreenbergWiles/ProjectiveCount.lean  (81L)  Part of: Greenberg-Wiles
src/Lib/ClassField/GreenbergWiles/SelmerBasic.lean  (157L)  Part of: Greenberg-Wiles for
src/Lib/ClassField/GreenbergWiles/SelmerMembership.lean  (25L)  Part of: Greenberg-W
src/Lib/ClassField/GreenbergWiles/SelmerRelations.lean  (141L)  Part of: Greenberg-Wil
src/Lib/ClassField/GreenbergWiles/SplitPrimeReciprocity.lean  (124L)  Part of: Greenberg
src/Lib/ClassField/Grunwald/Grunwald.lean  (64L)  Part of: Grunwald-Wang theorem i
src/Lib/ClassField/HeckeCharacter/CharOfDet.lean  (25L)  Part of: Algebraic Hecke chara
src/Lib/ClassField/HeckeCharacter/CharacterConjugates.lean  (154L)  Part of: Algebraic H
src/Lib/ClassField/HeckeCharacter/CharacterDefs lean (59L) Part of: Algebraic Hecke ch
#### p. 36
### Main results
The main result is that the character bounds hold for all moduli and all characters, primitive or not - the general case, not a special one.
#### p. 37
# src/Lib/ClassField/Global/AlbertBrauerHasseNoether.lean
import Lib.Adelic.Adeles.NormAbsValue
import Lib.ClassField.HeckeL.HeckeContinuation
import Lib.ClassField.Local.ArtinMapAtPlace
/-! Known result: Global class field theory, covering Albert-Brauer-Hasse-Noether, reciprocit
existence and norms. Only finite ideles are used, real places are handled by total positivity, a
existence is proved only for totally complex fields. Reciprocity starts from cyclotomic characte
of prime conductor, and the auxiliary character is chosen by B. H. Neumann's covering lem
J. S. Milne, Class Field Theory (v4.03, 2020), VI 4.9, VII 4-9, VIII 4; Tate, Global class fie
theory, in Cassels-Fröhlich 1967, ch. VII; H. Hasse, Die Struktur der R. Brauerschen
Algebrenklassengruppe, Math. Ann. 107 (1933) (reciprocity from the sum formula).
Analytic second inequality for norm index; primes of degree one in every coset. Global Artin
product of local symbols: continuity, norm compatibility, splitting of places.
Albert-Brauer-Hasse-Noether: locally trivial Brauer classes vanish; Artin symbol kills norm
open NumberField InfinitePlace AddChar QZChar DFunLike DiscreteModule Finset Fin
Module MulSemiringAction NeZero QuotientGroup SUnit Subgroup IsDedekindDomai
instance {K L} [Field K] [Field L] [Algebra K L] (w : FinPlace L) : w.1.LiesOver (w.below
⟨rfl⟩
variable {K L} [Field K] [Field L] [NumberField K] [NumberField L] {W : Subgroup (A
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
src/New/Core/ClassCountBound.lean  (37L)  Part of: Reduction theory: Mahler-Godement
src/New/Core/ModuleIndex.lean  (73L)  General lemmas on `IndexDvd` and `HasType`: bo
src/New/Curve/ConjugateGenerator.lean  (85L)  Known results stated on this proof's data:
src/New/Curve/ConjugatesOfJets.lean  (225L)  Also holds known results stated on this proof
src/New/Curve/DepthPairs.lean  (146L)  Part of: Some jet is no more divisible than predicte
src/New/Curve/FormalParameter.lean  (248L)  Normal form of theta series at non-split pr
src/New/Curve/FrameSections.lean  (126L)  Tight frames and an integral standard theta f
src/New/Curve/IntegralVacuum.lean  (98L)  Part of: Tight frames and an integral standa
src/New/Curve/JetDivisibility.lean  (111L)  Divisibility of matrix jets at non-split primes. T
src/New/Curve/KatzDivisibility.lean  (42L)  Known results stated on this proof's data: Sha
src/New/Curve/LiveSum.lean  (102L)  Part of: Divisibility of the chain of theta lifts at each
src/New/Curve/PeriodDefs.lean  (51L)  Set-up for this proof: records of the data and param
src/New/Curve/ThetaProducts.lean  (143L)  Part of: Normal form of theta series at non-spl
src/New/Curve/TightFrameExists.lean  (148L)  Part of: Tight frames and an integral stan
src/New/TwistedHecke/ClassMeans.lean  (136L)  General lemmas of commutative and gen
src/New/TwistedHecke/Counting.lean  (233L)  Dimension bounds mod p from flags and a
src/New/TwistedHecke/DeepFormCost.lean  (92L)  Part of: Dimension bounds mod p from
src/New/TwistedHecke/ElementaryDivisors.lean  (261L)  An approximate projector from a
src/New/TwistedHecke/FrobeniusFactors.lean  (138L)  Part of: An approximate projector fr
src/New/TwistedHecke/InterlacingCone.lean  (138L)  Part of: Dimension bounds mod p fro
src/New/TwistedHecke/RootLemma.lean  (154L)  A term least in all frames obeys Frobeniu
src/New/TwistedHecke/TwistingData.lean  (152L)  Part of: A Frobenius-twisted Hecke oper
moduler: 22 filer · 2939 linjer · deklarasjoner: 177
def       IndexDvd  - The property that every finite family (Φ_k) in M admits a square ma
def HasType The endomorphism y preserves the submodule M and the index of yM +
#### p. 42
### Supporting lemmas
The supporting lemmas are 105 lemmas about indices and classes, among them Space.card_classes_le, IndexDvd.comap and IndexDvd.trans. They show that the index conditions pull back and compose.
#### p. 43
src/New/Core/ClassCountBound.lean  (37L)  Part of: Reduction theory: Mahler-Godement
src/New/Core/ModuleIndex.lean  (73L)  General lemmas on `IndexDvd` and `HasType`: bo
src/New/Curve/ConjugateGenerator.lean  (85L)  Known results stated on this proof's data:
src/New/Curve/ConjugatesOfJets.lean  (225L)  Also holds known results stated on this proof
src/New/Curve/DepthPairs.lean  (146L)  Part of: Some jet is no more divisible than predicte
src/New/Curve/FormalParameter.lean  (248L)  Normal form of theta series at non-split pr
src/New/Curve/FrameSections.lean  (126L)  Tight frames and an integral standard theta f
src/New/Curve/IntegralVacuum.lean  (98L)  Part of: Tight frames and an integral standa
src/New/Curve/JetDivisibility.lean  (111L)  Divisibility of matrix jets at non-split primes. T
src/New/Curve/KatzDivisibility.lean  (42L)  Known results stated on this proof's data: Sha
src/New/Curve/LiveSum.lean  (102L)  Part of: Divisibility of the chain of theta lifts at each
src/New/Curve/PeriodDefs.lean  (51L)  Set-up for this proof: records of the data and param
src/New/Curve/ThetaProducts.lean  (143L)  Part of: Normal form of theta series at non-spl
src/New/Curve/TightFrameExists.lean  (148L)  Part of: Tight frames and an integral stan
src/New/TwistedHecke/ClassMeans.lean  (136L)  General lemmas of commutative and gen
src/New/TwistedHecke/Counting.lean  (233L)  Dimension bounds mod p from flags and a
src/New/TwistedHecke/DeepFormCost.lean  (92L)  Part of: Dimension bounds mod p from
src/New/TwistedHecke/ElementaryDivisors.lean  (261L)  An approximate projector from a
src/New/TwistedHecke/FrobeniusFactors.lean  (138L)  Part of: An approximate projector fr
src/New/TwistedHecke/InterlacingCone.lean  (138L)  Part of: Dimension bounds mod p fro
src/New/TwistedHecke/RootLemma.lean  (154L)  A term least in all frames obeys Frobeniu
src/New/TwistedHecke/TwistingData.lean  (152L)  Part of: A Frobenius-twisted Hecke oper
lemmaer i denne delen: 111
lemma     Space.card_classes_le  - If N is a nonzero natural number in the different of E an
lemma N z) f(M') IndexDvd comap ⊆ M `IndexDvd` pulls back along a linear map f: U →V: if it hol
#### p. 44
### Intermediate theorems
No theorems of its own (0 theorems) - these are background lemmas used by later parts, not a standalone result.
#### p. 45
src/New/Core/ClassCountBound.lean  (37L)  Part of: Reduction theory: Mahler-Godement
src/New/Core/ModuleIndex.lean  (73L)  General lemmas on `IndexDvd` and `HasType`: bo
src/New/Curve/ConjugateGenerator.lean  (85L)  Known results stated on this proof's data:
src/New/Curve/ConjugatesOfJets.lean  (225L)  Also holds known results stated on this proof
src/New/Curve/DepthPairs.lean  (146L)  Part of: Some jet is no more divisible than predicte
src/New/Curve/FormalParameter.lean  (248L)  Normal form of theta series at non-split pr
src/New/Curve/FrameSections.lean  (126L)  Tight frames and an integral standard theta f
src/New/Curve/IntegralVacuum.lean  (98L)  Part of: Tight frames and an integral standa
src/New/Curve/JetDivisibility.lean  (111L)  Divisibility of matrix jets at non-split primes. T
src/New/Curve/KatzDivisibility.lean  (42L)  Known results stated on this proof's data: Sha
src/New/Curve/LiveSum.lean  (102L)  Part of: Divisibility of the chain of theta lifts at each
src/New/Curve/PeriodDefs.lean  (51L)  Set-up for this proof: records of the data and param
src/New/Curve/ThetaProducts.lean  (143L)  Part of: Normal form of theta series at non-spl
src/New/Curve/TightFrameExists.lean  (148L)  Part of: Tight frames and an integral stan
src/New/TwistedHecke/ClassMeans.lean  (136L)  General lemmas of commutative and gen
src/New/TwistedHecke/Counting.lean  (233L)  Dimension bounds mod p from flags and a
src/New/TwistedHecke/DeepFormCost.lean  (92L)  Part of: Dimension bounds mod p from
src/New/TwistedHecke/ElementaryDivisors.lean  (261L)  An approximate projector from a
src/New/TwistedHecke/FrobeniusFactors.lean  (138L)  Part of: An approximate projector fr
src/New/TwistedHecke/InterlacingCone.lean  (138L)  Part of: Dimension bounds mod p fro
src/New/TwistedHecke/RootLemma.lean  (154L)  A term least in all frames obeys Frobeniu
src/New/TwistedHecke/TwistingData.lean  (152L)  Part of: A Frobenius-twisted Hecke oper
teoremer i denne delen: 0
#### p. 46
### Main results
The main result is that the theta-lift arithmetic is available in the form the New reduction needs.
#### p. 47
# src/New/Curve/FormalParameter.lean
import Lib.General.Algebra.DepthBounds
import Lib.CM.FormalGroup.FormalHeight
/-! Normal form of theta series at non-split primes. For p inert or ramified in K, a rescaled
product of CM theta functions is integral wherever the couplings of Frobenius powers of a va
with its partners vanish modulo the prime, and for inert p it is an integral series times one
exponential with unit couplings; this gives both bounds for jet valuations. Denominators of t
for one CM curve at inert p, led by degree p+1, are known. Related work: Bannai-Kobayash
theta functions and Eisenstein-Kronecker numbers (arXiv v1, Thm 4.1), 2006; Bannai-Kob
Radius of convergence of the p-adic sigma function, 2017; Katz, Divisibilities, congruences,
Cartier duality, 1981.
This file: Jets of products of torsion translates of theta are integral after scaling. Valuations
coefficients of log theta: only two degrees keep a denominator. Property: series integral on
substitutions killing the Frobenius couplings. Good formal parameter and three-term norm
log theta at non-split primes. -/
section
open PowerSeries Algebra ComplexConjugate Finset IsUltrametricDist Nat
attribute [local simp] Subring.smul_def add_mem mul_mem derivative_exp
/ Let 0 ≠δ ∈ O K δy i ∈ Λ and c {i x}/(δ̄d) integral under ι Then the jet of ∏i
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
src/Lib/Analytic/DirichletTheta/MellinTheta.lean  (178L)  Known result: the transforma
src/Lib/Analytic/Landau/PolarLandau.lean  (136L)  Known result: Landau's lemma on D
src/Lib/Analytic/PolyaVinogradov/PolyaVinogradov.lean  (63L)  Known result: the Pólya-
src/Lib/Analytic/Primes/AuxiliaryPrimes.lean  (119L)  Known result: A prime in a long w
src/Lib/Analytic/QuadraticTwist/ZeroFreeTwist.lean  (206L)  Known result: Zero density
src/Lib/General/Analysis/FundamentalDomain.lean  (132L)  General lemmas of real and
src/Lib/General/Analysis/HolomorphicIntegral.lean  (123L)  General lemmas of real and
src/Lib/General/Analysis/OstrowskiTaussky.lean  (106L)  General lemmas of real and com
src/Lib/General/Analysis/ZpowSum.lean  (91L)  General lemmas (textbook or folklore) of a
src/Lib/General/Measure/HaarModulus.lean  (111L)  General lemmas of measure and in
src/Lib/General/Measure/Place.lean  (242L)  General lemmas of measure and integration
src/Lib/General/Measure/SubgroupIntegral.lean  (75L)  General lemmas of measure and i
moduler: 12 filer · 1582 linjer · deklarasjoner: 152
def       gaussianMonomial  - The function g(x) = x^j e^{−πx ² } of a real variable x.
def       gaussianTheta  - The theta series ∑_{n ≥ 1} c(n) g(nt) with coefficients c, where g(x)
abbrev    thetaTailIntegral  - The integral ∫_r^∞ |θ(t)| dt/√t, where θ(t) = ∑_{n ≥ 1} c(n) g(
def       gaussianMellin  - The gamma factor Γ_j(s) = ∫_0^∞ g(t) t^{s−1} dt, the Mellin tra
def       IsPolar  - E is measurable, O(e^v) on v ≥ 0; ∫₀^∞ E(v)e^{(1−s)v} dv continues from
class     IsDualFamily  - The property that i ↦ χ_i is an injective homomorphism from I to
def       IsAnalyticFamily  - f : E → K → ℂ ) that is analyt… ℂ agrees near a with a map from E to the Banach
def       genericSchur  - For l in ℕ ^a, the determinant of the coefficients of the X^(l j) modul
def       rootCoeffEval  - The ring homomorphism from integer polynomials in a variables t
abbrev    Subgroup.IsOpen  - The subgroup U of G is an open subset of G.
def       strongIntegral  - The strong integral of a family F of bounded operators: the bounde ↦ ∫ F(y)x…
abbrev numInfPlaces The number of infinite places of the number field K
#### p. 52
### Supporting lemmas
src/Lib/Analytic and its neighbours collect complex-analytic results missing from Mathlib, in the form the proof needs. This covers contour integration, holomorphy on domains, and the exact growth estimates that are later summed into an error term.
#### p. 53
src/Lib/Analytic/DirichletTheta/MellinTheta.lean  (178L)  Known result: the transforma
src/Lib/Analytic/Landau/PolarLandau.lean  (136L)  Known result: Landau's lemma on D
src/Lib/Analytic/PolyaVinogradov/PolyaVinogradov.lean  (63L)  Known result: the Pólya-
src/Lib/Analytic/Primes/AuxiliaryPrimes.lean  (119L)  Known result: A prime in a long w
src/Lib/Analytic/QuadraticTwist/ZeroFreeTwist.lean  (206L)  Known result: Zero density
src/Lib/General/Analysis/FundamentalDomain.lean  (132L)  General lemmas of real and
src/Lib/General/Analysis/HolomorphicIntegral.lean  (123L)  General lemmas of real and
src/Lib/General/Analysis/OstrowskiTaussky.lean  (106L)  General lemmas of real and com
src/Lib/General/Analysis/ZpowSum.lean  (91L)  General lemmas (textbook or folklore) of a
src/Lib/General/Measure/HaarModulus.lean  (111L)  General lemmas of measure and in
src/Lib/General/Measure/Place.lean  (242L)  General lemmas of measure and integration
src/Lib/General/Measure/SubgroupIntegral.lean  (75L)  General lemmas of measure and i
lemmaer i denne delen: 115
lemma     mellin_differentiableOn_and_bounded  - If f is measurable and |f(t)| ≤ D e^{−
lemma     norm_gaussianMonomial_le
lemma     summable_and_norm_gaussianTheta_le  - The trivial bound: for j ∈ {0, 1}, |c(n
lemma     gaussianMellin_eq  - For Re s > 0, Γ_j(s) = ½ π^{−(s+j)/2} Γ((s+j)/2).
lemma     mellin_gaussianTheta  - Riemann's formula: if |c| ≤ 1 and Re s > 1, the Mellin ↦ ∑_{n ≥ 1} c…
lemma     two_mul_gaussianTheta  - If Φ on ∈ ℤ } Φ(n) g(nt) converg… ℤ /q satisfies Φ(−x) = (−1)^j Φ(x) and Φ(0)
lemma     poisson_summation_gaussianMonomial  - Poisson summation for g = `gaussian ∈ ℤ } g…
lemma     gaussianMellin_differentiableOn_and_bdd
lemma     exists_pos_le_norm_gaussianMellin  - For j ≤ 1, |Γ_j| has a positive lower bound
lemma     gaussianTheta_poisson_summation  - For j ≤ 1, non-principal χ mod q with χ(−1
lemma     norm_gaussianTheta_functional_equation  - Theta functional equation in abso
lemma j ∈ {0 norm 1} and t > 0: |∑{n gaussianTheta char le For a non principal character χ mod q with χ(−
#### p. 54
### Intermediate theorems
The intermediate results are analytic and integral growth estimates supporting the argument. They are not standalone theorems about zeta but tools: a function that grows in a controlled way can be continued, and an integral that is small can be ignored in the limit.
src/Lib/Analytic/DirichletTheta/MellinTheta.lean  (178L)  Known result: the transforma
src/Lib/Analytic/Landau/PolarLandau.lean  (136L)  Known result: Landau's lemma on D
src/Lib/Analytic/PolyaVinogradov/PolyaVinogradov.lean  (63L)  Known result: the Pólya-
src/Lib/Analytic/Primes/AuxiliaryPrimes.lean  (119L)  Known result: A prime in a long w
src/Lib/Analytic/QuadraticTwist/ZeroFreeTwist.lean  (206L)  Known result: Zero density
src/Lib/General/Analysis/FundamentalDomain.lean  (132L)  General lemmas of real and
src/Lib/General/Analysis/HolomorphicIntegral.lean  (123L)  General lemmas of real and
src/Lib/General/Analysis/OstrowskiTaussky.lean  (106L)  General lemmas of real and com
src/Lib/General/Analysis/ZpowSum.lean  (91L)  General lemmas (textbook or folklore) of a
src/Lib/General/Measure/HaarModulus.lean  (111L)  General lemmas of measure and in
src/Lib/General/Measure/Place.lean  (242L)  General lemmas of measure and integration
src/Lib/General/Measure/SubgroupIntegral.lean  (75L)  General lemmas of measure and i
teoremer i denne delen: 0
#### p. 55
### Main results
The main result is an apparatus that makes growth and size measurable. It is this apparatus that later makes it possible to say that the error term is small enough, without computing exact values.
#### p. 56
# src/Lib/Analytic/QuadraticTwist/ZeroFreeTwist.lean
import Lib.Analytic.Primes.AuxiliaryPrimes
/-! Known result: Zero density for quadratic twists by mean values over real characters. This
only finds one prime in a given class whose quadratic twists have no zero up to a given heigh
of a line beyond the critical line. The proof uses a three-lines argument and a smoothed mea
of Jacobi symbol sums. Source: Jutila, On mean values of Dirichlet polynomials with real ch
Acta Arith. 27 (1975) 191-198.
This file: Some prime in a class has quadratic twists zero-free on a half-strip; three lines. -/
seal Finset.univ Finset.sum Finset.prod
open ArithmeticFunction DirichletCharacter Complex Moebius Finset Real ZMod vonMa
Filter jacobiSym legendreSym MeasureTheory Nat NumberTheorySymbols
variable {N : ℕ } [NeZero N] (ξ : DirichletCharacter ℂ N) (j : Fin 2) {η : ℝ }
omit [NeZero N] in
lemma norm_mul_moebius_le_one (n : ℕ ) : ‖ξ n * μ n‖ ≤ 1 := by by_cases Squarefree n <;>
open Set HadamardThreeLines in
/-- Three lines: for j ≤ 1, some C gives |Γ_j(s)| ² ≤ C T^(−2η) whenever χ ≠ 1 is primitive mod
≤ T ² of parity j, L(s, χ) = 0, 1/2 + 9η ≤ re s ≤ 1, and the integrals `thetaTailIntegral` from 1/
of the theta series of χ and μχ total at most T^(2η) /
#### p. 57
### Dependencies on earlier chapters
Parts I and II. The analysis uses the notation of Part I and the arithmetic inputs of Part II.
importer fra denne delen: 14 moduler
Lib:14
#### p. 58
## Part III - growth/integral estimates
Complex numbers, holomorphic functions and the growth and bound estimates the proof needs, gathered in src/Lib/Analytic and its neighbours.
#### p. 59
### Concepts and definitions
The subchapter defines the auxiliary objects for series expansion and p-adic height, among them expSubst, CMLattice.naiveHeight and IsSeriesGenerator. 20 files, 2638 lines, 221 declarations.
#### p. 60
src/Lib/Adelic/Hecke/ClassSumBounds.lean  (29L)  Part of: Abstract Hecke operators of a p
src/Lib/CM/LocalHeight/IntegralParameter.lean  (306L)  Local heights and Tate's trick, a
src/Lib/CM/LocalHeight/IsogenyIntegrality.lean  (165L)  Supporting lemmas (textbook or
src/Lib/ClassField/GreenbergWiles/GreenbergWilesBound.lean  (71L)  Known result: Gre
src/Lib/Cyclotomic/Kolyvagin/ComponentBound.lean  (452L)  Known result: Stickelberger
src/Lib/Cyclotomic/OddSha/OddShaBound.lean  (134L)  Known result: Bound for the odd
src/Lib/DiscreteSeries/Character/SectorBound.lean  (170L)  Part of: Discrete series characte
src/Lib/DiscreteSeries/CuspKernel/BesselSchurBound.lean  (137L)  General lemmas of mea
src/Lib/DiscreteSeries/FlenstedJensen/TailBounds.lean  (66L)  Part of: Flensted-Jensen's fun
src/Lib/DiscreteSeries/Haar/SphereFibreIntegral.lean  (35L)  Part of: Haar measure of U(J
src/Lib/DiscreteSeries/Rigidity/CasimirBound.lean  (185L)  Part of: Lowest K-type and Ca
src/Lib/General/Algebra/BlockFittingBound.lean  (30L)  General lemmas of commutative
src/Lib/General/Algebra/DepthBounds.lean  (71L)  General lemmas of commutative and g
src/Lib/General/Analysis/HolomorphicIntegral.lean  (123L)  General lemmas of real and
src/Lib/General/LinearAlgebra/HuaIntegral.lean  (209L)  General lemmas of linear algeb
src/Lib/General/Measure/SubgroupIntegral.lean  (75L)  General lemmas of measure and i
src/Lib/General/NumberTheory/ClassNumberBound.lean  (24L)  General lemmas of alge
src/Lib/Shimura/Deformation/TangentBound.lean  (128L)  Known result: Deformations o
src/Lib/Weil/DualPair/ThetaIntegralLaws.lean  (84L)  Part of: Theta kernels of unitary d
src/Lib/Weil/Periods/BesselIntegral.lean  (144L)  Part of: Transfer of Bessel and Fourier-Ja
moduler: 20 filer · 2638 linjer · deklarasjoner: 234
abbrev    expSubst  - The series exp(a): a substituted into the exponential series over ℂ _p (me
abbrev    CMLattice.naiveHeight  - The naive p-adic height h(w) = max(|ι(σ(w))|, |ι(θ(w))
def       IsSeriesGenerator  - The series T has constant term 0 and linear coefficient 1, and A
def CMLattice phiSeriesRing The subring o[[φ]] of ℂ p[[z]]: integral power series in
#### p. 61
### Supporting lemmas
The supporting lemmas are 163 growth and norm estimates, among them weylGauge_classSum_le_one, sqrt_weylNormSq_classSum_le and constantCoeff_subst_mv. They give the exact bounds later summed into an error term.
#### p. 62
src/Lib/Adelic/Hecke/ClassSumBounds.lean  (29L)  Part of: Abstract Hecke operators of a p
src/Lib/CM/LocalHeight/IntegralParameter.lean  (306L)  Local heights and Tate's trick, a
src/Lib/CM/LocalHeight/IsogenyIntegrality.lean  (165L)  Supporting lemmas (textbook or
src/Lib/ClassField/GreenbergWiles/GreenbergWilesBound.lean  (71L)  Known result: Gre
src/Lib/Cyclotomic/Kolyvagin/ComponentBound.lean  (452L)  Known result: Stickelberger
src/Lib/Cyclotomic/OddSha/OddShaBound.lean  (134L)  Known result: Bound for the odd
src/Lib/DiscreteSeries/Character/SectorBound.lean  (170L)  Part of: Discrete series characte
src/Lib/DiscreteSeries/CuspKernel/BesselSchurBound.lean  (137L)  General lemmas of mea
src/Lib/DiscreteSeries/FlenstedJensen/TailBounds.lean  (66L)  Part of: Flensted-Jensen's fun
src/Lib/DiscreteSeries/Haar/SphereFibreIntegral.lean  (35L)  Part of: Haar measure of U(J
src/Lib/DiscreteSeries/Rigidity/CasimirBound.lean  (185L)  Part of: Lowest K-type and Ca
src/Lib/General/Algebra/BlockFittingBound.lean  (30L)  General lemmas of commutative
src/Lib/General/Algebra/DepthBounds.lean  (71L)  General lemmas of commutative and g
src/Lib/General/Analysis/HolomorphicIntegral.lean  (123L)  General lemmas of real and
src/Lib/General/LinearAlgebra/HuaIntegral.lean  (209L)  General lemmas of linear algeb
src/Lib/General/Measure/SubgroupIntegral.lean  (75L)  General lemmas of measure and i
src/Lib/General/NumberTheory/ClassNumberBound.lean  (24L)  General lemmas of alge
src/Lib/Shimura/Deformation/TangentBound.lean  (128L)  Known result: Deformations o
src/Lib/Weil/DualPair/ThetaIntegralLaws.lean  (84L)  Part of: Theta kernels of unitary d
src/Lib/Weil/Periods/BesselIntegral.lean  (144L)  Part of: Transfer of Bessel and Fourier-Ja
lemmaer i denne delen: 172
lemma     weylGauge_classSum_le_one
lemma     sqrt_weylNormSq_classSum_le
lemma     constantCoeff_subst_mv
lemma expSubst add
#### p. 63
### Intermediate theorems
No theorems of its own (0 theorems). The estimates here are tools, not theorems about zeta: a function that grows in a controlled way can be continued, and a small integral can be ignored in the limit.
#### p. 64
src/Lib/Adelic/Hecke/ClassSumBounds.lean  (29L)  Part of: Abstract Hecke operators of a p
src/Lib/CM/LocalHeight/IntegralParameter.lean  (306L)  Local heights and Tate's trick, a
src/Lib/CM/LocalHeight/IsogenyIntegrality.lean  (165L)  Supporting lemmas (textbook or
src/Lib/ClassField/GreenbergWiles/GreenbergWilesBound.lean  (71L)  Known result: Gre
src/Lib/Cyclotomic/Kolyvagin/ComponentBound.lean  (452L)  Known result: Stickelberger
src/Lib/Cyclotomic/OddSha/OddShaBound.lean  (134L)  Known result: Bound for the odd
src/Lib/DiscreteSeries/Character/SectorBound.lean  (170L)  Part of: Discrete series characte
src/Lib/DiscreteSeries/CuspKernel/BesselSchurBound.lean  (137L)  General lemmas of mea
src/Lib/DiscreteSeries/FlenstedJensen/TailBounds.lean  (66L)  Part of: Flensted-Jensen's fun
src/Lib/DiscreteSeries/Haar/SphereFibreIntegral.lean  (35L)  Part of: Haar measure of U(J
src/Lib/DiscreteSeries/Rigidity/CasimirBound.lean  (185L)  Part of: Lowest K-type and Ca
src/Lib/General/Algebra/BlockFittingBound.lean  (30L)  General lemmas of commutative
src/Lib/General/Algebra/DepthBounds.lean  (71L)  General lemmas of commutative and g
src/Lib/General/Analysis/HolomorphicIntegral.lean  (123L)  General lemmas of real and
src/Lib/General/LinearAlgebra/HuaIntegral.lean  (209L)  General lemmas of linear algeb
src/Lib/General/Measure/SubgroupIntegral.lean  (75L)  General lemmas of measure and i
src/Lib/General/NumberTheory/ClassNumberBound.lean  (24L)  General lemmas of alge
src/Lib/Shimura/Deformation/TangentBound.lean  (128L)  Known result: Deformations o
src/Lib/Weil/DualPair/ThetaIntegralLaws.lean  (84L)  Part of: Theta kernels of unitary d
src/Lib/Weil/Periods/BesselIntegral.lean  (144L)  Part of: Transfer of Bessel and Fourier-Ja
teoremer i denne delen: 0
#### p. 65
### Main results
The main result is that growth and size have become measurable, so that a small enough error term can be shown later without computing exact values.
#### p. 66
### Dependencies on earlier chapters
Parts I and II: the notation of Part I and the arithmetic inputs of Part II (31 dependencies in Lib).
importer fra denne delen: 31 moduler
Lib:31
#### p. 67
## Part IV - zeta / L setup
The Riemann zeta function and the Dirichlet L-functions: definitions, convergence and the Euler product, with the objects taken from Mathlib.
#### p. 68
### Concepts and definitions
The Riemann zeta function ζ(s) is defined by the series sum 1/n^s, which converges for Re s > 1. The Dirichlet L-function L(s, χ) is the corresponding series weighted by the character χ. Both are meromorphic with a simple pole at s = 1.
moduler: 1 filer · 16 linjer · deklarasjoner: 4
def       RiemannZetaZerosOnLine
def       DirichletLNonvanishingRightOfHalf
def       DirichletLZerosOnLine
def       PrimitiveDirichletLZerosOnLine
#### p. 69
### Supporting lemmas
The supporting lemmas here are convergence and bound results: where the series converges, how it behaves at the edge of the region of convergence, and how the Euler product ties the series to the primes.
lemmaer i denne delen: 0
#### p. 70
### Intermediate theorems
The intermediate results include the Euler product, which writes ζ(s) as a product over the primes, and the basic properties of the L-functions: multiplicativity, bounds, and behaviour at the pole.
teoremer i denne delen: 0
#### p. 71
### Main results
The main result is that ζ and the L-functions are identified as the objects the rest of the proof talks about, with precise definitions taken from Mathlib. Nothing has been reworked into a private variant.
#### p. 72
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
#### p. 73
### Dependencies on earlier chapters
Parts I to III. The definitions come from Part I, the inputs from Part II, the apparatus from Part III.
importer fra denne delen: 1 moduler
Mathlib:1
#### p. 74
## Part IV - Euler products, properties
The Riemann zeta function and the Dirichlet L-functions: definitions, convergence and the Euler product, with the objects taken from Mathlib.
#### p. 75
### Concepts and definitions
The subchapter builds on the concrete L-function objects: chiK (the Legendre symbol as a Dirichlet character), quadTwist (the quadratic twist) and entireL (the entire function). 11 files, 743 lines, 86 declarations.
#### p. 76
src/Lib/General/NumberTheory/ClassNumberBound.lean  (24L)  General lemmas of alge
src/Lib/General/NumberTheory/Embeddings.lean  (20L)  General lemmas of algebraic nu
src/Lib/General/NumberTheory/FundamentalDomains.lean  (74L)  General lemmas of a
src/Lib/General/NumberTheory/LocalProduct.lean  (25L)  General lemmas of algebraic nu
src/Lib/General/NumberTheory/ProcyclicImage.lean  (29L)  General lemmas of algebraic
src/Lib/General/NumberTheory/QuadField.lean  (139L)  General lemmas of algebraic nu
src/Lib/General/NumberTheory/QuadFieldSplitting.lean  (114L)  General lemmas of alge
src/Lib/General/NumberTheory/StableLattice.lean  (110L)  General lemmas of algebraic n
src/Lib/General/NumberTheory/UpsilonValues.lean  (103L)  General lemmas of algebraic
src/Lib/General/NumberTheory/Valuation.lean  (72L)  General lemmas of algebraic num
src/Lib/General/NumberTheory/ZeroSymmetry.lean  (33L)  General lemmas of algebraic
moduler: 11 filer · 743 linjer · deklarasjoner: 108
abbrev    LocProd  - The product of the completions E_w over the places w in P.
def       chiK  - The Legendre symbol (·/d) as an integer-valued Dirichlet character modulo
def       quadTwist  - For a Dirichlet character χ mod N and a prime d, the character mod N
def       entireL  - The entire function equal to L(s, χ) if χ is not principal, and to the continu
def       chowlaSelbergConst  - For an odd prime d, the number γ − Re L'/L(1, χ), with γ Eu
class     PrimeSevenModEight  - The natural number d is a prime congruent to 7 modulo 8
def       QuadField  - The subfield K = ℚ (i√d) of ℂ .
def       sqrtNegD  - The generator √−d = i√d of K = ℚ (i√d).
def       embOfSqrt  - For d ≡ 3 mod 4 and y with y ² = −d in a field M of characteristic zero
def       nonempty_algHom_of_isPrimitiveRoot  - For a prime d ≡ 3 mod 4, the field ℚ (√−d
def       c₀  - For d ≡ 3 mod 4, the algebraic integer (1 + √−d)/2 of K = ℚ (√−d).
ℚ (√−d), defined as… abbrev    sqrtNegDInt  - For d ≡ 3 mod 4, the element √−d = i√d of the ring of integers of K
abbrev primeNorm The number q: p ² if (p/d) = −1 and p otherwise
#### p. 77
### Supporting lemmas
The supporting lemmas are 61 convergence and bound results, among them conjugate_ne_self, prod_embeddings_eq_prod_pairs and roots_map_conjugate.
#### p. 78
src/Lib/General/NumberTheory/ClassNumberBound.lean  (24L)  General lemmas of alge
src/Lib/General/NumberTheory/Embeddings.lean  (20L)  General lemmas of algebraic nu
src/Lib/General/NumberTheory/FundamentalDomains.lean  (74L)  General lemmas of a
src/Lib/General/NumberTheory/LocalProduct.lean  (25L)  General lemmas of algebraic nu
src/Lib/General/NumberTheory/ProcyclicImage.lean  (29L)  General lemmas of algebraic
src/Lib/General/NumberTheory/QuadField.lean  (139L)  General lemmas of algebraic nu
src/Lib/General/NumberTheory/QuadFieldSplitting.lean  (114L)  General lemmas of alge
src/Lib/General/NumberTheory/StableLattice.lean  (110L)  General lemmas of algebraic n
src/Lib/General/NumberTheory/UpsilonValues.lean  (103L)  General lemmas of algebraic
src/Lib/General/NumberTheory/Valuation.lean  (72L)  General lemmas of algebraic num
src/Lib/General/NumberTheory/ZeroSymmetry.lean  (33L)  General lemmas of algebraic
lemmaer i denne delen: 70
lemma     classNumber_le  - The class number of a number field F of degree n over ℚ is at
lemma     conjugate_ne_self
lemma     prod_embeddings_eq_prod_pairs
lemma     roots_map_conjugate
lemma     exists_fundamental_domain_classLattice  - Let t ∈ (E ⊗ ℝ )ⁿ and the finite ade
lemma     Filling.existsUnique_mul_mem_box  - Injective graded coordinates c on G: supp ∈ Γ vanishing below deg i shifts c_i…
lemma     Filling.exists_fundamental_domain_im_skew  - For E stably unramified and n
lemma     mem_O_locProd
lemma     exists_procyclic_generator  - A continuous κ from a compact group to ≡ 1 mod 4 if ℓ = 2, has procyc… ℤ _ℓ^×, with
lemma     chiK_eq_legendreSym
lemma     totient_mul_totient_le_finrank  - If a number field M contains primitive roots
lemma     sqrtNegD_sq
lemma isIntegral sqrtNegD
#### p. 79
### Intermediate theorems
No theorems of its own (0 theorems): the Euler-product material lives in the lemmas above, not in a separate theorem of this subchapter.
src/Lib/General/NumberTheory/ClassNumberBound.lean  (24L)  General lemmas of alge
src/Lib/General/NumberTheory/Embeddings.lean  (20L)  General lemmas of algebraic nu
src/Lib/General/NumberTheory/FundamentalDomains.lean  (74L)  General lemmas of a
src/Lib/General/NumberTheory/LocalProduct.lean  (25L)  General lemmas of algebraic nu
src/Lib/General/NumberTheory/ProcyclicImage.lean  (29L)  General lemmas of algebraic
src/Lib/General/NumberTheory/QuadField.lean  (139L)  General lemmas of algebraic nu
src/Lib/General/NumberTheory/QuadFieldSplitting.lean  (114L)  General lemmas of alge
src/Lib/General/NumberTheory/StableLattice.lean  (110L)  General lemmas of algebraic n
src/Lib/General/NumberTheory/UpsilonValues.lean  (103L)  General lemmas of algebraic
src/Lib/General/NumberTheory/Valuation.lean  (72L)  General lemmas of algebraic num
src/Lib/General/NumberTheory/ZeroSymmetry.lean  (33L)  General lemmas of algebraic
teoremer i denne delen: 0
#### p. 80
### Main results
The main result is that ζ and the L-functions are identified as the objects the rest of the proof talks about, with precise Mathlib definitions - nothing has been reworked into a private variant.
#### p. 81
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
SemilocalField (LocProd P) := by refine ⟨.copy ( ⨅ i, v.integer.comap (Pi.evalRingHom _ i)
(by aesop), MulEquiv.piUnits.symm (uniformizer ·.1), (Subring.copy_eq ..).ge ?_, isCompa
↦ (isCompact_LocInt ·.1), (MeasureTheory.volume_pi_pi _).trans ?_, isOpen_set_pi ?_ fun _
↦ by isOpen_integer _, tendsto_pi_nhds.2 fun _ ↦ tendsto_zero_pow_of_v_lt_one ?_, fun _ _ ↦
simpa [funext_iff, Classical.skolem, forall_and] using! fun _ ↦
isValuationPair_valuationSubring (LocInt _) ..⟩ <;> simp +decide [v.mem_integer_iff]
#### p. 82
### Dependencies on earlier chapters
Parts I to III: the definitions from Part I, the inputs from Part II, the apparatus from Part III (15 dependencies in Lib).
importer fra denne delen: 15 moduler
Lib:15
#### p. 83
## Part V - continuation of ζ and L
The continuation of ζ and L to the whole plane, and the functional equation: the symmetry relating s to 1 − s, which makes the half-plane statement equivalent to the statement about the zeros.
#### p. 84
### Concepts and definitions
Analytic continuation means that a function defined on one region is extended uniquely to a larger region, as long as it stays holomorphic.
Zeta is continued from Re s > 1 to the whole plane, with only the pole at s = 1.
src/Lib/Analytic/DirichletTheta/MellinTheta.lean  (178L)  Known result: the transforma
src/Lib/Analytic/Landau/PolarLandau.lean  (136L)  Known result: Landau's lemma on D
src/Lib/Analytic/PolyaVinogradov/PolyaVinogradov.lean  (63L)  Known result: the Pólya-
src/Lib/Analytic/Primes/AuxiliaryPrimes.lean  (119L)  Known result: A prime in a long w
src/Lib/Analytic/QuadraticTwist/ZeroFreeTwist.lean  (206L)  Known result: Zero density
moduler: 5 filer · 702 linjer · deklarasjoner: 41
def       gaussianMonomial  - The function g(x) = x^j e^{−πx ² } of a real variable x.
def       gaussianTheta  - The theta series ∑_{n ≥ 1} c(n) g(nt) with coefficients c, where g(x)
abbrev    thetaTailIntegral  - The integral ∫_r^∞ |θ(t)| dt/√t, where θ(t) = ∑_{n ≥ 1} c(n) g(
def       gaussianMellin  - The gamma factor Γ_j(s) = ∫_0^∞ g(t) t^{s−1} dt, the Mellin tra
def       IsPolar  - E is measurable, O(e^v) on v ≥ 0; ∫₀^∞ E(v)e^{(1−s)v} dv continues from
#### p. 85
### Supporting lemmas
The supporting lemmas here are meromorphic continuation arguments and the symmetries the functional equation rests on. They require keeping track of the regions on which the function is defined and of why the continuation is unique.
#### p. 86
src/Lib/Analytic/DirichletTheta/MellinTheta.lean  (178L)  Known result: the transforma
src/Lib/Analytic/Landau/PolarLandau.lean  (136L)  Known result: Landau's lemma on D
src/Lib/Analytic/PolyaVinogradov/PolyaVinogradov.lean  (63L)  Known result: the Pólya-
src/Lib/Analytic/Primes/AuxiliaryPrimes.lean  (119L)  Known result: A prime in a long w
src/Lib/Analytic/QuadraticTwist/ZeroFreeTwist.lean  (206L)  Known result: Zero density
lemmaer i denne delen: 36
lemma     mellin_differentiableOn_and_bounded  - If f is measurable and |f(t)| ≤ D e^{−
lemma     norm_gaussianMonomial_le
lemma     summable_and_norm_gaussianTheta_le  - The trivial bound: for j ∈ {0, 1}, |c(n
lemma     gaussianMellin_eq  - For Re s > 0, Γ_j(s) = ½ π^{−(s+j)/2} Γ((s+j)/2).
lemma     mellin_gaussianTheta  - Riemann's formula: if |c| ≤ 1 and Re s > 1, the Mellin ↦ ∑_{n ≥ 1} c…
lemma     two_mul_gaussianTheta  - If Φ on ∈ ℤ } Φ(n) g(nt) converg… ℤ /q satisfies Φ(−x) = (−1)^j Φ(x) and Φ(0)
lemma     poisson_summation_gaussianMonomial  - Poisson summation for g = `gaussian ∈ ℤ } g…
lemma     gaussianMellin_differentiableOn_and_bdd
lemma     exists_pos_le_norm_gaussianMellin  - For j ≤ 1, |Γ_j| has a positive lower bound
lemma     gaussianTheta_poisson_summation  - For j ≤ 1, non-principal χ mod q with χ(−1
lemma     norm_gaussianTheta_functional_equation  - Theta functional equation in abso
lemma     norm_gaussianTheta_char_le  - For a non-principal character χ mod q with χ(− ∈ {0, 1}, and t > 0: |∑_{n …
lemma     mellin_gaussianTheta_char  - For j ≤ 1 and non-principal χ with χ(−1) = (−1)^ ↦ ∑_{n ≥ 1}…
lemma     thetaTailIntegral_zero_le_two_mul  - For j ≤ 1, primitive non-principal χ mod q
lemma     quadTwist_apply  - For a Dirichlet character χ mod N, a prime d and every inte
lemma     quadTwist_ne_one  - For a Dirichlet character χ mod N and an odd prime d cop
lemma     integrableOn_laplace_of_abs_le
lemma     laplace_pow  - Laplace transform of a power: for complex s with re s > 0 and ever
lemma analyticAt entireL
#### p. 87
### Intermediate theorems
The intermediate results are the functional equation and the completed zeta products: a symmetry relating s to 1 − s, which lets the zeros outside the critical strip be accounted for as trivial ones.
src/Lib/Analytic/DirichletTheta/MellinTheta.lean  (178L)  Known result: the transforma
src/Lib/Analytic/Landau/PolarLandau.lean  (136L)  Known result: Landau's lemma on D
src/Lib/Analytic/PolyaVinogradov/PolyaVinogradov.lean  (63L)  Known result: the Pólya-
src/Lib/Analytic/Primes/AuxiliaryPrimes.lean  (119L)  Known result: A prime in a long w
src/Lib/Analytic/QuadraticTwist/ZeroFreeTwist.lean  (206L)  Known result: Zero density
teoremer i denne delen: 0
#### p. 88
### Main results
The main result is that the proof has access to ζ and L everywhere it is needed, including the symmetry about the critical line. Without this symmetry the half-plane statement could not be translated into a statement about the zeros.
#### p. 89
# src/Lib/Analytic/Landau/PolarLandau.lean
import Lib.General.NumberTheory.QuadFieldSplitting
/-! Known result: Landau's lemma on Dirichlet integrals of one sign. The form here allows
simple poles of non-negative residue. It concludes that no pole lies right of the exponent of the
one-sided bound. Source: Montgomery and Vaughan, Multiplicative Number Theory I, 20
(Widder, The Laplace Transform, 1941, II Thm 5b).
This file: Landau's lemma for one-sided bounds; Laplace transforms of
powers; logarithmic derivatives of
L-functions. -/
open ArithmeticFunction DirichletCharacter Complex Set Filter MeasureTheory Metric Pr
Nat Topology ComplexOrder AnalyticOnNhd Real Calc
variable {N} (χ : DirichletCharacter ℂ N) (d : ℕ ) [Fact d.Prime]
/-- For a Dirichlet character χ mod N, a prime d and every integer n, the character `quadTw
mod Nd takes at n the value χ(n)·(n/d), where (n/d) is the Legendre symbol. -/
lemma quadTwist_apply (n : ℤ ) : quadTwist χ d n = χ n * legendreSym d n :=
show _ = _ * (chiK d).ringHomComp (algebraMap ..) n by  grind [quadTwist, MulChar.
changeLevel_eq_cast_of_dvd', apply_eq_zero_iff, IsCoprime.mul_right]
/ For a Dirichlet character χ mod N and an odd prime d coprime to N the twist of χ by the
#### p. 90
### Dependencies on earlier chapters
Part IV, and through it Parts I to III.
importer fra denne delen: 6 moduler
Lib:6
#### p. 91
## Part V - functional equations
The continuation of ζ and L to the whole plane, and the functional equation: the symmetry relating s to 1 − s, which makes the half-plane statement equivalent to the statement about the zeros.
#### p. 92
### Concepts and definitions
The subchapter defines the cohomological objects the symmetry argument rests on: tensorPoint, lerayHirsch and IsLerayHirschBasis.
112 files, 16626 lines, 1716 declarations - the largest subchapter in the book.
#### p. 93
src/Lib/Cohomology/Duality/Contraction.lean  (527L)  Known result: Cup product with a d
src/Lib/Cohomology/Etale/AcyclicTests.lean  (124L)  Part of: Descent of torsion étale cohomo
src/Lib/Cohomology/Etale/BijectiveComparisons.lean  (216L)  Part of: Descent of torsion éta
src/Lib/Cohomology/Etale/ClosedClasses.lean  (31L)  Part of: Descent of torsion étale cohom
src/Lib/Cohomology/Etale/ConnectedComponents.lean  (195L)  Part of: Descent of torsion é
src/Lib/Cohomology/Etale/ContinuityAtlas.lean  (120L)  Known result: Descent of torsion é
src/Lib/Cohomology/Etale/Defs.lean  (209L)  Part of: Descent of torsion étale cohomology al
src/Lib/Cohomology/Etale/EllAdicCohomology.lean  (94L)  Part of: Descent of torsion étale
src/Lib/Cohomology/Etale/FilteredColimits.lean  (68L)  Part of: Descent of torsion étale coh
src/Lib/Cohomology/Etale/Functoriality.lean  (105L)  Part of: Descent of torsion étale cohom
src/Lib/Cohomology/Etale/GluingWithSupports.lean  (54L)  Part of: Descent of torsion étal
src/Lib/Cohomology/Etale/Partitions.lean  (153L)  Part of: Descent of torsion étale cohomol
src/Lib/Cohomology/Etale/ProperFunctors.lean  (82L)  Part of: Descent of torsion étale coho
src/Lib/Cohomology/Etale/Relations.lean  (24L)  Part of: Descent of torsion étale cohomolog
src/Lib/Cohomology/Etale/RelativeChains.lean  (136L)  Part of: Descent of torsion étale coh
src/Lib/Cohomology/Etale/TestCohomology.lean  (84L)  Part of: Descent of torsion étale coho
src/Lib/Cohomology/Etale/TestEnvelope.lean  (62L)  Part of: Descent of torsion étale cohomo
src/Lib/Cohomology/Etale/TestRings.lean  (79L)  Part of: Descent of torsion étale cohomolog
src/Lib/Cohomology/Hodge/CupProduct.lean  (253L)  Part of: Class of the diagonal and Kü
src/Lib/Cohomology/Hodge/DepthVanishing.lean  (104L)  Part of: Class of the diagonal an
src/Lib/Cohomology/Hodge/DiagonalClass.lean  (55L)  Part of: Class of the diagonal and K
src/Lib/Cohomology/Hodge/FixedPointFormula.lean  (126L)  Known result: Class of the di
src/Lib/Cohomology/Hodge/GrothendieckSymbol.lean  (177L)  Part of: Class of the diagona
src/Lib/Cohomology/Hodge/HodgeSite.lean  (240L)  General lemmas of commutative and g
src/Lib/Cohomology/Hodge/Kunneth lean (81L) Part of: Class of the diagonal and Künne
#### p. 94
### Supporting lemmas
The supporting lemmas are 1142 lemmas on cohomology and tensor structure, among them exists_tensor_class, lerayHirsch_single and lerayHirsch_naturality. They keep track of the regions on which the objects are defined, and of why the continuation is unique.
#### p. 95
src/Lib/Cohomology/Duality/Contraction.lean  (527L)  Known result: Cup product with a d
src/Lib/Cohomology/Etale/AcyclicTests.lean  (124L)  Part of: Descent of torsion étale cohomo
src/Lib/Cohomology/Etale/BijectiveComparisons.lean  (216L)  Part of: Descent of torsion éta
src/Lib/Cohomology/Etale/ClosedClasses.lean  (31L)  Part of: Descent of torsion étale cohom
src/Lib/Cohomology/Etale/ConnectedComponents.lean  (195L)  Part of: Descent of torsion é
src/Lib/Cohomology/Etale/ContinuityAtlas.lean  (120L)  Known result: Descent of torsion é
src/Lib/Cohomology/Etale/Defs.lean  (209L)  Part of: Descent of torsion étale cohomology al
src/Lib/Cohomology/Etale/EllAdicCohomology.lean  (94L)  Part of: Descent of torsion étale
src/Lib/Cohomology/Etale/FilteredColimits.lean  (68L)  Part of: Descent of torsion étale coh
src/Lib/Cohomology/Etale/Functoriality.lean  (105L)  Part of: Descent of torsion étale cohom
src/Lib/Cohomology/Etale/GluingWithSupports.lean  (54L)  Part of: Descent of torsion étal
src/Lib/Cohomology/Etale/Partitions.lean  (153L)  Part of: Descent of torsion étale cohomol
src/Lib/Cohomology/Etale/ProperFunctors.lean  (82L)  Part of: Descent of torsion étale coho
src/Lib/Cohomology/Etale/Relations.lean  (24L)  Part of: Descent of torsion étale cohomolog
src/Lib/Cohomology/Etale/RelativeChains.lean  (136L)  Part of: Descent of torsion étale coh
src/Lib/Cohomology/Etale/TestCohomology.lean  (84L)  Part of: Descent of torsion étale coho
src/Lib/Cohomology/Etale/TestEnvelope.lean  (62L)  Part of: Descent of torsion étale cohomo
src/Lib/Cohomology/Etale/TestRings.lean  (79L)  Part of: Descent of torsion étale cohomolog
src/Lib/Cohomology/Hodge/CupProduct.lean  (253L)  Part of: Class of the diagonal and Kü
src/Lib/Cohomology/Hodge/DepthVanishing.lean  (104L)  Part of: Class of the diagonal an
src/Lib/Cohomology/Hodge/DiagonalClass.lean  (55L)  Part of: Class of the diagonal and K
src/Lib/Cohomology/Hodge/FixedPointFormula.lean  (126L)  Known result: Class of the di
src/Lib/Cohomology/Hodge/GrothendieckSymbol.lean  (177L)  Part of: Class of the diagona
src/Lib/Cohomology/Hodge/HodgeSite.lean  (240L)  General lemmas of commutative and g
src/Lib/Cohomology/Hodge/Kunneth lean (81L) Part of: Class of the diagonal and Künne
#### p. 96
### Intermediate theorems
No theorems of its own (0 theorems); the functional-equation material lies in the lemmas and the cohomology constructions, not in a separate theorem here.
#### p. 97
src/Lib/Cohomology/Duality/Contraction.lean  (527L)  Known result: Cup product with a d
src/Lib/Cohomology/Etale/AcyclicTests.lean  (124L)  Part of: Descent of torsion étale cohomo
src/Lib/Cohomology/Etale/BijectiveComparisons.lean  (216L)  Part of: Descent of torsion éta
src/Lib/Cohomology/Etale/ClosedClasses.lean  (31L)  Part of: Descent of torsion étale cohom
src/Lib/Cohomology/Etale/ConnectedComponents.lean  (195L)  Part of: Descent of torsion é
src/Lib/Cohomology/Etale/ContinuityAtlas.lean  (120L)  Known result: Descent of torsion é
src/Lib/Cohomology/Etale/Defs.lean  (209L)  Part of: Descent of torsion étale cohomology al
src/Lib/Cohomology/Etale/EllAdicCohomology.lean  (94L)  Part of: Descent of torsion étale
src/Lib/Cohomology/Etale/FilteredColimits.lean  (68L)  Part of: Descent of torsion étale coh
src/Lib/Cohomology/Etale/Functoriality.lean  (105L)  Part of: Descent of torsion étale cohom
src/Lib/Cohomology/Etale/GluingWithSupports.lean  (54L)  Part of: Descent of torsion étal
src/Lib/Cohomology/Etale/Partitions.lean  (153L)  Part of: Descent of torsion étale cohomol
src/Lib/Cohomology/Etale/ProperFunctors.lean  (82L)  Part of: Descent of torsion étale coho
src/Lib/Cohomology/Etale/Relations.lean  (24L)  Part of: Descent of torsion étale cohomolog
src/Lib/Cohomology/Etale/RelativeChains.lean  (136L)  Part of: Descent of torsion étale coh
src/Lib/Cohomology/Etale/TestCohomology.lean  (84L)  Part of: Descent of torsion étale coho
src/Lib/Cohomology/Etale/TestEnvelope.lean  (62L)  Part of: Descent of torsion étale cohomo
src/Lib/Cohomology/Etale/TestRings.lean  (79L)  Part of: Descent of torsion étale cohomolog
src/Lib/Cohomology/Hodge/CupProduct.lean  (253L)  Part of: Class of the diagonal and Kü
src/Lib/Cohomology/Hodge/DepthVanishing.lean  (104L)  Part of: Class of the diagonal an
src/Lib/Cohomology/Hodge/DiagonalClass.lean  (55L)  Part of: Class of the diagonal and K
src/Lib/Cohomology/Hodge/FixedPointFormula.lean  (126L)  Known result: Class of the di
src/Lib/Cohomology/Hodge/GrothendieckSymbol.lean  (177L)  Part of: Class of the diagona
src/Lib/Cohomology/Hodge/HodgeSite.lean  (240L)  General lemmas of commutative and g
src/Lib/Cohomology/Hodge/Kunneth lean (81L) Part of: Class of the diagonal and Künne
#### p. 98
### Main results
The main result is that the proof has access to the symmetry about the critical line; without it the half-plane statement could not be translated into a statement about the zeros.
#### p. 99
# src/Lib/Weil/MixedModel/ZeroTerm.lean
import Lib.Weil.MixedModel.HyperbolicSpace
import Lib.Weil.MixedModel.NameWeilAction
/-! Part of: Schrödinger and mixed models of the Weil representation; action of parabolic su
(known result; see Lib.Weil.MixedModel.ZeroTermLaw).
This file: Splittings along isotropic subspaces, Levi and unipotent radical of the parabolic,
adapted points. Heisenberg law in split coordinates; real vacuum becomes the Gaussian of th
model. Finite vacuum and Schwartz-Bruhat data in the mixed model: partial Fourier tran
term and mixed Schrödinger model; theta expansion; vacuum is Gaussian times lattice ind
noncomputable section
section
attribute [-simp] map_inv₀ smul_mul'
open NumberField Matrix WeilData Fintype G MatMul Function
attribute [local simp] Space.ratMap Space.vecAtPoint conjTranspose_nonsing_inv RingHo
comp_def
attribute [-instance] instCoeTOfCoeHTCT
#### p. 100
### Dependencies on earlier chapters
Part IV, and through it Parts I to III (161 dependencies, all in Lib).
importer fra denne delen: 161 moduler
Lib:161
#### p. 101
## Part VI - strip / half-plane bounds
Half-plane and strip estimates, the error term primeError, the three theorems A, B and C, and the inequality ( ⋆ ), which is the heart of the proof.
#### p. 102
### Concepts and definitions
The critical strip is the region 0 < Re s < 1. The non-trivial zeros lie inside it, the trivial ones outside. The error term primeError measures how far the weighted count of primes deviates from its expected value.
#### p. 103
src/New/Exchange/AlgebraicPartConjugates.lean  (81L)  This file: Galois conjugate of the l
src/New/Exchange/AlgebraicPartDefs.lean  (255L)  Set-up for this proof: general results app
src/New/Exchange/BlockPartners.lean  (108L)  Part of: Exchange theorem for theta integra
src/New/Exchange/ChainNorms.lean  (55L)  Part of: Injectivity and norm of a chain of the
src/New/Exchange/CharacterLiftNorm.lean  (252L)  Set-up for this proof: general results a
src/New/Exchange/CostOfSquares.lean  (63L)  Set-up for this proof: general results applied
src/New/Exchange/CrudeModularData.lean  (139L)  Set-up for this proof: records of the da
src/New/Exchange/CrudeRows.lean  (247L)  Crude rows, with integral twisted lifts and bou
src/New/Exchange/DeterminantVectors.lean  (144L)  Part of: Exchange theorem for theta i
src/New/Exchange/EqualRankValue.lean  (209L)  Part of: Exchange theorem for theta int
src/New/Exchange/ExchangeDifference.lean  (60L)  Part of: Exchange theorem for theta in
src/New/Exchange/ExchangeTheorem.lean  (46L)  Exchange theorem for theta integrals of c
src/New/Exchange/GridFirstColumns.lean  (272L)  Part of: Crude rows: integral twisted li
src/New/Exchange/GridModuli.lean  (142L)  Set-up for this proof: records of the data and p
src/New/Exchange/GridMove.lean  (293L)  Set-up for this proof: records of the data and pa
src/New/Exchange/GridParameters.lean  (176L)  Set-up for this proof: records of the data a
src/New/Exchange/LValueRatio.lean  (48L)  Set-up for this proof: records of the data and p
src/New/Exchange/LowRankIdentity.lean  (205L)  Part of: Exchange theorem for theta int
src/New/Exchange/NonnegativeVanishing.lean  (103L)  Part of: Exchange theorem for thet
src/New/Exchange/OneSquare.lean  (134L)  Lift then descent is proportional to descent then
src/New/Exchange/PartnersMatch.lean  (26L)  Part of: Exchange theorem for theta integra
src/New/Exchange/RealPair.lean  (132L)  Part of: Exchange theorem for theta integrals of
src/New/Exchange/RowLadder.lean  (62L)  Set-up for this proof: general results applied to t
src/New/Exchange/RowsReached.lean  (162L)  Every row pairs with a restriction of explicit
src/New/Exchange/SquareLawFourier lean (220L) Part of: Lift then descent is proportiona
#### p. 104
### Supporting lemmas
The supporting lemmas are strip and half-plane bounds and estimates for the error term. The data are made available at every large x through Data/DataExist, and the scales are fixed so that the error term can be controlled.
#### p. 105
src/New/Exchange/AlgebraicPartConjugates.lean  (81L)  This file: Galois conjugate of the l
src/New/Exchange/AlgebraicPartDefs.lean  (255L)  Set-up for this proof: general results app
src/New/Exchange/BlockPartners.lean  (108L)  Part of: Exchange theorem for theta integra
src/New/Exchange/ChainNorms.lean  (55L)  Part of: Injectivity and norm of a chain of the
src/New/Exchange/CharacterLiftNorm.lean  (252L)  Set-up for this proof: general results a
src/New/Exchange/CostOfSquares.lean  (63L)  Set-up for this proof: general results applied
src/New/Exchange/CrudeModularData.lean  (139L)  Set-up for this proof: records of the da
src/New/Exchange/CrudeRows.lean  (247L)  Crude rows, with integral twisted lifts and bou
src/New/Exchange/DeterminantVectors.lean  (144L)  Part of: Exchange theorem for theta i
src/New/Exchange/EqualRankValue.lean  (209L)  Part of: Exchange theorem for theta int
src/New/Exchange/ExchangeDifference.lean  (60L)  Part of: Exchange theorem for theta in
src/New/Exchange/ExchangeTheorem.lean  (46L)  Exchange theorem for theta integrals of c
src/New/Exchange/GridFirstColumns.lean  (272L)  Part of: Crude rows: integral twisted li
src/New/Exchange/GridModuli.lean  (142L)  Set-up for this proof: records of the data and p
src/New/Exchange/GridMove.lean  (293L)  Set-up for this proof: records of the data and pa
src/New/Exchange/GridParameters.lean  (176L)  Set-up for this proof: records of the data a
src/New/Exchange/LValueRatio.lean  (48L)  Set-up for this proof: records of the data and p
src/New/Exchange/LowRankIdentity.lean  (205L)  Part of: Exchange theorem for theta int
src/New/Exchange/NonnegativeVanishing.lean  (103L)  Part of: Exchange theorem for thet
src/New/Exchange/OneSquare.lean  (134L)  Lift then descent is proportional to descent then
src/New/Exchange/PartnersMatch.lean  (26L)  Part of: Exchange theorem for theta integra
src/New/Exchange/RealPair.lean  (132L)  Part of: Exchange theorem for theta integrals of
src/New/Exchange/RowLadder.lean  (62L)  Set-up for this proof: general results applied to t
src/New/Exchange/RowsReached.lean  (162L)  Every row pairs with a restriction of explicit
src/New/Exchange/SquareLawFourier lean (220L) Part of: Lift then descent is proportiona
#### p. 106
### Intermediate theorems
The intermediate results are the three main theorems A, B and C: short forms, enough forms, and integral forms. A and B are short forms in Endgame/ShortAndEnough, C is the long integral forms in Endgame/LongForms. Short and long refer to the norms and the covolume of the theta lifts.
#### p. 107
src/New/Exchange/AlgebraicPartConjugates.lean  (81L)  This file: Galois conjugate of the l
src/New/Exchange/AlgebraicPartDefs.lean  (255L)  Set-up for this proof: general results app
src/New/Exchange/BlockPartners.lean  (108L)  Part of: Exchange theorem for theta integra
src/New/Exchange/ChainNorms.lean  (55L)  Part of: Injectivity and norm of a chain of the
src/New/Exchange/CharacterLiftNorm.lean  (252L)  Set-up for this proof: general results a
src/New/Exchange/CostOfSquares.lean  (63L)  Set-up for this proof: general results applied
src/New/Exchange/CrudeModularData.lean  (139L)  Set-up for this proof: records of the da
src/New/Exchange/CrudeRows.lean  (247L)  Crude rows, with integral twisted lifts and bou
src/New/Exchange/DeterminantVectors.lean  (144L)  Part of: Exchange theorem for theta i
src/New/Exchange/EqualRankValue.lean  (209L)  Part of: Exchange theorem for theta int
src/New/Exchange/ExchangeDifference.lean  (60L)  Part of: Exchange theorem for theta in
src/New/Exchange/ExchangeTheorem.lean  (46L)  Exchange theorem for theta integrals of c
src/New/Exchange/GridFirstColumns.lean  (272L)  Part of: Crude rows: integral twisted li
src/New/Exchange/GridModuli.lean  (142L)  Set-up for this proof: records of the data and p
src/New/Exchange/GridMove.lean  (293L)  Set-up for this proof: records of the data and pa
src/New/Exchange/GridParameters.lean  (176L)  Set-up for this proof: records of the data a
src/New/Exchange/LValueRatio.lean  (48L)  Set-up for this proof: records of the data and p
src/New/Exchange/LowRankIdentity.lean  (205L)  Part of: Exchange theorem for theta int
src/New/Exchange/NonnegativeVanishing.lean  (103L)  Part of: Exchange theorem for thet
src/New/Exchange/OneSquare.lean  (134L)  Lift then descent is proportional to descent then
src/New/Exchange/PartnersMatch.lean  (26L)  Part of: Exchange theorem for theta integra
src/New/Exchange/RealPair.lean  (132L)  Part of: Exchange theorem for theta integrals of
src/New/Exchange/RowLadder.lean  (62L)  Set-up for this proof: general results applied to t
src/New/Exchange/RowsReached.lean  (162L)  Every row pairs with a restriction of explicit
src/New/Exchange/SquareLawFourier lean (220L) Part of: Lift then descent is proportiona
#### p. 108
### Main results
The main result is the inequality ( ⋆ ), star_inequality, which combines A, B and C, and the one-sided bound eventually_primeError_le_rpow: for 0 < ε < 1/100 the error term is at most x^(8ε − 1/2) for all large x. This is where the half-plane Re s > 1/2 is won.
#### p. 109
# src/New/Heights/OneDeterminant.lean
import New.Heights.Heights
/-! Few translates nearly span; height of one Gram determinant. If translates of a linear ma
modulo every subspace, a logarithm times the least possible number of them nearly span the
and for a family completed to a basis the ratio of twisted to untwisted volume has height at
the Gram size plus twice the index plus a cost per added vector. Greedy covering with a logar
loss and size-versus-divisibility bounds for a determinant are known. Related work: Wolsey
algorithm for the submodular set covering problem, 1982; Bost, Algebraic leaves of algebrai
foliations over number fields, 2001; Laurent, Linear forms in two logarithms and interpola
determinants, 1994.
Part of: Second moment of the Poincaré series with constant one (see New.Filling.Moments)
This file: Positive-type functions avoid singular minors; Hilbert-Schmidt variance inequali
spread. Few translates nearly span; height bound for a ratio of Gram determinants. -/
open Module InnerProductSpace Finset EuclideanSpace Complex Matrix WithLp Fintype
OrthonormalBasis LinearMap
variable {G H k n m} [Group G] [Fintype G] [NormedAddCommGroup H] [InnerProduc ℂ H] [Field k]
[Fintype n] [Fintype m] (b : OrthonormalBasis m ℂ H) {u v : G → H}
ℂ lemma inner_sum_sum_eq_card_mul f (h : = ∀ a b, ⟪u a, v b⟫_ ℂ = f (a⁻ ¹ * b)) : ⟪∑ a, u a, ∑
card G * univ.sum f := by simp [↓sum_inner, inner_sum, h, (Group.mulLeft_bijective _).s
#### p. 110
### Dependencies on earlier chapters
Parts I to V. The three theorems build on the definitions of Part I, the number theory of Part II, the analysis of Part III and the continuation of Parts IV and V.
importer fra denne delen: 48 moduler
New:36
Lib:12
#### p. 111
## Part VI - OneSidedBound
Half-plane and strip estimates, the error term primeError, the three theorems A, B and C, and the inequality ( ⋆ ), which is the heart of the proof.
#### p. 112
### Concepts and definitions
The subchapter is a single file (99 lines, 3 declarations) with no definitions of its own in @auto; the criterion is expressed through its lemmas, not through new base notions.
src/New/Endgame/OneSidedCriterion.lean  (99L)  A good second scale in every long windo
moduler: 1 filer · 99 linjer · deklarasjoner: 3
#### p. 113
### Supporting lemmas
The supporting lemmas are the three lemmas here: entireL_ne_zero_of_primeError_le (the one-sided criterion), IsPolar.eventually_moment_le and IsPolar.exists_window_sub_mul_le.
src/New/Endgame/OneSidedCriterion.lean  (99L)  A good second scale in every long windo
lemmaer i denne delen: 3
lemma     entireL_ne_zero_of_primeError_le  - One-sided criterion: let β > 1/2 and a be a ≡ a is ≡ …
lemma     IsPolar.eventually_moment_le  - For polar E, all R > 3 close to 3 and then all la
lemma     IsPolar.exists_window_sub_mul_le  - If E and E' are polar (`IsPolar`), then for a
#### p. 114
### Intermediate theorems
No theorems of its own (0 theorems). The criterion is stated as a lemma and used directly by the main inequality in the next subchapter.
src/New/Endgame/OneSidedCriterion.lean  (99L)  A good second scale in every long windo
teoremer i denne delen: 0
#### p. 115
### Main results
The main result is the lemma entireL_ne_zero_of_primeError_le: if the error term is small enough, the L-function does not vanish - the one-sided criterion the main inequality rests on.
#### p. 116
# src/New/Endgame/OneSidedCriterion.lean
import New.Endgame.PrimeError
import Lib.Analytic.QuadraticTwist.ZeroFreeTwist
/-! A good second scale in every long window. If E and E' are O(e^v) and their transforms
∫E(v)e^((1−s)v)dv continue with no pole in Re s ≥ 1, then for large t and any X in [0, e^t] so
in [t, t ² ] has E(u) − X E'(u) ≤ e^(−t), which replaces a pointwise prime number theorem in
progressions when the second scale of ( ⋆ ) is chosen. Localised one-sided bounds and sign chang
prime-sum errors are known. Related work: Pintz, On the sign changes of π(x) − li(x), 1976
Kaczorowski, On sign-changes in the remainder-term of the prime-number formula, 1984.
One-sided bound for non-split primes gives a zero-free half-plane. If β > 1/2 and, for every p
of a unit class mod M forcing d ≡ 7 mod 8, the normalised error at x in the weighted count o
primes ≡ 1 mod M not split in Q(√−d) is eventually ≤ x^(β−1), then L(s,χ) has no zero in Re
for χ mod M, and this takes ( ⋆ ) to GRH. It is known that a one-sided bound for a weighted
primes 1 mod q gives a zero-free half-plane if there are no real zeros. Related work: M. Suzu
variants of Chebyshev's conjecture, arXiv 2411.07436, 2024; Montgomery-Vaughan, Mult
Number Theory I, §15.1-15.2, 2007; Landau, Über einen Satz von Tschebyschef, 1905.
This file: One-sided bound gives a zero-free half-plane; small value in every long window. -/
open Complex Filter Nat Real Set MeasureTheory Topology
7 mod 8, /-- One-sided criterion: let β > 1/2 and a be a unit mod M such that every prime d ≡ a is ≡ 7
prime to M with R M(x) ≤x^{β−1} for large x (`primeError`) Then `entireL` χ has no zer
#### p. 117
### Dependencies on earlier chapters
Only two modules: one in Lib and one in New. The criterion builds on the analysis of Part III and the continuation of Part V.
importer fra denne delen: 2 moduler
Lib:1
New:1
#### p. 118
## Part VI - MainInequality
Half-plane and strip estimates, the error term primeError, the three theorems A, B and C, and the inequality ( ⋆ ), which is the heart of the proof.
#### p. 119
### Concepts and definitions
The subchapter is a single file (204 lines, 5 declarations) with no definitions of its own in @auto; the content is the inequalities, not new base notions.
src/New/Main.lean  (204L)  The inequality ( ⋆ ), an upper bound for weighted non-split prim
moduler: 1 filer · 204 linjer · deklarasjoner: 5
#### p. 120
### Supporting lemmas
The supporting lemmas are five lemmas, among them star_inequality itself, the one-sided bound eventually_primeError_le_rpow and New.grh.
src/New/Main.lean  (204L)  The inequality ( ⋆ ), an upper bound for weighted non-split prim
lemmaer i denne delen: 5
lemma     star_inequality  - The main inequality for admissible data D: m·rem ≤ (log b) ² ·
lemma     eventually_primeError_le_rpow  - One-sided bound: for parameters N₀, d as in
lemma     New.grh  - The generalised Riemann hypothesis for Dirichlet L-functions, in hal
lemma     New.zeros_on_line  - Assume h: no Dirichlet L-function vanishes in Re s > 1/2 (t
lemma     New.zeta_zeros_on_line  - Assume h: no Dirichlet L-function vanishes in Re s >
#### p. 121
### Intermediate theorems
No theorems of its own (0 theorems): the main inequality stands as a lemma, not a theorem.
src/New/Main.lean  (204L)  The inequality ( ⋆ ), an upper bound for weighted non-split prim
teoremer i denne delen: 0
#### p. 122
### Main results
The main result is the quoted excerpts: star_inequality, the inequality D.m * D.remainder ≤ D.logB ^ 2 * D.budget for admissible data D, and the one-sided bound eventually_primeError_le_rpow.
# src/New/Main.lean
lemma star_inequality {P} {D : Data P} : D.m * D.remainder ≤ D.logB ^ 2 * D.budget :=
# src/New/Main.lean
lemma eventually_primeError_le_rpow (P : Parameters) {ε : ℝ } (h : 0 < ε / 6 ∧ ε < 1 / 100)
∀ ᶠ x in atTop, primeError P.d P.N₀ x ≤ x ^ (8 * ε + 2⁻ ¹ - 1) := by
#### p. 123
### Dependencies on earlier chapters
Parts I to V. Three dependencies: two modules in New and one in Statements.
importer fra denne delen: 3 moduler
New:2
Statements:1
#### p. 124
## Part VII - bridge lemmas
The bridge lemmas from New to Statements, the five theorems of Main.lean, and New.grh. The reduction is done in New; Main.lean is only the translation.
#### p. 125
### Concepts and definitions
The bridge lemmas connect the reduction in New to the concrete statements of Statements: that L is non-zero for Re s > 1/2, and that the zeros in the strip lie on the line Re s = 1/2. The comment at the top of New/Main.lean lists the inputs, what cancels, the scales and the errors.
#### p. 126
src/New/Data/AdmissibleData.lean  (151L)  Set-up for this proof: records of the data and p
src/New/Data/ChosenPlaceLevels.lean  (98L)  Set-up for this proof: records of the data and p
src/New/Data/DataExist.lean  (108L)  Set-up for this proof: records of the data and param
src/New/Data/Different.lean  (366L)  Set-up for this proof: records of the data and parame
src/New/Data/Magnitudes.lean  (213L)  Set-up for this proof: size bookkeeping for the data
src/New/Data/Weights.lean  (54L)  Set-up for this proof: size bookkeeping for the data of th
src/New/Data/WeilDataOfE.lean  (243L)  Set-up for this proof: records of the data and pa
src/New/Endgame/LongForms.lean  (92L)  Part of: The inequality ( ⋆ ): upper bound for we
src/New/Endgame/OneSidedCriterion.lean  (99L)  A good second scale in every long windo
src/New/Endgame/PrimeError.lean  (111L)  The remainder `primeError` written as an ex
src/New/Endgame/ShortAndEnough.lean  (178L)  Choice of the level prime. The level is a p
moduler: 11 filer · 1713 linjer · deklarasjoner: 268
def       Parameters.c  - The constant C + 2d + 6 + N₀ + |`chowlaSelbergConst` d| + ∑_ξ |log
structure Data  - Admissible data: scales x, x₁, b; exponent s and numbers m, r; thick places
abbrev    x  - The scale x = exp(logX) of the data, which store its logarithm logX.
abbrev    x₁  - The scale x₁ = exp(logX₁) of the data, which store its logarithm logX₁.
abbrev    b  - The scale b = exp(logB) of the data, which store its logarithm logB.
def       E  - The field E = K(ζ), ζ a primitive root of unity of order N₁ = 3^c 2^s N₀, for the e
ℤ … abbrev    Φ  - The set of infinite places of the field E of the data; it is a group, identified wit
abbrev    N₁  - The natural number N₁ = 3^c 2^s N₀ (`Parameters.N₁`) for the exponent s of
abbrev    f  - The number of infinite places of the field E attached to the data.
abbrev    cycloConductor  - The natural number N₁d; the field E embeds in the cyclotomic f
abbrev    rootDisc  - The root discriminant of the number field E attached to the data.
def       k  - The rank k = r − m + 1 formed from the numbers r and m of the data, as a nat
def t The natural number t = 5r where r is the rank in the data
#### p. 127
### Supporting lemmas
The supporting lemmas are the last auxiliary results around New.grh and the transformations of characters and moduli that let the general case be read off the half-plane statement.
#### p. 128
src/New/Data/AdmissibleData.lean  (151L)  Set-up for this proof: records of the data and p
src/New/Data/ChosenPlaceLevels.lean  (98L)  Set-up for this proof: records of the data and p
src/New/Data/DataExist.lean  (108L)  Set-up for this proof: records of the data and param
src/New/Data/Different.lean  (366L)  Set-up for this proof: records of the data and parame
src/New/Data/Magnitudes.lean  (213L)  Set-up for this proof: size bookkeeping for the data
src/New/Data/Weights.lean  (54L)  Set-up for this proof: size bookkeeping for the data of th
src/New/Data/WeilDataOfE.lean  (243L)  Set-up for this proof: records of the data and pa
src/New/Endgame/LongForms.lean  (92L)  Part of: The inequality ( ⋆ ): upper bound for we
src/New/Endgame/OneSidedCriterion.lean  (99L)  A good second scale in every long windo
src/New/Endgame/PrimeError.lean  (111L)  The remainder `primeError` written as an ex
src/New/Endgame/ShortAndEnough.lean  (178L)  Choice of the level prime. The level is a p
lemmaer i denne delen: 136
lemma     card_chosenPlace  - For each i ∈ {0, 1}, the number of chosen places of E above g_
lemma     v_N_eq_exp_neg_one
lemma     intValuation_pi
lemma     prod_q_chosenPlace
lemma     isChosen_star_iff
lemma     card_GL_dvd_chosenGroupOrder  - For a finite index set n with at most rt elem
lemma     range_chosen
lemma     principalLevel_le_chosenLevel
lemma     classAut_eq_bot_of_le_chosenLevel  - If n has at most 2n_m elements, every subg
lemma     card_classAut_dvd_chosenGroupOrder  - Minkowski's lemma: for the standard
lemma     IsChosen.not_star
lemma     omega_zpow_ne_one  - For an integer n with 0 < |n| ≤ 8m and a finite place w of
(LM)ⁿ ≤ord φ(g) lemma exists Some finite T three term ⊆ free Behrend: let φ : G →H map commutative groups L >
#### p. 129
### Intermediate theorems
The intermediate results are New.grh, which says that no Dirichlet L-function vanishes for Re s > 1/2, with the pole s = 1 of the principal character excepted, plus New.zeros_on_line and New.zeta_zeros_on_line which derive the strip theorems from it.
src/New/Data/AdmissibleData.lean  (151L)  Set-up for this proof: records of the data and p
src/New/Data/ChosenPlaceLevels.lean  (98L)  Set-up for this proof: records of the data and p
src/New/Data/DataExist.lean  (108L)  Set-up for this proof: records of the data and param
src/New/Data/Different.lean  (366L)  Set-up for this proof: records of the data and parame
src/New/Data/Magnitudes.lean  (213L)  Set-up for this proof: size bookkeeping for the data
src/New/Data/Weights.lean  (54L)  Set-up for this proof: size bookkeeping for the data of th
src/New/Data/WeilDataOfE.lean  (243L)  Set-up for this proof: records of the data and pa
src/New/Endgame/LongForms.lean  (92L)  Part of: The inequality ( ⋆ ): upper bound for we
src/New/Endgame/OneSidedCriterion.lean  (99L)  A good second scale in every long windo
src/New/Endgame/PrimeError.lean  (111L)  The remainder `primeError` written as an ex
src/New/Endgame/ShortAndEnough.lean  (178L)  Choice of the level prime. The level is a p
teoremer i denne delen: 0
#### p. 130
### Main results
The main result is the five theorems of Main.lean: riemannHypothesis, riemannZeta_eq_zero_re, LFunction_ne_zero_of_half_lt_re, LFunction_eq_zero_re and LFunction_eq_zero_re_of_isPrimitive. All moduli and all characters are covered, primitive or not.
#### p. 131
# src/New/Endgame/ShortAndEnough.lean
import New.Columns.LocalStatement
import New.Rows.RowVolume
import New.Seesaw.SeesawTheorem
/-! Choice of the level prime. The level is a prime N, found in a short window, whose logarith
within a small error of the total excess of the lifts' size over their expected divisibility, per
unit of order. This standard choice of data by an explicit formula makes the level pay these
excesses, so the size bound for the chain is the main amount minus the prime sum, up to a sm
error.
Part of: The inequality ( ⋆ ): upper bound for weighted non-split primes (see New.Main).
This file: Theorem A (`Data.short_forms`: projected Poincaré series of integral forms have sm
lifts and small index), Theorem B (`Data.enough_forms`: few translates nearly span), the re
as prime sums. N itself is `Data.N` (New.Seesaw.IndexTypes). -/
open Finset Module Parameters Real Stirling Submodule LevelPlaces.LevelForm
/-- For a finite set T of primes and integers g_l vanishing outside T, there is a rational q > 0
with log q = ∑_{l ∈ T} g_l log l and l-adic absolute value |l|^{g_l} at every prime l. -/
∀ l ∉ T, lemma exists_rat_log_eq_and_padic_norm_eq T (g : ℕ → ℤ ) (hT : ∀ l ∈ T, l.Prime) (h : ∀
g l = 0) : ∃ q : ℚ , 0 < q ∧ log q = ∑ l ∈ T, g l * log l ∧
∀ l [Fact l.Prime], ‖(q : ℂ _[l])‖ = ‖(l : ℂ _[l])‖ ^ g l := ⟨∏ l ∈ T, l ^ g l, by
simp (disch := grind [zpow pos Nat Prime pos Nat cast pos]) [log prod prod pos]
#### p. 132
### Dependencies on earlier chapters
Parts I to VI, and in particular the inequality ( ⋆ ) from Part VI.
importer fra denne delen: 20 moduler
New:14
Lib:6
#### p. 133
## Part VII - Main.lean closing proofs
The bridge lemmas from New to Statements, the five theorems of Main.lean, and New.grh. The reduction is done in New; Main.lean is only the translation.
#### p. 134
### Concepts and definitions
The subchapter is a single file (13 lines, 5 declarations): the five theorems, with no definitions of its own in @auto. The comment at the top of New/Main.lean lists the inputs, what cancels, the scales and the errors.
moduler: 1 filer · 13 linjer · deklarasjoner: 5
#### p. 135
### Supporting lemmas
No supporting lemmas of its own in @auto (0 lemmas) - this subchapter is the end, not a collection of auxiliary results.
lemmaer i denne delen: 0
#### p. 136
### Intermediate theorems
The five intermediate results are the theorems themselves: riemannHypothesis, riemannZeta_eq_zero_re, LFunction_ne_zero_of_half_lt_re, LFunction_eq_zero_re and LFunction_eq_zero_re_of_isPrimitive.
teoremer i denne delen: 5
theorem   riemannHypothesis
theorem   riemannZeta_eq_zero_re
theorem   LFunction_ne_zero_of_half_lt_re
theorem   LFunction_eq_zero_re
theorem   LFunction_eq_zero_re_of_isPrimitive
#### p. 137
### Main results
The main result is the quoted excerpts: New.grh and Main.lean, where the five theorems close against the concrete statements. All moduli and all characters are covered, primitive or not.
# src/New/Main.lean
lemma New.grh : DirichletLNonvanishingRightOfHalf := fun q _ χ ρ hρ pole zero ↦ by
# src/Main.lean
import New.Main
-- The proof is Levent Alpöge's, with Claude.
theorem riemannHypothesis : RiemannHypothesis := New.zeta_zeros_on_line New.grh
theorem riemannZeta_eq_zero_re : RiemannZetaZerosOnLine := riemannHypothesis
theorem LFunction_ne_zero_of_half_lt_re : DirichletLNonvanishingRightOfHalf := New
theorem LFunction_eq_zero_re : DirichletLZerosOnLine := New.zeros_on_line New.grh
theorem LFunction_eq_zero_re_of_isPrimitive : PrimitiveDirichletLZerosOnLine :=
fun N _ χ _ ↦ LFunction_eq_zero_re N χ
#### p. 138
### Dependencies on earlier chapters
Parts I to VI, in particular the main inequality ( ⋆ ) from Part VI.
One dependency, in New.
importer fra denne delen: 1 moduler
New:1
#### p. 139
## Part VIII - kernel / nanoda
The kernel, nanoda, Comparator and the axiom audit: PrintAxioms.lean, Challenge.lean and comparator.json. The closest thing to a receipt.
#### p. 140
### Concepts and definitions
Verification here means three things: that every file compiles with the pinned Lean and Mathlib versions without errors and without sorry, that every proof is replayed through Lean's kernel, and that the five theorems depend only on the three axioms.
src/Challenge.lean  (20L)  The five theorems of `src/Main.lean`, with `sorry` in place of their
moduler: 1 filer · 20 linjer · deklarasjoner: 5
#### p. 141
### Supporting lemmas
The supporting lemmas are the executable checks. Challenge.lean states the five theorems with sorry in place of proofs, and comparator.json sets up the tool Comparator, which compares them with Main.lean and checks the proofs again. Nothing imports Challenge.lean.
src/Challenge.lean  (20L)  The five theorems of `src/Main.lean`, with `sorry` in place of their
lemmaer i denne delen: 0
#### p. 142
### Intermediate theorems
The intermediate result is the axiom audit. The script scripts/PrintAxioms.lean prints which axioms each of the five theorems depends on. The first answer is that riemannHypothesis depends on propext, Classical.choice and Quot.sound.
src/Challenge.lean  (20L)  The five theorems of `src/Main.lean`, with `sorry` in place of their
teoremer i denne delen: 5
theorem   riemannHypothesis
theorem   riemannZeta_eq_zero_re
theorem   LFunction_ne_zero_of_half_lt_re
theorem   LFunction_eq_zero_re
theorem   LFunction_eq_zero_re_of_isPrimitive
#### p. 143
### Main results
The main result is that a machine, not a mathematician, has checked the proof. That is both the strength and the limitation: a kernel cannot be fooled, but it reads no comments and no guide. The Comparator acceptance and the axiom list are the closest thing to a receipt.
#### p. 144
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
Note that `ring` works primarily in *commutative* rings. If you have a noncommutative ri
⚠ [9734/9843] Replayed New.Exchange.CrudeRows
warning: src/New/Exchange/CrudeRows.lean:104:89: Unused tactic linter: `<;>` should be
Note: This linter can be disabled with `set_option linter.unusedTactic false`
⚠ [9737/9843] Replayed New.Exchange.ChainNorms
warning: src/New/Exchange/ChainNorms lean:35:48: `Bool cond eq ite` does not have the
#### p. 145
### Dependencies on earlier chapters
All earlier parts. Verification is meaningless without the proof it checks.
importer fra denne delen: 1 moduler
Statements:1
#### p. 146
## Part VIII - comparator + axiom audit
The kernel, nanoda, Comparator and the axiom audit: PrintAxioms.lean, Challenge.lean and comparator.json. The closest thing to a receipt.
#### p. 147
### Concepts and definitions
The subchapter is two files (25 lines, 0 declarations) and reads the keys of comparator.json: challenge_module Challenge, solution_module Main, the five theorem_names, permitted_axioms and enable_nanoda.
moduler: 2 filer · 25 linjer · deklarasjoner: 0
challenge_module: Challenge
solution_module: Main
theorem_names: ["riemannHypothesis", "riemannZeta_eq_zero_re", "LFunction_n
definition_names: []
permitted_axioms: ["propext", "Quot.sound", "Classical.choice"]
enable_nanoda: true
#### p. 148
### Supporting lemmas
The supporting lemmas are the executable checks: the #print axioms lines for each of the five theorems in scripts/PrintAxioms.lean, which print the axioms they depend on.
lemmaer i denne delen: 0
#print axioms riemannHypothesis
#print axioms riemannZeta_eq_zero_re
#print axioms LFunction_ne_zero_of_half_lt_re
#print axioms LFunction_eq_zero_re
#print axioms LFunction_eq_zero_re_of_isPrimitive
#### p. 149
### Intermediate theorems
No theorems of its own (0 theorems): the axiom audit is a tool invocation, not a theorem. comparator.json permits only propext, Classical.choice and Quot.sound.
teoremer i denne delen: 0
#### p. 150
### Main results
The main result is the quoted comparator.json and the executable checks: a machine, not a mathematician, has checked the proof. That is both the strength and the limitation - the kernel reads no comments.
#### p. 151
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
#### p. 152
### Dependencies on earlier chapters
All earlier parts, and concretely Main (one dependency).
Verification is meaningless without the proof it checks.
importer fra denne delen: 1 moduler
Main:1
#### p. 153
## Part VIII - limits of verification
A proved theorem and an understood theorem are two different things. This appendix is about what the machine check actually gives us, and what it cannot give us.
#### p. 154
### Concepts and definitions
the de Bruijn criterion says a proof assistant is trustworthy if its kernel is small enough for a human to read by hand. Lean's kernel is a few thousand lines, and nanoda is an independent check of the same proofs. Then we know that the rules of logic were followed. But the kernel checks validity only: that the conclusion follows from the premises. It reads no comments, no motivation, no guide. It cannot tell an illuminating proof from an unreadable maze of brute force.
src/Challenge.lean  (20L)  The five theorems of `src/Main.lean`, with `sorry` in place of their
moduler: 3 filer · 45 linjer · deklarasjoner: 5
#### p. 155
### Supporting lemmas
Two limits lie outside the kernel. The first is blindness: the kernel does not say whether this is the statement we meant to prove, and not whether the statement means anything. That link is made by hand, by Comparator, which compares Challenge.lean with Main.lean.
The second is incompleteness: a formal system does not capture all truth, and the kernel decides only what follows from the axioms we ourselves chose. propext, Classical.choice and Quot.sound are assumptions, not proofs.
src/Challenge.lean  (20L)  The five theorems of `src/Main.lean`, with `sorry` in place of their
lemmaer i denne delen: 0
#### p. 156
### Intermediate theorems
Surveyability: in classical mathematics a proof counts as settled only when a human mind can grasp why it works, and see that no hidden conceptual flaw or degenerate edge case slipped past intuition. An oracle saying valid does not settle that. This tree holds tens of thousands of lines of Lean: nobody reads them in full. What can be surveyed is the statement, the axioms and the structure.
src/Challenge.lean  (20L)  The five theorems of `src/Main.lean`, with `sorry` in place of their
teoremer i denne delen: 5
theorem   riemannHypothesis
theorem   riemannZeta_eq_zero_re
theorem   LFunction_ne_zero_of_half_lt_re
theorem   LFunction_eq_zero_re
theorem   LFunction_eq_zero_re_of_isPrimitive
#### p. 157
### Main results
The conclusion has two halves. The de Bruijn criterion solves machine trust: the computer made no logic error. It leaves epistemic trust open: whether we actually understand what was proved, and why. The book gives a machine-checked statement, two kernels and a list of axioms. The last question belongs to the reader: are these the right five statements, and do we understand the argument?
#### p. 158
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
#### p. 159
### Dependencies on earlier chapters
All earlier parts, and the literature on proof-assistant kernels and on what a proof really is. Verification is meaningless without the proof it checks.
importer fra denne delen: 2 moduler
Main:1
Statements:1
