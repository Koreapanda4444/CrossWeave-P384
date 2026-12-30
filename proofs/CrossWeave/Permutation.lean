import CrossWeave.Words

namespace CrossWeave

theorem lanes_ext {s t : Lanes} (h : ∀ i, s i = t i) : s = t := by
  apply Vector.ext
  intro i hi
  exact h ⟨i, hi⟩

@[simp] theorem get_setLane (s : Lanes) (i j : Fin 6) (v : Word) :
    (setLane s i v) j = if j = i then v else s j := by
  simp [setLane, instCoeFunVectorForallFin_crossWeave]

theorem neighbour_one_ne (i : Fin 6) : neighbour i 1 ≠ i := by
  intro h
  have hv := congrArg Fin.val h
  simp only [neighbour] at hv
  omega

theorem neighbour_three_ne (i : Fin 6) : neighbour i 3 ≠ i := by
  intro h
  have hv := congrArg Fin.val h
  simp only [neighbour] at hv
  omega

theorem laneStep_involutive (r : Nat) (i : Fin 6) (s : Lanes) :
    laneStep r i (laneStep r i s) = s := by
  apply lanes_ext
  intro j
  by_cases h : j = i
  · subst j
    simp only [laneStep, get_setLane, if_pos rfl,
      if_neg (neighbour_one_ne i), if_neg (neighbour_three_ne i)]
    simp only [ite_true]
    rw [BitVec.xor_assoc, BitVec.xor_self]
    simp
  · simp only [laneStep, get_setLane, if_neg h]

def inverseUpdates (r : Nat) (s : Lanes) : Lanes :=
  laneOrder.reverse.foldl (fun current i => laneStep r i current) s

theorem reverse_lane_fold (r : Nat) (is : List (Fin 6)) (s : Lanes) :
    is.reverse.foldl (fun current i => laneStep r i current)
      (is.foldl (fun current i => laneStep r i current) s) = s := by
  induction is generalizing s with
  | nil => rfl
  | cons i rest ih =>
    simp only [List.foldl_cons, List.reverse_cons, List.foldl_append,
      List.foldl_nil]
    rw [ih, laneStep_involutive]

theorem inverseUpdates_updates (r : Nat) (s : Lanes) :
    inverseUpdates r (updates r s) = s := by
  exact reverse_lane_fold r laneOrder s

theorem updates_inverseUpdates (r : Nat) (s : Lanes) :
    updates r (inverseUpdates r s) = s := by
  simpa [updates, inverseUpdates] using reverse_lane_fold r laneOrder.reverse s

theorem addConstants_involutive (r : Nat) (s : Lanes) :
    addConstants r (addConstants r s) = s := by
  apply lanes_ext
  intro i
  simp only [addConstants, get_setLane]
  by_cases h0 : i = 0 <;> by_cases h3 : i = 3
  all_goals simp_all [BitVec.xor_assoc]

def inverseIndex (i : Fin 6) : Fin 6 :=
  match i.val with
  | 0 => 4 | 1 => 2 | 2 => 0 | 3 => 5 | 4 => 3 | _ => 1

@[simp] theorem perm_inverse_index (i : Fin 6) : permIndex (inverseIndex i) = i := by
  have cases : i = 0 ∨ i = 1 ∨ i = 2 ∨ i = 3 ∨ i = 4 ∨ i = 5 := by omega
  rcases cases with rfl | rfl | rfl | rfl | rfl | rfl
  all_goals rfl

@[simp] theorem inverse_perm_index (i : Fin 6) : inverseIndex (permIndex i) = i := by
  have cases : i = 0 ∨ i = 1 ∨ i = 2 ∨ i = 3 ∨ i = 4 ∨ i = 5 := by omega
  rcases cases with rfl | rfl | rfl | rfl | rfl | rfl
  all_goals rfl

def shuffle (s : Lanes) : Lanes :=
  Vector.ofFn fun i => (s (permIndex i)).rotateLeft (rotAmount i)

