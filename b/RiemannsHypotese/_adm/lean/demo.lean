/-
  Lean 4 demo - the language, the kernel, and the three axioms.
  Self-contained: imports nothing, needs no Mathlib.

      lean demo.lean

  Everything below is real Lean that compiles; the output is the real kernel output.
-/

-- 1. Every term has a type. `def` introduces a definition (a term of a type).
def double (n : Nat) : Nat := 2 * n

-- 2. A theorem is a term whose type is a proposition. `rfl` proves `x = x`
--    (up to definitional reduction), so `double 2` reduces to `4`.
theorem double_two : double 2 = 4 := rfl

-- 3. An inductive type. Here it is an inductive *family* of propositions:
--    `Even n` has one constructor for `0` and one that adds 2.
inductive Even : Nat → Prop
  | zero : Even 0
  | add_two {n : Nat} : Even n → Even (n + 2)

theorem even_four : Even 4 := Even.add_two (Even.add_two Even.zero)

-- 4. Propositions as types: `↔` is `Iff`. `propext` turns an equivalence
--    into an equality of propositions.
theorem use_propext (a b : Prop) (h : a ↔ b) : a = b := propext h

-- 5. Quotients: `Quot.sound` identifies related elements.
theorem use_quot {α : Type} (r : α → α → Prop) (a b : α) (h : r a b) :
    Quot.mk r a = Quot.mk r b := Quot.sound h

-- 6. Classical choice: pick an element from a nonempty type.
noncomputable def use_choice (α : Type) [Nonempty α] : α := Classical.choice ‹Nonempty α›

-- 7. `sorry` is a hole. Lean accepts the file but the kernel records the axiom
--    `sorryAx`: the "proof" depends on it. This is how a fake proof is exposed.
theorem cheat : 1 = 2 := by sorry

-- 8. Commands that inspect instead of prove: #check, #print, #print axioms, #eval.
#check double
#check double_two
#check Even.add_two
#print double_two
#print axioms double_two
#print axioms even_four
#print axioms use_propext
#print axioms use_quot
#print axioms use_choice
#print axioms cheat
#eval double 21
#eval (List.range 6).map double
