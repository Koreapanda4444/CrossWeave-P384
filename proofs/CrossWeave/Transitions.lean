import CrossWeave.Permutation

namespace CrossWeave

theorem walk_length (step : Cursor → Byte → Byte × Cursor) (ctx : Cursor) (xs : List Byte) :
    (walk step ctx xs).1.length = xs.length := by
  induction xs generalizing ctx with
  | nil => rfl
  | cons b rest ih =>
    cases hs : step ctx b with
    | mk out next => simp [walk, hs, ih]

theorem walk_append (step : Cursor → Byte → Byte × Cursor) (ctx : Cursor)
    (xs ys : List Byte) :
    walk step ctx (xs ++ ys) =
      let first := walk step ctx xs
      let last := walk step first.2 ys
      (first.1 ++ last.1, last.2) := by
  induction xs generalizing ctx with
  | nil => simp [walk]
  | cons b rest ih =>
    cases hs : step ctx b with
    | mk out next => simp [walk, hs, ih]

theorem ad_walk_identity (ctx : Cursor) (ad : List Byte) :
    (walk adStep ctx ad).1 = ad := by
  induction ad generalizing ctx with
  | nil => rfl
  | cons b rest ih => simp [walk, adStep, ih]

theorem advance_position (ctx : Cursor) (s : ByteState) (domain : Byte) :
    (advance ctx s domain).pos.val = (ctx.pos.val + 1) % 16 := rfl

theorem enc_position (ctx : Cursor) (b : Byte) :
    (encStep ctx b).2.pos.val = (ctx.pos.val + 1) % 16 := rfl

theorem dec_position (ctx : Cursor) (b : Byte) :
    (decStep ctx b).2.pos.val = (ctx.pos.val + 1) % 16 := rfl

theorem ad_position (ctx : Cursor) (b : Byte) :
    (adStep ctx b).2.pos.val = (ctx.pos.val + 1) % 16 := rfl

theorem walk_position (step : Cursor → Byte → Byte × Cursor)
    (position : ∀ ctx b, (step ctx b).2.pos.val = (ctx.pos.val + 1) % 16)
    (ctx : Cursor) (xs : List Byte) :
    (walk step ctx xs).2.pos.val = (ctx.pos.val + xs.length) % 16 := by
  induction xs generalizing ctx with
  | nil => simp [walk, Nat.mod_eq_of_lt ctx.pos.isLt]
  | cons b rest ih =>
    have hp := position ctx b
    cases hs : step ctx b with
    | mk out next =>
      simp only [hs] at hp
      simp only [walk, hs]
      rw [ih, hp]
      simp only [List.length_cons]
      omega

theorem message_tail_position (s : ByteState) (xs : List Byte) :
    (walk encStep ⟨s, 0⟩ xs).2.pos.val = xs.length % 16 := by
  simpa using walk_position encStep enc_position ⟨s, 0⟩ xs

theorem ad_tail_position (s : ByteState) (xs : List Byte) :
    (walk adStep ⟨s, 0⟩ xs).2.pos.val = xs.length % 16 := by
  simpa using walk_position adStep ad_position ⟨s, 0⟩ xs

def fullCount (pos : Fin 16) : List Byte → Nat
  | [] => 0
  | _ :: rest => (if pos.val = 15 then 1 else 0) +
      fullCount ⟨(pos.val + 1) % 16, Nat.mod_lt _ (by decide)⟩ rest

theorem fullCount_eq (pos : Fin 16) (xs : List Byte) :
    fullCount pos xs = (pos.val + xs.length) / 16 := by
  induction xs generalizing pos with
  | nil => simp [fullCount, Nat.div_eq_of_lt pos.isLt]
  | cons b rest ih =>
    simp only [fullCount, ih, List.length_cons]
    have hp := pos.isLt
    by_cases h : pos.val = 15
    · simp only [if_pos h]
      omega
    · simp only [if_neg h]
      omega

theorem complete_blocks (xs : List Byte) : fullCount 0 xs = xs.length / 16 := by
  simpa using fullCount_eq 0 xs

theorem padding_position_valid (ctx : Cursor) : ctx.pos.val < 16 ∧ ctx.pos.val ≠ 47 := by
  constructor
  · exact ctx.pos.isLt
  · have h := ctx.pos.isLt; omega

theorem makeTag_length (s : ByteState) (key : List Byte) : (makeTag s key).length = 16 := by
  simp [makeTag]

theorem encrypt_length (key nonce ad message : List Byte) :
    (encryptCore key nonce ad message).1.length = message.length := by
  simp [encryptCore, walk_length]

theorem encrypt_tag_length (key nonce ad message : List Byte) :
    (encryptCore key nonce ad message).2.length = 16 := by
  simp [encryptCore, makeTag_length]

theorem maximum_full_blocks (xs : List Byte) (h : xs.length ≤ 16777216) :
    fullCount 0 xs ≤ 1048576 := by
  rw [complete_blocks]
  omega

theorem maximum_data_permutation_calls (ad message : List Byte)
    (ha : ad.length ≤ 16777216) (hm : message.length ≤ 16777216) :
    (fullCount 0 ad + 1) + (fullCount 0 message + 1) ≤ 2097154 := by
  have a := maximum_full_blocks ad ha
  have m := maximum_full_blocks message hm
  omega

theorem valid_ciphertext_lengths (key nonce ad message : List Byte)
    (h : validLengths key nonce ad message) :
    validLengths key nonce ad (encryptCore key nonce ad message).1 := by
  simpa only [validLengths, encrypt_length] using h

end CrossWeave
