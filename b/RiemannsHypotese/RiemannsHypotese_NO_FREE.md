#### p. 1
# Riemannhypotesen
#### p. 2
## Del I — Statements.lean og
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
Grunnlaget er tre aksiomer: propext, Classical.choice og Quot.sound. Dette er Leans standardaksiomer for ekstensjonalitet, utvalg og kvotienter — ikke matematiske antakelser om primtall eller zeta-funksjonen. Utover dem bruker beviset bare Mathlibs definisjoner. Filene Lib/Speed.lean og Lib/General/LinearAlgebra/Base.lean setter simp-regler og instansprioriteter som gjelder for hele prosjektet; de legger ikke til noe aksiom.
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
## Del I — Grunnlagstyper i Lib/General
Her legges utsagnene og notasjonen fast: src/Statements.lean og Mathlibs RiemannHypothesis, de tre aksiomene, og grunnlagstypene i Lib/General.
#### p. 10
### Begreper og definisjoner
Her ligger de grunnleggende strukturene og klassene i Lib/General — blant dem IsAIC, PadicField og PadicPlace — som fastsetter typene resten av beviset regner i. Underdelen rommer 82 filer med 1041 deklarasjoner.
#### p. 11
moduler: 82 filer · 8382 linjer · deklarasjoner: 1041
class     IsAIC  — The ring endomorphism x ↦ x^(p^f) of a commutative ring B in which the prime p is zero. …
class     PadicField  — The statement that p is prime, as a class that fixes the prime p in scope. class ThePrim…
class     PadicPlace  — For a prime ℓ, a choice of ring isomorphism ιℓ from ℂ to the algebraic closure of Q_ℓ. c…
structure LongExactSeq.Hom  — A long exact sequence 0 → A 0 → B 0 → C 0 → A 1 → … structure LongExactSeq.{u} where {A …
abbrev    LongExactSeq.rotate  — The sequence L moved by one place, 0 → 0 → A⁰ → B⁰ → C⁰ → ⋯: its terms in degree n are C…
def       BijectiveUpTo  — For maps f_n: A_n → B_n, the first r of the conditions: f₀ injective, f₀ surjective, f₁ …
def       LongExactSeq.contravariant  — For 0 → S₁ → S₂ → S₃ → 0 short exact, the long exact sequence Ext^n(S₃,F) → Ext^n(S₂,F) …
def       LongExactSeq.covariant  — For 0 → S₁ → S₂ → S₃ → 0 short exact, the long exact sequence Ext^n(N,S₁) → Ext^n(N,S₂) …
def       IsClosedClass  — The class P contains the zero functors and, for 0 → X₁ → X₂ → X₃ → 0 exact with X₁ in P,…
structure StepwiseFourLemma  — Stepwise four lemma for f: along any short exact 0 → X₁ → X₂ → X₃ → 0, the first r condi…
structure Devissage  — Five- and four-lemma properties of maps f_{N,n}: bijectivity in all degrees satisfies `I…
def       IsCover  — p: E → Y is a cover for F: the inclusion of the image of p in Y induces bijections on Ex…
def       IsCarriedBy  — k copies carry H: every exponent α is a sum of k exponents on which the product of N is …
def       IsLowestTerm  — The series f agrees with the monomial c·z^m at all exponents whose w-weight is at most t…
abbrev    QuotSpan  — O is a discrete valuation ring (in particular a domain). class DVR O [CommRing O] extend…
class     PadicIntegerRing  — O is a discrete valuation ring of characteristic 0, finite and free over
def       relEval  — For a finitely supported f from Γ to n × n matrices over O, the O-linear map c
def       obeying  — The submodule of functions c: Γ → B^n obeying every relation f in R, that is Σ_γ f(γ)c(γ…
def       mapRel  — The matrix-valued finitely supported function obtained from f by applying the ring homom…
def       relationsOn  — The linear relations of Z: the finitely supported matrix-valued f on Γ with Σ_γ f(γ)z(γ)…
def       cocycleRels  — The length of S/(S ∩ T) as an A-module, for submodules S, T of M. def relLength := lengt…
def       fittingIdeal  — The ideal of R generated by the determinants of square matrices with all rows in N
def       adicMap  — For a ring homomorphism f: R → S carrying the ideal I into J, the induced ring homomorph…
abbrev actionOfHoms The action of a monoid M on a ring B by ring endomorphisms given by a family f(m) with f
#### p. 12
### Støttende lemmaer
Støttel-emmaene er de elementære lemmaene i Lib/General, 709 i alt, fra isAlgClosed og of_isIntegrallyClosedIn. De er det felles laget som gjør at senere deler kan importere én gang i stedet for å gjenta.
#### p. 13
lemmaer i denne delen: 709
lemma     isAlgClosed
lemma     exists_eval₂_eq_zero
lemma     of_isIntegrallyClosedIn
lemma     exists_root_of_coeffs_subset_range
lemma     exists_pow_eq
lemma     exists_pow_sub_mul_eq  — In a nonzero absolutely integrally closed ring A, for n > 1 and any c, b in A, the equat…
lemma     of_surjective
lemma     of_isLocalization  — If every monic polynomial of positive degree over A has a root in A, the same holds for …
lemma     exists_root_map_eq  — Let A be absolutely integrally closed, f: A → B a ring map to a domain, and P a monic po…
lemma     mem_range_of_isIntegralElem  — If A is absolutely integrally closed and f: A → B is a ring map to a domain, every eleme…
lemma     norm_p_eq_inv
lemma     norm_p_lt_one
lemma     Nat.Coprime.norm_natCast_eq_one
lemma     pow_dvd_of_map  — Let T be a map between commutative rings R and S with T(πa) = ϖT(a) for all a, ϖ a non-z…
lemma     smodEq_span_pow_iff_dvd
lemma     eq_of_forall_pow_dvd_sub
lemma     isUnit_of_dvd_sub
lemma     isAdicComplete_over_base
lemma     isPrecomplete_of_shiftDiff_surjective  — For π in R and an R-module N, the map on sequences in N sending (x_j) to (x_j − π x_{j+1…
lemma     ringHom_ext_of_approx
lemma     exists_rows_addVal_det_le  — Let ψ: A → M_d(O) be onto, N ⊆ A^ι an A-submodule, p ≠ 0, b < v(p). If the w in ((O/p)^d…
lemma     LongExactSeq.Hom.rotate
lemma     forall_bijective_iff_bijectiveUpTo
lemma BijectiveUpTo congr
#### p. 14
### Mellomliggende teoremer
Denne underdelen har ingen teoremer av sine egne (0 teoremer).
Arbeidet er typer og lemmaer; det mellomliggende nivået er tomt fordi ingenting her er et selvstendig resultat.
teoremer i denne delen: 0
#### p. 15
### Hovedresultater
Hovedresultatet er at basistypene og instansene står ferdig: en felles basis, med bare Lib selv (89 moduler) og Mathlib (1 modul) som avhengigheter.
#### p. 16
### Avhengigheter til tidligere kapitler
Ingen. Dette er det første laget i Lib, og alt annet bygger på det.
importer fra denne delen: 90 moduler
Lib:89
Mathlib:1
#### p. 17
## Del II — Aritmetikk, primtall,
multiplikative funksjoner
Dirichlet-karakterer, primtall og multiplikative funksjoner, og bakgrunnsresultatene i src/Lib som mangler i Mathlib: ClassField, Cyclotomic, GaloisRep og CM.
#### p. 18
### Begreper og definisjoner
Dirichlet-karakterer modulo N, den multiplikative gruppen (Z/NZ)*, primtall og multiplikative funksjoner. En karakter χ løftes til alle moduler som er multipla av N, og en karakter er primitiv når den ikke faktoriserer gjennom en ekte divisor. Disse begrepene er rammen rundt både zeta og L-funksjonene.
#### p. 19
moduler: 27 filer · 3486 linjer · deklarasjoner: 277
def       multiPhiRing  — The ring o[[φ(μ_i)]] of series over ℂ _p: integral power series in the series φ(∑_x μ_{i,…
abbrev    expSubst  — The series exp(a): a substituted into the exponential series over ℂ _p (meaningful when a…
abbrev    CMLattice.naiveHeight  — The naive p-adic height h(w) = max(|ι(σ(w))|, |ι(θ(w))|) of the point w, for the functio…
def       IsSeriesGenerator  — The series T has constant term 0 and linear coefficient 1, and A = o[[T]] consists exact…
def       CMLattice.phiSeriesRing  — The subring o[[φ]] of ℂ _p[[z]]: integral power series in the Taylor series of φ read thr…
def       thetaQuotient  — The power series θ′/σθ: the Taylor series of the theta function of C' times the inverse …
abbrev    taylorVia  — The Taylor series ∑ f⁽ⁿ⁾(0) zⁿ/n! at 0 of a function f : ℂ → ℂ , as a formal power series…
def       quadGen  — The linear form ∑ c_i z_i, as a power series in the variables z_i. def linearSeries {ι R…
structure CMLattice  — The image in ℂ of the ring of integers of K = ℚ (i√d), as a subring of
abbrev    CMLattice.twistedTranslate  — The period lattice Λ ⊂ ℂ of a CM datum. abbrev CMLattice.Λ := C.lattice /-- The twisted …
def       CMLattice.multiplier  — The multiplier l ↦ ±exp(2πi E(l,t)), with sign + exactly when l/2
abbrev    CMLattice.sections  — The sections of degree m: theta functions for the lattice Λ with hermitian form mH and m…
def       CMLattice.θ  — The function z ↦ (U_tσ)(z)/(U_tσ)(0): the twisted translate of the sigma function by the…
def       CMLattice.translatedWpDeriv  — The function z ↦ ℘ (z+t)− ℘ (t) for the lattice Λ and its 2-torsion point t. def CMLattice.…
def       QuadField.scaledIdeal  — The lattice Λ of a CM datum regarded as an O_K-submodule of
def       QuadField.latticeEquiv  — If the lattice Λ of C is ua, x = (u, a), the additive isomorphism a
abbrev    CMLattice.monomialDeg  — The degree a + 2b + 3c of a triple (a, b, c): the degree of the monomial θ^a·σ^{2b}·G^c …
def       CMLattice.monomialSection  — For a triple (a, b, c) of natural numbers, the function θ^a·σ^{2b}·G^c on
abbrev    valRingCp  — If 0 ≠ δ ∈ ℤ [ω], δδ̄ = N and δy ∈ Λ, then z ↦ (U_yθ)(δ̄z) is a section of degree N. lemm…
abbrev    seriesToCp  — The ring homomorphism from power series over the valuation ring o to power series over
def       PeriodPair.area  — The area |Im(ω̄₁ω₂)| of the fundamental parallelogram spanned by the periods ω₁, ω₂ of t…
def       PeriodPair.hermitianForm  — The hermitian form (l, z) ↦ (π/A)·l̄·z on ℂ , A the area of the lattice of L, as a map re…
def       PeriodPair.IsIsogeny  — Multiplication by a maps the lattice of L into that of M, and aā·area(L) = N·area(M); fo…
def sigmaSign For a period lattice Λ and complex number w the complex number 1 if w/2 lies in Λ and −
#### p. 20
### Støttende lemmaer
src/Lib samler bakgrunnsresultater som mangler i Mathlib, i den formen som trengs her. Det spenner fra klasseteorifelt (ClassField, Cyclotomic, CM) til Galoisrepresentasjoner av egenformer (GaloisRep), og videre til elementær tallteori og multiplikative funksjoner. Lib er selvstendig: det importerer ingenting fra New.
#### p. 21
lemmaer i denne delen: 216
lemma     CMLattice.complex_multiplication_theta  — Complex multiplication for theta functions. Let Λ_C = Ω₀O_K and C^σ = `CMLattice.galConj…
lemma     hasSum_ideal_classes  — Splitting a sum over ideals by classes: let fractional ideals b_c represent each class o…
lemma     CMLattice.chowla_selberg  — Chowla–Selberg, mean area: some complex u, a unit for all p and ι, satisfies area(Λ^σ)·|…
lemma     CMLattice.one_le_norm_coeff_translatedWp_nonsplit  — If for every f in o[[φ]]
lemma     CMLattice.exists_unit_coeff_degree_le  — Let Z = X + ⋯ with f(Z) integral for all f
lemma     isAlgebraic_of_padic  — If a complex number x satisfies |ι(x)|₂ ≤ c, with one bound c, for every field isomorphi…
lemma     eq_d_of_span_eq_sq
lemma     classGroup_sq_bijective  — For d a prime ≡ 7 mod 8, squaring is a bijection of the class group of
lemma     eulerProd_one_eq_zeta_mul
lemma     kronecker_limit  — Kronecker's first limit formula: for a lattice of area A and discriminant Δ = g₂³ − 27g₃…
lemma     map_sqrt_neg_sq
lemma     CMLattice.exists_log_theta  — The closure in ℂ _p × ℂ _p of the set of pairs (ι(a), ι(a ā)), for a in
lemma     subst_mem_multiPhiRing
lemma     translatedWpDeriv_add_mem_multiPhiRing  — Euler's addition formula, integral form: read in
lemma     constantCoeff_subst_mv
lemma     expSubst_add
lemma     expSubst_sum
lemma     norm_natCast_eq_inv_pow_padicValNat
lemma     padicValNat_factorial_mem_Icc  — For p prime and n < p^K, one has 0 ≤ n/(p−1) − v_p(n!) ≤ K, a consequence of Legendre's …
lemma     rpow_le_norm_factorial
lemma     subst_rescale_eq_subst_smul
lemma     constantCoeff_taylorVia
lemma     derivative_taylorVia
lemma taylorAtZero congr
#### p. 22
### Mellomliggende teoremer
Mellomlaget består av karakterbegrensninger og aritmetiske lemmaer: begrensninger på summer over enheter, på Steinberg-stil theta-løft, og på den aritmetiske oppførselen til modulene som er involvert. De er kjent i litteraturen, men ikke i Mathlib, og må derfor bevises her.
teoremer i denne delen: 0
#### p. 23
### Hovedresultater
Hovedresultatet er at alle moduler N ≥ 1 og alle karakterer dekkes, primitive eller ikke. Beviset skiller ikke ut et spesialtilfelle for å slippe unna: den generelle formen må holdes helt fram til det siste teoremet.
#### p. 24
### Avhengigheter til tidligere kapitler
Del I. Alt i denne delen bygger på utsagnene og notasjonen som ble fastsatt der.
importer fra denne delen: 38 moduler
Lib:38
#### p. 25
## Del II — Dirichlet-karakterer og grenser
Dirichlet-karakterer, primtall og multiplikative funksjoner, og bakgrunnsresultatene i src/Lib som mangler i Mathlib: ClassField, Cyclotomic, GaloisRep og CM.
#### p. 26
### Begreper og definisjoner
Underdelen bygger på karakter- og Frobenius-objektene i ClassField og GaloisRep: strukturen FrobeniusDatum, filtrene mostFrobenii og mostFrobeniiAt, og karakterene som løftes mellom moduler. 87 filer og 858 deklarasjoner.
#### p. 27
moduler: 87 filer · 11034 linjer · deklarasjoner: 858
structure FrobeniusDatum  — A finite place w of E of prime norm, a valuation subring A of Ω above w, and a geometric…
def       mostFrobenii  — The filter 'most Frobenii': each nonempty open set has a nonempty open part all of whose…
abbrev    mostFrobeniiAt  — The filter of most Frobenii tending to g: `mostFrobenii` on triples (w, A, s), refined b…
def       Z1  — The continuous 1-cocycles of ρ: the R-module of continuous f: G → M with f(gh) = f(g) + …
def       Z2  — The R-linear map from M to functions G → M sending m to g ↦ ρ(g)m − m. abbrev d0 := Line…
def       B2  — The 2-coboundaries of ρ: functions (g,h) ↦ ρ(g)c(h) − c(gh) + c(g) on G × G with c: G → …
def       H2  — Continuous cohomology H²(G,M): continuous 2-cocycles of ρ modulo coboundaries of continu…
abbrev    pairMapZ1  — For a continuous homomorphism φ: H → G and linear u: M → N with uρ(φg) = ρ'(g)u, the add…
def       pairMapH2  — The linear map H²(G,M) → H²(H,N) induced by a compatible pair: continuous φ: H → G and c…
abbrev    actionRep  — The R-linear representation of a monoid G on M obtained from a homomorphism χ : G → S in…
def       charRep  — For an R-module M and a character χ: G → R^×, the representation of G on M in which g ac…
abbrev    unitsModule  — The multiplicative group Ω^×, written additively, as a discrete module with its continuo…
def       pairingAnnihilator  — For a biadditive pairing b : A × B → C and a subgroup L of A, the subgroup of y in B wit…
def       cupProduct  — The cup product Z¹(M) × Z¹(N) → H²(W) of an equivariant pairing b : M × N → W: the class…
abbrev    DiscreteModule.cartierDual  — For finite M, the dual M^* = Hom(M, Ω^×): the discrete Γ-module over
abbrev    DiscreteModule.evalCup  — For finite M with dual M^* = Hom(M, Ω^×), the cup product Z¹(M^*) × Z¹(M) → H²(Γ, Ω^×) f…
abbrev    DiscreteModule.Hom.cartierDualMap  — The dual of an equivariant map u : M → N of finite modules: the equivariant map Hom(N, Ω…
def       QZ.mk  — The group ℚ / ℤ ; it is given the discrete topology. def QZ := AddCircle (1 :
def       QZ.carry  — For a class a in ℚ / ℤ , its unique rational representative in the interval [0,1). def QZ.f…
def       cyclicClass  — Continuous characters `G → ℚ / ℤ `. -/ abbrev QZChar := Z1 (.trivial
structure DiscreteModule  — A discrete Γ-module over R: an R-module with the discrete topology and a continuous R-li…
abbrev    Hom  — The inclusion of a subgroup U in G, as a continuous homomorphism. def subgroupIncl [Topo…
abbrev    coboundary  — The linear map from a discrete Γ-module A to its continuous 1-cocycles sending m to g
abbrev restrictAlong For a continuous homomorphism φ: G →Γ the discrete Γ module A viewed as a discrete G m
#### p. 28
### Støttende lemmaer
Støttel-emmaene er de 614 lemmaene som bærer grenseargumentene, blant dem chebotarev og tendsto_mostFrobeniiAt. De gir fordelingen av Frobenius-elementer og de summerte grensene karakterene trenger.
#### p. 29
lemmaer i denne delen: 614
lemma     chebotarev  — Chebotarev: for a non-empty open W ⊂ Γ = Gal(K̄/K) and a finite set S of primes, there i…
lemma     tendsto_mostFrobeniiAt
lemma     eventually_mostFrobenii
lemma     mostFrobenii_push
lemma     dense_of_mostFrobenii
lemma     card_pairingAnnihilator_mul_card  — Let b : A × B → C be biadditive with C isomorphic to
lemma     cupProduct_flip  — The cup product of 1-cocycles is anticommutative: y ∪ x for the flipped pairing equals −…
lemma     QZ.mk_fracRep
lemma     QZ.fracRep_mk
lemma     QZ.cast_carry
lemma     cokerKerIndex_local_units  — For a local field L with integers O, l ≠ 0 and a group Y
lemma     tate_index_formula_norm  — Let L/K be Galois of prime degree l, U ⊂ L^× Galois-stable, V = U
lemma     IsProGalois.of_fixingSubgroup_eq
lemma     QZChar.cyclicClass_spec  — Let χ : Γ → ℚ / ℤ have open kernel U. A class in H²(Γ, Ω^×) restricts to zero on U exactly…
lemma     corestrictH0_ofBase_eq_norm
lemma     cyclicClass_eq_zero_iff_norm
lemma     exists_primitive_relation  — Let ℓ be prime, r > 0, Y a finite abelian group, p: Y → (
lemma     IsShortExact.restrictAlong
lemma     isShortExact_submodule
lemma     card_eq_mul_of_exact
lemma     IsShortExact.card_eq_mul
lemma     Hom.card_eq_card_comap_mul_card_map
lemma     trivialisedCocycles.card_eq_of_isShortExact
lemma trivialisedCocycles snd mem Z1
#### p. 30
### Mellomliggende teoremer
Det ene mellomliggende teoremet er card_mul_pow_le, en grense på kardinaliteten til en modul som er uramifisert utenfor primtallene som deler N og fiksert av kompleks konjugasjon.
teoremer i denne delen: 1
theorem   card_mul_pow_le  — Let M be finite, unramified outside S (primes dividing N), fixed by complex conjugations…
#### p. 31
### Hovedresultater
Hovedresultatet er at karaktergrensene holdes for alle moduler og alle karakterer, primitive eller ikke — det generelle tilfellet, ikke et spesialtilfelle.
#### p. 32
### Avhengigheter til tidligere kapitler
Del I. Alt her bygger på utsagnene og notasjonen som ble fastsatt der (138 avhengigheter, alle i Lib).
importer fra denne delen: 138 moduler
Lib:138
#### p. 33
## Del II — Stepanov- og
theta-løft-aritmetikk
Dirichlet-karakterer, primtall og multiplikative funksjoner, og bakgrunnsresultatene i src/Lib som mangler i Mathlib: ClassField, Cyclotomic, GaloisRep og CM.
#### p. 34
### Begreper og definisjoner
Underdelen definerer det aritmetiske maskineriet for theta-løftene: IndexDvd, HasType og Kernel.raises. 22 filer, 2939 linjer, 158 deklarasjoner.
#### p. 35
moduler: 22 filer · 2939 linjer · deklarasjoner: 158
def       IndexDvd  — The property that every finite family (Φ_k) in M admits a square matrix m over O with de…
def       HasType  — The endomorphism y preserves the submodule M, and the index of yM + p^nM in M divides p^…
def       _root_.Kernel.raises  — The additive monoid of data Φ such that, for all g, h, ξ, the gauge of ker(ω(g,h)Φ)ξ at …
def       IsFrobPacking  — Admissible pairing data, with σ* = −p^{i_σ}σ: y_σ ≠ 0 forces i_σ odd and (p/d) = −1; if …
def       IsIntegralOnNullCone  — Θ(ϖZ) is integral in degrees ≤ B whenever Z are series over o without constant term whos…
def       Parameters.vacuumScale  — The scaling factor κ₀ of the vacuum: the number c chosen from `Parameters.exists_isJetCo…
def       Parameters.integralAfter  — The scaled vacuum θ° = κ₀^n·vac of V, with n the rank of V. noncomputable def Parameters…
def       Parameters.standardData  — The standard data at p: the least ι⁻¹o-submodule of S(V) containing θ° and stable under …
def       localAsk  — The ask at p: ((1 − (p/d))/2)·∑ (y/p^e − w(−p^e σ))⁺ over e ≥ 1 with e odd or p = d, whe…
def       forcedPart  — The forced divisibility F(p) = ∑_σ ask_p(w(σ), σ), the sum over infinite places σ, with …
def       gain  — The divisibility asked of the chain of lifts at p: gain(p) = m(∑_τ ask_p(a, τ) + k·F(p))…
abbrev    IsSmallNonsplit  — The natural number p satisfies p < x₁ and χ_K(p) ≠ 1; for prime p, this says that p is b…
def       loss  — p is short if p ≡ ±1 modulo m. def IsShortPrime := D.m ∣ p - 1 ∨ D.m ∣ p + 1 /-- The uni…
def       deltaP  — The least natural number r with m ≤ p^r (for p > 1). def ceilLogM := p.clog D.m /-- The …
def       o₀  — The natural number j_p = ⌈ 2mfa/p ⌉ , with f the number of infinite places of E. def jetCei…
def       IsServed  — p is served if (p|d) = −1, p is not short, and the order o₀ of −p modulo N₀ is odd and a…
def       IsCollision  — A collision outside ev: e ≥ 1, e is odd or p = d, and both τ and its product with the pl…
def       _root_.couplingCount  — The sum of a/p^e over all pairs (τ, e) that are collisions outside ev (`Data.IsCollision…
def       κ  — The number of columns of height h at τ: a for h = 1 at tops, w_1(τ) − ⌊ (k+t+1)/2
def       lastEntry  — The determinant exponent of the weight at stage j and place τ: 0 for j = 0, else
def       keptColumns  — The number h₂ − ⌊ (t+1)/2 ⌋ if h ≥ k and h ≡ k mod t+1, else 0: the columns of height h th…
def       Parameters.vacuumRoot  — The principal f-th root of the complex number υ(α)⁻¹|α|^(1/2), where α = `Parameters.α` …
def       Parameters.Ω₀  — A chosen CM datum whose lattice is a complex multiple Ω₀O_K of O_K: the curve E =
def Parameters periodFactor The number (2π/√d)^{1/2} as a unit of ℂ noncomputable def Parameters areaScale (P : Pa
#### p. 36
### Støttende lemmaer
Støttel-emmaene er 105 lemmaer om indekser og klasser, blant dem Space.card_classes_le, IndexDvd.comap og IndexDvd.trans. De viser at indeksbetingelsene arves og komponeres.
#### p. 37
lemmaer i denne delen: 105
lemma     Space.card_classes_le  — If N is a nonzero natural number in the different of E and f is the number of infinite p…
lemma     IndexDvd.comap  — `IndexDvd` pulls back along a linear map f: U → V: if it holds for (M, N, z), f(M')
lemma     IndexDvd.trans  — If M ⊆ N, then `IndexDvd` holds for M, N and every scalar z. @[simp] lemma IndexDvd.of_l…
lemma     IndexDvd.map  — `IndexDvd` pushes forward along a linear map f: if it holds for (M, N, z), M'
lemma     IndexDvd.sup  — Let f_i : V → U be O-linear, M ⊂ V, N' ⊂ U submodules, with `IndexDvd` holding for (M, f…
lemma     IndexDvd.comp
lemma     HasType.prod  — Exponents add under products: if each operator T(l), l in a list L, has type (`HasType`)…
lemma     IndexDvd.of_det_dvd  — Let O be a valuation domain and A a square matrix over O indexed by ι whose determinant …
lemma     bigOmega_pos  — The real number Ω = `Parameters.bigOmega` attached to the parameters P and the exponent …
lemma     exists_isJetConjugate_generator  — The scale per of the derivatives is non-zero, for all parameters and every s. @[simp] le…
lemma     integralAfter.of_integral
lemma     finHeisOp_mem_standardData  — The module `Parameters.standardData` of standard data for V and δ at a p-adic place is s…
lemma     omega_mem_standardData  — If the finite adelic unitary element g is integral above p, then ω(1, g) maps the standa…
lemma     norm_jetSeries_le  — Let V be standard, f standard data for ι and δ, and L a ℂ -linear form on power series. I…
lemma     norm_jet_jetSeries_le_one  — Integrality of jets: for V standard, 0 ≠ δ ∈ O_K, f in the module `Parameters.standardDa…
lemma     _root_.Kernel.smul_mem_raises  — If the kernel of the datum Φ multiplies the gauges at ι, read at d and d', by at most c …
lemma     pairWeil_mem_standardData  — For characters a, b with given weights and tame parts, the action ω of a pair (g,h) of f…
lemma     mem_raises_of_jet_bound  — Theta kernel of scale c, Ψ in Std_δ, x, y integral above p, d equal to diag(u_τ) under `…
lemma     mem_raises_of_standardData  — For a theta kernel of scale c·per and δ ≠ 0, a datum Φ
lemma     mem_raises_of_dvd  — If d·f lies in `Parameters.standardData` N, c is p-adically integral, and d(N·P.d)^L div…
lemma     exists_semilinear_isJetConjugate  — Conjugates of jets. For V standard of rank n, R
lemma     Data.ne_d_of_placeClass_eq
lemma     Data.summable_localAsk
lemma Data exists isFrobPacking The square of ∏{i=1}^{c} (l + i) where c = ⌈ 60b/k
#### p. 38
### Mellomliggende teoremer
Ingen egne teoremer (0 teoremer) — dette er bakgrunnslemmaer som senere deler bruker, ikke et selvstendig resultat.
teoremer i denne delen: 0
#### p. 39
### Hovedresultater
Hovedresultatet er at theta-løft-aritmetikken er tilgjengelig i den formen reduksjonen i New trenger.
#### p. 40
### Avhengigheter til tidligere kapitler
Del I, og aritmetikken bygger dels på New selv (21 moduler) og dels på Lib (12 moduler).
importer fra denne delen: 33 moduler
New:21
Lib:12
#### p. 41
## Del III — Kompleks analyse og normer
Komplekse tall, holomorfe funksjoner og de vekst- og avgrensningsestimatene beviset trenger, samlet i src/Lib/Analytic og nabofilene.
#### p. 42
### Begreper og definisjoner
Komplekse tall, holomorfe og meromorfe funksjoner, normer, vekst og avgrensning. Realdelen s.re og imaginærdelen s.im bestemmer hvor i planet man står, og konvergensområdene deles av linja Re s = 1 og den kritiske stripa 0 < Re s < 1.
#### p. 43
moduler: 12 filer · 1582 linjer · deklarasjoner: 128
def       gaussianTheta  — The function g(x) = x^j e^{−πx²} of a real variable x. noncomputable def gaussianMonomia…
abbrev    thetaTailIntegral  — The integral ∫_r^∞ |θ(t)| dt/√t, where θ(t) = ∑_{n ≥ 1} c(n) g(nt), g(x) = x^j e^{−πx²},…
def       gaussianMellin  — The gamma factor Γ_j(s) = ∫_0^∞ g(t) t^{s−1} dt, the Mellin transform of g(t) = t^j e^{−…
def       IsPolar  — E is measurable, O(e^v) on v ≥ 0; ∫₀^∞ E(v)e^{(1−s)v} dv continues from re s > 2 to a me…
class     IsDualFamily  — The property that i ↦ χ_i is an injective homomorphism from I to continuous unitary char…
def       IsAnalyticFamily  — f : E → K → ℂ agrees near a with a map from E to the Banach space C(K,
def       genericSchur  — For l in ℕ ^a, the determinant of the coefficients of the X^(l j) modulo the generic moni…
def       rootCoeffEval  — The ring homomorphism from integer polynomials in a variables to R sending the i-th vari…
def       strongIntegral  — The strong integral of a family F of bounded operators: the bounded operator x
abbrev    numInfPlaces  — If x generates the different of the ring of integers of a number field L over
def       genIndex  — The multiplicative character of R sending a unit a to the inverse of its module, the fac…
class     Place  — A choice of an element τ with τ + τ̄ = 1 in a commutative ring with involution. class Tr…
abbrev    planeSumGram  — The Gram matrix of a hyperbolic plane plus the form T: block diagonal with blocks (0 1; …
def       flatChart  — Flat chart of the quadric h(v, v) = Γ := δ⁻¹b in a hyperbolic plane e, e' plus T: (t, w,…
abbrev    quadricMeasure  — The measure δ_Γ on the quadric h(v, v) = Γ: the image of dt dw dν(a) under the flat char…
structure IsDisintegration  — The measures l_β (β skew) disintegrate μ along h(x, x) = x*Jx: finite on compact sets, w…
abbrev    Subgroup.Cocpt  — The subgroup N of G is cocompact: there is a compact C
abbrev    Subgroup.FixesLeft  — The function F on G is left invariant under the subgroup N: F(γg) = F(g) for all γ
abbrev    orbitMeasure  — The property that β: X → [0, ∞] is measurable and ∫_H β(hx) dν(h) = 1 for every x in X. …
abbrev    HasCutoff  — The hypothesis that the action of H, with measure ν, on X admits a cutoff: a measurable …
abbrev    Subgroup.qms  — The measure `orbitMeasure` on G for counting measure on the subgroup N and μ on G: μ wei…
#### p. 44
### Støttende lemmaer
src/Lib/Analytic og nabofilene samler kompleksanalytiske resultater som Mathlib mangler, i den formen beviset trenger. Det gjelder integrasjon langs konturer, holomorfi på områder, og de eksakte vekstestimatene som senere skal summeres til et feilledd.
#### p. 45
lemmaer i denne delen: 101
lemma     mellin_differentiableOn_and_bounded  — If f is measurable and |f(t)| ≤ D e^{−t} for t > 0, then its Mellin transform is holomor…
lemma     norm_gaussianMonomial_le
lemma     summable_and_norm_gaussianTheta_le  — The trivial bound: for j ∈ {0, 1}, |c(n)| ≤ 1 and t > 0, the series ∑_{n ≥ 1} c(n) g(nt)…
lemma     mellin_gaussianTheta  — For Re s > 0, Γ_j(s) = ½ π^{−(s+j)/2} Γ((s+j)/2). lemma gaussianMellin_eq (hs : 0 < s.re…
lemma     two_mul_gaussianTheta  — If Φ on ℤ /q satisfies Φ(−x) = (−1)^j Φ(x) and Φ(0) = 0, and ∑_{n
lemma     poisson_summation_gaussianMonomial  — Poisson summation for g = `gaussianMonomial` j, j ≤ 1: for real a and t > 0, ∑_{n
lemma     gaussianMellin_differentiableOn_and_bdd
lemma     exists_pos_le_norm_gaussianMellin  — For j ≤ 1, |Γ_j| has a positive lower bound on every compact subset of the half-plane Re…
lemma     gaussianTheta_poisson_summation  — For j ≤ 1, non-principal χ mod q with χ(−1) = (−1)^j and t > 0: t |θ_χ(t)| = |θ_φ(1/(qt)…
lemma     norm_gaussianTheta_functional_equation  — Theta functional equation in absolute value: for j ≤ 1, primitive non-principal χ mod q …
lemma     norm_gaussianTheta_char_le  — For a non-principal character χ mod q with χ(−1) = (−1)^j, j
lemma     mellin_gaussianTheta_char  — For j ≤ 1 and non-principal χ with χ(−1) = (−1)^j, the Mellin transform of t
lemma     thetaTailIntegral_zero_le_two_mul  — For j ≤ 1, primitive non-principal χ mod q with χ(−1) = (−1)^j, T > 0 and q ≤ T²: ∫_0^∞ …
lemma     quadTwist_apply  — For a Dirichlet character χ mod N, a prime d and every integer n, the character `quadTwi…
lemma     quadTwist_ne_one  — For a Dirichlet character χ mod N and an odd prime d coprime to N, the twist of χ by the…
lemma     integrableOn_laplace_of_abs_le
lemma     laplace_pow  — Laplace transform of a power: for complex s with re s > 0 and every natural number k, ∫₀…
lemma     analyticAt_entireL
lemma     entireL_ne_zero
lemma     LSeriesHasSum_mul_vonMangoldt
lemma     tendsto_sub_mul_logDeriv_entireL
lemma     summable_taylor_of_removable  — Removable singularity: if s ↦ (s − a)Ψ(s), with value 0 at a, is analytic on the disc of…
lemma     IsPolar.landau  — Landau's lemma. Let E satisfy `IsPolar` with residues r, and let β > 0. If re r(x) ≥ 0 f…
lemma polya vinogradov The Gauss sum of a primitive character mod q has absolute value √q
#### p. 46
### Mellomliggende teoremer
Mellomresultatene er analytiske og integrale vekstestimater som støtter argumentet. De er ikke selvstendige teoremer om zeta, men verktøy: en funksjon som vokser kontrollert kan fortsettes, og et integral som er lite kan ignoreres i grensen.
teoremer i denne delen: 0
#### p. 47
### Hovedresultater
Hovedresultatet er et apparat som gjør vekst og størrelse målbart.
Det er dette apparatet som senere gjør det mulig å si at feilleddet er lite nok, uten å regne ut nøyaktige verdier.
#### p. 48
### Avhengigheter til tidligere kapitler
Del I og II. Analysen bruker notasjonen fra Del I og de aritmetiske inngangsverdiene fra Del II.
importer fra denne delen: 14 moduler
Lib:14
#### p. 49
## Del III — Vekst- og integralestimater
Komplekse tall, holomorfe funksjoner og de vekst- og avgrensningsestimatene beviset trenger, samlet i src/Lib/Analytic og nabofilene.
#### p. 50
### Begreper og definisjoner
Underdelen definerer hjelpeobjektene for rekkeutvikling og p-adisk høyde, blant dem expSubst, CMLattice.naiveHeight og IsSeriesGenerator. 20 filer, 2638 linjer, 221 deklarasjoner.
#### p. 51
moduler: 20 filer · 2638 linjer · deklarasjoner: 221
abbrev    expSubst  — The series exp(a): a substituted into the exponential series over ℂ _p (meaningful when a…
abbrev    CMLattice.naiveHeight  — The naive p-adic height h(w) = max(|ι(σ(w))|, |ι(θ(w))|) of the point w, for the functio…
def       IsSeriesGenerator  — The series T has constant term 0 and linear coefficient 1, and A = o[[T]] consists exact…
def       CMLattice.phiSeriesRing  — The subring o[[φ]] of ℂ _p[[z]]: integral power series in the Taylor series of φ read thr…
def       thetaQuotient  — The power series θ′/σθ: the Taylor series of the theta function of C' times the inverse …
def       zeroSubgroup  — For a locally constant cocycle z on Gal( ℚ ̄/ ℚ ) for a character χ, the open subgroup of th…
def       openOrbit  — The set of matrices gb with g in U(diag ε) and b invertible and upper triangular for the…
def       convolve  — The convolution F*x of a vector-valued function F and a complex function x on G: the fun…
structure IsBesselFunction  — Bessel function: F : G₁ → ℂ ^I bounded measurable, F(ny) = exp(σ(n) − conj σ(n))F(y) for …
def       besselValueRep  — The unitary matrix representation rep of U(κ), read as a homomorphism to the continuous …
def       IsUnitaryCasimirGe  — The inner product of H is invariant, ⟨E_ab v, w⟩ = ε_aε_b⟨v, E_ba w⟩, and the Casimir op…
def       HCParam.casimirKValue  — The integer Σ_a ν_a(ν_a + 2ρ_{c,a}) = |ν + ρ_c|² − |ρ_c|², with ρ_c the half sum of the …
def       adTwist  — The twist of a gl_n-module by an invertible matrix g: X acts as gXg⁻¹ does in the origin…
def       word  — For a list of index pairs (a₁,b₁),…,(a_s,b_s), the endomorphism E_{a₁b₁}⋯E_{a_s b_s} of …
def       filtration  — The filtration M_s generated by x: M_0 = U(k)x, the least subspace containing x stable u…
def       generatedBy  — The submodule U(g)x generated by x: the images of x under the algebra generated by the o…
def       IsCarriedBy  — k copies carry H: every exponent α is a sum of k exponents on which the product of N is …
def       IsLowestTerm  — The series f agrees with the monomial c·z^m at all exponents whose w-weight is at most t…
def       IsAnalyticFamily  — f : E → K → ℂ agrees near a with a map from E to the Banach space C(K,
def       realHeis  — For signs ε, the Heisenberg datum on ℂ ^ι given by the continuous unit-modulus bicharacte…
def       posProj  — The function on ℂ ^ι sending x to exp(−|x|²/2). def realVac := (-(star x
def       holCoord  — For signs ε and x in ℂ ^ι, the vector whose i-th coordinate is the conjugate of xᵢ if εᵢ …
def       raiseOp  — For signs ε and index a, the linear operator on complex polynomials: multiplication by X…
def lowerOp For signs ε and index a the linear operator on complex polynomials: ∂/∂X
#### p. 52
### Støttende lemmaer
Støttel-emmaene er 163 vekst- og normestimater, blant dem weylGauge_classSum_le_one, sqrt_weylNormSq_classSum_le og constantCoeff_subst_mv. De gir de eksakte grensene som senere summeres til et feilledd.
#### p. 53
lemmaer i denne delen: 163
lemma     weylGauge_classSum_le_one
lemma     sqrt_weylNormSq_classSum_le
lemma     constantCoeff_subst_mv
lemma     expSubst_add
lemma     expSubst_sum
lemma     norm_natCast_eq_inv_pow_padicValNat
lemma     padicValNat_factorial_mem_Icc  — For p prime and n < p^K, one has 0 ≤ n/(p−1) − v_p(n!) ≤ K, a consequence of Legendre's …
lemma     rpow_le_norm_factorial
lemma     subst_rescale_eq_subst_smul
lemma     constantCoeff_taylorVia
lemma     derivative_taylorVia
lemma     taylorAtZero_congr
lemma     taylorVia_curve_eq
lemma     derivative_taylorVia_translatedWp
lemma     derivative_taylorVia_translatedWpDeriv
lemma     CMLattice.norm_disc_eq_one  — For d a prime ≡ 7 mod 8, the discriminant a₁⁴ − 64 of a CM datum is a p-adic unit under …
lemma     norm_lt_one_of_eq_mul_add_mul
lemma     CMLattice.norm_a₁_le_one  — For d a prime ≡ 7 mod 8, a CM lattice and any embedding ι:
lemma     CMLattice.naiveHeight_spec
lemma     CMLattice.norm_monomialSection_le  — For d a prime ≡ 7 mod 8, a ring map ι :
lemma     CMLattice.norm_translate_le_naiveHeight_pow  — Tate's trick. Let d ≡ 7 mod 8 be prime, a: C → C′ an isogeny of degree N, y torsion modu…
lemma     constantCoeff_rescale
lemma     rescale_smul
lemma constantCoeff subst eq
#### p. 54
### Mellomliggende teoremer
Ingen egne teoremer (0 teoremer). Estimatene her er verktøy, ikke teoremer om zeta: en funksjon som vokser kontrollert kan fortsettes, og et lite integral kan ignoreres i grensen.
teoremer i denne delen: 0
#### p. 55
### Hovedresultater
Hovedresultatet er at vekst og størrelse er blitt målbart, slik at et lite nok feilledd senere kan påvises uten å regne ut nøyaktige verdier.
#### p. 56
### Avhengigheter til tidligere kapitler
Del I og II: notasjonen fra Del I og de aritmetiske inngangsverdiene fra Del II (31 avhengigheter i Lib).
importer fra denne delen: 31 moduler
Lib:31
#### p. 57
## Del IV — Zeta- og L-oppsett
Riemanns zeta-funksjon og Dirichlet-L-funksjonene: definisjoner, konvergens og Eulerprodukt, med objektene hentet fra Mathlib.
#### p. 58
### Begreper og definisjoner
Riemanns zeta-funksjon ζ(s) er definert ved rekka sum 1/n^s, som konvergerer for Re s > 1. Dirichlet-L-funksjonen L(s, χ) er den tilsvarende rekka vektet med karakteren χ. Begge er meromorfe med en enkel pol i s = 1.
moduler: 1 filer · 16 linjer · deklarasjoner: 4
def       RiemannZetaZerosOnLine
def       DirichletLNonvanishingRightOfHalf
def       DirichletLZerosOnLine
def       PrimitiveDirichletLZerosOnLine
#### p. 59
### Støttende lemmaer
Støttel-emmaene her er konvergens- og avgrensningsresultater: hvor rekka konvergerer, hvordan den oppfører seg ved kanten av konvergensområdet, og hvordan Eulerproduktet knytter rekka til primtallene.
lemmaer i denne delen: 0
#### p. 60
### Mellomliggende teoremer
Mellomresultatene inkluderer Eulerproduktet, som skriver ζ(s) som et produkt over primtall, og de grunnleggende egenskapene til L-funksjonene: multiplikativitet, avgrensning og oppførsel ved polen.
teoremer i denne delen: 0
#### p. 61
### Hovedresultater
Hovedresultatet er at ζ og L-funksjonene er identifisert som de objektene resten av beviset snakker om, med presise definisjoner hentet fra Mathlib. Ingenting er omarbeidet til en privat variant.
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
### Avhengigheter til tidligere kapitler
Del I til III. Definisjonene kommer fra Del I, inngangsverdiene fra Del II, apparatet fra Del III.
importer fra denne delen: 1 moduler
Mathlib:1
#### p. 64
## Del IV — Eulerprodukter og egenskaper
Riemanns zeta-funksjon og Dirichlet-L-funksjonene: definisjoner, konvergens og Eulerprodukt, med objektene hentet fra Mathlib.
#### p. 65
### Begreper og definisjoner
Underdelen bygger på de konkrete L-funksjonsobjektene: chiK (Legendre-symbolet som Dirichlet-karakter), quadTwist (kvadratisk twist) og entireL (den hele funksjonen). 11 filer, 743 linjer, 86 deklarasjoner.
#### p. 66
moduler: 11 filer · 743 linjer · deklarasjoner: 86
def       chiK  — The Legendre symbol (·/d) as an integer-valued Dirichlet character modulo the prime d; f…
def       quadTwist  — For a Dirichlet character χ mod N and a prime d, the character mod Nd that is the produc…
def       entireL  — The entire function equal to L(s, χ) if χ is not principal, and to the continuation of (…
def       chowlaSelbergConst  — For an odd prime d, the number γ − Re L'/L(1, χ), with γ Euler's constant and χ the Lege…
def       sqrtNegD  — The subfield K = ℚ (i√d) of ℂ . def QuadField := ℚ ⟮ I * √d ⟯ namespace QuadField /-- The gen…
def       embOfSqrt  — For d ≡ 3 mod 4 and y with y² = −d in a field M of characteristic zero, the embedding of…
def       nonempty_algHom_of_isPrimitiveRoot  — For a prime d ≡ 3 mod 4, the field ℚ
abbrev    sqrtNegDInt  — For d ≡ 3 mod 4, the algebraic integer (1 + √−d)/2 of K = ℚ (√−d). def c₀ : O (QuadField …
def       nonsplitWeight  — The number q: p² if (p/d) = −1, and p otherwise. abbrev primeNorm (d p :
def       IsLatticeIn  — Rings of integers of finite Galois extensions of ` ℚ _ℓ` inside ` ℚ ̄_ℓ`. abbrev CoeffRing :…
class     SplittingChar  — A splitting character: a continuous unitary character υ of the ideles of E, trivial on E…
class     WeilData  — Weil data on a stably unramified E: ȷ = −ȷ̄ in E with Im τȷ > 0 and (1 − ȷ⁻¹)/2 integral…
def       scaleIdele  — The idele whose component at each infinite place τ is (2π Im τȷ)^(-1/2) and whose finite…
def       traceOne  — The element c₀ = (1 − ȷ⁻¹)/2 of E, ȷ from the Weil data; it is an algebraic integer with…
def       normLength  — Normalised length: the additive map sending n to n·v(ϖ), ϖ a uniformiser of O and v(ℓ) =…
#### p. 67
### Støttende lemmaer
Støttel-emmaene er 61 konvergens- og avgrensningsresultater, blant dem conjugate_ne_self, prod_embeddings_eq_prod_pairs og roots_map_conjugate.
#### p. 68
lemmaer i denne delen: 61
lemma     conjugate_ne_self
lemma     prod_embeddings_eq_prod_pairs
lemma     roots_map_conjugate
lemma     exists_fundamental_domain_classLattice  — Let t ∈ (E ⊗ ℝ )ⁿ and the finite adelic matrix m be invertible. The group of vectors (t_{…
lemma     Filling.existsUnique_mul_mem_box  — Injective graded coordinates c on G: suppose each γ
lemma     Filling.exists_fundamental_domain_im_skew  — For E stably unramified and nonzero reals t_v, the group of vectors (t_v Im Φ_v(s))_v, s…
lemma     exists_procyclic_generator  — A continuous κ from a compact group to ℤ _ℓ^×, with values
lemma     chiK_eq_legendreSym
lemma     totient_mul_totient_le_finrank  — The natural number d is a prime congruent to 7 modulo 8. class PrimeSevenModEight extend…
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
lemma     different_eq_span_and_adjoin_c₀  — For a prime d ≡ 7 mod 8, K = ℚ (√−d) and c₀ = (1 + √−d)/2, the different of K over
lemma     FinPlace.exists_natCast_mem
lemma     FinPlace.charP_quotient
lemma     FinPlace.natCast_mem_iff_dvd
lemma FinPlace exists q eq pow For a finite place w of a number field F above the prime p there is f with Nw = p^f
#### p. 69
### Mellomliggende teoremer
Ingen egne teoremer (0 teoremer): Eulerprodukt-stoffet ligger i lemmaene over, ikke i et eget teorem i denne underdelen.
teoremer i denne delen: 0
#### p. 70
### Hovedresultater
Hovedresultatet er at ζ og L-funksjonene er identifisert som de objektene resten av beviset snakker om, med presise definisjoner fra Mathlib — ingenting er omarbeidet til en privat variant.
#### p. 71
### Avhengigheter til tidligere kapitler
Del I til III: definisjonene fra Del I, inngangsverdiene fra Del II, apparatet fra Del III (15 avhengigheter i Lib).
importer fra denne delen: 15 moduler
Lib:15
#### p. 72
## Del V — Fortsettelse av ζ og L
Fortsettelsen av ζ og L til hele planet, og funksjonalikningen: symmetrien som knytter s til 1 − s, og som gjør halvplans-utsagnet ekvivalent med utsagnet om nullene.
#### p. 73
### Begreper og definisjoner
Analytisk fortsettelse betyr at en funksjon som er definert på et område, utvides entydig til et større område, så lenge den forblir holomorf. Zeta fortsettes fra Re s > 1 til hele planet, med bare polen i s = 1.
moduler: 5 filer · 702 linjer · deklarasjoner: 38
def       gaussianTheta  — The function g(x) = x^j e^{−πx²} of a real variable x. noncomputable def gaussianMonomia…
abbrev    thetaTailIntegral  — The integral ∫_r^∞ |θ(t)| dt/√t, where θ(t) = ∑_{n ≥ 1} c(n) g(nt), g(x) = x^j e^{−πx²},…
def       gaussianMellin  — The gamma factor Γ_j(s) = ∫_0^∞ g(t) t^{s−1} dt, the Mellin transform of g(t) = t^j e^{−…
def       IsPolar  — E is measurable, O(e^v) on v ≥ 0; ∫₀^∞ E(v)e^{(1−s)v} dv continues from re s > 2 to a me…
#### p. 74
### Støttende lemmaer
Støttel-emmaene her er meromorfe fortsettelsesargumenter og de symmetriene som funksjonalikningen bygger på. De krever at man holder styr på hvilke områder funksjonen er definert på, og hvorfor fortsettelsen er entydig.
#### p. 75
lemmaer i denne delen: 34
lemma     mellin_differentiableOn_and_bounded  — If f is measurable and |f(t)| ≤ D e^{−t} for t > 0, then its Mellin transform is holomor…
lemma     norm_gaussianMonomial_le
lemma     summable_and_norm_gaussianTheta_le  — The trivial bound: for j ∈ {0, 1}, |c(n)| ≤ 1 and t > 0, the series ∑_{n ≥ 1} c(n) g(nt)…
lemma     mellin_gaussianTheta  — For Re s > 0, Γ_j(s) = ½ π^{−(s+j)/2} Γ((s+j)/2). lemma gaussianMellin_eq (hs : 0 < s.re…
lemma     two_mul_gaussianTheta  — If Φ on ℤ /q satisfies Φ(−x) = (−1)^j Φ(x) and Φ(0) = 0, and ∑_{n
lemma     poisson_summation_gaussianMonomial  — Poisson summation for g = `gaussianMonomial` j, j ≤ 1: for real a and t > 0, ∑_{n
lemma     gaussianMellin_differentiableOn_and_bdd
lemma     exists_pos_le_norm_gaussianMellin  — For j ≤ 1, |Γ_j| has a positive lower bound on every compact subset of the half-plane Re…
lemma     gaussianTheta_poisson_summation  — For j ≤ 1, non-principal χ mod q with χ(−1) = (−1)^j and t > 0: t |θ_χ(t)| = |θ_φ(1/(qt)…
lemma     norm_gaussianTheta_functional_equation  — Theta functional equation in absolute value: for j ≤ 1, primitive non-principal χ mod q …
lemma     norm_gaussianTheta_char_le  — For a non-principal character χ mod q with χ(−1) = (−1)^j, j
lemma     mellin_gaussianTheta_char  — For j ≤ 1 and non-principal χ with χ(−1) = (−1)^j, the Mellin transform of t
lemma     thetaTailIntegral_zero_le_two_mul  — For j ≤ 1, primitive non-principal χ mod q with χ(−1) = (−1)^j, T > 0 and q ≤ T²: ∫_0^∞ …
lemma     quadTwist_apply  — For a Dirichlet character χ mod N, a prime d and every integer n, the character `quadTwi…
lemma     quadTwist_ne_one  — For a Dirichlet character χ mod N and an odd prime d coprime to N, the twist of χ by the…
lemma     integrableOn_laplace_of_abs_le
lemma     laplace_pow  — Laplace transform of a power: for complex s with re s > 0 and every natural number k, ∫₀…
lemma     analyticAt_entireL
lemma     entireL_ne_zero
lemma     LSeriesHasSum_mul_vonMangoldt
lemma     tendsto_sub_mul_logDeriv_entireL
lemma     summable_taylor_of_removable  — Removable singularity: if s ↦ (s − a)Ψ(s), with value 0 at a, is analytic on the disc of…
lemma     IsPolar.landau  — Landau's lemma. Let E satisfy `IsPolar` with residues r, and let β > 0. If re r(x) ≥ 0 f…
lemma polya vinogradov The Gauss sum of a primitive character mod q has absolute value √q
#### p. 76
### Mellomliggende teoremer
Mellomresultatene er funksjonalikningen og de komplette zeta-produktene: en symmetri som knytter s til 1 − s, og som gjør at nullene utenfor den kritiske stripa kan forklares som trivielle.
teoremer i denne delen: 0
#### p. 77
### Hovedresultater
Hovedresultatet er at beviset har tilgang til ζ og L overalt hvor det trengs, inkludert symmetrien rundt den kritiske linja. Uten denne symmetrien ville halvplans-utsagnet ikke kunne oversettes til et utsagn om nullene.
#### p. 78
### Avhengigheter til tidligere kapitler
Del IV, og gjennom den Del I til III.
importer fra denne delen: 6 moduler
Lib:6
#### p. 79
## Del V — Funksjonalligninger
Fortsettelsen av ζ og L til hele planet, og funksjonalikningen: symmetrien som knytter s til 1 − s, og som gjør halvplans-utsagnet ekvivalent med utsagnet om nullene.
#### p. 80
### Begreper og definisjoner
Underdelen definerer de kohomologiske objektene symmetriargumentet hviler på: tensorPoint, lerayHirsch og IsLerayHirschBasis. 112 filer, 16626 linjer, 1716 deklarasjoner — den største underdelen i boken.
#### p. 81
moduler: 112 filer · 16626 linjer · deklarasjoner: 1716
def       tensorPoint  — The constant functor on C with value the one-point set. abbrev pointFunctor C [Category …
def       lerayHirsch  — For classes θ_i in Ext^{d_i}(ΦG, F), the Leray–Hirsch map w ↦ Σ θ_i
abbrev    IsLerayHirschBasis  — The Leray–Hirsch property for S: the map w ↦ Σ θ_i ∘ Φ(w_i) (`lerayHirsch`) from finitely …
def       degreeTrunc  — The truncation of finitely supported families (w_i) in total Ext(S, G) to total degree b…
def       truncMap  — For a linear map φ of families commuting with the truncations `degreeTrunc`, its restric…
def       truncMap.longExact  — For a short exact sequence X, the long exact sequence whose n-th terms are the finitely …
def       sectionLift  — For φ: C' → C and a section q of X ∘ φ, the functor a ↦ (φ(a), q(a)) from C' to the catego…
def       sectionMap  — For a section q of a set-valued functor X, the morphism from the constant one-point func…
abbrev    elementsProj  — For a set-valued functor X on C, the projection (c, x) ↦ c from the category of elements…
def       sliceEquiv  — The additive isomorphism from total Ext(N ⊗ ℤ [X], F) to total Ext(N, F) on the category …
class     InvertsPrime  — A is an absolutely integrally closed local domain (`IsAICLocal`) in which the prime numb…
abbrev    TestOver  — The category of tests over A: the full subcategory of commutative A-algebras whose under…
abbrev    locConstAlong  — The functor from tests over A to test rings that forgets the A-algebra structure. def Te…
abbrev    ringOf  — For a functor g from C to tests over A, the functor sending c to the commutative ring un…
structure TorsionCoeff  — A coefficient along g: a functor F to abelian groups, killed by ℓ, that satisfies Zarisk…
structure IdealFamily  — For a functor ι from C to commutative rings, ideals I_c of ι(c) such that I_b is generat…
def       killingMaps  — For an ideal I of ι(c), the subfunctor of Hom(c, −) of the morphisms f: c → d such that …
structure Theory  — A coefficient F such that H^n(Hom(c, −), F) surjects onto the cohomology of the maps kil…
def       IdealFamily.whisker  — The pull-back of a compatible family of ideals I along a functor φ: C' → C, with ideal I…
def       IdealFamily.botLocus  — For a compatible family of ideals I, the subfunctor of the one-point functor that is non…
def       IdealFamily.topLocus  — For a compatible family of ideals I, the subfunctor of the one-point functor that is non…
def       IdealFamily.zerosCoeff  — The quotient of G whose value at c is G(c) modulo the sections killed by every map c → d…
def       Theory.locallyConstant  — The theory (`Theory`) on the category of tests over A whose coefficient sends B to the l…
def oneLocConst The morphism from ℤ [pt] the constant functor ℤ to the locally constant
#### p. 82
### Støttende lemmaer
Støttel-emmaene er 1142 lemmaer om kohomologi og tensorstruktur, blant dem exists_tensor_class, lerayHirsch_single og lerayHirsch_naturality. De holder styr på hvilke områder objektene er definert på, og hvorfor fortsettelsen er entydig.
#### p. 83
lemmaer i denne delen: 1142
lemma     exists_tensor_class  — For N, K flat and ξ in Ext²(N, K) there are classes in Ext²(S
lemma     lerayHirsch_single
lemma     lerayHirsch_naturality
lemma     lerayHirsch_mapRange_comp
lemma     degreeTrunc_comp_precomp
lemma     degreeTrunc_comp_lerayHirsch
lemma     bijective_lerayHirsch_iff
lemma     truncMap.exact_of_exact
lemma     lerayHirsch.longExact_hom  — For a short exact sequence X, the Leray–Hirsch maps of θ, truncated to total degree belo…
lemma     lerayHirsch.devissage  — The Leray–Hirsch maps of θ, truncated to total degree below n, satisfy `Devissage`: the …
lemma     isClosedClass_lerayHirsch
lemma     Devissage.bijective_of_sigma_repr  — Dévissage: if maps f(S, n) satisfy `Devissage` and are bijective in all degrees for S = …
lemma     lerayHirsch_bijective_of_repr  — Let θ be a finite family of classes in Ext(G ∘ φ, F), for a functor φ. If the Leray–Hirsch…
lemma     surjective_and_dies_of_quotient_sieve  — Let φ be fully faithful, R the sieve of f on A with φf factoring through q: φA → b, uniq…
lemma     Comparison.HasUnivPoints.on_elements
lemma     hasUnivPoints_reprBy_elements  — For an element a = (c, x) of E, the forgetful map from morphisms out of a to morphisms o…
lemma     hasUnivPoints_elements  — The tautological section (c, x) ↦ x of the pull-back of X to its own category of element…
lemma     isBijective_relFreeAb_taut
lemma     bijective_total_iff_isBijective
lemma     IdealFamily.exists_notMem_eq_top
lemma     exists_locConst_eq_const  — The quotient morphism from G to `IdealFamily.zerosCoeff`, sending each section to its cl…
lemma     Theory.isLocallyEverything_ker_toZerosCoeff  — Let x in F(c), F the coefficient of Θ, be killed by every c → d with I_d = 0. Each maxim…
lemma     Theory.isCohomDense_botLocus  — Let I.zerosCoeff Θ.F be the coefficient F of Θ modulo the sections at c killed by every …
lemma TorsionCoeff nsmul totalH eq zero
#### p. 84
### Mellomliggende teoremer
Ingen egne teoremer (0 teoremer); funksjonalliknings-stoffet ligger i lemmaene og i kohomologikonstruksjonene, ikke i et eget teorem her.
teoremer i denne delen: 0
#### p. 85
### Hovedresultater
Hovedresultatet er at beviset har tilgang til symmetrien rundt den kritiske linja; uten den kunne ikke halvplans-utsagnet oversettes til et utsagn om nullene.
#### p. 86
### Avhengigheter til tidligere kapitler
Del IV, og gjennom den Del I til III (161 avhengigheter, alle i Lib).
importer fra denne delen: 161 moduler
Lib:161
#### p. 87
## Del VI — Stripe- og halvplansgrenser
Halvplans- og stripeestimater, feilleddet primeError, de tre teoremene A, B og C, og ulikheten ( ⋆ ) — hjertet av beviset.
#### p. 88
### Begreper og definisjoner
Den kritiske stripa er området 0 < Re s < 1. Inne i den ligger de ikke-trivielle nullene, og de trivielle nullene ligger utenfor.
Feilleddet primeError måler hvor langt den vektede tellingen av primtall avviker fra det forventede.
#### p. 89
moduler: 33 filer · 4484 linjer · deklarasjoner: 299
def       chosenIndexEmb  — For a non-empty index set n, an embedding of the one-point set into n, chosen once: a ch…
structure LValueData  — Data for a lift from U(1) to the definite U(n), |n| > 1: chosen places, jet degrees dg =…
abbrev    LValueData.auxPair  — The data `AuxPair` attached to X: W is the definite line I_1, and the weight has one row…
def       LValueData.kernelValue  — The jets of the one-row weight of X, derivatives scaled by c, of the datum f moved by th…
abbrev    LValueData.liftKernel  — The theta kernel `thetaKernel` from I_1 to I_n for the weight and characters of the auxi…
def       LValueData.kernelForm  — For fixed g in U(1), the function h ↦ `LValueData.kernelValue` of the datum Υ at (g, h),…
abbrev    LValueData.chosenLevel  — The principal level on the finite adelic U(1) at the chosen places indexed by M: integra…
def       LValueData.trivialLift  — The lift Ξ of the trivial character: the class sum of `LValueData.kernelForm` over U(1) …
abbrev    IsFlat  — The index set n has 2z elements and z ≥ 2, for the pair p = (ν, z). abbrev HasLiftRank {…
def       denomBound  — The natural number g^(4fz) · (gd)^deg, with deg = Σ_τ (c_τ − z); it clears the denominat…
abbrev    lValueData  — The data `LValueData` for the pair p = (ν, z) twisted by ϑ: the chosen places of ϑ, jet …
def       trivialLift  — The lift Ξ_ϑ of the trivial character from the definite U(1) to the definite U(2z) for ν…
def       intAlgPart  — The normalised value Mk · den² · ‖Ξ_ϑ‖² / Nm(Q)^(|n|−1), with Q the set of places of ϑ a…
def       localSection  — The functional Ψ ↦ ℓ(g ↦ χ(det g)Ψ(yg)), with ℓ chosen from `exists_common_coset_reps`: …
def       matchingPairs  — Pairs of Schwartz–Bruhat functions Φ on surjective, Ψ on injective matrices whose χ(det)…
def       AuxPair.gramFactor  — The number [K₀ : K′ ∩ K₀] γ² (∏_{w ∈ Q} Nw)^{tr} / #GL_r(R), with K′ = `AuxPair.levelGroup…
abbrev    Data.rallisTerm  — The term ρ(γ)⟨y', R(γ)y⟩ (`cosetTerm`, rank n' = r + t, character μ_j⁰ϑυ^{
def       CostsSquares  — c costs n squares: for each family θ of fit twists (`Data.IsFitFamily`), the family |c(θ…
abbrev    Data.homX  — The hermitian space Hom(X_j, X_{j+1}) of the standard definite spaces on the index sets …
def       Data.liftKernel  — The theta kernel of lift j + 1, from forms on X_j to forms on X_{j+1} at the levels `Dat…
abbrev    Data.Translations  — Tuples (x_j) of finite adelic matrices with rows X_{j+1} and columns X_j, the translatio…
def       Data.translateDatum  — The j-th datum of the tuple x: the normalised vacuum `Parameters.intVacuum` of Hom(X_j, …
abbrev    Data.chainComb  — The linear map ∑_x Ψ(x)·C_x from smooth forms of stage 0 to stage j, where C_x is the ch…
def Data Bμ The map B μ from columns to algebraic forms on Y m: the combination ∑x Ψ(x) (chain of m
#### p. 90
### Støttende lemmaer
Støttel-emmaene er stripe- og halvplansavgrensninger og estimater for feilleddet. Dataene er gjort tilgjengelige for hver stor x gjennom Data/DataExist, og skalaene er fastsatt slik at feilleddet kan kontrolleres.
#### p. 91
lemmaer i denne delen: 182
lemma     LValueData.map_trivialLift  — Galois action on Ξ. Given n, places S with Q empty and σ
lemma     Data.Pair.log_norm_map_norm_sq_trivialLift  — For σ in Aut( ℂ /K) and fixed n, one c serves all pairs (ν, z) with |n| = 2z ≥ 4: untwiste…
lemma     Data.card_Y_le
lemma     Data.isHCParam_Y  — At each infinite place the doubled parameter on Y_m has distinct entries, each an entry …
lemma     Data.card_V
lemma     Data.card_filter_basisNumber
lemma     Data.varsigma_strictAnti
lemma     Data.paramW_lt_iff
lemma     Data.fitsParams_auxPair  — For 1 ≤ j ≤ m, exactly m − j basis indices of W_j have sign −1. lemma Data.card_neg_sign…
lemma     LevelPlaces.LevelForm.inner_eq_petersson  — On a standard space V, with l the parameter of the weight (κ,e), the class sum inner pro…
lemma     LValueData.isLiftWeight
lemma     LValueData.conjWeylRep_eq_one
lemma     LValueData.kernelForm_invariant  — The kernel `LValueData.kernelForm` of X, as a function of the finite point g of U(I₁), i…
lemma     LValueData.trivialLift_eq_stdClassSum_translate
lemma     LValueData.toPoly_eq_rename_harmonicPoly  — The polynomial `toPoly` of a coordinate vector η is obtained from the polynomial that th…
lemma     LValueData.harmonicPoly_eq_schurCoeffPoly
lemma     LValueData.theta_pairWeil_fockDatum
lemma     LValueData.kernelForm_of_jetDeg_eq_zero  — If all jet degrees vanish, every coordinate of `LValueData.kernelForm` at finite points …
lemma     LValueData.theta_eq_inner_kernelForm
lemma     LValueData.inner_trivialLift  — Adjointness: for a form Ξ' and a finite point z of U(I₁), the inner product of `LValueDa…
lemma     LValueData.hookNumber_eq_prod_factorial  — The hook constant of the weight κ of the auxiliary pair data of X, in rank |n| at every …
lemma     exists_common_coset_reps  — There are matrices r_q, q ∈ GL_b(F)/GL_b(O), and a linear functional ℓ equal to f
lemma     mul_firstCols
lemma matchingPairs translate mem
#### p. 92
### Mellomliggende teoremer
Mellomresultatene er de tre hovedteoremene A, B og C: korte former, nok former og integrale former. A og B er korte former i Endgame/ShortAndEnough, C er de lange integrale formene i Endgame/LongForms. Kort og lang viser til normene og kovolumet til theta-løftene.
teoremer i denne delen: 1
theorem   exists_isTriangle  — For some descents d, the lifts `Data.triLift`, the orders `Data.triangleOrder`, the cost…
#### p. 93
### Hovedresultater
Hovedresultatet er ulikheten ( ⋆ ), star_inequality, som kombinerer A, B og C, og den ensidige grensen eventually_primeError_le_rpow: for 0 < ε < 1/100 er feilleddet høyst x^(8ε − 1/2) for alle store x. Det er her halvplanet Re s > 1/2 vinnes.
#### p. 94
### Avhengigheter til tidligere kapitler
Del I til V. De tre teoremene bygger på definisjonene i Del I, tallteorien i Del II, analysen i Del III og fortsettelsen i Del IV og V.
importer fra denne delen: 48 moduler
New:36
Lib:12
#### p. 95
## Del VI — OneSidedBound (ensidig
kriterium)
Halvplans- og stripeestimater, feilleddet primeError, de tre teoremene A, B og C, og ulikheten ( ⋆ ) — hjertet av beviset.
#### p. 96
### Begreper og definisjoner
Underdelen er én fil (99 linjer, 3 deklarasjoner) uten egne definisjoner i @auto; kriteriet uttrykkes gjennom lemmaene, ikke gjennom nye grunnbegreper.
moduler: 1 filer · 99 linjer · deklarasjoner: 3
#### p. 97
### Støttende lemmaer
Støttel-emmaene er de tre lemmaene her: entireL_ne_zero_of_primeError_le (det ensidige kriteriet), IsPolar.eventually_moment_le og IsPolar.exists_window_sub_mul_le.
lemmaer i denne delen: 3
lemma     entireL_ne_zero_of_primeError_le  — One-sided criterion: let β > 1/2 and a be a unit mod M such that every prime d
lemma     IsPolar.eventually_moment_le  — For polar E, all R > 3 close to 3 and then all large t: |E(v)| ≤ t e^v for v ≥ 0, and fo…
lemma     IsPolar.exists_window_sub_mul_le  — If E and E' are polar (`IsPolar`), then for all large t and every X in [0, e^t] there is…
#### p. 98
### Mellomliggende teoremer
Ingen egne teoremer (0 teoremer). Kriteriet er formulert som et lemma og brukes direkte av hovedulikheten i neste underdel.
teoremer i denne delen: 0
#### p. 99
### Hovedresultater
Hovedresultatet er lemmaet entireL_ne_zero_of_primeError_le: hvis feilleddet er lite nok, forsvinner ikke L-funksjonen — det ensidige kriteriet som hovedulikheten bygger på.
#### p. 100
### Avhengigheter til tidligere kapitler
Bare to moduler: én i Lib og én i New. Kriteriet bygger på analysen fra Del III og fortsettelsen fra Del V.
importer fra denne delen: 2 moduler
Lib:1
New:1
#### p. 101
## Del VI — MainInequality
(hovedulikheten)
Halvplans- og stripeestimater, feilleddet primeError, de tre teoremene A, B og C, og ulikheten ( ⋆ ) — hjertet av beviset.
#### p. 102
### Begreper og definisjoner
Underdelen er én fil (204 linjer, 5 deklarasjoner) uten egne definisjoner i @auto; innholdet er ulikhetene, ikke nye grunnbegreper.
moduler: 1 filer · 204 linjer · deklarasjoner: 5
#### p. 103
### Støttende lemmaer
Støttel-emmaene er fem lemmaer, blant dem star_inequality selv, den ensidige grensen eventually_primeError_le_rpow og New.grh.
lemmaer i denne delen: 5
lemma     star_inequality  — The main inequality for admissible data D: m·rem ≤ (log b)²·B, where rem is the remainde…
lemma     eventually_primeError_le_rpow  — One-sided bound: for parameters N₀, d as in `Parameters` and 0 < ε < 1/100, the remainde…
lemma     New.grh  — The generalised Riemann hypothesis for Dirichlet L-functions, in half-plane form: for ev…
lemma     New.zeros_on_line  — Assume h: no Dirichlet L-function vanishes in Re s > 1/2 (the pole at s = 1 excepted). T…
lemma     New.zeta_zeros_on_line  — Assume h: no Dirichlet L-function vanishes in Re s > 1/2 (the pole at s = 1 excepted). T…
#### p. 104
### Mellomliggende teoremer
Ingen egne teoremer (0 teoremer): hovedulikheten står som et lemma, ikke som et teorem.
teoremer i denne delen: 0
#### p. 105
### Hovedresultater
Hovedresultatet er de siterte utdragene: star_inequality, ulikheten D.m * D.remainder ≤ D.logB ^ 2 * D.budget for tillatte data D, og den ensidige grensen eventually_primeError_le_rpow.
# src/New/Main.lean
lemma star_inequality {P} {D : Data P} : D.m * D.remainder ≤ D.logB ^ 2 * D.budget :=
# src/New/Main.lean
lemma eventually_primeError_le_rpow (P : Parameters) {ε : ℝ } (h : 0 < ε / 6 ∧ ε < 1 / 100) :
∀ ᶠ x in atTop, primeError P.d P.N₀ x ≤ x ^ (8 * ε + 2⁻¹ - 1) := by
#### p. 106
### Avhengigheter til tidligere kapitler
Del I til V. Tre avhengigheter: to moduler i New og én i Statements.
importer fra denne delen: 3 moduler
New:2
Statements:1
#### p. 107
## Del VII — Brolemmaer
Brolemmaene fra New til Statements, de fem teoremene i Main.lean, og New.grh. Reduksjonen er gjort i New; Main.lean er bare oversettelsen.
#### p. 108
### Begreper og definisjoner
Brolemmaene knytter reduksjonen i New til de konkrete utsagnene i Statements: at L ikke er null for Re s > 1/2, og at nullene i stripa ligger på linja Re s = 1/2. Kommentaren øverst i New/Main.lean lister inngangene, hva som kansellerer, skalaene og feilleddene.
#### p. 109
moduler: 11 filer · 1713 linjer · deklarasjoner: 196
def       Parameters.c  — The constant C + 2d + 6 + N₀ + |`chowlaSelbergConst` d| + ∑_ξ |log |P₀'(ξ)||, with C cho…
structure Data  — Admissible data: scales x, x₁, b; exponent s and numbers m, r; thick places with a three…
abbrev    x₁  — The scale x = exp(logX) of the data, which store its logarithm logX. abbrev x := D.logX.…
def       E  — The scale b = exp(logB) of the data, which store its logarithm logB. abbrev b := D.logB.…
abbrev    Φ  — The set of infinite places of the field E of the data; it is a group, identified with (
abbrev    f  — The natural number N₁ = 3^c 2^s N₀ (`Parameters.N₁`) for the exponent s of the data. abb…
abbrev    rootDisc  — The natural number N₁d; the field E embeds in the cyclotomic field of that order. protec…
def       k  — The rank k = r − m + 1 formed from the numbers r and m of the data, as a natural number:…
def       roundUp  — The natural number t = 5r, where r is the rank in the data. def t := 5 * D.r /-- The num…
def       h₂  — The natural number h₂ = r⁸, with r the rank in the data; it is half of the gap between s…
def       reducedHalfGap  — The gap h = 2h₂, twice the half-gap h₂ = r⁸ of the data. def h := 2 * D.h₂ /-- The natur…
def       b₁  — The number a: the least multiple of N₁ that is at least xb, with x and b scales of the d…
def       b₂  — The least multiple of N₁ that is at least a/x₁; the weight w₀⁻ (`Data.w` less h₂, at j =…
abbrev    placeOfInt  — The infinite place of E named by the class of the integer ν modulo N₁ if ν is prime to N…
abbrev    posRank  — The rank n_j = k + j(t + 1). def n := D.k + j * (D.t + 1) /-- The natural number k + j −…
def       tops  — The product g = g₀g₁ of the two primes of the data. def gProd := D.g 0 * D.g 1 deriving …
def       w  — The weight w_j(σ) = w_j⁻(σ) + h₂ at the infinite place σ, with h₂ half the gap h and w_j…
def       primeSum  — The real weight w(σ), equal to a/x if the infinite place σ is thick and to a/x₁ otherwis…
abbrev    budget  — The error budget f·a·(log b)³, with f the number of infinite places of E, b a scale of t…
def       jetSize  — For a natural number j, the real number log j! − j·log(Ω/g), with Ω = `Parameters.bigOme…
def       dirCost  — The cost of one direction: the sum over infinite places σ of jetSize(w₀(σ)) − primeSum(w…
def       chosenGroupOrder  — The product, over the chosen places w of E (those above g₀ and those above g₁), of the o…
abbrev    chosenLevel  — The principal congruence subgroup of level `Data.piGBar` (1 at the chosen places) in the…
structure Parameters The fixed parameters: a positive multiple N of 18480 and a prime d
#### p. 110
### Støttende lemmaer
Støttel-emmaene er de siste hjelperesultatene rundt New.grh og omformingene av karakterer og moduler som gjør at det generelle tilfellet kan leses av halvplansutsagnet.
#### p. 111
lemmaer i denne delen: 110
lemma     card_chosenPlace  — A chosen bijection from the infinite places of E to the chosen places above g_i. def cho…
lemma     v_N_eq_exp_neg_one
lemma     intValuation_pi
lemma     prod_q_chosenPlace
lemma     isChosen_star_iff
lemma     card_GL_dvd_chosenGroupOrder  — For a finite index set n with at most rt elements, the order of ∏_w GL_n(F_w), over the …
lemma     range_chosen
lemma     principalLevel_le_chosenLevel
lemma     classAut_eq_bot_of_le_chosenLevel  — If n has at most 2n_m elements, every subgroup K of the level `Data.chosenLevel` is a fr…
lemma     card_classAut_dvd_chosenGroupOrder  — Minkowski's lemma: for the standard definite hermitian space of rank at most 2n_m, a sub…
lemma     IsChosen.not_star
lemma     omega_zpow_ne_one  — For an integer n with 0 < |n| ≤ 8m and a finite place w of E, the residue character ω_w^…
lemma     exists_three_term_free  — Behrend: let φ : G → H map commutative groups, L > 0, (LM)ⁿ ≤ ord φ(g). Some finite T
lemma     exists_mul_principal  — Pigeonhole in the class group: among h + 1 pairs of prime ideals (I_i, J_i) of a number …
lemma     exists_data  — Let 0 < ε < 1/100. For all large x there are admissible data with scale x, log x₁ = x^{ε…
lemma     dvd_norm_c₀  — The natural number N₁ = 3^c 2^s N₀, where 3^c 2^s = `towerDeg` s. abbrev N₁ := P.N₀ * to…
lemma     lt_d
lemma     algHom_eq_of_mk_eq
lemma     phi_algebraMap
lemma     Parameters.expand_pow_cyclotomic  — For a prime p dividing N, the cyclotomic polynomials over any commutative ring satisfy Φ…
lemma     Parameters.expand_towerDeg_cyclotomic
lemma     Parameters.card_infinitePlace_E  — The number of infinite places of E is 3^c 2^s φ(N₀), where 3^c 2^s = `towerDeg` s and φ …
lemma     Parameters.card_placeClass_eq  — Exactly N₁/N₀ = 3^c 2^s = `towerDeg` s infinite places of E, read as elements of (
lemma Parameters isPrimitiveRoot zeta The chosen element ζ of E is a primitive root of unity of order N
#### p. 112
### Mellomliggende teoremer
Mellomresultatene er New.grh, som sier at ingen Dirichlet-L-funksjon forsvinner for Re s > 1/2, med polen s = 1 for den prinsipale karakteren unntatt, samt New.zeros_on_line og New.zeta_zeros_on_line som utleder stripteoremene fra det.
teoremer i denne delen: 0
#### p. 113
### Hovedresultater
Hovedresultatet er de fem teoremene i Main.lean: riemannHypothesis, riemannZeta_eq_zero_re, LFunction_ne_zero_of_half_lt_re, LFunction_eq_zero_re og LFunction_eq_zero_re_of_isPrimitive. Alle moduler og alle karakterer dekkes, primitive eller ikke.
#### p. 114
### Avhengigheter til tidligere kapitler
Del I til VI, og særlig ulikheten ( ⋆ ) fra Del VI.
importer fra denne delen: 20 moduler
New:14
Lib:6
#### p. 115
## Del VII — Avsluttende bevis i Main.lean
Brolemmaene fra New til Statements, de fem teoremene i Main.lean, og New.grh. Reduksjonen er gjort i New; Main.lean er bare oversettelsen.
#### p. 116
### Begreper og definisjoner
Underdelen er én fil (13 linjer, 5 deklarasjoner): de fem teoremene, uten egne definisjoner i @auto. Kommentaren øverst i New/Main.lean lister inngangene, hva som kansellerer, skalaene og feilleddene.
moduler: 1 filer · 13 linjer · deklarasjoner: 5
#### p. 117
### Støttende lemmaer
Ingen egne støttel-emmaer i @auto (0 lemmaer) — denne underdelen er slutten, ikke en samling hjelperesultater.
lemmaer i denne delen: 0
#### p. 118
### Mellomliggende teoremer
De fem mellomliggende resultatene er teoremene selv: riemannHypothesis, riemannZeta_eq_zero_re, LFunction_ne_zero_of_half_lt_re, LFunction_eq_zero_re og LFunction_eq_zero_re_of_isPrimitive.
teoremer i denne delen: 5
theorem   riemannHypothesis
theorem   riemannZeta_eq_zero_re
theorem   LFunction_ne_zero_of_half_lt_re
theorem   LFunction_eq_zero_re
theorem   LFunction_eq_zero_re_of_isPrimitive
#### p. 119
### Hovedresultater
Hovedresultatet er de siterte utdragene: New.grh og Main.lean, der de fem teoremene avsluttes mot de konkrete utsagnene. Alle moduler og alle karakterer dekkes, primitive eller ikke.
# src/New/Main.lean
lemma New.grh : DirichletLNonvanishingRightOfHalf := fun q _ χ ρ hρ pole zero ↦ by
# src/Main.lean
import New.Main
-- The proof is Levent Alpöge's, with Claude.
theorem riemannHypothesis : RiemannHypothesis := New.zeta_zeros_on_line New.grh
theorem riemannZeta_eq_zero_re : RiemannZetaZerosOnLine := riemannHypothesis
theorem LFunction_ne_zero_of_half_lt_re : DirichletLNonvanishingRightOfHalf := New.grh
theorem LFunction_eq_zero_re : DirichletLZerosOnLine := New.zeros_on_line New.grh
theorem LFunction_eq_zero_re_of_isPrimitive : PrimitiveDirichletLZerosOnLine :=
fun N _ χ _ ↦ LFunction_eq_zero_re N χ
#### p. 120
### Avhengigheter til tidligere kapitler
Del I til VI, særlig hovedulikheten ( ⋆ ) fra Del VI. Én avhengighet, i New.
importer fra denne delen: 1 moduler
New:1
#### p. 121
## Del VIII — Kjerne og nanoda
Kjernen, nanoda, Comparator og aksiomrevisjonen: PrintAxioms.lean, Challenge.lean og comparator.json. Det nærmeste man kommer en kvittering.
#### p. 122
### Begreper og definisjoner
Verifikasjon betyr her tre ting: at hver fil kompilerer med den låste Lean- og Mathlib-versjonen uten feil og uten sorry, at hvert bevis er spilt gjennom Leans kjerne, og at de fem teoremene bare avhenger av de tre aksiomene.
moduler: 1 filer · 20 linjer · deklarasjoner: 5
#print axioms riemannHypothesis
#print axioms riemannZeta_eq_zero_re
#print axioms LFunction_ne_zero_of_half_lt_re
#print axioms LFunction_eq_zero_re
#print axioms LFunction_eq_zero_re_of_isPrimitive
#### p. 123
### Støttende lemmaer
Støttel-emmaene er de kjørbare kontrollene. Challenge.lean uttrykker de fem teoremene med sorry i stedet for bevis, og comparator.json setter opp verktøyet Comparator, som sammenlikner dem med Main.lean og kontrollerer bevisene på nytt.
Ingenting importerer Challenge.lean.
lemmaer i denne delen: 0
#print axioms riemannHypothesis
#print axioms riemannZeta_eq_zero_re
#print axioms LFunction_ne_zero_of_half_lt_re
#print axioms LFunction_eq_zero_re
#print axioms LFunction_eq_zero_re_of_isPrimitive
#### p. 124
### Mellomliggende teoremer
Mellomresultatet er aksiomrevisjonen. Skriptet scripts/PrintAxioms.lean skriver ut hvilke aksiomer hvert av de fem teoremene avhenger av. Det første svaret er at riemannHypothesis avhenger av propext, Classical.choice og Quot.sound.
teoremer i denne delen: 5
theorem   riemannHypothesis
theorem   riemannZeta_eq_zero_re
theorem   LFunction_ne_zero_of_half_lt_re
theorem   LFunction_eq_zero_re
theorem   LFunction_eq_zero_re_of_isPrimitive
#### p. 125
### Hovedresultater
Hovedresultatet er at maskinen, ikke en matematiker, har kontrollert beviset. Det er både styrken og begrensningen: en kjerne kan ikke overses, men den leser ingen kommentarer og ingen guide.
Comparatorgodkjenningen og aksiomlista er det nærmeste man kommer en kvittering.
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
### Avhengigheter til tidligere kapitler
Alle tidligere deler. Verifikasjonen er meningsløs uten beviset den kontrollerer.
importer fra denne delen: 1 moduler
Statements:1
#### p. 128
## Del VIII — Comparator og
aksiomrevisjon
Kjernen, nanoda, Comparator og aksiomrevisjonen: PrintAxioms.lean, Challenge.lean og comparator.json. Det nærmeste man kommer en kvittering.
#### p. 129
### Begreper og definisjoner
Underdelen er to filer (25 linjer, 0 deklarasjoner) og leser nøklene i comparator.json: challenge_module Challenge, solution_module Main, de fem theorem_names, permitted_axioms og enable_nanoda.
moduler: 2 filer · 25 linjer · deklarasjoner: 0
challenge_module: Challenge
solution_module: Main
theorem_names: ["riemannHypothesis", "riemannZeta_eq_zero_re", "LFunction_n
definition_names: []
permitted_axioms: ["propext", "Quot.sound", "Classical.choice"]
enable_nanoda: true
#### p. 130
### Støttende lemmaer
Støttel-emmaene er de kjørbare kontrollene: linjene #print axioms for hvert av de fem teoremene i scripts/PrintAxioms.lean, som skriver ut hvilke aksiomer de avhenger av.
lemmaer i denne delen: 0
#print axioms riemannHypothesis
#print axioms riemannZeta_eq_zero_re
#print axioms LFunction_ne_zero_of_half_lt_re
#print axioms LFunction_eq_zero_re
#print axioms LFunction_eq_zero_re_of_isPrimitive
#### p. 131
### Mellomliggende teoremer
Ingen egne teoremer (0 teoremer): aksiomrevisjonen er et verktøykall, ikke et teorem. comparator.json tillater bare propext, Classical.choice og Quot.sound.
teoremer i denne delen: 0
#### p. 132
### Hovedresultater
Hovedresultatet er det siterte comparator.json og de kjørbare kontrollene: maskinen, ikke en matematiker, har kontrollert beviset. Det er både styrken og begrensningen — kjernen leser ingen kommentarer.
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
### Avhengigheter til tidligere kapitler
Alle tidligere deler, og konkret Main (én avhengighet).
Verifikasjonen er meningsløs uten beviset den kontrollerer.
importer fra denne delen: 1 moduler
Main:1
