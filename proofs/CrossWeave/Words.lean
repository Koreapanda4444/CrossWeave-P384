import CrossWeave.Spec
import Std.Tactic.BVDecide

namespace CrossWeave
set_option maxHeartbeats 800000

@[simp] theorem vector_get_ofFn {α : Type} {n : Nat}
    (f : Fin n → α) (i : Fin n) : (Vector.ofFn f).get i = f i := by
  simp [Vector.get]

theorem load_store (x : Word) : loadLE (storeLE x) = x := by
  simp only [loadLE, storeLE]
  repeat first | (rw [BitVec.extractLsb'_append_extractLsb'_eq_extractLsb' (by decide)]; simp only [BitVec.cast_eq])
  simp

private theorem packed_byte_0 (b0 b1 b2 b3 b4 b5 b6 b7 : Byte) :
    (((((((b7 ++ b6) ++ b5) ++ b4) ++ b3) ++ b2) ++ b1) ++ b0).extractLsb' 0 8 = b0 := by
  bv_decide

private theorem packed_byte_1 (b0 b1 b2 b3 b4 b5 b6 b7 : Byte) :
    (((((((b7 ++ b6) ++ b5) ++ b4) ++ b3) ++ b2) ++ b1) ++ b0).extractLsb' 8 8 = b1 := by
  bv_decide

private theorem packed_byte_2 (b0 b1 b2 b3 b4 b5 b6 b7 : Byte) :
    (((((((b7 ++ b6) ++ b5) ++ b4) ++ b3) ++ b2) ++ b1) ++ b0).extractLsb' 16 8 = b2 := by
  bv_decide

private theorem packed_byte_3 (b0 b1 b2 b3 b4 b5 b6 b7 : Byte) :
    (((((((b7 ++ b6) ++ b5) ++ b4) ++ b3) ++ b2) ++ b1) ++ b0).extractLsb' 24 8 = b3 := by
  bv_decide

private theorem packed_byte_4 (b0 b1 b2 b3 b4 b5 b6 b7 : Byte) :
    (((((((b7 ++ b6) ++ b5) ++ b4) ++ b3) ++ b2) ++ b1) ++ b0).extractLsb' 32 8 = b4 := by
  bv_decide

private theorem packed_byte_5 (b0 b1 b2 b3 b4 b5 b6 b7 : Byte) :
    (((((((b7 ++ b6) ++ b5) ++ b4) ++ b3) ++ b2) ++ b1) ++ b0).extractLsb' 40 8 = b5 := by
  bv_decide

private theorem packed_byte_6 (b0 b1 b2 b3 b4 b5 b6 b7 : Byte) :
    (((((((b7 ++ b6) ++ b5) ++ b4) ++ b3) ++ b2) ++ b1) ++ b0).extractLsb' 48 8 = b6 := by
  bv_decide

private theorem packed_byte_7 (b0 b1 b2 b3 b4 b5 b6 b7 : Byte) :
    (((((((b7 ++ b6) ++ b5) ++ b4) ++ b3) ++ b2) ++ b1) ++ b0).extractLsb' 56 8 = b7 := by
  bv_decide

theorem store_load (b : Bytes8) : storeLE (loadLE b) = b := by
  funext i
  have cases : i = 0 ∨ i = 1 ∨ i = 2 ∨ i = 3 ∨ i = 4 ∨ i = 5 ∨ i = 6 ∨ i = 7 := by omega
  rcases cases with rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl
  all_goals first
    | exact packed_byte_0 (b 0) (b 1) (b 2) (b 3) (b 4) (b 5) (b 6) (b 7)
    | exact packed_byte_1 (b 0) (b 1) (b 2) (b 3) (b 4) (b 5) (b 6) (b 7)
    | exact packed_byte_2 (b 0) (b 1) (b 2) (b 3) (b 4) (b 5) (b 6) (b 7)
    | exact packed_byte_3 (b 0) (b 1) (b 2) (b 3) (b 4) (b 5) (b 6) (b 7)
    | exact packed_byte_4 (b 0) (b 1) (b 2) (b 3) (b 4) (b 5) (b 6) (b 7)
    | exact packed_byte_5 (b 0) (b 1) (b 2) (b 3) (b 4) (b 5) (b 6) (b 7)
    | exact packed_byte_6 (b 0) (b 1) (b 2) (b 3) (b 4) (b 5) (b 6) (b 7)
    | exact packed_byte_7 (b 0) (b 1) (b 2) (b 3) (b 4) (b 5) (b 6) (b 7)

theorem rotate_right_left (x : Word) (n : Nat) :
    (x.rotateLeft n).rotateRight n = x := by
  apply BitVec.eq_of_getElem_eq
  intro i hi
  have hn : n % 64 < 64 := Nat.mod_lt _ (by decide)
  simp only [BitVec.getElem_rotateRight, BitVec.getElem_rotateLeft]
  split <;> split <;> congr 1 <;> omega

theorem rotate_left_right (x : Word) (n : Nat) :
    (x.rotateRight n).rotateLeft n = x := by
  apply BitVec.eq_of_getElem_eq
  intro i hi
  have hn : n % 64 < 64 := Nat.mod_lt _ (by decide)
  simp only [BitVec.getElem_rotateLeft, BitVec.getElem_rotateRight]
  split <;> split <;> congr 1 <;> omega

theorem mask63_mod64 (n : Nat) : n &&& 63 = n % 64 := by
  simpa using Nat.and_two_pow_sub_one_eq_mod n 6

theorem addition_mod64 (x y : Word) :
    (x + y).toNat = (x.toNat + y.toNat) % (2 ^ 64) := BitVec.toNat_add x y

theorem c_rotate_left (x : Word) (n : Fin 64) :
    (x <<< n.val ||| x >>> ((64 - n.val) % 64)) = x.rotateLeft n.val := by
  by_cases hz : n.val = 0
  · simp [hz, BitVec.rotateLeft_def, BitVec.ushiftRight_eq_zero (x := x) (n := 64) (by decide)]
  · have hmod : (64 - n.val) % 64 = 64 - n.val := Nat.mod_eq_of_lt (by omega)
    simp [BitVec.rotateLeft_def, Nat.mod_eq_of_lt n.isLt, hmod]

theorem c_rotate_right (x : Word) (n : Fin 64) :
    (x >>> n.val ||| x <<< ((64 - n.val) % 64)) = x.rotateRight n.val := by
  by_cases hz : n.val = 0
  · simp [hz, BitVec.rotateRight_def]
  · have hmod : (64 - n.val) % 64 = 64 - n.val := Nat.mod_eq_of_lt (by omega)
    simp [BitVec.rotateRight_def, Nat.mod_eq_of_lt n.isLt, hmod]

theorem decode_encode (s : Lanes) : decodeState (encodeState s) = s := by
  apply Vector.ext
  intro i hi
  simp only [decodeState, encodeState, Vector.getElem_ofFn,
    instCoeFunVectorForallFin_crossWeave, vector_get_ofFn]
  change loadLE (fun j => storeLE (s ⟨(8 * i + j.val) / 8, by omega⟩)
    ⟨(8 * i + j.val) % 8, Nat.mod_lt _ (by decide)⟩) = s ⟨i, hi⟩
  have f : (fun j : Fin 8 => storeLE (s ⟨(8 * i + j.val) / 8, by omega⟩)
      ⟨(8 * i + j.val) % 8, Nat.mod_lt _ (by decide)⟩) = storeLE (s ⟨i, hi⟩) := by
    funext j
    have hd : (8 * i + j.val) / 8 = i := by omega
    have hm : (8 * i + j.val) % 8 = j.val := by omega
    simp only [hd, hm]
  rw [f, load_store]

theorem encode_decode (s : ByteState) : encodeState (decodeState s) = s := by
  apply Vector.ext
  intro j hj
  simp only [decodeState, encodeState, Vector.getElem_ofFn,
    instCoeFunVectorForallFin_crossWeave, vector_get_ofFn]
  change storeLE (loadLE (fun k => s ⟨8 * (j / 8) + k.val, by omega⟩))
    ⟨j % 8, Nat.mod_lt _ (by decide)⟩ = s ⟨j, hj⟩
  rw [store_load]
  congr 1
  apply Fin.ext
  exact Nat.add_comm (8 * (j / 8)) (j % 8) |>.trans (Nat.mod_add_div j 8)

end CrossWeave
