import CrossWeave.Transitions

namespace CrossWeave

theorem byte_xor_twice (x pad : Byte) : (x ^^^ pad) ^^^ pad = x := by
  rw [BitVec.xor_assoc, BitVec.xor_self]
  simp

theorem dec_enc_step (ctx : Cursor) (b : Byte) :
    decStep ctx (encStep ctx b).1 = (b, (encStep ctx b).2) := by
  simp [encStep, decStep, byte_xor_twice]

theorem enc_dec_step (ctx : Cursor) (c : Byte) :
    encStep ctx (decStep ctx c).1 = (c, (decStep ctx c).2) := by
  simp [encStep, decStep, byte_xor_twice]

theorem dec_enc_walk (ctx : Cursor) (message : List Byte) :
    walk decStep ctx (walk encStep ctx message).1 =
      (message, (walk encStep ctx message).2) := by
  induction message generalizing ctx with
  | nil => rfl
  | cons b rest ih =>
    cases hs : encStep ctx b with
    | mk c next =>
      have h := dec_enc_step ctx b
      simp only [hs] at h
      simp [walk, hs, h, ih]

theorem enc_dec_walk (ctx : Cursor) (ciphertext : List Byte) :
    walk encStep ctx (walk decStep ctx ciphertext).1 =
      (ciphertext, (walk decStep ctx ciphertext).2) := by
  induction ciphertext generalizing ctx with
  | nil => rfl
  | cons c rest ih =>
    cases hs : decStep ctx c with
    | mk b next =>
      have h := enc_dec_step ctx c
      simp only [hs] at h
      simp [walk, hs, h, ih]

theorem decrypt_encrypt_core (key nonce ad message : List Byte) :
    decryptCore key nonce ad (encryptCore key nonce ad message).1
      (encryptCore key nonce ad message).2 = some message := by
  simp only [encryptCore, decryptCore, dec_enc_walk]
  simp

theorem encrypt_checked_success (key nonce ad message : List Byte)
    (h : validLengths key nonce ad message) :
    encryptChecked key nonce ad message = .ok (encryptCore key nonce ad message) := by
  simp [encryptChecked, h]

theorem decrypt_encrypt_checked (key nonce ad message : List Byte)
    (h : validLengths key nonce ad message) :
    decryptChecked key nonce ad (encryptCore key nonce ad message).1
      (encryptCore key nonce ad message).2 = .ok message := by
  have hc := valid_ciphertext_lengths key nonce ad message h
  have ht := encrypt_tag_length key nonce ad message
  simp only [decryptChecked, if_pos (And.intro hc ht), decrypt_encrypt_core]

theorem authenticated_roundtrip (key nonce ad message ciphertext tag : List Byte)
    (h : validLengths key nonce ad message)
    (encrypted : encryptChecked key nonce ad message = .ok (ciphertext, tag)) :
    decryptChecked key nonce ad ciphertext tag = .ok message := by
  have hp : encryptCore key nonce ad message = (ciphertext, tag) := by
    simpa only [encryptChecked, if_pos h, Except.ok.injEq] using encrypted
  simpa only [hp] using decrypt_encrypt_checked key nonce ad message h

end CrossWeave
