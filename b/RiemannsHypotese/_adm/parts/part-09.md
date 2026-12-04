---
part: 9
no: Del IV — Eulerprodukter og egenskaper
en: Part IV — Euler products, properties
dirs: src/Lib/General/NumberTheory
---

## lede
NO: Riemanns zeta-funksjon og Dirichlet-L-funksjonene: definisjoner, konvergens og Eulerprodukt, med objektene hentet fra Mathlib.
EN: The Riemann zeta function and the Dirichlet L-functions: definitions, convergence and the Euler product, with the objects taken from Mathlib.

## concepts
NO: Riemanns zeta-funksjon ζ(s) er definert ved rekka sum 1/n^s, som konvergerer for Re s > 1. Dirichlet-L-funksjonen L(s, χ) er den tilsvarende rekka vektet med karakteren χ. Begge er meromorfe med en enkel pol i s = 1.
EN: The Riemann zeta function ζ(s) is defined by the series sum 1/n^s, which converges for Re s > 1. The Dirichlet L-function L(s, χ) is the corresponding series weighted by the character χ. Both are meromorphic with a simple pole at s = 1.
AUTO
moduler: 11 filer · 743 linjer · deklarasjoner: 86
  def       chiK  — The Legendre symbol (·/d) as an integer-valued Dirichlet character modulo the prime d; f…
  def       quadTwist  — For a Dirichlet character χ mod N and a prime d, the character mod Nd that is the produc…
  def       entireL  — The entire function equal to L(s, χ) if χ is not principal, and to the continuation of (…
  def       chowlaSelbergConst  — For an odd prime d, the number γ − Re L'/L(1, χ), with γ Euler's constant and χ the Lege…
  def       sqrtNegD  — The subfield K = ℚ(i√d) of ℂ. def QuadField := ℚ⟮I * √d⟯ namespace QuadField /-- The gen…
  def       embOfSqrt  — For d ≡ 3 mod 4 and y with y² = −d in a field M of characteristic zero, the embedding of…
  def       nonempty_algHom_of_isPrimitiveRoot  — For a prime d ≡ 3 mod 4, the field ℚ(√−d) embeds in every field M of characteristic zero…
  abbrev    sqrtNegDInt  — For d ≡ 3 mod 4, the algebraic integer (1 + √−d)/2 of K = ℚ(√−d). def c₀ : 𝓞 (QuadField …
  def       nonsplitWeight  — The number q: p² if (p/d) = −1, and p otherwise. abbrev primeNorm (d p : ℕ) [Fact d.Prim…
  def       IsLatticeIn  — Rings of integers of finite Galois extensions of `ℚ_ℓ` inside `ℚ̄_ℓ`. abbrev CoeffRing :…
  class     SplittingChar  — A splitting character: a continuous unitary character υ of the ideles of E, trivial on E…
  class     WeilData  — Weil data on a stably unramified E: ȷ = −ȷ̄ in E with Im τȷ > 0 and (1 − ȷ⁻¹)/2 integral…
  def       scaleIdele  — The idele whose component at each infinite place τ is (2π Im τȷ)^(-1/2) and whose finite…
  def       traceOne  — The element c₀ = (1 − ȷ⁻¹)/2 of E, ȷ from the Weil data; it is an algebraic integer with…
  def       normLength  — Normalised length: the additive map sending n to n·v(ϖ), ϖ a uniformiser of O and v(ℓ) =…
END

## supporting
NO: Støttel-emmaene her er konvergens- og avgrensningsresultater: hvor rekka konvergerer, hvordan den oppfører seg ved kanten av konvergensområdet, og hvordan Eulerproduktet knytter rekka til primtallene.
EN: The supporting lemmas here are convergence and bound results: where the series converges, how it behaves at the edge of the region of convergence, and how the Euler product ties the series to the primes.
AUTO
lemmaer i denne delen: 61
  lemma     conjugate_ne_self
  lemma     prod_embeddings_eq_prod_pairs
  lemma     roots_map_conjugate
  lemma     exists_fundamental_domain_classLattice  — Let t ∈ (E ⊗ ℝ)ⁿ and the finite adelic matrix m be invertible. The group of vectors (t_{…
  lemma     Filling.existsUnique_mul_mem_box  — Injective graded coordinates c on G: suppose each γ ∈ Γ vanishing below deg i shifts c_i…
  lemma     Filling.exists_fundamental_domain_im_skew  — For E stably unramified and nonzero reals t_v, the group of vectors (t_v Im Φ_v(s))_v, s…
  lemma     exists_procyclic_generator  — A continuous κ from a compact group to ℤ_ℓ^×, with values ≡ 1 mod 4 if ℓ = 2, has procyc…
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
  lemma     different_eq_span_and_adjoin_c₀  — For a prime d ≡ 7 mod 8, K = ℚ(√−d) and c₀ = (1 + √−d)/2, the different of K over ℚ is g…
  lemma     FinPlace.exists_natCast_mem
  lemma     FinPlace.charP_quotient
  lemma     FinPlace.natCast_mem_iff_dvd
  lemma     FinPlace.exists_q_eq_pow  — For a finite place w of a number field F above the prime p there is f with Nw = p^f, suc…
  lemma     QuadField.map_sqrtNegDInt_sq
  lemma     QuadField.chiK_two  — For a prime d ≡ 7 mod 8, χ_K(p) = 1 when p = 2: the Legendre symbol (2/d) is 1, that is,…
  lemma     QuadField.legendreSym_eq_pow_of_sq_eq_neg
  lemma     QuadField.eq_map_c₀_pow_iff  — Let d be a prime ≡ 7 mod 8, p an odd prime, φ : 𝓞_K → R a ring map to characteristic p, …
  lemma     chiK_cases
  lemma     two_pow_dvd_or_of_pow_eq_one  — If q is an integer, o is a nonzero natural number and q^o ≡ 1 mod 2^(s+1), then 2^s divi…
  lemma     two_pow_le_of_pow_eq_one  — If q is an integer with |q| > 1, o is a nonzero natural number and q^o ≡ 1 mod 2^(s+1), …
  lemma     QuadField.q_eq_iff_legendreSym_ne_neg_one  — Let d be a prime ≡ 7 mod 8 and w a prime of K = ℚ(√−d) above the rational prime p. Then …
  lemma     QuadField.prime_inert_or_eq_mul  — Let d ≡ 3 mod 4 and let w lie above the prime p in K = ℚ(√−d). For some J the primes abo…
  lemma     card_eq_pow_length
  lemma     length_le_of_card_dvd_or_le
  lemma     IsLatticeIn.charpoly_eq_map
  lemma     eventually_exists_isLatticeIn  — A continuous representation of a compact group G on ℚ̄_ℓ^n is conjugate to one with entr…
  lemma     j_ne_zero
  lemma     _root_.exists_reduction_and_idele_generator  — For a nonzero ideal I of O_E, reduction mod I extends to ρ: Ô → O_E/I with kernel IÔ = t…
  lemma     _root_.upsilon_toAdele
  lemma     _root_.upsilon_eq_prod_mul_of_v_eq
  lemma     _root_.upsilon_eq_atUnif_zpow
  lemma     _root_.upsilon_atUnif_mul_star
  lemma     apply_eq_self_of_mem_inertiaGroup
  lemma     not_dvd_pow_sub_one
  lemma     ellVal_le_add_iff
  lemma     ellVal_le_iff
  lemma     dvd_iff_ellVal_le
  lemma     ellVal_le_ellVal
  lemma     ellVal_mul_le
  lemma     ellVal_pow
  lemma     ellVal_natCast
  lemma     ellVal_ell
  lemma     isUnit_iff_norm_eq_one
  lemma     normLength_addVal
  lemma     normLength_natCast_mul
  lemma     normLength_mono
  lemma     eventually_primitiveRoot
  lemma     prod_euler_factor_ne_zero  — For a Dirichlet character χ, a natural number M and Re s ≠ 0, the product of the Euler f…
  lemma     exists_isPrimitive_changeLevel_eq  — Every complex Dirichlet character χ mod N, with N ≥ 1, is induced by a primitive charact…
  lemma     LFunction_one_sub_eq_zero  — Symmetry of the zeros: if L(s, χ) = 0, re s ≠ 0 and s ≠ 1, then either s is a pole of th…
END

## intermediate
NO: Mellomresultatene inkluderer Eulerproduktet, som skriver ζ(s) som et produkt over primtall, og de grunnleggende egenskapene til L-funksjonene: multiplikativitet, avgrensning og oppførsel ved polen.
EN: The intermediate results include the Euler product, which writes ζ(s) as a product over the primes, and the basic properties of the L-functions: multiplicativity, bounds, and behaviour at the pole.
AUTO
teoremer i denne delen: 0
END

## main
NO: Hovedresultatet er at ζ og L-funksjonene er identifisert som de objektene resten av beviset snakker om, med presise definisjoner hentet fra Mathlib. Ingenting er omarbeidet til en privat variant.
EN: The main result is that ζ and the L-functions are identified as the objects the rest of the proof talks about, with precise definitions taken from Mathlib. Nothing has been reworked into a private variant.
AUTO
END

## deps
NO: Del I til III. Definisjonene kommer fra Del I, inngangsverdiene fra Del II, apparatet fra Del III.
EN: Parts I to III. The definitions come from Part I, the inputs from Part II, the apparatus from Part III.
AUTO
importer fra denne delen: 15 moduler
  Lib:15
END
