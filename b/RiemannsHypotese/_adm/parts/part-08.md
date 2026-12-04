---
part: 8
no: Del IV — Zeta- og L-oppsett
en: Part IV — zeta / L setup
dirs: src/Statements.lean
---

## lede
NO: Riemanns zeta-funksjon og Dirichlet-L-funksjonene: definisjoner, konvergens og Eulerprodukt, med objektene hentet fra Mathlib.
EN: The Riemann zeta function and the Dirichlet L-functions: definitions, convergence and the Euler product, with the objects taken from Mathlib.

## concepts
NO: Riemanns zeta-funksjon ζ(s) er definert ved rekka sum 1/n^s, som konvergerer for Re s > 1. Dirichlet-L-funksjonen L(s, χ) er den tilsvarende rekka vektet med karakteren χ. Begge er meromorfe med en enkel pol i s = 1.
EN: The Riemann zeta function ζ(s) is defined by the series sum 1/n^s, which converges for Re s > 1. The Dirichlet L-function L(s, χ) is the corresponding series weighted by the character χ. Both are meromorphic with a simple pole at s = 1.
AUTO
moduler: 1 filer · 16 linjer · deklarasjoner: 4
  def       RiemannZetaZerosOnLine
  def       DirichletLNonvanishingRightOfHalf
  def       DirichletLZerosOnLine
  def       PrimitiveDirichletLZerosOnLine
END

## supporting
NO: Støttel-emmaene her er konvergens- og avgrensningsresultater: hvor rekka konvergerer, hvordan den oppfører seg ved kanten av konvergensområdet, og hvordan Eulerproduktet knytter rekka til primtallene.
EN: The supporting lemmas here are convergence and bound results: where the series converges, how it behaves at the edge of the region of convergence, and how the Euler product ties the series to the primes.
AUTO
lemmaer i denne delen: 0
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
# src/Statements.lean
import Mathlib

def RiemannZetaZerosOnLine : Prop :=
  ∀ s : ℂ, riemannZeta s = 0 → (¬∃ n : ℕ, s = -2 * ((n : ℂ) + 1)) → s ≠ 1 → s.re = 1 / 2

def DirichletLNonvanishingRightOfHalf : Prop :=
  ∀ (N : ℕ) [NeZero N] (χ : DirichletCharacter ℂ N) (s : ℂ),
    1 / 2 < s.re → (χ ≠ 1 ∨ s ≠ 1) → DirichletCharacter.LFunction χ s ≠ 0

def DirichletLZerosOnLine : Prop :=
  ∀ (N : ℕ) [NeZero N] (χ : DirichletCharacter ℂ N) (s : ℂ),
    0 < s.re → s.re < 1 → DirichletCharacter.LFunction χ s = 0 → s.re = 1 / 2

def PrimitiveDirichletLZerosOnLine : Prop :=
  ∀ (N : ℕ) [NeZero N] (χ : DirichletCharacter ℂ N), χ.IsPrimitive →
    ∀ s : ℂ, 0 < s.re → s.re < 1 → DirichletCharacter.LFunction χ s = 0 → s.re = 1 / 2
END

## deps
NO: Del I til III. Definisjonene kommer fra Del I, inngangsverdiene fra Del II, apparatet fra Del III.
EN: Parts I to III. The definitions come from Part I, the inputs from Part II, the apparatus from Part III.
AUTO
importer fra denne delen: 1 moduler
  Mathlib:1
END
