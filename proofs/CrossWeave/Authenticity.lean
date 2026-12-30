import CrossWeave.SecurityCounting
import CrossWeave.ParametricAEAD

namespace CrossWeave.Security
open CrossWeave

abbrev Rate := Vector Byte 16
abbrev Capacity := Vector Byte 32

def ratePart (s : ByteState) : Rate :=
  Vector.ofFn fun i => s.get ⟨i.val, by omega⟩

def capacityPart (s : ByteState) : Capacity :=
  Vector.ofFn fun i => s.get ⟨16 + i.val, by omega⟩

def joinState (rate : Rate) (capacity : Capacity) : ByteState :=
  Vector.ofFn fun i => if h : i.val < 16 then rate.get ⟨i.val, h⟩
    else capacity.get ⟨i.val - 16, by omega⟩

@[simp] theorem rate_join (rate : Rate) (capacity : Capacity) :
    ratePart (joinState rate capacity) = rate := by
  apply Vector.ext
  intro i hi
  simp only [ratePart, Vector.getElem_ofFn, joinState]
  simp [hi]
  rfl

@[simp] theorem capacity_join (rate : Rate) (capacity : Capacity) :
    capacityPart (joinState rate capacity) = capacity := by
  apply Vector.ext
  intro i hi
  simp only [capacityPart, Vector.getElem_ofFn, joinState]
  simp [show ¬16 + i < 16 by omega, show 16 + i - 16 = i by omega]
  rfl

theorem join_parts (s : ByteState) : joinState (ratePart s) (capacityPart s) = s := by
  apply Vector.ext
  intro i hi
  by_cases h : i < 16
  · simp [joinState, ratePart, h]
    rfl
  · have he : 16 + (i - 16) = i := by omega
    simp [joinState, capacityPart, h, he]
    rfl

def projectedTag (q : Permutation ByteState) (key : Rate) (s : ByteState) : Rate :=
  xorVector (ratePart (q.forward s)) key

def fiberEncode (q : Permutation ByteState) (key tag : Rate) (capacity : Capacity) : ByteState :=
  q.backward (joinState (xorVector tag key) capacity)

def fiberDecode (q : Permutation ByteState) (s : ByteState) : Capacity :=
  capacityPart (q.forward s)

theorem encoded_tag_matches (q : Permutation ByteState) (key tag : Rate) (capacity : Capacity) :
    projectedTag q key (fiberEncode q key tag capacity) = tag := by
  simp only [projectedTag, fiberEncode, q.forward_backward, rate_join, xorVector_involutive]

theorem fiber_capacity_roundtrip (q : Permutation ByteState) (key tag : Rate) (capacity : Capacity) :
    fiberDecode q (fiberEncode q key tag capacity) = capacity := by
  simp only [fiberDecode, fiberEncode, q.forward_backward, capacity_join]

theorem fiber_state_roundtrip (q : Permutation ByteState) (key tag : Rate) (s : ByteState)
    (h : projectedTag q key s = tag) : fiberEncode q key tag (fiberDecode q s) = s := by
  have rate_eq : ratePart (q.forward s) = xorVector tag key := by
    have hx := congrArg (fun rate : Rate => xorVector rate key) h
    simpa only [projectedTag, xorVector_involutive] using hx
  simp only [fiberEncode, fiberDecode, ← rate_eq, join_parts, q.backward_forward]

theorem fiber_injective (q : Permutation ByteState) (key tag : Rate) (a b : Capacity)
    (h : fiberEncode q key tag a = fiberEncode q key tag b) : a = b := by
  have hd := congrArg (fiberDecode q) h
  simpa only [fiber_capacity_roundtrip] using hd

set_option exponentiation.threshold 512 in
theorem capacity_space : (256 ^ 32 : Nat) = 2 ^ 256 := by
  calc
    256 ^ 32 = (2 ^ 8) ^ 32 := rfl
    _ = 2 ^ (8 * 32) := (Nat.pow_mul 2 8 32).symm
    _ = 2 ^ 256 := rfl

theorem tag_space : (256 ^ 16 : Nat) = 2 ^ 128 := by
  calc
    256 ^ 16 = (2 ^ 8) ^ 16 := rfl
    _ = 2 ^ (8 * 16) := (Nat.pow_mul 2 8 16).symm
    _ = 2 ^ 128 := rfl

set_option exponentiation.threshold 512 in
theorem byte_state_space : (256 ^ 48 : Nat) = 2 ^ 384 := by
  calc
    256 ^ 48 = (2 ^ 8) ^ 48 := rfl
    _ = 2 ^ (8 * 48) := (Nat.pow_mul 2 8 48).symm
    _ = 2 ^ 384 := rfl

theorem tag_space_positive : 0 < (2 ^ 128 : Nat) := Nat.pow_pos (by decide)

theorem adaptive_verification_support (T V failures : Nat) (hv : V ≤ T) (hf : failures < V) :
    0 < T - failures ∧ T - V + 1 ≤ T - failures := by omega

theorem remaining_support_positive (T failures : Nat) (hf : failures < T) :
    0 < T - failures := by omega

theorem tag_projection_matches (primitives : CoupledPrimitives) (s : ByteState) (key : Rate) :
    (projectedTag primitives.q key
      (primitives.p.forward (xorByte (AEAD.mixKey s key.toList) 47 0x31))).toList =
      AEAD.makeTag primitives s key.toList := by
  apply List.ext_getElem
  · simp [projectedTag, xorVector, AEAD.makeTag]
  · intro i h1 h2
    have hi : i < 16 := by simpa [projectedTag, xorVector] using h1
    simp [projectedTag, xorVector, ratePart, AEAD.makeTag, CoupledPrimitives.p16,
      compose, byteAt, List.getD_eq_getElem?_getD,
      List.getD_getElem?, hi, show i < 48 by omega]
    have cases_i : i = 0 ∨ i = 1 ∨ i = 2 ∨ i = 3 ∨ i = 4 ∨ i = 5 ∨ i = 6 ∨ i = 7 ∨ i = 8 ∨ i = 9 ∨ i = 10 ∨ i = 11 ∨ i = 12 ∨ i = 13 ∨ i = 14 ∨ i = 15 := by omega
    rcases cases_i with h | h | h | h | h | h | h | h | h | h | h | h | h | h | h | h <;> subst i <;> rfl

end CrossWeave.Security

