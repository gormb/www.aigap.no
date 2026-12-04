#### p. 1
# The Riemann Hypothesis
#### p. 2
## Part I — Foundations
Here the statements and notation are fixed: src/Statements.lean and Mathlib's RiemannHypothesis, the three axioms, and the base types in Lib/General.
#### p. 3
### Concepts and definitions
The proof is written in Lean 4, an interactive proof assistant. Everything is a statement in Lean's type system. The file Statements.lean imports only Mathlib and defines the four statements the proof rests on: RiemannZetaZerosOnLine, DirichletLNonvanishingRightOfHalf, DirichletLZerosOnLine and PrimitiveDirichletLZerosOnLine. The notation is Mathlib's: riemannZeta s is the Riemann zeta function, DirichletCharacter.LFunction χ s is the Dirichlet L-function of the character χ modulo N, and s.re is the real part of the complex number s.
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
### Supporting lemmas
The foundation is three axioms: propext, Classical.choice and Quot.sound.
These are Lean's standard axioms for extensionality, choice and quotients — not mathematical assumptions about primes or the zeta function. Beyond them the proof uses only Mathlib's definitions. The files Lib/Speed.lean and Lib/General/LinearAlgebra/Base.lean set simp lemmas and instance priorities that hold for the whole project; they add no axiom.
#### p. 6
### Intermediate theorems
The goal is already known to Lean: Mathlib has defined RiemannHypothesis. The proof must therefore produce a term of exactly that type, not a private variant. The four definitions in Statements.lean export the result in a form that can be compared mechanically, independently of how the proof itself is written.
#### p. 7
### Main results
The main result of the foundation is that the problem can be stated with complete precision in advance. Before proving anything, one sees exactly what is to be proved, and which words may not be used without a definition. It is this separation of statement from proof that makes the later machine check possible.
Deep dive: keeping the statement and the proof apart is not a formality. It is what lets a reader judge the claim without reading 76,000 lines of proof, and what lets a program decide whether the claim has been met.
#### p. 8
### Dependencies on earlier chapters
None. This is the first layer, and everything else builds on it. Mathlib is the only external dependency, pinned to a fixed commit so the build is reproducible.
#### p. 9
## Part II — Number Theory
Dirichlet characters, primes and multiplicative functions, and the background results in src/Lib missing from Mathlib: ClassField, Cyclotomic, GaloisRep and CM.
#### p. 10
### Concepts and definitions
Dirichlet characters modulo N, the multiplicative group (Z/NZ)*, primes and multiplicative functions. A character χ lifts to every modulus that is a multiple of N, and a character is primitive when it does not factor through a proper divisor. These notions frame both zeta and the L-functions.
#### p. 11
### Supporting lemmas
src/Lib collects background results missing from Mathlib, in the form needed here. It ranges from class field theory (ClassField, Cyclotomic, CM) to Galois representations of eigenforms (GaloisRep), and on to elementary number theory and multiplicative functions. Lib is self-contained: it imports nothing from New.
#### p. 12
### Intermediate theorems
The intermediate layer consists of character bounds and arithmetic lemmas: bounds on sums over units, on Stepanov-style theta lifts, and on the arithmetic behaviour of the moduli involved. They are known in the literature but not in Mathlib, and so must be proved here.
#### p. 13
### Main results
The main result is that all moduli N ≥ 1 and all characters are covered, primitive or not. The proof does not carve out a special case to avoid work: the general form is kept all the way to the final theorem.
Deep dive: the distinction between primitive and non-primitive characters is a place where many expositions cut corners. Here the lifting between moduli must be followed explicitly, because the functional equation only holds in the primitive form.
#### p. 14
### Dependencies on earlier chapters
Part I. Everything here builds on the statements and notation fixed there.
#### p. 15
## Part III — Analysis
Complex numbers, holomorphic functions and the growth and bound estimates the proof needs, gathered in src/Lib/Analytic and its neighbours.
#### p. 16
### Concepts and definitions
Complex numbers, holomorphic and meromorphic functions, norms, growth and bounds. The real part s.re and imaginary part s.im fix a point in the plane, and the regions of convergence are separated by the line Re s = 1 and the critical strip 0 < Re s < 1.
#### p. 17
### Supporting lemmas
src/Lib/Analytic and its neighbours collect complex-analytic results missing from Mathlib, in the form the proof needs. This covers contour integration, holomorphy on domains, and the exact growth estimates that are later summed into an error term.
#### p. 18
### Intermediate theorems
The intermediate results are analytic and integral growth estimates supporting the argument. They are not standalone theorems about zeta but tools: a function that grows in a controlled way can be continued, and an integral that is small can be ignored in the limit.
#### p. 19
### Main results
The main result is an apparatus that makes growth and size measurable. It is this apparatus that later makes it possible to say that the error term is small enough, without computing exact values.
Deep dive: much of the hidden cost lies here. What is 'well known' in a paper is often hundreds of lines in Lean, because every single growth term must be justified explicitly.
#### p. 20
### Dependencies on earlier chapters
Parts I and II. The analysis uses the notation of Part I and the arithmetic inputs of Part II.
#### p. 21
## Part IV — The Riemann Zeta Function
The Riemann zeta function and the Dirichlet L-functions: definitions, convergence and the Euler product, with the objects taken from Mathlib.
#### p. 22
### Concepts and definitions
The Riemann zeta function ζ(s) is defined by the series sum 1/n^s, which converges for Re s > 1. The Dirichlet L-function L(s, χ) is the corresponding series weighted by the character χ. Both are meromorphic with a simple pole at s = 1.
#### p. 23
### Supporting lemmas
The supporting lemmas here are convergence and bound results: where the series converges, how it behaves at the edge of the region of convergence, and how the Euler product ties the series to the primes.
#### p. 24
### Intermediate theorems
The intermediate results include the Euler product, which writes ζ(s) as a product over the primes, and the basic properties of the L-functions: multiplicativity, bounds, and behaviour at the pole.
#### p. 25
### Main results
The main result is that ζ and the L-functions are identified as the objects the rest of the proof talks about, with precise definitions taken from Mathlib.
Nothing has been reworked into a private variant.
Deep dive: that ζ and L are Mathlib's own objects is part of the credibility of the proof. One does not prove a look-alike function but the function itself, as defined in a library many others use too.
#### p. 26
### Dependencies on earlier chapters
Parts I to III. The definitions come from Part I, the inputs from Part II, the apparatus from Part III.
#### p. 27
## Part V — Analytic Continuation
The continuation of ζ and L to the whole plane, and the functional equation: the symmetry relating s to 1 − s, which makes the half-plane statement equivalent to the statement about the zeros.
#### p. 28
### Concepts and definitions
Analytic continuation means that a function defined on one region is extended uniquely to a larger region, as long as it stays holomorphic. Zeta is continued from Re s > 1 to the whole plane, with only the pole at s = 1.
#### p. 29
### Supporting lemmas
The supporting lemmas here are meromorphic continuation arguments and the symmetries the functional equation rests on. They require keeping track of the regions on which the function is defined and of why the continuation is unique.
#### p. 30
### Intermediate theorems
The intermediate results are the functional equation and the completed zeta products: a symmetry relating s to 1 − s, which lets the zeros outside the critical strip be accounted for as trivial ones.
#### p. 31
### Main results
The main result is that the proof has access to ζ and L everywhere it is needed, including the symmetry about the critical line. Without this symmetry the half-plane statement could not be translated into a statement about the zeros.
Deep dive: the functional equation is the bridge between the two forms of the statement. One is about where the function is non-zero, the other about where the zeros lie. That they are equivalent is a theorem, not a definition.
#### p. 32
### Dependencies on earlier chapters
Part IV, and through it Parts I to III.
#### p. 33
## Part VI — The Critical Strip
Half-plane and strip estimates, the error term primeError, the three theorems A, B and C, and the inequality ( ⋆ ) — the heart of the proof.
#### p. 34
### Concepts and definitions
The critical strip is the region 0 < Re s < 1. The non-trivial zeros lie inside it, the trivial ones outside. The error term primeError measures how far the weighted count of primes deviates from its expected value.
#### p. 35
### Supporting lemmas
The supporting lemmas are strip and half-plane bounds and estimates for the error term. The data are made available at every large x through Data/DataExist, and the scales are fixed so that the error term can be controlled.
#### p. 36
### Intermediate theorems
The intermediate results are the three main theorems A, B and C: short forms, enough forms, and integral forms. A and B are short forms in Endgame/ShortAndEnough, C is the long integral forms in Endgame/LongForms. Short and long refer to the norms and the covolume of the theta lifts.
lemma star_inequality {P} {D : Data P} : D.m * D.remainder ≤ D.logB ^ 2 * D.budget :=
#### p. 37
### Main results
The main result is the inequality ( ⋆ ), star_inequality, which combines A, B and C, and the one-sided bound eventually_primeError_le_rpow: for 0 < ε < 1/100 the error term is at most x^(8ε − 1/2) for all large x. This is where the half-plane Re s > 1/2 is won.
Deep dive: this is the heart of the proof. The three theorems describe two ways of counting the same object. That the two ways meet is the inequality ( ⋆ ), and the whole rest of the proof is only to read off what it means for the primes.
#### p. 38
### Dependencies on earlier chapters
Parts I to V. The three theorems build on the definitions of Part I, the number theory of Part II, the analysis of Part III and the continuation of Parts IV and V.
#### p. 39
## Part VII — The Main Theorem
The bridge lemmas from New to Statements, the five theorems of Main.lean, and New.grh. The reduction is done in New; Main.lean is only the translation.
#### p. 40
### Concepts and definitions
The bridge lemmas connect the reduction in New to the concrete statements of Statements: that L is non-zero for Re s > 1/2, and that the zeros in the strip lie on the line Re s = 1/2. The comment at the top of New/Main.lean lists the inputs, what cancels, the scales and the errors.
/-! The inequality ( ⋆ ), an upper bound for weighted non-split primes. For admissible data with
scales x and x ₁ , the product formula and height bounds for twisted volumes show that the normalised
error of the weighted count of non-split primes ≡ 1 mod N ₀ at x, minus that at x ₁ , plus a weight
gives the times the error over all classes at x ₁ , is at most x^(−1/2+O(ε)), and a good choice of x ₁ gives the
one-sided bound x^(8ε−1/2) for the error at x alone. Prime sums bounded by size against divisibility
are known (Chebyshev-order bounds, conditional CM heights, curves over F_q). Related work: Pritske
The Gelfond–Schnirelman method in prime number theory, 2005; Granville–Stark, ABC implies no
zeros, 2000; Bombieri, Counting points on curves over finite fields, Sém. Bourbaki 430, 1973; van
Frankenhuijsen, The Riemann hypothesis for function fields over a finite field, 2008.
No Dirichlet L-function vanishes in Re s > 1/2. For every Dirichlet character χ of any modulus,
L(s,χ) ≠ 0 when Re s > 1/2 (with s ≠ 1 if χ is principal), so by the functional equation the
non-trivial zeros of ζ and of all Dirichlet L-functions lie on Re s = 1/2, which is the Riemann
hypothesis and its generalisation and the final result of the argument. Related work: Bombieri,
#### p. 41
### Supporting lemmas
The supporting lemmas are the last auxiliary results around New.grh and the transformations of characters and moduli that let the general case be read off the half-plane statement.
#### p. 42
### Intermediate theorems
The intermediate results are New.grh, which says that no Dirichlet L-function vanishes for Re s > 1/2, with the pole s = 1 of the principal character excepted, plus New.zeros_on_line and New.zeta_zeros_on_line which derive the strip theorems from it.
lemma New.grh : DirichletLNonvanishingRightOfHalf := fun q _ χ ρ hρ pole zero ↦ by
#### p. 43
### Main results
The main result is the five theorems of Main.lean: riemannHypothesis, riemannZeta_eq_zero_re, LFunction_ne_zero_of_half_lt_re, LFunction_eq_zero_re and LFunction_eq_zero_re_of_isPrimitive. All moduli and all characters are covered, primitive or not.
import New.Main
-- The proof is Levent Alpöge's, with Claude.
theorem riemannHypothesis : RiemannHypothesis := New.zeta_zeros_on_line New.grh
theorem riemannZeta_eq_zero_re : RiemannZetaZerosOnLine := riemannHypothesis
theorem LFunction_ne_zero_of_half_lt_re : DirichletLNonvanishingRightOfHalf := New.grh
theorem LFunction_eq_zero_re : DirichletLZerosOnLine := New.zeros_on_line New.grh
theorem LFunction_eq_zero_re_of_isPrimitive : PrimitiveDirichletLZerosOnLine :=
fun N _ χ _ ↦ LFunction_eq_zero_re N χ
#### p. 44
Deep dive: the five theorems are short because all the work is done in New. Main.lean is a translation, not a proof. That is deliberate: a short ending is easier to verify than a long one.
#### p. 45
### Dependencies on earlier chapters
Parts I to VI, and in particular the inequality ( ⋆ ) from Part VI.
#### p. 46
## Part VIII — Verification
The kernel, nanoda, Comparator and the axiom audit: PrintAxioms.lean, Challenge.lean and comparator.json. The closest thing to a receipt.
#### p. 47
### Concepts and definitions
Verification here means three things: that every file compiles with the pinned Lean and Mathlib versions without errors and without sorry, that every proof is replayed through Lean's kernel, and that the five theorems depend only on the three axioms.
#### p. 48
### Supporting lemmas
The supporting lemmas are the executable checks. Challenge.lean states the five theorems with sorry in place of proofs, and comparator.json sets up the tool Comparator, which compares them with Main.lean and checks the proofs again. Nothing imports Challenge.lean.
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
### Intermediate theorems
The intermediate result is the axiom audit. The script scripts/PrintAxioms.lean prints which axioms each of the five theorems depends on. The first answer is that riemannHypothesis depends on propext, Classical.choice and Quot.sound.
import Main
#print axioms riemannHypothesis
#print axioms riemannZeta_eq_zero_re
#print axioms LFunction_ne_zero_of_half_lt_re
#print axioms LFunction_eq_zero_re
#print axioms LFunction_eq_zero_re_of_isPrimitive
#### p. 51
### Main results
The main result is that a machine, not a mathematician, has checked the proof. That is both the strength and the limitation: a kernel cannot be fooled, but it reads no comments and no guide. The Comparator acceptance and the axiom list are the closest thing to a receipt.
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
}
#### p. 53
Deep dive: the axiom list is short, but it is not empty. Propext, Classical.choice and Quot.sound are not self-evident; they are choices.
That they are few and familiar is what makes the result credible enough to read on.
#### p. 54
### Dependencies on earlier chapters
All earlier parts. Verification is meaningless without the proof it checks.
