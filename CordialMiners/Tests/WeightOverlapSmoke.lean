import CordialMiners.Foundation.WeightOverlap

/-!
# Smoke tests for FOUND-04 and FOUND-05

Four participants `0, 1, 2, 3` (read as `a, b, c, d`) with weights
`2, 1, 1, 0`. The committee weighs `4` and the threshold is `2 / 3`.
Each `example` is checked when the module elaborates, so `lake build` runs it.
-/

namespace CordialMiners.Tests.WeightOverlapSmoke

open CordialMiners.Foundation

def w (i : Fin 4) : Nat :=
  match i.val with
  | 0 => 2
  | 1 => 1
  | 2 => 1
  | _ => 0

def committee : Finset (Fin 4) := {0, 1, 2, 3}
def setAC : Finset (Fin 4) := {0, 2}
def setAB : Finset (Fin 4) := {0, 1}
def setD : Finset (Fin 4) := {3}

-- Concrete weights, checked by evaluation (`rfl`). `decide` cannot reduce
-- `Finset.sum` here, so the inequalities below rewrite with these first.
theorem committee_w : committee.sum w = 4 := by rfl
theorem ac_w : setAC.sum w = 3 := by rfl
theorem ab_w : setAB.sum w = 3 := by rfl
theorem d_w : setD.sum w = 0 := by rfl
theorem a_w : ({0} : Finset (Fin 4)).sum w = 2 := by rfl
example : (Inter.inter setAC setAB).sum w = 2 := by rfl
example : (Union.union setAC setAB).sum w = 4 := by rfl

-- Empty sets weigh nothing, and the overlap with an empty set is empty.
example : (Inter.inter setAC (Finset.empty : Finset (Fin 4))).sum w = 0 := by rfl

-- FOUND-04 on concrete sets: 2 + 4 = 3 + 3.
example : (Inter.inter setAC setAB).sum w + (Union.union setAC setAB).sum w
    = setAC.sum w + setAB.sum w :=
  weight_inter_add_union w setAC setAB

-- Both sets pass the strict 2/3 threshold: 3 * 3 = 9 > 2 * 4 = 8.
theorem ac_passes : setAC.sum w * 3 > 2 * committee.sum w := by
  rw [ac_w, committee_w]; decide
theorem ab_passes : setAB.sum w * 3 > 2 * committee.sum w := by
  rw [ab_w, committee_w]; decide
theorem ac_sub : HasSubset.Subset setAC committee := by decide
theorem ab_sub : HasSubset.Subset setAB committee := by decide
-- {d} is light enough: 0 * 3 + 4 * 3 = 12 <= 2 * 2 * 4 = 16.
theorem d_light : setD.sum w * 3 + committee.sum w * 3 <= 2 * 2 * committee.sum w := by
  rw [d_w, committee_w]; decide

-- One validator alone does not: 2 * 3 = 6 is not above 8.
example : Not (({0} : Finset (Fin 4)).sum w * 3 > 2 * committee.sum w) := by
  rw [a_w, committee_w]; decide

-- FOUND-05 instantiated: 2 * 3 + 4 * 3 = 18 > 2 * 2 * 4 = 16.
example : (Inter.inter setAC setAB).sum w * 3 + committee.sum w * 3
    > 2 * 2 * committee.sum w :=
  weight_overlap w ac_sub ab_sub ac_passes ab_passes

-- The zero-weight set {d} cannot cover the overlap {a}.
example : Not (HasSubset.Subset (Inter.inter setAC setAB) setD) :=
  overlap_not_subset w ac_sub ab_sub ac_passes ab_passes d_light

end CordialMiners.Tests.WeightOverlapSmoke