def unshuffle (s : Lanes) : Lanes :=
  Vector.ofFn fun i => (s (inverseIndex i)).rotateRight (rotAmount (inverseIndex i))

theorem unshuffle_shuffle (s : Lanes) : unshuffle (shuffle s) = s := by
  apply lanes_ext
  intro i
  simp [unshuffle, shuffle, instCoeFunVectorForallFin_crossWeave, rotate_right_left]

theorem shuffle_unshuffle (s : Lanes) : shuffle (unshuffle s) = s := by
  apply lanes_ext
  intro i
  simp [unshuffle, shuffle, instCoeFunVectorForallFin_crossWeave, rotate_left_right]

def inverseRound (r : Nat) (s : Lanes) : Lanes :=
  inverseUpdates r (addConstants r (unshuffle s))

theorem round_eq_shuffle (r : Nat) (s : Lanes) :
    round r s = shuffle (addConstants r (updates r s)) := rfl

theorem inverse_round_round (r : Nat) (s : Lanes) : inverseRound r (round r s) = s := by
  simp only [inverseRound, round_eq_shuffle, unshuffle_shuffle,
    addConstants_involutive, inverseUpdates_updates]

theorem round_inverse_round (r : Nat) (s : Lanes) : round r (inverseRound r s) = s := by
  simp only [inverseRound, round_eq_shuffle, updates_inverseUpdates,
    addConstants_involutive, shuffle_unshuffle]

def inversePermute (count : Nat) (s : Lanes) : Lanes :=
  (List.range count).reverse.foldl (fun current r => inverseRound r current) s

theorem reverse_round_fold (rs : List Nat) (s : Lanes) :
    rs.reverse.foldl (fun current r => inverseRound r current)
      (rs.foldl (fun current r => round r current) s) = s := by
  induction rs generalizing s with
  | nil => rfl
  | cons r rest ih =>
    simp only [List.foldl_cons, List.reverse_cons, List.foldl_append, List.foldl_nil]
    rw [ih, inverse_round_round]

theorem round_reverse_fold (rs : List Nat) (s : Lanes) :
    rs.foldl (fun current r => round r current)
      (rs.reverse.foldl (fun current r => inverseRound r current) s) = s := by
  induction rs generalizing s with
  | nil => rfl
  | cons r rest ih =>
    simp only [List.foldl_cons, List.reverse_cons, List.foldl_append, List.foldl_nil]
    rw [round_inverse_round, ih]

theorem inverse_permute_permute (count : Nat) (s : Lanes) :
    inversePermute count (permute count s) = s := reverse_round_fold (List.range count) s

theorem permute_inverse_permute (count : Nat) (s : Lanes) :
    permute count (inversePermute count s) = s := round_reverse_fold (List.range count) s

def inverseBytes (count : Nat) (s : ByteState) : ByteState :=
  encodeState (inversePermute count (decodeState s))

theorem inverse_bytes_permute (count : Nat) (s : ByteState) :
    inverseBytes count (permuteBytes count s) = s := by
  simp only [inverseBytes, permuteBytes, decode_encode,
    inverse_permute_permute, encode_decode]

theorem permute_bytes_inverse (count : Nat) (s : ByteState) :
    permuteBytes count (inverseBytes count s) = s := by
  simp only [inverseBytes, permuteBytes, decode_encode,
    permute_inverse_permute, encode_decode]

theorem p12_left_inverse (s : ByteState) : inverseBytes 12 (p12 s) = s := inverse_bytes_permute 12 s
theorem p12_right_inverse (s : ByteState) : p12 (inverseBytes 12 s) = s := permute_bytes_inverse 12 s
theorem p16_left_inverse (s : ByteState) : inverseBytes 16 (p16 s) = s := inverse_bytes_permute 16 s
theorem p16_right_inverse (s : ByteState) : p16 (inverseBytes 16 s) = s := permute_bytes_inverse 16 s

end CrossWeave
