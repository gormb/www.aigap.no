---
part: 1
no: Del I - Statements.lean og målgrensesnittet
en: Part I - Statements.lean / target interface
dirs: src/Statements.lean, src/Main.lean
---

## lede
NO: Her legges utsagnene og notasjonen fast: src/Statements.lean og Mathlibs RiemannHypothesis, de tre aksiomene, og grunnlagstypene i Lib/General.
EN: Here the statements and notation are fixed: src/Statements.lean and Mathlib's RiemannHypothesis, the three axioms, and the base types in Lib/General.

## concepts
NO: Beviset er skrevet i Lean 4, et interaktivt bevissystem. Alt innhold er utsagn i Leans typesystem. Fila Statements.lean importerer bare Mathlib og definerer de fire utsagnene som beviset hviler på: RiemannZetaZerosOnLine, DirichletLNonvanishingRightOfHalf, DirichletLZerosOnLine og PrimitiveDirichletLZerosOnLine. Notasjonen er Mathlib sin: riemannZeta s er Riemanns zeta-funksjon, DirichletCharacter.LFunction χ s er Dirichlet-L-funksjonen for karakteren χ modulo N, og s.re er realdelen til det komplekse tallet s.
EN: The proof is written in Lean 4, an interactive proof assistant. Everything is a statement in Lean's type system. The file Statements.lean imports only Mathlib and defines the four statements the proof rests on: RiemannZetaZerosOnLine, DirichletLNonvanishingRightOfHalf, DirichletLZerosOnLine and PrimitiveDirichletLZerosOnLine. The notation is Mathlib's: riemannZeta s is the Riemann zeta function, DirichletCharacter.LFunction χ s is the Dirichlet L-function of the character χ modulo N, and s.re is the real part of the complex number s.
AUTO
moduler: 2 filer · 29 linjer · deklarasjoner: 9
  def       RiemannZetaZerosOnLine
  def       DirichletLNonvanishingRightOfHalf
  def       DirichletLZerosOnLine
  def       PrimitiveDirichletLZerosOnLine
END

## supporting
NO: Grunnlaget er tre aksiomer: propext, Classical.choice og Quot.sound. Dette er Leans standardaksiomer for ekstensjonalitet, utvalg og kvotienter — ikke matematiske antakelser om primtall eller zeta-funksjonen. Utover dem bruker beviset bare Mathlibs definisjoner. Filene Lib/Speed.lean og Lib/General/LinearAlgebra/Base.lean setter simp-regler og instansprioriteter som gjelder for hele prosjektet; de legger ikke til noe aksiom.
EN: The foundation is three axioms: propext, Classical.choice and Quot.sound. These are Lean's standard axioms for extensionality, choice and quotients — not mathematical assumptions about primes or the zeta function. Beyond them the proof uses only Mathlib's definitions. The files Lib/Speed.lean and Lib/General/LinearAlgebra/Base.lean set simp lemmas and instance priorities that hold for the whole project; they add no axiom.
AUTO
lemmaer i denne delen: 0
END

## intermediate
NO: Målet er allerede kjent for Lean: Mathlib har definert RiemannHypothesis. Beviset må derfor produsere et ledd av nettopp den typen, ikke en egen variant. De fire definisjonene i Statements.lean eksporterer resultatet i en form som kan sammenlignes maskinelt, uavhengig av hvordan selve beviset er skrevet.
EN: The goal is already known to Lean: Mathlib has defined RiemannHypothesis. The proof must therefore produce a term of exactly that type, not a private variant. The four definitions in Statements.lean export the result in a form that can be compared mechanically, independently of how the proof itself is written.
AUTO
teoremer i denne delen: 5
  theorem   riemannHypothesis
  theorem   riemannZeta_eq_zero_re
  theorem   LFunction_ne_zero_of_half_lt_re
  theorem   LFunction_eq_zero_re
  theorem   LFunction_eq_zero_re_of_isPrimitive
END

## main
NO: Hovedresultatet i grunnlaget er at problemet kan formuleres helt presist på forhånd. Før man beviser noe, ser man nøyaktig hva som skal bevises, og hvilke ord som ikke er tillatt å bruke uten definisjon. Det er denne adskillelsen mellom utsagn og bevis som gjør den senere maskinkontrollen mulig.
EN: The main result of the foundation is that the problem can be stated with complete precision in advance. Before proving anything, one sees exactly what is to be proved, and which words may not be used without a definition. It is this separation of statement from proof that makes the later machine check possible.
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
NO: Ingen. Dette er det første laget, og alt annet bygger på det. Mathlib er den eneste eksterne avhengigheten, og den er låst til en bestemt commit slik at bygget er reproduserbart.
EN: None. This is the first layer, and everything else builds on it. Mathlib is the only external dependency, pinned to a fixed commit so the build is reproducible.
AUTO
importer fra denne delen: 2 moduler
  Mathlib:1
  New:1
END
