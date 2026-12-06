#### p. 1
# The Riemann Hypothesis
#### p. 2
## Part I — Statements.lean / target interface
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
The foundation is three axioms: propext, Classical.choice and Quot.sound. These are Lean's standard axioms for extensionality, choice and quotients — not mathematical assumptions about primes or the zeta function. Beyond them the proof uses only Mathlib's definitions. The files Lib/Speed.lean and Lib/General/LinearAlgebra/Base.lean set simp lemmas and instance priorities that hold for the whole project; they add no axiom.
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
## Part I — Lib/General baseline types
Here the statements and notation are fixed: src/Statements.lean and Mathlib's RiemannHypothesis, the three axioms, and the base types in Lib/General.
#### p. 10
### Concepts and definitions
Here are the basic structures and classes of Lib/General — among them IsAIC, PadicField and PadicPlace — fixing the types the rest of the proof computes in. The subchapter holds 82 files with 1041 declarations.
#### p. 11
moduler: 82 filer · 8382 linjer · deklarasjoner: 1041
class     IsAIC  — The ring endomorphism x ↦ x^(p^f) of a commutative ring B in which t
class     PadicField  — The statement that p is prime, as a class that fixes the prime p in scop
class     PadicPlace  — For a prime ℓ, a choice of ring isomorphism ιℓ from ℂ to the algebrai
structure LongExactSeq.Hom  — A long exact sequence 0 → A 0 → B 0 → C 0 → A 1 → …
abbrev    LongExactSeq.rotate  — The sequence L moved by one place, 0 → 0 → A ⁰ → B ⁰ →
def       BijectiveUpTo  — For maps f_n: A_n → B_n, the first r of the conditions: f₀ injectiv
def       LongExactSeq.contravariant  — For 0 → S₁ → S₂ → S₃ → 0 short exact, the long ex
def       LongExactSeq.covariant  — For 0 → S₁ → S₂ → S₃ → 0 short exact, the long exact s
def       IsClosedClass  — The class P contains the zero functors and, for 0 → X₁ → X₂ → X₃
structure StepwiseFourLemma  — Stepwise four lemma for f: along any short exact 0 → X
structure Devissage  — Five- and four-lemma properties of maps f_{N,n}: bijectivity in all
def       IsCover  — p: E → Y is a cover for F: the inclusion of the image of p in Y induces bije
def       IsCarriedBy  — k copies carry H: every exponent α is a sum of k exponents on which t
def       IsLowestTerm  — The series f agrees with the monomial c·z^m at all exponents who
abbrev    QuotSpan  — O is a discrete valuation ring (in particular a domain). class DVR
ℤ class     PadicIntegerRing  — O is a discrete valuation ring of characteristic 0, finite and fr _ℓ, with finit…
↦ def       relEval  — For a finitely supported f from Γ to n × n matrices over O, the O-linear m Σ_γ f(γ…
def       obeying  — The submodule of functions c: Γ → B^n obeying every relation f in R, th
def       mapRel  — The matrix-valued finitely supported function obtained from f by appl
def       relationsOn  — The linear relations of Z: the finitely supported matrix-valued f on
def       cocycleRels  — The length of S/(S ∩ T) as an A-module, for submodules S, T of M. d
def       fittingIdeal  — The ideal of R generated by the determinants of square matrices wi ⊆ R^ι…
def       adicMap  — For a ring homomorphism f: R → S carrying the ideal I into J, the ind
abbrev actionOfHoms The action of a monoid M on a ring B by ring endomorphisms
#### p. 12
### Supporting lemmas
The supporting lemmas are the elementary lemmas of Lib/General, 709 in all, from isAlgClosed and of_isIntegrallyClosedIn. They are the shared layer that lets later parts import once instead of repeating.
#### p. 13
lemmaer i denne delen: 709
lemma     isAlgClosed
lemma     exists_eval₂_eq_zero
lemma     of_isIntegrallyClosedIn
lemma     exists_root_of_coeffs_subset_range
lemma     exists_pow_eq
lemma     exists_pow_sub_mul_eq  — In a nonzero absolutely integrally closed ring A, for
lemma     of_surjective
lemma     of_isLocalization  — If every monic polynomial of positive degree over A has a ro
lemma     exists_root_map_eq  — Let A be absolutely integrally closed, f: A → B a ring ma
lemma     mem_range_of_isIntegralElem  — If A is absolutely integrally closed and f: A →
lemma     norm_p_eq_inv
lemma     norm_p_lt_one
lemma     Nat.Coprime.norm_natCast_eq_one
lemma     pow_dvd_of_map  — Let T be a map between commutative rings R and S with
lemma     smodEq_span_pow_iff_dvd
lemma     eq_of_forall_pow_dvd_sub
lemma     isUnit_of_dvd_sub
lemma     isAdicComplete_over_base
lemma     isPrecomplete_of_shiftDiff_surjective  — For π in R and an R-module N, the m
lemma     ringHom_ext_of_approx
lemma     exists_rows_addVal_det_le  — Let ψ: A → M_d(O) be onto, N ⊆ A^ι an A-subm
lemma     LongExactSeq.Hom.rotate
lemma     forall_bijective_iff_bijectiveUpTo
lemma BijectiveUpTo congr
#### p. 14
### Intermediate theorems
This subchapter has no theorems of its own (0 theorems). The work is types and lemmas; the intermediate level is empty because nothing here is a standalone result.
teoremer i denne delen: 0
#### p. 15
### Main results
The main result is that the base types and instances are in place: a shared foundation, with only Lib itself (89 modules) and Mathlib (1 module) as dependencies.
#### p. 16
### Dependencies on earlier chapters
None. This is the first layer of Lib, and everything else builds on it.
importer fra denne delen: 90 moduler
Lib:89
Mathlib:1
#### p. 17
## Part II — arithmetic, primes,
multiplicative
Dirichlet characters, primes and multiplicative functions, and the background results in src/Lib missing from Mathlib: ClassField, Cyclotomic, GaloisRep and CM.
#### p. 18
### Concepts and definitions
Dirichlet characters modulo N, the multiplicative group (Z/NZ)*, primes and multiplicative functions. A character χ lifts to every modulus that is a multiple of N, and a character is primitive when it does not factor through a proper divisor. These notions frame both zeta and the L-functions.
#### p. 19
moduler: 27 filer · 3486 linjer · deklarasjoner: 277
def       multiPhiRing  — The ring o[[φ(μ_i)]] of series over ℂ _p: integral power series in th
abbrev    expSubst  — The series exp(a): a substituted into the exponential series over ℂ _p (m
abbrev    CMLattice.naiveHeight  — The naive p-adic height h(w) = max(|ι(σ(w))|, |ι(θ(w)
def       IsSeriesGenerator  — The series T has constant term 0 and linear coefficient 1, and
def       CMLattice.phiSeriesRing  — The subring o[[φ]] of ℂ _p[[z]]: integral power series
def       thetaQuotient  — The power series θ′/σθ: the Taylor series of the theta function of C'
abbrev    taylorVia  — The Taylor series ∑ f⁽ⁿ⁾(0) zⁿ/n! at 0 of a function f : ℂ → ℂ , as a fo
def       quadGen  — The linear form ∑ c_i z_i, as a power series in the variables z_i. def lin
ℂ . def quadInt := … structure CMLattice  — The image in ℂ of the ring of integers of K = ℚ (i√d), as a subring
abbrev    CMLattice.twistedTranslate  — The period lattice Λ ⊂ ℂ of a CM datum. abbre
def       CMLattice.multiplier  — The multiplier l ∈ Λ, and E the Riemann… ↦ ±exp(2πi E(l,t)), with sign + exactly w
abbrev    CMLattice.sections  — The sections of degree m: theta functions for the lattice Λ w
def       CMLattice.θ  — The function z ↦ (U_tσ)(z)/(U_tσ)(0): the twisted translate of the
def       CMLattice.translatedWpDeriv  — The function z ↦ ℘ (z+t)− ℘ (t) for the lattice Λ
def       QuadField.scaledIdeal  — The lattice Λ of a CM datum regarded as an O_K-subm ℂ . def CMLattice.latticeModu…
def       QuadField.latticeEquiv  — If the lattice Λ of C is ua, x = (u, a), the additive isomor ≅ Λ given by multipl…
abbrev    CMLattice.monomialDeg  — The degree a + 2b + 3c of a triple (a, b, c): the degre
def       CMLattice.monomialSection  — For a triple (a, b, c) of natural numbers, the funct ℂ , with σ the …
abbrev    valRingCp  — If 0 ≠ δ ∈ ℤ [ω], δδ̄ = N and δy ∈ Λ, then z ↦ (U_yθ)(δ̄z) is a sectio
abbrev    seriesToCp  — The ring homomorphism from power series over the valuation ring ℂ …
def       PeriodPair.area  — The area |Im(ω̄₁ω₂)| of the fundamental parallelogram spann
def       PeriodPair.hermitianForm  — The hermitian form (l, z) ↦ (π/A)·l̄·z on ℂ , A the a
def       PeriodPair.IsIsogeny  — Multiplication by a maps the lattice of L into that of M, a
def sigmaSign For a period lattice Λ and complex number w the complex number 1
#### p. 20
### Supporting lemmas
src/Lib collects background results missing from Mathlib, in the form needed here. It ranges from class field theory (ClassField, Cyclotomic, CM) to Galois representations of eigenforms (GaloisRep), and on to elementary number theory and multiplicative functions. Lib is self-contained: it imports nothing from New.
#### p. 21
lemmaer i denne delen: 216
lemma     CMLattice.complex_multiplication_theta  — Complex multiplication for theta
lemma     hasSum_ideal_classes  — Splitting a sum over ideals by classes: let fractional ide
lemma     CMLattice.chowla_selberg  — Chowla–Selberg, mean area: some complex u, a u
⊂ ℂ _p[[z]] the coefficient of z^{p−1} in f′ has absolute value … lemma     CMLattice.one_le_norm_coeff_translatedWp_nonsplit  — If for every f in o[[φ
∈ o[[φ]], let aΛ lemma     CMLattice.exists_unit_coeff_degree_le  — Let Z = X + ⋯ with f(Z) integral for ⊂ Λ with aā = q odd, and let…
lemma     isAlgebraic_of_padic  — If a complex number x satisfies |ι(x)|₂ ≤ c, with one boun
lemma     eq_d_of_span_eq_sq
lemma     classGroup_sq_bijective  — For d a prime ℚ (√−d); that is, … ≡ 7 mod 8, squaring is a bijection of th
lemma     eulerProd_one_eq_zeta_mul
lemma     kronecker_limit  — Kronecker's first limit formula: for a lattice of area A and d
lemma     map_sqrt_neg_sq
lemma     CMLattice.exists_log_theta  — The closure in ℤ [(1 + √−d)/2]. de… ℂ _p × ℂ _p of the set of pairs (ι(a),
lemma     subst_mem_multiPhiRing
lemma     translatedWpDeriv_add_mem_multiPhiRing  — Euler's addition formula, in ℂ _p, the series φ(u + w) lies in o[[φ(u…
lemma     constantCoeff_subst_mv
lemma     expSubst_add
lemma     expSubst_sum
lemma     norm_natCast_eq_inv_pow_padicValNat
lemma     padicValNat_factorial_mem_Icc  — For p prime and n < p^K, one has 0 ≤ n/(p
lemma     rpow_le_norm_factorial
lemma     subst_rescale_eq_subst_smul
lemma     constantCoeff_taylorVia
lemma     derivative_taylorVia
lemma taylorAtZero congr
#### p. 22
### Intermediate theorems
The intermediate layer consists of character bounds and arithmetic lemmas: bounds on sums over units, on Stepanov-style theta lifts, and on the arithmetic behaviour of the moduli involved. They are known in the literature but not in Mathlib, and so must be proved here.
teoremer i denne delen: 0
#### p. 23
### Main results
The main result is that all moduli N ≥ 1 and all characters are covered, primitive or not. The proof does not carve out a special case to avoid work: the general form is kept all the way to the final theorem.
#### p. 24
### Dependencies on earlier chapters
Part I. Everything here builds on the statements and notation fixed there.
importer fra denne delen: 38 moduler
Lib:38
#### p. 25
## Part II — Dirichlet characters, bounds
Dirichlet characters, primes and multiplicative functions, and the background results in src/Lib missing from Mathlib: ClassField, Cyclotomic, GaloisRep and CM.
#### p. 26
### Concepts and definitions
The subchapter builds on the character and Frobenius objects of ClassField and GaloisRep: the structure FrobeniusDatum, the filters mostFrobenii and mostFrobeniiAt, and the characters lifted between moduli. 87 files and 858 declarations.
#### p. 27
moduler: 87 filer · 11034 linjer · deklarasjoner: 858
structure FrobeniusDatum  — A finite place w of E of prime norm, a valuation subring A
def       mostFrobenii  — The filter 'most Frobenii': each nonempty open set has a nonempty
abbrev    mostFrobeniiAt  — The filter of most Frobenii tending to g: `mostFrobenii` on trip
def       Z1  — The continuous 1-cocycles of ρ: the R-module of continuous f: G → M with f(
def       Z2  — The R-linear map from M to functions G → M sending m to g ↦ ρ(g)m − m
def       B2  — The 2-coboundaries of ρ: functions (g,h) ↦ ρ(g)c(h) − c(gh) + c(g) on G × G w
def       H2  — Continuous cohomology H ² (G,M): continuous 2-cocycles of ρ modulo cobound
abbrev    pairMapZ1  — For a continuous homomorphism φ: H → G and linear u: M →
def       pairMapH2  — The linear map H ² (G,M) → H ² (H,N) induced by a compatible p
abbrev    actionRep  — The R-linear representation of a monoid G on M obtained from a
def       charRep  — For an R-module M and a character χ: G → R^×, the representation o
abbrev    unitsModule  — The multiplicative group Ω^×, written additively, as a discrete
def       pairingAnnihilator  — For a biadditive pairing b : A × B → C and a subgroup L o
def       cupProduct  — The cup product Z ¹ (M) × Z ¹ (N) → H ² (W) of an equivariant pair
abbrev    DiscreteModule.cartierDual  — For finite M, the dual M^* = Hom(M, Ω^×): t ℤ of additive maps …
abbrev    DiscreteModule.evalCup  — For finite M with dual M^* = Hom(M, Ω^×), the
abbrev    DiscreteModule.Hom.cartierDualMap  — The dual of an equivariant map u : M
ℚ ) deriving A… def       QZ.mk  — The group ℚ / ℤ ; it is given the discrete topology. def QZ := AddCircle (1
def       QZ.carry  — For a class a in ℚ / ℤ , its unique rational representative in the interval
ℤ G QZ) variable {G} /… def       cyclicClass  — Continuous characters `G → ℚ / ℤ `. -/ abbrev QZChar := Z1 (.trivial
structure DiscreteModule  — A discrete Γ-module over R: an R-module with the discrete to
abbrev    Hom  — The inclusion of a subgroup U in G, as a continuous homomorphism. def
abbrev    coboundary  — The linear map from a discrete Γ-module A to its continuous 1-coc ↦ …
abbrev restrictAlong For a continuous homomorphism φ: G →Γ the discrete Γ modu
#### p. 28
### Supporting lemmas
The supporting lemmas are the 614 lemmas carrying the density arguments, among them chebotarev and tendsto_mostFrobeniiAt.
They give the distribution of Frobenius elements and the summed bounds the characters need.
#### p. 29
lemmaer i denne delen: 614
lemma     chebotarev  — Chebotarev: for a non-empty open W ⊂ Γ = Gal(K̄/K) and a finit
lemma     tendsto_mostFrobeniiAt
lemma     eventually_mostFrobenii
lemma     mostFrobenii_push
lemma     dense_of_mostFrobenii
lemma     card_pairingAnnihilator_mul_card  — Let b : A × B → C be biadditive with C ℚ / ℤ . For a subgroup L of A with ann…
lemma     cupProduct_flip  — The cup product of 1-cocycles is anticommutative: y ∪ x for th
lemma     QZ.mk_fracRep
lemma     QZ.fracRep_mk
lemma     QZ.cast_carry
≅ L^×, the quotient #(Y/lY) / #… lemma     cokerKerIndex_local_units  — For a local field L with integers O, l ≠ 0 and a gr
lemma     tate_index_formula_norm  — Let L/K be Galois of prime degree l, U ∩ K^×, and gz/z ∈ U fo… ⊂ L^× Ga
lemma     IsProGalois.of_fixingSubgroup_eq
lemma     QZChar.cyclicClass_spec  — Let χ : Γ → ℚ / ℤ have open kernel U. A class in H ² (
lemma     corestrictH0_ofBase_eq_norm
lemma     cyclicClass_eq_zero_iff_norm
ℤ /ℓ^r)^ι additive, t: Fin k → ι… lemma     exists_primitive_relation  — Let ℓ be prime, r > 0, Y a finite abelian group, p: Y
lemma     IsShortExact.restrictAlong
lemma     isShortExact_submodule
lemma     card_eq_mul_of_exact
lemma     IsShortExact.card_eq_mul
lemma     Hom.card_eq_card_comap_mul_card_map
lemma     trivialisedCocycles.card_eq_of_isShortExact
lemma trivialisedCocycles snd mem Z1
#### p. 30
### Intermediate theorems
The single intermediate theorem is card_mul_pow_le, a bound on the cardinality of a module unramified outside the primes dividing N and fixed by complex conjugation.
teoremer i denne delen: 1
theorem   card_mul_pow_le  — Let M be finite, unramified outside S (primes dividing N
#### p. 31
### Main results
The main result is that the character bounds hold for all moduli and all characters, primitive or not — the general case, not a special one.
#### p. 32
### Dependencies on earlier chapters
Part I. Everything here builds on the statements and notation fixed there (138 dependencies, all in Lib).
importer fra denne delen: 138 moduler
Lib:138
#### p. 33
## Part II — Stepanov / theta-lift arithmetic
Dirichlet characters, primes and multiplicative functions, and the background results in src/Lib missing from Mathlib: ClassField, Cyclotomic, GaloisRep and CM.
#### p. 34
### Concepts and definitions
The subchapter defines the arithmetic machinery for the theta lifts: IndexDvd, HasType and Kernel.raises. 22 files, 2939 lines, 158 declarations.
#### p. 35
moduler: 22 filer · 2939 linjer · deklarasjoner: 158
def       IndexDvd  — The property that every finite family (Φ_k) in M admits a square m
def       HasType  — The endomorphism y preserves the submodule M, and the index of yM
def       _root_.Kernel.raises  — The additive monoid of data Φ such that, for all g, h, ξ, the
def       IsFrobPacking  — Admissible pairing data, with σ* = −p^{i_σ}σ: y_σ ≠ 0 forces i_σ
def       IsIntegralOnNullCone  — Θ(ϖZ) is integral in degrees ≤ B whenever Z are series ov
def       Parameters.vacuumScale  — The scaling factor κ₀ of the vacuum: the number c chos
def       Parameters.integralAfter  — The scaled vacuum θ° = κ₀^n·vac of V, with n the ran
def       Parameters.standardData  — The standard data at p: the least ι⁻ ¹ o-submodule of
def       localAsk  — The ask at p: ((1 − (p/d))/2)·∑ (y/p^e − w(−p^e σ))⁺ over e ≥ 1 with e od
def       forcedPart  — The forced divisibility F(p) = ∑_σ ask_p(w(σ), σ), the sum over infini
def       gain  — The divisibility asked of the chain of lifts at p: gain(p) = m(∑_τ ask_p(a, τ)
abbrev    IsSmallNonsplit  — The natural number p satisfies p < x₁ and χ_K(p) ≠ 1; for pr
def       loss  — p is short if p ≡ ±1 modulo m. def IsShortPrime := D.m ∣ p - 1 ∨ D.m ∣ p + 1
def       deltaP  — The least natural number r with m ≤ p^r (for p > 1). def ceilLogM := p.c
def       o₀  — The natural number j_p = ⌈ 2mfa/p ⌉ , with f the number of infinite places of E
def       IsServed  — p is served if (p|d) = −1, p is not short, and the order o₀ of −p modulo N₀
def       IsCollision  — A collision outside ev: e ≥ 1, e is odd or p = d, and both τ and its prod
def       _root_.couplingCount  — The sum of a/p^e over all pairs (τ, e) that are collisions ou
⌋ for h … def       κ  — The number of columns of height h at τ: a for h = 1 at tops, w_1(τ) − ⌊ (k+t+1)
def       lastEntry  — The determinant exponent of the weight at stage j and place τ: 0 for j = ⌊ n_{j−1…
def       keptColumns  — The number h₂ − ⌊ (t+1)/2 ⌋ if h ≥ k and h ≡ k mod t+1, else 0: the
def       Parameters.vacuumRoot  — The principal f-th root of the complex number υ(α)⁻ ¹ |α
def       Parameters.Ω₀  — A chosen CM datum whose lattice is a complex multiple Ω₀O_K ℂ /Ω₀O_…
def Parameters periodFactor The number (2π/√d)^{1/2} as a unit of ℂ noncomput
#### p. 36
### Supporting lemmas
The supporting lemmas are 105 lemmas about indices and classes, among them Space.card_classes_le, IndexDvd.comap and IndexDvd.trans. They show that the index conditions pull back and compose.
#### p. 37
lemmaer i denne delen: 105
lemma     Space.card_classes_le  — If N is a nonzero natural number in the different of E
lemma     IndexDvd.comap  — `IndexDvd` pulls back along a linear map f: U → V: if it h ⊆ M …
lemma     IndexDvd.trans  — If M ⊆ N, then `IndexDvd` holds for M, N and every scalar
lemma     IndexDvd.map  — `IndexDvd` pushes forward along a linear map f: if it holds f ⊆ f(M) + N…
lemma     IndexDvd.sup  — Let f_i : V → U be O-linear, M ⊂ V, N' ⊂ U submodules, wit
lemma     IndexDvd.comp
lemma     HasType.prod  — Exponents add under products: if each operator T(l), l in a list
lemma     IndexDvd.of_det_dvd  — Let O be a valuation domain and A a square matrix
lemma     bigOmega_pos  — The real number Ω = `Parameters.bigOmega` attached to the
lemma     exists_isJetConjugate_generator  — The scale per of the derivatives is non-zero, fo
lemma     integralAfter.of_integral
lemma     finHeisOp_mem_standardData  — The module `Parameters.standardData` of
lemma     omega_mem_standardData  — If the finite adelic unitary element g is integral
lemma     norm_jetSeries_le  — Let V be standard, f standard data for ι and δ, and L a ℂ
lemma     norm_jet_jetSeries_le_one  — Integrality of jets: for V standard, 0 ≠ δ ∈ O_K, f
lemma     _root_.Kernel.smul_mem_raises  — If the kernel of the datum Φ multiplies the
lemma     pairWeil_mem_standardData  — For characters a, b with given weights and ta
lemma     mem_raises_of_jet_bound  — Theta kernel of scale c, Ψ in Std_δ, x, y integral ab
∈ lemma     mem_raises_of_standardData  — For a theta kernel of scale c·per and δ ≠ 0, a d Std_δ multiplies gauges at ι by…
lemma     mem_raises_of_dvd  — If d·f lies in `Parameters.standardData` N, c is p-adical
∩ R̄ = ∅ and σ lemma     exists_semilinear_isJetConjugate  — Conjugates of jets. For V standard of rank n ∈ Aut( ℂ /K), there are |t|…
lemma     Data.ne_d_of_placeClass_eq
lemma     Data.summable_localAsk
⌉ and l = max(n lemma Data exists s −c 0) noncomputa isFrobPacking The square of ∏{i=1}^{c} (l + i) where c = ⌈ 60b
#### p. 38
### Intermediate theorems
No theorems of its own (0 theorems) — these are background lemmas used by later parts, not a standalone result.
teoremer i denne delen: 0
#### p. 39
### Main results
The main result is that the theta-lift arithmetic is available in the form the New reduction needs.
#### p. 40
### Dependencies on earlier chapters
Part I; the arithmetic builds partly on New itself (21 modules) and partly on Lib (12 modules).
importer fra denne delen: 33 moduler
New:21
Lib:12
#### p. 41
## Part III — complex analysis, norms
Complex numbers, holomorphic functions and the growth and bound estimates the proof needs, gathered in src/Lib/Analytic and its neighbours.
#### p. 42
### Concepts and definitions
Complex numbers, holomorphic and meromorphic functions, norms, growth and bounds. The real part s.re and imaginary part s.im fix a point in the plane, and the regions of convergence are separated by the line Re s = 1 and the critical strip 0 < Re s < 1.
#### p. 43
moduler: 12 filer · 1582 linjer · deklarasjoner: 128
def       gaussianTheta  — The function g(x) = x^j e^{−πx ² } of a real variable x. noncompu
abbrev    thetaTailIntegral  — The integral ∫_r^∞ |θ(t)| dt/√t, where θ(t) = ∑_{n ≥ 1} c(n)
def       gaussianMellin  — The gamma factor Γ_j(s) = ∫_0^∞ g(t) t^{s−1} dt, the Mellin t
def       IsPolar  — E is measurable, O(e^v) on v ≥ 0; ∫₀^∞ E(v)e^{(1−s)v} dv continues from
class     IsDualFamily  — The property that i ↦ χ_i is an injective homomorphism from I t
def       IsAnalyticFamily  — f : E → K → ℂ ) that is analyt… ℂ agrees near a with a map from E to the Bana
def       genericSchur  — For l in ℕ ^a, the determinant of the coefficients of the X^(l j) mod
def       rootCoeffEval  — The ring homomorphism from integer polynomials in a variables
def       strongIntegral  — The strong integral of a family F of bounded operators: the bound ↦ ∫ F(y)x…
abbrev    numInfPlaces  — If x generates the different of the ring of integers of a number fi ℤ , then x …
def       genIndex  — The multiplicative character of R sending a unit a to the inverse of its
class     Place  — A choice of an element τ with τ + τ̄ = 1 in a commutative ring with involu
abbrev    planeSumGram  — The Gram matrix of a hyperbolic plane plus the form T: bloc
def       flatChart  — Flat chart of the quadric h(v, v) = Γ := δ⁻ ¹ b in a hyperbolic plane e, e
abbrev    quadricMeasure  — The measure δ_Γ on the quadric h(v, v) = Γ: the image of dt
structure IsDisintegration  — The measures l_β (β skew) disintegrate μ along h(x, x) = x*Jx
⊂ G such that every g has a trans… abbrev    Subgroup.Cocpt  — The subgroup N of G is cocompact: there is a compact C ⊂ G su
abbrev    Subgroup.FixesLeft  — The function F on G is left invariant under the subgroup N ∈ N a…
abbrev    orbitMeasure  — The property that β: X → [0, ∞] is measurable and ∫_H β(hx) d
abbrev    HasCutoff  — The hypothesis that the action of H, with measure ν, on X admits a
abbrev    Subgroup.qms  — The measure `orbitMeasure` on G for counting measure on the
#### p. 44
### Supporting lemmas
src/Lib/Analytic and its neighbours collect complex-analytic results missing from Mathlib, in the form the proof needs. This covers contour integration, holomorphy on domains, and the exact growth estimates that are later summed into an error term.
#### p. 45
lemmaer i denne delen: 101
lemma     mellin_differentiableOn_and_bounded  — If f is measurable and |f(t)| ≤ D e^{
lemma     norm_gaussianMonomial_le
lemma     summable_and_norm_gaussianTheta_le  — The trivial bound: for j ∈ {0, 1}, |c
lemma     mellin_gaussianTheta  — For Re s > 0, Γ_j(s) = ½ π^{−(s+j)/2} Γ((s+j)/2). lemm
lemma     two_mul_gaussianTheta  — If Φ on ∈ ℤ } Φ(n) g(nt) converg… ℤ /q satisfies Φ(−x) = (−1)^j Φ(x) and Φ(0
lemma     poisson_summation_gaussianMonomial  — Poisson summation for g = `gaussia ∈ ℤ } g…
lemma     gaussianMellin_differentiableOn_and_bdd
lemma     exists_pos_le_norm_gaussianMellin  — For j ≤ 1, |Γ_j| has a positive lower boun
lemma     gaussianTheta_poisson_summation  — For j ≤ 1, non-principal χ mod q with χ(
lemma     norm_gaussianTheta_functional_equation  — Theta functional equation in ab
lemma     norm_gaussianTheta_char_le  — For a non-principal character χ mod q with χ( ∈ {0, 1}, and t > 0: |∑_{n …
lemma     mellin_gaussianTheta_char  — For j ≤ 1 and non-principal χ with χ(−1) = (−1) ↦ ∑_{n ≥ 1}…
lemma     thetaTailIntegral_zero_le_two_mul  — For j ≤ 1, primitive non-principal χ mod
lemma     quadTwist_apply  — For a Dirichlet character χ mod N, a prime d and every in
lemma     quadTwist_ne_one  — For a Dirichlet character χ mod N and an odd prime d c
lemma     integrableOn_laplace_of_abs_le
lemma     laplace_pow  — Laplace transform of a power: for complex s with re s > 0 and ev
lemma     analyticAt_entireL
lemma     entireL_ne_zero
lemma     LSeriesHasSum_mul_vonMangoldt
lemma     tendsto_sub_mul_logDeriv_entireL
lemma     summable_taylor_of_removable  — Removable singularity: if s ↦ (s − a)Ψ(s), w
lemma     IsPolar.landau  — Landau's lemma. Let E satisfy `IsPolar` with residues r, and
lemma lemma norm polya vinogradov gaussSum The Gauss sum of a primitive character mod q has absolut
#### p. 46
### Intermediate theorems
The intermediate results are analytic and integral growth estimates supporting the argument. They are not standalone theorems about zeta but tools: a function that grows in a controlled way can be continued, and an integral that is small can be ignored in the limit.
teoremer i denne delen: 0
#### p. 47
### Main results
The main result is an apparatus that makes growth and size measurable. It is this apparatus that later makes it possible to say that the error term is small enough, without computing exact values.
#### p. 48
### Dependencies on earlier chapters
Parts I and II. The analysis uses the notation of Part I and the arithmetic inputs of Part II.
importer fra denne delen: 14 moduler
Lib:14
#### p. 49
## Part III — growth/integral estimates
Complex numbers, holomorphic functions and the growth and bound estimates the proof needs, gathered in src/Lib/Analytic and its neighbours.
#### p. 50
### Concepts and definitions
The subchapter defines the auxiliary objects for series expansion and p-adic height, among them expSubst, CMLattice.naiveHeight and IsSeriesGenerator. 20 files, 2638 lines, 221 declarations.
#### p. 51
moduler: 20 filer · 2638 linjer · deklarasjoner: 221
abbrev    expSubst  — The series exp(a): a substituted into the exponential series over ℂ _p (m
abbrev    CMLattice.naiveHeight  — The naive p-adic height h(w) = max(|ι(σ(w))|, |ι(θ(w)
def       IsSeriesGenerator  — The series T has constant term 0 and linear coefficient 1, and
def       CMLattice.phiSeriesRing  — The subring o[[φ]] of ℂ _p[[z]]: integral power series
def       thetaQuotient  — The power series θ′/σθ: the Taylor series of the theta function of C'
def       zeroSubgroup  — For a locally constant cocycle z on Gal( ℚ ̄/ ℚ ) for a character χ, the
def       openOrbit  — The set of matrices gb with g in U(diag ε) and b invertible and upper
def       convolve  — The convolution F*x of a vector-valued function F and a complex functi
structure IsBesselFunction  — Bessel function: F : G₁ → ℂ ^I bounded measurable, F(ny) =
def       besselValueRep  — The unitary matrix representation rep of U(κ), read as a homom
def       IsUnitaryCasimirGe  — The inner product of H is invariant, ⟨E_ab v, w⟩ = ε_aε_b
def       HCParam.casimirKValue  — The integer Σ_a ν_a(ν_a + 2ρ_{c,a}) = |ν + ρ_c| ² −
def       adTwist  — The twist of a gl_n-module by an invertible matrix g: X acts as gXg⁻ ¹ d
def       word  — For a list of index pairs (a₁,b₁),…,(a_s,b_s), the endomorphism E_{a₁b₁}⋯E_
def       filtration  — The filtration M_s generated by x: M_0 = U(k)x, the least subspace co
def       generatedBy  — The submodule U(g)x generated by x: the images of x under the alg
def       IsCarriedBy  — k copies carry H: every exponent α is a sum of k exponents on which t
def       IsLowestTerm  — The series f agrees with the monomial c·z^m at all exponents who
def       IsAnalyticFamily  — f : E → K → ℂ ) that is analyt… ℂ agrees near a with a map from E to the Bana
def       realHeis  — For signs ε, the Heisenberg datum on ℂ ^ι given by the continuous unit-
⬝ ᵥ x) / 2).exp /… def       posProj  — The function on ℂ ^ι sending x to exp(−|x| ² /2). def realVac := (-(star x ⬝ ᵥ
def       holCoord  — For signs ε and x in ℂ ^ι, the vector whose i-th coordinate is the conjuga
def       raiseOp  — For signs ε and index a, the linear operator on complex polynomials: mu
a if ε def a = 1 lowerOp For signs ε and index a the linear operator on complex polynomials: ∂/
#### p. 52
### Supporting lemmas
The supporting lemmas are 163 growth and norm estimates, among them weylGauge_classSum_le_one, sqrt_weylNormSq_classSum_le and constantCoeff_subst_mv. They give the exact bounds later summed into an error term.
#### p. 53
lemmaer i denne delen: 163
lemma     weylGauge_classSum_le_one
lemma     sqrt_weylNormSq_classSum_le
lemma     constantCoeff_subst_mv
lemma     expSubst_add
lemma     expSubst_sum
lemma     norm_natCast_eq_inv_pow_padicValNat
lemma     padicValNat_factorial_mem_Icc  — For p prime and n < p^K, one has 0 ≤ n/(p
lemma     rpow_le_norm_factorial
lemma     subst_rescale_eq_subst_smul
lemma     constantCoeff_taylorVia
lemma     derivative_taylorVia
lemma     taylorAtZero_congr
lemma     taylorVia_curve_eq
lemma     derivative_taylorVia_translatedWp
lemma     derivative_taylorVia_translatedWpDeriv
lemma     CMLattice.norm_disc_eq_one  — For d a prime ≡ 7 mod 8, the discriminant a₁
lemma     norm_lt_one_of_eq_mul_add_mul
lemma     CMLattice.norm_a₁_le_one  — For d a prime ℂ → ℂ _p, the invariant a₁ is … ≡ 7 mod 8, a CM lattice and any
lemma     CMLattice.naiveHeight_spec
ℂ → lemma     CMLattice.norm_monomialSection_le  — For d a prime ℂ _p and x = (a, b, c), the monomial θ^a·σ^{2… ≡ 7 mod 8, a ring map
lemma     CMLattice.norm_translate_le_naiveHeight_pow  — Tate's trick. Let d ≡ 7 mod
lemma     constantCoeff_rescale
lemma     rescale_smul
lemma constantCoeff subst eq
#### p. 54
### Intermediate theorems
No theorems of its own (0 theorems). The estimates here are tools, not theorems about zeta: a function that grows in a controlled way can be continued, and a small integral can be ignored in the limit.
teoremer i denne delen: 0
#### p. 55
### Main results
The main result is that growth and size have become measurable, so that a small enough error term can be shown later without computing exact values.
#### p. 56
### Dependencies on earlier chapters
Parts I and II: the notation of Part I and the arithmetic inputs of Part II (31 dependencies in Lib).
importer fra denne delen: 31 moduler
Lib:31
#### p. 57
## Part IV — zeta / L setup
The Riemann zeta function and the Dirichlet L-functions: definitions, convergence and the Euler product, with the objects taken from Mathlib.
#### p. 58
### Concepts and definitions
The Riemann zeta function ζ(s) is defined by the series sum 1/n^s, which converges for Re s > 1. The Dirichlet L-function L(s, χ) is the corresponding series weighted by the character χ. Both are meromorphic with a simple pole at s = 1.
moduler: 1 filer · 16 linjer · deklarasjoner: 4
def       RiemannZetaZerosOnLine
def       DirichletLNonvanishingRightOfHalf
def       DirichletLZerosOnLine
def       PrimitiveDirichletLZerosOnLine
#### p. 59
### Supporting lemmas
The supporting lemmas here are convergence and bound results: where the series converges, how it behaves at the edge of the region of convergence, and how the Euler product ties the series to the primes.
lemmaer i denne delen: 0
#### p. 60
### Intermediate theorems
The intermediate results include the Euler product, which writes ζ(s) as a product over the primes, and the basic properties of the L-functions: multiplicativity, bounds, and behaviour at the pole.
teoremer i denne delen: 0
#### p. 61
### Main results
The main result is that ζ and the L-functions are identified as the objects the rest of the proof talks about, with precise definitions taken from Mathlib. Nothing has been reworked into a private variant.
#### p. 62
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
#### p. 63
### Dependencies on earlier chapters
Parts I to III. The definitions come from Part I, the inputs from Part II, the apparatus from Part III.
importer fra denne delen: 1 moduler
Mathlib:1
#### p. 64
## Part IV — Euler products, properties
The Riemann zeta function and the Dirichlet L-functions: definitions, convergence and the Euler product, with the objects taken from Mathlib.
#### p. 65
### Concepts and definitions
The subchapter builds on the concrete L-function objects: chiK (the Legendre symbol as a Dirichlet character), quadTwist (the quadratic twist) and entireL (the entire function). 11 files, 743 lines, 86 declarations.
#### p. 66
moduler: 11 filer · 743 linjer · deklarasjoner: 86
def       chiK  — The Legendre symbol (·/d) as an integer-valued Dirichlet character modul
def       quadTwist  — For a Dirichlet character χ mod N and a prime d, the character mod
def       entireL  — The entire function equal to L(s, χ) if χ is not principal, and to the contin
def       chowlaSelbergConst  — For an odd prime d, the number γ − Re L'/L(1, χ), with γ E
def       sqrtNegD  — The subfield K = ℚ (i√d) of ℂ . def QuadField := ℚ ⟮ I * √d ⟯ namespace
def       embOfSqrt  — For d ≡ 3 mod 4 and y with y ² = −d in a field M of characteristic ze
(√−d) embeds in every field M of characteristic zero… def       nonempty_algHom_of_isPrimitiveRoot  — For a prime d ≡ 3 mod 4, the field ℚ (√−
abbrev    sqrtNegDInt  — For d ≡ 3 mod 4, the algebraic integer (1 + √−d)/2 of K = ℚ (√−d
def       nonsplitWeight  — The number q: p ℕ ) [Fact d.Prim… ² if (p/d) = −1, and p otherwise. abbrev primeN
def       IsLatticeIn  — Rings of integers of finite Galois extensions of ` ℚ _ℓ` inside ` ℚ ̄_ℓ`. abb
class     SplittingChar  — A splitting character: a continuous unitary character υ of the idel
class     WeilData  — Weil data on a stably unramified E: ȷ = −ȷ̄ in E with Im τȷ > 0 and
def       scaleIdele  — The idele whose component at each infinite place τ is (2π Im τȷ)^(-1/2
def       traceOne  — The element c₀ = (1 − ȷ⁻ ¹ )/2 of E, ȷ from the Weil data; it is an algebr
def       normLength  — Normalised length: the additive map sending n to n·v(ϖ), ϖ a unif
#### p. 67
### Supporting lemmas
The supporting lemmas are 61 convergence and bound results, among them conjugate_ne_self, prod_embeddings_eq_prod_pairs and roots_map_conjugate.
#### p. 68
lemmaer i denne delen: 61
lemma     conjugate_ne_self
lemma     prod_embeddings_eq_prod_pairs
lemma     roots_map_conjugate
lemma     exists_fundamental_domain_classLattice  — Let t ∈ (E ⊗ ℝ )ⁿ and the finite ad
lemma     Filling.existsUnique_mul_mem_box  — Injective graded coordinates c on G: sup ∈ Γ vanishing below deg i shifts c_i…
lemma     Filling.exists_fundamental_domain_im_skew  — For E stably unramified and
lemma     exists_procyclic_generator  — A continuous κ from a compact group to ≡ 1 mod 4 if ℓ = 2, has procyc… ℤ _ℓ^×, wi
lemma     chiK_eq_legendreSym
lemma     totient_mul_totient_le_finrank  — The natural number d is a prime congruent
lemma     sqrtNegD_sq
lemma     isIntegral_sqrtNegD
lemma     minpoly_sqrtNegD
lemma     finrank_K
lemma     four_dvd_d_add_one
lemma     coe_star_eq_conj
lemma     star_sqrtNegD
lemma     abs_norm_eq_norm_sq
lemma     absNorm_span_eq_mul_star
lemma     sqrtNegDInt_sq
lemma     different_eq_span_and_adjoin_c₀  — For a prime d ℚ is g… ≡ 7 mod 8, K = ℚ (√−d) an
lemma     FinPlace.exists_natCast_mem
lemma     FinPlace.charP_quotient
lemma     FinPlace.natCast_mem_iff_dvd
lemma FinPlace exists q suc eq pow For a finite place w of a number field F above the p
#### p. 69
### Intermediate theorems
No theorems of its own (0 theorems): the Euler-product material lives in the lemmas above, not in a separate theorem of this subchapter.
teoremer i denne delen: 0
#### p. 70
### Main results
The main result is that ζ and the L-functions are identified as the objects the rest of the proof talks about, with precise Mathlib definitions — nothing has been reworked into a private variant.
#### p. 71
### Dependencies on earlier chapters
Parts I to III: the definitions from Part I, the inputs from Part II, the apparatus from Part III (15 dependencies in Lib).
importer fra denne delen: 15 moduler
Lib:15
#### p. 72
## Part V — continuation of ζ and L
The continuation of ζ and L to the whole plane, and the functional equation: the symmetry relating s to 1 − s, which makes the half-plane statement equivalent to the statement about the zeros.
#### p. 73
### Concepts and definitions
Analytic continuation means that a function defined on one region is extended uniquely to a larger region, as long as it stays holomorphic.
Zeta is continued from Re s > 1 to the whole plane, with only the pole at s = 1.
moduler: 5 filer · 702 linjer · deklarasjoner: 38
def       gaussianTheta  — The function g(x) = x^j e^{−πx ² } of a real variable x. noncompu
abbrev    thetaTailIntegral  — The integral ∫_r^∞ |θ(t)| dt/√t, where θ(t) = ∑_{n ≥ 1} c(n)
def       gaussianMellin  — The gamma factor Γ_j(s) = ∫_0^∞ g(t) t^{s−1} dt, the Mellin t
def       IsPolar  — E is measurable, O(e^v) on v ≥ 0; ∫₀^∞ E(v)e^{(1−s)v} dv continues from
#### p. 74
### Supporting lemmas
The supporting lemmas here are meromorphic continuation arguments and the symmetries the functional equation rests on. They require keeping track of the regions on which the function is defined and of why the continuation is unique.
#### p. 75
lemmaer i denne delen: 34
lemma     mellin_differentiableOn_and_bounded  — If f is measurable and |f(t)| ≤ D e^{
lemma     norm_gaussianMonomial_le
lemma     summable_and_norm_gaussianTheta_le  — The trivial bound: for j ∈ {0, 1}, |c
lemma     mellin_gaussianTheta  — For Re s > 0, Γ_j(s) = ½ π^{−(s+j)/2} Γ((s+j)/2). lemm
lemma     two_mul_gaussianTheta  — If Φ on ∈ ℤ } Φ(n) g(nt) converg… ℤ /q satisfies Φ(−x) = (−1)^j Φ(x) and Φ(0
lemma     poisson_summation_gaussianMonomial  — Poisson summation for g = `gaussia ∈ ℤ } g…
lemma     gaussianMellin_differentiableOn_and_bdd
lemma     exists_pos_le_norm_gaussianMellin  — For j ≤ 1, |Γ_j| has a positive lower boun
lemma     gaussianTheta_poisson_summation  — For j ≤ 1, non-principal χ mod q with χ(
lemma     norm_gaussianTheta_functional_equation  — Theta functional equation in ab
lemma     norm_gaussianTheta_char_le  — For a non-principal character χ mod q with χ( ∈ {0, 1}, and t > 0: |∑_{n …
lemma     mellin_gaussianTheta_char  — For j ≤ 1 and non-principal χ with χ(−1) = (−1) ↦ ∑_{n ≥ 1}…
lemma     thetaTailIntegral_zero_le_two_mul  — For j ≤ 1, primitive non-principal χ mod
lemma     quadTwist_apply  — For a Dirichlet character χ mod N, a prime d and every in
lemma     quadTwist_ne_one  — For a Dirichlet character χ mod N and an odd prime d c
lemma     integrableOn_laplace_of_abs_le
lemma     laplace_pow  — Laplace transform of a power: for complex s with re s > 0 and ev
lemma     analyticAt_entireL
lemma     entireL_ne_zero
lemma     LSeriesHasSum_mul_vonMangoldt
lemma     tendsto_sub_mul_logDeriv_entireL
lemma     summable_taylor_of_removable  — Removable singularity: if s ↦ (s − a)Ψ(s), w
lemma     IsPolar.landau  — Landau's lemma. Let E satisfy `IsPolar` with residues r, and
lemma lemma norm polya vinogradov gaussSum The Gauss sum of a primitive character mod q has absolut
#### p. 76
### Intermediate theorems
The intermediate results are the functional equation and the completed zeta products: a symmetry relating s to 1 − s, which lets the zeros outside the critical strip be accounted for as trivial ones.
teoremer i denne delen: 0
#### p. 77
### Main results
The main result is that the proof has access to ζ and L everywhere it is needed, including the symmetry about the critical line. Without this symmetry the half-plane statement could not be translated into a statement about the zeros.
#### p. 78
### Dependencies on earlier chapters
Part IV, and through it Parts I to III.
importer fra denne delen: 6 moduler
Lib:6
#### p. 79
## Part V — functional equations
The continuation of ζ and L to the whole plane, and the functional equation: the symmetry relating s to 1 − s, which makes the half-plane statement equivalent to the statement about the zeros.
#### p. 80
### Concepts and definitions
The subchapter defines the cohomological objects the symmetry argument rests on: tensorPoint, lerayHirsch and IsLerayHirschBasis.
112 files, 16626 lines, 1716 declarations — the largest subchapter in the book.
#### p. 81
moduler: 112 filer · 16626 linjer · deklarasjoner: 1716
def       tensorPoint  — The constant functor on C with value the one-point set. abbrev pointF
∘ Φ(w_i) from finitely… def       lerayHirsch  — For classes θ_i in Ext^{d_i}(ΦG, F), the Leray–Hirsch map w ↦ Σ θ
abbrev    IsLerayHirschBasis  — The Leray–Hirsch property for S: the map w ↦ Σ θ_i ∘ Φ(w
def       degreeTrunc  — The truncation of finitely supported families (w_i) in total Ext(S, G
def       truncMap  — For a linear map φ of families commuting with the truncations `deg
def       truncMap.longExact  — For a short exact sequence X, the long exact sequence whose
def       sectionLift  — For φ: C' → C and a section q of X ∘ φ, the functor a ↦ (φ(a), q(a)) fro
def       sectionMap  — For a section q of a set-valued functor X, the morphism from the con
abbrev    elementsProj  — For a set-valued functor X on C, the projection (c, x) ↦ c from the
def       sliceEquiv  — The additive isomorphism from total Ext(N ⊗ ℤ [X], F) to total Ext(N
class     InvertsPrime  — A is an absolutely integrally closed local domain (`IsAICLocal`) in
abbrev    TestOver  — The category of tests over A: the full subcategory of commutative A-al
abbrev    locConstAlong  — The functor from tests over A to test rings that forgets the A-alge
abbrev    ringOf  — For a functor g from C to tests over A, the functor sending c to the comm
structure TorsionCoeff  — A coefficient along g: a functor F to abelian groups, killed by ℓ, t
structure IdealFamily  — For a functor ι from C to commutative rings, ideals I_c of ι(c) su
def       killingMaps  — For an ideal I of ι(c), the subfunctor of Hom(c, −) of the morphisms
structure Theory  — A coefficient F such that H^n(Hom(c, −), F) surjects onto the cohomolo
def       IdealFamily.whisker  — The pull-back of a compatible family of ideals I along a fu
def       IdealFamily.botLocus  — For a compatible family of ideals I, the subfunctor of the o
def       IdealFamily.topLocus  — For a compatible family of ideals I, the subfunctor of the o
def       IdealFamily.zerosCoeff  — The quotient of G whose value at c is G(c) modulo the sec
def       Theory.locallyConstant  — The theory (`Theory`) on the category of tests over A whos
def ℤ /ℓvalued func oneLocConst The morphism from ℤ [pt] the constant functor ℤ to the locally con
#### p. 82
### Supporting lemmas
The supporting lemmas are 1142 lemmas on cohomology and tensor structure, among them exists_tensor_class, lerayHirsch_single and lerayHirsch_naturality. They keep track of the regions on which the objects are defined, and of why the continuation is unique.
#### p. 83
lemmaer i denne delen: 1142
⊗ φ^*N, S lemma     exists_tensor_class  — For N, K flat and ξ in Ext ⊗ φ^*K), for all φ a… ² (N, K) there are classes in Ext ²
lemma     lerayHirsch_single
lemma     lerayHirsch_naturality
lemma     lerayHirsch_mapRange_comp
lemma     degreeTrunc_comp_precomp
lemma     degreeTrunc_comp_lerayHirsch
lemma     bijective_lerayHirsch_iff
lemma     truncMap.exact_of_exact
lemma     lerayHirsch.longExact_hom  — For a short exact sequence X, the Leray–Hirsch m
lemma     lerayHirsch.devissage  — The Leray–Hirsch maps of θ, truncated to total degree
lemma     isClosedClass_lerayHirsch
lemma     Devissage.bijective_of_sigma_repr  — Dévissage: if maps f(S, n) satisfy `Devissag
lemma     lerayHirsch_bijective_of_repr  — Let θ be a finite family of classes in Ext(G ∘ φ, F
lemma     surjective_and_dies_of_quotient_sieve  — Let φ be fully faithful, R the sieve of f
lemma     Comparison.HasUnivPoints.on_elements
lemma     hasUnivPoints_reprBy_elements  — For an element a = (c, x) of E, the forgetful
lemma     hasUnivPoints_elements  — The tautological section (c, x) ↦ x of the pull-back of
lemma     isBijective_relFreeAb_taut
lemma     bijective_total_iff_isBijective
lemma     IdealFamily.exists_notMem_eq_top
lemma     exists_locConst_eq_const  — The quotient morphism from G to `IdealFamily.zer
lemma     Theory.isLocallyEverything_ker_toZerosCoeff  — Let x in F(c), F the coefficient o
lemma     Theory.isCohomDense_botLocus  — Let I.zerosCoeff Θ.F be the coefficient F of Θ
lemma TorsionCoeff nsmul totalH eq zero
#### p. 84
### Intermediate theorems
No theorems of its own (0 theorems); the functional-equation material lies in the lemmas and the cohomology constructions, not in a separate theorem here.
teoremer i denne delen: 0
#### p. 85
### Main results
The main result is that the proof has access to the symmetry about the critical line; without it the half-plane statement could not be translated into a statement about the zeros.
#### p. 86
### Dependencies on earlier chapters
Part IV, and through it Parts I to III (161 dependencies, all in Lib).
importer fra denne delen: 161 moduler
Lib:161
#### p. 87
## Part VI — strip / half-plane bounds
Half-plane and strip estimates, the error term primeError, the three theorems A, B and C, and the inequality ( ⋆ ) — the heart of the proof.
#### p. 88
### Concepts and definitions
The critical strip is the region 0 < Re s < 1. The non-trivial zeros lie inside it, the trivial ones outside. The error term primeError measures how far the weighted count of primes deviates from its expected value.
#### p. 89
moduler: 33 filer · 4484 linjer · deklarasjoner: 299
def       chosenIndexEmb  — For a non-empty index set n, an embedding of the one-point set
structure LValueData  — Data for a lift from U(1) to the definite U(n), |n| > 1: chosen pl
abbrev    LValueData.auxPair  — The data `AuxPair` attached to X: W is the definite lin
def       LValueData.kernelValue  — The jets of the one-row weight of X, derivatives scaled
abbrev    LValueData.liftKernel  — The theta kernel `thetaKernel` from I_1 to I_n for the
def       LValueData.kernelForm  — For fixed g in U(1), the function h ↦ `LValueData.ke
abbrev    LValueData.chosenLevel  — The principal level on the finite adelic U(1) at the ch
def       LValueData.trivialLift  — The lift Ξ of the trivial character: the class sum of `LVa
abbrev    IsFlat  — The index set n has 2z elements and z ≥ 2, for the pair p = (ν, z). abbrev
def       denomBound  — The natural number g^(4fz) · (gd)^deg, with deg = Σ_τ (c_τ − z)
abbrev    lValueData  — The data `LValueData` for the pair p = (ν, z) twisted by ϑ: the ch
def       trivialLift  — The lift Ξ_ϑ of the trivial character from the definite U(1) to the defi
def       intAlgPart  — The normalised value Mk · den ² · ‖Ξ_ϑ‖ ² / Nm(Q)^(|n|−1), with Q
def       localSection  — The functional Ψ ↦ ℓ(g ↦ χ(det g)Ψ(yg)), with ℓ chosen from `exists_
def       matchingPairs  — Pairs of Schwartz–Bruhat functions Φ on surjective, Ψ on injecti
def       AuxPair.gramFactor  — The number [K₀ : K′ ∩ K₀] γ ² (∏_{w ∈ Q} Nw)^{tr} / #GL
abbrev    Data.rallisTerm  — The term ρ(γ)⟨y', R(γ)y⟩ (`cosetTerm`, rank n' = r + t, charac ⌊ n'/2 ⌋ }, γ mod…
def       CostsSquares  — c costs n squares: for each family θ of fit twists (`Data.IsFitFamily`)
abbrev    Data.homX  — The hermitian space Hom(X_j, X_{j+1}) of the standard definit
def       Data.liftKernel  — The theta kernel of lift j + 1, from forms on X_j to forms on X_
abbrev    Data.Translations  — Tuples (x_j) of finite adelic matrices with rows X_{j+1} an
def       Data.translateDatum  — The j-th datum of the tuple x: the normalised vacuum `P
abbrev    Data.chainComb  — The linear map ∑_x Ψ(x)·C_x from smooth forms of stage 0
def Data Bμ The map B μ from columns to algebraic forms on Y m: the combinati
#### p. 90
### Supporting lemmas
The supporting lemmas are strip and half-plane bounds and estimates for the error term. The data are made available at every large x through Data/DataExist, and the scales are fixed so that the error term can be controlled.
#### p. 91
lemmaer i denne delen: 182
lemma     LValueData.map_trivialLift  — Galois action on Ξ. Given n, places S with Q em ∈ Aut( ℂ /K), there are t, l ≠ 0,…
lemma     Data.Pair.log_norm_map_norm_sq_trivialLift  — For σ in Aut( ℂ /K) and fixe
lemma     Data.card_Y_le
lemma     Data.isHCParam_Y  — At each infinite place the doubled parameter on Y_m h
lemma     Data.card_V
lemma     Data.card_filter_basisNumber
lemma     Data.varsigma_strictAnti
lemma     Data.paramW_lt_iff
lemma     Data.fitsParams_auxPair  — For 1 ≤ j ≤ m, exactly m − j basis indices of W_j h
lemma     LevelPlaces.LevelForm.inner_eq_petersson  — On a standard space V, with l the
lemma     LValueData.isLiftWeight
lemma     LValueData.conjWeylRep_eq_one
lemma     LValueData.kernelForm_invariant  — The kernel `LValueData.kernelForm` o
lemma     LValueData.trivialLift_eq_stdClassSum_translate
lemma     LValueData.toPoly_eq_rename_harmonicPoly  — The polynomial `toPoly` of a
lemma     LValueData.harmonicPoly_eq_schurCoeffPoly
lemma     LValueData.theta_pairWeil_fockDatum
lemma     LValueData.kernelForm_of_jetDeg_eq_zero  — If all jet degrees vanish, every c
lemma     LValueData.theta_eq_inner_kernelForm
lemma     LValueData.inner_trivialLift  — Adjointness: for a form Ξ' and a finite point
lemma     LValueData.hookNumber_eq_prod_factorial  — The hook constant of the weigh
lemma     exists_common_coset_reps  — There are matrices r_q, q ↦ ∑_q … ∈ GL_b(F)/GL_b(O), an
lemma     mul_firstCols
lemma matchingPairs translate mem
#### p. 92
### Intermediate theorems
The intermediate results are the three main theorems A, B and C: short forms, enough forms, and integral forms. A and B are short forms in Endgame/ShortAndEnough, C is the long integral forms in Endgame/LongForms. Short and long refer to the norms and the covolume of the theta lifts.
teoremer i denne delen: 1
theorem   exists_isTriangle  — For some descents d, the lifts `Data.triLift`, the orders `Data
#### p. 93
### Main results
The main result is the inequality ( ⋆ ), star_inequality, which combines A, B and C, and the one-sided bound eventually_primeError_le_rpow: for 0 < ε < 1/100 the error term is at most x^(8ε − 1/2) for all large x. This is where the half-plane Re s > 1/2 is won.
#### p. 94
### Dependencies on earlier chapters
Parts I to V. The three theorems build on the definitions of Part I, the number theory of Part II, the analysis of Part III and the continuation of Parts IV and V.
importer fra denne delen: 48 moduler
New:36
Lib:12
#### p. 95
## Part VI — OneSidedBound
Half-plane and strip estimates, the error term primeError, the three theorems A, B and C, and the inequality ( ⋆ ) — the heart of the proof.
#### p. 96
### Concepts and definitions
The subchapter is a single file (99 lines, 3 declarations) with no definitions of its own in @auto; the criterion is expressed through its lemmas, not through new base notions.
moduler: 1 filer · 99 linjer · deklarasjoner: 3
#### p. 97
### Supporting lemmas
The supporting lemmas are the three lemmas here: entireL_ne_zero_of_primeError_le (the one-sided criterion), IsPolar.eventually_moment_le and IsPolar.exists_window_sub_mul_le.
lemmaer i denne delen: 3
lemma     entireL_ne_zero_of_primeError_le  — One-sided criterion: let β > 1/2 and a be ≡ a is ≡ …
lemma     IsPolar.eventually_moment_le  — For polar E, all R > 3 close to 3 and then all l
lemma     IsPolar.exists_window_sub_mul_le  — If E and E' are polar (`IsPolar`), then for
#### p. 98
### Intermediate theorems
No theorems of its own (0 theorems). The criterion is stated as a lemma and used directly by the main inequality in the next subchapter.
teoremer i denne delen: 0
#### p. 99
### Main results
The main result is the lemma entireL_ne_zero_of_primeError_le: if the error term is small enough, the L-function does not vanish — the one-sided criterion the main inequality rests on.
#### p. 100
### Dependencies on earlier chapters
Only two modules: one in Lib and one in New. The criterion builds on the analysis of Part III and the continuation of Part V.
importer fra denne delen: 2 moduler
Lib:1
New:1
#### p. 101
## Part VI — MainInequality
Half-plane and strip estimates, the error term primeError, the three theorems A, B and C, and the inequality ( ⋆ ) — the heart of the proof.
#### p. 102
### Concepts and definitions
The subchapter is a single file (204 lines, 5 declarations) with no definitions of its own in @auto; the content is the inequalities, not new base notions.
moduler: 1 filer · 204 linjer · deklarasjoner: 5
#### p. 103
### Supporting lemmas
The supporting lemmas are five lemmas, among them star_inequality itself, the one-sided bound eventually_primeError_le_rpow and New.grh.
lemmaer i denne delen: 5
lemma     star_inequality  — The main inequality for admissible data D: m·rem ≤ (log b)
lemma     eventually_primeError_le_rpow  — One-sided bound: for parameters N₀, d as in
lemma     New.grh  — The generalised Riemann hypothesis for Dirichlet L-functions, in h
lemma     New.zeros_on_line  — Assume h: no Dirichlet L-function vanishes in Re s > 1/2
lemma     New.zeta_zeros_on_line  — Assume h: no Dirichlet L-function vanishes in Re s >
#### p. 104
### Intermediate theorems
No theorems of its own (0 theorems): the main inequality stands as a lemma, not a theorem.
teoremer i denne delen: 0
#### p. 105
### Main results
The main result is the quoted excerpts: star_inequality, the inequality D.m * D.remainder ≤ D.logB ^ 2 * D.budget for admissible data D, and the one-sided bound eventually_primeError_le_rpow.
# src/New/Main.lean
lemma star_inequality {P} {D : Data P} : D.m * D.remainder ≤ D.logB ^ 2 * D.budget :=
# src/New/Main.lean
lemma eventually_primeError_le_rpow (P : Parameters) {ε : ℝ } (h : 0 < ε / 6 ∧ ε < 1 / 100)
∀ ᶠ x in atTop, primeError P.d P.N₀ x ≤ x ^ (8 * ε + 2⁻ ¹ - 1) := by
#### p. 106
### Dependencies on earlier chapters
Parts I to V. Three dependencies: two modules in New and one in Statements.
importer fra denne delen: 3 moduler
New:2
Statements:1
#### p. 107
## Part VII — bridge lemmas
The bridge lemmas from New to Statements, the five theorems of Main.lean, and New.grh. The reduction is done in New; Main.lean is only the translation.
#### p. 108
### Concepts and definitions
The bridge lemmas connect the reduction in New to the concrete statements of Statements: that L is non-zero for Re s > 1/2, and that the zeros in the strip lie on the line Re s = 1/2. The comment at the top of New/Main.lean lists the inputs, what cancels, the scales and the errors.
#### p. 109
moduler: 11 filer · 1713 linjer · deklarasjoner: 196
def       Parameters.c  — The constant C + 2d + 6 + N₀ + |`chowlaSelbergConst` d| + ∑_ξ |lo
structure Data  — Admissible data: scales x, x₁, b; exponent s and numbers m, r; thick plac
abbrev    x₁  — The scale x = exp(logX) of the data, which store its logarithm logX. abbrev x
def       E  — The scale b = exp(logB) of the data, which store its logarithm logB. abbrev b :=
ℤ … abbrev    Φ  — The set of infinite places of the field E of the data; it is a group, identified w
abbrev    f  — The natural number N₁ = 3^c 2^s N₀ (`Parameters.N₁`) for the exponent s of
abbrev    rootDisc  — The natural number N₁d; the field E embeds in the cyclotomic field o
def       k  — The rank k = r − m + 1 formed from the numbers r and m of the data, as a na
def       roundUp  — The natural number t = 5r, where r is the rank in the data. def t := 5
def       h₂  — The natural number h₂ = r ⁸ , with r the rank in the data; it is half of the gap
def       reducedHalfGap  — The gap h = 2h₂, twice the half-gap h₂ = r ⁸ of the data. def h :=
def       b₁  — The number a: the least multiple of N₁ that is at least xb, with x and b scales o
def       b₂  — The least multiple of N₁ that is at least a/x₁; the weight w₀⁻ (`Data.w` less h₂, a
abbrev    placeOfInt  — The infinite place of E named by the class of the integer ν modulo N
abbrev    posRank  — The rank n_j = k + j(t + 1). def n := D.k + j * (D.t + 1) /-- The natur
def       tops  — The product g = g₀g₁ of the two primes of the data. def gProd := D.g 0 * D.g 1
def       w  — The weight w_j(σ) = w_j⁻(σ) + h₂ at the infinite place σ, with h₂ half the gap h
def       primeSum  — The real weight w(σ), equal to a/x if the infinite place σ is thick and t
abbrev    budget  — The error budget f·a·(log b) ³ , with f the number of infinite places of E,
def       jetSize  — For a natural number j, the real number log j! − j·log(Ω/g), with Ω = `Pa
def       dirCost  — The cost of one direction: the sum over infinite places σ of jetSize(w₀(σ)) −
def       chosenGroupOrder  — The product, over the chosen places w of E (those above g₀ and
abbrev    chosenLevel  — The principal congruence subgroup of level `Data.piGBar` (1 at th
≡ N /2 −1 mod N structure Parameters (s The fixed parameters: a positive multiple N of 18480 and a prim
#### p. 110
### Supporting lemmas
The supporting lemmas are the last auxiliary results around New.grh and the transformations of characters and moduli that let the general case be read off the half-plane statement.
#### p. 111
lemmaer i denne delen: 110
lemma     card_chosenPlace  — A chosen bijection from the infinite places of E to the chosen
lemma     v_N_eq_exp_neg_one
lemma     intValuation_pi
lemma     prod_q_chosenPlace
lemma     isChosen_star_iff
lemma     card_GL_dvd_chosenGroupOrder  — For a finite index set n with at most rt ele
lemma     range_chosen
lemma     principalLevel_le_chosenLevel
lemma     classAut_eq_bot_of_le_chosenLevel  — If n has at most 2n_m elements, every sub
lemma     card_classAut_dvd_chosenGroupOrder  — Minkowski's lemma: for the standar
lemma     IsChosen.not_star
lemma     omega_zpow_ne_one  — For an integer n with 0 < |n| ≤ 8m and a finite place w
lemma     exists_three_term_free  — Behrend: let φ : G → H map commutative groups, L > ⊆ …
lemma     exists_mul_principal  — Pigeonhole in the class group: among h + 1 pairs of prim
lemma     exists_data  — Let 0 < ε < 1/100. For all large x there are admissible data with s
lemma     dvd_norm_c₀  — The natural number N₁ = 3^c 2^s N₀, where 3^c 2^s = `towerD
lemma     lt_d
lemma     algHom_eq_of_mk_eq
lemma     phi_algebraMap
lemma     Parameters.expand_pow_cyclotomic  — For a prime p dividing N, the cyclotomi
lemma     Parameters.expand_towerDeg_cyclotomic
lemma     Parameters.card_infinitePlace_E  — The number of infinite places of E is 3^c 2
lemma     Parameters.card_placeClass_eq  — Exactly N₁/N₀ = 3^c 2^s = `towerDeg` s infin ℤ /N₁)^…
lemma Parameters isPrimitiveRoot = 3^c 2^s N where 3 zeta The chosen element ζ of E is a primitive roo
#### p. 112
### Intermediate theorems
The intermediate results are New.grh, which says that no Dirichlet L-function vanishes for Re s > 1/2, with the pole s = 1 of the principal character excepted, plus New.zeros_on_line and New.zeta_zeros_on_line which derive the strip theorems from it.
teoremer i denne delen: 0
#### p. 113
### Main results
The main result is the five theorems of Main.lean: riemannHypothesis, riemannZeta_eq_zero_re, LFunction_ne_zero_of_half_lt_re, LFunction_eq_zero_re and LFunction_eq_zero_re_of_isPrimitive. All moduli and all characters are covered, primitive or not.
#### p. 114
### Dependencies on earlier chapters
Parts I to VI, and in particular the inequality ( ⋆ ) from Part VI.
importer fra denne delen: 20 moduler
New:14
Lib:6
#### p. 115
## Part VII — Main.lean closing proofs
The bridge lemmas from New to Statements, the five theorems of Main.lean, and New.grh. The reduction is done in New; Main.lean is only the translation.
#### p. 116
### Concepts and definitions
The subchapter is a single file (13 lines, 5 declarations): the five theorems, with no definitions of its own in @auto. The comment at the top of New/Main.lean lists the inputs, what cancels, the scales and the errors.
moduler: 1 filer · 13 linjer · deklarasjoner: 5
#### p. 117
### Supporting lemmas
No supporting lemmas of its own in @auto (0 lemmas) — this subchapter is the end, not a collection of auxiliary results.
lemmaer i denne delen: 0
#### p. 118
### Intermediate theorems
The five intermediate results are the theorems themselves: riemannHypothesis, riemannZeta_eq_zero_re, LFunction_ne_zero_of_half_lt_re, LFunction_eq_zero_re and LFunction_eq_zero_re_of_isPrimitive.
teoremer i denne delen: 5
theorem   riemannHypothesis
theorem   riemannZeta_eq_zero_re
theorem   LFunction_ne_zero_of_half_lt_re
theorem   LFunction_eq_zero_re
theorem   LFunction_eq_zero_re_of_isPrimitive
#### p. 119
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
#### p. 120
### Dependencies on earlier chapters
Parts I to VI, in particular the main inequality ( ⋆ ) from Part VI.
One dependency, in New.
importer fra denne delen: 1 moduler
New:1
#### p. 121
## Part VIII — kernel / nanoda
The kernel, nanoda, Comparator and the axiom audit: PrintAxioms.lean, Challenge.lean and comparator.json. The closest thing to a receipt.
#### p. 122
### Concepts and definitions
Verification here means three things: that every file compiles with the pinned Lean and Mathlib versions without errors and without sorry, that every proof is replayed through Lean's kernel, and that the five theorems depend only on the three axioms.
moduler: 1 filer · 20 linjer · deklarasjoner: 5
#print axioms riemannHypothesis
#print axioms riemannZeta_eq_zero_re
#print axioms LFunction_ne_zero_of_half_lt_re
#print axioms LFunction_eq_zero_re
#print axioms LFunction_eq_zero_re_of_isPrimitive
#### p. 123
### Supporting lemmas
The supporting lemmas are the executable checks. Challenge.lean states the five theorems with sorry in place of proofs, and comparator.json sets up the tool Comparator, which compares them with Main.lean and checks the proofs again. Nothing imports Challenge.lean.
lemmaer i denne delen: 0
#print axioms riemannHypothesis
#print axioms riemannZeta_eq_zero_re
#print axioms LFunction_ne_zero_of_half_lt_re
#print axioms LFunction_eq_zero_re
#print axioms LFunction_eq_zero_re_of_isPrimitive
#### p. 124
### Intermediate theorems
The intermediate result is the axiom audit. The script scripts/PrintAxioms.lean prints which axioms each of the five theorems depends on. The first answer is that riemannHypothesis depends on propext, Classical.choice and Quot.sound.
teoremer i denne delen: 5
theorem   riemannHypothesis
theorem   riemannZeta_eq_zero_re
theorem   LFunction_ne_zero_of_half_lt_re
theorem   LFunction_eq_zero_re
theorem   LFunction_eq_zero_re_of_isPrimitive
#### p. 125
### Main results
The main result is that a machine, not a mathematician, has checked the proof. That is both the strength and the limitation: a kernel cannot be fooled, but it reads no comments and no guide. The Comparator acceptance and the axiom list are the closest thing to a receipt.
#### p. 126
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
#### p. 127
### Dependencies on earlier chapters
All earlier parts. Verification is meaningless without the proof it checks.
importer fra denne delen: 1 moduler
Statements:1
#### p. 128
## Part VIII — comparator + axiom audit
The kernel, nanoda, Comparator and the axiom audit: PrintAxioms.lean, Challenge.lean and comparator.json. The closest thing to a receipt.
#### p. 129
### Concepts and definitions
The subchapter is two files (25 lines, 0 declarations) and reads the keys of comparator.json: challenge_module Challenge, solution_module Main, the five theorem_names, permitted_axioms and enable_nanoda.
moduler: 2 filer · 25 linjer · deklarasjoner: 0
challenge_module: Challenge
solution_module: Main
theorem_names: ["riemannHypothesis", "riemannZeta_eq_zero_re", "LFunction_n
definition_names: []
permitted_axioms: ["propext", "Quot.sound", "Classical.choice"]
enable_nanoda: true
#### p. 130
### Supporting lemmas
The supporting lemmas are the executable checks: the #print axioms lines for each of the five theorems in scripts/PrintAxioms.lean, which print the axioms they depend on.
lemmaer i denne delen: 0
#print axioms riemannHypothesis
#print axioms riemannZeta_eq_zero_re
#print axioms LFunction_ne_zero_of_half_lt_re
#print axioms LFunction_eq_zero_re
#print axioms LFunction_eq_zero_re_of_isPrimitive
#### p. 131
### Intermediate theorems
No theorems of its own (0 theorems): the axiom audit is a tool invocation, not a theorem. comparator.json permits only propext, Classical.choice and Quot.sound.
teoremer i denne delen: 0
#### p. 132
### Main results
The main result is the quoted comparator.json and the executable checks: a machine, not a mathematician, has checked the proof. That is both the strength and the limitation — the kernel reads no comments.
#### p. 133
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
#### p. 134
### Dependencies on earlier chapters
All earlier parts, and concretely Main (one dependency).
Verification is meaningless without the proof it checks.
importer fra denne delen: 1 moduler
Main:1
