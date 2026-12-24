import Mathlib.Algebra.Order.BigOperators.Group.Finset

/-!
# Weighted overlap of finite sets (FOUND-04, FOUND-05)

Generic lemmas about natural-number weights on finite sets. Following
Obligation E.2, nothing in this file mentions approvals, certificates, leaders,
or blocklaces, so the same lemmas serve threshold finality and final-leader
certificates.

Weights are functions `w : a -> Nat`. The weight of a finite set `A` is
`A.sum w`. A threshold is a fraction `num / den`. Instead of rational numbers we
compare by cross-multiplication, so "`wt(A)` is strictly above
`(num / den) * wt(C)`" is written `A.sum w * den > num * C.sum w`.

Example (used in `CordialMiners.Tests.WeightOverlapSmoke`): weights
`a = 2, b = 1, c = 1, d = 0`, committee weight `4`, threshold `2 / 3`.
`{a, c}` and `{a, b}` both have weight `3`, and `3 * 3 = 9 > 2 * 4 = 8`. Their
overlap `{a}` has weight `2`, and FOUND-05 gives `2 * 3 + 4 * 3 = 18 > 16`,
that is, `wt({a}) > (2 * 2 / 3 - 1) * 4 = 4 / 3`.
-/

namespace CordialMiners.Foundation

variable {a : Type _} [DecidableEq a]

/-- FOUND-04, additive form of weighted inclusion-exclusion:
`wt(A inter B) + wt(A union B) = wt(A) + wt(B)`.
This form needs no subtraction, so it is safe for natural numbers. -/
theorem weight_inter_add_union (w : a -> Nat) (A B : Finset a) :
    (Inter.inter A B).sum w + (Union.union A B).sum w = A.sum w + B.sum w := by
  rw [Nat.add_comm]
  exact Finset.sum_union_inter

/-- FOUND-04, subtractive form as written in Appendix E.4:
`wt(A inter B) = wt(A) + wt(B) - wt(A union B)`.
Truncated subtraction is exact here because `wt(A union B) <= wt(A) + wt(B)`. -/
theorem weight_inter_eq (w : a -> Nat) (A B : Finset a) :
    (Inter.inter A B).sum w = A.sum w + B.sum w - (Union.union A B).sum w := by
  have h := weight_inter_add_union w A B
  omega

/-- FOUND-05, weighted-overlap lemma. If `A` and `B` lie inside the committee
`C` and each weighs strictly more than `(num / den) * wt(C)`, then their overlap
weighs strictly more than `(2 * num / den - 1) * wt(C)`.

Natural-number-safe form, after multiplying by `den` and moving the `- 1`
term to the left:
`wt(A inter B) * den + wt(C) * den > 2 * num * wt(C)`.
No assumption on `den` is needed: with `den = 0` the hypotheses are false. -/
theorem weight_overlap (w : a -> Nat) {A B C : Finset a} {num den : Nat}
    (hA : HasSubset.Subset A C) (hB : HasSubset.Subset B C)
    (hwA : A.sum w * den > num * C.sum w)
    (hwB : B.sum w * den > num * C.sum w) :
    (Inter.inter A B).sum w * den + C.sum w * den > 2 * num * C.sum w := by
  have hU : (Union.union A B).sum w <= C.sum w :=
    Finset.sum_le_sum_of_subset (Finset.union_subset hA hB)
  have hmul : (Inter.inter A B).sum w * den + (Union.union A B).sum w * den
      = A.sum w * den + B.sum w * den := by
    rw [<- Nat.add_mul, <- Nat.add_mul, weight_inter_add_union]
  calc 2 * num * C.sum w
      = num * C.sum w + num * C.sum w := by rw [Nat.mul_assoc, Nat.two_mul]
    _ < A.sum w * den + B.sum w * den := Nat.add_lt_add hwA hwB
    _ = (Inter.inter A B).sum w * den + (Union.union A B).sum w * den := hmul.symm
    _ <= (Inter.inter A B).sum w * den + C.sum w * den :=
        Nat.add_le_add_left (Nat.mul_le_mul_right den hU) _

/-- Consequence of FOUND-05 used by quorum-intersection arguments. A set `S`
that is light enough, `wt(S) * den + wt(C) * den <= 2 * num * wt(C)`, cannot
contain the whole overlap of two sets that each pass the threshold. So the
overlap always has a member outside `S` (see `Finset.not_subset`).

In the running example, `S = {d}` has weight `0` and `0 + 12 <= 16`, so `{a}`
is not inside `{d}`. Choosing `S` is the caller's job; this file does not say
what `S` represents. -/
theorem overlap_not_subset (w : a -> Nat) {A B C S : Finset a} {num den : Nat}
    (hA : HasSubset.Subset A C) (hB : HasSubset.Subset B C)
    (hwA : A.sum w * den > num * C.sum w)
    (hwB : B.sum w * den > num * C.sum w)
    (hS : S.sum w * den + C.sum w * den <= 2 * num * C.sum w) :
    Not (HasSubset.Subset (Inter.inter A B) S) := by
  intro hsub
  have hover := weight_overlap w hA hB hwA hwB
  have hle : (Inter.inter A B).sum w * den + C.sum w * den
      <= S.sum w * den + C.sum w * den :=
    Nat.add_le_add_right (Nat.mul_le_mul_right den (Finset.sum_le_sum_of_subset hsub)) _
  exact Nat.lt_irrefl _ (Nat.lt_of_lt_of_le hover (Nat.le_trans hle hS))

end CordialMiners.Foundation
